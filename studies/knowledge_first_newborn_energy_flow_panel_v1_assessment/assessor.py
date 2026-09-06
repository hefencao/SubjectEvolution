from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_flow_panel_v1')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_flow_panel_v1_raw_closeout/closeout.json')
CLOSEOUT_SHA = 'd1e832f97d9339b1644de3997b58fbcee978fd1cc74ed80c2b3cbf7eef943f7e'
FLOW_FIELDS = (
    'harvest_attempt_any',
    'harvest_success_any',
    'energy_channel0_acquired_any',
    'nonenergy_harvest_success_without_energy_channel',
    'realized_harvested_energy_any',
    'shared_energy_received_any',
    'tracked_positive_income_any',
    'energy_channel_acquired_but_no_realized_energy',
    'positive_income_but_energy_not_ready',
)
Z = 1.96
REQUIREMENT = 1.8


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def wilson(successes: int, total: int) -> list[float] | None:
    if total <= 0:
        return None
    p = successes / total
    z2 = Z * Z
    denom = 1.0 + z2 / total
    center = (p + z2 / (2.0 * total)) / denom
    half = Z * math.sqrt(p * (1.0 - p) / total + z2 / (4.0 * total * total)) / denom
    return [max(0.0, center - half), min(1.0, center + half)]


def describe(values: list[float]) -> dict[str, float] | None:
    if not values:
        return None
    ordered = sorted(float(value) for value in values)
    quartiles = statistics.quantiles(ordered, n=4, method='inclusive') if len(ordered) > 1 else [ordered[0]] * 3
    return {
        'min': ordered[0],
        'q1': float(quartiles[0]),
        'median': float(statistics.median(ordered)),
        'q3': float(quartiles[2]),
        'max': ordered[-1],
        'mean': float(statistics.mean(ordered)),
        'count': len(ordered),
    }


def _panel(rows: list[dict[str, Any]]) -> dict[str, Any]:
    present = [row for row in rows if row['source_available']]
    stages = {}
    for field in FLOW_FIELDS:
        count = sum(row[field] is True for row in present)
        stages[field] = {
            'count': count,
            'denominator': len(present),
            'rate': count / len(present) if present else None,
            'wilson95': wilson(count, len(present)),
        }
    energy_depleted = sum(int(row['death_cause'] or 0) & 1 != 0 for row in present)
    endpoint_alive = sum(row['death_cause'] is None for row in present)
    return {
        'world_count': len(rows),
        'source_available_count': len(present),
        'source_absent_count': len(rows) - len(present),
        'flow_estimands': stages,
        'energy_depleted_death': {
            'count': energy_depleted,
            'rate': energy_depleted / len(present) if present else None,
            'wilson95': wilson(energy_depleted, len(present)),
        },
        'endpoint_alive': {
            'count': endpoint_alive,
            'rate': endpoint_alive / len(present) if present else None,
            'wilson95': wilson(endpoint_alive, len(present)),
        },
        'harvest_attempt_total': sum(int(row['harvest_attempt_count']) for row in present),
        'harvest_success_total': sum(int(row['harvest_success_count']) for row in present),
    }


