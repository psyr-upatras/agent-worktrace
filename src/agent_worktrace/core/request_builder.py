from __future__ import annotations

import json
from pathlib import Path
from typing import Any, TypedDict

from agent_worktrace.core.git_state import detect_repo_root
from agent_worktrace.core.json_io import utc_now_iso, write_json

SCHEMA_VERSION = "hook-request.v0"
REQUEST_FILE_NAME = "persistence_request.json"
OBSERVER_ARTIFACT_PREFIX = "artifacts/process_observer/"


class BuildResult(TypedDict):
    request: dict[str, Any]
    output_path: str


def build_request_from_session_dir(session_dir: str | Path, write: bool = True) -> BuildResult:
    session_path = Path(session_dir).expanduser().resolve()
    build_errors: list[str] = []
    artifacts = read_session_artifacts(session_path, build_errors)
    request = build_request(session_path, artifacts, build_errors)
    output_path = session_path / REQUEST_FILE_NAME
    if write:
        write_json(output_path, request)
    return {"request": request, "output_path": str(output_path)}


def build_request_from_session(session_id: str, cwd: str | Path | None = None, write: bool = True) -> BuildResult:
    base = Path(cwd).expanduser().resolve() if cwd else Path.cwd().resolve()
    repo_root, _git_available, _git_error = detect_repo_root(base)
    session_dir = repo_root / "artifacts" / "process_observer" / "sessions" / session_id
    return build_request_from_session_dir(session_dir, write=write)


def read_session_artifacts(session_dir: Path, build_errors: list[str]) -> dict[str, Any]:
    return {
        "post_tool_use_events": read_jsonl(session_dir / "post_tool_use_events.jsonl", build_errors),
        "changed_files_snapshots": read_jsonl(session_dir / "changed_files_snapshots.jsonl", build_errors),
        "command_events": read_jsonl(session_dir / "command_events.jsonl", build_errors),
        "document_change_events": read_jsonl(session_dir / "document_change_events.jsonl", build_errors),
        "stop_event": read_json_file(session_dir / "stop_event.json", build_errors),
        "trigger_summary": read_json_file(session_dir / "trigger_summary.json", build_errors),
    }


def read_json_file(path: Path, build_errors: list[str]) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        build_errors.append(f"could not read {path.name}: {exc}")
        return None
    if not isinstance(parsed, dict):
        build_errors.append(f"{path.name} did not contain a JSON object")
        return None
    return parsed


def read_jsonl(path: Path, build_errors: list[str]) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        build_errors.append(f"could not read {path.name}: {exc}")
        return records
    for index, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError as exc:
            build_errors.append(f"malformed {path.name} line {index}: {exc}")
            continue
        if isinstance(parsed, dict):
            records.append(parsed)
        else:
            build_errors.append(f"{path.name} line {index} did not contain a JSON object")
    return records


def build_request(session_dir: Path, artifacts: dict[str, Any], build_errors: list[str]) -> dict[str, Any]:
    post_events: list[dict[str, Any]] = artifacts["post_tool_use_events"]
    stop_event: dict[str, Any] | None = artifacts["stop_event"]
    trigger_summary: dict[str, Any] | None = artifacts["trigger_summary"]
    command_events: list[dict[str, Any]] = artifacts["command_events"]
    document_events: list[dict[str, Any]] = artifacts["document_change_events"]
    snapshots: list[dict[str, Any]] = artifacts["changed_files_snapshots"]

    session_record = stop_event or last(post_events) or {}
    final_snapshot = last(snapshots) or {}
    changed_files = collect_changed_files(stop_event, post_events, final_snapshot)
    changed_files = [mark_observer_artifact(item) for item in changed_files]
    user_changed_files = [item for item in changed_files if not item.get("observer_owned")]
    documents = [sanitize_document_event(item) for item in document_events]
    commands = [sanitize_command_event(item) for item in command_events]
    observer_errors = collect_observer_errors(post_events, stop_event, build_errors)
    trigger = trigger_from_artifacts(trigger_summary, stop_event)

    return {
        "schema_version": SCHEMA_VERSION,
        "created_at_utc": utc_now_iso(),
        "session": {
            "session_id": session_record.get("session_id") or infer_session_id(session_dir),
            "turn_ids": sorted(collect_turn_ids(post_events, stop_event)),
            "cwd": session_record.get("cwd"),
            "repo_root": session_record.get("repo_root") or final_snapshot.get("repo_root"),
            "artifact_dir": str(session_dir),
        },
        "source_artifacts": source_artifacts(session_dir),
        "git": {
            "available": session_record.get("git_available", final_snapshot.get("git_available")),
            "error": session_record.get("git_error"),
            "status_short": session_record.get("git_status_short", final_snapshot.get("git_status_short", [])),
            "changed_files": changed_files,
        },
        "commands": commands,
        "documents": documents,
        "trigger": {
            "score": trigger.get("score", 0),
            "would_trigger_persistence": trigger.get("would_trigger_persistence", False),
            "reasons": trigger.get("reasons", []),
            "advisory": True,
        },
        "observer_errors": observer_errors,
        "privacy": {
            "preview_policy": "metadata_only",
            "previews_included": False,
        },
        "request_summary": {
            "changed_file_count": len(user_changed_files),
            "document_change_count": len(documents),
            "command_count": len(commands),
            "test_command_count": sum(1 for item in commands if item.get("looks_like_test_command")),
            "has_observer_errors": bool(observer_errors),
            "recommended_next_step": "Review request artifact; no persistence action was run.",
        },
    }


