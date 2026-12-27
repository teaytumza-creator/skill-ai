"""Eval spec tests: evals/cases.yaml stays consistent with the real nodes.

Cases are behavioral specifications (symptom -> node that must activate), not an
automated scorer — an automated scorer would measure the grader, not the skill.
These tests only enforce that the spec talks about nodes that exist, that every
node is exercised by at least one case, and that the YAML has no duplicate keys.
"""

from __future__ import annotations

from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")  # PyYAML, pinned in requirements-dev.txt

REPO_ROOT = Path(__file__).resolve().parent.parent
CASES_PATH = REPO_ROOT / "evals" / "cases.yaml"
NODES_DIR = REPO_ROOT / "nodes"


class UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate keys instead of silently keeping the last."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise ValueError(f"duplicate key {key!r} in {CASES_PATH}")
            seen.add(key)
        return super().construct_mapping(node, deep)


def _cases() -> list[dict]:
    return yaml.load(CASES_PATH.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)


def _node_ids() -> set[str]:
    return {p.stem for p in NODES_DIR.glob("[0-9][0-9]-*.md")}


def test_cases_reference_existing_nodes() -> None:
    for case in _cases():
        assert (NODES_DIR / f"{case['expect_node']}.md").is_file(), (
            f"{case['id']}: expect_node {case['expect_node']} does not exist"
        )
        for jump in case.get("expect_legal_jumps", []):
            assert (NODES_DIR / f"{jump}.md").is_file(), (
                f"{case['id']}: legal jump {jump} does not exist"
            )


def test_every_node_is_exercised_by_at_least_one_case() -> None:
    covered = set()
    for case in _cases():
        covered.add(case["expect_node"])
        covered.update(case.get("expect_legal_jumps", []))
    missing = _node_ids() - covered
    assert not missing, f"nodes with no eval case: {sorted(missing)}"


def test_case_ids_are_unique() -> None:
    ids = [case["id"] for case in _cases()]
    assert len(ids) == len(set(ids))


def test_every_case_has_trigger_and_expected_node() -> None:
    for case in _cases():
        assert case.get("id"), "case without id"
        assert case.get("trigger"), f"{case['id']}: case without trigger"
        assert case.get("expect_node"), f"{case['id']}: case without expect_node"


def test_run_log_template_exists_and_stays_a_log() -> None:
    runs = REPO_ROOT / "evals" / "runs.md"
    assert runs.is_file(), "evals/runs.md (the manual run log) is missing"
    text = runs.read_text(encoding="utf-8")
    assert "| " in text, "runs.md must keep its table header"
    # The log is honest by design: it ships empty and fills only with real runs.
    assert "บันทึกผลรันจริงเท่านั้น" in text
