# HOOK-002 Persistence Request Schema Plan

## Accepted plan

Implement HOOK-002 as a local persistence-request schema plus builder. It converts HOOK-001 observation artifacts into a versioned request artifact that a future persistence/steward layer can interpret later.

Default posture:

- schema plus manual builder command
- metadata-only previews by default
- local artifact output only

HOOK-002 does not dispatch requests, update ledgers from builder code, trigger agents, implement a persistence schema/database, package a plugin, or classify work semantically.

## Implementation boundary

Add a typed request model and builder under `src/agent_worktrace/core/`, plus a CLI command exposed through the existing `agent-worktrace` entrypoint:

```text
agent-worktrace build-request --session <session_id>
agent-worktrace build-request --session-dir <path>
```

Input:

```text
artifacts/process_observer/sessions/<session_id>/
```

Output:

```text
artifacts/process_observer/sessions/<session_id>/persistence_request.json
```

The request artifact is a local, versioned V0 contract:

```text
schema_version = hook-request.v0
privacy.preview_policy = metadata_only
privacy.previews_included = false
trigger.advisory = true
```

## Embedded trace

Implemented:

- Added `src/agent_worktrace/core/request_builder.py` for defensive session artifact reads and local request construction.
- Updated `src/agent_worktrace/cli/main.py` with `agent-worktrace build-request --session <session_id>` and `agent-worktrace build-request --session-dir <path>`.
- Preserved raw `git_status_short`, normalized `changed_files`, command events, document signals, observer errors, trigger score/reasons, source artifact paths, and artifact/session provenance.
- Marked observer-owned artifact paths and excluded them from user-work changed-file counts.
- Enforced metadata-only request output by omitting full tool input, tool response, stdout, stderr, previews, and document text.
- Added tests for complete/missing/malformed artifacts, privacy posture, CLI paths, observer-owned artifacts, request shape, template/example parity, README claims, and no ledger mutation.
- Updated README with the command, output artifact, privacy posture, and non-goals.

## Embedded closure target

Boundary/result:
HOOK-002 is implemented and verified as a local persistence-request schema plus builder. It produces `persistence_request.json` from HOOK-001 session artifacts and does not dispatch, interpret, or update ledgers from builder code.

Evidence:
`src/agent_worktrace/core/request_builder.py`, `src/agent_worktrace/cli/main.py`, `tests/test_request_builder.py`, `tests/test_templates_and_docs.py`, and `README.md`.

Verification:
`python -m pytest` -> 37 passed. Manual smoke in a temporary git repo invoked PostToolUse, Stop, and `agent-worktrace build-request --session-dir`; it produced `persistence_request.json` with `schema_version: hook-request.v0`, `privacy.preview_policy: metadata_only`, no synthetic secret, and no ledger diff.

Deferred work:
- Review real HOOK-002 request artifacts before designing any persistence/steward agent.
- Decide preview inclusion policy only after a separate privacy decision.
- Background persistence agent, ledger automation, plugin packaging, MCP/graph backend, and canonical promotion remain deferred.

Next action:
Review generated HOOK-002 request artifacts before persistence/steward design.
