from __future__ import annotations

from typing import Any

from agent_worktrace.core.command_event import command_event_if_any
from agent_worktrace.core.doc_signals import document_changes
from agent_worktrace.core.git_state import snapshot
from agent_worktrace.core.json_io import append_jsonl, compact_preview, read_json_from_stdin, utc_now_iso, write_json
from agent_worktrace.core.paths import observation_root, payload_cwd, session_id
from agent_worktrace.core.trigger_score import compute_trigger_score


def build_event(payload: dict[str, Any], observer_error: str | None = None) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]], dict[str, Any] | None]:
    cwd = payload_cwd(payload)
    root_dir, repo_root, git_available, git_error = observation_root(payload)
    git = snapshot(cwd)
    docs = document_changes(repo_root, git["changed_files"], git["line_deltas"])
    command_event = command_event_if_any(payload)
    command_events = [command_event] if command_event else []
    trigger = compute_trigger_score(git["changed_files"], docs, command_events)
    event = {
        "timestamp_utc": utc_now_iso(),
        "session_id": session_id(payload),
        "turn_id": payload.get("turn_id"),
        "hook_event_name": payload.get("hook_event_name", "PostToolUse"),
        "tool_name": payload.get("tool_name"),
        "tool_use_id": payload.get("tool_use_id"),
        "cwd": str(cwd),
        "repo_root": str(repo_root),
        "git_available": git_available,
        "git_error": git_error,
        "tool_input_preview": compact_preview(payload.get("tool_input")),
        "tool_response_preview": compact_preview(payload.get("tool_response")),
        "git_status_short": git["git_status_short"],
        "changed_files": git["changed_files"],
        "document_changes": docs,
        "command_event_if_any": command_event,
        "observer_error_if_any": observer_error,
    }
    return event, trigger, docs, command_event


def observe(payload: dict[str, Any], observer_error: str | None = None) -> None:
    root_dir, _, _, _ = observation_root(payload)
    event, trigger, docs, command_event = build_event(payload, observer_error)
    append_jsonl(root_dir / "post_tool_use_events.jsonl", event)
    append_jsonl(
        root_dir / "changed_files_snapshots.jsonl",
        {
            "timestamp_utc": event["timestamp_utc"],
            "session_id": event["session_id"],
            "repo_root": event["repo_root"],
            "git_available": event["git_available"],
            "git_status_short": event["git_status_short"],
            "changed_files": event["changed_files"],
        },
    )
    for doc in docs:
        append_jsonl(root_dir / "document_change_events.jsonl", {"timestamp_utc": event["timestamp_utc"], **doc})
    if command_event:
        append_jsonl(root_dir / "command_events.jsonl", {"timestamp_utc": event["timestamp_utc"], "session_id": event["session_id"], **command_event})
    write_json(root_dir / "trigger_summary.json", trigger)


def main() -> int:
    payload, error, _raw = read_json_from_stdin()
    observe(payload, error)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
