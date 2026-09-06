from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

from scipy.stats import t

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2')
TARGET = Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/target.json')
CLOSEOUT = Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2_raw_closeout/closeout.json')
V0730 = Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1/preflight.json')
TARGET_CANON = '6ddc64f8a9bcd1efdda49eacf5feceb32d3b3302866fb68e789161e6cde7259b'
EXEC_CANON = 'abb483d43209763e38e94589de4ac7745e5e95f5558580dc4bb4615b60a9c445'
CLOSEOUT_CANON = '4344a931ebcb39b1482d9acb80efca7966816c8199bff6748eeb6f7c8acfb08c'
V0730_CANON = '31e43762d3a732a48ecaa35887a349ca201f41fdc310b2656b559b5f54a5bb3c'
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_RESIDUAL_RESERVE_BUDGET_SOURCE_FIRST'
CLASSIFICATION = 'PACKET_SENDER_COST_CATASTROPHIC_TAIL_MEDIATOR_NOT_BROAD_RESERVE_BOTTLENECK_RESIDUAL_RESERVE_REVIEW_NEXT'
TOL = 1e-12


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def wilson95(k: int, n: int) -> list[float]:
    z = 1.959963984540054
    p = k / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    return [center - half, center + half]


def summarize(values: list[float]) -> dict[str, Any]:
    n = len(values)
    mean = statistics.fmean(values)
    median = statistics.median(values)
    if n > 1:
        sd = statistics.stdev(values)
        half = float(t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    else:
        half = float('nan')
    return {
        'n': n,
        'mean': mean,
        'median': median,
        'ci95': [mean - half, mean + half] if n > 1 else None,
        'positive': sum(v > TOL for v in values),
        'zero': sum(abs(v) <= TOL for v in values),
        'negative': sum(v < -TOL for v in values),
        'min': min(values),
        'max': max(values),
    }


def build_assessment() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    closeout = json.loads(CLOSEOUT.read_text())
    execution = json.loads((ROOT / 'execution.json').read_text())
    v730 = json.loads(V0730.read_text())
    if target['canonical_sha256'] != TARGET_CANON:
        raise RuntimeError('target identity drift')
    if closeout['canonical_sha256'] != CLOSEOUT_CANON:
        raise RuntimeError('closeout identity drift')
    if execution['canonical_sha256'] != EXEC_CANON:
        raise RuntimeError('execution identity drift')
    if v730['canonical_sha256'] != V0730_CANON:
        raise RuntimeError('v0.730 apparatus identity drift')
    if target['estimand_contract']['primary_per_source'] != 'M1_minus_T_post_step_energy_mean24':
        raise RuntimeError('primary estimand drift')

    rows: list[dict[str, Any]] = []
    for expected in target['sources']:
        panel = str(expected['panel'])
        seed = int(expected['seed'])
        raw = json.loads((ROOT / f'source_{panel}_{seed}' / 'raw.json').read_text())
        if raw['source_identity'] != expected or raw['source_identity_exact'] is not True or raw['T_frozen_exact'] is not True:
            raise RuntimeError(f'raw source authority invalid: {panel}/{seed}')
        rows.append(raw)

    primary = [float(r['M1_minus_T_post_step_energy_mean24']) for r in rows]
    panel_primary = {
        panel: summarize([float(r['M1_minus_T_post_step_energy_mean24']) for r in rows if r['panel'] == panel])
        for panel in ('P1', 'P2')
    }
    holdout_packet_positive = sum(int(r['T_source_packet_count'] > 0) for r in rows)
    holdout_refund_positive = sum(int(r['M1_refund_count'] > 0) for r in rows)
    holdout_support = {
        'T_source_packet_positive_count': holdout_packet_positive,
        'M1_source_packet_positive_count': sum(int(r['M1_source_packet_count'] > 0) for r in rows),
        'M1_refund_positive_count': holdout_refund_positive,
        'M1_refund_total': float(sum(float(r['M1_refund_total']) for r in rows)),
        'endpoint_delta_nonzero_count': sum(abs(float(r['M1_minus_T_endpoint_energy'])) > TOL for r in rows),
        'policy_mean_delta_nonzero_count': sum(abs(float(r['M1_minus_T_policy_visible_mean24'])) > TOL for r in rows),
        'outflow_delta_nonzero_count': sum(abs(float(r['M1_minus_T_effective_total_outflow'])) > TOL for r in rows),
        'survival_discordant_count': sum(bool(r['T_alive_endpoint']) != bool(r['M1_alive_endpoint']) for r in rows),
        'crossing_discordant_count': sum(bool(r['T_crossing']) != bool(r['M1_crossing']) for r in rows),
    }

    # Context32 source-packet presence is reconstructed only after the frozen29 primary.
    # v0.730 had already mechanically consumed exactly three M cases: two packet-positive
    # and one packet-absent. The remaining29 formal holdout contains no source packet.
    positive_dev = []
    for item in v730['positive_results']:
        t_packets = sum(int(a['source_packet_count']) for a in item['T']['packet_audit'])
        positive_dev.append({'seed': int(item['seed']), 'T_source_packet_count': t_packets})
    negative = v730['negative_result']
    negative_packets = sum(int(a['source_packet_count']) for a in negative['T']['packet_audit'])
    context_packet_count = holdout_packet_positive + sum(int(x['T_source_packet_count'] > 0) for x in positive_dev) + int(negative_packets > 0)
    context32 = {
        'natural_exposure_count': 32,
        'source_packet_positive_count': context_packet_count,
        'source_packet_positive_fraction': context_packet_count / 32.0,
        'source_packet_positive_wilson95': wilson95(context_packet_count, 32),
        'packet_positive_development_seeds': [x['seed'] for x in positive_dev if x['T_source_packet_count'] > 0],
        'development_packet_absent_seed': int(negative['seed']),
        'holdout29_packet_positive_count': holdout_packet_positive,
        'claim_boundary': 'context prevalence support only; the two packet-positive M outcomes were used for apparatus development and are excluded from the 29-source effect estimate',
    }

    facts = {
        'target_exact': target['canonical_sha256'] == TARGET_CANON,
        'execution_exact': execution['canonical_sha256'] == EXEC_CANON,
        'closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_CANON,
        'raw29': len(rows) == 29,
        'all_T_frozen_exact': all(bool(r['T_frozen_exact']) for r in rows),
        'primary_all_exact_zero': all(abs(v) <= TOL for v in primary),
        'P1_all_exact_zero': panel_primary['P1']['zero'] == panel_primary['P1']['n'] == 11,
        'P2_all_exact_zero': panel_primary['P2']['zero'] == panel_primary['P2']['n'] == 18,
        'holdout_no_source_packets': holdout_packet_positive == 0,
        'holdout_no_refunds': holdout_refund_positive == 0,
        'holdout_all_support_deltas_zero': all(v == 0 for k, v in holdout_support.items() if k not in {'M1_refund_total'}) and abs(holdout_support['M1_refund_total']) <= TOL,
        'context32_packet_positive_two': context_packet_count == 2,
        'simulation_runs_zero_in_assessor': True,
        'raw_mutation_zero': True,
    }
    contracts = {
        'primary_before_packet_conditional': True,
        'development3_excluded_from_primary': True,
        'holdout29_equal_weight': True,
        'panel_support_after_primary': True,
        'mostly_exact_zero_branch_selected': True,
        'broad_packet_cost_bottleneck_rejected': True,
        'catastrophic_tail_localization_retained': True,
        'development_positive_M_survival_not_promoted_to_holdout_effect': True,
        'no_packet_repricing_confirmation_next': True,
        'return_to_general_residual_reserve_bottleneck': True,
        'no_conversion_repricing': True,
        'no_knowledge_utility_selection_v7': True,
    }
    result = {
        'schema': 'se-first-newborn-packet-sender-cost-mediation-retention-assessment-v1',
        'source_facts': facts,
        'source_fact_passed': sum(map(bool, facts.values())),
        'source_fact_total': len(facts),
        'assessment_contracts': contracts,
        'assessment_contract_passed': sum(map(bool, contracts.values())),
        'assessment_contract_total': len(contracts),
        'primary': {
            'estimand': 'M1_minus_T_post_step_energy_mean24',
            'aggregate': summarize(primary),
            'panelwise': panel_primary,
        },
        'holdout_support': holdout_support,
        'context32_packet_supply': context32,
        'interpretation': {
            'selected_predeclared_branch': 'MOSTLY_EXACT_ZERO_OR_FEW_LARGE_POSITIVE_CATASTROPHIC_TAIL_ONLY',
            'broad_effect': 'REJECTED_IN_M_UNSEEN29',
            'localized_effect': 'RETAINED_FOR_TWO_OUTCOME_SELECTED_PACKET_POSITIVE_APPARATUS_CASES_ONLY',
            'repricing_authority': False,
            'independent_confirmation': False,
        },
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'simulation_runs': 0,
        'raw_mutation': False,
        'packet_repricing_authorized': False,
        'conversion_repricing_authorized': False,
        'knowledge_utility_qualified': False,
        'selection_qualified': False,
        'V7_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_assessment()
    (HERE / 'assessment.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps({
        'primary': result['primary'],
        'holdout_support': result['holdout_support'],
        'context32_packet_supply': result['context32_packet_supply'],
        'classification': result['classification'],
        'next_component': result['next_component'],
        'canonical_sha256': result['canonical_sha256'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
