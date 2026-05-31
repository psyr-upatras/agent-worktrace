from __future__ import annotations

import re
from pathlib import Path
from typing import Any

DOCUMENT_EXTENSIONS = {".md", ".mdx", ".txt", ".json", ".csv", ".toml", ".yaml", ".yml"}
PROCESS_TERMS = (
    "accepted",
    "boundary",
    "deferred",
    "next action",
    "verification",
    "evidence",
    "durable local trace",
)
ARTIFACT_PATH_RE = re.compile(r"(?:^|[\s`'\"])(artifacts[/\\][^\s`'\"]+)", re.IGNORECASE)
RUN_ID_RE = re.compile(r"\b(?:run|session)[-_]?[A-Za-z0-9]{4,}\b", re.IGNORECASE)
CHECKPOINT_RE = re.compile(r"\bcheckpoint(?:[-_ ]?[A-Za-z0-9]+)?\b", re.IGNORECASE)


def is_document_path(path: str | Path) -> bool:
    return Path(path).suffix.lower() in DOCUMENT_EXTENSIONS


def analyze_document(repo_root: Path, rel_path: str, line_delta: int | None = None) -> dict[str, Any]:
    normalized = rel_path.replace("\\", "/")
    path = repo_root / normalized
    exists = path.exists() and path.is_file()
    text = ""
    lines: list[str] = []
    if exists:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        lines = text.splitlines()
    headings = heading_outline(lines)
    lower = text.lower()
    return {
        "path": normalized,
        "extension": Path(normalized).suffix.lower(),
        "exists": exists,
        "line_count": len(lines) if exists else 0,
        "line_delta_if_available": line_delta,
        "heading_count": len(headings),
        "heading_outline_preview": headings[:10],
        "contains_process_terms": any(term in lower for term in PROCESS_TERMS),
        "contains_artifact_paths": bool(ARTIFACT_PATH_RE.search(text)),
        "contains_run_ids": bool(RUN_ID_RE.search(text)),
        "contains_checkpoint_refs": bool(CHECKPOINT_RE.search(text)),
    }


def heading_outline(lines: list[str]) -> list[str]:
    headings: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("#"):
            continue
        marker, _, title = stripped.partition(" ")
        if marker and set(marker) == {"#"} and title.strip():
            headings.append(stripped[:200])
    return headings


def document_changes(repo_root: Path, changed_files: list[dict[str, Any]], deltas: dict[str, int]) -> list[dict[str, Any]]:
    changes: list[dict[str, Any]] = []
    for item in changed_files:
        path = str(item.get("path", ""))
        if not path or not is_document_path(path):
            continue
        changes.append(analyze_document(repo_root, path, deltas.get(path)))
    return changes
