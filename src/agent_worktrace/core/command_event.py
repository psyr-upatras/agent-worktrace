from __future__ import annotations

import re
from typing import Any

from agent_worktrace.core.json_io import compact_preview

COMMAND_TOOL_NAMES = {"bash", "shell"}
TEST_RE = re.compile(r"\b(pytest|tox|nox|unittest|npm\s+test|pnpm\s+test|yarn\s+test|cargo\s+test|go\s+test|dotnet\s+test)\b", re.IGNORECASE)
GIT_RE = re.compile(r"(^|\s)git\s+", re.IGNORECASE)
DESTRUCTIVE_RE = re.compile(r"\b(rm\s+-rf|remove-item\b.*\s-recurse|del\s+/[sq]|git\s+reset\s+--hard|git\s+clean\s+-fd)\b", re.IGNORECASE)


def command_event_if_any(payload: dict[str, Any]) -> dict[str, Any] | None:
    tool_name = str(payload.get("tool_name", ""))
    if tool_name.lower() not in COMMAND_TOOL_NAMES and "command" not in payload.get("tool_input", {}):
        return None
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    tool_response = payload.get("tool_response") if isinstance(payload.get("tool_response"), dict) else {}
    command = tool_input.get("command", "")
    stdout = first_present(tool_response, ("stdout", "output", "text"))
    stderr = first_present(tool_response, ("stderr", "error"))
    exit_code = first_present(tool_response, ("exit_code", "exitCode", "status"))
    command_text = str(command)
    return {
        "tool_name": tool_name,
        "command_preview": compact_preview(command_text),
        "exit_code_if_available": exit_code,
        "stdout_preview": compact_preview(stdout),
        "stderr_preview": compact_preview(stderr),
        "looks_like_test_command": bool(TEST_RE.search(command_text)),
        "looks_like_git_command": bool(GIT_RE.search(command_text)),
        "looks_like_destructive_command": bool(DESTRUCTIVE_RE.search(command_text)),
    }


def first_present(mapping: dict[str, Any], keys: tuple[str, ...]) -> Any:
    for key in keys:
        if key in mapping:
            return mapping[key]
    return None
