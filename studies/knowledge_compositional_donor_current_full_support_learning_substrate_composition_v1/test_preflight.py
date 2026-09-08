from studies.knowledge_compositional_donor_current_full_support_learning_substrate_composition_v1.preflight import build_preflight, validate_preflight


def test_preflight_contract() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert value['source_facts']['topology_trace_exact_all_generations'] is True
    assert 'lineages_ever_fact_feedback_and_eligibility' in value['joint_supply']
