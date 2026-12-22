#!/usr/bin/env python3
"""
Minimal, zero-dependency runnable prototype for skill-ai's Non-Linear Cognitive Mesh.

Implements the 3 core mechanics without scalar metric thresholds:
1. Dynamic Equilibrium: 2 opposing reference anchors + usable-outcome gate -> directional correction.
2. Cooperative Resonance: Shared BoardRecord contract so heterogeneous nodes communicate without sharing internal state.
3. Non-Computing Coordinator (08-coordinator-prune): Detects dead-end / loop / base violation,
   logs failure_path, archives edge_cases (never deletes), prunes, and reroutes.

Exports shared board to both CSV (Google Sheets ready) and JSONL.
"""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


ANCHOR_PAIRS: Dict[str, Tuple[str, str, str, str]] = {
    # pair_name: (left_drift, right_drift, push_if_left, push_if_right)
    "explore_vs_constraints": (
        "lean_open",
        "lean_rigid",
        "02-eliminate-archive",
        "07-ender-compose",
    ),
    "white_vs_black": (
        "lean_white",
        "lean_black",
        "03-dual-voice",
        "09-pragmatic-crystallize",
    ),
    "micro_vs_macro": (
        "lean_micro",
        "lean_macro",
        "04-scale-shift",
        "04-scale-shift",
    ),
}

FIELDNAMES = [
    "record_id",
    "timestamp",
    "task_id",
    "parent_id",
    "node_id",
    "record_type",
    "constraint_tier",
    "signal_class",
    "anchor_balance",
    "outcome_usable",
    "status",
    "summary",
    "failure_reason",
    "next_hint",
]


@dataclass
class BoardRecord:
    """Shared contract for cooperative resonance across decoupled nodes."""

    record_id: str
    timestamp: str
    task_id: str
    node_id: str
    record_type: str
    status: str
    summary: str
    next_hint: str
    parent_id: Optional[str] = None
    constraint_tier: str = "execution"
    signal_class: str = "unknown"
    anchor_balance: str = "balanced"
    outcome_usable: str = "untested"
    failure_reason: Optional[str] = None


class SharedBoard:
    """Append-only shared board (in-memory + CSV/JSONL export for Google Sheets/Cloud)."""

    def __init__(self, task_id: str) -> None:
        self.task_id = task_id
        self.records: List[BoardRecord] = []
        self._counter = 0

    def write(
        self,
        *,
        node_id: str,
        record_type: str,
        status: str,
        summary: str,
        next_hint: str,
        parent_id: Optional[str] = None,
        constraint_tier: str = "execution",
        signal_class: str = "unknown",
        anchor_balance: str = "balanced",
        outcome_usable: str = "untested",
        failure_reason: Optional[str] = None,
    ) -> BoardRecord:
        self._counter += 1
        rec = BoardRecord(
            record_id=f"R-{self._counter:04d}",
            timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            task_id=self.task_id,
            parent_id=parent_id,
            node_id=node_id,
            record_type=record_type,
            constraint_tier=constraint_tier,
            signal_class=signal_class,
            anchor_balance=anchor_balance,
            outcome_usable=outcome_usable,
            status=status,
            summary=summary,
            failure_reason=failure_reason,
            next_hint=next_hint,
        )
        self.records.append(rec)
        return rec

    def export(self, out_dir: Path) -> Tuple[Path, Path]:
        out_dir.mkdir(parents=True, exist_ok=True)
        csv_path = out_dir / "board.csv"
        jsonl_path = out_dir / "board.jsonl"

        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
            for rec in self.records:
                writer.writerow(asdict(rec))

        with jsonl_path.open("w", encoding="utf-8") as f:
            for rec in self.records:
                f.write(json.dumps(asdict(rec), ensure_ascii=False) + "\n")

        return csv_path, jsonl_path


def check_dynamic_equilibrium(
    *,
    pair_name: str,
    side_a_usable: bool,
    side_b_usable: bool,
) -> Tuple[str, Optional[str]]:
    """
    2-anchor directional balance check WITHOUT numeric thresholds.
    Determines drift direction purely from whether each opposing anchor keeps
    the outcome usable.
    """
    left_drift, right_drift, fix_left, fix_right = ANCHOR_PAIRS[pair_name]
    if side_a_usable and side_b_usable:
        return "balanced", None
    if side_a_usable and not side_b_usable:
        return left_drift, fix_left
    if not side_a_usable and side_b_usable:
        return right_drift, fix_right
    # Both sides fail -> dilemma -> compose a new result (Ender-Move)
    return "both_unusable", "07-ender-compose"


