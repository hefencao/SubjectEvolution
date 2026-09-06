from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
PREFLIGHT = Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1/preflight.json')
DEVELOPMENT_M_SEEDS = (66100103, 66100107, 66100220)
FOLLOWUP = 24


def canon(payload: Any) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    ).hexdigest()


def summary(values: list[float]) -> dict[str, Any]:
    a = np.asarray(values, dtype=np.float64)
    return {
        'count': int(a.size), 'mean': float(a.mean()), 'median': float(np.median(a)),
        'q1': float(np.quantile(a, 0.25)), 'q3': float(np.quantile(a, 0.75)),
        'min': float(a.min()), 'max': float(a.max()),
    }


def post_step_energy(records: list[dict[str, Any]], endpoint: float) -> list[float]:
    # Reverse the exact telescoping identity E_end = E_start + income - outflow.
    out = [0.0] * len(records)
    energy = float(endpoint)
    for index in range(len(records) - 1, -1, -1):
        out[index] = energy
        energy = energy - float(records[index]['income']) + float(records[index]['effective_outflow'])
    return out


def exposed_sources() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for directory in sorted(RESULT_ROOT.glob('source_*')):
        raw_path = directory / 'raw.json'
        if not raw_path.exists():
            continue
        raw = json.loads(raw_path.read_text())
        if raw.get('category') != 'NATURAL_FIRST_SATURATION_EXPOSED':
            continue
        treatment = raw['paired']['T']
        records = treatment['records']
        energies = post_step_energy(records, treatment['endpoint_energy'])
        rows.append({
            'seed': int(raw['seed']), 'panel': str(raw['panel']),
            'source_entity_id': int(raw['source']['source_entity_id']),
            'exposure_tick': int(raw['exposure_tick']), 'exposure_offset': int(raw['exposure_offset']),
            'T_record_count': len(records), 'T_endpoint_energy': float(treatment['endpoint_energy']),
            'T_source_alive_at_endpoint': bool(treatment['source_alive_at_endpoint']),
            'T_post_step_energy_mean24': float(sum(energies) / FOLLOWUP),
        })
    return rows


