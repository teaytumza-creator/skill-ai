"""Node contract tests: every node file keeps its shape and its jumps resolve.

The nodes ARE the product (the skills). These tests keep the "skills written
wrong" class of bug from coming back:
- a node that lost its Trigger/Action/Output shape,
- a jump target pointing at a node that does not exist,
- INDEX.md drifting away from the real files,
- uncalibrated hard numeric thresholds sneaking back in.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NODES_DIR = REPO_ROOT / "nodes"

NODE_FILE_RE = re.compile(r"^(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
NODE_ID_RE = re.compile(r"`(\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*)`")


def _node_files() -> list[Path]:
    files = [p for p in sorted(NODES_DIR.glob("*.md")) if p.name != "INDEX.md"]
    assert files, "nodes/ unexpectedly empty"
    return files


def _node_ids_in_file(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return set(NODE_ID_RE.findall(text))


def test_every_node_filename_is_two_digit_lowercase() -> None:
    for path in _node_files():
        assert NODE_FILE_RE.match(path.name), path.name


def test_every_node_has_the_required_sections() -> None:
    for path in _node_files():
        text = path.read_text(encoding="utf-8")
        assert "**Trigger:**" in text, f"{path.name}: missing Trigger"
        assert "**Action:**" in text, f"{path.name}: missing Action"
        assert ("**Output / Jump:**" in text) or ("**Output:**" in text) or (
            "## Output" in text
        ), f"{path.name}: missing Output/Jump"


def test_every_backticked_node_id_exists_as_file() -> None:
    for path in _node_files():
        for node_id in _node_ids_in_file(path):
            target = NODES_DIR / f"{node_id}.md"
            assert target.is_file(), f"{path.name} references missing node {node_id}"


def test_index_table_lists_exactly_the_real_node_files() -> None:
    index = (NODES_DIR / "INDEX.md").read_text(encoding="utf-8")
    real_ids = {p.stem for p in _node_files()}
    listed_ids = set(NODE_ID_RE.findall(index))
    assert listed_ids == real_ids, (
        f"INDEX.md drift: listed-but-missing={listed_ids - real_ids}, "
        f"files-but-not-listed={real_ids - listed_ids}"
    )


def test_node_numbers_are_unique() -> None:
    numbers = [NODE_FILE_RE.match(p.name).group(1) for p in _node_files()]
    assert len(numbers) == len(set(numbers))


def test_no_hard_numeric_thresholds() -> None:
    # "net gain > 1" style thresholds were deliberately removed: the number was
    # never calibrated and the architecture's first mechanic forbids hard scalar
    # thresholds. Do not re-introduce them without a real measurement method.
    for path in _node_files():
        text = path.read_text(encoding="utf-8")
        assert "> 1" not in text, f"{path.name}: hard threshold '> 1' found"
        assert ">1" not in text, f"{path.name}: hard threshold '>1' found"


def test_result_first_and_no_ceremony_are_stated_at_base() -> None:
    # The owner's working philosophy must stay first-class in the base node.
    text = (NODES_DIR / "00-base-constraints.md").read_text(encoding="utf-8")
    assert "ผลลัพธ์มาก่อน" in text
    assert "พิธีกรรม" in text


def test_no_excuse_node_exists_and_guards_the_claim() -> None:
    text = (NODES_DIR / "10-no-excuse-search.md").read_text(encoding="utf-8")
    assert "ข้ออ้าง" in text
    # A dead-end claim must be archived, never silently deleted.
    assert "edge_case_archive" in text


def test_dual_voice_must_not_jump_straight_to_crystallize() -> None:
    # Regression: 03 used to route "passed and clear" straight to 09, but 09's
    # trigger is an outcome that was actually TESTED usable.
    text = (NODES_DIR / "03-dual-voice.md").read_text(encoding="utf-8")
    assert "07-ender-compose" in text
    assert "ห้ามขึ้น `09-pragmatic-crystallize`" in text


def test_eliminate_requires_named_violation_or_search() -> None:
    text = (NODES_DIR / "02-eliminate-archive.md").read_text(encoding="utf-8")
    assert "ระบุได้ว่าละเมิดฐานข้อไหน" in text
    assert "10-no-excuse-search" in text


def test_coordinator_node_names_deadlock() -> None:
    # ARCHITECTURE 1.3 promises deadlock watching; the node and engine must both
    # actually say/show it.
    text = (NODES_DIR / "08-coordinator-prune.md").read_text(encoding="utf-8")
    assert "deadlock" in text
