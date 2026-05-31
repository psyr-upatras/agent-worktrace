# agent-worktrace

`agent-worktrace` is a lightweight process-observation layer for coding agents.

V0 implements HOOK-001: deterministic Codex hook observability. It records what happened during tool use and session stop events, writes local observation artifacts, and logs a provisional trigger score.

HOOK-002 adds a local persistence-request builder. It converts HOOK-001 observation artifacts into a versioned `persistence_request.json` file for later review or future steward tooling.

It does not update ledgers, launch persistence agents, define a database-backed persistence schema, package a Codex plugin, run background tasks, create graph storage, or create local workstream indexes.

## Model

Working agents stay focused on the user task. Documents remain free-form. Substantial work should leave a durable local trace in the natural document or report for that work.

`docs/work/ledger.md` remains a thin return-to-work surface. HOOK-001 observes file, document, command, and tool activity so a future persistence layer can interpret it later.

## Install locally

From a target repository, install this package in editable mode:

```bash
pip install -e ../agent-worktrace
```

## Quickstart in a target repo

Initialize Codex hooks and generated-artifact ignores:

```bash
agent-worktrace init-codex
```

Initialize optional process docs:

```bash
agent-worktrace init-process
```

This creates:

```text
AGENTS.md
docs/work/agent_process_note.md
docs/work/ledger.md
docs/work/traces/index.md
docs/work/workstreams/
```

Run a synthetic smoke session without invoking external shell commands:

```bash
agent-worktrace smoke
```

List observed sessions:

```bash
agent-worktrace sessions
```

Inspect a session:

```bash
agent-worktrace inspect --session <session_id>
```

Build a local persistence request:

```bash
agent-worktrace build-request --session <session_id>
```

`init-codex` refuses to overwrite an existing `.codex/hooks.json` unless `--force` is passed. With `--force`, it overwrites only `.codex/hooks.json` and leaves other `.codex/` files alone.

`init-process` refuses to overwrite existing managed process files unless `--force` is passed. With `--force`, it overwrites only the starter process files and does not delete existing workstream or trace-note files.

## Codex hooks

The template calls:

```bash
python -m agent_worktrace.hooks.post_tool_observer
python -m agent_worktrace.hooks.stop_observer
```

The current Codex hook contract sends one JSON object to command hooks on stdin. `PostToolUse` may exit successfully with no stdout. `Stop` expects JSON stdout on successful exit; this package emits a common continue response.

## Observation artifacts

Artifacts are written under the target repo:

```text
artifacts/process_observer/sessions/<session_id>/
```

Generated files may include:

```text
post_tool_use_events.jsonl
stop_event.json
changed_files_snapshots.jsonl
command_events.jsonl
document_change_events.jsonl
trigger_summary.json
```

These are generated local debugging artifacts and should be ignored by git.

## Privacy caution

Hook payloads can include tool inputs and outputs. V0 stores compact previews and metadata only, truncates large values, and redacts credential-looking keys and values. Treat observation artifacts as local debugging files, not as a secure audit log.

## Trigger score

The trigger score is provisional and logged only:

```json
{
  "score": 0,
  "would_trigger_persistence": false,
  "reasons": []
}
```

No persistence action is taken in V0.

## Inspect artifacts directly

Open the session directory and read the JSON/JSONL files:

```bash
ls artifacts/process_observer/sessions
```

`trigger_summary.json` gives the latest provisional score. `post_tool_use_events.jsonl` and `stop_event.json` contain the observed hook events.

## Build a persistence request

Build a local request artifact from an observed session:

```bash
agent-worktrace build-request --session <session_id>
```

Or pass the session directory directly:

```bash
agent-worktrace build-request --session-dir artifacts/process_observer/sessions/<session_id>
```

The command writes:

```text
artifacts/process_observer/sessions/<session_id>/persistence_request.json
```

The request is versioned as `hook-request.v0`. It includes session metadata, source artifact paths, git status, changed files, command/document signals, observer errors, and the advisory trigger summary. It is local only and is not dispatched.

The builder uses metadata-only privacy by default. It does not include full tool inputs, tool responses, stdout, stderr, or document text in the request artifact.

## Non-goals

V0 does not implement:

- ledger updates from hook code
- background persistence agents
- database-backed persistence schemas
- persistence request dispatch
- Codex Cloud task triggering
- Codex plugin packaging
- MCP servers
- graph backends
- local workstream indexes
- automatic process classification
