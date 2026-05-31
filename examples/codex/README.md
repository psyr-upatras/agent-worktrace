# Codex hook example

Copy `hooks.json` to a target repository as `.codex/hooks.json` after installing `agent-worktrace`:

```bash
pip install -e ../agent-worktrace
mkdir -p .codex
cp ../agent-worktrace/examples/codex/hooks.json .codex/hooks.json
```

Observation artifacts are written under:

```text
artifacts/process_observer/sessions/<session_id>/
```
