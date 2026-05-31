# HOOK-001 Review

HOOK-001 was reviewed as an evidence-gathering pass before HOOK-002 persistence request schema design. The review covered observer behavior, emitted artifact shapes, git and command capture, document signals, trigger scoring, redaction/truncation, Codex hook templates, README claims, and tests.

The implementation is good enough to design HOOK-002. No blocker was found. The main work before or during HOOK-002 is to formalize the artifact-to-request schema and decide how much noisy local state, especially generated observer artifacts, should be excluded or marked.

## Evidence

- Code reviewed: `src/agent_worktrace/hooks/`, `src/agent_worktrace/core/`
- Documentation reviewed: `README.md`, `templates/codex_hooks.json`, `examples/codex/hooks.json`
- Tests reviewed: `tests/`
- Accepted plan: `docs/work/workstreams/hook-observer/hook-001-review-plan.md`
- Manual smoke artifacts: `C:\Users\Panos\AppData\Local\Temp\awt-hook001-review-dbzrh4ma\artifacts\process_observer\sessions\review-session`
- 2026-05-25 review rerun smoke artifacts: `C:\Users\Panos\AppData\Local\Temp\awt-hook001-review-93fda4d1\artifacts\process_observer\sessions\review-session-20260525`

## Verification

- `python -m pytest` -> 22 passed.
- 2026-05-25 rerun: `python -m pytest` -> 28 passed.
- Manual synthetic git-repo smoke invoked:
  - `python -m agent_worktrace.hooks.post_tool_observer`
  - `python -m agent_worktrace.hooks.stop_observer`
- Smoke covered modified, staged, renamed, deleted, and untracked files; command event detection; redaction/truncation; malformed JSON; missing `session_id`; and invalid `cwd`.
- Stop hook stdout was `{"continue": true, "suppressOutput": true}`.
- 2026-05-25 rerun smoke produced `changed_files_snapshots.jsonl`, `command_events.jsonl`, `document_change_events.jsonl`, `post_tool_use_events.jsonl`, `stop_event.json`, and `trigger_summary.json`; Stop score was 18 with `would_trigger_persistence: true`; synthetic secrets were absent from the event artifact.

## Findings

`ok` Observer behavior is deterministic and tolerant.
`PostToolUse` exits 0 with no stdout and writes observation files. `Stop` exits 0 and emits the expected continue response. Missing or malformed stdin is captured as `observer_error_if_any`; missing `session_id` falls back to `unknown-session`; invalid `cwd` falls back to the process cwd.

`ok` Artifact shapes are stable enough for HOOK-002 design.
The smoke produced all expected files: `post_tool_use_events.jsonl`, `changed_files_snapshots.jsonl`, `command_events.jsonl`, `document_change_events.jsonl`, `trigger_summary.json`, and `stop_event.json`. The event records include session, turn, cwd, repo root, git availability/error, changed files, document signals, command previews, trigger score/reasons, and observer errors across the relevant files.

`risk` PostToolUse trigger provenance is split across files.
`PostToolUse` writes the event and separately overwrites `trigger_summary.json`. The event itself does not include `trigger_score`, `trigger_reasons`, or `would_trigger_persistence`; `Stop` does. HOOK-002 should either join these artifacts explicitly or use a request shape that carries the final trigger summary with the event bundle.

`risk` Generated observer artifacts can become observed git state.
In a target repo without an ignore rule, `Stop` saw `artifacts/` as an untracked changed item after `PostToolUse` wrote files. This did not score in the smoke because the path was a directory, but HOOK-002 should treat observer-owned artifact paths as observer metadata, not user work, or require/install ignore rules.

`risk` Git status capture is useful but lossy.
Changed-file capture handles modified, deleted, added, untracked, staged, and rename status in practice. For `RM README.md -> RENAMED.md`, the normalized changed file kept `path: RENAMED.md` and `status: RM`, but lost the old path and does not separate index/worktree status into named fields. HOOK-002 should preserve `git_status_short` or define explicit old/new path and staged/worktree fields if persistence needs precise provenance.

`risk` Line deltas are partial by design.
`line_deltas` comes from `git diff --numstat HEAD --` with fallback to unstaged diff. It covers tracked/staged changes but does not provide untracked file line counts as a delta. HOOK-002 should treat `line_delta_if_available` as optional and pair it with document `line_count`.

