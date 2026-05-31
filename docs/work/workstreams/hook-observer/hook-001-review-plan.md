# HOOK-001 Review Plan

Review HOOK-001 as an evidence-gathering pass before HOOK-002 schema design. The review will verify whether the current observers, emitted artifacts, scoring, docs, templates, and tests are sufficient to define a persistence request schema without guessing.

No implementation changes are part of this review unless a later request explicitly authorizes fixes.

## Review work

- Inspect `PostToolUse` and `Stop` behavior from code and controlled hook payloads: successful payloads, malformed or missing stdin JSON, missing `session_id`, missing or invalid `cwd`, and git/non-git repos.
- Validate actual artifact shapes written under `artifacts/process_observer/sessions/<session_id>/`: `post_tool_use_events.jsonl`, `stop_event.json`, `changed_files_snapshots.jsonl`, `command_events.jsonl`, `document_change_events.jsonl`, and `trigger_summary.json`.
- Compare artifact fields against HOOK-002 needs: stable identifiers, cwd/repo root/git availability, changed files and statuses, command previews and exit state, document signals, trigger score/reasons/threshold result, observer errors, and provenance explaining persistence decisions.
- Review changed-file and git-state capture for tracked, untracked, modified, renamed, deleted, staged, and non-git cases.
- Review command-event capture for shell commands, test detection, git command detection, destructive-command detection, stdout/stderr/exit-code previews, and non-shell tool behavior.
- Review document-signal extraction for process terms, headings, artifact paths, run/session/checkpoint references, deleted/missing docs, and document extension coverage.
- Review trigger-score usefulness and explainability by checking whether reasons are specific enough for HOOK-002 and whether thresholds distinguish trivial edits from durable-process work.
- Review redaction and truncation behavior for nested secret-like keys, inline environment secrets, bearer tokens, large stdout/stderr/tool payloads, and false negatives likely to matter.
- Review Codex hook template correctness against current expected hook names, matcher coverage, Windows command, timeout, and Stop stdout response.
- Review README accuracy against observed behavior and non-goals.
- Review test coverage for each behavior above and identify missing tests before HOOK-002.

## Verification

- Run `python -m pytest`.
- Run a manual synthetic smoke in a temporary git repo that invokes `python -m agent_worktrace.hooks.post_tool_observer` and `python -m agent_worktrace.hooks.stop_observer`.
- Manually inspect the generated session directory.
- Run targeted checks for redaction/truncation and git-state edge cases not already covered by tests.

## Deliverable

Create a review note in this workstream with findings, evidence, verification, risks, and HOOK-002 recommendations. Classify findings as `blocker`, `risk`, `gap`, or `ok`, and end with a HOOK-002 readiness conclusion.

## Assumptions

- The review may create local ignored artifacts during smoke testing.
- The review should not change observer behavior, templates, README, or tests unless separately authorized.
- The ledger is updated only if the completed review changes the workstream boundary, accepted evidence, verification result, deferred work, or next action.
