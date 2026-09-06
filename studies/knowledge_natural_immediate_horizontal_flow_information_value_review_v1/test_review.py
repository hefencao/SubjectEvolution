import json
from pathlib import Path

from studies.knowledge_natural_immediate_horizontal_flow_information_value_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_information_value_review() -> None:
    review = build_review()
    assert review == json.loads((HERE / "review.json").read_text())
    assert review["source_fact_passed"] == review["source_fact_total"] == 17
    assert review["next_contract_passed"] == review["next_contract_total"] == 15
    assert review["candidate_disposition"]["run_fresh_panel_on_current_v0755_profile"]["decision"] == "REJECT"
    assert review["candidate_disposition"]["raise_mutation_rate_or_preplant_epistemic_addresses"]["decision"] == "REJECT"
    assert review["candidate_disposition"]["compose_accepted_operations_profile_for_knowledge_on"]["decision"] == "SELECT_NEXT"
    assert review["diagnosis"]["network_or_architecture_defect_claim"] is False
    assert review["diagnosis"]["mutation_rate_insufficiency_claim"] is False
    assert review["simulation_runs"] == 0
    assert review["fresh_scientific_runs"] == 0
    assert review["new_mechanism_admitted"] is False
    assert review["shared_runtime_change"] is False
    assert review["intervention_authorized"] is False
    assert review["selection_v7_authorized"] is False
    assert review["next_component"] == "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_ADDRESS_PROFILE_COMPOSITION"
