from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen():
    return json.loads((HERE / "development_runner_preflight.json").read_text())


def test_contracts_complete():
    r = frozen()
    assert r["mechanical_contract_passed"] == r["mechanical_contract_total"] == 18


def test_development_only_and_no_fresh656():
    r = frozen()
    assert r["development_seeds"] == [5204, 5205]
    assert r["fresh_scientific_runs"] == 0
    assert all(not (656101 <= row["seed"] <= 656164) for row in r["development_summaries"])


def test_source_absence_is_typed_not_negative():
    r = frozen()
    absent = r["source_absent_schema"]
    assert absent["source_available"] is False
    assert absent["tracked_positive_income_any"] is None
    assert absent["positive_income_but_energy_not_ready"] is None
    assert absent["source_absent_not_flow_negative"] is True


def test_two_development_cases_preserve_distinct_flow_shapes():
    rows = {row["seed"]: row for row in frozen()["development_summaries"]}
    assert rows[5204]["nonenergy_harvest_success_without_energy_channel"] is True
    assert rows[5204]["tracked_positive_income_any"] is False
    assert rows[5205]["tracked_positive_income_any"] is True
    assert rows[5205]["positive_income_but_energy_not_ready"] is True


def test_handoff():
    r = frozen()
    assert r["classification"] == "FIRST_NEWBORN_ENERGY_FLOW_FORMAL_PIPELINE_MECHANICALLY_VALID_PREREGISTRATION_REVIEW_NEXT"
    assert r["next_component"] == "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_PREREGISTRATION"
