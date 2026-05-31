import json
import subprocess
import sys
from pathlib import Path


def run_module(module: str, payload: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", module],
        cwd=str(cwd),
        input=payload,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def init_repo(path: Path) -> None:
    subprocess.run(["git", "init"], cwd=str(path), check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=str(path), check=True)
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=str(path), check=True)


def test_valid_post_tool_use_payload_writes_events(tmp_path: Path) -> None:
    init_repo(tmp_path)
    (tmp_path / "notes.md").write_text("# Note\nverification evidence\n", encoding="utf-8")
    payload = {
        "session_id": "s1",
        "turn_id": "t1",
        "cwd": str(tmp_path),
        "hook_event_name": "PostToolUse",
        "tool_name": "Bash",
        "tool_use_id": "u1",
        "tool_input": {"command": "pytest", "OPENAI_API_KEY": "secret"},
        "tool_response": {"exit_code": 0, "stdout": "ok"},
    }

    result = run_module("agent_worktrace.hooks.post_tool_observer", json.dumps(payload), tmp_path)

    session = tmp_path / "artifacts" / "process_observer" / "sessions" / "s1"
    assert result.returncode == 0
    assert result.stdout == ""
    assert (session / "post_tool_use_events.jsonl").exists()
    assert (session / "command_events.jsonl").exists()
    assert (session / "document_change_events.jsonl").exists()
    assert (session / "trigger_summary.json").exists()
    event_text = (session / "post_tool_use_events.jsonl").read_text(encoding="utf-8")
    assert "secret" not in event_text
    assert "[REDACTED]" in event_text


def test_valid_stop_payload_writes_stop_event_and_json_stdout(tmp_path: Path) -> None:
    init_repo(tmp_path)
    payload = {"session_id": "s2", "turn_id": "t1", "cwd": str(tmp_path), "hook_event_name": "Stop"}

    result = run_module("agent_worktrace.hooks.stop_observer", json.dumps(payload), tmp_path)

    session = tmp_path / "artifacts" / "process_observer" / "sessions" / "s2"
    assert result.returncode == 0
    assert json.loads(result.stdout) == {"continue": True, "suppressOutput": True}
    assert (session / "stop_event.json").exists()
    assert (session / "trigger_summary.json").exists()


def test_malformed_payload_writes_error_artifact(tmp_path: Path) -> None:
    result = run_module("agent_worktrace.hooks.post_tool_observer", "{bad json", tmp_path)

    session = tmp_path / "artifacts" / "process_observer" / "sessions" / "unknown-session"
    text = (session / "post_tool_use_events.jsonl").read_text(encoding="utf-8")
    assert result.returncode == 0
    assert "malformed stdin JSON" in text


def test_missing_session_id_uses_unknown_session(tmp_path: Path) -> None:
    payload = {"cwd": str(tmp_path), "tool_name": "Bash", "tool_input": {"command": "echo ok"}}

    result = run_module("agent_worktrace.hooks.post_tool_observer", json.dumps(payload), tmp_path)

    assert result.returncode == 0
    assert (tmp_path / "artifacts" / "process_observer" / "sessions" / "unknown-session").exists()


def test_missing_cwd_uses_process_cwd(tmp_path: Path) -> None:
    payload = {"session_id": "s3", "tool_name": "Bash", "tool_input": {"command": "echo ok"}}

    result = run_module("agent_worktrace.hooks.post_tool_observer", json.dumps(payload), tmp_path)

    assert result.returncode == 0
    assert (tmp_path / "artifacts" / "process_observer" / "sessions" / "s3").exists()
