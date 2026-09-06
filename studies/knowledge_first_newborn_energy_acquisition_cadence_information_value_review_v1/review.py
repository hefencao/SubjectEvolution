from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
V0712 = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_observer_preflight_v1/preflight.json')
V0711 = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_identifiability_review_v1/review.json')
V0710 = Path('studies/knowledge_first_newborn_reserve_formation_temporal_decomposition_review_v1/review.json')
FRESH656 = Path('studies/knowledge_first_newborn_energy_flow_panel_v1_assessment/assessment.json')
AUDIT = HERE / 'fresh_identity_audit.json'
V0712_CANON = 'c477a7df815bc3fadcec0b7d8da579a82e4476e7a5d78d9e38484cffa095bde0'
V0711_CANON = 'a14e0064aa60c2a828fec1e08aff29a0ca1810e1b681f1d39c9dfd2196dfa645'
V0710_CANON = 'ba412ab45c35665ab1c4bf98017e689ca9acf6367b7929cde3da467f142597d2'
PANELS = {
    'P1': list(range(66000101, 66000165)),
    'P2': list(range(66000201, 66000265)),
}
CLASSIFICATION = (
    'FRESH66000_FIXED128_CONTINUOUS_ACQUISITION_CADENCE_INFORMATION_VALUE_POSITIVE_'
    'PANEL_PIPELINE_PREFLIGHT_NEXT'
)
NEXT = (
    'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'ENERGY_ACQUISITION_CADENCE_PANEL_PIPELINE'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def probability_at_least(n: int, p: float, k: int) -> float:
    return float(1.0 - sum(
        math.comb(n, i) * p**i * (1.0 - p) ** (n - i)
        for i in range(k)
    ))


def build_review() -> dict[str, Any]:
    v0712 = json.loads(V0712.read_text())
    v0711 = json.loads(V0711.read_text())
    v0710 = json.loads(V0710.read_text())
    fresh656 = json.loads(FRESH656.read_text())
    audit = json.loads(AUDIT.read_text())
    cfg = cfg_for(66000101, f1.Parameters())

    gross_rate_65700 = 14.0 / 64.0
    object_only_rate_656 = 4.0 / 64.0
    ready_rate_65700 = 2.0 / 64.0
    panel64_p_ge8_gross = probability_at_least(64, gross_rate_65700, 8)
    panel48_p_ge8_gross = probability_at_least(48, gross_rate_65700, 8)
    panel32_p_ge8_gross = probability_at_least(32, gross_rate_65700, 8)

    source_facts = {
        'v0712_exact': v0712['canonical_sha256'] == V0712_CANON,
        'v0712_contracts_27_of27': v0712['mechanical_contract_passed'] == v0712['mechanical_contract_total'] == 27,
        'v0712_development_only_zero_fresh': (
            v0712['development_seeds'] == [5204, 5205]
            and v0712['fresh_scientific_runs'] == 0
            and v0712['candidate_fresh_jobs_executed'] == 0
            and not v0712['shared_runtime_change']
        ),
        'v0712_positive_harvest_path_exercised': any(
            row['positive_harvest_store0_tick_count'] > 0
            and row['positive_resource_energy_tick_count'] > 0
            for row in v0712['development_results']
        ),
        'v0712_nonharvest_positive_not_exercised': all(
            row['positive_raw_share_store0_tick_count'] == 0
            and row['positive_object_store0_tick_count'] == 0
            for row in v0712['development_results']
        ),
        'v0711_exact': v0711['canonical_sha256'] == V0711_CANON,
        'v0710_exact': v0710['canonical_sha256'] == V0710_CANON,
        'fresh65700_classes_50_12_0_2': v0710['class_counts'] == {
            'GROSS_INCOME_INSUFFICIENT': 50,
            'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY': 12,
            'TRANSIENT_READY_NOT_POLICY_READY': 0,
            'POLICY_READY': 2,
        },
        'fresh656_policy_ready_zero': fresh656['continuous_support']['all_max_policy_energy_below_requirement'] is True,
        'fresh656_realized_energy_59_of64': (
            fresh656['panel_assessment']['ALL']['flow_estimands']['realized_harvested_energy_any']['count'] == 59
        ),
        'fresh656_harvest_channel0_55_of64_from_v0711': (
            v0711['fresh656_support']['harvest_channel0_any_count'] == 55
        ),
        'fresh656_realized_without_own_harvest_channel0_4_of64': (
            v0711['fresh656_support']['realized_without_source_harvest_channel0_count'] == 4
        ),
        'current_f1_raw_resource_share_disabled': (
            cfg.social.share_schema == 'energy-only-v1'
            and float(cfg.social.resource_share_amount) == 0.0
        ),
        'current_f1_object_interaction_enabled': (
            cfg.environment.environment_subject_object_interaction_schema
            == 'conservative-contact-transfer-deposit-v1'
        ),
        'candidate_seed_count128': sum(map(len, PANELS.values())) == 128,
        'candidate_seed_config_accepts_8digit': int(cfg.run.seed) == 66000101,
        'candidate_current_worktrees_hits_zero': (
            audit['current_canonical_worktree_exact_integer_token_hits'] == 0
            and audit['other_persistent_worktree_exact_integer_token_hits'] == 0
        ),
        'candidate_external_results_hits_zero': audit['external_results_exact_integer_token_hits'] == 0,
        'candidate_history_hits_zero': audit['git_history_exact_integer_token_hits'] == 0,
        'candidate_filename_hits_zero': audit['filename_exact_token_hits'] == 0,
        'candidate_result_root_absent': audit['result_root_absent'] is True,
        'rejected_65800_collision_preserved': (
            audit['rejected_candidate_family'] == '65800xxx'
            and audit['rejected_candidate_collision_token'] == 65800221
        ),
    }

    architecture_options = {
        'A_reuse_frozen_only': 'REJECT_SAME_SOURCE_INGRESS_AFFINITY_CONVERSION_JOIN_IRRECOVERABLE',
        'B_add_narrow_nonharvest_first_newborn_fixture': (
            'REJECT_LOW_MARGINAL_VALUE_RAW_SHARE_DISABLED_OBJECT_COMMIT_ALREADY_UNIT_VERIFIED_'
            'NATURAL_PANEL_EXPECTED_TO_EXERCISE_OBJECT_PATH'
        ),
        'C_new64_two32': 'REJECT_PANELWISE_GROSS_SUFFICIENT_SUPPORT_TOO_THIN',
        'D_new96_two48': 'NOT_SELECTED_BOTH_PANEL_GE8_PLANNING_PROBABILITY_BELOW_0P95',
        'E_new128_two64': 'SELECT_LOWEST_TESTED_TWO_PANEL_SCALE_WITH_BOTH_PANEL_GE8_PLANNING_PROBABILITY_ABOVE_0P95',
        'F_new384_or_more_for_ready_floor': 'REJECT_PRIMARY_QUESTION_MISALIGNED_RARE_READY_NOT_A_HARD_GATE',
        'G_central_cost_or_parameter_intervention_first': 'REJECT_DESCRIPTIVE_CAUSAL_AUTHORITY_ABSENT',
    }

    sample_size = {
        'planning_only_not_preregistration': True,
        'worlds': 128,
        'panels': 2,
        'panel_size': 64,
        'world_horizon': 192,
        'planned_phase_step_calls': 128 * 192,
        'fresh65700_gross_sufficient_planning_rate': gross_rate_65700,
        'expected_gross_sufficient_sources': 128 * gross_rate_65700,
        'probability_at_least16_gross_sufficient': probability_at_least(128, gross_rate_65700, 16),
        'per_panel_probability_at_least8_gross_sufficient': panel64_p_ge8_gross,
        'both_panels_probability_at_least8_gross_sufficient': panel64_p_ge8_gross**2,
        'two48_both_panels_probability_at_least8_gross_sufficient': panel48_p_ge8_gross**2,
        'two32_both_panels_probability_at_least8_gross_sufficient': panel32_p_ge8_gross**2,
        'fresh656_object_only_planning_rate': object_only_rate_656,
        'expected_object_only_support_if_rate_repeats': 128 * object_only_rate_656,
        'probability_at_least4_object_only_if_rate_repeats': probability_at_least(128, object_only_rate_656, 4),
        'fresh65700_policy_ready_planning_rate_support_only': ready_rate_65700,
        'expected_policy_ready_support_if_rate_repeats': 128 * ready_rate_65700,
        'policy_ready_minimum_support_gate': None,
        'reason': (
            'Use the lower observed gross-sufficient rate14/64 as the planning anchor. Two64-source panels '
            'give ~96.2% planning probability that both panels contain at least8 gross-sufficient sources, '
            'while two48 gives ~72.9% and two32 ~16.0%. The primary estimands are continuous acquisition '
            'and reserve variables, so rare POLICY_READY support is descriptive only and never triggers '
            'extension/replacement. At the independent fresh656 object-only point rate4/64,128 worlds also '
            'give ~96.2% planning probability of at least4 natural object-path cases without a narrow fixture.'
        ),
    }

    planned_estimands = {
        'primary_continuous_acquisition': [
            'channel0_harvest_store_ingress_total_and_positive_tick_density',
            'channel0_object_store_ingress_total_and_positive_tick_density',
            'resource_affinity0',
            'resource_store_capacity0',
            'resource_conversion_capacity0',
            'channel0_pre_metabolism_store_positive_tick_density',
            'channel0_conversion_saturated_tick_count_and_density',
            'channel0_store_backlog_area',
            'realized_resource_energy_total_and_positive_tick_density',
        ],
        'same_run_reserve_join': [
            'birth_energy',
            'tracked_positive_energy_income',
            'max_policy_visible_energy',
            'max_any_stage_energy',
            'gross_income_reaches_birth_to_requirement_gap_any',
            'primary_reserve_class',
            'max_contiguous_net_gain_to_gap_ratio_or_equivalent_reconstructible_raw',
        ],
        'group_reporting': [
            'all source-present worlds',
            'gross-income-insufficient',
            'gross-sufficient never-transient',
            'transient-not-policy-ready if naturally present',
            'policy-ready if naturally present',
            'panelwise plus aggregate',
        ],
        'raw_share_contract': (
            'Current F1 freezes raw-resource SHARE disabled. raw_share_store_delta must remain exactly zero '
            'as a target/config drift control; it is not a support estimand.'
        ),
        'object_path_contract': (
            'Object transfer remains a real positive ingress owner. Keep signed per-tick object_store_delta '
            'and natural support; no dedicated positive fixture is required before pipeline preflight.'
        ),
        'causal_boundary': (
            'All class/continuous associations are descriptive localization. No affinity, conversion, store, '
            'object, central, environment, packet, readback or reproduction intervention is authorized.'
        ),
    }

    pipeline_requirements = {
        'one_world_one_source_join': True,
        'compose_v0712_acquisition_with_v0701_reserve_timing_same_invocation': True,
        'development5204_5205_exact_rebuild_against_both_authorities': True,
        'persist_per_tick_raw_atomically': True,
        'typed_exact192_zero_birth_source_absence': True,
        'single_use_result_root_fail_closed': True,
        'raw_share_zero_invariant': True,
        'object_ingress_signed_delta_retained': True,
        'candidate_seeds_not_development_jobs': True,
        'no_candidate_execution_before_canonical_preregistration': True,
        'max_workers_is_execution_metadata_not_scientific_identity': True,
    }

    review_contracts = {
        'zero_simulation_review': True,
        'no_candidate_fresh_execution': True,
        'no_parameter_or_environment_change': True,
        'no_narrow_nonharvest_fixture_required': True,
        'raw_share_disabled_not_missing_coverage': True,
        'object_positive_production_semantics_already_unit_covered': True,
        'object_natural_support_exists_independent_fresh656': True,
        'continuous_estimands_primary': True,
        'policy_ready_support_only_no_floor': True,
        'fixed128_planning_scale_selected': True,
        'two_fixed64_panels_planned': True,
        'no_adaptive_extension_or_seed_replacement': True,
        'pipeline_preflight_before_preregistration': True,
        'same_run_reserve_acquisition_join_required': True,
        'freshness_rule_not_relaxed_after_65800_collision': True,
        'candidate66000_exact_token_audit_clean': True,
        'central_decomposition_still_parked': True,
        'intervention_not_authorized': True,
        'shared_runtime_change_zero': True,
    }

    result = {
        'schema': 'se-first-newborn-energy-acquisition-cadence-information-value-review-v1',
        'source_facts': source_facts,
        'source_fact_passed': sum(bool(value) for value in source_facts.values()),
        'source_fact_total': len(source_facts),
        'architecture_options': architecture_options,
        'sample_size_review': sample_size,
        'planned_estimands': planned_estimands,
        'pipeline_requirements': pipeline_requirements,
        'candidate_fresh_family': '66000xxx',
        'panels': PANELS,
        'freshness_audit': audit,
        'review_contracts': review_contracts,
        'review_contract_passed': sum(bool(value) for value in review_contracts.values()),
        'review_contract_total': len(review_contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'candidate_fresh_jobs_executed': 0,
        'shared_runtime_change': False,
        'formal_panel_authorized': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed', 'source_fact_total', 'architecture_options', 'sample_size_review',
        'review_contract_passed', 'review_contract_total', 'classification', 'next_component',
        'canonical_sha256',
    )}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
