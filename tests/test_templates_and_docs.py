import json
from importlib import resources
from pathlib import Path


def test_template_and_example_hooks_match() -> None:
    template = json.loads(Path("templates/codex_hooks.json").read_text(encoding="utf-8"))
    example = json.loads(Path("examples/codex/hooks.json").read_text(encoding="utf-8"))

    assert template == example


def test_package_template_matches_repo_template() -> None:
    template = json.loads(Path("templates/codex_hooks.json").read_text(encoding="utf-8"))
    packaged = json.loads(resources.files("agent_worktrace.templates").joinpath("codex_hooks.json").read_text(encoding="utf-8"))

    assert template == packaged


def test_readme_mentions_persistence_request_artifact() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")

    assert "persistence_request.json" in readme
    assert "build-request" in readme
    assert "init-codex" in readme
    assert "init-process" in readme
    assert "smoke" in readme


def test_package_data_includes_process_templates() -> None:
    pyproject = Path("pyproject.toml").read_text(encoding="utf-8")

    assert '"templates/*.json"' in pyproject
    assert '"templates/*.md"' in pyproject
