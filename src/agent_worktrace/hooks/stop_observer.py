from __future__ import annotations

import json
import sys
from typing import Any

from agent_worktrace.core.doc_signals import document_changes
from agent_worktrace.core.git_state import snapshot
from agent_worktrace.core.json_io import compact_preview, read_json_from_stdin, read_jsonl, utc_now_iso, write_json
from agent_worktrace.core.paths import observation_root, payload_cwd, session_id
from agent_worktrace.core.trigger_score import compute_trigger_score


def observe_stop(payload: dict[str, Any], observer_error: str | None = None) -> dict[str, Any]:
    cwd = payload_cwd(payload)
    root_dir, repo_root, git_available, git_error = observation_root(payload)
    git = snapshot(cwd)
    docs = document_changes(repo_root, git["changed_files"], git["line_deltas"])
    prior_commands = read_jsonl(root_dir / "command_events.jsonl")
    trigger = compute_trigger_score(git["changed_files"], docs, prior_commands)
    stop_event = {
        "timestamp_utc": utc_now_iso(),
        "session_id": session_id(payload),
        "turn_id": payload.get("turn_id"),
        "hook_event_name": payload.get("hook_event_name", "Stop"),
        "cwd": str(cwd),
        "repo_root": str(repo_root),
        "git_available": git_available,
        "git_error": git_error,
        "stop_payload_preview": compact_preview(payload),
        "changed_files": git["changed_files"],
        "document_changes": docs,
        "commands_observed": len(prior_commands),
        "test_commands_observed": sum(1 for event in prior_commands if event.get("looks_like_test_command")),
        "trigger_score": trigger["score"],
        "trigger_reasons": trigger["reasons"],
        "would_trigger_persistence": trigger["would_trigger_persistence"],
        "recommended_next_step": "Review observation artifacts; no persistence action was run.",
        "observer_error_if_any": observer_error,
    }
    write_json(root_dir / "stop_event.json", stop_event)
    write_json(root_dir / "trigger_summary.json", trigger)
    return stop_event


def main() -> int:
    payload, error, _raw = read_json_from_stdin()
    observe_stop(payload, error)
    sys.stdout.write(json.dumps({"continue": True, "suppressOutput": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
