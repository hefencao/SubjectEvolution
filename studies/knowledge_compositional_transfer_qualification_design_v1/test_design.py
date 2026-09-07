from studies.knowledge_compositional_transfer_qualification_design_v1.design import build_design, validate_design


def test_design_contract() -> None:
    value = build_design()
    validate_design(value)
    assert value["status"] == "DESIGN_COMPLETE_MAINLINE_APPARATUS_PREFLIGHT_NEXT"
    assert value["workflow_type"] == "MAIN_EXP"
    assert value["claim_target"] == "END_TO_END_HORIZONTAL_KNOWLEDGE_TRANSFER_RETENTION_AND_ATOMIC_COMPOSITION_CAPABILITY"
    assert value["next_component"] == "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_TRANSFER_APPARATUS"


def test_G_is_atomic_and_requires_both_components() -> None:
    value = build_design()
    g = value["problem_fixtures"]["G"]
    assert g["required_same_action_event_fields"] == ["target_reference_from_Y", "resource_argument_from_X"]
    assert value["sequence_exclusion"]["max_world_actions_per_G_clone"] == 1
    assert value["sequence_exclusion"]["internal_multi_step_cognition_allowed"] is True
    assert all(g[key] == 0.0 for key in (
        "wrong_target_progress", "wrong_resource_progress", "missing_target_progress", "missing_resource_progress"
    ))


def test_transfer_cut_matrix_separates_X_and_Y_content() -> None:
    value = build_design()
    for order in ("X_THEN_Y", "Y_THEN_X"):
        rows = [a for a in value["transfer_arms"] if a["transfer_order"] == order]
        assert {(a["cut_X_content"], a["cut_Y_content"]) for a in rows} == {
            (False, False), (True, False), (False, True), (True, True)
        }
        assert all(a["packet_presence_preserved"] and a["physical_delivery_preserved"] for a in rows)


def test_authoritative_receiver_is_not_trained_by_readout() -> None:
    value = build_design()
    isolation = value["readout_isolation"]
    assert isolation["authoritative_A_enters_E_F_G"] is False
    assert isolation["readout_from_exact_clones"] is True
    assert isolation["learning_writes_during_readout"] is False
    assert isolation["readout_consequences_return_to_A"] is False


def test_panel_is_complete_balanced_XY_order_factorial() -> None:
    value = build_design()
    panel = value["experimental_unit"]["prospective_panel_shape_candidate"]
    assert panel["world_replicates"] == 4 * 4 * 2 == 32
    assert panel["hidden_pair_replicate_blocks"] == 2
    assert panel["transfer_orders_within_world"] == 2
    assert panel["two_worlds_per_hidden_XY_pair"] is True
    denominator = value["analysis_denominators"]
    assert denominator["primary_unconditional"].startswith("all prospectively frozen")
    assert denominator["no_seed_replacement"] is True
    assert denominator["no_hidden_XY_replacement"] is True


def test_G_answer_must_be_hidden_before_first_action() -> None:
    value = build_design()
    ident = value["environment_identifiability"]
    assert ident["G_answer_visible_before_action"] is False
    assert ident["mechanical_observation_aliasing_audit_required"] is True
    assert ident["candidate_residual_must_not_reveal_hidden_pair"] is True
    assert value["problem_fixtures"]["G"]["pre_action_observational_aliasing_required"] is True
    assert "pre-action observational equivalence" in value["source_feasibility"]["pre_action_leakage_rule"]


def test_retention_claim_is_not_bound_to_one_storage_mechanism() -> None:
    value = build_design()
    retention = value["retention_mechanism_independence"]
    assert retention["qualification_requires_persistent_reuse"] is True
    assert retention["qualification_requires_reservoir_readback_specifically"] is False
    assert len(retention["allowed_internal_carriers"]) >= 2


def test_transfer_excludes_nonpacket_imitation_and_preexisting_A_skill() -> None:
    value = build_design()
    isolation = value["communication_isolation"]
    assert isolation["A_can_observe_E_or_F_during_donor_training"] is False
    assert isolation["nonpacket_imitation_not_counted_as_transfer"] is True
    baseline = value["receiver_baseline_controls"]
    assert baseline["A0_pretransfer_E_first_action"] is True
    assert baseline["A0_pretransfer_F_first_action"] is True
    assert baseline["A0_pretransfer_G_first_action"] is True


def test_E_F_G_form_one_hot_outer_product_problem_algebra() -> None:
    value = build_design()
    algebra = value["problem_algebra"]
    assert algebra["resource_axis_size"] == 4
    assert algebra["target_axis_size"] == 4
    assert algebra["no_third_G_rule"] is True
    assert "e_Y ⊗ e_X" in algebra["G_acceptance"]
    assert all(v == 0.0 for v in algebra["partial_component_physics"].values())
    feasibility = value["source_feasibility"]
    assert feasibility["source_stock_equal_across_all_four_channels"] is True
    assert feasibility["hidden_acceptance_matrix_positive_cells"] == 1


def test_transfer_arms_share_one_posttraining_donor_authority() -> None:
    value = build_design()
    branching = value["branching_authority"]
    assert branching["donor_training_executions_per_world"] == 1
    assert branching["posttraining_base_checkpoint_shared_by_all_transfer_arms"] is True
    assert branching["transfer_arm_count_per_world"] == 8
    assert branching["donor_B_state_identical_at_arm_start"] is True
    assert branching["donor_C_state_identical_at_arm_start"] is True
    assert branching["naive_A_state_identical_at_arm_start"] is True
    assert branching["readouts_clone_only_their_own_arm_A"] is True


def test_existing_share_physics_can_realize_atomic_G_without_simulation() -> None:
    from studies.knowledge_compositional_transfer_qualification_design_v1.mechanical_feasibility import build_feasibility

    value = build_feasibility()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["simulation_runs"] == 0
    positives = [key for key, amount in value["raw_progress_by_pair"].items() if amount > 1e-8]
    assert positives == ["target3_resource2"]
    assert value["component_cuts"]["INTACT"] > 0.0
    assert value["component_cuts"]["CUT_Y_TARGET_KEEP_X_ARGUMENT"] == 0.0
    assert value["component_cuts"]["CUT_X_ARGUMENT_KEEP_Y_TARGET"] == 0.0
    assert value["component_cuts"]["CUT_BOTH"] == 0.0


def test_failure_funnel_separates_persistence_retrieval_and_composition() -> None:
    value = build_design()
    assert [stage["id"] for stage in value["qualification_funnel"]] == ["D", "T", "P", "R", "C"]
    failures = value["failure_classes"]
    assert "P0_IMMEDIATE_REUSE_PRESENT_BUT_BOTH_DONOR_CONTENTS_NOT_PERSISTED_IN_SAME_A" in failures
    assert "R0_DUAL_CONTENT_PERSISTED_BUT_GENERIC_RETRIEVAL_OPPORTUNITY_ABSENT" in failures
    assert "R1_RETRIEVAL_OPPORTUNITY_PRESENT_BUT_DUAL_SEPARATE_REUSE_FAILS" in failures
    assert "C0_DUAL_REUSE_PRESENT_BUT_G_COMPOSITION_FAILS" in failures


def test_design_refinement_uses_existing_share_world_semantics() -> None:
    value = build_design()
    refinement = value["design_refinement"]
    assert refinement["selected_existing_world_realization"] == "parameterized SHARE target-reference × raw-resource argument"
    assert refinement["semantic_change"] is False
    assert value["source_feasibility"]["G_requires_dedicated_resolver"] is False
