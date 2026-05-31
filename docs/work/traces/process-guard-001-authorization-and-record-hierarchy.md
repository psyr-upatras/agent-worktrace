# PROCESS-GUARD-001 Authorization And Record Hierarchy

## Why this exists

The pilot exposed a pitfall: conceptual discussion can prematurely become repo mutation.

Recoverability matters, but recoverability pressure must not override authorization. A dense idea is not automatically a work unit.

## Accepted process rule

Discussion, planning, and approval are not the same as implementation authorization.

An explicit plan plus an explicit implementation request starts a substantial work unit. For substantial approved plans, persist the accepted plan in the natural process location before implementation.

Reading process state does not imply permission to rewrite process state.

## Record hierarchy

Project ledger:
High-level return-to-work state and router.

Workstream record:
Serious local context for a continuing concern, with embedded closure.

Embedded trace:
Running process history inside a workstream document: what changed, files touched, verification, corrections, observations, and mid-stream decisions.

Embedded closure:
Boundary/result, evidence, verification, deferred work, and next action clustered when a boundary is reached.

Trace index:
Low-friction breadcrumb surface at `docs/work/traces/index.md` for small observations, implementation facts, minor deferred questions, debug notes, and recoverability details.

Trace notes:
Separate low-level fallback, scratch, debug, recoverability repair, or conceptual residue under `docs/work/traces/`. They are not substitutes for workstream documents or embedded tracing.

## Operational modes

Initialization is read/report. It orients the agent by reading the project ledger, process note, relevant workstream record, linked traces, and code/docs/artifacts as needed. It may report concerns, stale assumptions, or missing evidence, but it does not rewrite process records.

Reconciliation is authorized correction. It may correct workstream records, trace indexes, or the project ledger when the task explicitly authorizes process maintenance.

## Closure invariant

When project or workstream state changes, boundary/result, evidence, verification, deferred work, and next action should be visible together.

## Next action

Use this guard before further process changes. The next main work remains HOOK-001-REVIEW before HOOK-002 planning.
