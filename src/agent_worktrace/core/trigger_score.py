from __future__ import annotations

from pathlib import Path
from typing import Any


def compute_trigger_score(
    changed_files: list[dict[str, Any]] | None = None,
    document_changes: list[dict[str, Any]] | None = None,
    command_events: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    changed_files = changed_files or []
    document_changes = document_changes or []
    command_events = command_events or []
    score = 0
    reasons: list[str] = []

    for item in changed_files:
        path = normalize(str(item.get("path", "")))
        if not path:
            continue
        ext = Path(path).suffix.lower()
        is_new = bool(item.get("is_new") or item.get("is_untracked"))

        if path == "docs/work/ledger.md":
            score += 5
            reasons.append("+5 docs/work/ledger.md changed")
        if path.startswith("docs/active/") and ext == ".md":
            score += 4
            reasons.append(f"+4 docs/active Markdown changed: {path}")
        if path.startswith("docs/work/") and ext == ".md":
            score += 4
            reasons.append(f"+4 docs/work Markdown changed: {path}")
        if is_new and path.startswith("docs/") and ext in {".md", ".mdx"}:
            score += 4
            reasons.append(f"+4 new Markdown file under docs: {path}")
        if generated_report_artifact(path):
            score += 3
            reasons.append(f"+3 generated report artifact changed: {path}")
        if path.startswith(("src/", "tests/", "apps/", "tools/")):
            score += 2
            reasons.append(f"+2 source/tests/apps/tools changed: {path}")

    for doc in document_changes:
        path = normalize(str(doc.get("path", "")))
        delta = doc.get("line_delta_if_available")
        if isinstance(delta, int) and delta >= 50:
            score += 3
            reasons.append(f"+3 Markdown line delta >= 50: {path}")
        if doc.get("contains_process_terms"):
            score += 2
            reasons.append(f"+2 process terms detected: {path}")
        if doc.get("contains_artifact_paths"):
            score += 1
            reasons.append(f"+1 generated artifact path detected: {path}")

    if any(event.get("looks_like_test_command") for event in command_events):
        score += 2
        reasons.append("+2 test command observed")

    return {
        "score": score,
        "would_trigger_persistence": score >= 5,
        "reasons": reasons,
    }


def normalize(path: str) -> str:
    return path.replace("\\", "/").strip().lstrip("./")


def generated_report_artifact(path: str) -> bool:
    normalized = normalize(path).lower()
    name = Path(normalized).name
    if not normalized.startswith("artifacts/"):
        return False
    if Path(normalized).suffix in {".md", ".json", ".csv"}:
        return True
    return any(term in name for term in ("report", "smoke", "baseline", "diagnostic", "summary"))
