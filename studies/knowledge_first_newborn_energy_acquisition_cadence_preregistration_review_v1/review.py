from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1.contract import (
    MAX_WORKERS,
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_PATH,
    TARGET_SCHEMA,
    canonical_sha256,
    file_sha256,
)

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
INFO = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_information_value_review_v1/review.json')
PIPE = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/development_runner_preflight.json')
AUDIT = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_information_value_review_v1/fresh_identity_audit.json')
INFO_SHA = 'a0802a96ffc9ecebd60969645e8ef9e54d71e1abf7a0ab3b99afefce2ec02ffb'
PIPE_SHA = '3e6bd0fb6a601d6cc9b62d1ce7e2154bb9900105d16d122edc8b9f7942a0ca91'
BASELINE_REF = 'cc02cf7dac20970e30dc2ed514c603612a7ce3c2'
CLASSIFICATION = (
    'FRESH66000_FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_PREREGISTERED_'
    'SINGLE_USE_FORMAL_EXECUTION_NEXT'
)
NEXT = (
    'EXECUTE_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'ENERGY_ACQUISITION_CADENCE_PANEL'
)

ACQUISITION_ESTIMANDS = (
    'channel0_harvest_store_ingress_total',
    'channel0_harvest_store_ingress_positive_tick_count',
    'channel0_harvest_store_ingress_positive_tick_density',
    'channel0_object_store_signed_delta_total',
    'channel0_object_store_positive_ingress_total',
    'channel0_object_store_negative_outflow_total',
    'channel0_object_store_ingress_positive_tick_count',
    'channel0_object_store_ingress_positive_tick_density',
    'resource_affinity0',
    'resource_store_capacity0',
    'resource_conversion_capacity0',
    'channel0_pre_metabolism_store_positive_tick_count',
    'channel0_pre_metabolism_store_positive_tick_density',
    'channel0_conversion_saturated_tick_count',
    'channel0_conversion_saturated_tick_density',
    'channel0_store_backlog_area',
    'realized_resource_energy_total',
    'realized_resource_energy_positive_tick_count',
    'realized_resource_energy_positive_tick_density',
    'raw_share_store_delta_exact_zero',
)

RESERVE_SUPPORT = (
    'birth_energy',
    'birth_to_requirement_gap',
    'tracked_positive_energy_income',
    'lifetime_effective_total_outflow',
    'max_policy_visible_energy',
    'max_any_stage_energy',
    'max_stage_minus_policy_visible_energy',
    'positive_income_tick_count',
    'maximum_postincome_peak_to_next_policy_loss',
    'gross_income_reaches_birth_to_requirement_gap_any',
    'transient_requirement_crossing_any',
    'policy_requirement_crossing_any',
    'transient_ready_not_policy_ready_any',
    'prepolicy_packet_readiness_loss_any',
    'postincome_transient_ready_lost_before_next_policy_any',
    'primary_reserve_class',
    'death_phase',
    'death_cause',
)

