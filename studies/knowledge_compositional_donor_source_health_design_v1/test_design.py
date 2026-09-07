from studies.knowledge_compositional_donor_source_health_design_v1.design import build_design, validate_design
from studies.knowledge_compositional_donor_source_health_design_v1.mechanical_basis import build_basis, validate_basis


def test_u0_starting_structure_is_unassisted_and_unselected() -> None:
    value = build_design(); validate_design(value); u0 = value["u0_starting_structure"]
    assert u0["input_width"] == 86
    assert u0["candidate_positive_screen"] is False
    assert u0["fixed_or_random_founder_scaffold"] is False
    assert u0["outcome_conditioned_source_selection"] is False


def test_experience_identifiability_is_exact_not_thresholded() -> None:
    value = build_design()
    assert value["experience_identifiability"]["informative_experience"] == "consistent_hidden_hypothesis_count == 1"
    assert value["experience_identifiability"]["no_arbitrary_choice_coverage_threshold"] is True


def test_d2_is_competence_linked_carrier_not_semantic_transfer_claim() -> None:
    value = build_design(); carrier = value["carrier_readout"]
    assert carrier["D2_requires_token_diff_vs_learned_delta_cut"] is True
    assert carrier["D2_requires_same_activation_learning_causal_correct_candidate"] is True
    assert carrier["semantic_decode_required_in_D"] is False


def test_positive_share_outer_product_is_graph_candidate_reachable() -> None:
    value = build_basis(); validate_basis(value); facts = value["source_facts"]
    assert facts["positive_argument_candidate_reachable"] is True
    assert facts["all_16_hidden_assignments_unique_positive_commit"] is True
    assert facts["all_16_hidden_assignments_component_cuts_exact_zero"] is True


def test_hidden_capacity_is_not_a_subject_visible_answer() -> None:
    facts = build_basis()["source_facts"]
    assert facts["all_16_hidden_assignments_pre_mask_residual_alias"] is True
    assert facts["hidden_capacity_absent_from_entity_reference_float_features"] is True
    assert facts["hidden_capacity_absent_from_ordinary86D_port_names"] is True


def test_design_is_zero_run_and_no_new_mechanism() -> None:
    value = build_design()
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["shared_runtime_change"] is False
