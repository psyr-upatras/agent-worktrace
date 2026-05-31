import json
import subprocess
import sys
from pathlib import Path

from agent_worktrace.core.json_io import append_jsonl, write_json
from agent_worktrace.core.request_builder import build_request_from_session_dir


def make_session(tmp_path: Path, session_id: str = "s1") -> Path:
    session = tmp_path / "artifacts" / "process_observer" / "sessions" / session_id
    session.mkdir(parents=True)
    return session


def write_complete_session(session: Path) -> None:
    append_jsonl(
        session / "post_tool_use_events.jsonl",
        {
            "timestamp_utc": "2026-05-31T00:00:00Z",
            "session_id": "s1",
            "turn_id": "t1",
            "hook_event_name": "PostToolUse",
            "tool_name": "Bash",
            "cwd": str(session.parent),
            "repo_root": str(session.parent),
            "tool_input_preview": '{"command":"pytest"}',
            "tool_response_preview": '{"stdout":"secret output"}',
            "git_status_short": [" M README.md"],
            "changed_files": [{"path": "README.md", "status": "M", "is_untracked": False, "is_new": False}],
            "observer_error_if_any": None,
        },
    )
    append_jsonl(
        session / "changed_files_snapshots.jsonl",
        {
            "timestamp_utc": "2026-05-31T00:00:01Z",
            "session_id": "s1",
            "repo_root": str(session.parent),
            "git_available": True,
            "git_status_short": [" M README.md"],
            "changed_files": [{"path": "README.md", "status": "M"}],
        },
    )
    append_jsonl(
        session / "command_events.jsonl",
        {
            "timestamp_utc": "2026-05-31T00:00:02Z",
            "session_id": "s1",
            "tool_name": "Bash",
            "command_preview": '"pytest"',
            "stdout_preview": '"secret output"',
            "stderr_preview": 'null',
            "exit_code_if_available": 0,
            "looks_like_test_command": True,
            "looks_like_git_command": False,
            "looks_like_destructive_command": False,
        },
    )
    append_jsonl(
        session / "document_change_events.jsonl",
        {
            "timestamp_utc": "2026-05-31T00:00:03Z",
            "path": "README.md",
            "extension": ".md",
            "exists": True,
            "line_count": 10,
            "line_delta_if_available": 2,
            "heading_count": 1,
            "heading_outline_preview": ["# Title"],
            "contains_process_terms": False,
            "contains_artifact_paths": False,
            "contains_run_ids": False,
            "contains_checkpoint_refs": False,
        },
    )
    write_json(
        session / "stop_event.json",
        {
            "timestamp_utc": "2026-05-31T00:00:04Z",
            "session_id": "s1",
            "turn_id": "t2",
            "hook_event_name": "Stop",
            "cwd": str(session.parent),
            "repo_root": str(session.parent),
            "git_available": True,
            "git_error": None,
            "stop_payload_preview": '{"session_id":"s1"}',
            "changed_files": [
                {"path": "README.md", "status": "M"},
                {"path": "artifacts/process_observer/sessions/s1/post_tool_use_events.jsonl", "status": "??"},
            ],
            "document_changes": [],
            "trigger_score": 7,
            "trigger_reasons": ["reason from stop"],
            "would_trigger_persistence": True,
            "observer_error_if_any": None,
        },
    )
    write_json(session / "trigger_summary.json", {"score": 8, "would_trigger_persistence": True, "reasons": ["reason from summary"]})


def test_builds_persistence_request_from_complete_session(tmp_path: Path) -> None:
    session = make_session(tmp_path)
    write_complete_session(session)

    result = build_request_from_session_dir(session)
    request = result["request"]

    assert Path(result["output_path"]).name == "persistence_request.json"
    assert request["schema_version"] == "hook-request.v0"
    assert request["session"]["session_id"] == "s1"
    assert request["session"]["turn_ids"] == ["t1", "t2"]
    assert request["git"]["status_short"] == [" M README.md"]
    assert request["trigger"] == {"score": 8, "would_trigger_persistence": True, "reasons": ["reason from summary"], "advisory": True}
    assert request["request_summary"]["changed_file_count"] == 1
    assert request["request_summary"]["document_change_count"] == 1
    assert request["request_summary"]["command_count"] == 1
    assert request["request_summary"]["test_command_count"] == 1
    assert request["privacy"] == {"preview_policy": "metadata_only", "previews_included": False}
    assert request["git"]["changed_files"][1]["observer_owned"] is True
    request_text = json.dumps(request)
    assert "secret output" not in request_text
    assert "tool_response_preview" not in request_text
    assert "stdout_preview" not in request_text


def test_tolerates_missing_optional_artifacts(tmp_path: Path) -> None:
    session = make_session(tmp_path, "minimal")
    write_json(session / "trigger_summary.json", {"score": 0, "would_trigger_persistence": False, "reasons": []})

    request = build_request_from_session_dir(session)["request"]

    assert request["session"]["session_id"] == "minimal"
    assert request["commands"] == []
    assert request["documents"] == []
    assert request["request_summary"]["has_observer_errors"] is False


def test_records_malformed_jsonl_as_build_error(tmp_path: Path) -> None:
    session = make_session(tmp_path)
    (session / "post_tool_use_events.jsonl").write_text("{bad json\n", encoding="utf-8")

    request = build_request_from_session_dir(session)["request"]

    assert request["request_summary"]["has_observer_errors"] is True
    assert request["observer_errors"][0]["source"] == "request_builder"
    assert "malformed post_tool_use_events.jsonl line 1" in request["observer_errors"][0]["error"]


def test_uses_stop_event_as_final_session_state(tmp_path: Path) -> None:
    session = make_session(tmp_path)
    append_jsonl(session / "post_tool_use_events.jsonl", {"session_id": "s1", "turn_id": "early", "cwd": "early-cwd", "repo_root": "early-root"})
    write_json(session / "stop_event.json", {"session_id": "s1", "turn_id": "final", "cwd": "final-cwd", "repo_root": "final-root"})

    request = build_request_from_session_dir(session)["request"]

    assert request["session"]["cwd"] == "final-cwd"
    assert request["session"]["repo_root"] == "final-root"
    assert request["session"]["turn_ids"] == ["early", "final"]


def test_cli_builds_by_session_dir(tmp_path: Path) -> None:
    session = make_session(tmp_path)
    write_complete_session(session)

    result = subprocess.run(
        [sys.executable, "-m", "agent_worktrace.cli.main", "build-request", "--session-dir", str(session)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.strip().endswith("persistence_request.json")
    assert (session / "persistence_request.json").exists()


def test_cli_builds_by_session_from_repo_root(tmp_path: Path) -> None:
    subprocess.run(["git", "init"], cwd=str(tmp_path), check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    session = make_session(tmp_path, "by-session")
    write_complete_session(session)

    result = subprocess.run(
        [sys.executable, "-m", "agent_worktrace.cli.main", "build-request", "--session", "by-session"],
        cwd=str(tmp_path),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert result.returncode == 0
    assert (session / "persistence_request.json").exists()


def test_builder_does_not_modify_ledger(tmp_path: Path) -> None:
    ledger = tmp_path / "docs" / "work" / "ledger.md"
    ledger.parent.mkdir(parents=True)
    ledger.write_text("ledger\n", encoding="utf-8")
    session = make_session(tmp_path)
    write_complete_session(session)

    build_request_from_session_dir(session)

    assert ledger.read_text(encoding="utf-8") == "ledger\n"
