"""Schema tests: engine contract and board.schema.json must stay one contract.

FIELDNAMES in the engine and the schema properties are the same set of fields;
enum values written by the engine must be legal schema values. Validated with
jsonschema when available (it is in requirements-dev.txt), plus zero-dependency
structural checks that always run.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine.mesh import ANCHOR_PAIRS, FIELDNAMES, BoardRecord, SharedBoard

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schema" / "board.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

ENUMS = {name: prop["enum"] for name, prop in SCHEMA["properties"].items() if "enum" in prop}


def _sample_record() -> dict:
    board = SharedBoard(task_id="T-SCHEMA")
    rec = board.write(
        node_id="01-anchor-present",
        record_type="signal",
        status="active",
        summary="schema sample",
        next_hint="02-eliminate-archive",
    )
    from dataclasses import asdict

    return asdict(rec)


def test_schema_required_fields_covered_by_engine_fieldnames() -> None:
    required = set(SCHEMA["required"])
    properties = set(SCHEMA["properties"])
    assert required <= properties
    assert properties == set(FIELDNAMES), (
        f"engine/schema field drift: schema-only={properties - set(FIELDNAMES)}, "
        f"engine-only={set(FIELDNAMES) - properties}"
    )


def test_engine_record_is_schema_legal() -> None:
    sample = _sample_record()
    for field_name, allowed in ENUMS.items():
        value = sample[field_name]
        assert value in allowed, f"{field_name}={value!r} not in schema enum {allowed}"


def test_anchor_drift_values_are_schema_legal_or_documented() -> None:
    desc = SCHEMA["properties"]["anchor_balance"]["description"]
    # engine writes both_unusable on dilemma; the schema must document it
    assert "both_unusable" in desc


def test_board_record_dataclass_covers_all_fieldnames() -> None:
    from dataclasses import fields

    names = {f.name for f in fields(BoardRecord)}
    assert names == set(FIELDNAMES)


def test_engine_anchor_fix_nodes_are_schema_plain_node_ids() -> None:
    # node ids stay ASCII (schema/CSV safe), even though node prose is Thai.
    for pair in ANCHOR_PAIRS.values():
        for node in (pair[2], pair[3]):
            assert node.isascii() and " " not in node


def test_jsonschema_validation_if_available(tmp_path: Path) -> None:
    jsonschema = pytest.importorskip("jsonschema")  # in requirements-dev.txt
    sample = _sample_record()
    jsonschema.validate(instance=sample, schema=SCHEMA)
    broken = dict(sample)
    broken.pop("next_hint")  # required field
    try:
        jsonschema.validate(instance=broken, schema=SCHEMA)
    except jsonschema.ValidationError:
        pass
    else:
        raise AssertionError("schema must reject a record missing required field next_hint")


def test_schema_documented_drift_values_cover_engine_writes() -> None:
    drifts = set()
    for left_drift, right_drift, _, _ in ANCHOR_PAIRS.values():
        drifts.update({left_drift, right_drift})
    drifts.update({"balanced", "both_unusable"})
    desc = SCHEMA["properties"]["anchor_balance"]["description"]
    for drift in drifts:
        assert drift in desc, f"anchor_balance doc misses value written by engine: {drift}"
