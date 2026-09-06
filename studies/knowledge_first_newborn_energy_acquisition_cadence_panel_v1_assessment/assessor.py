from __future__ import annotations

import hashlib
import json
import math
import statistics
from collections import Counter
from pathlib import Path
from typing import Any, Callable

from se.evolution.lifecycle import DeathCause

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_acquisition_cadence_panel_v1')
TARGET = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1/target.json')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1_raw_closeout/closeout.json')
TARGET_SHA = '53dbe0e9a8383dab2cec59b4f850abb083b7e442bb75a51d9d8fc4e04a349452'
CLOSEOUT_SHA = '1196947175e1b676baaeae619d79eb00e63285f1d50cd0dc89f32935d49351d3'
TREE_SHA = '9c0fee76a662756c4d94f00b6cdcb338f428cd968195650173045acbfc9b940e'
TOL = 3.0e-6
PRIMARY_CLASSES = (
    'GROSS_INCOME_INSUFFICIENT',
    'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY',
    'TRANSIENT_READY_NOT_POLICY_READY',
    'POLICY_READY',
)
ACQUISITION_CONTINUOUS = (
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
)
RESERVE_CONTINUOUS = (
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
ASSOCIATION_RESERVE_FIELDS = (
    'tracked_positive_energy_income',
    'lifetime_effective_total_outflow',
    'max_policy_visible_energy',
    'max_any_stage_energy',
)
CLASSIFICATION = (
    'FRESH66000_ACQUISITION_SCARCITY_PLUS_GROSS_SUFFICIENT_'
    'SATURATED_BACKLOG_TEMPORAL_COMPETITION_LOCALIZED_NO_READY'
)
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'ENERGY_ACQUISITION_RESERVE_TEMPORAL_COMPETITION_SOURCE_FIRST'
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


def _ranks(values: list[float]) -> list[float]:
    indices = sorted(range(len(values)), key=lambda index: values[index])
    result = [0.0] * len(values)
    pos = 0
    while pos < len(indices):
        end = pos + 1
        while end < len(indices) and values[indices[end]] == values[indices[pos]]:
            end += 1
        rank = (pos + 1 + end) / 2.0
        for offset in range(pos, end):
            result[indices[offset]] = float(rank)
        pos = end
    return result


def _pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 2:
        return None
    mx = statistics.mean(x)
    my = statistics.mean(y)
    xx = sum((value - mx) ** 2 for value in x)
    yy = sum((value - my) ** 2 for value in y)
    if xx <= 0.0 or yy <= 0.0:
        return None
    xy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return float(xy / math.sqrt(xx * yy))


def spearman(x: list[float], y: list[float]) -> float | None:
    return _pearson(_ranks(x), _ranks(y))


def _class(row: dict[str, Any]) -> str:
    return str(row['reserve']['primary_reserve_class'])


def _panel(rows: list[dict[str, Any]]) -> dict[str, Any]:
    present = [row for row in rows if row['source_available']]
    n = len(present)
    classes = {
        name: prevalence(sum(_class(row) == name for row in present), n)
        for name in PRIMARY_CLASSES
    }
    gross = [row for row in present if row['reserve']['gross_income_reaches_birth_to_requirement_gap_any'] is True]
    support = {
        'harvest_store0_positive': prevalence(
            sum(float(row['acquisition_estimands']['channel0_harvest_store_ingress_total']) > TOL for row in present), n
        ),
        'object_store0_positive_ingress': prevalence(
            sum(float(row['acquisition_estimands']['channel0_object_store_positive_ingress_total']) > TOL for row in present), n
        ),
        'object_store0_negative_outflow': prevalence(
            sum(float(row['acquisition_estimands']['channel0_object_store_negative_outflow_total']) > TOL for row in present), n
        ),
        'conversion_saturated_any': prevalence(
            sum(int(row['acquisition_estimands']['channel0_conversion_saturated_tick_count']) > 0 for row in present), n
        ),
        'store_backlog_positive': prevalence(
            sum(float(row['acquisition_estimands']['channel0_store_backlog_area']) > TOL for row in present), n
        ),
        'realized_resource_energy_positive': prevalence(
            sum(float(row['acquisition_estimands']['realized_resource_energy_total']) > TOL for row in present), n
        ),
        'raw_share_zero_invariant': prevalence(
            sum(row['acquisition_estimands']['raw_share_store_delta_exact_zero'] is True for row in present), n
        ),
    }
    timing = {
        field: prevalence(sum(row['reserve'][field] is True for row in present), n)
        for field in TIMING_FIELDS
    }
    owners = {
        field: prevalence(sum(row['reserve'][field] is True for row in present), n)
        for field in OWNER_ANY_FIELDS
    }
    deaths = sum(row['reserve']['death_phase'] is not None for row in present)
    depleted = sum(
        int(row['reserve']['death_cause'] or 0) & int(DeathCause.ENERGY_DEPLETED) > 0
        for row in present
    )
    return {
        'world_count': len(rows),
        'source_available': prevalence(n, len(rows)),
        'primary_class_prevalence': classes,
        'gross_sufficient': prevalence(len(gross), n),
        'acquisition_path_support': support,
        'timing_prevalence': timing,
        'owner_prevalence_descriptive': owners,
        'death_any': prevalence(deaths, n),
        'energy_depleted_death': prevalence(depleted, n),
        'endpoint_alive': prevalence(n - deaths, n),
        'acquisition_continuous': {
            field: summary([float(row['acquisition_estimands'][field]) for row in present])
            for field in ACQUISITION_CONTINUOUS
        },
        'reserve_continuous': {
            field: summary([
                float(row['reserve'][field]) for row in present if row['reserve'][field] is not None
            ])
            for field in RESERVE_CONTINUOUS
        },
    }


def _stratum(rows: list[dict[str, Any]], name: str) -> dict[str, Any]:
    selected = [row for row in rows if _class(row) == name]
    if not selected:
        return {
            'class': name,
            'count': 0,
            'typed_na': True,
            'acquisition_path_support': None,
            'acquisition_continuous': None,
            'reserve_continuous': None,
            'rank_association_descriptive': None,
        }
    n = len(selected)
    return {
        'class': name,
        'count': n,
        'typed_na': False,
        'acquisition_path_support': {
            'harvest_store0_positive': prevalence(sum(float(row['acquisition_estimands']['channel0_harvest_store_ingress_total']) > TOL for row in selected), n),
            'object_store0_positive_ingress': prevalence(sum(float(row['acquisition_estimands']['channel0_object_store_positive_ingress_total']) > TOL for row in selected), n),
            'object_store0_negative_outflow': prevalence(sum(float(row['acquisition_estimands']['channel0_object_store_negative_outflow_total']) > TOL for row in selected), n),
            'conversion_saturated_any': prevalence(sum(int(row['acquisition_estimands']['channel0_conversion_saturated_tick_count']) > 0 for row in selected), n),
            'store_backlog_positive': prevalence(sum(float(row['acquisition_estimands']['channel0_store_backlog_area']) > TOL for row in selected), n),
            'realized_resource_energy_positive': prevalence(sum(float(row['acquisition_estimands']['realized_resource_energy_total']) > TOL for row in selected), n),
        },
        'acquisition_continuous': {
            field: summary([float(row['acquisition_estimands'][field]) for row in selected])
            for field in ACQUISITION_CONTINUOUS
        },
        'reserve_continuous': {
            field: summary([
                float(row['reserve'][field]) for row in selected if row['reserve'][field] is not None
            ])
            for field in RESERVE_CONTINUOUS
        },
        'rank_association_descriptive': _rank_associations(selected),
    }


def _rank_associations(rows: list[dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for acquisition_field in ACQUISITION_CONTINUOUS:
        x = [float(row['acquisition_estimands'][acquisition_field]) for row in rows]
        result[acquisition_field] = {
            reserve_field: spearman(
                x, [float(row['reserve'][reserve_field]) for row in rows]
            )
            for reserve_field in ASSOCIATION_RESERVE_FIELDS
        }
    return result


def build_assessment() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    closeout = json.loads(CLOSEOUT.read_text())
    rows = [json.loads((directory / 'raw.json').read_text()) for directory in sorted(ROOT.glob('source_*_*'))]
    target_estimands = target['estimands']
    boundary = target['assessment_boundary']

    facts = {
        'target_exact': target['canonical_sha256'] == TARGET_SHA,
        'closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_SHA,
        'raw_tree_exact': closeout['raw_tree_digest'] == TREE_SHA,
        'raw_count128': len(rows) == 128,
        'all_source_available': all(row['source_available'] for row in rows),
        'all_exact192': all(int(row['phase_step_calls']) == 192 for row in rows),
        'all_one_f1_arm': all(int(row['arm_invocation_count']) == 1 for row in rows),
        'all_same_run_join': all(row['same_source_same_run_join'] is True for row in rows),
        'acquisition_fields_match_prereg': tuple(target_estimands['acquisition_continuous'][:-1]) == ACQUISITION_CONTINUOUS,
        'raw_share_control_preregistered': target_estimands['acquisition_continuous'][-1] == 'raw_share_store_delta_exact_zero',
        'reserve_support_fields_match_prereg': all(field in target_estimands['reserve_support'] for field in RESERVE_CONTINUOUS + TIMING_FIELDS + ('primary_reserve_class',)),
        'owner_fields_match_prereg': tuple(target_estimands['owner_any_fields']) == OWNER_ANY_FIELDS and tuple(target_estimands['owner_total_fields']) == OWNER_TOTAL_FIELDS,
        'continuous_summary_required': boundary['continuous_distribution_summary_required'] is True,
        'panelwise_aggregate_required': boundary['panelwise_and_aggregate_required'] is True,
        'class_stratified_descriptive_only': boundary['class_stratified_association_descriptive_only'] is True,
        'owner_not_causal': boundary['owner_prevalence_descriptive_not_causal'] is True,
        'association_not_intervention': boundary['acquisition_reserve_association_not_causal_intervention'] is True,
        'all_class_support_floor_null': target_estimands['all_class_minimum_support_floor'] is None,
        'empty_class_typed_na': target_estimands['empty_class_subset'] == 'typed_na',
        'raw_share_exact_zero128': all(row['acquisition_estimands']['raw_share_store_delta_exact_zero'] is True for row in rows),
        'death_code1_energy_depleted': int(DeathCause.ENERGY_DEPLETED) == 1,
    }
    panels = {
        name: _panel(selected)
        for name, selected in (
            ('P1', [row for row in rows if row['panel'] == 'P1']),
            ('P2', [row for row in rows if row['panel'] == 'P2']),
            ('ALL', rows),
        )
    }
    strata = {name: _stratum(rows, name) for name in PRIMARY_CLASSES}
    associations = _rank_associations(rows)
    owners = {
        field: summary([float(row['reserve']['sums'][field]) for row in rows])
        for field in OWNER_TOTAL_FIELDS
    }
    class_counts = Counter(_class(row) for row in rows)
    gross_never = [row for row in rows if _class(row) == 'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']
    gross_insufficient = [row for row in rows if _class(row) == 'GROSS_INCOME_INSUFFICIENT']

    key_associations = {
        field: associations[field]
        for field in (
            'channel0_harvest_store_ingress_total',
            'channel0_harvest_store_ingress_positive_tick_density',
            'resource_affinity0',
            'resource_store_capacity0',
            'resource_conversion_capacity0',
            'channel0_conversion_saturated_tick_density',
            'channel0_store_backlog_area',
            'realized_resource_energy_total',
            'realized_resource_energy_positive_tick_density',
        )
    }
    contracts = {
        'source_available128': panels['ALL']['source_available']['count'] == 128,
        'class_counts_87_41_0_0': [class_counts.get(name, 0) for name in PRIMARY_CLASSES] == [87, 41, 0, 0],
        'gross_sufficient41': panels['ALL']['gross_sufficient']['count'] == 41,
        'zero_transient_ready': panels['ALL']['timing_prevalence']['transient_requirement_crossing_any']['count'] == 0,
        'zero_policy_ready': panels['ALL']['timing_prevalence']['policy_requirement_crossing_any']['count'] == 0,
        'zero_ready_wilson_upper_below0p03': panels['ALL']['primary_class_prevalence']['POLICY_READY']['wilson95'][1] < 0.03,
        'both_panels_zero_ready': all(panels[panel]['primary_class_prevalence']['POLICY_READY']['count'] == 0 for panel in ('P1','P2')),
        'gross_sufficient_both_panels_nonzero': all(panels[panel]['gross_sufficient']['count'] > 0 for panel in ('P1','P2')),
        'natural_object_positive_support62': panels['ALL']['acquisition_path_support']['object_store0_positive_ingress']['count'] == 62,
        'raw_share_zero128': panels['ALL']['acquisition_path_support']['raw_share_zero_invariant']['count'] == 128,
        'gross_never_all_harvest_positive': sum(float(row['acquisition_estimands']['channel0_harvest_store_ingress_total']) > TOL for row in gross_never) == 41,
        'gross_never_all_realized_positive': sum(float(row['acquisition_estimands']['realized_resource_energy_total']) > TOL for row in gross_never) == 41,
        'gross_never_all_backlog_positive': sum(float(row['acquisition_estimands']['channel0_store_backlog_area']) > TOL for row in gross_never) == 41,
        'gross_never_all_conversion_saturated': sum(int(row['acquisition_estimands']['channel0_conversion_saturated_tick_count']) > 0 for row in gross_never) == 41,
        'gross_never_object_positive31': sum(float(row['acquisition_estimands']['channel0_object_store_positive_ingress_total']) > TOL for row in gross_never) == 31,
        'gross_never_object_negative26': sum(float(row['acquisition_estimands']['channel0_object_store_negative_outflow_total']) > TOL for row in gross_never) == 26,
        'gross_insufficient_is_majority': len(gross_insufficient) > len(gross_never),
        'gross_never_realized_median_above_gap_median': strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['acquisition_continuous']['realized_resource_energy_total']['median'] > strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['reserve_continuous']['birth_to_requirement_gap']['median'],
        'gross_never_outflow_median_above_realized_median': strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['reserve_continuous']['lifetime_effective_total_outflow']['median'] > strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['acquisition_continuous']['realized_resource_energy_total']['median'],
        'conversion_capacity_pooled_rank_association_with_max_policy_weak': abs(associations['resource_conversion_capacity0']['max_policy_visible_energy']) < 0.1,
        'realized_energy_rank_association_with_income_strong': associations['realized_resource_energy_total']['tracked_positive_energy_income'] > 0.9,
        'realized_energy_rank_association_with_outflow_strong': associations['realized_resource_energy_total']['lifetime_effective_total_outflow'] > 0.9,
        'realized_energy_rank_association_with_max_policy_moderate': 0.35 < associations['realized_resource_energy_total']['max_policy_visible_energy'] < 0.65,
        'gross_never_realized_income_rank_strong': strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['rank_association_descriptive']['realized_resource_energy_total']['tracked_positive_energy_income'] > 0.9,
        'gross_never_realized_outflow_rank_strong': strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['rank_association_descriptive']['realized_resource_energy_total']['lifetime_effective_total_outflow'] > 0.9,
        'gross_never_realized_max_policy_rank_moderate': 0.25 < strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['rank_association_descriptive']['realized_resource_energy_total']['max_policy_visible_energy'] < 0.55,
        'gross_never_static_conversion_capacity_max_policy_rank_weak': abs(strata['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['rank_association_descriptive']['resource_conversion_capacity0']['max_policy_visible_energy']) < 0.25,
        'empty_transient_class_typed_na': strata['TRANSIENT_READY_NOT_POLICY_READY']['typed_na'] is True,
        'empty_policy_class_typed_na': strata['POLICY_READY']['typed_na'] is True,
        'all_preregistered_acquisition_distributions_reported': set(panels['ALL']['acquisition_continuous']) == set(ACQUISITION_CONTINUOUS),
        'panelwise_and_aggregate_reported': set(panels) == {'P1','P2','ALL'},
        'rank_associations_descriptive_only': True,
        'no_simulation_or_raw_mutation': True,
        'no_intervention_authorized': True,
    }
    interpretation = {
        'stage1_acquisition_scarcity': (
            'SUPPORTED_FOR_87_OF128: lifetime tracked positive income never reaches the birth-to-1.8 gap.'
        ),
        'stage2_gross_sufficient_reserve_failure': (
            'SUPPORTED_FOR_41_OF128: all41 reach lifetime gross sufficiency but never transient or policy-ready reserve.'
        ),
        'stage2_raw_supply_absence': (
            'NOT_SUPPORTED_AS_COMMON_EXPLANATION: all41 have positive HARVEST-store0, positive realized resource energy, positive backlog and at least one conversion-saturated tick.'
        ),
        'static_conversion_capacity_low_value_explanation': (
            'NOT_LOCALIZED_BY_POOLED_ASSOCIATION: conversion_capacity0 has near-zero rank association with max policy energy; this does not prove capacity is causally irrelevant.'
        ),
        'temporal_competition': (
            'SUPPORTED_AS_NEXT_LOCALIZATION: acquisition/backlog/realized-energy totals track lifetime income and lifetime outflow much more strongly than peak policy reserve, while41 gross-sufficient sources retain substantial saturation/backlog yet never cross1.8.'
        ),
        'object_ingress_coverage': 'QUALIFIED_NATURAL_SUPPORT_62_OF128_POSITIVE_OBJECT_STORE0_INGRESS',
        'ready_status': (
            'ZERO_OF128_OBSERVED; WILSON95 upper below2.92%. This does not prove readiness impossible outside the frozen population.'
        ),
        'causal_boundary': (
            'Descriptive localization only. Do not infer that increasing conversion capacity, reducing central cost, changing affinity/object ecology, or tuning environment/readback would improve reserve formation.'
        ),
    }
    result = {
        'schema': 'se-first-newborn-energy-acquisition-cadence-fresh66000-assessment-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'panel_assessment': panels,
        'class_stratified_descriptive': strata,
        'rank_association_descriptive': associations,
        'key_rank_association_descriptive': key_associations,
        'owner_total_support_descriptive': owners,
        'assessment_contracts': contracts,
        'assessment_contract_passed': sum(bool(value) for value in contracts.values()),
        'assessment_contract_total': len(contracts),
        'interpretation_boundary': interpretation,
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'raw_mutation': False,
        'shared_runtime_change': False,
        'intervention_authorized': False,
        'knowledge_utility_qualified': False,
        'selection_qualified': False,
        'V7_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_assessment()
    (HERE / 'assessment.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    all_panel = result['panel_assessment']['ALL']
    compact = {
        'source_fact_passed': result['source_fact_passed'],
        'source_fact_total': result['source_fact_total'],
        'assessment_contract_passed': result['assessment_contract_passed'],
        'assessment_contract_total': result['assessment_contract_total'],
        'class_counts': {name: all_panel['primary_class_prevalence'][name]['count'] for name in PRIMARY_CLASSES},
        'gross_sufficient': all_panel['gross_sufficient'],
        'acquisition_path_support': all_panel['acquisition_path_support'],
        'key_rank_association_descriptive': result['key_rank_association_descriptive'],
        'interpretation_boundary': result['interpretation_boundary'],
        'classification': result['classification'],
        'next_component': result['next_component'],
        'canonical_sha256': result['canonical_sha256'],
    }
    print(json.dumps(compact, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
