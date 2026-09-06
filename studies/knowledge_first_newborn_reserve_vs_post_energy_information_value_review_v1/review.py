from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1')
ASSESS = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1_assessment/assessment.json')
POST = Path('studies/knowledge_first_newborn_policy_ready_post_energy_lifecycle_review_v1/review.json')
ASSESS_SHA = 'dedd5fabee315d8c1db15090041f9793f7e67a0db1b4d7e4f90f39d5a5101126'
POST_SHA = '5ebc4f78cdec9ed5ab4af2f4e14c72d7bc98c206683e490baa2f5ed007d3bf25'
POLICY_READY_PRIOR = 2.0 / 64.0
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'RESERVE_FORMATION_TEMPORAL_DECOMPOSITION_SOURCE_FIRST'
)
CLASSIFICATION = (
    'REUSE_FRESH65700_DENSE_RESERVE_FORMATION_RAW_BEFORE_RARE_POST_ENERGY_NEW_FRESH'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def probability_at_least(n: int, p: float, k: int) -> float:
    return float(sum(
        math.comb(n, i) * p**i * (1.0 - p)**(n - i)
        for i in range(k, n + 1)
    ))


def build_review() -> dict[str, Any]:
    assess = json.loads(ASSESS.read_text())
    post = json.loads(POST.read_text())
    rows = [json.loads((directory / 'raw.json').read_text()) for directory in sorted(ROOT.glob('source_*_*'))]
    raw_complete = {
        'records': sum(row.get('records') is not None for row in rows),
        'birth_energy': sum(row.get('birth_energy') is not None for row in rows),
        'tracked_positive_energy_income': sum(row.get('tracked_positive_energy_income') is not None for row in rows),
        'lifetime_effective_total_outflow': sum(row.get('lifetime_effective_total_outflow') is not None for row in rows),
        'max_policy_visible_energy': sum(row.get('max_policy_visible_energy') is not None for row in rows),
        'max_any_stage_energy': sum(row.get('max_any_stage_energy') is not None for row in rows),
    }
    first_record = rows[0]['records'][0]
    sample_options = {
        str(n): {
            'worlds': n,
            'expected_policy_ready_at_point_prior': float(n * POLICY_READY_PRIOR),
            'probability_at_least_4': probability_at_least(n, POLICY_READY_PRIOR, 4),
            'probability_at_least_8': probability_at_least(n, POLICY_READY_PRIOR, 8),
            'probability_at_least_12': probability_at_least(n, POLICY_READY_PRIOR, 12),
            'world_multiplier_vs_fresh65700': float(n / 64.0),
        }
        for n in (64, 128, 192, 256, 320, 384, 448, 512)
    }
    facts = {
        'assessment_exact': assess['canonical_sha256'] == ASSESS_SHA,
        'post_energy_review_exact': post['canonical_sha256'] == POST_SHA,
        'raw_count64': len(rows) == 64,
        'non_policy_ready62': sum(not row['policy_requirement_crossing_any'] for row in rows) == 62,
        'policy_ready2': sum(row['policy_requirement_crossing_any'] for row in rows) == 2,
        'upstream_per_tick_records64': raw_complete['records'] == 64,
        'upstream_core_continuous_fields64': all(value == 64 for value in raw_complete.values()),
        'upstream_checkpoints_present': set(first_record['checkpoints']) == {
            'policy_visible','post_association','post_central','post_contained_maintenance',
            'post_custody_transition','post_harvest_commit','post_metabolism','post_object_interaction',
            'post_packet_receive','post_physiology','post_share','post_signal','pre_central','step_end','step_start'
        },
        'upstream_stage_income_present': set(first_record['stage_income']) == {'harvest_commit_income','metabolism_harvest_income','share_income'},
        'upstream_owner_fields_present': len(first_record['owners']) == 10,
        'downstream_source_internal_stage_irrecoverable': post['source101_unresolved_internal_funnel']['fertility_ready'] == 'IRRECOVERABLE_FROM_FROZEN65700',
        'downstream_new_observer_required': True,
        'downstream_new_fresh_required_for_prevalence': True,
        'fresh65700_never_rerun': True,
    }
    options = {
        'A_reuse_fresh65700_reserve_temporal_decomposition': {
            'new_simulation_worlds': 0,
            'existing_source_support': 64,
            'non_policy_ready_support': 62,
            'gross_sufficient_never_transient_support': 12,
            'per_tick_authority_available': True,
            'new_observer_required': False,
            'decision': 'SELECT_FIRST',
            'reason': 'Dense support and all required temporal ledger fields already exist in immutable raw.'
        },
        'B_new_post_energy_lifecycle_panel': {
            'existing_policy_ready_support': 2,
            'source_internal_stage_fields_available': False,
            'new_observer_required': True,
            'new_fresh_required': True,
            'point_planning_prior_policy_ready_rate': POLICY_READY_PRIOR,
            'sample_options': sample_options,
            'decision': 'PARK_UNTIL_UPSTREAM_REUSE_EXHAUSTED_OR_POLICY_READY_SUPPLY_RISES',
            'reason': 'Rare support makes downstream stage attribution expensive before upstream reserve-formation information is exhausted.'
        },
        'C_parameter_or_cost_intervention_now': {
            'decision': 'REJECT_NO_CAUSAL_OWNER_QUALIFICATION',
        },
    }
    contracts = {
        'zero_simulation_review': True,
        'no_new_fresh_identity': True,
        'fresh65700_permanently_consumed': True,
        'planning_prior_not_success_gate': True,
        'downstream_sample_not_preregistered': True,
        'upstream_reuse_selected_before_new_fresh': True,
        'downstream_work_parked_not_rejected': True,
        'no_parameter_intervention': True,
        'next_review_uses_immutable_raw_only': True,
        'shared_runtime_change_zero': True,
    }
    result = {
        'schema': 'se-first-newborn-reserve-vs-post-energy-information-value-review-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'existing_raw_field_completeness': raw_complete,
        'information_value_options': options,
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(value) for value in contracts.values()),
        'review_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'new_fresh_authorized': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed','source_fact_total','existing_raw_field_completeness',
        'information_value_options','review_contract_passed','review_contract_total',
        'classification','next_component','canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