def last(records: list[dict[str, Any]]) -> dict[str, Any] | None:
    return records[-1] if records else None


def infer_session_id(session_dir: Path) -> str:
    return session_dir.name or "unknown-session"


def source_artifacts(session_dir: Path) -> dict[str, str | None]:
    names = {
        "post_tool_use_events": "post_tool_use_events.jsonl",
        "stop_event": "stop_event.json",
        "changed_files_snapshots": "changed_files_snapshots.jsonl",
        "command_events": "command_events.jsonl",
        "document_change_events": "document_change_events.jsonl",
        "trigger_summary": "trigger_summary.json",
    }
    return {key: str(session_dir / name) if (session_dir / name).exists() else None for key, name in names.items()}


def collect_changed_files(
    stop_event: dict[str, Any] | None,
    post_events: list[dict[str, Any]],
    final_snapshot: dict[str, Any],
) -> list[dict[str, Any]]:
    source = None
    if stop_event and isinstance(stop_event.get("changed_files"), list):
        source = stop_event["changed_files"]
    elif isinstance(final_snapshot.get("changed_files"), list):
        source = final_snapshot["changed_files"]
    elif post_events and isinstance(post_events[-1].get("changed_files"), list):
        source = post_events[-1]["changed_files"]
    else:
        source = []
    return [dict(item) for item in source if isinstance(item, dict)]


def mark_observer_artifact(item: dict[str, Any]) -> dict[str, Any]:
    path = normalize_path(str(item.get("path", "")))
    item["path"] = path
    item["observer_owned"] = path == "artifacts/process_observer" or path.startswith(OBSERVER_ARTIFACT_PREFIX)
    return item


def normalize_path(path: str) -> str:
    return path.replace("\\", "/").strip().lstrip("./")


def sanitize_command_event(item: dict[str, Any]) -> dict[str, Any]:
    allowed = {
        "timestamp_utc",
        "session_id",
        "tool_name",
        "exit_code_if_available",
        "looks_like_test_command",
        "looks_like_git_command",
        "looks_like_destructive_command",
    }
    return {key: item.get(key) for key in allowed if key in item}


def sanitize_document_event(item: dict[str, Any]) -> dict[str, Any]:
    allowed = {
        "timestamp_utc",
        "path",
        "extension",
        "exists",
        "line_count",
        "line_delta_if_available",
        "heading_count",
        "heading_outline_preview",
        "contains_process_terms",
        "contains_artifact_paths",
        "contains_run_ids",
        "contains_checkpoint_refs",
    }
    sanitized = {key: item.get(key) for key in allowed if key in item}
    if "path" in sanitized:
        sanitized["path"] = normalize_path(str(sanitized["path"]))
    return sanitized


def collect_observer_errors(
    post_events: list[dict[str, Any]],
    stop_event: dict[str, Any] | None,
    build_errors: list[str],
) -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    for event in post_events:
        error = event.get("observer_error_if_any")
        if error:
            errors.append({"source": "post_tool_use_events", "error": str(error)})
    if stop_event and stop_event.get("observer_error_if_any"):
        errors.append({"source": "stop_event", "error": str(stop_event["observer_error_if_any"])})
    for error in build_errors:
        errors.append({"source": "request_builder", "error": error})
    return errors


def trigger_from_artifacts(trigger_summary: dict[str, Any] | None, stop_event: dict[str, Any] | None) -> dict[str, Any]:
    if trigger_summary:
        return trigger_summary
    if stop_event:
        return {
            "score": stop_event.get("trigger_score", 0),
            "would_trigger_persistence": stop_event.get("would_trigger_persistence", False),
            "reasons": stop_event.get("trigger_reasons", []),
        }
    return {"score": 0, "would_trigger_persistence": False, "reasons": []}


def collect_turn_ids(post_events: list[dict[str, Any]], stop_event: dict[str, Any] | None) -> set[str]:
    turn_ids: set[str] = set()
    for event in post_events:
        turn_id = event.get("turn_id")
        if turn_id:
            turn_ids.add(str(turn_id))
    if stop_event and stop_event.get("turn_id"):
        turn_ids.add(str(stop_event["turn_id"]))
    return turn_ids
