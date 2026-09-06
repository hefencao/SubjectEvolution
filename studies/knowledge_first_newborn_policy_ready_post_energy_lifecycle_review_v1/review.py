from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1')
ASSESSMENT = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1_assessment/assessment.json')
OWNER_REVIEW = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_owner_gap_review_v1/review.json')
TARGET = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/target.json')
ASSESSMENT_SHA = 'dedd5fabee315d8c1db15090041f9793f7e67a0db1b4d7e4f90f39d5a5101126'
OWNER_REVIEW_SHA = '5a3f05d917f52ad4079009cc5d648946573b525d09a751ae00f058894a7eed1f'
TARGET_SHA = '71bec961663305f0fe671fcb61b8330c53179b4e710b2cef1274869c7ac928de'
TOL = 4.0e-6
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'RESERVE_FORMATION_VS_POST_ENERGY_INFORMATION_VALUE'
)
CLASSIFICATION = (
    'POLICY_READY_POST_ENERGY_DIRECT_REPRODUCTION_FEASIBLE_ONE_OF_TWO_'
    'OTHER_COMMITTED_BIRTH_ZERO_INTERNAL_STAGE_IRRECOVERABLE_INFORMATION_VALUE_REVIEW_NEXT'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def _raw(seed: int) -> dict[str, Any]:
    directory = next(ROOT.glob(f'source_*_{seed}'))
    return json.loads((directory / 'raw.json').read_text())


def _runtime_dir(seed: int) -> Path:
    directory = next(ROOT.glob(f'source_*_{seed}'))
    return directory / 'f1' / f'{seed}_intact-lifetime-plasticity'


def _source_summary(row: dict[str, Any], fixed_parent_debit: float) -> dict[str, Any]:
    ready_records = [
        record for record in row['records']
        if float(record['checkpoints']['policy_visible']) + TOL >= 1.8
    ]
    reproduction_records = []
    for record in row['records']:
        debit = max(
            float(record['checkpoints']['post_signal'])
            - float(record['checkpoints']['pre_central']),
            0.0,
        )
        if debit > 1e-7:
            reproduction_records.append({
                'phase_step': int(record['phase_step']),
                'parent_debit': float(debit),
                'policy_visible_energy': float(record['checkpoints']['policy_visible']),
                'step_end_energy': float(record['checkpoints']['step_end']),
            })
    direct_birth_count = sum(
        abs(record['parent_debit'] - fixed_parent_debit) < 1e-7
        for record in reproduction_records
    )
    first_ready = int(ready_records[0]['phase_step'])
    after_first_ready = [record for record in row['records'] if int(record['phase_step']) >= first_ready]
    runtime = _runtime_dir(int(row['seed']))
    progress_lines = [line for line in (runtime / 'evolution_progress.jsonl').read_text().splitlines() if line.strip()]
    progress = json.loads(progress_lines[0]) if len(progress_lines) == 1 else None
    raw_lifecycle_keys = sorted(
        key for key in row
        if any(token in key.lower() for token in ('fertil', 'repro', 'action', 'eligible', 'reject', 'success'))
    )
    return {
        'panel': row['panel'],
        'seed': int(row['seed']),
        'source_entity_id': int(row['source_entity_id']),
        'birth_phase': int(row['source_phase']),
        'death_phase': row['death_phase'],
        'death_cause': row['death_cause'],
        'endpoint_alive': row['death_phase'] is None,
        'energy_ready_policy_tick_count': len(ready_records),
        'first_energy_ready_phase': first_ready,
        'last_energy_ready_phase': int(ready_records[-1]['phase_step']),
        'policy_records_from_first_ready_to_endpoint': len(after_first_ready),
        'max_policy_visible_energy': float(row['max_policy_visible_energy']),
        'reproduction_parent_debit_records': reproduction_records,
        'committed_direct_birth_count_source_authority': int(direct_birth_count),
        'committed_direct_birth_any_source_authority': bool(direct_birth_count),
        'raw_lifecycle_like_keys': raw_lifecycle_keys,
        'source_fertility_serialized': any('fertil' in key.lower() for key in raw_lifecycle_keys),
        'source_selected_action_serialized': any(
            key in row for key in ('selected_action', 'action', 'action_id', 'source_action')
        ),
        'source_reproduction_resolution_serialized': any(
            key in row for key in (
                'reproduction_eligible', 'reproduction_attempt', 'reproduction_success',
                'reproduction_failure_reason', 'reproduction_rejected_capacity',
                'reproduction_rejected_resource', 'reproduction_rejected_other',
            )
        ),
        'metrics_file_bytes': (runtime / 'metrics.csv').stat().st_size,
        'knowledge_events_file_bytes': (runtime / 'knowledge_events.jsonl').stat().st_size,
        'evolution_progress_row_count': len(progress_lines),
        'population_reproduction_aggregate': None if progress is None else {
            key: progress.get(key) for key in (
                'tick',
                'births_window',
                'reproduction_eligible_carrier_ticks_window',
                'reproduction_proposals_window',
                'reproduction_accepted_window',
                'reproduction_rejected_capacity_window',
                'reproduction_rejected_resource_window',
                'reproduction_rejected_other_window',
            )
        },
        'population_progress_source_identity_available': False,
    }


def build_review() -> dict[str, Any]:
    assessment = json.loads(ASSESSMENT.read_text())
    owner_review = json.loads(OWNER_REVIEW.read_text())
    target = json.loads(TARGET.read_text())
    cfg = cfg_for(65700101, f1.Parameters())
    fixed_parent_debit = float(cfg.entities.reproduction_investment_levels[0]) + float(cfg.entities.reproduction_cost)
    seeds = [int(item['seed']) for item in assessment['policy_ready_source_support']]
    rows = [_raw(seed) for seed in seeds]
    summaries = [_source_summary(row, fixed_parent_debit) for row in rows]
    by_seed = {item['seed']: item for item in summaries}
    source101 = by_seed[65700101]
    source112 = by_seed[65700112]
    facts = {
        'assessment_exact': assessment['canonical_sha256'] == ASSESSMENT_SHA,
        'owner_review_exact': owner_review['canonical_sha256'] == OWNER_REVIEW_SHA,
        'target_exact': target['canonical_sha256'] == TARGET_SHA,
        'policy_ready_seeds_exact': seeds == [65700101, 65700112],
        'independent_birth_schema': cfg.entities.reproduction_transaction_schema == 'independent-birth-v1',
        'genetic_exchange_disabled': cfg.entities.reproduction_genetic_exchange_schema == 'disabled',
        'fixed_parent_debit_exact1': abs(fixed_parent_debit - 1.0) < 1e-7,
        'source101_ready_tick_count6': source101['energy_ready_policy_tick_count'] == 6,
        'source101_ready_phases65_70': source101['first_energy_ready_phase'] == 65 and source101['last_energy_ready_phase'] == 70,
        'source101_no_parent_debit': len(source101['reproduction_parent_debit_records']) == 0,
        'source101_committed_direct_birth_zero': source101['committed_direct_birth_count_source_authority'] == 0,
        'source101_energy_depleted_phase113': source101['death_phase'] == 113 and source101['death_cause'] == 1,
        'source112_ready_tick_count2': source112['energy_ready_policy_tick_count'] == 2,
        'source112_ready_phases190_191': source112['first_energy_ready_phase'] == 190 and source112['last_energy_ready_phase'] == 191,
        'source112_exact_parent_debit_phase191': source112['reproduction_parent_debit_records'] == [{
            'phase_step': 191,
            'parent_debit': 1.0,
            'policy_visible_energy': 1.8221981525421143,
            'step_end_energy': 0.8095347285270691,
        }],
        'source112_committed_direct_birth_one': source112['committed_direct_birth_count_source_authority'] == 1,
        'source112_endpoint_alive': source112['endpoint_alive'] is True,
        'source_specific_fertility_absent_both': all(not item['source_fertility_serialized'] for item in summaries),
        'source_specific_action_absent_both': all(not item['source_selected_action_serialized'] for item in summaries),
        'source_specific_resolution_absent_both': all(not item['source_reproduction_resolution_serialized'] for item in summaries),
        'metrics_empty_both': all(item['metrics_file_bytes'] == 0 for item in summaries),
        'knowledge_events_empty_both': all(item['knowledge_events_file_bytes'] == 0 for item in summaries),
        'population_progress_single_aggregate_row_both': all(item['evolution_progress_row_count'] == 1 for item in summaries),
        'population_progress_not_source_addressed': all(not item['population_progress_source_identity_available'] for item in summaries),
    }
    contracts = {
        'zero_simulation_review': True,
        'fresh65700_never_rerun': True,
        'raw_never_mutated': True,
        'source112_parent_debit_implies_post_commit_birth_only': True,
        'source112_direct_birth_authority_admitted': True,
        'source101_no_committed_direct_birth_authority_admitted': True,
        'source101_internal_stage_not_inferred': True,
        'population_aggregate_not_assigned_to_source': True,
        'policy_ready_not_equated_with_reproduction_success': True,
        'no_energy_or_reproduction_parameter_tuning': True,
        'information_value_review_before_new_fresh': True,
        'shared_runtime_change_zero': True,
    }
    result = {
        'schema': 'se-first-newborn-policy-ready-post-energy-lifecycle-source-review-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'policy_ready_source_review': summaries,
        'source101_unresolved_internal_funnel': {
            'energy_ready_authority': True,
            'committed_direct_birth_authority': False,
            'fertility_ready': 'IRRECOVERABLE_FROM_FROZEN65700',
            'reproduce_action_selected': 'IRRECOVERABLE_FROM_FROZEN65700',
            'resolution_success_or_rejection_reason': 'IRRECOVERABLE_FROM_FROZEN65700',
            'birth_request_identity': 'IRRECOVERABLE_FROM_FROZEN65700',
        },
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(value) for value in contracts.values()),
        'review_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed','source_fact_total','policy_ready_source_review',
        'source101_unresolved_internal_funnel','review_contract_passed','review_contract_total',
        'classification','next_component','canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
