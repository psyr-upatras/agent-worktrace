# Agent Process Note

## Principle

Documents remain free-form. Ledger entries summarize and connect work. They do not replace implementation notes, reports, reviews, diagnostics, or generated artifacts.

## Project ledger

`docs/work/ledger.md` is the project ledger: the global return-to-work surface and high-level state router. Keep it short.

Reserve the word ledger for the project ledger.

## Workstreams

`docs/work/workstreams/<slug>/` holds serious continuing work.

A workstream document is a natural serious working document inside a workstream. Plans, implementation notes, reviews, diagnostics, and reports should live there when they belong to a continuing concern.

## Embedded trace and closure

Embedded trace is running process history inside a workstream document: what changed, files touched, verification, corrections, observations, and mid-stream decisions.

Embedded closure is boundary/result, evidence, verification, deferred work, and next action clustered when a boundary is reached.

When project or workstream state changes, boundary/result, evidence, verification, deferred work, and next action should be visible together.

## Authorization

Discussion, planning, and approval are distinct from an explicit implementation request.

Discussion / exploration:
Conceptual only. Do not mutate repo docs or code from discussion alone.

Approved plan:
Accepted intention. It is still not implementation authority unless the user asks to implement.

Implementation request:
Authorization for the work unit. For substantial approved plans, persist the accepted plan before code or documentation changes.

Initialization:
Read the project ledger, process note, relevant workstream record, traces only when linked or requested, and code/docs/artifacts as needed. Report concerns, stale assumptions, or missing evidence. Do not rewrite process records.

Reconciliation:
An authorized process-maintenance pass that may correct workstream records, trace indexes, or the project ledger.

## Trace index and trace notes

`docs/work/traces/index.md` is the low-friction breadcrumb surface for small observations, implementation facts, minor deferred questions, debug notes, and recoverability details that do not change project or workstream state.

Standalone files under `docs/work/traces/<slug>.md` are fallback notes for conceptual residue or recoverability repair. They are not substitutes for workstream documents.

## Ledger update triggers

Update `docs/work/ledger.md` when the actual result changes one of these:

- current boundary
- accepted evidence
- verification result
- deferred work
- next action
- workstream creation or closure

Do not update it for small edits, typo fixes, refactors with no boundary change, or unreviewed plans.

## Completion report

At the end of work, report:

- what changed
- verification
- ledger updated: yes/no
- durable local trace: path or n/a
- deferred work, if any
- next action

