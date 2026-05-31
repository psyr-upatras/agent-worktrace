# INIT-PROCESS-001 Process Skeleton Installer

## Accepted plan

Add `agent-worktrace init-process` so a target repo can install the lightweight process-document skeleton used by `agent-worktrace`.

The command should create clean starter process docs, not copy this repo's active ledger or workstream state.

## Implementation boundary

Add a consumer CLI command:

```bash
agent-worktrace init-process
```

It creates:

```text
AGENTS.md
docs/work/agent_process_note.md
docs/work/ledger.md
docs/work/traces/index.md
docs/work/workstreams/
```

The command operates relative to the current git repo root when available, otherwise the current working directory.

It refuses to overwrite existing process files unless `--force` is passed. With `--force`, it overwrites only the managed process starter files and does not delete existing workstream or trace-note files.

## Embedded trace

2026-05-31: Accepted implementation request received. Persisted this workstream document before package edits.

2026-05-31: Implemented `init-process` using packaged starter templates rather than copying this repo's active process state. Added conservative overwrite behavior and tests for create/refuse/force flows.

## Embedded closure

Boundary/result:
`agent-worktrace init-process` is implemented as a consumer command. It creates a clean starter process skeleton in the current git repo root, or current working directory outside git. It refuses to overwrite managed process files unless `--force` is passed. Forced runs overwrite only managed starter files and preserve existing workstream/trace-note files.

Evidence:

- `src/agent_worktrace/core/consumer_cli.py`
- `src/agent_worktrace/cli/main.py`
- `src/agent_worktrace/templates/AGENTS.md`
- `src/agent_worktrace/templates/agent_process_note.md`
- `src/agent_worktrace/templates/ledger.md`
- `src/agent_worktrace/templates/trace_index.md`
- `tests/test_consumer_cli.py`
- `tests/test_templates_and_docs.py`
- `README.md`

Verification:

- `python -m pytest tests/test_consumer_cli.py tests/test_templates_and_docs.py` -> 18 passed
- `python -m pytest tests/test_consumer_cli.py tests/test_doc_signals.py tests/test_git_state.py tests/test_hook_payloads.py tests/test_outputs.py tests/test_request_builder.py tests/test_templates_and_docs.py tests/test_trigger_score.py` -> 47 passed
- Manual temp-repo smoke: `init-process` created starter docs, repeated run exited 2, `--force` updated managed files, and an unrelated workstream file was preserved.

Deferred:

- process-doc customization options
- richer process template profiles

Next action:
Use `agent-worktrace init-process` in a target repo, then continue toward HOOK-002 request artifact review.