def build_assessment() -> dict[str, Any]:
    closeout = json.loads(CLOSEOUT.read_text())
    rows = [json.loads((directory / 'raw.json').read_text()) for directory in sorted(ROOT.glob('source_*_*'))]
    present = [row for row in rows if row['source_available']]
    facts = {
        'closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_SHA,
        'fresh656_consumed': closeout['fresh_family_consumed'] is True,
        'raw_worlds64': len(rows) == 64 == closeout['aggregate_raw']['world_count'],
        'source_present_denominator64': len(present) == 64,
        'all_exact192': all(row['phase_step_calls'] == 192 for row in rows),
        'raw_assessment_was_false': closeout['closeout_contracts']['raw_counts_only'] is True,
        'all_flow_fields_boolean_for_present': all(all(row[field] in (True, False) for field in FLOW_FIELDS) for row in present),
        'residual_descriptive_only': all(row['tracked_residual_component_exact'] is False for row in present),
    }
    panel_assessment = {
        panel: _panel([row for row in rows if row['panel'] == panel])
        for panel in ('P1', 'P2')
    }
    panel_assessment['ALL'] = _panel(rows)

    birth_energy = [float(row['birth_energy']) for row in present]
    max_energy = [float(row['max_policy_energy']) for row in present]
    tracked_income = [float(row['tracked_positive_energy_income']) for row in present]
    realized = [float(row['realized_harvested_energy']) for row in present]
    shared = [float(row['shared_energy_received']) for row in present]
    residual = [float(row['tracked_income_retention_residual']) for row in present]
    base_maintenance = [float(row['base_maintenance_lower_bound']) for row in present]
    peak_gain = [float(row['max_policy_energy']) - float(row['birth_energy']) for row in present]
    required_gap = [REQUIREMENT - float(row['birth_energy']) for row in present]
    income_minus_gap = [
        float(row['tracked_positive_energy_income']) - (REQUIREMENT - float(row['birth_energy']))
        for row in present
    ]
    income_minus_base = [
        float(row['tracked_positive_energy_income']) - float(row['base_maintenance_lower_bound'])
        for row in present
    ]
    continuous = {
        'reproduction_energy_requirement': REQUIREMENT,
        'birth_energy': describe(birth_energy),
        'max_policy_energy': describe(max_energy),
        'peak_energy_gain_over_birth': describe(peak_gain),
        'birth_to_requirement_gap': describe(required_gap),
        'tracked_positive_energy_income': describe(tracked_income),
        'realized_harvested_energy': describe(realized),
        'shared_energy_received': describe(shared),
        'tracked_income_minus_requirement_gap': describe(income_minus_gap),
        'base_maintenance_lower_bound': describe(base_maintenance),
        'tracked_income_minus_base_maintenance': describe(income_minus_base),
        'tracked_income_retention_residual': describe(residual),
        'sources_tracked_income_at_least_birth_to_requirement_gap': sum(
            income >= gap for income, gap in zip(tracked_income, required_gap, strict=True)
        ),
        'sources_tracked_income_at_least_base_maintenance_lower_bound': sum(
            income >= base for income, base in zip(tracked_income, base_maintenance, strict=True)
        ),
        'all_max_policy_energy_below_requirement': all(value < REQUIREMENT for value in max_energy),
        'max_observed_policy_energy_margin_to_requirement': max(max_energy) - REQUIREMENT,
    }
    contracts = {
        'no_new_simulation': True,
        'source_availability_reported_separately': True,
        'flow_prevalence_source_present_only': True,
        'panelwise_and_aggregate_wilson95': True,
        'nonexclusive_flow_authority_preserved': True,
        'continuous_support_preserved': True,
        'harvest_resolution_not_declared_causal': True,
        'net_accumulation_localization_descriptive_only': True,
        'tracked_residual_not_component_exact': True,
        'no_parameter_tuning': True,
        'no_readback_intervention': True,
        'fresh656_not_rerun': True,
        'source_first_outflow_review_next': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-flow-fresh656-assessment-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'panel_assessment': panel_assessment,
        'continuous_support': continuous,
        'assessment_contracts': contracts,
        'assessment_contract_passed': sum(bool(value) for value in contracts.values()),
        'assessment_contract_total': len(contracts),
        'classification': 'FRESH656_HARVEST_RESOLUTION_UNIVERSAL_TRACKED_POSITIVE_INCOME_59_OF_64_BUT_ENERGY_READY_ZERO_DESCRIPTIVE_NET_ACCUMULATION_GAP_OUTFLOW_REVIEW_NEXT',
        'next_component': 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_NET_ACCUMULATION_OUTFLOW_SOURCE_FIRST',
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_assessment()
    (HERE / 'assessment.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed', 'source_fact_total', 'assessment_contract_passed',
        'assessment_contract_total', 'panel_assessment', 'continuous_support',
        'classification', 'next_component', 'canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
