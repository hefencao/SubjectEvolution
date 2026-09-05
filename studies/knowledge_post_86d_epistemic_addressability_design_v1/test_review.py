from studies.knowledge_post_86d_epistemic_addressability_design_v1.review import (
    CLASSIFICATION,
    NEXT,
    build_review,
)


def test_source_facts_and_design_checks_all_pass_without_simulation() -> None:
    review = build_review()
    assert review["classification"] == CLASSIFICATION
    assert review["next_p0"] == NEXT
    assert review["simulation_runs"] == 0
    assert review["fresh_scientific_runs"] == 0
    assert review["shared_runtime_change"] is False
    assert review["new_mechanism"] is False
    assert review["source_fact_passed"] == review["source_fact_total"] == 7
    assert review["mechanical_design_checks_passed"] == review["mechanical_design_checks_total"] == 9


def test_current_gap_is_real_on_accepted_86d_plus_25d_abi() -> None:
    review = build_review()
    assert review["current_descriptor_error"] == "unclassified SubjectVM input port: epistemic-packet-present"
    assert review["mechanical_design_checks"]["candidate_bijection_is_111_leaves"]
    assert review["mechanical_design_checks"]["disabled_descriptor_remains_exact_existing_86d"]


def test_structured_candidate_is_fifth_symmetric_root_family() -> None:
    review = build_review()
    candidate = review["candidates"]["structured_epistemic_evidence"]
    assert abs(candidate["root_mass"] - 0.2) < 1e-12
    assert candidate["presence_probability_token24"] == 0.1
    assert candidate["thought_token_branch_mass_token24"] == 0.1
    assert candidate["token0_probability_token24"] == 1.0 / 240.0
    assert candidate["verdict"] == "ADMIT_MECHANICAL_PREFLIGHT"


def test_token_width_expansion_is_local_only_for_structured_candidate() -> None:
    review = build_review()
    structured = review["candidates"]["structured_epistemic_evidence"]
    flat = review["candidates"]["flat_epistemic_children"]
    assert structured["presence_width_local"] is True
    assert structured["thought_token_branch_width_local"] is True
    assert structured["token0_probability_token48"] == 1.0 / 480.0
    assert flat["presence_width_local"] is False
    assert flat["verdict"] == "REJECT_WIDTH_COUPLED_INTERNAL_FLATNESS"


def test_old_fact_subtrees_change_only_by_common_new_root_factor() -> None:
    review = build_review()
    checks = review["mechanical_design_checks"]
    assert checks["enabled_root_has_five_symmetric_families"]
    assert checks["old_four_leaf_probabilities_share_only_common_root_factor"]


def test_selected_design_addresses_generic_epistemic_evidence_not_packet_transport() -> None:
    selected = build_review()["selected_design"]
    assert selected["root_family"] == "epistemic"
    assert selected["generic_modality"] == "evidence"
    assert selected["paths"]["presence"] == ["epistemic", "evidence", "presence"]
    assert selected["paths"]["thought_token"][-1] == "coordinate-N"
    assert "not the physical packet transport" in selected["why_generic_evidence_not_packet"]
    assert selected["knowledge_truth_semantics_added"] is False
    assert selected["reservoir_readback_added"] is False


def test_design_reuses_existing_probability_owner_without_new_weights() -> None:
    selected = build_review()["selected_design"]
    assert "existing admitted schema-tree sibling symmetry" in selected["probability_owner"]
    assert "no family weight" in selected["probability_owner"]
    assert selected["runtime_storage_change"] is False
    assert selected["flat_port_genotype_change"] is False
