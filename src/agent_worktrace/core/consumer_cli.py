from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

from agent_worktrace.core.git_state import detect_repo_root
from agent_worktrace.core.json_io import read_jsonl, utc_now_iso
from agent_worktrace.core.request_builder import REQUEST_FILE_NAME, build_request_from_session_dir
from agent_worktrace.hooks.post_tool_observer import observe
from agent_worktrace.hooks.stop_observer import observe_stop

IGNORE_ENTRY = "artifacts/process_observer/"
TEMPLATE_RESOURCE = "codex_hooks.json"
PROCESS_TEMPLATE_FILES = {
    "AGENTS.md": "AGENTS.md",
    "docs/work/agent_process_note.md": "agent_process_note.md",
    "docs/work/ledger.md": "ledger.md",
    "docs/work/traces/index.md": "trace_index.md",
}


@dataclass(frozen=True)
class InitResult:
    hooks_path: Path
    gitignore_path: Path
    hooks_action: str
    gitignore_action: str


@dataclass(frozen=True)
class ProcessInitResult:
    root: Path
    file_actions: list[tuple[str, str]]
    directories: list[Path]


@dataclass(frozen=True)
class SmokeResult:
    session_id: str
    session_dir: Path
    request_path: Path
    trigger_score: int | str


def target_root(cwd: str | Path | None = None) -> Path:
    base = Path(cwd).expanduser().resolve() if cwd else Path.cwd().resolve()
    repo_root, _available, _error = detect_repo_root(base)
    return repo_root


def sessions_root(root: Path) -> Path:
    return root / "artifacts" / "process_observer" / "sessions"


def install_codex_hooks(root: str | Path | None = None, force: bool = False) -> InitResult:
    repo_root = target_root(root)
    codex_dir = repo_root / ".codex"
    hooks_path = codex_dir / "hooks.json"
    gitignore_path = repo_root / ".gitignore"

    if hooks_path.exists() and not force:
        raise FileExistsError(f"{hooks_path} already exists; rerun with --force to overwrite")

    codex_dir.mkdir(parents=True, exist_ok=True)
    template_text = read_template_text()
    hooks_action = "updated" if hooks_path.exists() else "created"
    hooks_path.write_text(template_text, encoding="utf-8")

    gitignore_action = ensure_gitignore_entry(gitignore_path)
    return InitResult(hooks_path=hooks_path, gitignore_path=gitignore_path, hooks_action=hooks_action, gitignore_action=gitignore_action)


def install_process_docs(root: str | Path | None = None, force: bool = False) -> ProcessInitResult:
    repo_root = target_root(root)
    existing = [relative for relative in PROCESS_TEMPLATE_FILES if (repo_root / relative).exists()]
    if existing and not force:
        names = ", ".join(existing)
        raise FileExistsError(f"process files already exist: {names}; rerun with --force to overwrite managed files")

    actions: list[tuple[str, str]] = []
    for relative, resource_name in PROCESS_TEMPLATE_FILES.items():
        path = repo_root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        action = "updated" if path.exists() else "created"
        path.write_text(read_template_text(resource_name), encoding="utf-8")
        actions.append((action, str(path)))

    workstreams = repo_root / "docs" / "work" / "workstreams"
    workstreams.mkdir(parents=True, exist_ok=True)
    return ProcessInitResult(root=repo_root, file_actions=actions, directories=[workstreams])


def read_template_text(resource_name: str = TEMPLATE_RESOURCE) -> str:
    return resources.files("agent_worktrace.templates").joinpath(resource_name).read_text(encoding="utf-8")


def ensure_gitignore_entry(path: Path) -> str:
    if path.exists():
        text = path.read_text(encoding="utf-8")
    else:
        text = ""
    lines = text.splitlines()
    if IGNORE_ENTRY in lines:
        return "unchanged"
    prefix = text
    if prefix and not prefix.endswith("\n"):
        prefix += "\n"
    path.write_text(prefix + IGNORE_ENTRY + "\n", encoding="utf-8")
    return "updated" if text else "created"


