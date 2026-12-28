"""README claim tests: every claim the README makes must be true of this repo.

The README says the engine runs with a bare command and that CI checks the
same commands. If a claim cannot be executed, it does not belong in the README.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from engine.mesh import run_demo

REPO_ROOT = Path(__file__).resolve().parent.parent
README = (REPO_ROOT / "README.md").read_text(encoding="utf-8")


def test_readme_run_command_claim_is_real(tmp_path: Path) -> None:
    assert "python3 engine/mesh.py" in README
    # The claimed command must actually succeed (run_demo is the body of it).
    run_demo(tmp_path)


def test_readme_documents_dev_commands_that_ci_actually_runs() -> None:
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    if not ci_path.is_file():
        pytest.skip(
            "CI workflow file not present yet: the writing integration lacks the "
            "separate 'workflows' permission, so ci.yml must be added manually "
            "(exact content is in the PR description). Add it, and this test "
            "turns on."
        )
    ci = ci_path.read_text(encoding="utf-8")
    for command in ("pytest -q", "ruff check engine tests"):
        assert command in README, f"README missing dev command: {command}"
        assert command in ci, f"CI does not run documented command: {command}"


def test_readme_markdown_links_resolve() -> None:
    # Small controlled scanner: README only contains plain [text](path) links
    # with no titles, and its fenced code blocks contain no markdown links.
    stripped = re.sub(r"```.*?```", "", README, flags=re.DOTALL)
    links = re.findall(r"\]\(([^)]+)\)", stripped)
    assert links, "README unexpectedly has no links"
    for link in links:
        assert not link.startswith("http"), f"unexpected absolute link: {link}"
        target = REPO_ROOT / link
        assert target.exists(), f"README link does not resolve: {link}"


def test_readme_dev_deps_mentioned_are_pinned() -> None:
    req = (REPO_ROOT / "requirements-dev.txt").read_text(encoding="utf-8")
    for tool in ("pytest", "ruff"):
        assert any(line.startswith(f"{tool}==") for line in req.splitlines()), (
            f"{tool} must be pinned in requirements-dev.txt (CI installs it)"
        )
