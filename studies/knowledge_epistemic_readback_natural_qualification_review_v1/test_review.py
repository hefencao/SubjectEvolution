from studies.knowledge_epistemic_readback_natural_qualification_review_v1.review import build_review, CLASSIFICATION, NEXT_COMPONENT


def test_review_source_facts_all_pass() -> None:
    r = build_review()
    assert r["source_facts_passed"] == r["source_facts_total"] == 16


def test_review_contracts_all_pass() -> None:
    r = build_review()
    assert r["review_contracts_passed"] == r["review_contracts_total"] == 22


def test_review_blocks_direct_utility_and_selects_activation_preflight() -> None:
    r = build_review()
    assert r["classification"] == CLASSIFICATION
    assert r["next_component"] == NEXT_COMPONENT
    assert r["simulation_runs"] == r["simulation_step_calls"] == 0
    assert r["shared_runtime_change"] is False
    c = r["review_contracts"]
    assert c["direct_utility_panel_before_activation_composition_is_rejected"] is True
    assert c["information_effect_requires_cost_matched_payload_neutralization_control"] is True
    assert c["net_utility_control_keeps_actual_readback_cost_in_treated_arm"] is True
