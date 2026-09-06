import json
from pathlib import Path

from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_panel_preflight_contract() -> None:
    result = build_preflight()
    assert result == json.loads((HERE / "preflight.json").read_text())
    assert result["source_fact_passed"] == result["source_fact_total"] == 13
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 14
    assert result["scientific_all32_runs"] == 0
    assert result["candidate_fresh_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["intervention_authorized"] is False
    assert result["next_component"] == "REVIEW_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER_PANEL_TARGET_FREEZE"
