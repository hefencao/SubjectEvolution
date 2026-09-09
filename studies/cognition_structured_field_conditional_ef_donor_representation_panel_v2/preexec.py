from __future__ import annotations

import json
from pathlib import Path

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v2 import (
    contract,
    run_panel,
)

HERE = Path(__file__).resolve().parent
INTEGRATION = HERE / "preexec_integration.json"


def validate_preexec() -> dict:
    verified = run_panel.validate_only()
    target = json.loads(contract.TARGET.read_text(encoding="utf-8"))
    source_manifest = json.loads(contract.SOURCE_MANIFEST.read_text(encoding="utf-8"))
    fresh = json.loads(contract.FRESH_AUDIT.read_text(encoding="utf-8"))
    integration = json.loads(INTEGRATION.read_text(encoding="utf-8"))
    checks = {
        "target_exact": verified["canonical_sha256"] == target["canonical_sha256"],
        "source8_per_axis": verified["source_count_per_axis"] == 8,
        "units16": verified["task_units"] == 16,
        "warmup_zero": target["budget"]["warmup_step_calls"] == 0,
        "training2048": target["budget"]["training_step_calls"] == 2048,
        "readout120": verified["readout_steps"] == 120,
        "budget2168": verified["total_step_budget"] == 2168,
        "result_root_absent": verified["result_root_absent"],
        "zero_fresh_simulations_in_static_validate": verified["fresh_task_simulations_constructed"] == 0,
        "zero_fresh_steps_in_static_validate": verified["Simulation_step_calls"] == 0,
        "H128_not_executed": not verified["H128_executed"],
        "source_snapshot_exact_v0975": (
            target["source"]["snapshot_file_sha256"] == source_manifest["file_sha256"]
        ),
        "source_selection_hidden_blind": not source_manifest["hidden_assignment_read_during_selection"],
        "source_selection_outcome_blind": not source_manifest["task_outcome_read_during_selection"],
        "F_tick0_pool12": source_manifest["F"]["qualified_pool"] == 12,
        "F_tick0_first8_exact": source_manifest["F"]["selected_lineage_ordinals"] == [11,47,67,129,139,150,216,217],
        "fresh_repo_hits_zero": fresh["baseline_tracked_repo_exact_seed_hits"] == 0,
        "fresh_result_hits_zero": fresh["external_results_exact_seed_content_hits"] == 0,
        "fresh_filename_hits_zero": fresh["external_results_exact_seed_filename_hits"] == 0,
        "fresh_v2_root_absent": fresh["single_use_result_root_absent"],
        "v1_namespace_not_reused": not fresh["v1_result_root_reused"],
        "founder_off_during_task": not target["learning_contract"]["founder_initialization_enabled"],
        "existing_policy_credit_consumer": target["learning_contract"]["feedback_plasticity_eligibility_source"] == "sampled-policy-decision-v1",
        "no_new_learner": not target["learning_contract"]["new_learner_or_runtime_owner"],
        "same_tick_lifecycle": target["task_contract"]["same_tick_lifecycle_initialization"],
        "instance_local_reliability": target["task_contract"]["partner_detection_reliability_cut_instance_local"],
        "E_physical_coords1_4": target["task_contract"]["E_physical_raw_coordinates"] == [1,2,3,4],
        "F_four_roles": len(target["task_contract"]["F_role_names"]) == 4,
        "F_four_slot_permutations": len(target["task_contract"]["F_slot_permutations"]) == 4,
        "full_denominator": target["primary_estimand"]["numeric_support_floor"] is None,
        "ordinary24D_carrier": target["mechanism_boundary"]["ordinary24D_carrier"],
        "transfer_G_fitness_Selection_off": not target["mechanism_boundary"]["transfer_G_fitness_Selection"],
        "integration_10of10": integration["fact_passed"] == integration["fact_total"] == 10,
        "integration_40_steps": integration["development_first_policy_step_calls"] == 40,
        "integration_56_instances": integration["development_simulation_instances_constructed"] == 56,
        "integration_zero_H128": integration["fresh_H128_steps"] == 0,
        "integration_no_formal_seeds": not integration["formal_seeds_used"],
        "integration_no_v1_namespace": not integration["v1_consumed_namespace_used"],
        "integration_no_shared_runtime": not integration["shared_runtime_change"],
    }
    if not all(checks.values()):
        raise RuntimeError([key for key, value in checks.items() if not value])
    return {
        "status": "V0976_PREEXEC_PASS_ZERO_H128_FIRST_POLICY_STEP_GUARD",
        "checks": checks,
        "check_passed": sum(map(bool, checks.values())),
        "check_total": len(checks),
        "integration_canonical_sha256": integration["canonical_sha256"],
        "target_canonical_sha256": target["canonical_sha256"],
        "runner_sha256": target["runner_sha256"],
        "assessor_sha256": target["assessor_sha256"],
        "fresh_H128_steps": 0,
    }


def main() -> None:
    print(json.dumps(validate_preexec(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
