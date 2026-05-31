import subprocess
from pathlib import Path

from agent_worktrace.core.git_state import changed_files, detect_repo_root, line_deltas


def run(command: list[str], cwd: Path) -> None:
    subprocess.run(command, cwd=str(cwd), check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def init_repo(path: Path) -> None:
    run(["git", "init"], path)
    run(["git", "config", "user.email", "test@example.com"], path)
    run(["git", "config", "user.name", "Test User"], path)


def test_detect_repo_root_and_changed_files(tmp_path: Path) -> None:
    init_repo(tmp_path)
    (tmp_path / "README.md").write_text("# One\n", encoding="utf-8")

    repo_root, git_available, error = detect_repo_root(tmp_path)
    files = changed_files(repo_root, git_available)

    assert git_available is True
    assert error is None
    assert repo_root == tmp_path.resolve()
    assert files == [{"path": "README.md", "status": "??", "is_untracked": True, "is_new": True}]


def test_line_deltas_from_fixture_repo(tmp_path: Path) -> None:
    init_repo(tmp_path)
    doc = tmp_path / "README.md"
    doc.write_text("# One\n", encoding="utf-8")
    run(["git", "add", "README.md"], tmp_path)
    run(["git", "commit", "-m", "initial"], tmp_path)
    doc.write_text("# One\n\nAdded\n", encoding="utf-8")

    deltas = line_deltas(tmp_path, True)

    assert deltas["README.md"] == 2


def test_non_git_directory_is_tolerated(tmp_path: Path) -> None:
    repo_root, git_available, error = detect_repo_root(tmp_path)

    assert repo_root == tmp_path.resolve()
    assert git_available is False
    assert error
