import json
import subprocess
import sys
from pathlib import Path

from agent_worktrace.cli import main as cli_main


def run_cli(tmp_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "agent_worktrace.cli.main", *args],
        cwd=str(tmp_path),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def test_init_codex_creates_hooks_and_gitignore(tmp_path: Path) -> None:
    result = run_cli(tmp_path, "init-codex")

    assert result.returncode == 0
    assert "hooks created:" in result.stdout
    assert "gitignore created:" in result.stdout
    assert (tmp_path / ".codex" / "hooks.json").exists()
    assert (tmp_path / ".gitignore").read_text(encoding="utf-8") == "artifacts/process_observer/\n"


def test_init_codex_refuses_overwrite_without_force(tmp_path: Path) -> None:
    first = run_cli(tmp_path, "init-codex")
    second = run_cli(tmp_path, "init-codex")

    assert first.returncode == 0
    assert second.returncode != 0
    assert "rerun with --force" in second.stderr


def test_init_codex_force_overwrites_only_hooks_file(tmp_path: Path) -> None:
    run_cli(tmp_path, "init-codex")
    hooks = tmp_path / ".codex" / "hooks.json"
    other = tmp_path / ".codex" / "other.txt"
    hooks.write_text('{"old": true}\n', encoding="utf-8")
    other.write_text("keep\n", encoding="utf-8")

    result = run_cli(tmp_path, "init-codex", "--force")

    assert result.returncode == 0
    assert "hooks updated:" in result.stdout
    assert other.read_text(encoding="utf-8") == "keep\n"
    parsed = json.loads(hooks.read_text(encoding="utf-8"))
    assert "hooks" in parsed


def test_init_codex_gitignore_entry_is_idempotent(tmp_path: Path) -> None:
    run_cli(tmp_path, "init-codex")
    run_cli(tmp_path, "init-codex", "--force")

    lines = (tmp_path / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert lines.count("artifacts/process_observer/") == 1


def test_init_process_creates_starter_docs(tmp_path: Path) -> None:
    result = run_cli(tmp_path, "init-process")

    assert result.returncode == 0
    assert "created:" in result.stdout
    assert "directory ready:" in result.stdout
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "docs" / "work" / "agent_process_note.md").exists()
    assert (tmp_path / "docs" / "work" / "ledger.md").exists()
    assert (tmp_path / "docs" / "work" / "traces" / "index.md").exists()
    assert (tmp_path / "docs" / "work" / "workstreams").is_dir()


def test_init_process_refuses_overwrite_without_force(tmp_path: Path) -> None:
    first = run_cli(tmp_path, "init-process")
    second = run_cli(tmp_path, "init-process")

    assert first.returncode == 0
    assert second.returncode != 0
    assert "rerun with --force" in second.stderr


def test_init_process_force_overwrites_managed_files_only(tmp_path: Path) -> None:
    run_cli(tmp_path, "init-process")
    agents = tmp_path / "AGENTS.md"
    extra = tmp_path / "docs" / "work" / "workstreams" / "demo" / "index.md"
    extra.parent.mkdir(parents=True)
    agents.write_text("custom\n", encoding="utf-8")
    extra.write_text("keep\n", encoding="utf-8")

    result = run_cli(tmp_path, "init-process", "--force")

    assert result.returncode == 0
    assert agents.read_text(encoding="utf-8").startswith("# Agent Instructions")
    assert extra.read_text(encoding="utf-8") == "keep\n"


def test_smoke_creates_session_and_request(tmp_path: Path) -> None:
    result = run_cli(tmp_path, "smoke")

    assert result.returncode == 0
    assert "session: smoke-" in result.stdout
    assert "trigger_score:" in result.stdout
    assert "request:" in result.stdout
    session_line = next(line for line in result.stdout.splitlines() if line.startswith("session: "))
    session_id = session_line.split(": ", 1)[1]
    session_dir = tmp_path / "artifacts" / "process_observer" / "sessions" / session_id
    assert (session_dir / "trigger_summary.json").exists()
    assert (session_dir / "persistence_request.json").exists()


def test_smoke_returns_nonzero_when_runner_fails(monkeypatch, capsys) -> None:
    def fail():
        raise RuntimeError("boom")

    monkeypatch.setattr(cli_main, "run_smoke", fail)
    monkeypatch.setattr(sys, "argv", ["agent-worktrace", "smoke"])

    assert cli_main.main() == 1
    assert "smoke failed: boom" in capsys.readouterr().err


def test_sessions_empty_exits_zero(tmp_path: Path) -> None:
    result = run_cli(tmp_path, "sessions")

    assert result.returncode == 0
    assert "No observer sessions found." in result.stdout


def test_sessions_lists_existing_sessions(tmp_path: Path) -> None:
    smoke = run_cli(tmp_path, "smoke")
    session_id = next(line for line in smoke.stdout.splitlines() if line.startswith("session: ")).split(": ", 1)[1]

    result = run_cli(tmp_path, "sessions")

    assert result.returncode == 0
    assert f"{session_id}  artifacts=" in result.stdout
    assert "trigger=" in result.stdout
    assert "request=yes" in result.stdout


def test_inspect_summarizes_existing_session(tmp_path: Path) -> None:
    smoke = run_cli(tmp_path, "smoke")
    session_id = next(line for line in smoke.stdout.splitlines() if line.startswith("session: ")).split(": ", 1)[1]

    result = run_cli(tmp_path, "inspect", "--session", session_id)

    assert result.returncode == 0
    assert f"Session: {session_id}" in result.stdout
    assert "Changed files:" in result.stdout
    assert "Commands observed:" in result.stdout
    assert "Document changes:" in result.stdout
    assert "Trigger score:" in result.stdout
    assert "Persistence request present: yes" in result.stdout
    assert "Observer/build errors:" in result.stdout


def test_inspect_missing_session_exits_nonzero(tmp_path: Path) -> None:
    result = run_cli(tmp_path, "inspect", "--session", "missing")

    assert result.returncode != 0
    assert "session not found: missing" in result.stderr


def test_inspect_points_to_build_request_when_missing_request(tmp_path: Path) -> None:
    session_dir = tmp_path / "artifacts" / "process_observer" / "sessions" / "manual"
    session_dir.mkdir(parents=True)
    (session_dir / "trigger_summary.json").write_text('{"score": 0, "would_trigger_persistence": false, "reasons": []}\n', encoding="utf-8")

    result = run_cli(tmp_path, "inspect", "--session", "manual")

    assert result.returncode == 0
    assert "Persistence request present: no" in result.stdout
    assert "Next: agent-worktrace build-request --session manual" in result.stdout
