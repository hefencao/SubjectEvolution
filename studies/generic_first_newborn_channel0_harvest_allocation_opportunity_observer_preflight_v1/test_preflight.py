import json
from pathlib import Path

from studies.generic_first_newborn_channel0_harvest_allocation_opportunity_observer_preflight_v1.preflight import (
    build_preflight,
)

HERE = Path(__file__).resolve().parent


def test_preflight_matches_canonical_artifact() -> None:
    assert build_preflight() == json.loads((HERE / "preflight.json").read_text())


def test_mechanical_qualification_and_hard_stop() -> None:
    result = build_preflight()
    assert result["source_fact_passed"] == result["source_fact_total"] == 14
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 12
    assert result["mechanical_case_count"] == 2
    assert result["mechanical_harvest_event_count"] == 8
    assert result["scientific_all32_runs"] == 0
    assert result["candidate_fresh_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["intervention_authorized"] is False
    assert result["scientific_interpretation_authorized"] is False
    assert result["next_component"] == (
        "REVIEW_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER_INFORMATION_VALUE"
    )
