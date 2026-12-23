#!/usr/bin/env python3
"""
Engineer Mechanisms Process engine for `skill-ai`.

The engineer-discipline layer on top of the Non-Linear Cognitive Mesh (mesh.py):

- 7 gates: G0 assess -> G1 plan -> G2 model -> G3 execute -> G4 stress -> G5 verdict -> G6 update
- TaskCard with PRE-REGISTERED predictions (written before seeing results; never edited after)
- PostHocGuard: flags post-hoc / rationalizing / hedging support for an answer
- stress_test: push until it breaks; report last usable point + changepoint
- Confidence hard-capped at 80% (the remaining 20% is the error/loss gap)
- Bayesian update from errors: loss is evidence for the next round, not a failure
- Every step writes to the shared board (reuses mesh.SharedBoard; exports CSV/JSONL)

Iron rules encoded here:
1. objective function is temporary (per task / context window), adjustable, versioned
2. prediction is written before testing; post-hoc support is rejected
3. confidence <= 80% always
4. wrong prediction -> recalculate (never rationalize)

Zero external dependencies. Run:
    python3 engine/engineer_process.py          # demo + self-check
    python3 engine/test_engineer_process.py     # test suite
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional

from mesh import SharedBoard

# --------------------------------------------------------------------------
# Constants

CONFIDENCE_CAP = 0.80            # hard ceiling for confidence (20% = error gap)
ERROR_BUDGET = 1.0 - CONFIDENCE_CAP
PSEUDO_COUNT = 6.0               # prior weight (in pseudo-observations) for the Beta update

GATE_ORDER = [
    "G0_assess", "G1_plan", "G2_model", "G3_execute",
    "G4_stress", "G5_verdict", "G6_update",
]

# Gate failure -> which mesh node to fall back to
GATE_TO_NODE = {
    "G0_assess": "06-break-loop",          # problem unclear -> smash the question frame
    "G1_plan": "04-scale-shift",           # planning stuck -> switch micro/macro view
    "G2_model": "03-dual-voice",           # hypothesis biased -> black voice attacks it
    "G3_execute": "08-coordinator-prune",  # loop/dead-end mid-run -> coordinator prunes
    "G4_stress": "05-signal-sifter",        # noisy stress data -> sift signal/noise
    "G5_verdict": "01-anchor-present",     # result contradicts old belief -> anchor on now
    "G6_update": "09-pragmatic-crystallize",  # round done -> crystallize the skill
}

# Post-hoc / rationalizing / hedging markers (heuristic seed list; extend freely)
HEDGING_MARKERS = [
    "จริงๆ แล้ว", "ที่จริงแล้ว", "ก็คงจะ", "พอดีว่า", "เพื่อให้ตรงกับ",
    "ย้อนกลับไปดูแล้ว", "เกือบถูกอยู่แล้ว",
    "in hindsight", "after all", "as it turns out", "to be fair",
    "arguably", "technically speaking",
]

# What each gate requires on the TaskCard before the work counts as "done"
GATE_REQUIREMENTS: Dict[str, List[str]] = {
    "G0_assess": ["objective_function", "objective_source", "objective_metric"],
    "G1_plan": ["plan", "test_points"],
    "G2_model": [
        "hypotheses", "axioms", "constraints", "predicted_outcome",
        "causal_paths", "tradeoffs", "blind_spots", "alternative_outcomes",
    ],
    "G3_execute": ["experiment_series", "trend_report"],
    "G4_stress": ["stress_result"],
    "G5_verdict": ["verdict"],
    "G6_update": ["confidence_log"],
}


# --------------------------------------------------------------------------
# TaskCard: one task, one temporary objective function, everything pre-registered

@dataclass
class TaskCard:
    """1 task = 1 temporary objective function + pre-registered prediction + evidence trail."""

    task_id: str = "TASK-000"

    # G0 assess
    objective_function: str = ""          # what the problem asks (one tangible sentence)
    objective_source: str = ""            # where it comes from (who/what data)
    objective_metric: str = ""            # how "correct" is measured
    objective_scope: str = "context_window"  # temporary: belongs to this task's context window
    objective_version: int = 1            # bumps every time the objective is adjusted

    # G1 plan
    plan: str = ""
    test_points: List[str] = field(default_factory=list)

    # G2 model
    observations: List[str] = field(default_factory=list)
    hypotheses: List[str] = field(default_factory=list)
    inferences: List[str] = field(default_factory=list)
    axioms: List[str] = field(default_factory=list)          # accepted conditions
    constraints: List[str] = field(default_factory=list)     # constraints inside the problem
    predicted_outcome: Optional[Dict] = None                 # pre-registered prediction
    causal_paths: List[Dict] = field(default_factory=list)   # root -> path -> pattern
    tradeoffs: List[str] = field(default_factory=list)
    blind_spots: List[str] = field(default_factory=list)
    alternative_outcomes: List[Dict] = field(default_factory=list)  # if wrong: which way, from what

    # G3-G6 (filled while running)
    experiment_series: Optional[List[float]] = None
    trend_report: Optional[Dict] = None
    stress_result: Optional[Dict] = None
    verdict: Optional[Dict] = None
    confidence_log: List[Dict] = field(default_factory=list)

    def adjust_objective(
        self,
        objective_function: Optional[str] = None,
        objective_metric: Optional[str] = None,
        objective_source: Optional[str] = None,
    ) -> "TaskCard":
        """Objective function is temporary: adjusting is allowed, but bumps the version."""
        if objective_function:
            self.objective_function = objective_function
        if objective_metric:
            self.objective_metric = objective_metric
        if objective_source:
            self.objective_source = objective_source
        self.objective_version += 1
        return self


# --------------------------------------------------------------------------
# Gate validation

def _nonempty(value) -> bool:
    if value is None:
        return False
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return bool(str(value).strip())


def validate_gates(card: TaskCard) -> List[Dict]:
    """Check all 7 gates. A gate passes only when its artifacts exist on the card."""
    results: List[Dict] = []
    for gate in GATE_ORDER:
        missing = [f for f in GATE_REQUIREMENTS[gate] if not _nonempty(getattr(card, f))]
        results.append({
            "gate": gate,
            "passed": not missing,
            "missing": missing,
            "reroute_node": None if not missing else GATE_TO_NODE[gate],
        })
    return results


def gate_coverage(results: List[Dict]) -> float:
    """Comparable metric: how many gates this task actually closed."""
    if not results:
        return 0.0
    return sum(1 for r in results if r["passed"]) / len(results)


# --------------------------------------------------------------------------
# PostHocGuard: no post-hoc / rationalizing / hedging support after the fact

def check_post_hoc(text: str) -> List[str]:
    """Return the hedging markers found in a rationale text (empty = clean)."""
    low = text.lower()
    return [m for m in HEDGING_MARKERS if m in low]


# --------------------------------------------------------------------------
# Confidence: hard cap 80% + Bayesian update (errors are evidence, not failure)

def cap_confidence(confidence: float) -> float:
    """Confidence may never exceed 80%: the other 20% stays open as the error gap."""
    return max(0.0, min(confidence, CONFIDENCE_CAP))


def bayes_update(prior: float, evidence: List[bool], pseudo: float = PSEUDO_COUNT) -> float:
    """
    Beta-Bernoulli update. Each outcome (True/False) is one piece of evidence:
    success adds to alpha, failure adds to beta. Posterior mean is capped at 80%.

    A failure LOWERS confidence (inverse motivation) and feeds the next round
    instead of being hidden or rationalized away.
    """
    p = min(max(prior, 0.01), 0.99)
    alpha, beta = p * pseudo, (1.0 - p) * pseudo
    for ok in evidence:
        if ok:
            alpha += 1.0
        else:
            beta += 1.0
    return cap_confidence(alpha / (alpha + beta))


# --------------------------------------------------------------------------
# G3: observe probability direction (trend) and variable change points

def observe_trend(series: List[float]) -> Dict:
    """Direction of the outcome series: up / down / flat + whether a real trend exists."""
    n = len(series)
    if n < 3:
        return {"direction": "unknown", "monotonic_fraction": 0.0, "has_signal": False}
    k = max(1, n // 3)
    head = sum(series[:k]) / k
    tail = sum(series[-k:]) / k
    spread = (max(series) - min(series)) or 1.0
    delta = tail - head
    if delta > 0.05 * spread:
        direction = "up"
    elif delta < -0.05 * spread:
        direction = "down"
    else:
        direction = "flat"
    ups = sum(1 for a, b in zip(series, series[1:]) if b > a)
    downs = sum(1 for a, b in zip(series, series[1:]) if b < a)
    monotonic_fraction = max(ups, downs) / (n - 1)
    has_signal = direction != "flat" and monotonic_fraction >= 0.6
    return {
        "direction": direction,
        "monotonic_fraction": round(monotonic_fraction, 2),
        "has_signal": has_signal,
    }


def detect_changepoint(series: List[float]) -> Optional[Dict]:
    """Variable change point: the index of the largest jump between consecutive points."""
    diffs = [abs(b - a) for a, b in zip(series, series[1:])]
    if not diffs:
        return None
    i = diffs.index(max(diffs))
    return {"index": i + 1, "jump": round(diffs[i], 2)}


# --------------------------------------------------------------------------
# G4: stress / tolerance test -- push it until it breaks

def stress_test(
    levels: List[float],
    measure: Callable[[float], float],
    slo: float,
) -> Dict:
    """
    Push the system level by level until it becomes unusable, then report the
    LAST USABLE point (measured against the problem's own objective/SLO, not feelings).
    """
    measured_series: List[float] = []
    last_usable: Optional[float] = None
    breaking_point: Optional[float] = None
    for level in levels:
        value = measure(level)
        measured_series.append(round(value, 2))
        if value < slo:
            last_usable = level
        else:
            breaking_point = level
            break
    margin_ratio = (
        round(last_usable / breaking_point, 3)
        if last_usable is not None and breaking_point is not None
        else None
    )
    return {
        "levels": levels,
        "measured_series": measured_series,
        "last_usable": last_usable,
        "breaking_point": breaking_point,
        "margin_ratio": margin_ratio,
    }


# --------------------------------------------------------------------------
# Demo: one full engineering round (wrong prediction -> recalculate -> pass)

def run_demo(out_dir: Optional[Path] = None) -> Dict:
    """
    Worked example of the whole process on one task:

    Task: find the max load (req/s) that still meets the 300ms latency SLO.
    Round 1 predicts a near-linear curve with the crossing near load 120.
    Reality bends upward sooner (quadratic term) -> breaking at 100, last usable 80.
    The prediction is WRONG -> recalculated hypothesis (not rationalized away),
    Bayesian update lowers confidence, round 2 re-verifies at 80 and passes.
    """
    if out_dir is None:
        out_dir = Path(__file__).resolve().parent.parent / "demo_output" / "eng"

    board = SharedBoard(task_id="ENG-DEMO-001")

    card = TaskCard(
        task_id="ENG-DEMO-001",
        objective_function="Find the max load (req/s) where latency stays below the 300 ms SLO",
        objective_source="System owner requirement + measured latency data",
        objective_metric="max_load(latency < 300ms)",
        plan=(
            "Measure latency at loads 40..160 step 20; find the breaking point; "
            "then re-verify the last usable load."
        ),
        test_points=[
            "latency(load) for load in 40..160 step 20",
            "re-verify at the last usable load",
        ],
        observations=[
            "Latency grows with load",
            "Growth looks slightly faster than linear at high load",
        ],
        hypotheses=["H1: latency is near-linear in load, slope about 1.4 ms/req"],
        inferences=["If linear, the SLO crossing should sit near load 120"],
        axioms=[
            "Queueing delay is non-negative and grows with concurrent work",
            "Causal order holds: load precedes measured latency",
        ],
        constraints=["SLO: latency < 300 ms", "Same hardware; no scaling during the test"],
        predicted_outcome={"shape": "rising, near-linear curve", "metric_value": 120.0, "direction": "up"},
        causal_paths=[
            {
                "root": "saturated processing queue",
                "path": "load up -> queue grows -> waiting time accumulates",
                "pattern": "latency curve bends upward as load increases",
            }
        ],
        tradeoffs=["Lower max load = safer latency but lower throughput"],
        blind_spots=["short bursts not yet measured", "cache behavior unknown"],
        alternative_outcomes=[
            {
                "direction": "latency bends up earlier than expected",
                "cause": "non-linear queue / resource saturation",
            }
        ],
    )

    # ---- G0-G2 gate check BEFORE running anything ---------------------------
    pre = validate_gates(card)
    pre_passed = [r["gate"] for r in pre if r["passed"]]
    pre_failed = [r["gate"] for r in pre if not r["passed"]]
    assert pre_passed == ["G0_assess", "G1_plan", "G2_model"]
    assert pre_failed == ["G3_execute", "G4_stress", "G5_verdict", "G6_update"]

    board.write(
        node_id="10-assess-objective",
        record_type="gate_check",
        status="active",
        constraint_tier="hard",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="untested",
        summary=(
            f"Gates pre-run: {', '.join(pre_passed)} passed; "
            f"{', '.join(pre_failed)} pending artifacts"
        ),
        next_hint="11-hypothesis-axioms",
    )
    board.write(
        node_id="11-hypothesis-axioms",
        record_type="prediction",
        status="active",
        constraint_tier="hard",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="untested",
        summary="Pre-registered prediction: SLO crossing near load 120 (rising, near-linear)",
        next_hint="13-tolerance-stress",
    )

    # ---- G3-G4: run the plan, observe trend/changepoint, stress to break -----

    def measure(load: float) -> float:
        # deterministic stand-in for the real system (quadratic term is the twist)
        return 90.0 + 1.5 * load + 0.006 * load * load

    stress = stress_test([40, 60, 80, 100, 120, 140, 160], measure, slo=300.0)
    trend = observe_trend(stress["measured_series"])
    changepoint = detect_changepoint(stress["measured_series"])

    card.experiment_series = stress["measured_series"]
    card.trend_report = {**trend, "changepoint": changepoint}
    card.stress_result = stress

    assert stress["last_usable"] == 80 and stress["breaking_point"] == 100
    assert trend["direction"] == "up" and trend["has_signal"] is True
    assert changepoint is not None and changepoint["index"] == 3

    board.write(
        node_id="13-tolerance-stress",
        record_type="experiment_result",
        status="active",
        constraint_tier="execution",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="untested",
        summary=(
            f"Measured series {stress['measured_series']}; trend={trend['direction']} "
            f"(monotonic={trend['monotonic_fraction']}); changepoint idx={changepoint['index']}"
        ),
        next_hint="13-tolerance-stress",
    )
    board.write(
        node_id="13-tolerance-stress",
        record_type="stress_result",
        status="active",
        constraint_tier="hard",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="yes",
        summary=(
            f"Stress to break: last usable load={stress['last_usable']}, "
            f"breaking={stress['breaking_point']}, margin={stress['margin_ratio']}"
        ),
        next_hint="14-bayes-confidence",
    )

    # ---- G5: verdict against the PRE-REGISTERED prediction -------------------
    predicted_best = card.predicted_outcome["metric_value"]      # 120.0
    actual_best = stress["last_usable"]                          # 80
    prediction_error = abs(predicted_best - actual_best) / actual_best
    assert round(prediction_error, 3) == 0.5

    # PostHocGuard demo: these verdict texts are forbidden support and get rejected
    bad_en = (
        "The result was wrong, but after all, in hindsight, we were almost right, "
        "so to be fair we tuned the threshold a bit."
    )
    bad_th = "ผลออกมาผิด แต่จริงๆ แล้ว เราก็เกือบถูกอยู่แล้ว"
    violations_en = check_post_hoc(bad_en)
    violations_th = check_post_hoc(bad_th)
    assert len(violations_en) >= 3 and len(violations_th) >= 2

    # Wrong -> recalculated hypothesis (NOT a nicer story about the old one)
    card.verdict = {
        "round": 1,
        "predicted": predicted_best,
        "actual": actual_best,
        "prediction_error": round(prediction_error, 3),
        "result": "wrong",
        "action": (
            "recalculate (post-hoc support rejected: "
            f"{len(violations_en)} EN / {len(violations_th)} TH markers)"
        ),
    }

    # ---- G6: Bayesian update; the loss is evidence for the next round --------
    c0 = 0.75
    c1 = bayes_update(c0, [False])       # error evidence lowers confidence
    c2 = bayes_update(c1, [True])         # re-verification after recalculation
    assert c1 < c0 and c2 > c1 and c2 <= CONFIDENCE_CAP

    recalculated_prediction = float(stress["last_usable"])       # 80.0
    verified = measure(recalculated_prediction) < 300.0
    assert verified is True

    card.verdict["round2"] = {
        "predicted": recalculated_prediction,
        "actual": float(stress["last_usable"]),
        "result": "pass" if verified else "wrong",
    }
    card.confidence_log = [
        {"stage": "prior", "value": round(c0, 3)},
        {"stage": "after_round1_error", "value": round(c1, 3)},
        {"stage": "after_round2_verify", "value": round(c2, 3)},
    ]

    board.write(
        node_id="14-bayes-confidence",
        record_type="verdict",
        status="verified",
        constraint_tier="hard",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="yes",
        summary=(
            f"Round1: predicted {predicted_best} vs actual {actual_best} -> WRONG -> "
            f"recalculate (post-hoc rejected); Round2: predicted {recalculated_prediction} "
            f"vs actual {stress['last_usable']} -> PASS"
        ),
        next_hint="14-bayes-confidence",
    )
    board.write(
        node_id="14-bayes-confidence",
        record_type="bayes_update",
        status="verified",
        constraint_tier="execution",
        signal_class="signal",
        anchor_balance="balanced",
        outcome_usable="yes",
        summary=(
            f"Confidence {c0:.3f} -> {c1:.3f} (error evidence) -> {c2:.3f} (verify evidence); "
            f"cap {CONFIDENCE_CAP} respected (20% error gap kept open)"
        ),
        next_hint="done",
    )

    # ---- Final gate coverage + comparable metrics ---------------------------
    post = validate_gates(card)
    coverage = gate_coverage(post)
    assert coverage == 1.0

    metrics = {
        "gate_coverage": f"{sum(1 for r in post if r['passed'])}/{len(post)}",
        "prediction_error_round1": round(prediction_error, 3),
        "tolerance": {
            "last_usable": stress["last_usable"],
            "breaking_point": stress["breaking_point"],
            "margin_ratio": stress["margin_ratio"],
        },
        "trend": trend,
        "changepoint": changepoint,
        "confidence_trail": card.confidence_log,
        "post_hoc_rejected": {"en": len(violations_en), "th": len(violations_th)},
        "board_records": len(board.records),
    }

    csv_path, jsonl_path = board.export(out_dir)

    print("== Engineer Mechanisms Process: demo run ==")
    print(f"[G0-G2] pre-run gates : {', '.join(pre_passed)} passed; {', '.join(pre_failed)} pending")
    print(f"[G3]    measured      : {stress['measured_series']}")
    print(
        f"[G3]    trend         : {trend['direction']} "
        f"(monotonic {trend['monotonic_fraction']}, signal={trend['has_signal']})"
    )
    print(f"[G3]    changepoint   : index {changepoint['index']} (jump {changepoint['jump']})")
    print(
        f"[G4]    stress        : last usable={stress['last_usable']} "
        f"breaking={stress['breaking_point']} margin={stress['margin_ratio']}"
    )
    print(
        f"[G5]    prediction    : {predicted_best} vs actual {actual_best} "
        f"-> error {prediction_error:.0%} -> WRONG -> recalculate"
    )
    print(
        f"[G5]    posthoc guard : rejected {len(violations_en)} EN + "
        f"{len(violations_th)} TH hedging markers"
    )
    print(
        f"[G5]    verdict       : round2 predicted {recalculated_prediction} "
        f"vs actual {stress['last_usable']} -> PASS"
    )
    print(f"[G6]    confidence    : {c0:.3f} -> {c1:.3f} -> {c2:.3f} (cap {CONFIDENCE_CAP})")
    print(f"[GATES] coverage      : {metrics['gate_coverage']} (100%)")
    print(f"[BOARD] {len(board.records)} records -> {csv_path} / {jsonl_path}")
    for rec in board.records:
        print(
            f"  [{rec.record_id}] {rec.node_id:<22} | {rec.record_type:<17} | "
            f"{rec.status:<8} | {rec.summary[:70]}"
        )

    return metrics


if __name__ == "__main__":
    run_demo()