def run_smoke(root: str | Path | None = None, session_id: str | None = None) -> SmokeResult:
    repo_root = target_root(root)
    smoke_id = session_id or "smoke-" + utc_now_iso().replace(":", "").replace("-", "").replace(".", "").replace("Z", "")
    payload = {
        "session_id": smoke_id,
        "turn_id": "smoke-turn-1",
        "tool_name": "Shell",
        "tool_use_id": "smoke-tool-1",
        "cwd": str(repo_root),
        "tool_input": {"command": "agent-worktrace synthetic smoke"},
        "tool_response": {"stdout": "synthetic smoke completed", "stderr": "", "exit_code": 0},
    }
    observe(payload)
    observe_stop({"session_id": smoke_id, "turn_id": "smoke-stop", "cwd": str(repo_root)})
    session_dir = sessions_root(repo_root) / smoke_id
    request = build_request_from_session_dir(session_dir)
    trigger = read_json_file(session_dir / "trigger_summary.json") or {}
    return SmokeResult(
        session_id=smoke_id,
        session_dir=session_dir,
        request_path=Path(request["output_path"]),
        trigger_score=trigger.get("score", "?"),
    )


def list_session_summaries(root: str | Path | None = None) -> list[dict[str, Any]]:
    root_path = target_root(root)
    sessions = sessions_root(root_path)
    if not sessions.exists():
        return []
    summaries: list[dict[str, Any]] = []
    for session_dir in sorted(item for item in sessions.iterdir() if item.is_dir()):
        trigger = read_json_file(session_dir / "trigger_summary.json") or {}
        artifact_count = sum(1 for item in session_dir.iterdir() if item.is_file())
        summaries.append(
            {
                "session_id": session_dir.name,
                "artifact_count": artifact_count,
                "trigger_score": trigger.get("score", "?"),
                "request_present": (session_dir / REQUEST_FILE_NAME).exists(),
            }
        )
    return summaries


def inspect_session(session_id: str, root: str | Path | None = None) -> dict[str, Any]:
    root_path = target_root(root)
    session_dir = sessions_root(root_path) / session_id
    if not session_dir.exists() or not session_dir.is_dir():
        raise FileNotFoundError(f"session not found: {session_id}")

    request_path = session_dir / REQUEST_FILE_NAME
    request = read_json_file(request_path)
    trigger = read_json_file(session_dir / "trigger_summary.json") or {}
    commands = read_jsonl(session_dir / "command_events.jsonl")
    documents = read_jsonl(session_dir / "document_change_events.jsonl")
    post_events = read_jsonl(session_dir / "post_tool_use_events.jsonl")
    stop_event = read_json_file(session_dir / "stop_event.json") or {}
    changed_files = stop_event.get("changed_files")
    if not isinstance(changed_files, list) and post_events:
        changed_files = post_events[-1].get("changed_files")
    if not isinstance(changed_files, list) and request:
        changed_files = request.get("git", {}).get("changed_files")
    if not isinstance(changed_files, list):
        changed_files = []

    observer_errors = []
    if request and isinstance(request.get("observer_errors"), list):
        observer_errors = request["observer_errors"]
    else:
        for event in post_events:
            if event.get("observer_error_if_any"):
                observer_errors.append(event["observer_error_if_any"])
        if stop_event.get("observer_error_if_any"):
            observer_errors.append(stop_event["observer_error_if_any"])

    return {
        "session_id": session_id,
        "session_dir": str(session_dir),
        "changed_file_count": len(changed_files),
        "command_count": len(commands),
        "document_change_count": len(documents),
        "trigger_score": trigger.get("score", "?"),
        "request_present": request_path.exists(),
        "request_path": str(request_path),
        "observer_error_count": len(observer_errors),
    }


def read_json_file(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return parsed if isinstance(parsed, dict) else None


def copy_template_to_root_template(root_template: Path) -> None:
    """Test helper for keeping the installed resource aligned with the repo template."""
    root_template.parent.mkdir(parents=True, exist_ok=True)
    with resources.files("agent_worktrace.templates").joinpath(TEMPLATE_RESOURCE).open("rb") as source:
        with root_template.open("wb") as target:
            shutil.copyfileobj(source, target)
