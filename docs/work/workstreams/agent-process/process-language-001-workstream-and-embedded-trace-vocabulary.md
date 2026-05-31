# PROCESS-LANGUAGE-001 Workstream And Embedded Trace Vocabulary

## Accepted plan

Pin the process vocabulary before the next technical review. The repo had already moved from `stories` to `workstreams`; this work clarified the object model and added the missing concept: embedded trace.

This was a documentation/language cleanup only. It did not modify source code, tests, hook behavior, schemas, plugin config, generated artifacts, or start HOOK-001 review / HOOK-002 planning.

## Implementation boundary

PROCESS-LANGUAGE-001 updated the process language around these objects:

- project ledger
- workstream
- workstream document
- embedded trace
- embedded closure
- trace note
- trace index

The project ledger remains the only ledger. Workstream-local state is called a workstream index or workstream record.

## Embedded trace

The implementation updated:

- `AGENTS.md` to introduce project ledger, workstream document, embedded trace, embedded closure, and trace-note language.
- `docs/work/agent_process_note.md` to define the object model and distinguish embedded tracing from trace notes.
- `docs/work/traces/process-guard-001-authorization-and-record-hierarchy.md` to include embedded trace and embedded closure in the hierarchy.
- `docs/work/workstreams/hook-observer/index.md` to replace stale workstream trace wording with workstream record wording.
- `docs/work/ledger.md` to add a thin PROCESS-LANGUAGE-001 boundary decision.

The initial implementation missed this workstream document even though the task followed the accepted-plan-then-implementation pattern. This document corrects the intended process state without creating a separate repair trace.

## Embedded closure

Boundary/result:
PROCESS-LANGUAGE-001 is completed as a terminology/process-language cleanup. The process vocabulary now distinguishes workstream documents, embedded trace, embedded closure, and trace notes.

Evidence:
`AGENTS.md`, `docs/work/agent_process_note.md`, `docs/work/traces/process-guard-001-authorization-and-record-hierarchy.md`, `docs/work/workstreams/hook-observer/index.md`, and `docs/work/ledger.md`.

Verification:
Checked that no `docs/work/stories` path or story/story-ledger language remained, that the required terms were defined, that the project ledger stayed thin, and that no `docs/reference/`, trace index, schema, plugin config, or technical review artifacts were created.

Deferred work:
- HOOK-001-REVIEW
- HOOK-002 persistence request schema
- trace index design
- canonical reference promotion
- persistence/reconciliation skills

Next action:
Run HOOK-001-REVIEW before planning HOOK-002.
