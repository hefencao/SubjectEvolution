from __future__ import annotations

import json

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract, run_panel


def validate_preexec() -> dict:
    verified = contract.verify_target(require_result_root_absent=True)
    target = json.loads(contract.TARGET.read_text(encoding="utf-8"))
    static = run_panel.validate_only()
    full = json.loads((contract.HERE / "preexec_full.json").read_text(encoding="utf-8"))
    fresh = json.loads(contract.FRESH_AUDIT.read_text(encoding="utf-8"))
    source = json.loads(contract.SOURCE_MANIFEST.read_text(encoding="utf-8"))
    checks = {
        "target_exact": verified["canonical_sha256"] == target["canonical_sha256"] == static["canonical_sha256"],
        "units16": static["task_units"] == 16,
        "warmup0": contract.WARMUP_STEP_BUDGET == 0,
        "training2048": contract.TRAINING_STEP_BUDGET == 2048,
        "readout120": static["readout_keys"] == 120,
        "budget2168": static["total_step_budget"] == 2168,
        "result_root_absent": static["result_root_absent"],
        "static_zero_simulations": static["fresh_task_simulations_constructed"] == 0,
        "static_zero_steps": static["Simulation_step_calls"] == 0,
        "static_zero_H128": not static["H128_executed"],
        "source_semantic_exact": target["source"]["snapshot_semantic_sha256"] == source["semantic_sha256"],
        "E_source_exact": source["E"]["selected_lineage_ordinals"] == [4, 8, 52, 55, 69, 80, 82, 89],
        "F_source_exact": source["F"]["selected_lineage_ordinals"] == [11, 47, 67, 129, 139, 150, 216, 217],
        "F_pool12": source["F"]["qualified_pool"] == 12,
        "fresh_repo_hits0": fresh["baseline_tracked_repo_exact_seed_hits"] == 0,
        "fresh_result_content_hits0": fresh["external_results_exact_seed_content_hits"] == 0,
        "fresh_result_filename_hits0": fresh["external_results_exact_seed_filename_hits"] == 0,
        "fresh_root_absent": fresh["single_use_result_root_absent"],
        "consumed_roots_not_reused": not fresh["consumed_result_roots_reused"],
        "consumed_partial_unread": not fresh["consumed_partial_raw_reused"],
        "full_facts_all": full["fact_passed"] == full["fact_total"] == 22,
        "full_steps2168": full["development_simulation_step_calls"] == 2168,
        "full_candidate_path_exercised": full["candidate_residual_batch_exercised_units"] > 0,
        "full_E_learning_supply": full["learned_positive_E_units"] > 0,
        "full_F_learning_supply": full["learned_positive_F_units"] > 0,
        "full_zero_formal_H128": full["formal_H128_steps"] == 0,
        "full_formal_seeds_unused": not full["formal_seeds_used"],
        "full_scientific_outcomes_unread": not full["scientific_outcomes_read"],
        "full_consumed_partial_unread": not full["v1_v2_v3_partial_raw_read"],
        "founder_off": not target["learning_contract"]["founder_initialization_enabled"],
        "existing_feedback_learning": target["learning_contract"]["feedback_plasticity_eligibility_source"] == "sampled-policy-decision-v1",
        "fresh_episode_learning_contract": target["learning_contract"]["v0982_fresh_transient_learned_delta_readout_reused"],
        "fresh_episode_destinations_exact": target["learning_contract"]["fresh_episode_lifetime_parameter_destinations"] == ["node_learned_bias_delta", "edge_learned_forward_gate_delta"],
        "no_new_learner": not target["learning_contract"]["new_learner_or_runtime_owner"],
        "same_tick_F": target["task_contract"]["same_tick_lifecycle_initialization"],
        "reliable_observation_instance_local": target["task_contract"]["partner_detection_reliability_cut_instance_local"],
        "remote_heldout_preservation": target["task_contract"]["remote_heldout_task_blind_lifecycle_preservation"],
        "fresh_episode_enabled": target["task_contract"]["post_H128_fresh_donor_cognition_episode"],
        "fresh_episode_world_exact": target["task_contract"]["fresh_episode_world_body_unchanged"],
        "fresh_episode_source_exact": target["task_contract"]["fresh_episode_exact_hereditary_source_reinstalled"],
        "fresh_episode_candidate_residual_narrow": target["task_contract"]["fresh_episode_candidate_residual_donor_neutral_foreign_rows_preserved"],
        "paired_common_fresh_base": target["readout"]["post_intact_cut_common_fresh_transient_base"],
        "cut_learned_delta_only": target["readout"]["learned_delta_cut_only"],
        "full128_preexec_required": target["execution_contract"]["full128_fresh_episode_preexec_required_before_freeze"],
        "preexec_outcome_read_forbidden": target["execution_contract"]["preexec_scientific_outcome_read_forbidden"],
        "full_denominator": target["primary_estimand"]["numeric_support_floor"] is None,
        "ordinary24D_carrier": target["mechanism_boundary"]["ordinary24D_carrier"],
        "capacity_unchanged": not target["mechanism_boundary"]["shared_reference_capacity_change"],
        "provenance_not_suppressed": not target["mechanism_boundary"]["production_provenance_suppression"],
        "transfer_G_fitness_Selection_off": not target["mechanism_boundary"]["transfer_G_fitness_Selection"],
    }
    if not all(checks.values()):
        raise RuntimeError([key for key, value in checks.items() if not value])
    return {
        "status": "V0983_PREEXEC_PASS_FULL128_FRESH_EPISODE_ZERO_FORMAL_H128",
        "checks": checks,
        "check_passed": sum(map(bool, checks.values())),
        "check_total": len(checks),
        "target_canonical_sha256": target["canonical_sha256"],
        "runner_sha256": target["runner_sha256"],
        "assessor_sha256": target["assessor_sha256"],
        "full_preexec_canonical_sha256": full["canonical_sha256"],
        "fresh_identity_canonical_sha256": fresh["canonical_sha256"],
        "formal_H128_steps": 0,
    }


def main() -> None:
    print(json.dumps(validate_preexec(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
