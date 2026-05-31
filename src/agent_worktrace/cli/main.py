from __future__ import annotations

import argparse
import sys

from agent_worktrace import __version__
from agent_worktrace.core.consumer_cli import (
    inspect_session,
    install_codex_hooks,
    install_process_docs,
    list_session_summaries,
    run_smoke,
)
from agent_worktrace.core.request_builder import build_request_from_session, build_request_from_session_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="agent-worktrace utilities")
    parser.add_argument("--version", action="store_true", help="print the package version")
    subparsers = parser.add_subparsers(dest="command")
    init_codex = subparsers.add_parser("init-codex", help="install Codex hook template into the current repo")
    init_codex.add_argument("--force", action="store_true", help="overwrite .codex/hooks.json if it already exists")
    init_process = subparsers.add_parser("init-process", help="install starter process docs into the current repo")
    init_process.add_argument("--force", action="store_true", help="overwrite managed process starter files if they already exist")
    subparsers.add_parser("smoke", help="run a synthetic local observer smoke session")
    subparsers.add_parser("sessions", help="list local observer sessions")
    inspect = subparsers.add_parser("inspect", help="inspect one observer session")
    inspect.add_argument("--session", required=True, help="session id under artifacts/process_observer/sessions")
    build_request = subparsers.add_parser("build-request", help="build a local persistence request artifact")
    group = build_request.add_mutually_exclusive_group(required=True)
    group.add_argument("--session", help="session id under artifacts/process_observer/sessions")
    group.add_argument("--session-dir", help="path to a session artifact directory")
    args = parser.parse_args()
    if args.version:
        print(__version__)
        return 0
    if args.command == "init-codex":
        try:
            result = install_codex_hooks(force=args.force)
        except FileExistsError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"hooks {result.hooks_action}: {result.hooks_path}")
        print(f"gitignore {result.gitignore_action}: {result.gitignore_path}")
        return 0
    if args.command == "init-process":
        try:
            result = install_process_docs(force=args.force)
        except FileExistsError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        for action, path in result.file_actions:
            print(f"{action}: {path}")
        for path in result.directories:
            print(f"directory ready: {path}")
        return 0
    if args.command == "smoke":
        try:
            result = run_smoke()
        except Exception as exc:
            print(f"error: smoke failed: {exc}", file=sys.stderr)
            return 1
        print(f"session: {result.session_id}")
        print(f"session_dir: {result.session_dir}")
        print(f"trigger_score: {result.trigger_score}")
        print(f"request: {result.request_path}")
        return 0
    if args.command == "sessions":
        summaries = list_session_summaries()
        if not summaries:
            print("No observer sessions found. Run `agent-worktrace smoke` or use Codex hooks first.")
            return 0
        for item in summaries:
            request = "yes" if item["request_present"] else "no"
            print(f"{item['session_id']}  artifacts={item['artifact_count']}  trigger={item['trigger_score']}  request={request}")
        return 0
    if args.command == "inspect":
        try:
            summary = inspect_session(args.session)
        except FileNotFoundError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"Session: {summary['session_id']}")
        print(f"Directory: {summary['session_dir']}")
        print(f"Changed files: {summary['changed_file_count']}")
        print(f"Commands observed: {summary['command_count']}")
        print(f"Document changes: {summary['document_change_count']}")
        print(f"Trigger score: {summary['trigger_score']}")
        print(f"Persistence request present: {'yes' if summary['request_present'] else 'no'}")
        print(f"Observer/build errors: {summary['observer_error_count']}")
        if not summary["request_present"]:
            print(f"Next: agent-worktrace build-request --session {summary['session_id']}")
        return 0
    if args.command == "build-request":
        if args.session_dir:
            result = build_request_from_session_dir(args.session_dir)
        else:
            result = build_request_from_session(args.session)
        print(result["output_path"])
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
