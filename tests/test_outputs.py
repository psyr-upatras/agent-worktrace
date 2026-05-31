import json
from pathlib import Path

from agent_worktrace.core.json_io import compact_preview
from agent_worktrace.hooks.post_tool_observer import observe


def test_large_previews_are_truncated() -> None:
    preview = compact_preview({"stdout": "x" * 5000}, limit=100)

    assert len(preview) <= 100
    assert "truncated" in preview


def test_credential_like_values_are_redacted() -> None:
    preview = compact_preview({"env": {"API_TOKEN": "abc123"}, "command": "TOKEN=abc pytest"})

    assert "abc123" not in preview
    assert "TOKEN=[REDACTED]" in preview


def test_observer_does_not_edit_ledger(tmp_path: Path) -> None:
    ledger = tmp_path / "docs" / "work" / "ledger.md"
    ledger.parent.mkdir(parents=True)
    ledger.write_text("original ledger\n", encoding="utf-8")

    observe(
        {
            "session_id": "safe",
            "cwd": str(tmp_path),
            "tool_name": "Bash",
            "tool_input": {"command": "pytest"},
            "tool_response": {"stdout": "ok"},
        }
    )

    assert ledger.read_text(encoding="utf-8") == "original ledger\n"


def test_output_file_creation_without_git(tmp_path: Path) -> None:
    observe({"session_id": "nogit", "cwd": str(tmp_path), "tool_name": "Bash", "tool_input": {"command": "pytest"}})

    session = tmp_path / "artifacts" / "process_observer" / "sessions" / "nogit"
    assert (session / "post_tool_use_events.jsonl").exists()
    assert (session / "changed_files_snapshots.jsonl").exists()
    summary = json.loads((session / "trigger_summary.json").read_text(encoding="utf-8"))
    assert summary["score"] == 2
