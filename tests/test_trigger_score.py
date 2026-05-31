from agent_worktrace.core.trigger_score import compute_trigger_score


def test_no_changes_score_zero() -> None:
    summary = compute_trigger_score([], [], [])

    assert summary == {"score": 0, "would_trigger_persistence": False, "reasons": []}


def test_ledger_change_high_score() -> None:
    summary = compute_trigger_score([{"path": "docs/work/ledger.md"}], [], [])

    assert summary["score"] >= 5
    assert summary["would_trigger_persistence"] is True


def test_new_docs_markdown_high_score() -> None:
    summary = compute_trigger_score([{"path": "docs/design.md", "is_new": True}], [], [])

    assert summary["score"] >= 4


def test_source_change_plus_test_command_moderate_score() -> None:
    summary = compute_trigger_score(
        [{"path": "src/agent_worktrace/core/git_state.py"}],
        [],
        [{"looks_like_test_command": True}],
    )

    assert summary["score"] == 4
    assert summary["would_trigger_persistence"] is False


def test_tiny_doc_change_low_score() -> None:
    summary = compute_trigger_score(
        [{"path": "docs/note.txt"}],
        [{"path": "docs/note.txt", "line_delta_if_available": 1}],
        [],
    )

    assert summary["score"] == 0


def test_generated_report_artifact_uses_path_only() -> None:
    summary = compute_trigger_score([{"path": "artifacts/checks/smoke.txt"}], [], [])

    assert summary["score"] == 3
    assert "generated report artifact" in summary["reasons"][0]


def test_process_terms_and_artifact_path_score() -> None:
    summary = compute_trigger_score(
        [],
        [{"path": "docs/work/report.md", "contains_process_terms": True, "contains_artifact_paths": True}],
        [],
    )

    assert summary["score"] == 3