@dataclass
class CoordinatorBoss:
    """
    08-coordinator-prune: Non-computing coordinator.
    NEVER computes domain answers. Only detects loop / dead-end / base violation /
    unusable outcome, records failure_path, archives edge cases, prunes, and reroutes.
    """

    seen_signatures: set = field(default_factory=set)

    def inspect(self, board: SharedBoard, rec: BoardRecord) -> Optional[BoardRecord]:
        sig = (rec.node_id, rec.summary.strip().lower())
        is_loop = sig in self.seen_signatures
        self.seen_signatures.add(sig)

        failure_reason: Optional[str] = None
        reroute_to: Optional[str] = None
        archive_edge = False

        if rec.constraint_tier == "base" and rec.outcome_usable == "no":
            failure_reason = "base_constraint_violation"
            reroute_to = "01-anchor-present"
        elif is_loop:
            failure_reason = "loop_detected"
            reroute_to = "06-break-loop"
        elif rec.anchor_balance == "both_unusable":
            failure_reason = "dilemma_dead_end"
            reroute_to = "07-ender-compose"
            archive_edge = True
        elif rec.outcome_usable == "no":
            failure_reason = "unusable_outcome"
            reroute_to = rec.next_hint or "01-anchor-present"
            archive_edge = True

        if failure_reason is None:
            return None

        # Mark original branch as pruned (never deleted)
        rec.status = "pruned"

        if archive_edge:
            board.write(
                node_id="08-coordinator-prune",
                record_type="edge_case_archive",
                status="archived",
                parent_id=rec.record_id,
                constraint_tier=rec.constraint_tier,
                signal_class="noise_to_impact",
                anchor_balance=rec.anchor_balance,
                outcome_usable="untested",
                summary=f"Archived edge case from {rec.record_id}: {rec.summary}",
                next_hint="02-eliminate-archive",
            )

        return board.write(
            node_id="08-coordinator-prune",
            record_type="failure_path",
            status="rerouted",
            parent_id=rec.record_id,
            constraint_tier=rec.constraint_tier,
            signal_class="signal",
            anchor_balance=rec.anchor_balance,
            outcome_usable="no",
            summary=f"Pruned {rec.record_id} ({failure_reason}); reroute to {reroute_to}",
            failure_reason=failure_reason,
            next_hint=reroute_to,
        )


def run_demo(out_dir: Path) -> None:
    """Self-test demonstrating non-linear jumps, dynamic equilibrium, loop break, and Ender-Move."""
    board = SharedBoard(task_id="DEMO-001")
    boss = CoordinatorBoss()

    # 1. Start at 01-anchor-present (new constraint overrides old assumption)
    r1 = board.write(
        node_id="01-anchor-present",
        record_type="signal",
        status="active",
        constraint_tier="base",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="untested",
        summary="Current task requires solving under tight constraints without guessing.",
        next_hint="02-eliminate-archive",
    )
    boss.inspect(board, r1)

    # 2. Check dynamic equilibrium without numeric thresholds:
    #    both exploration & constraints are failing on binary A/B options -> dilemma!
    balance, correction = check_dynamic_equilibrium(
        pair_name="explore_vs_constraints",
        side_a_usable=False,
        side_b_usable=False,
    )
    r2 = board.write(
        node_id="02-eliminate-archive",
        record_type="hypothesis",
        status="active",
        parent_id=r1.record_id,
        constraint_tier="hard",
        signal_class="signal",
        anchor_balance=balance,
        outcome_usable="no",
        summary="Option A and Option B both fail under active constraints.",
        next_hint=correction or "07-ender-compose",
    )
    r2_boss = boss.inspect(board, r2)
    assert r2_boss is not None and r2_boss.failure_reason == "dilemma_dead_end"

    # 3. Repeat same dead-end statement -> Coordinator detects loop & jumps to 06-break-loop
    r3 = board.write(
        node_id="02-eliminate-archive",
        record_type="hypothesis",
        status="active",
        parent_id=r2_boss.record_id,
        constraint_tier="hard",
        signal_class="signal",
        anchor_balance=balance,
        outcome_usable="no",
        summary="Option A and Option B both fail under active constraints.",
        next_hint="02-eliminate-archive",
    )
    r3_boss = boss.inspect(board, r3)
    assert r3_boss is not None and r3_boss.failure_reason == "loop_detected"
    assert r3_boss.next_hint == "06-break-loop"

    # 4. Jump to 06-break-loop -> smash binary framing
    r4 = board.write(
        node_id="06-break-loop",
        record_type="signal",
        status="active",
        parent_id=r3_boss.record_id,
        constraint_tier="execution",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="untested",
        summary="Reframed: stop choosing A or B; compose from real constraints + resources.",
        next_hint="07-ender-compose",
    )
    boss.inspect(board, r4)

    # 5. Jump to 07-ender-compose -> construct new usable solution
    r5 = board.write(
        node_id="07-ender-compose",
        record_type="composed_result",
        status="active",
        parent_id=r4.record_id,
        constraint_tier="execution",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="yes",
        summary="Composed hybrid solution from constraints + archived edge case.",
        next_hint="09-pragmatic-crystallize",
    )
    assert boss.inspect(board, r5) is None

    # 6. Crystallize into reusable plain-language skill
    r6 = board.write(
        node_id="09-pragmatic-crystallize",
        record_type="crystallized_skill",
        status="verified",
        parent_id=r5.record_id,
        constraint_tier="execution",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="yes",
        summary="Skill verified: on A/B dilemma, archive failure, break loop, compose new path.",
        next_hint="done",
    )
    assert boss.inspect(board, r6) is None

    # 7. Also verify 1-sided drift detection (no numeric thresholds)
    drift, fix_node = check_dynamic_equilibrium(
        pair_name="white_vs_black",
        side_a_usable=True,
        side_b_usable=False,
    )
    assert drift == "lean_white" and fix_node == "03-dual-voice"

    csv_path, jsonl_path = board.export(out_dir)
    print(f"OK: {len(board.records)} records written")
    print(f"  CSV   (Google Sheets ready): {csv_path}")
    print(f"  JSONL (Agent log ready)    : {jsonl_path}")
    for rec in board.records:
        print(
            f"  [{rec.record_id}] {rec.node_id:<24} | {rec.record_type:<18} | "
            f"{rec.status:<8} | usable={rec.outcome_usable:<8} | next={rec.next_hint}"
        )


if __name__ == "__main__":
    run_demo(Path(__file__).resolve().parent.parent / "demo_output")
