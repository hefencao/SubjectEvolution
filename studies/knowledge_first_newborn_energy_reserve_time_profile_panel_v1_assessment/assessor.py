from __future__ import annotations

import hashlib
import json
import math
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

from se.evolution.lifecycle import DeathCause

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1')
TARGET = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/target.json')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1_raw_closeout/closeout.json')
OWNER_REVIEW = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_owner_gap_review_v1/review.json')
TARGET_SHA = '71bec961663305f0fe671fcb61b8330c53179b4e710b2cef1274869c7ac928de'
CLOSEOUT_SHA = '57e40031b3e25def997e4c52e86752d516b54c9632b5f3d5e2344448525616d9'
OWNER_REVIEW_SHA = '5a3f05d917f52ad4079009cc5d648946573b525d09a751ae00f058894a7eed1f'
REQUIREMENT = 1.8
PRIMARY_CLASSES = (
    'GROSS_INCOME_INSUFFICIENT',
    'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY',
    'TRANSIENT_READY_NOT_POLICY_READY',
    'POLICY_READY',
)
TIMING_FIELDS = (
    'gross_income_reaches_birth_to_requirement_gap_any',
    'transient_requirement_crossing_any',
    'policy_requirement_crossing_any',
    'transient_ready_not_policy_ready_any',
    'prepolicy_packet_readiness_loss_any',
    'postincome_transient_ready_lost_before_next_policy_any',
)
OWNER_ANY_FIELDS = (
    'metabolism_effective_outflow_any',
    'packet_receive_effective_any',
    'object_interaction_effective_any',
    'custody_transition_effective_any',
    'contained_maintenance_effective_any',
    'share_effective_outflow_any',
    'signal_effective_any',
    'central_effective_any',
    'physiology_effective_any',
    'association_effective_any',
)
OWNER_TOTAL_FIELDS = tuple(field.removesuffix('_any') for field in OWNER_ANY_FIELDS)
CONTINUOUS_FIELDS = (
    'birth_energy',
    'birth_to_requirement_gap',
    'tracked_positive_energy_income',
    'lifetime_effective_total_outflow',
    'max_policy_visible_energy',
    'max_any_stage_energy',
    'max_stage_minus_policy_visible_energy',
    'positive_income_tick_count',
    'maximum_postincome_peak_to_next_policy_loss',
)
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'POLICY_READY_POST_ENERGY_LIFECYCLE_SOURCE_FIRST'
)
CLASSIFICATION = (
    'FRESH65700_GROSS_INFLOW_SPREAD_DOMINANT_AMONG_GROSS_SUFFICIENT_'
    'NO_TRANSIENT_ONLY_OBSERVED_TWO_POLICY_READY_POST_ENERGY_REVIEW_NEXT'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def wilson(x: int, n: int) -> list[float] | None:
    if n == 0:
        return None
    z = 1.959963984540054
    p = x / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def prevalence(x: int, n: int) -> dict[str, Any]:
    return {
        'count': int(x),
        'denominator': int(n),
        'rate': None if n == 0 else float(x / n),
        'wilson95': wilson(x, n),
    }


def summary(values: list[float]) -> dict[str, float | int] | None:
    if not values:
        return None
    ordered = sorted(float(value) for value in values)
    result: dict[str, float | int] = {
        'count': len(ordered),
        'min': ordered[0],
        'median': float(statistics.median(ordered)),
        'mean': float(statistics.mean(ordered)),
        'max': ordered[-1],
    }
    if len(ordered) >= 2:
        q = statistics.quantiles(ordered, n=4)
        result['q1'] = float(q[0])
        result['q3'] = float(q[2])
    return result


def _panel(rows: list[dict[str, Any]]) -> dict[str, Any]:
    present = [row for row in rows if row['source_available']]
    n = len(present)
    gross = [row for row in present if row['gross_income_reaches_birth_to_requirement_gap_any']]
    ng = len(gross)
    primary = {
        name: prevalence(sum(row['primary_reserve_class'] == name for row in present), n)
        for name in PRIMARY_CLASSES
    }
    conditional = {
        'denominator_definition': 'gross_income_reaches_birth_to_requirement_gap_any source subset',
        'denominator_count': ng,
        'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY': prevalence(
            sum(row['primary_reserve_class'] == 'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY' for row in gross), ng
        ),
        'TRANSIENT_READY_NOT_POLICY_READY': prevalence(
            sum(row['primary_reserve_class'] == 'TRANSIENT_READY_NOT_POLICY_READY' for row in gross), ng
        ),
        'POLICY_READY': prevalence(
            sum(row['primary_reserve_class'] == 'POLICY_READY' for row in gross), ng
        ),
    }
    timing = {
        field: prevalence(sum(row[field] is True for row in present), n)
        for field in TIMING_FIELDS
    }
    owners = {
        field: prevalence(sum(row[field] is True for row in present), n)
        for field in OWNER_ANY_FIELDS
    }
    deaths = sum(row['death_phase'] is not None for row in present)
    depleted = sum(int(row['death_cause'] or 0) & int(DeathCause.ENERGY_DEPLETED) > 0 for row in present)
    return {
        'world_count': len(rows),
        'source_available': prevalence(n, len(rows)),
        'primary_class_prevalence': primary,
        'gross_sufficient_conditional_primary': conditional,
        'timing_prevalence': timing,
        'owner_prevalence_descriptive': owners,
        'death_any': prevalence(deaths, n),
        'energy_depleted_death': prevalence(depleted, n),
        'endpoint_alive': prevalence(n - deaths, n),
    }


def build_assessment() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    closeout = json.loads(CLOSEOUT.read_text())
    owner_review = json.loads(OWNER_REVIEW.read_text())
    rows = [json.loads((directory / 'raw.json').read_text()) for directory in sorted(ROOT.glob('source_*_*'))]
    facts = {
        'target_exact': target['canonical_sha256'] == TARGET_SHA,
        'closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_SHA,
        'owner_gap_review_exact': owner_review['canonical_sha256'] == OWNER_REVIEW_SHA,
        'raw_count64': len(rows) == 64,
        'all_source_available': all(row['source_available'] for row in rows),
        'all_exact192': all(row['phase_step_calls'] == 192 for row in rows),
        'primary_classes_match_prereg': tuple(target['primary_reserve_classification']['classes']) == PRIMARY_CLASSES,
        'timing_fields_match_prereg': tuple(target['estimands']['timing_fields']) == TIMING_FIELDS,
        'owner_any_fields_match_prereg': tuple(target['estimands']['owner_any_fields']) == OWNER_ANY_FIELDS,
        'owner_total_fields_match_prereg': tuple(target['estimands']['owner_total_fields']) == OWNER_TOTAL_FIELDS,
        'panelwise_aggregate_required': target['assessment_boundary']['panelwise_and_aggregate_prevalence'] is True,
        'wilson_required': target['assessment_boundary']['wilson95_for_source_level_prevalence'] is True,
        'owner_descriptive_not_causal': target['assessment_boundary']['owner_prevalence_descriptive_not_causal'] is True,
        'timing_descriptive_not_intervention': target['assessment_boundary']['timing_prevalence_descriptive_not_intervention'] is True,
        'reproduction_support_posthoc_only': owner_review['review_contracts']['reproduction_owner_not_new_preregistered_primary'] is True,
        'death_code1_energy_depleted': int(DeathCause.ENERGY_DEPLETED) == 1,
    }
    panels = {
        name: _panel(panel_rows)
        for name, panel_rows in (
            ('P1', [row for row in rows if row['panel'] == 'P1']),
            ('P2', [row for row in rows if row['panel'] == 'P2']),
            ('ALL', rows),
        )
    }
    continuous = {
        field: summary([float(row[field]) for row in rows if row[field] is not None])
        for field in CONTINUOUS_FIELDS
    }
    owner_totals = {
        field: summary([float(row['sums'][field]) for row in rows])
        for field in OWNER_TOTAL_FIELDS
    }
    policy_ready_rows = [row for row in rows if row['primary_reserve_class'] == 'POLICY_READY']
    gross_rows = [row for row in rows if row['gross_income_reaches_birth_to_requirement_gap_any']]
    gross_never = [row for row in gross_rows if row['primary_reserve_class'] == 'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']
    transient_only = [row for row in gross_rows if row['primary_reserve_class'] == 'TRANSIENT_READY_NOT_POLICY_READY']
    policy_ready = [row for row in gross_rows if row['primary_reserve_class'] == 'POLICY_READY']
    policy_ready_support = [
        {
            'panel': row['panel'],
            'seed': int(row['seed']),
            'birth_energy': float(row['birth_energy']),
            'tracked_positive_energy_income': float(row['tracked_positive_energy_income']),
            'max_policy_visible_energy': float(row['max_policy_visible_energy']),
            'max_any_stage_energy': float(row['max_any_stage_energy']),
            'death_phase': row['death_phase'],
            'death_cause': row['death_cause'],
        }
        for row in policy_ready_rows
    ]
    aggregate = panels['ALL']
    contracts = {
        'source_availability64': aggregate['source_available']['count'] == 64,
        'primary_counts_exact50_12_0_2': [
            aggregate['primary_class_prevalence'][name]['count'] for name in PRIMARY_CLASSES
        ] == [50, 12, 0, 2],
        'gross_sufficient14': len(gross_rows) == 14,
        'gross_sufficient_conditional12_0_2': [len(gross_never), len(transient_only), len(policy_ready)] == [12, 0, 2],
        'transient_only_zero64_upper95_below0p057': (
            aggregate['primary_class_prevalence']['TRANSIENT_READY_NOT_POLICY_READY']['wilson95'][1] < 0.057
        ),
        'policy_ready_nonzero2': aggregate['primary_class_prevalence']['POLICY_READY']['count'] == 2,
        'policy_ready_ci_excludes_zero': aggregate['primary_class_prevalence']['POLICY_READY']['wilson95'][0] > 0.0,
        'gross_never_is_majority_of_gross_sufficient_observed': len(gross_never) > len(policy_ready) + len(transient_only),
        'gross_never_conditional_rate_above0p8': aggregate['gross_sufficient_conditional_primary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['rate'] > 0.8,
        'no_prepolicy_packet_readiness_loss_observed': aggregate['timing_prevalence']['prepolicy_packet_readiness_loss_any']['count'] == 0,
        'no_postincome_transient_loss_observed': aggregate['timing_prevalence']['postincome_transient_ready_lost_before_next_policy_any']['count'] == 0,
        'packet_receive_any4': aggregate['owner_prevalence_descriptive']['packet_receive_effective_any']['count'] == 4,
        'energy_depleted60': aggregate['energy_depleted_death']['count'] == 60,
        'endpoint_alive4': aggregate['endpoint_alive']['count'] == 4,
        'panel_policy_ready_asymmetry_preserved': panels['P1']['primary_class_prevalence']['POLICY_READY']['count'] == 2 and panels['P2']['primary_class_prevalence']['POLICY_READY']['count'] == 0,
        'panelwise_and_aggregate_wilson_reported': all(
            panels[panel]['primary_class_prevalence'][name]['wilson95'] is not None
            for panel in ('P1', 'P2', 'ALL') for name in PRIMARY_CLASSES
        ),
        'conditional_wilson_reported_without_posthoc_extension': all(
            aggregate['gross_sufficient_conditional_primary'][name]['wilson95'] is not None
            for name in PRIMARY_CLASSES[1:]
        ),
        'reproduction_support_not_primary': owner_review['derived_reproduction_owner_support']['authority'].startswith('post-hoc'),
        'owner_prevalence_descriptive_only': True,
        'no_energy_readback_environment_intervention_authorized': True,
        'fresh_simulation_zero': True,
        'raw_mutation_zero': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-reserve-time-profile-fresh65700-assessment-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'panel_assessment': panels,
        'continuous_support': continuous,
        'owner_total_support_descriptive': owner_totals,
        'posthoc_reproduction_closure_support': owner_review['derived_reproduction_owner_support'],
        'policy_ready_source_support': policy_ready_support,
        'assessment_contracts': contracts,
        'assessment_contract_passed': sum(bool(value) for value in contracts.values()),
        'assessment_contract_total': len(contracts),
        'interpretation_boundary': {
            'dominant_observed_gross_sufficient_pattern': 'gross-sufficient but never transient-ready',
            'transient_loss_hypothesis_status': 'NO_OBSERVED_SUPPORT_NOT_EXCLUDED_AT_ARBITRARILY_SMALL_PREVALENCE',
            'energy_gate_status': 'NOT_UNIVERSAL_TWO_OF64_POLICY_READY',
            'packet_readiness_block_status': 'NO_OBSERVED_PREPOLICY_PACKET_READINESS_LOSS_DESCRIPTIVE_ONLY',
            'post_energy_lifecycle_status': 'OPEN_FOR_TWO_POLICY_READY_SOURCES',
        },
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'energy_readback_environment_intervention_authorized': False,
        'selection_qualified': False,
        'V7_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_assessment()
    (HERE / 'assessment.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed','source_fact_total','assessment_contract_passed',
        'assessment_contract_total','panel_assessment','continuous_support',
        'policy_ready_source_support','interpretation_boundary','classification',
        'next_component','canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
