# TRACE-INDEX-001 Breadcrumb Surface

## Accepted plan

Replace the single-file breadcrumb log at `docs/work/trace.md` with `docs/work/traces/index.md`.

The goal is to keep small observations navigable without making the project ledger noisy or forcing every small note into a standalone trace document.

## Implementation boundary

This is a process-document cleanup only.

The breadcrumb surface becomes:

```text
docs/work/traces/index.md
```

The old single file is retired:

```text
docs/work/trace.md
```

Trace notes under `docs/work/traces/<slug>.md` remain available for fallback, debug, recoverability repair, or dense conceptual notes that need more than an index row.

## Embedded trace

2026-05-31: Accepted the process cleanup after reviewing the current schema. The current `docs/work/trace.md` file had one breadcrumb and the process note still described a trace index as future/optional. Migrated the existing breadcrumb into a trace index and updated the process language.

## Embedded closure

Boundary/result:
TRACE-INDEX-001 is completed as a process-schema cleanup. Small breadcrumbs now go to `docs/work/traces/index.md`. The project ledger remains the high-level router, and workstream documents remain the home for serious work.

Evidence:

- `AGENTS.md`
- `docs/work/agent_process_note.md`
- `docs/work/traces/index.md`
- `docs/work/traces/process-guard-001-authorization-and-record-hierarchy.md`
- `docs/work/ledger.md`

Verification:
Checked that active process docs no longer point agents to `docs/work/trace.md`, and that `docs/work/traces/index.md` carries the existing breadcrumb.

Deferred work:

- future trace-index maintenance command or helper
- persistence/reconciliation skills

Next action:
Continue toward HOOK-002 request artifact review before persistence/steward design.

