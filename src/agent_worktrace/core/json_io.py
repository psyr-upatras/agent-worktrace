from __future__ import annotations

import json
import re
import sys
from collections.abc import Mapping, Sequence
from typing import Any

DEFAULT_PREVIEW_LIMIT = 4000

SENSITIVE_KEY_RE = re.compile(
    r"(password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|credential|auth|bearer)",
    re.IGNORECASE,
)
INLINE_SECRET_RE = re.compile(
    r"(?i)\b([A-Z0-9_]*(?:TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|ACCESS_KEY)[A-Z0-9_]*)=([^\s;&]+)"
)
BEARER_RE = re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]+")


def utc_now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def read_json_from_stdin() -> tuple[dict[str, Any], str | None, str]:
    raw = sys.stdin.read()
    if not raw.strip():
        return {}, "missing stdin JSON", raw
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        return {}, f"malformed stdin JSON: {exc}", raw
    if not isinstance(parsed, dict):
        return {}, "stdin JSON must be an object", raw
    return parsed, None, raw


def redact_value(value: Any, parent_key: str | None = None) -> Any:
    if parent_key and SENSITIVE_KEY_RE.search(parent_key):
        return "[REDACTED]"
    if isinstance(value, Mapping):
        redacted: dict[str, Any] = {}
        for key, item in value.items():
            key_text = str(key)
            if SENSITIVE_KEY_RE.search(key_text):
                redacted[key_text] = "[REDACTED]"
            else:
                redacted[key_text] = redact_value(item, key_text)
        return redacted
    if isinstance(value, str):
        value = INLINE_SECRET_RE.sub(r"\1=[REDACTED]", value)
        value = BEARER_RE.sub("Bearer [REDACTED]", value)
        return value
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [redact_value(item, parent_key) for item in value]
    return value


def compact_preview(value: Any, limit: int = DEFAULT_PREVIEW_LIMIT) -> str:
    redacted = redact_value(value)
    try:
        text = json.dumps(redacted, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    except TypeError:
        text = str(redacted)
    if len(text) <= limit:
        return text
    suffix = f"...[truncated {len(text) - limit} chars]"
    keep = max(0, limit - len(suffix))
    return text[:keep] + suffix


def append_jsonl(path, record: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def write_json(path, record: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(record, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def read_jsonl(path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                parsed = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, dict):
                records.append(parsed)
    return records
