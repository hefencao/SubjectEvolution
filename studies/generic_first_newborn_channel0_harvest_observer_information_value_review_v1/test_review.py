import json
from pathlib import Path

from studies.generic_first_newborn_channel0_harvest_observer_information_value_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_review_matches_canonical_artifact() -> None:
    assert build_review() == json.loads((HERE / "review.json").read_text())


def test_information_value_contract() -> None:
    result = build_review()
    assert result["source_fact_passed"] == result["source_fact_total"] == 10
    assert result["review_contract_passed"] == result["review_contract_total"] == 11
    assert result["simulation_runs"] == 0
    assert result["scientific_replay_runs"] == 0
    assert result["candidate_fresh_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["intervention_authorized"] is False
    assert result["options"]["A_run_one_all32_passive_replay"]["decision"] == "SELECT"
    assert result["options"]["D_continue_attribution_after_replay_automatically"]["decision"].startswith("REJECT")
    assert result["next_component"] == "PREFLIGHT_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER_PANEL"
