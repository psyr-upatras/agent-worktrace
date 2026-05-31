from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any


def _run_git(cwd: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=10,
        check=False,
    )


def detect_repo_root(cwd: str | Path) -> tuple[Path, bool, str | None]:
    path = Path(cwd).expanduser()
    if not path.exists() or not path.is_dir():
        path = Path.cwd()
    try:
        result = _run_git(path, ["rev-parse", "--show-toplevel"])
    except (OSError, subprocess.TimeoutExpired) as exc:
        return path.resolve(), False, str(exc)
    if result.returncode != 0:
        return path.resolve(), False, result.stderr.strip() or "not a git repository"
    return Path(result.stdout.strip()).resolve(), True, None


def git_status_short(repo_root: Path) -> list[str]:
    try:
        result = _run_git(repo_root, ["status", "--short"])
    except (OSError, subprocess.TimeoutExpired):
        return []
    if result.returncode != 0:
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def parse_status_line(line: str) -> dict[str, Any]:
    status = line[:2]
    raw_path = line[3:] if len(line) > 3 else ""
    if " -> " in raw_path:
        raw_path = raw_path.split(" -> ", 1)[1]
    path = raw_path.strip().strip('"').replace("\\", "/")
    return {
        "path": path,
        "status": status.strip() or status,
        "is_untracked": status == "??",
        "is_new": status == "??" or "A" in status,
    }


def changed_files(repo_root: Path, git_available: bool = True) -> list[dict[str, Any]]:
    if not git_available:
        return []
    return [parse_status_line(line) for line in git_status_short(repo_root)]


def line_deltas(repo_root: Path, git_available: bool = True) -> dict[str, int]:
    if not git_available:
        return {}
    try:
        result = _run_git(repo_root, ["diff", "--numstat", "HEAD", "--"])
    except (OSError, subprocess.TimeoutExpired):
        return {}
    if result.returncode != 0:
        result = _run_git(repo_root, ["diff", "--numstat", "--"])
    deltas: dict[str, int] = {}
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        added, deleted, path = parts[0], parts[1], parts[2]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        try:
            delta = (0 if added == "-" else int(added)) + (0 if deleted == "-" else int(deleted))
        except ValueError:
            continue
        deltas[path.replace("\\", "/")] = delta
    return deltas


def snapshot(cwd: str | Path) -> dict[str, Any]:
    repo_root, git_available, error = detect_repo_root(cwd)
    files = changed_files(repo_root, git_available)
    return {
        "repo_root": str(repo_root),
        "git_available": git_available,
        "git_error": error,
        "git_status_short": git_status_short(repo_root) if git_available else [],
        "changed_files": files,
        "line_deltas": line_deltas(repo_root, git_available),
    }
