from studies.knowledge_post_86d_nonaliased_reservoir_readback_architecture_review_v1.review import build_review


def test_source_facts_all_pass() -> None:
    review = build_review()
    assert review["source_facts_passed"] == review["source_facts_total"] == 13


def test_architecture_contracts_all_pass() -> None:
    review = build_review()
    assert review["architecture_contracts_passed"] == review["architecture_contracts_total"] == 12


def test_dedicated_same_graph_query_projection_is_selected() -> None:
    review = build_review()
    direction = review["design_direction"]
    assert direction["selected_architecture"] == "dedicated_same_graph_epistemic_query_projection"
    assert direction["direct_signal_carrier_reuse"] is False
    assert direction["direct_operation_token_reuse"] is False
    assert direction["second_cognition_network"] is False
    assert direction["retrieval_candidate_authority"] == "receiver_local_content_id"
    assert direction["equal_best_distinct_content_policy"] == "fail_closed_no_readback"
    assert direction["next_action"] == "DESIGN_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK"


def test_nonselected_routes_remain_controls_or_rejected() -> None:
    architectures = build_review()["architectures"]
    assert architectures["thought_event_exact_dereference"]["disposition"] == "SHORT_HORIZON_CONTROL_ONLY"
    assert architectures["v0634_operation_space_association"]["disposition"] == "EXPLICIT_SIDE_EFFECT_CONTROL_ONLY"
    assert architectures["legacy_query_key_topk_router"]["disposition"] == "REJECT"
