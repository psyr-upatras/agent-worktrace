from __future__ import annotations

from pathlib import Path
from typing import Any

from agent_worktrace.core.git_state import detect_repo_root


def payload_cwd(payload: dict[str, Any]) -> Path:
    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd.strip():
        path = Path(cwd).expanduser()
        if path.exists() and path.is_dir():
            return path.resolve()
    return Path.cwd().resolve()


def session_id(payload: dict[str, Any]) -> str:
    value = payload.get("session_id")
    if isinstance(value, str) and value.strip():
        return safe_path_part(value.strip())
    return "unknown-session"


def safe_path_part(value: str) -> str:
    safe = "".join(char if char.isalnum() or char in ("-", "_", ".") else "_" for char in value)
    return safe or "unknown-session"


def observation_root(payload: dict[str, Any]) -> tuple[Path, Path, bool, str | None]:
    cwd = payload_cwd(payload)
    repo_root, git_available, git_error = detect_repo_root(cwd)
    return repo_root / "artifacts" / "process_observer" / "sessions" / session_id(payload), repo_root, git_available, git_error
