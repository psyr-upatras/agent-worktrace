# CONSUMER-001 Consumer Quickstart CLI

## Accepted plan

Add a practical onboarding layer over the existing HOOK-001 observer and HOOK-002 request builder.

A new user in a fresh repo should be able to run:

```bash
agent-worktrace init-codex
agent-worktrace smoke
agent-worktrace sessions
agent-worktrace inspect --session <session_id>
agent-worktrace build-request --session <session_id>
```

This is consumer-facing CLI polish only. It does not add persistence dispatch, background agents, MCP, graph storage, plugin packaging, semantic classification, or automatic ledger updates.

## Implementation boundary

Add CLI subcommands:

- `init-codex`
- `smoke`
- `sessions`
- `inspect --session <session_id>`

Keep the existing `build-request` command.

All commands operate relative to the current git repo root when available; otherwise relative to the current working directory.

`init-codex` copies the installed package template using package resources, creates `.codex/hooks.json`, adds `artifacts/process_observer/` to `.gitignore` idempotently, refuses to overwrite hooks unless `--force` is passed, and overwrites only `.codex/hooks.json` when forced.

`smoke` feeds synthetic hook payloads directly into the existing observer functions. It does not invoke external tools or shell commands. It creates observer artifacts, a trigger summary, and `persistence_request.json`.

`sessions` lists generated session directories and exits successfully when none exist.

`inspect --session` summarizes one session in plain language, exits nonzero for a missing session, and points to `build-request` when a request has not been built.

## Test plan

Verify:

- `init-codex` create, idempotent `.gitignore`, refusal, and `--force` behavior
- `smoke` creates observer artifacts and `persistence_request.json`
- `sessions` empty and populated output
- `inspect` existing and missing session behavior
- compact stdout and nonzero failure exits
- existing `build-request` tests still pass
- `python -m pytest` passes

## Embedded trace

2026-05-31: Accepted implementation request received. Persisted this workstream document before package edits, per the approved-plan persistence rule.

2026-05-31: Implemented consumer CLI support with standard-library package resources and synthetic smoke orchestration. Added `init-codex`, `smoke`, `sessions`, and `inspect` subcommands while preserving `build-request`. Updated README quickstart around the consumer flow.

2026-05-31: Added CLI tests for hook initialization, overwrite behavior, `.gitignore` idempotence, smoke output, sessions listing, inspect summaries, missing-session failure, and package-template parity.

## Embedded closure

Boundary/result:
CONSUMER-001 is implemented as an onboarding CLI layer over HOOK-001 and HOOK-002. It initializes Codex hooks from the installed package template, runs synthetic smoke sessions, lists sessions, and inspects sessions. It does not dispatch persistence requests, update ledgers from package code, run background agents, package a plugin, or add semantic interpretation.

Evidence:

- `src/agent_worktrace/cli/main.py`
- `src/agent_worktrace/core/consumer_cli.py`
- `src/agent_worktrace/templates/codex_hooks.json`
- `tests/test_consumer_cli.py`
- `tests/test_templates_and_docs.py`
- `README.md`

Verification:

- `python -m pytest tests/test_consumer_cli.py tests/test_doc_signals.py tests/test_git_state.py tests/test_hook_payloads.py tests/test_outputs.py tests/test_request_builder.py tests/test_templates_and_docs.py tests/test_trigger_score.py` -> 43 passed
- Manual temp-repo smoke: `agent-worktrace init-codex`, `agent-worktrace smoke`, `agent-worktrace sessions`, and `agent-worktrace inspect --session <session_id>` succeeded; `.codex/hooks.json`, `.gitignore`, observer artifacts, and `persistence_request.json` were created; temp `docs/work/ledger.md` remained unchanged.

Deferred:

- HOOK-002 request artifact review
- Persistence/steward interpretation
- Plugin packaging
- MCP / graph backend

Next action:
Review generated HOOK-002 request artifacts before designing any persistence/steward agent.
