# AGENTS.md

Instructions for any AI agent working in this repository. Read this first.

This file exists because the work is handed between agents (and humans). It records
what is not obvious from reading the files, and what was deliberately rejected. An
agent that skips it will re-introduce mistakes that already have tests.

---

## What this repository is

A **Non-Linear Modular Cognitive Mesh** for AI agents, written mostly in Thai:

- `nodes/` — the actual skills (one markdown file per node, `00`–`10`). Thai prose,
  English node ids. Loaded selectively, never all at once.
- `engine/mesh.py` — a zero-dependency Python prototype implementing the three core
  mechanics (dynamic equilibrium, shared board contract, non-computing coordinator).
- `schema/board.schema.json` — the shared-board record contract (CSV row / JSONL line).
- `tests/` + CI — the layer that keeps the nodes, the engine, the schema and the
  README consistent with each other.

The measure of everything is **usable outcome** ("ใช้งานได้จริงหรือไม่"). That is also
the measure of this repo's tooling: every claim a file makes must be backed by
something that actually runs.

## The one rule you must not break

**A node file must keep the node contract, and every jump target must exist.**

Each `nodes/NN-name.md` must contain: `**Trigger:**`, `**Action:**`, an
`Output / Jump` (or `Output`) section, and every backticked node id (pattern
`NN-...`) it mentions must exist as a file in `nodes/` and have a row in
`nodes/INDEX.md`. If you add a node, add all three (file + INDEX row + at least
one case in `evals/cases.yaml`). `tests/test_nodes.py` and `tests/test_evals.py`
fail the build otherwise — in both directions.

## Commands, in the order CI runs them

```bash
python -m pip install -r requirements-dev.txt

python3 engine/mesh.py      # demo + self-asserts; writes demo_output/ (gitignored)
pytest -q
ruff check engine tests
```

All three must pass before you push. CI (`.github/workflows/ci.yml`) runs them on
Python 3.10 and 3.12. (If `ci.yml` is absent, see the PR that added this file —
the writing integration lacked the separate workflows permission, so it must be
added manually once; the content is in that PR's description.)

## What was deliberately rejected. Do not re-introduce it.

| Tempting change | Why it is wrong here |
| --- | --- |
| Hard numeric thresholds such as "net gain > 1" in nodes 06/09 | The architecture's first mechanic is explicitly *no hard scalar thresholds*. The number was never calibrated and had no measurement method. Replaced with a qualitative worth check ("คุ้มไหม") plus the rule: if you want a number, define how it is actually measured first. `tests/test_nodes.py::test_no_hard_numeric_thresholds` guards this. |
| Jumping from `03-dual-voice` straight to `09-pragmatic-crystallize` | 09's trigger is an outcome that was **actually tested** usable. A clear explanation is not a tested outcome; routing there taught agents to crystallize skills from unverified prose. Fixed to route to `07-ender-compose`. Guarded by `tests/test_mesh.py::test_white_vs_black_right_fix_is_compose` and the eval case `ev-dual-voice-padding`. |
| Correcting `lean_black` (over-falsifying) with 09 | Same reasoning: crystallize can never be the remedy for over-criticizing, because it requires a tested outcome. The remedy is composing something real (`07-ender-compose`). |
| Pruning a path without naming the violated base constraint | "Never seen it done" / "probably impossible" is not evidence. Such a path goes to `10-no-excuse-search` first. |
| An automated scorer for `evals/` | It would measure the grader, not the skill. Cases are specifications until a real run records runtime, model, and observed node in `evals/runs.md`. |
| Sequential enforcement (`1 -> 2 -> 3`) or loading all nodes at once | The whole point of the mesh is non-linearity and selective activation. |
| Wholesale translating nodes to English | The nodes are written in Thai on purpose — the owner works in Thai. Node ids and code stay English. |

## Known traps

- **`demo_output/`** is produced by `python3 engine/mesh.py` and is gitignored.
  Never commit it, never "clean up" the demo to avoid writing it.
- **Loop detection is exact-duplicate only** (`node_id` + normalized summary), and
  **deadlock detection is a strict 4-record ping-pong window** (`A,B,A,B`). Both are
  honest heuristics, not general detectors. If you strengthen them, write the
  regression test first, and update node 08's wording to match what the code does.
- **Coordinator priority order matters**: base violation → loop → deadlock →
  dilemma → unusable. Reordering changes which `failure_reason` fires; tests
  pin it. Change the order only with a reason, and change the tests in the same commit.
- **`FIELDNAMES` in `engine/mesh.py` and the schema properties must stay in sync** —
  `tests/test_schema.py` compares them. Renaming a board field means updating engine,
  schema, and tests together.
- **Thai + ASCII mixing**: node ids are `NN-lowercase-ascii`. Keep Thai out of file
  names and out of board field values (`node_id`, `next_hint`).

## Conventions

- Node files stay short (roughly ≤ 40 lines): Trigger / Action / Output.
- One rule per line; a line containing "และ/แล้วก็" chaining two rules probably
  wants to be two lines.
- `reports/`-style generated files: none yet — if you generate, regenerate, never hand-edit.
- Commit messages state what changed and why it was necessary.

## When you are unsure

Write the assumption down (in the PR description or a comment), or ask. Do not
silently pick the convenient reading — node 00 exists to stop exactly that.
