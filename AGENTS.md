# Agent Instructions

This repository builds `agent-worktrace`, a lightweight work tracing and process memory tool for coding agents.

Documents remain free-form. Do not force templates onto normal design, implementation, report, or review documents.

Before substantial work, read:

- `docs/work/agent_process_note.md`
- `docs/work/ledger.md` (the project ledger)

Plans describe intended work. Durable local traces and the ledger record actual work state after implementation/review.

Discussion, planning, and approval are not the same as implementation authorization. Do not mutate repo files from conceptual discussion alone.

When the user explicitly asks to implement an approved substantial plan, first persist the accepted plan in the natural process location, then implement.

Reading process docs is for orientation unless the task explicitly authorizes process maintenance.

For substantial work, leave a durable local trace in the form most natural to the work: plan, implementation report, review note, diagnostic report, smoke report, baseline report, design note, or embedded ledger-like section.

For substantial work inside a workstream, update the relevant workstream document with embedded trace as work evolves and embedded closure when a boundary/result is reached.

The local trace should make recoverable:

- intent / concern
- what changed
- evidence or artifacts
- verification
- boundary or result
- deferred work
- next action

After substantial completed work, update `docs/work/ledger.md` only if the actual result changes:

- current boundary
- accepted evidence
- verification result
- deferred work
- next action
- workstream creation or closure

Keep the project ledger thin. Link to workstream records, natural work documents, and evidence instead of copying full reports.

Do not create additional workstream folders or local workstream indexes unless explicitly requested.

Do not use `docs/work/traces/` as a substitute for serious workstream documents. Trace notes are fallback/recoverability artifacts.

For small breadcrumbs that do not change project state, append `docs/work/traces/index.md` instead of updating the project ledger.

Final responses should include:

- files changed
- verification run
- ledger updated: yes/no
- durable local trace: path or n/a
- deferred work / next action
