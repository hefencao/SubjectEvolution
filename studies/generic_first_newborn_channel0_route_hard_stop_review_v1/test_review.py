import json
from pathlib import Path

from studies.generic_first_newborn_channel0_route_hard_stop_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_route_hard_stop_contract() -> None:
    review = build_review()
    assert review == json.loads((HERE / "review.json").read_text())
    assert review["source_fact_passed"] == review["source_fact_total"] == 14
    assert review["review_contract_passed"] == review["review_contract_total"] == 13
    assert review["options"]["pause_generic_lifecycle_and_return_to_unified_cognition_knowledge"] == "SELECT"
    assert review["options"]["add_another_observer"].startswith("REJECT")
    assert review["simulation_runs"] == 0
    assert review["new_observer_runs"] == 0
    assert review["intervention_authorized"] is False
    assert review["next_component"] == "REVIEW_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_REENTRY_AFTER_GENERIC_LIFECYCLE_SPLIT"
