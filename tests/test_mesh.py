"""Engine tests for engine/mesh.py — the three core mechanics, honestly pinned.

Everything asserted here was observed against the real code, not the docs.
If you change engine behavior, change these tests in the same commit.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from engine.mesh import (
    ANCHOR_PAIRS,
    FIELDNAMES,
    CoordinatorBoss,
    SharedBoard,
    check_dynamic_equilibrium,
    run_demo,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
NODES_DIR = REPO_ROOT / "nodes"


def _board() -> SharedBoard:
    return SharedBoard(task_id="T-TEST")


def _write(board: SharedBoard, **overrides):
    defaults = dict(
        node_id="01-anchor-present",
        record_type="signal",
        status="active",
        summary="default summary",
        next_hint="02-eliminate-archive",
    )
    defaults.update(overrides)
    return board.write(**defaults)


# --- anchor pairs must point at nodes that really exist ---------------------


def test_anchor_pair_correction_targets_exist_as_node_files() -> None:
    for pair in ANCHOR_PAIRS.values():
        left_fix, right_fix = pair[2], pair[3]
        assert (NODES_DIR / f"{left_fix}.md").is_file(), left_fix
        assert (NODES_DIR / f"{right_fix}.md").is_file(), right_fix


def test_white_vs_black_right_fix_is_compose() -> None:
    # Regression: this used to be "09-pragmatic-crystallize", which is wrong —
    # crystallize requires an outcome already TESTED usable, so it can never be
    # the correction for over-falsifying (lean_black). The fix is to force
    # composing a real artifact.
    _, _, _, fix_right = ANCHOR_PAIRS["white_vs_black"]
    assert fix_right == "07-ender-compose"


# --- dynamic equilibrium: every branch of every pair ------------------------


def test_equilibrium_both_usable_is_balanced_for_every_pair() -> None:
    for pair in ANCHOR_PAIRS:
        drift, fix = check_dynamic_equilibrium(
            pair_name=pair, side_a_usable=True, side_b_usable=True
        )
        assert (drift, fix) == ("balanced", None)


def test_equilibrium_explore_pair_one_sided() -> None:
    drift, fix = check_dynamic_equilibrium(
        pair_name="explore_vs_constraints", side_a_usable=True, side_b_usable=False
    )
    assert (drift, fix) == ("lean_open", "02-eliminate-archive")
    drift, fix = check_dynamic_equilibrium(
        pair_name="explore_vs_constraints", side_a_usable=False, side_b_usable=True
    )
    assert (drift, fix) == ("lean_rigid", "07-ender-compose")


def test_equilibrium_white_pair_one_sided() -> None:
    drift, fix = check_dynamic_equilibrium(
        pair_name="white_vs_black", side_a_usable=True, side_b_usable=False
    )
    assert (drift, fix) == ("lean_white", "03-dual-voice")
    drift, fix = check_dynamic_equilibrium(
        pair_name="white_vs_black", side_a_usable=False, side_b_usable=True
    )
    assert (drift, fix) == ("lean_black", "07-ender-compose")


def test_equilibrium_micro_pair_self_correction() -> None:
    drift, fix = check_dynamic_equilibrium(
        pair_name="micro_vs_macro", side_a_usable=True, side_b_usable=False
    )
    assert (drift, fix) == ("lean_micro", "04-scale-shift")
    drift, fix = check_dynamic_equilibrium(
        pair_name="micro_vs_macro", side_a_usable=False, side_b_usable=True
    )
    assert (drift, fix) == ("lean_macro", "04-scale-shift")


def test_equilibrium_both_fail_is_dilemma_for_every_pair() -> None:
    for pair in ANCHOR_PAIRS:
        drift, fix = check_dynamic_equilibrium(
            pair_name=pair, side_a_usable=False, side_b_usable=False
        )
        assert drift == "both_unusable"
        assert fix == "07-ender-compose"  # Ender-Move


# --- coordinator: priority order and every failure reason ------------------


def test_coordinator_base_violation_reroutes_to_anchor() -> None:
    board = _board()
    boss = CoordinatorBoss()
    rec = _write(board, node_id="02-eliminate-archive", constraint_tier="base", outcome_usable="no")
    result = boss.inspect(board, rec)
    assert result is not None
    assert result.failure_reason == "base_constraint_violation"
    assert result.next_hint == "01-anchor-present"
    assert rec.status == "pruned"


def test_coordinator_exact_duplicate_summary_is_loop() -> None:
    board = _board()
    boss = CoordinatorBoss()
    first = _write(board, summary="same wording", outcome_usable="untested")
    assert boss.inspect(board, first) is None
    second = _write(board, summary="same wording", outcome_usable="untested")
    result = boss.inspect(board, second)
    assert result is not None
    assert result.failure_reason == "loop_detected"
    assert result.next_hint == "06-break-loop"


def test_coordinator_deadlock_ping_pong_window() -> None:
    board = _board()
    boss = CoordinatorBoss()
    # Four rounds with DIFFERENT summaries each time: exact-duplicate loop
    # detector must stay silent, the A,B,A,B window must fire.
    seq = ["03-dual-voice", "07-ender-compose", "03-dual-voice", "07-ender-compose"]
    result = None
    for i, node in enumerate(seq):
        rec = _write(
            board,
            node_id=node,
            summary=f"round {i}: unique wording",
            next_hint="07-ender-compose",
        )
        result = boss.inspect(board, rec)
        if i < 3:
            assert result is None, f"round {i} should not fail"
    assert result is not None
    assert result.failure_reason == "deadlock_detected"
    assert result.next_hint == "06-break-loop"
    assert rec.status == "pruned"


def test_coordinator_no_deadlock_on_non_alternating_sequence() -> None:
    board = _board()
    boss = CoordinatorBoss()
    seq = ["03-dual-voice", "03-dual-voice", "07-ender-compose", "07-ender-compose"]
    for i, node in enumerate(seq):
        rec = _write(board, node_id=node, summary=f"round {i}: unique wording")
        assert boss.inspect(board, rec) is None
    # A,B,B,A shape must not fire either
    board2 = _board()
    boss2 = CoordinatorBoss()
    seq2 = ["03-dual-voice", "07-ender-compose", "07-ender-compose", "03-dual-voice"]
    for i, node in enumerate(seq2):
        rec = _write(board2, node_id=node, summary=f"round {i}: unique wording")
        assert boss2.inspect(board2, rec) is None


def test_coordinator_dilemma_archives_edge_case() -> None:
    board = _board()
    boss = CoordinatorBoss()
    before = len(board.records)
    rec = _write(
        board,
        node_id="02-eliminate-archive",
        anchor_balance="both_unusable",
        outcome_usable="no",
    )
    result = boss.inspect(board, rec)
    assert result is not None
    assert result.failure_reason == "dilemma_dead_end"
    assert result.next_hint == "07-ender-compose"
    # original + edge archive + failure path
    assert len(board.records) == before + 3
    edge = board.records[-2]
    assert edge.record_type == "edge_case_archive"
    assert edge.status == "archived"
    assert edge.parent_id == rec.record_id


def test_coordinator_unusable_follows_next_hint() -> None:
    board = _board()
    boss = CoordinatorBoss()
    rec = _write(
        board,
        node_id="04-scale-shift",
        outcome_usable="no",
        next_hint="05-signal-sifter",
    )
    result = boss.inspect(board, rec)
    assert result is not None
    assert result.failure_reason == "unusable_outcome"
    assert result.next_hint == "05-signal-sifter"


def test_coordinator_healthy_records_pass_through() -> None:
    board = _board()
    boss = CoordinatorBoss()
    rec = _write(
        board,
        node_id="07-ender-compose",
        record_type="composed_result",
        outcome_usable="yes",
    )
    assert boss.inspect(board, rec) is None
    assert rec.status == "active"  # not pruned


def test_pruned_records_are_never_deleted() -> None:
    board = _board()
    boss = CoordinatorBoss()
    rec = _write(board, summary="failing work", outcome_usable="no", next_hint="01-anchor-present")
    assert boss.inspect(board, rec) is not None
    assert rec.status == "pruned"
    assert rec in board.records  # pruned, not removed


# --- export round-trip -------------------------------------------------------


def test_export_csv_and_jsonl_round_trip(tmp_path: Path) -> None:
    board = _board()
    boss = CoordinatorBoss()
    _write(board, summary="first")
    rec = _write(board, summary="second", outcome_usable="no", next_hint="01-anchor-present")
    boss.inspect(board, rec)

    csv_path, jsonl_path = board.export(tmp_path)

    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(board.records)
    assert list(rows[0].keys()) == FIELDNAMES

    lines = jsonl_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == len(board.records)
    parsed = [json.loads(line) for line in lines]
    assert parsed[0]["record_id"] == board.records[0].record_id
    assert parsed[0]["task_id"] == board.task_id


# --- the README claim: the demo actually runs -------------------------------


def test_run_demo_smoke(tmp_path: Path) -> None:
    run_demo(tmp_path)
    assert (tmp_path / "board.csv").is_file()
    assert (tmp_path / "board.jsonl").is_file()
