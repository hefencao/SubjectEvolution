import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_effect_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_token_content_effect_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"] == 14
    assert value["contract_passed"] == value["contract_total"] == 25
    assert value["selected_estimand"] == "NATURAL_TOKEN_CONTENT_ONLY_CAUSAL_PENETRATION"
    assert value["candidate_routes"]["fresh_union_l7_all_ingress_cut"]["decision"] == "DEFER_AS_PRIMARY"
    assert value["candidate_routes"]["natural_token_content_only_cut"]["decision"] == "SELECT"
    assert value["design"]["token_content_cut"].startswith("preserve port86")
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["consumed_760_reruns"] == 0
    assert value["shared_runtime_change"] is False
    assert value["natural_token_content_effect_qualified"] is False
    assert value["selection_v7_authorized"] is False
    assert value["next_component"] == "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_REPLAY"
