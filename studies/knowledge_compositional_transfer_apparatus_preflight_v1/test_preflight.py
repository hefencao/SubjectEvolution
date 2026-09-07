from __future__ import annotations

from studies.knowledge_compositional_transfer_apparatus_preflight_v1.preflight import build_preflight


def test_all_apparatus_facts_and_contracts_pass() -> None:
    value = build_preflight()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["mechanical_contract_passed"] == value["mechanical_contract_total"]
    assert value["simulation_step_calls"] == 0
    assert value["fresh_scientific_runs"] == 0


def test_hidden_pair_is_not_exposed_by_pre_mask_candidate_residual() -> None:
    value = build_preflight()["G_hidden_pair_aliasing_and_atomicity"]
    assert value["hidden_assignments"] == 16
    assert value["candidate_residual_signatures_identical_across_hidden_assignments"]
    assert value["one_positive_cell_tracks_hidden_pair_for_all_assignments"]
    assert value["production_finalize_commit"]["all16_finalize_commit_unique_positive"]
    assert value["production_finalize_commit"]["component_cuts_exact_zero_after_commit"]
    assert value["target_private_resource_store_neural_ports"] == []


def test_content_cut_preserves_packet_physics_and_changes_only_content() -> None:
    value = build_preflight()["packet_content_cut_locality"]
    assert value["received_event_ids_exact"]
    assert value["received_carrier_values_exact"]
    assert value["packet_presence_exact"]
    assert value["source_provenance_exact"]
    assert value["receiver_stats_exact"]
    assert value["receiver_energy_exact"]
    assert value["stored_payload_differs"]


def test_same_A_dual_persistence_survives_second_packet_and_clone() -> None:
    value = build_preflight()["same_A_dual_persistence"]
    assert value["active_copy_count"] == 2
    assert value["same_A_holder_two_copies"]
    assert value["distinct_donor_sources"]
    assert value["first_B_copy_survives_after_C"]
    assert value["current_immediate_ingress_is_only_last_C"]
    assert value["persistent_state_clone_exact"]


def test_eight_arms_and_readout_are_isolated() -> None:
    value = build_preflight()["branch_clone_isolation"]
    assert value["branch_count"] == 8
    assert value["common_posttraining_state_exact_at_arm_start"]
    assert value["mutating_readout_branch_does_not_change_authoritative_base"]
    assert value["mutating_readout_branch_does_not_change_sibling"]


def test_funnel_does_not_call_missing_retrieval_a_composition_failure() -> None:
    value = build_preflight()["funnel_classifier"]
    assert value["opportunity_absent"].startswith("R0_")
    assert value["reuse_fail"].startswith("R1_")
    assert value["composition_fail"].startswith("C0_")
