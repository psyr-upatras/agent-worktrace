# Hook Observer Workstream

## Current boundary

HOOK-001 is implemented, verified, reviewed, and reconciled against the current repo state as deterministic Codex hook observability. HOOK-002 is implemented and verified as a local persistence-request schema plus builder. CONSUMER-001 is implemented and verified as a practical onboarding CLI layer over HOOK-001 and HOOK-002.

It records PostToolUse / Stop payloads, git state, changed files, command events, document signals, and logged-only trigger scores. The review found no blocker to HOOK-002 schema planning, but carried forward risks around observer-owned artifact noise, lossy git status parsing, advisory trigger scores, preview privacy, and test gaps.

It does not update ledgers, trigger persistence agents, define database-backed persistence schemas, package plugins, or implement graph/MCP backends.

## Lineage

- Bootstrap process docs established working-agent rules.
- AGENT-DOCS-001 refined durable local trace / thin ledger behavior.
- HOOK-001 implemented the first deterministic observer layer.
- HOOK-002 implemented a local metadata-only persistence-request builder.
- CONSUMER-001 added quickstart commands for installing hooks, running synthetic smoke, listing sessions, and inspecting sessions.

## HOOK-001 intention

Observe what Codex actually provides through hooks before designing persistence schemas or steward agents.

## HOOK-001 evidence

- `README.md`
- `src/agent_worktrace/`
- `tests/`
- `templates/codex_hooks.json`
- `docs/work/workstreams/hook-observer/hook-001-review-plan.md`
- `docs/work/workstreams/hook-observer/hook-001-review.md`
- `docs/work/workstreams/hook-observer/hook-002-persistence-request-schema-plan.md`
- `docs/work/workstreams/hook-observer/consumer-001-consumer-quickstart-cli.md`
- toy smoke artifacts, local/ignored
- verification: `python -m pytest` -> 28 passed
- review verification: `python -m pytest` -> 28 passed; synthetic hook smoke rerun in temp repo on 2026-05-25
- HOOK-002 verification: `python -m pytest` -> 37 passed; synthetic request-builder smoke in temp repo on 2026-05-31
- CONSUMER-001 verification: committed test set -> 43 passed; fresh temp-repo CLI smoke on 2026-05-31

## Decisions

- Observer logs trigger score only.
- Observer code never edits `docs/work/ledger.md`.
- Persistence schema is deferred until observed artifacts are reviewed.
- HOOK-001 artifacts are sufficient to design HOOK-002 persistence request schema, with review risks carried forward.
- HOOK-002 builds a local `persistence_request.json` artifact only; dispatch and persistence interpretation are deferred.
- Consumer CLI commands improve onboarding without changing observer/request semantics or adding persistence dispatch.

## Reconciliation

2026-05-25: Reconciled this workstream against the current repo state. The HOOK-001 implementation, README, hook templates, examples, tests, and review record still match the stated boundary: local deterministic hook observation only, no persistence schema, no persistence agent, and no ledger-writing behavior. Current verification is `python -m pytest` -> 28 passed. The existing review risks remain the active carry-forward set for HOOK-002: observer-owned artifact noise, lossy git status/rename provenance, advisory trigger score calibration, preview privacy limits, and focused edge-test gaps.

## Deferred

- HOOK-002 request artifact review
- background persistence agent
- ledger update automation
- Codex plugin packaging
- MCP / graph backend
- additional workstream folders / local workstream indexes beyond this justified workstream record

## Next action

Review generated HOOK-002 request artifacts before designing any persistence/steward agent.
