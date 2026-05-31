# Work Ledger

## Current focus

HOOK-002 local persistence-request schema and builder are implemented and verified. CONSUMER-001 quickstart CLI is implemented and verified. Next focus: review generated HOOK-002 request artifacts before designing any persistence/steward agent.

## Recent boundary decisions

- Bootstrap process docs accepted: `AGENTS.md`, `docs/work/agent_process_note.md`, and this ledger exist.
- AGENT-DOCS-001 completed and verified: working-agent documentation refined around durable local traces.
- Additional workstream folders and local workstream indexes are deferred until evidence shows they are needed.
- HOOK-001 completed and verified: deterministic observer records PostToolUse/Stop payloads, git state, changed files, command events, document signals, and logged-only trigger scores without hook-driven ledger updates.
- HOOK-001 review completed and rerun on 2026-05-25: artifacts remain sufficient to design HOOK-002, with risks around observer-owned artifact noise, lossy git status parsing, advisory trigger scores, preview privacy, and test gaps carried forward.
- HOOK-001 hook-observer workstream reconciled on 2026-05-25 against the current repo state; boundary and next action remain unchanged, verification is `python -m pytest` -> 28 passed.
- HOOK-002 completed and verified on 2026-05-31: local `persistence_request.json` builder produces versioned metadata-only request artifacts without dispatch or ledger-writing behavior.
- CONSUMER-001 completed and verified on 2026-05-31: quickstart CLI commands initialize Codex hooks, run synthetic smoke sessions, list sessions, and inspect session summaries without dispatch or ledger-writing behavior.
- PROCESS-GUARD-001 encoded the authorization gate and record hierarchy; see `docs/work/traces/process-guard-001-authorization-and-record-hierarchy.md`.
- PROCESS-LANGUAGE-001 pinned project ledger / workstream / embedded trace / embedded closure / trace note vocabulary; see `docs/work/agent_process_note.md` and `docs/work/traces/process-guard-001-authorization-and-record-hierarchy.md`.

## Deferred major work

- HOOK-002 request artifact review
- Background persistence agent
- Ledger update automation
- Codex plugin packaging
- MCP / graph backend
- Additional workstream folders / local workstream indexes
- Canonical reference promotion - deferred; see `docs/work/traces/canonical-reference-promotion-note.md`.

## Workstream index

| Workstream | Current boundary | Next action | Evidence |
|---|---|---|---|
| working-agent-process | PROCESS-LANGUAGE-001 completed and process vocabulary pinned | Use process docs while developing HOOK workstreams; next process cleanup should persist the accepted plan before edits | `docs/work/workstreams/agent-process/process-language-001-workstream-and-embedded-trace-vocabulary.md`; `AGENTS.md`; `docs/work/agent_process_note.md`; `docs/work/ledger.md` |
| hook-observer | HOOK-001 observer, HOOK-002 request builder, and CONSUMER-001 quickstart CLI implemented and verified | Review generated HOOK-002 request artifacts before designing any persistence/steward agent | `docs/work/workstreams/hook-observer/index.md`; `docs/work/workstreams/hook-observer/hook-001-review.md`; `docs/work/workstreams/hook-observer/hook-002-persistence-request-schema-plan.md`; `docs/work/workstreams/hook-observer/consumer-001-consumer-quickstart-cli.md`; `README.md`; `src/agent_worktrace/`; `tests/`; `templates/codex_hooks.json`; manual smoke completed, artifacts local/ignored |
| persistence-agent | Deferred | Wait for HOOK-002 request artifact review | `docs/work/workstreams/hook-observer/hook-002-persistence-request-schema-plan.md` |
| plugin-packaging | Deferred | Wait until package hooks work locally | - |
