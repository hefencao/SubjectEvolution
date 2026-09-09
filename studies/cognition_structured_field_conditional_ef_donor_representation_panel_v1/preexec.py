from __future__ import annotations

import json

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v1 import (
    contract,
    run_panel,
)


def validate_preexec() -> dict:
    verified = run_panel.validate_only()
    target = json.loads(contract.TARGET.read_text(encoding="utf-8"))
    source_manifest = json.loads(contract.SOURCE_MANIFEST.read_text(encoding="utf-8"))
    fresh = json.loads(contract.FRESH_AUDIT.read_text(encoding="utf-8"))
    checks = {
        "target_exact": verified["canonical_sha256"] == target["canonical_sha256"],
        "source8_per_axis": verified["source_count_per_axis"] == 8,
        "units16": verified["task_units"] == 16,
        "warmup48": target["budget"]["warmup_step_calls"] == 48,
        "training2048": target["budget"]["training_step_calls"] == 2048,
        "readout120": verified["readout_keys"] == 120,
        "budget2216": verified["total_step_budget"] == 2216,
        "result_root_absent": verified["result_root_absent"],
        "zero_simulations_constructed": verified["fresh_task_simulations_constructed"] == 0,
        "zero_simulation_steps": verified["Simulation_step_calls"] == 0,
        "H128_not_executed": not verified["H128_executed"],
        "source_snapshot_exact_v0972": (
            target["source"]["snapshot_file_sha256"] == source_manifest["file_sha256"]
        ),
        "source_selection_hidden_blind": (
            not source_manifest["hidden_assignment_read_during_selection"]
        ),
        "source_selection_outcome_blind": (
            not source_manifest["task_outcome_read_during_selection"]
        ),
        "fresh_repo_hits_zero": fresh["baseline_tracked_repo_exact_seed_hits"] == 0,
        "fresh_result_hits_zero": fresh["external_results_exact_seed_content_hits"] == 0,
        "founder_off_during_task": not target["learning_contract"]["founder_initialization_enabled"],
        "existing_policy_credit_consumer": (
            target["learning_contract"]["feedback_plasticity_eligibility_source"]
            == "sampled-policy-decision-v1"
        ),
        "no_new_learner": not target["learning_contract"]["new_learner_or_runtime_owner"],
        "E_physical_coords1_4": target["task_contract"]["E_physical_raw_coordinates"] == [1, 2, 3, 4],
        "F_four_roles": len(target["task_contract"]["F_role_names"]) == 4,
        "F_four_slot_permutations": len(target["task_contract"]["F_slot_permutations"]) == 4,
        "full_denominator": target["primary_estimand"]["numeric_support_floor"] is None,
        "ordinary24D_carrier": target["mechanism_boundary"]["ordinary24D_carrier"],
        "transfer_G_fitness_Selection_off": not target["mechanism_boundary"]["transfer_G_fitness_Selection"],
    }
    if not all(checks.values()):
        raise RuntimeError([key for key, value in checks.items() if not value])
    return {
        "status": "V0973_PREEXEC_VALIDATE_ONLY_PASS_ZERO_H128",
        "checks": checks,
        "target_canonical_sha256": target["canonical_sha256"],
        "runner_sha256": target["runner_sha256"],
        "assessor_sha256": target["assessor_sha256"],
    }


def main() -> None:
    print(json.dumps(validate_preexec(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