def build_review() -> dict[str, Any]:
    preflight = json.loads(PREFLIGHT.read_text())
    all_rows = exposed_sources()
    development = [row for row in all_rows if row['seed'] in DEVELOPMENT_M_SEEDS]
    holdout = [row for row in all_rows if row['seed'] not in DEVELOPMENT_M_SEEDS]
    holdout_panels = Counter(row['panel'] for row in holdout)
    all_panels = Counter(row['panel'] for row in all_rows)
    t_retention = [row['T_post_step_energy_mean24'] for row in holdout]

    source_facts = {
        'v0730_refund_mechanics_complete': preflight['mechanical_contract_passed'] == preflight['mechanical_contract_total'],
        'v0730_peak_primary_mechanically_blind': preflight['estimator_diagnostic']['mechanical_result'].startswith('BLIND'),
        'fresh66100_natural_exposure_count_exact32': len(all_rows) == 32,
        'all_exposure_records_fixed24': all(row['T_record_count'] == FOLLOWUP for row in all_rows),
        'development_M_seed_set_exact': sorted(row['seed'] for row in development) == sorted(DEVELOPMENT_M_SEEDS),
        'development_M_seed_count3': len(development) == 3,
        'M_unseen_holdout_count29': len(holdout) == 29,
        'M_unseen_holdout_panels_both_present': set(holdout_panels) == {'P1', 'P2'},
        'holdout_panel_counts_11_18': holdout_panels == {'P1': 11, 'P2': 18},
        'original_panel_counts_13_19': all_panels == {'P1': 13, 'P2': 19},
        'holdout_seed_identity_unique': len({row['seed'] for row in holdout}) == 29,
        'holdout_source_identity_present': all(row['source_entity_id'] > 0 for row in holdout),
        'post_step_energy_reconstructible_from_frozen_T': all(math.isfinite(x) and x >= -1e-6 for x in t_retention),
        'post_step_retention_not_binary_death_only': len({round(x, 9) for x in t_retention}) > 20,
        'review_runs_zero_Simulation': True,
        'no_new_fresh_allocated': True,
    }

    contracts = {
        'replace_peak_with_post_step_retention_primary': True,
        'primary_fixed24_equal_source_weight': True,
        'primary_definition': 'M1_MINUS_T_MEAN24_POST_STEP_SOURCE_ENERGY_DEAD_AFTER_DEATH_ZERO',
        'future_raw_records_post_step_end_energy_directly': True,
        'future_assessor_rechecks_telescoping_end_energy': True,
        'policy_visible_energy_mean24_is_timing_support_not_primary': True,
        'endpoint_energy24_is_support_not_primary': True,
        'endpoint_survival24_is_support_not_primary': True,
        'max_policy_energy_rejected_for_packet_cost_mediation': True,
        'M1_refunds_first_exact_source_packet_only': True,
        'M1_first_packet_admission_and_sidecar_precede_refund': True,
        'M1_later_source_packets_pay_production_cost': True,
        'repeated_refund_deferred_as_policy_level_question': True,
        'scientific_evaluation_uses_only_M_unseen_29': True,
        'development3_preserved_as_apparatus_only_not_effect_estimate': True,
        'original32_preserved_as_context_cohort_not_redefined': True,
        'no_holdout_seed_replacement_or_panel_rebalancing': True,
        'packet_absent_M1_minus_T_is_mechanism_exact_zero': True,
        'packet_triggered_conditional_is_support_only_no_minimum_gate': True,
        'T_must_exact_rebuild_frozen_v0727_authority_per_seed': True,
        'first_refund_event_identity_must_match_T_before_refund': True,
        'fixed24_no_window_extension': True,
        'report_holdout_mean_median_interval_and_sign_counts': True,
        'report_P1_P2_separately_as_support_not_gate': True,
        'report_endpoint_survival_discordance_and_1p8_crossing_as_support': True,
        'no_packet_conversion_environment_reproduction_repricing': True,
        'post_outcome_internal_holdout_not_independent_confirmation': True,
        'positive_internal_holdout_only_authorizes_independent_confirmation_review': True,
        'scientific_checkpoint_assay_not_authorized_until_pipeline_preflight_and_target_freeze': True,
    }

    payload: dict[str, Any] = {
        'schema': 'se-first-newborn-packet-sender-cost-mediation-estimand-review-v1',
        'source_fact_passed': sum(source_facts.values()), 'source_fact_total': len(source_facts),
        'source_facts': source_facts,
        'review_contract_passed': sum(v is True or isinstance(v, str) for v in contracts.values()),
        'review_contract_total': len(contracts), 'review_contracts': contracts,
        'cohorts': {
            'natural_exposure_context32': [row['seed'] for row in all_rows],
            'development_M_consumed3': [row['seed'] for row in development],
            'M_unseen_internal_holdout29': [row['seed'] for row in holdout],
            'holdout_panel_counts': dict(sorted(holdout_panels.items())),
        },
        'frozen_T_holdout_baseline': {
            'post_step_energy_mean24': summary(t_retention),
            'alive_at_endpoint': sum(row['T_source_alive_at_endpoint'] for row in holdout),
            'dead_by_endpoint': sum(not row['T_source_alive_at_endpoint'] for row in holdout),
        },
        'estimand_selection': {
            'selected_primary': 'M1_MINUS_T_MEAN24_POST_STEP_SOURCE_ENERGY',
            'formula': '(1/24) * sum_{k=1..24}(E_end_M1[k] - E_end_T[k]); post-death E_end=0',
            'reason': 'packet debit occurs after policy selection, so same-step post-step energy observes the debit immediately while max and late-window policy-only summaries can be blind',
            'support': ['M1_MINUS_T_ENDPOINT_ENERGY24', 'T_M1_SURVIVAL_DISCORDANCE24', 'M1_MINUS_T_POLICY_VISIBLE_MEAN24', 'T_M1_1P8_CROSSING', 'FIRST_REFUND_STEP_AND_PACKET_IDENTITY'],
        },
        'intervention_selection': {
            'selected': 'M1_FIRST_PRODUCTION_ADMITTED_EXACT_SOURCE_PACKET_POST_ADMISSION_REFUND_ONLY',
            'later_source_packet_cost': 'PRODUCTION_COST_RESTORED',
            'repeated_refund_status': 'DEFERRED_POLICY_LEVEL_REPRICING_QUESTION',
        },
        'interpretation': {
            'generalization_unit': '29 M-unseen internal-holdout natural-exposure sources; development3 excluded from effect estimation but retained as apparatus evidence',
            'zero_packet': 'exact zero mediation, not missing data',
            'localized_only': 'effect concentrated in very few holdout sources supports catastrophic-tail mediation, not general repricing',
            'broad_positive': 'broader holdout retention improvement supports packet sender debit as a serial reserve competitor and only advances to independent-confirmation review',
            'readiness': 'even 1.8 crossing in M1 is post-outcome mechanism evidence, not production or fitness authorization',
        },
        'simulation_runs': 0, 'fresh_family_allocated': False, 'intervention_authorized': False,
        'classification': 'SELECT_M_UNSEEN29_FIRST_PACKET_ONLY_POST_STEP_RETENTION_MEDIATION_PIPELINE_PREFLIGHT_NEXT',
        'next_component': 'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION_RETENTION_PANEL_PIPELINE',
    }
    payload['canonical_sha256'] = canon(payload)
    return payload


def main() -> None:
    payload = build_review()
    (HERE / 'review.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: payload[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
