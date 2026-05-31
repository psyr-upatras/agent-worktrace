from pathlib import Path

from agent_worktrace.core.doc_signals import analyze_document, document_changes


def test_document_signal_extraction(tmp_path: Path) -> None:
    doc = tmp_path / "notes.md"
    doc.write_text(
        "# Title\n\n"
        "Accepted boundary with verification evidence.\n"
        "See artifacts/process_observer/sessions/run_abc123/report.json.\n"
        "checkpoint alpha\n",
        encoding="utf-8",
    )

    signals = analyze_document(tmp_path, "notes.md", 12)

    assert signals["line_count"] == 5
    assert signals["heading_count"] == 1
    assert signals["heading_outline_preview"] == ["# Title"]
    assert signals["contains_process_terms"] is True
    assert signals["contains_artifact_paths"] is True
    assert signals["contains_run_ids"] is True
    assert signals["contains_checkpoint_refs"] is True
    assert signals["line_delta_if_available"] == 12


def test_document_changes_filters_non_documents(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("print('x')\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Readme\n", encoding="utf-8")

    changes = document_changes(
        tmp_path,
        [{"path": "src/app.py"}, {"path": "README.md"}],
        {"README.md": 1},
    )

    assert [item["path"] for item in changes] == ["README.md"]


def test_missing_document_is_recorded(tmp_path: Path) -> None:
    signals = analyze_document(tmp_path, "missing.md")

    assert signals["exists"] is False
    assert signals["line_count"] == 0
    assert signals["heading_count"] == 0
