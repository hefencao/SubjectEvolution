import json
from pathlib import Path

from studies.knowledge_unified_reentry_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_unified_knowledge_reentry_review_contract() -> None:
    review = build_review()
    assert review == json.loads((HERE / "review.json").read_text())
    assert review["source_fact_passed"] == review["source_fact_total"] == 19
    assert review["next_contract_passed"] == review["next_contract_total"] == 15
    assert review["candidate_disposition"]["same_generation_natural_immediate_epistemic_flow"]["decision"] == "SELECT_NEXT"
    assert review["candidate_disposition"]["inherited_reservoir_readback_maturation"]["decision"] == "PARK"
    assert review["simulation_runs"] == 0
    assert review["new_mechanism_admitted"] is False
    assert review["shared_runtime_change"] is False
    assert review["selection_v7_authorized"] is False
    assert review["next_component"] == "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_FLOW_OBSERVER"
