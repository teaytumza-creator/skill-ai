#!/usr/bin/env python3
"""
Test suite for engine/engineer_process.py (zero dependency).

Run: python3 engine/test_engineer_process.py
Exit code 0 = all tests passed.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from typing import List

import engineer_process as ep
from engineer_process import (
    CONFIDENCE_CAP,
    ERROR_BUDGET,
    GATE_ORDER,
    GATE_TO_NODE,
    TaskCard,
    bayes_update,
    cap_confidence,
    check_post_hoc,
    detect_changepoint,
    gate_coverage,
    observe_trend,
    stress_test,
    validate_gates,
)

TESTS: List = []


def test(fn):
    TESTS.append(fn)
    return fn


# ---------------------------------------------------------------------------
# Confidence rules (cap 80%, 20% error gap, Bayesian update)

@test
def test_confidence_cap():
    assert cap_confidence(0.95) == 0.80
    assert cap_confidence(1.0) == 0.80
    assert cap_confidence(0.5) == 0.5
    assert CONFIDENCE_CAP == 0.80 and abs(ERROR_BUDGET - 0.20) < 1e-9


@test
def test_bayes_update_directions():
    assert bayes_update(0.75, [False]) < 0.75                # error lowers confidence
    assert bayes_update(0.60, [True] * 5) > 0.60             # success raises it
    assert bayes_update(0.60, [True] * 5) <= CONFIDENCE_CAP  # ...but never past 80%
    mid = bayes_update(0.70, [True, True, False])
    assert 0.55 < mid <= CONFIDENCE_CAP                      # mixed evidence stays in between


# ---------------------------------------------------------------------------
# PostHocGuard (no post-hoc / rationalizing / hedging support)

@test
def test_post_hoc_guard():
    assert "in hindsight" in check_post_hoc("... but in hindsight we were close")
    assert "after all" in check_post_hoc("after all it kind of worked")
    thai = check_post_hoc("จริงๆ แล้ว เราก็เกือบถูกอยู่แล้ว")
    assert "จริงๆ แล้ว" in thai and "เกือบถูกอยู่แล้ว" in thai
    assert check_post_hoc("Prediction was 120, measured 80, recalculating.") == []


# ---------------------------------------------------------------------------
# G3: trend + changepoint observation

@test
def test_trend_detection():
    up = observe_trend([1, 2, 3, 4, 5])
    assert up["direction"] == "up" and up["has_signal"] is True
    down = observe_trend([9, 7, 5, 3, 1])
    assert down["direction"] == "down" and down["has_signal"] is True
    flat = observe_trend([5, 5, 5, 5, 5])
    assert flat["direction"] == "flat" and flat["has_signal"] is False


@test
def test_changepoint():
    cp = detect_changepoint([1, 2, 2.1, 2.2, 8, 8.1])
    assert cp is not None and cp["index"] == 4 and cp["jump"] == 5.8


# ---------------------------------------------------------------------------
# G4: stress to break, last usable point measured against the objective

@test
def test_stress_to_break():
    def measure(load: float) -> float:
        return 90.0 + 1.5 * load + 0.006 * load * load

    res = stress_test([40, 60, 80, 100, 120], measure, slo=300.0)
    assert res["last_usable"] == 80
    assert res["breaking_point"] == 100
    assert res["margin_ratio"] == 0.8
    assert res["measured_series"] == [159.6, 201.6, 248.4, 300.0]


# ---------------------------------------------------------------------------
# Gate validation

@test
def test_gates_full_card_passes_all():
    card = _full_card()
    results = validate_gates(card)
    assert all(r["passed"] for r in results), results
    assert gate_coverage(results) == 1.0


@test
def test_gates_empty_card_fails_with_reroutes():
    results = validate_gates(TaskCard())
    assert not any(r["passed"] for r in results)
    for r in results:
        assert r["reroute_node"] == GATE_TO_NODE[r["gate"]]
        assert r["missing"], r


@test
def test_gate_constants():
    expected = [
        "G0_assess", "G1_plan", "G2_model", "G3_execute",
        "G4_stress", "G5_verdict", "G6_update",
    ]
    assert GATE_ORDER == expected
    assert all(GATE_TO_NODE[g] for g in GATE_ORDER)


# ---------------------------------------------------------------------------
# Objective function is temporary but versioned

@test
def test_objective_is_temporary_and_versioned():
    card = TaskCard(objective_function="old", objective_source="src", objective_metric="m")
    card.adjust_objective(objective_function="new objective")
    assert card.objective_function == "new objective"
    assert card.objective_version == 2
    assert card.objective_scope == "context_window"


# ---------------------------------------------------------------------------
# End-to-end demo run (wrong prediction -> recalculate -> pass)

@test
def test_demo_end_to_end():
    out = Path(tempfile.mkdtemp())
    metrics = ep.run_demo(out)
    assert metrics["gate_coverage"] == "7/7"
    assert metrics["prediction_error_round1"] == 0.5
    assert (out / "board.csv").exists() and (out / "board.jsonl").exists()
    trail = [c["value"] for c in metrics["confidence_trail"]]
    assert trail[0] == 0.75
    assert trail[1] < trail[0] and trail[2] > trail[1] and trail[2] <= 0.8
    assert metrics["tolerance"]["last_usable"] == 80
    assert metrics["tolerance"]["breaking_point"] == 100


def _full_card() -> TaskCard:
    return TaskCard(
        task_id="T-1",
        objective_function="obj",
        objective_source="src",
        objective_metric="metric",
        plan="plan",
        test_points=["p1"],
        hypotheses=["H"],
        axioms=["A"],
        constraints=["C"],
        predicted_outcome={"metric_value": 1.0},
        causal_paths=[{"root": "r"}],
        tradeoffs=["t"],
        blind_spots=["b"],
        alternative_outcomes=[{"direction": "d"}],
        experiment_series=[1.0, 2.0],
        trend_report={"direction": "up"},
        stress_result={"last_usable": 1},
        verdict={"result": "pass"},
        confidence_log=[{"stage": "prior", "value": 0.7}],
    )


def main() -> int:
    failed = 0
    for fn in TESTS:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {fn.__name__}: {exc}")
    total = len(TESTS)
    print(f"\n{total - failed}/{total} tests passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