`ok` Command-event capture catches the important V0 signals.
The smoke detected a test command, git command, destructive command, exit code, stdout preview, stderr preview, inline token redaction, bearer redaction, and truncation. This is enough to explain whether tests or risky commands happened before persistence.

`risk` Command-event capture can false-positive on non-shell tools.
Any payload whose `tool_input` has a `command` key becomes a command event even if `tool_name` is not Bash/Shell. This is acceptable for HOOK-001 observation, but HOOK-002 should include `tool_name` and avoid assuming every command event was shell-executed unless the tool name is a command tool.

`ok` Document-signal extraction is sufficient for schema design.
Document events capture path, extension, existence, line count, optional delta, heading count and preview, process terms, artifact paths, run/session IDs, and checkpoint refs. Deleted or missing documents are represented with `exists: false`, empty heading preview, and zero line count.

`risk` Document analysis reads whole changed documents.
Artifacts only store compact signals and heading previews, not full document text. Still, reading complete changed documents has performance and privacy implications for very large or sensitive documents. HOOK-002 should keep document text out of persistence requests by default and carry only bounded signals.

`ok` Trigger score is explainable enough for HOOK-002.
Reasons are concrete and path-specific, for example ledger changes, docs/work Markdown changes, source/test changes, process terms, artifact paths, and observed test commands. The smoke scored 20 and `would_trigger_persistence: true`; a source change plus test command scored 4 and did not trigger; tiny doc text scored 0.

`risk` Trigger score is provisional and can double-count related signals.
A `docs/work/ledger.md` deletion/change scores both `+5 docs/work/ledger.md changed` and `+4 docs/work Markdown changed`. This is explainable but not calibrated. HOOK-002 should record score inputs as advisory, not as the sole persistence decision.

`ok` Redaction and truncation cover common cases.
Nested credential-like keys, inline `TOKEN=value`, lower-case bearer tokens, URL-style `token=value`, and large stdout/stderr previews were redacted or truncated in targeted checks. Artifacts did not expose the synthetic secret values.

`risk` Redaction is not a security boundary.
Arbitrary raw secret strings without sensitive keys or recognizable assignment/bearer shape may pass through previews. README already frames artifacts as local debugging files, not secure audit logs. HOOK-002 should preserve that boundary and avoid sending previews to external systems by default.

`gap` Hook template correctness is locally consistent but not independently pinned.
The template and example match each other and call the expected modules with Unix and Windows commands. Local Stop behavior matches README. This review did not find a repository-pinned copy of the upstream Codex hook contract, so HOOK-002 should either cite/pin the expected contract or add a compatibility note around hook event names, matcher syntax, and Stop stdout behavior.

`ok` README is accurate for current behavior.
README correctly states HOOK-001 non-goals, artifact paths, generated files, Stop response expectation, privacy caution, and logged-only trigger scoring. One practical caveat for HOOK-002/plugin packaging is that target repos need ignore configuration for `artifacts/process_observer/`.

`gap` Tests cover the core path but not all review edge cases.
Current tests cover hook payload tolerance, artifact creation, redaction/truncation basics, git root/status basics, document signals, and trigger scoring. Missing useful tests: rename/delete/staged status shapes, Stop observing generated `artifacts/`, non-shell `command` false positives, template/example parity, README artifact claims, and redaction/truncation edge cases from the smoke.

## HOOK-002 Readiness

HOOK-001 artifacts are sufficient to design the HOOK-002 persistence request schema.

Required HOOK-002 fields should include session id, turn id when available, hook event name, timestamp, cwd, repo root, git availability/error, changed files with raw status, command events, document signals, trigger score/reasons/threshold result, observer errors, and artifact/session provenance.

Optional or provisional HOOK-002 fields should include line deltas, tool previews, stdout/stderr previews, destructive-command hints, old rename paths until git parsing is improved, and trigger score as an advisory signal.

Recommended before implementing HOOK-002: define observer-owned artifact exclusion semantics, preserve raw git status in the request, add schema versioning, decide preview privacy defaults, and add focused tests for the gaps above.

## Boundary

Review complete and rerun on 2026-05-25. HOOK-001 remains ready to inform HOOK-002 schema planning, with risks and gaps carried forward rather than blocking design.
