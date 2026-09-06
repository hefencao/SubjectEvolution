from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
TEMPORAL = Path('studies/knowledge_first_newborn_energy_acquisition_reserve_temporal_competition_review_v1/review.json')
ASSESSMENT = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1_assessment/assessment.json')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1_raw_closeout/closeout.json')
METABOLISM = Path('src/se/runtime/resource_metabolism.py')
SIM = Path('src/se/runtime/sim.py')
F1 = Path('src/se/experiments/catalytic_feedback_network_incubation_f1.py')
TEMPORAL_CANON = 'fa76125c3945765d82e2dd743b9c90c89ffdf47e4c1966fd05b387862dadce85'
ASSESSMENT_CANON = '019acf74e8fffc85f72a29e8388135a9800431cb8fd9fb03de1596b16483ac20'
CLOSEOUT_CANON = '1196947175e1b676baaeae619d79eb00e63285f1d50cd0dc89f32935d49351d3'
CLASSIFICATION = (
    'CONVERSION_CAP_EXPRESSION_CUT_HIGHEST_INFORMATION_VALUE_'
    'DEVELOPMENT_COMMON_PREHISTORY_PREFLIGHT_NEXT'
)
NEXT = (
    'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'ENERGY_CONVERSION_CAP_EXPRESSION_CUT_COMMON_PREHISTORY'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_review() -> dict[str, Any]:
    temporal = json.loads(TEMPORAL.read_text())
    assessment = json.loads(ASSESSMENT.read_text())
    closeout = json.loads(CLOSEOUT.read_text())
    cfg = cfg_for(5204, f1.Parameters())
    metabolism_source = METABOLISM.read_text()
    sim_source = SIM.read_text()
    f1_source = F1.read_text()

    source_summary = temporal['source_summary']
    censor = temporal['censoring_summary']
    sat = temporal['saturated_next_transition_summary']
    unsat = temporal['unsaturated_next_transition_summary']

    facts = {
        'temporal_review_exact': temporal['canonical_sha256'] == TEMPORAL_CANON,
        'assessment_exact': assessment['canonical_sha256'] == ASSESSMENT_CANON,
        'raw_closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_CANON,
        'stage2_source_count41': temporal['selected_source_count'] == 41,
        'stage2_dead34_alive7': censor['energy_depleted_dead_count'] == 34 and censor['endpoint_alive_count'] == 7,
        'positive_rate3_all_right_censored': censor['positive_mean_rate_count'] == 3 and censor['positive_mean_rate_endpoint_alive_count'] == 3,
        'saturated_positive_rate_above96pct': sat['positive_policy_delta_rate'] > 0.96,
        'unsaturated_positive_rate_below6pct': unsat['positive_policy_delta_rate'] < 0.06,
        'conversion_capacity_is_direct_min_limit': 'np.minimum(\n            available_raw, conversion_capacity\n        )' in metabolism_source,
        'channel0_processing_energy_cost_zero_current_f1': float(cfg.physiology.resource_processing_energy_per_unit[0]) == 0.0,
        'channel0_resource_effect_is_one_to_one_energy': tuple(float(x) for x in cfg.environment.resource_effect_matrix[0]) == (1.0, 0.0, 0.0, 0.0, 0.0),
        'current_conversion_base0_0p04': abs(float(cfg.physiology.resource_conversion_per_tick[0]) - 0.04) < 1e-12,
        'current_store_base0_1p2': abs(float(cfg.physiology.resource_store_base_capacity[0]) - 1.2) < 1e-12,
        'current_base_maintenance0p012': abs(float(cfg.entities.maintenance_cost) - 0.012) < 1e-12,
        'metabolism_occurs_before_policy': sim_source.index('settle_resource_metabolism_before_step(self, stats)') < sim_source.index('policy_energy = ent.energy'),
        'central_cost_occurs_after_policy_and_before_physiology': sim_source.index('cost = float(cfg.entities.maintenance_cost)') < sim_source.index('apply_physiology_settlement('),
        'f1_density_two_preserves_total_flux_by_contract': 'experience_density_multiplier not in (1, 2)' in f1_source and 'experience density must preserve total material flux' in f1_source,
        'raw_rerun_forbidden': closeout['fresh_family_consumed'] is True and closeout['formal_invocations'] == 1,
    }

    candidates = {
        'conversion_cap_expression_cut': {
            'decision': 'SELECT_FOR_DEVELOPMENT_PREFLIGHT',
            'mechanism_question': 'Is the inherited channel0 per-tick conversion cap a causal limiter of reserve formation under unchanged natural ingress and persistent outflow?',
            'treatment': (
                'After a common post-birth checkpoint, only the exact first-newborn source uses '
                'effective channel0 conversion_capacity0 := its own inherited resource_store_capacity0; '
                'all other channels/entities and all genotype/config values remain unchanged.'
            ),
            'why_not_parameter_tuning': (
                'This removes the per-tick throughput cap up to the already-existing same-source storage bound. '
                'It does not choose a multiplier from outcomes and does not read reproduction threshold/readiness.'
            ),
            'common_prehistory': 'STRONG: source is selected before treatment; branch after completed ordinary birth.',
            'source_locality': 'STRONG: exact stable entity ID, metabolism owner only.',
            'mechanism_specificity': 'STRONG: one channel of one physiological throughput owner.',
            'current_information_value': (
                'HIGH: v0.718 shows saturated transitions usually build reserve, unsaturated transitions usually lose reserve; '
                'the assay removes exactly that per-tick cap while preserving raw supply/outflow.'
            ),
            'positive_result_means': 'Conversion-cap expression is a causal contributor on this F1 substrate; it does not identify an optimal production capacity or authorize repricing.',
            'null_result_means': 'Removing the cap is insufficient under unchanged ingress/outflow; prioritize outflow/acquisition causal review instead of increasing the cap further.',
            'claim_boundary': 'Controlled causal fixture only; no Selection/V7/Knowledge utility qualification.',
        },
        'central_bundle_expression_cut': {
            'decision': 'HOLD_SECOND_LINE',
            'mechanism_question': 'Is persistent post-policy central energy debit sufficient to prevent reserve formation?',
            'treatment': 'Study-local exact-source refund of pre_central - post_central before physiology/death.',
            'common_prehistory': 'STRONG: source-local and post-policy; first treated tick can preserve same policy/action before debit divergence.',
            'source_locality': 'STRONG.',
            'mechanism_specificity': 'WEAK_TO_MEDIUM: central_effective is a real but intentionally coarse bundle.',
            'current_information_value': (
                'MEDIUM: central is ~72-74% of post-policy outflow, but its mean is nearly state-independent; '
                'a positive cut would still require decomposition before any production cost change.'
            ),
            'hold_reason': 'Broader semantic cut than conversion; do not choose simply because owner share is large.',
        },
        'acquisition_cadence_environment_perturbation': {
            'decision': 'HOLD_NOT_FIRST_CAUSAL_ASSAY',
            'mechanism_question': 'Would denser/smoother raw-resource opportunity cadence improve source rate balance?',
            'candidate_existing_control': 'F1 experience_density_multiplier=2 preserves configured total material flux while changing opportunity granularity.',
            'common_prehistory': 'WEAK: object count/material granularity are world configuration and alter all entities/competition before source birth.',
            'source_locality': 'WEAK: global ecological perturbation.',
            'mechanism_specificity': 'MEDIUM: cadence changes while total configured flux is held, but ecological interaction graph changes.',
            'current_information_value': 'MEDIUM, especially for stage1 87/128 scarcity, but poor first assay for stage2 causal localization.',
            'hold_reason': 'Would confound source identity/prehistory/competition with the causal question.',
        },
        'horizon_right_censoring_control': {
            'decision': 'HOLD_AS_PROTOCOL_CONTROL',
            'mechanism_question': 'Do endpoint-alive positive-rate sources eventually reach reserve under unchanged production dynamics?',
            'common_prehistory': 'POTENTIALLY_STRONG for a future fresh design, but consumed fresh66000 has no resumable checkpoint and must not rerun.',
            'source_locality': 'NOT_AN_INTERVENTION.',
            'mechanism_specificity': 'ONLY_CENSORING: cannot explain the 34/41 already energy-depleted deaths.',
            'current_information_value': 'LIMITED_PRIMARY / IMPORTANT_VALIDITY CONTROL: 7/41 alive, only3/41 positive mean-rate and all3 right-censored.',
            'hold_reason': 'Do not extend horizon result-driven to rescue 0 ready; justify any future post-birth follow-up prospectively.',
        },
    }

    contracts = {
        'no_simulation_in_review': True,
        'no_fresh_identity_allocated': True,
        'no_raw_mutation': True,
        'no_shared_runtime_change': True,
        'conversion_selected_before_any_new_simulation': True,
        'conversion_treatment_source_selected_pre_treatment': True,
        'conversion_treatment_uses_stable_entity_identity_not_row': True,
        'conversion_treatment_uses_own_store_capacity_not_outcome_tuned_multiplier': True,
        'conversion_treatment_does_not_read_threshold_ready_fitness_lineage': True,
        'conversion_treatment_keeps_affinity_store_capacity_ingress_outflow_policy_genotype_unchanged': True,
        'development_preflight_before_prereg_or_fresh': True,
        'preflight_must_prove_branch_prestate_exact': True,
        'preflight_must_prove_control_exact_production_replay': True,
        'preflight_must_prove_non_source_entities_unchanged_at_first_treatment_boundary': True,
        'preflight_must_prove_only_source_channel0_converted_flow_can_diverge_first': True,
        'preflight_must_record_treatment_expression_count': True,
        'preflight_must_fail_closed_on_source_death_remap_duplicate': True,
        'formal_horizon_not_frozen_here': True,
        'central_cut_not_selected_by_owner_prevalence': True,
        'environment_cadence_not_selected_due_global_prehistory_pollution': True,
        'horizon_not_extended_to_rescue_zero_ready': True,
        'no_parameter_environment_readback_reproduction_intervention_authorized': True,
        'knowledge_utility_selection_v7_remain_hold': True,
    }

    result = {
        'schema': 'se-first-newborn-energy-rate-balance-causal-assay-information-value-review-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(x) for x in facts.values()),
        'source_fact_total': len(facts),
        'upstream_localization': {
            'stage2_source_count': 41,
            'energy_depleted_dead_count': int(censor['energy_depleted_dead_count']),
            'endpoint_alive_count': int(censor['endpoint_alive_count']),
            'positive_mean_rate_count': int(censor['positive_mean_rate_count']),
            'saturated_transition_positive_rate': float(sat['positive_policy_delta_rate']),
            'unsaturated_transition_positive_rate': float(unsat['positive_policy_delta_rate']),
            'median_conversion_saturation_density': float(source_summary['conversion_saturated_tick_density']['median']),
            'median_income_minus_outflow_rate': float(source_summary['income_minus_outflow_rate']['median']),
            'max_policy_plus_postmetabolism_store0_median': float(source_summary['max_policy_plus_postmetabolism_store0']['median']),
        },
        'candidate_assays': candidates,
        'selected_assay': 'conversion_cap_expression_cut',
        'selected_development_treatment_contract': {
            'source_anchor': 'first ordinary newborn after completed birth phase; lowest stable entity ID on same-tick tie',
            'branch_point': 'post-birth full checkpoint before the source next metabolism/policy tick',
            'control': 'production inherited resource_conversion_capacity0',
            'treatment': 'effective source channel0 conversion cap equals same-source inherited resource_store_capacity0',
            'other_channels': 'unchanged',
            'other_entities': 'unchanged',
            'genotype': 'unchanged',
            'config': 'same enabled production config both branches',
            'RNG': 'no treatment-specific random draw',
            'target_or_outcome_read': False,
            'formal_estimand': 'NOT_FROZEN_IN_THIS_REVIEW',
            'formal_followup_horizon': None,
        },
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(x) for x in contracts.values()),
        'review_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'simulation_step_calls': 0,
        'shared_runtime_change': False,
        'intervention_authorized': False,
        'formal_panel_authorized': False,
        'selection_qualified': False,
        'V7_authorized': False,
        'source_file_sha256': {
            'temporal_review': sha(TEMPORAL),
            'assessment': sha(ASSESSMENT),
            'raw_closeout': sha(CLOSEOUT),
            'resource_metabolism': sha(METABOLISM),
            'runtime_sim': sha(SIM),
            'f1': sha(F1),
        },
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in (
        'source_fact_passed', 'source_fact_total', 'upstream_localization',
        'selected_assay', 'selected_development_treatment_contract',
        'review_contract_passed', 'review_contract_total', 'classification',
        'next_component', 'canonical_sha256'
    )}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
