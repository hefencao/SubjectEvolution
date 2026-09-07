import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_activation_zero_attribution_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_zero_attribution_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"] == 20
    assert value["review_contract_passed"] == value["review_contract_total"] == 14
    ident = value["identifiability"]
    assert ident["unique_owner_identified"] is False
    assert ident["sender_full24_token_zero_explanation"].startswith("OPEN")
    assert ident["sender_nonzero_payload_but_receiver_address_support_disjoint_explanation"].startswith("OPEN")
    assert ident["accepted_payload_transport_corruption_explanation"].startswith("REJECT")
    assert ident["natural_nonzero_content_graph_response_failure"].startswith("NOT_IDENTIFIED")
    observer = value["next_observer_contract"]
    assert observer["development_only"] is True
    assert observer["fresh_identity_required"] is False
    assert observer["record_payload_address_overlap_count_and_mask"] is True
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["formal_effect_breadth_remains"] == "ZERO"
    assert value["new_mechanism_admitted"] is False