OWNER_KEYS = (
    'metabolism_effective_outflow',
    'packet_receive_effective',
    'object_interaction_effective',
    'custody_transition_effective',
    'contained_maintenance_effective',
    'share_effective_outflow',
    'signal_effective',
    'central_effective',
    'physiology_effective',
    'association_effective',
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def source_paths() -> tuple[str, ...]:
    return (
        'docs/迭代/v0.701_post_repair_natural_epistemic_readback_first_newborn_energy_reserve_time_profile_observer机械预检.md',
        'docs/迭代/v0.712_post_repair_natural_epistemic_readback_first_newborn_energy_acquisition_cadence_observer机械预检.md',
        'docs/迭代/v0.713_post_repair_natural_epistemic_readback_first_newborn_energy_acquisition_cadence_information_value重审.md',
        'docs/迭代/v0.714_post_repair_natural_epistemic_readback_first_newborn_energy_acquisition_cadence_panel_pipeline机械预检.md',
        'studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.py',
        'studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.json',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_observer_preflight_v1/preflight.py',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_observer_preflight_v1/preflight.json',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_information_value_review_v1/review.json',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_information_value_review_v1/fresh_identity_audit.json',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/core.py',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/contract.py',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/run_panel.py',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/formal_entrypoint.py',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/development_runner_preflight.py',
        'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/development_runner_preflight.json',
        'studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.py',
        'studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.py',
        'configs/mvp_short_object_custody_contested_access_v1.json',
        'src/se/experiments/catalytic_feedback_network_incubation_f1.py',
        'src/se/runtime/sim.py',
        'src/se/runtime/resource_metabolism.py',
        'src/se/runtime/harvest_commit.py',
        'src/se/runtime/share_settlement.py',
        'src/se/runtime/subject_object_interaction.py',
        'src/se/runtime/subject_object_custody_action_runtime.py',
        'src/se/env/niches.py',
        'src/se/env/object_custody.py',
        'src/se/differentiation/physiology.py',
        'src/se/knowledge/system.py',
        'src/se/knowledge/epistemic.py',
        'src/se/runtime/signalling.py',
        'src/se/runtime/functional_execution.py',
        'src/se/runtime/physiology.py',
        'src/se/runtime/subject_vm_association_cost.py',
        'src/se/policy.py',
        'pyproject.toml',
    )


def build_target() -> dict[str, Any]:
    info = json.loads(INFO.read_text())
    pipe = json.loads(PIPE.read_text())
    audit = json.loads(AUDIT.read_text())
    if info['canonical_sha256'] != INFO_SHA:
        raise RuntimeError('v0.713 information-value identity drift')
    if pipe['canonical_sha256'] != PIPE_SHA:
        raise RuntimeError('v0.714 pipeline identity drift')
    if audit['candidate_family'] != '66000xxx':
        raise RuntimeError('fresh66000 family drift')
    if any(
        int(audit[key]) != 0
        for key in (
            'current_canonical_worktree_exact_integer_token_hits',
            'other_persistent_worktree_exact_integer_token_hits',
            'external_results_exact_integer_token_hits',
            'git_history_exact_integer_token_hits',
            'filename_exact_token_hits',
        )
    ):
        raise RuntimeError('fresh66000 pre-design identity is not clean')
    if audit['result_root_absent'] is not True or RESULT_ROOT.exists():
        raise RuntimeError('single-use acquisition-cadence result root exists before target freeze')
    if pipe['mechanical_contract_passed'] != pipe['mechanical_contract_total'] or pipe['mechanical_contract_total'] != 33:
        raise RuntimeError('v0.714 mechanical contract drift')
    if not all(pipe['reserve_projection_exact_v0701'].values()):
        raise RuntimeError('v0.701 projection no longer exact in combined pipeline')
    if not all(pipe['acquisition_projection_exact_v0712'].values()):
        raise RuntimeError('v0.712 projection no longer exact in combined pipeline')
    if not all(pipe['same_tick_phase_join'].values()):
        raise RuntimeError('combined per-tick join drift')

    identity = [
        {'path': path, 'sha256': file_sha256(PROJECT / path)}
        for path in source_paths()
    ]
    unsigned = {
        'schema': TARGET_SCHEMA,
        'study_id': 'SUBJECT-KNOWLEDGE-FIRST-NEWBORN-ENERGY-ACQUISITION-CADENCE-PANEL-V1',
        'evidence_class': 'PREREGISTRATION',
        'parent_experiment_id': (
            'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
            'ENERGY_ACQUISITION_CADENCE_PREREGISTRATION'
        ),
        'runtime_version': '0.290.0',
        'baseline_ref': BASELINE_REF,
        'panels': {name: list(seeds) for name, seeds in PANEL_SEEDS.items()},
        'independent_source_unit': 'world_seed',
        'independent_source_count': 128,
        'arm': 'intact-lifetime-plasticity',
        'source_contract': {
            'total_phase_horizon': 192,
            'candidate': 'first ordinary newborn after completed phase step',
            'within_tick_tie_break': 'lowest newborn stable entity_id',
            'source_selection_outcome_blind': True,
            'source_absence_retained': True,
            'source_absence_estimands_na': True,
            'source_absence_seed_replacement': False,
            'one_f1_arm_per_source': True,
            'same_source_same_run_join_required': True,
            'same_tick_phase_join_required': True,
        },
        'primary_question': (
            'Localize first-newborn resource-energy cadence variation along channel0 store ingress, '
            'inherited affinity/storage/conversion, backlog/saturation and realized energy, then join '
            'those continuous quantities to gross-income and reserve-formation timing in the same source/run.'
        ),
        'estimands': {
            'source_prevalence_denominator': 'source_present_worlds_only',
            'primary_authority': 'continuous_acquisition_to_reserve_localization',
            'acquisition_continuous': list(ACQUISITION_ESTIMANDS),
            'reserve_support': list(RESERVE_SUPPORT),
            'owner_total_fields': list(OWNER_KEYS),
            'owner_any_fields': [f'{key}_any' for key in OWNER_KEYS],
            'per_tick_reserve_records_persisted': True,
            'per_tick_acquisition_records_persisted': True,
            'same_tick_join_persisted': True,
            'raw_share_store_delta_exact_zero_target_invariant': True,
            'object_store_signed_delta_retained': True,
            'object_store_positive_and_negative_components_retained': True,
            'policy_ready_role': 'support_stratum_only',
            'policy_ready_minimum_support_floor': None,
            'all_class_minimum_support_floor': None,
            'zero_policy_ready_valid': True,
            'zero_object_positive_ingress_valid': True,
            'empty_class_subset': 'typed_na',
        },
        'reporting_contract': {
            'panelwise_and_aggregate': True,
            'all_source_present_continuous_distributions': True,
            'class_stratified_descriptive_distributions': True,
            'classes': [
                'GROSS_INCOME_INSUFFICIENT',
                'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY',
                'TRANSIENT_READY_NOT_POLICY_READY',
                'POLICY_READY',
            ],
            'empty_class_subset': 'typed_na',
            'source_absence_reported_separately': True,
            'raw_share_invariant_violation': 'target_or_config_drift_fail_closed',
            'no_outcome_triggered_extension': True,
            'no_group_minimum_gate': True,
        },
        'runner_apparatus': {
            'core_path': 'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/core.py',
            'runner_path': 'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/run_panel.py',
            'contract_path': 'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/contract.py',
            'formal_entrypoint_path': 'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/formal_entrypoint.py',
            'development_preflight_path': 'studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/development_runner_preflight.json',
            'development_preflight_canonical_sha256': PIPE_SHA,
            'development_contracts_complete': True,
            'one_f1_arm_per_source': True,
            'reserve_projection_exact_v0701': True,
            'acquisition_projection_exact_v0712': True,
            'same_tick_phase_join_exact_development': True,
            'typed_source_absence_exact192_zero_birth_only': True,
        },
        'freshness_authority': {
            'audit_path': str(AUDIT),
            'audit_file_sha256': file_sha256(AUDIT),
            'audit_scope': 'pre-design exact-token audit before candidate numbers entered repository content',
            'candidate_family': '66000xxx',
            'candidate_seed_width_digits': 8,
            'rejected_candidate_family': audit['rejected_candidate_family'],
            'rejected_candidate_collision_token': audit['rejected_candidate_collision_token'],
            'current_canonical_worktree_exact_integer_token_hits': 0,
            'other_persistent_worktree_exact_integer_token_hits': 0,
            'external_results_exact_integer_token_hits': 0,
            'git_history_exact_integer_token_hits': 0,
            'filename_exact_token_hits': 0,
        },
        'execution_contract': {
            'single_cli_invocation': True,
            'runner_flag': '--run-panel',
            'max_workers': MAX_WORKERS,
            'max_workers_scientific_identity': False,
            'single_use_result_root': str(RESULT_ROOT),
            'result_root_absent_at_freeze': True,
            'partial_to_final_atomic_per_seed': True,
            'automatic_resume_rerun_overwrite': False,
            'no_seed_replacement': True,
            'no_horizon_extension': True,
            'no_adaptive_sample_extension': True,
            'no_parameter_tuning': True,
            'fresh_execution_before_prereg_commit': False,
            'planned_world_count': 128,
            'planned_phase_step_calls': 24576,
        },
        'assessment_boundary': {
            'raw_execution_scientific_assessment': False,
            'separate_raw_closeout_required': True,
            'separate_assessor_required': True,
            'source_availability_reported_separately': True,
            'continuous_distribution_summary_required': True,
            'panelwise_and_aggregate_required': True,
            'class_stratified_association_descriptive_only': True,
            'owner_prevalence_descriptive_not_causal': True,
            'acquisition_reserve_association_not_causal_intervention': True,
            'energy_environment_packet_readback_reproduction_central_intervention_authorized': False,
            'knowledge_utility_qualification': False,
            'selection_qualification': False,
            'V7_authorized': False,
        },
        'source_identity': identity,
        'source_identity_count': len(identity),
    }
    return {**unsigned, 'canonical_sha256': canonical_sha256(unsigned)}


def build_review(target: dict[str, Any]) -> dict[str, Any]:
    info = json.loads(INFO.read_text())
    pipe = json.loads(PIPE.read_text())
    audit = json.loads(AUDIT.read_text())
    facts = {
        'information_value_review_exact': info['canonical_sha256'] == INFO_SHA,
        'pipeline_preflight_exact': pipe['canonical_sha256'] == PIPE_SHA,
        'pipeline_contracts33of33': pipe['mechanical_contract_passed'] == pipe['mechanical_contract_total'] == 33,
        'reserve_projection_exact_v0701': all(pipe['reserve_projection_exact_v0701'].values()),
        'acquisition_projection_exact_v0712': all(pipe['acquisition_projection_exact_v0712'].values()),
        'same_tick_phase_join_exact': all(pipe['same_tick_phase_join'].values()),
        'freshness_candidate_family_exact': audit['candidate_family'] == '66000xxx',
        'freshness_all_exact_hits_zero': all(int(audit[key]) == 0 for key in (
            'current_canonical_worktree_exact_integer_token_hits',
            'other_persistent_worktree_exact_integer_token_hits',
            'external_results_exact_integer_token_hits',
            'git_history_exact_integer_token_hits',
            'filename_exact_token_hits',
        )),
        'rejected_65800_collision_preserved': audit['rejected_candidate_collision_token'] == 65800221,
        'fixed128_exact': target['independent_source_count'] == 128,
        'two_panels64_exact': all(len(seeds) == 64 for seeds in target['panels'].values()),
        'single_use_root_absent': not RESULT_ROOT.exists(),
        'target_source_identity_nonempty': target['source_identity_count'] == len(source_paths()),
        'target_source_identity_all_current': all(
            (PROJECT / item['path']).is_file()
            and file_sha256(PROJECT / item['path']) == item['sha256']
            for item in target['source_identity']
        ),
    }
    contracts = {
        'target_exact192': target['source_contract']['total_phase_horizon'] == 192,
        'first_newborn_outcome_blind': target['source_contract']['source_selection_outcome_blind'],
        'source_absence_typed_na': target['source_contract']['source_absence_estimands_na'],
        'source_absence_not_replaced': not target['source_contract']['source_absence_seed_replacement'],
        'one_f1_arm_per_source': target['source_contract']['one_f1_arm_per_source'],
        'same_source_same_run_join_required': target['source_contract']['same_source_same_run_join_required'],
        'same_tick_phase_join_required': target['source_contract']['same_tick_phase_join_required'],
        'continuous_acquisition_primary': target['estimands']['primary_authority'] == 'continuous_acquisition_to_reserve_localization',
        'acquisition_estimands_exact': tuple(target['estimands']['acquisition_continuous']) == ACQUISITION_ESTIMANDS,
        'reserve_support_exact': tuple(target['estimands']['reserve_support']) == RESERVE_SUPPORT,
        'owner_fields_exact': tuple(target['estimands']['owner_total_fields']) == OWNER_KEYS,
        'both_per_tick_raw_required': target['estimands']['per_tick_reserve_records_persisted'] and target['estimands']['per_tick_acquisition_records_persisted'],
        'raw_share_exact_zero_invariant': target['estimands']['raw_share_store_delta_exact_zero_target_invariant'],
        'object_signed_and_components_retained': target['estimands']['object_store_signed_delta_retained'] and target['estimands']['object_store_positive_and_negative_components_retained'],
        'policy_ready_support_only': target['estimands']['policy_ready_role'] == 'support_stratum_only',
        'policy_ready_no_floor': target['estimands']['policy_ready_minimum_support_floor'] is None,
        'all_class_no_floor': target['estimands']['all_class_minimum_support_floor'] is None,
        'zero_policy_ready_valid': target['estimands']['zero_policy_ready_valid'],
        'zero_object_ingress_valid': target['estimands']['zero_object_positive_ingress_valid'],
        'empty_class_subset_na': target['estimands']['empty_class_subset'] == 'typed_na',
        'pipeline_pinned': target['runner_apparatus']['development_preflight_canonical_sha256'] == PIPE_SHA,
        'dual_authority_pinned': target['runner_apparatus']['reserve_projection_exact_v0701'] and target['runner_apparatus']['acquisition_projection_exact_v0712'],
        'single_cli_invocation': target['execution_contract']['single_cli_invocation'],
        'max_workers16_metadata_only': target['execution_contract']['max_workers'] == 16 and not target['execution_contract']['max_workers_scientific_identity'],
        'no_resume_rerun_overwrite': not target['execution_contract']['automatic_resume_rerun_overwrite'],
        'no_seed_replacement': target['execution_contract']['no_seed_replacement'],
        'no_horizon_extension': target['execution_contract']['no_horizon_extension'],
        'no_adaptive_sample_extension': target['execution_contract']['no_adaptive_sample_extension'],
        'planned_world_and_step_count_exact': target['execution_contract']['planned_world_count'] == 128 and target['execution_contract']['planned_phase_step_calls'] == 24576,
        'raw_assessment_separate': not target['assessment_boundary']['raw_execution_scientific_assessment'],
        'panelwise_and_aggregate_required': target['assessment_boundary']['panelwise_and_aggregate_required'],
        'associations_descriptive_not_causal': target['assessment_boundary']['class_stratified_association_descriptive_only'] and target['assessment_boundary']['acquisition_reserve_association_not_causal_intervention'],
        'intervention_not_authorized': not target['assessment_boundary']['energy_environment_packet_readback_reproduction_central_intervention_authorized'],
        'fresh_execution_deferred_until_canonical_prereg': not target['execution_contract']['fresh_execution_before_prereg_commit'],
    }
    result = {
        'schema': 'se-first-newborn-energy-acquisition-cadence-preregistration-review-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(v) for v in facts.values()),
        'source_fact_total': len(facts),
        'target_canonical_sha256': target['canonical_sha256'],
        'target_source_identity_count': target['source_identity_count'],
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(v) for v in contracts.values()),
        'review_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'candidate_fresh_jobs_executed': 0,
        'shared_runtime_change': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    target = build_target()
    TARGET_PATH.write_text(json.dumps(target, ensure_ascii=False, indent=2) + '\n')
    review = build_review(target)
    (HERE / 'review.json').write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: review[key] for key in (
        'source_fact_passed','source_fact_total','review_contract_passed','review_contract_total',
        'target_canonical_sha256','target_source_identity_count','classification','next_component','canonical_sha256',
    )}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
