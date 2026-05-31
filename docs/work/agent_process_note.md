# Agent Process Note

## Principle

Documents remain free-form. Do not force templates onto normal design, implementation, report, or review documents.

Ledger entries summarize and connect work. They do not replace implementation notes, reports, reviews, diagnostics, or generated artifacts.

## Durable local records

A durable local record is the natural document or report created as part of substantial work. It may be a plan document, implementation report, review note, diagnostic report, smoke report, baseline report, design map, short status note, or workstream document.

The form should fit the work. The dense local record should live where the work naturally lives.

## Recoverability invariant

Substantial work should leave enough durable trace for a future reader or agent to recover:

- intent / concern
- what changed
- evidence or artifacts
- verification
- boundary or result
- deferred work
- next action

These are recoverability needs, not mandatory headings.

## Project ledger

`docs/work/ledger.md` is the project ledger: the global return-to-work surface and high-level state router. Keep it short.

The project ledger should point to workstream records, natural work documents, trace notes when relevant, and evidence. It should not duplicate full reports, generated artifacts, or long implementation notes.

Reserve the word ledger for the project ledger.

## Authorization and record hierarchy

Conceptual insight is not implementation authority. Discussion, planning, and approval are distinct from an explicit implementation request.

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

Project ledger:
`docs/work/ledger.md`; high-level return-to-work state and router.

Workstream:
`docs/work/workstreams/<slug>/`; a continuing concern.

Workstream document:
A natural serious working document inside a workstream. Serious process/work documents under `docs/work` should live inside workstreams when they belong to a continuing concern.

Workstream index / workstream record:
The local routing and current-state document for a workstream, usually `docs/work/workstreams/<slug>/index.md`.

Embedded trace:
Running process history inside a workstream document: what changed, files touched, verification, corrections, observations, and mid-stream decisions.

Embedded closure:
Boundary/result, evidence, verification, deferred work, and next action clustered when a boundary is reached.

Trace note:
`docs/work/traces/<slug>.md`; fallback, debug, recoverability repair, or conceptual residue. Trace notes are not substitutes for workstream documents.

Trace index:
`docs/work/traces/index.md`; low-friction breadcrumbs for small observations, implementation facts, minor deferred questions, debug notes, and recoverability details. Use it only when the note does not change project or workstream state and does not warrant a project ledger update, workstream document, or standalone trace note.

Trace notes:
Standalone files under `docs/work/traces/<slug>.md` for fallback, debug, recoverability repair, or conceptual residue that is too dense for the trace index. Trace notes are not substitutes for workstream documents.

When project or workstream state changes, boundary/result, evidence, verification, deferred work, and next action should be visible together.

## Ledger update triggers

Update `docs/work/ledger.md` when the actual result changes one of these:

- current boundary
- accepted evidence
- verification result
- deferred work
- next action
- workstream creation or closure

Do not update it for small edits, typo fixes, refactors with no boundary change, or unreviewed plans.

## What not to do

Do not create additional workstream folders or local workstream indexes unless explicitly requested.

Do not impose fixed document templates on normal work documents.

Do not treat HOOK-001 as a document-shape enforcement mechanism. HOOK-001 will later observe tool, file, and document changes to detect process-relevant signals.

## Candidate canonical documents

Some documents may frame themselves as canonical, reference-like, standard, or authoritative. Treat that as a document claim, not as promoted repository authority.

A document becomes canonical only through an explicit future promotion process. Until that process exists, reference-like documents should be treated as primary local records or candidate canonical documents, not as final source-of-truth documents.

Do not declare documents canonical unless explicitly asked or unless a future promotion process exists.

## Evidence rule

Link to evidence paths. Do not copy large report contents into the ledger.

## Completion report

At the end of work, report:

- what changed
- verification
- ledger updated: yes/no
- durable local trace: path or n/a
- deferred work, if any
- next action
