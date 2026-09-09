from __future__ import annotations

import json
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v3 import contract, run_panel


def validate_preexec() -> dict:
    verified = contract.verify_target(require_result_root_absent=True)
    target = json.loads(contract.TARGET.read_text(encoding='utf-8'))
    static = run_panel.validate_only()
    lifecycle = json.loads((contract.HERE / 'preexec_lifecycle.json').read_text(encoding='utf-8'))
    fresh = json.loads(contract.FRESH_AUDIT.read_text(encoding='utf-8'))
    source = json.loads(contract.SOURCE_MANIFEST.read_text(encoding='utf-8'))
    checks = {
        'target_exact': verified['canonical_sha256'] == target['canonical_sha256'] == static['canonical_sha256'],
        'units16': static['task_units'] == 16,
        'warmup0': contract.WARMUP_STEP_BUDGET == 0,
        'training2048': contract.TRAINING_STEP_BUDGET == 2048,
        'readout120': static['readout_keys'] == 120,
        'budget2168': static['total_step_budget'] == 2168,
        'result_root_absent': static['result_root_absent'],
        'static_zero_simulations': static['fresh_task_simulations_constructed'] == 0,
        'static_zero_steps': static['Simulation_step_calls'] == 0,
        'static_zero_H128': not static['H128_executed'],
        'source_semantic_exact': target['source']['snapshot_semantic_sha256'] == source['semantic_sha256'],
        'E_source_exact': source['E']['selected_lineage_ordinals'] == [4,8,52,55,69,80,82,89],
        'F_source_exact': source['F']['selected_lineage_ordinals'] == [11,47,67,129,139,150,216,217],
        'F_pool12': source['F']['qualified_pool'] == 12,
        'fresh_repo_hits0': fresh['baseline_tracked_repo_exact_seed_hits'] == 0,
        'fresh_result_content_hits0': fresh['external_results_exact_seed_content_hits'] == 0,
        'fresh_result_filename_hits0': fresh['external_results_exact_seed_filename_hits'] == 0,
        'fresh_root_absent': fresh['single_use_result_root_absent'],
        'v2_not_reused': not fresh['v2_result_root_reused'],
        'lifecycle_facts_all': lifecycle['fact_passed'] == lifecycle['fact_total'] == 13,
        'lifecycle_steps2048': lifecycle['development_simulation_step_calls'] == 2048,
        'lifecycle_identity_checks10240': lifecycle['heldout_identity_checks'] == 10240,
        'lifecycle_zero_formal_H128': lifecycle['formal_H128_steps'] == 0,
        'lifecycle_formal_seeds_unused': not lifecycle['formal_seeds_used'],
        'lifecycle_v2_partial_unread': not lifecycle['v2_partial_raw_read'],
        'founder_off': not target['learning_contract']['founder_initialization_enabled'],
        'existing_feedback_learning': target['learning_contract']['feedback_plasticity_eligibility_source'] == 'sampled-policy-decision-v1',
        'no_new_learner': not target['learning_contract']['new_learner_or_runtime_owner'],
        'same_tick_F': target['task_contract']['same_tick_lifecycle_initialization'],
        'reliable_observation_instance_local': target['task_contract']['partner_detection_reliability_cut_instance_local'],
        'remote_heldout_preservation': target['task_contract']['remote_heldout_task_blind_lifecycle_preservation'],
        'heldout_leakage_forbidden': target['task_contract']['heldout_training_partner_working_set_field_leakage_forbidden'],
        'full128_preexec_required': target['execution_contract']['full128_lifecycle_preexec_required_before_freeze'],
        'full_denominator': target['primary_estimand']['numeric_support_floor'] is None,
        'ordinary24D_carrier': target['mechanism_boundary']['ordinary24D_carrier'],
        'transfer_G_fitness_Selection_off': not target['mechanism_boundary']['transfer_G_fitness_Selection'],
    }
    if not all(checks.values()): raise RuntimeError([k for k,v in checks.items() if not v])
    return {'status':'V0979_PREEXEC_PASS_FULL128_LIFECYCLE_ZERO_FORMAL_H128','checks':checks,'check_passed':sum(map(bool,checks.values())),'check_total':len(checks),'target_canonical_sha256':target['canonical_sha256'],'runner_sha256':target['runner_sha256'],'assessor_sha256':target['assessor_sha256'],'lifecycle_canonical_sha256':lifecycle['canonical_sha256'],'formal_H128_steps':0}


def main() -> None:
    print(json.dumps(validate_preexec(), ensure_ascii=False, indent=2))

if __name__ == '__main__': main()
