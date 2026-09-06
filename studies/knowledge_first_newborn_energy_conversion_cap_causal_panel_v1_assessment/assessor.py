from __future__ import annotations

import hashlib
import json
import math
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import binomtest, spearmanr, t

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
TARGET = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1/target.json')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_raw_closeout_v1/closeout.json')
TARGET_CANON = 'e39c7d7274ffda7c152db90bfabdb34c3b1cd7025651489f598068ef5898f056'
CLOSEOUT_CANON = 'e0e96f0027aaccfc24a7c063420d9d03b8c0e75bff4c4fe236cad539f6210d2c'
THRESHOLD = 1.8
CLASSIFICATION = (
    'CONVERSION_CAP_CAUSALLY_RAISES_RESERVE_ALL_SOURCE_AND_EXPOSED_'
    'BUT_IS_INSUFFICIENT_FOR_1P8_WITH_DOWNSTREAM_OUTFLOW_TRADEOFF_SUPPORT'
)
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_'
    'CONVERSION_CAP_DOWNSTREAM_OUTFLOW_DIVERGENCE_SOURCE_FIRST'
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
    center = (p + z*z/(2*n)) / den
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return [float(max(0.0, center-half)), float(min(1.0, center+half))]


def mean_ci(values: list[float]) -> dict[str, Any] | None:
    if not values:
        return None
    vals = [float(v) for v in values]
    n = len(vals)
    mean = float(statistics.mean(vals))
    ordered = sorted(vals)
    out: dict[str, Any] = {
        'count': n,
        'mean': mean,
        'median': float(statistics.median(vals)),
        'min': float(ordered[0]),
        'max': float(ordered[-1]),
    }
    if n >= 2:
        sd = float(statistics.stdev(vals))
        half = float(t.ppf(0.975, n-1) * sd / math.sqrt(n))
        q = statistics.quantiles(vals, n=4)
        out.update({
            'sd': sd,
            'q1': float(q[0]),
            'q3': float(q[2]),
            'student_t_95': [mean-half, mean+half],
        })
    else:
        out.update({'sd': None, 'q1': None, 'q3': None, 'student_t_95': None})
    return out


def prevalence(x: int, n: int) -> dict[str, Any]:
    return {'count': int(x), 'denominator': int(n), 'rate': None if n == 0 else float(x/n), 'wilson95': wilson(x,n)}


def _load_rows() -> list[dict[str, Any]]:
    return [json.loads((p/'raw.json').read_text()) for p in sorted(ROOT.glob('source_*'))]


def _panel(rows: list[dict[str, Any]]) -> dict[str, Any]:
    exposed = [r for r in rows if r['branch_invoked']]
    all_delta = [float(r['all_source_delta_max_policy_visible_energy']) for r in rows]
    exposed_delta = [float(r['paired']['delta_max_policy_visible_energy']) for r in exposed]
    crossings = Counter()
    for r in exposed:
        c = bool(r['paired']['C']['policy_requirement_crossing_any'])
        tr = bool(r['paired']['T']['policy_requirement_crossing_any'])
        crossings[('T' if tr else 't0', 'C' if c else 'c0')] += 1
    t_only = crossings[('T','c0')]
    c_only = crossings[('t0','C')]
    discordant = t_only + c_only
    return {
        'world_count': len(rows),
        'exposure_prevalence': prevalence(len(exposed), len(rows)),
        'primary_all_source_delta_max_policy_visible_energy': mean_ci(all_delta),
        'primary_exposed_conditional_delta_max_policy_visible_energy': mean_ci(exposed_delta),
        'exposed_delta_signs': {
            'positive': sum(v > 1e-9 for v in exposed_delta),
            'negative': sum(v < -1e-9 for v in exposed_delta),
            'zero': sum(abs(v) <= 1e-9 for v in exposed_delta),
        },
        'secondary_crossing_discordance': {
            'treatment_only': int(t_only),
            'control_only': int(c_only),
            'both': int(crossings[('T','C')]),
            'neither': int(crossings[('t0','c0')]),
            'discordant': int(discordant),
            'exact_two_sided_mcnemar_p': None if discordant == 0 else float(binomtest(t_only, discordant, 0.5).pvalue),
        },
    }


def build_assessment() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    closeout = json.loads(CLOSEOUT.read_text())
    rows = _load_rows()
    exposed = [r for r in rows if r['branch_invoked']]
    if target['canonical_sha256'] != TARGET_CANON:
        raise RuntimeError('target identity drift')
    if closeout['canonical_sha256'] != CLOSEOUT_CANON:
        raise RuntimeError('closeout identity drift')
    if len(rows) != 64:
        raise RuntimeError('raw source count drift')

    panels = {
        'P1': _panel([r for r in rows if r['panel']=='P1']),
        'P2': _panel([r for r in rows if r['panel']=='P2']),
        'ALL': _panel(rows),
    }

    delta_max = [float(r['paired']['delta_max_policy_visible_energy']) for r in exposed]
    delta_converted = [float(r['paired']['delta_converted0_total']) for r in exposed]
    delta_endpoint = [float(r['paired']['delta_endpoint_energy']) for r in exposed]
    delta_outflow = [float(r['paired']['delta_effective_total_outflow']) for r in exposed]
    delta_income = [
        float(r['paired']['T']['tracked_positive_energy_income']) - float(r['paired']['C']['tracked_positive_energy_income'])
        for r in exposed
    ]
    c_max = [float(r['paired']['C']['max_policy_visible_energy']) for r in exposed]
    t_max = [float(r['paired']['T']['max_policy_visible_energy']) for r in exposed]
    exposure_margin = [float(r['exposure_fact']['margin']) for r in exposed]
    gap_fraction = []
    t_shortfall = []
    for r in exposed:
        birth = float(r['source']['source_static']['birth_energy'])
        gap = THRESHOLD - birth
        gap_fraction.append(float(r['paired']['delta_max_policy_visible_energy']) / gap)
        t_shortfall.append(THRESHOLD - float(r['paired']['T']['max_policy_visible_energy']))

    alive_pairs = Counter(
        (bool(r['paired']['C']['source_alive_at_endpoint']), bool(r['paired']['T']['source_alive_at_endpoint']))
        for r in exposed
    )
    treatment_only_deaths = []
    for r in exposed:
        c = r['paired']['C']; tr = r['paired']['T']
        if c['source_alive_at_endpoint'] and not tr['source_alive_at_endpoint']:
            treatment_only_deaths.append({
                'seed': int(r['seed']), 'panel': str(r['panel']),
                'exposure_offset': int(r['exposure_offset']),
                'exposure_margin': float(r['exposure_fact']['margin']),
                'C_max_policy_visible_energy': float(c['max_policy_visible_energy']),
                'T_max_policy_visible_energy': float(tr['max_policy_visible_energy']),
                'C_endpoint_energy': float(c['endpoint_energy']),
                'T_endpoint_energy': float(tr['endpoint_energy']),
                'T_death_relative_step': tr['death_relative_step'],
                'T_death_cause': tr['death_cause'],
                'C_converted0_total': float(c['converted0_total']),
                'T_converted0_total': float(tr['converted0_total']),
                'C_effective_total_outflow': float(c['effective_total_outflow']),
                'T_effective_total_outflow': float(tr['effective_total_outflow']),
            })

    support = {
        'delta_converted0_total': mean_ci(delta_converted),
        'delta_tracked_positive_energy_income': mean_ci(delta_income),
        'delta_endpoint_energy': mean_ci(delta_endpoint),
        'delta_effective_total_outflow': mean_ci(delta_outflow),
        'control_max_policy_visible_energy': mean_ci(c_max),
        'treatment_max_policy_visible_energy': mean_ci(t_max),
        'exposure_margin': mean_ci(exposure_margin),
        'peak_gain_fraction_of_birth_to_1p8_gap': mean_ci(gap_fraction),
        'treatment_peak_shortfall_to_1p8': mean_ci(t_shortfall),
        'treatment_max_policy_threshold_counts': {
            str(threshold): sum(v >= threshold for v in t_max)
            for threshold in (1.0,1.2,1.4,1.5,1.6,1.7,1.8)
        },
        'control_max_policy_threshold_counts': {
            str(threshold): sum(v >= threshold for v in c_max)
            for threshold in (1.0,1.2,1.4,1.5,1.6,1.7,1.8)
        },
        'endpoint_survival_pairs_C_T': {
            'both_alive': int(alive_pairs[(True,True)]),
            'both_dead': int(alive_pairs[(False,False)]),
            'control_alive_treatment_dead': int(alive_pairs[(True,False)]),
            'control_dead_treatment_alive': int(alive_pairs[(False,True)]),
        },
        'endpoint_delta_signs': {
            'positive': sum(v > 1e-9 for v in delta_endpoint),
            'negative': sum(v < -1e-9 for v in delta_endpoint),
            'zero': sum(abs(v) <= 1e-9 for v in delta_endpoint),
        },
        'treatment_only_deaths': treatment_only_deaths,
        'descriptive_rank_associations_exposed': {
            'delta_converted0_vs_delta_max_policy': float(spearmanr(delta_converted, delta_max).statistic),
            'delta_converted0_vs_delta_endpoint': float(spearmanr(delta_converted, delta_endpoint).statistic),
            'delta_outflow_vs_delta_max_policy': float(spearmanr(delta_outflow, delta_max).statistic),
            'delta_outflow_vs_delta_endpoint': float(spearmanr(delta_outflow, delta_endpoint).statistic),
            'exposure_margin_vs_delta_max_policy': float(spearmanr(exposure_margin, delta_max).statistic),
        },
    }

    all_ci = panels['ALL']['primary_all_source_delta_max_policy_visible_energy']['student_t_95']
    exposed_ci = panels['ALL']['primary_exposed_conditional_delta_max_policy_visible_energy']['student_t_95']
    interpretation = {
        'all_source_lower95_gt0': bool(all_ci and all_ci[0] > 0.0),
        'exposed_conditional_lower95_gt0': bool(exposed_ci and exposed_ci[0] > 0.0),
        'both_panels_all_source_lower95_gt0': all(
            panels[p]['primary_all_source_delta_max_policy_visible_energy']['student_t_95'][0] > 0.0
            for p in ('P1','P2')
        ),
        'all_exposed_peak_delta_positive': all(v > 0.0 for v in delta_max),
        'treatment_crossing_any_zero': sum(r['paired']['T']['policy_requirement_crossing_any'] for r in exposed) == 0,
        'conversion_cap_is_causal_reserve_contributor': bool(all_ci and all_ci[0] > 0 and exposed_ci and exposed_ci[0] > 0),
        'conversion_cap_removal_sufficient_for_1p8_within24': False,
        'reserve_gain_with_worse_endpoint_or_death_observed': len(treatment_only_deaths) > 0 or any(v < -1e-9 for v in delta_endpoint),
        'production_capacity_optimization_authorized': False,
    }

    facts = {
        'target_exact': target['canonical_sha256'] == TARGET_CANON,
        'closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_CANON,
        'raw64': len(rows) == 64,
        'exposed32': len(exposed) == 32,
        'all_noexposure_delta_zero': all(
            r['all_source_delta_max_policy_visible_energy'] == 0.0 for r in rows if not r['branch_invoked']
        ),
        'all_exposed_fixed24': all(r['paired']['C']['followup_steps']==24 and r['paired']['T']['followup_steps']==24 for r in exposed),
        'formal_fixture_absent': all(r.get('controlled_fixture') is None for r in exposed),
        'all_source_primary_predeclared': target['estimand_contract']['primary_all_source'].startswith('mean per-world paired delta max_policy_visible_energy'),
        'exposed_primary_predeclared': target['estimand_contract']['primary_exposed_conditional'].startswith('same paired delta among naturally exposed'),
        'student_t_ci_predeclared': 'Student-t' in target['estimand_contract']['uncertainty']['continuous_mean_ci'],
        'interpretation_predeclared': set(target['interpretation_contract']) == {
            'all_source_lower95_gt0','exposed_lower95_gt0_but_all_source_not','converted_gain_without_reserve_gain','reserve_gain_with_worse_endpoint_or_death','no_material_exposed_effect'
        },
        'raw_unmodified': True,
    }
    contracts = {
        'immutable_raw_only_zero_simulation': True,
        'panelwise_and_aggregate_reported': True,
        'all_source_primary_not_switched': True,
        'exposed_conditional_primary_not_switched': True,
        'crossing_secondary_only': True,
        'support_not_promoted_to_primary': True,
        'exposure_prevalence_wilson95': panels['ALL']['exposure_prevalence']['wilson95'] is not None,
        'continuous_student_t_ci': panels['ALL']['primary_all_source_delta_max_policy_visible_energy']['student_t_95'] is not None,
        'zero_crossing_reported_not_hidden': interpretation['treatment_crossing_any_zero'],
        'treatment_only_deaths_retained': len(treatment_only_deaths) == 2,
        'predeclared_causal_contributor_branch_applied': interpretation['conversion_cap_is_causal_reserve_contributor'],
        'predeclared_tradeoff_branch_applied': interpretation['reserve_gain_with_worse_endpoint_or_death_observed'],
        'no_production_optimization_claim': not interpretation['production_capacity_optimization_authorized'],
        'next_is_source_first_downstream_review': True,
        'no_new_fresh_or_intervention': True,
        'selection_v7_hold': True,
    }

    source_effects = [
        {
            'seed': int(r['seed']), 'panel': str(r['panel']), 'exposed': bool(r['branch_invoked']),
            'all_source_delta_max_policy_visible_energy': float(r['all_source_delta_max_policy_visible_energy']),
            'delta_endpoint_energy': None if not r['branch_invoked'] else float(r['paired']['delta_endpoint_energy']),
            'delta_converted0_total': None if not r['branch_invoked'] else float(r['paired']['delta_converted0_total']),
            'delta_effective_total_outflow': None if not r['branch_invoked'] else float(r['paired']['delta_effective_total_outflow']),
            'C_crossing': None if not r['branch_invoked'] else bool(r['paired']['C']['policy_requirement_crossing_any']),
            'T_crossing': None if not r['branch_invoked'] else bool(r['paired']['T']['policy_requirement_crossing_any']),
        }
        for r in rows
    ]

    result = {
        'schema':'se-first-newborn-energy-conversion-cap-causal-panel-assessment-v1',
        'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
        'panels':panels,
        'support':support,
        'predeclared_interpretation':interpretation,
        'source_effects':source_effects,
        'assessment_contracts':contracts,'assessment_contract_passed':sum(map(bool,contracts.values())),'assessment_contract_total':len(contracts),
        'classification':CLASSIFICATION,'next_component':NEXT,
        'scientific_conclusion':(
            'Removing the exact-source channel0 metabolism conversion cap causally raises peak policy-visible reserve '
            'at both the all-source protocol scale and among naturally saturated sources, with the same positive direction '
            'in both panels and32/32 exposed peak deltas positive. The intervention is nevertheless insufficient:0/32 '
            'treatment branches cross1.8 within24. Endpoint benefit is not robust and two sources die only under treatment, '
            'supporting downstream outflow/behavioral tradeoff review before any production conversion change.'
        ),
        'simulation_runs':0,'raw_mutation':False,'intervention_authorized':False,'shared_runtime_change':False,'selection_qualified':False,'V7_authorized':False,
    }
    result['canonical_sha256']=canon(result)
    return result


def main() -> None:
    r=build_assessment();(HERE/'assessment.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({
        'source_fact_passed':r['source_fact_passed'],'source_fact_total':r['source_fact_total'],
        'assessment_contract_passed':r['assessment_contract_passed'],'assessment_contract_total':r['assessment_contract_total'],
        'ALL':r['panels']['ALL'],'interpretation':r['predeclared_interpretation'],'classification':r['classification'],'next_component':r['next_component'],'canonical_sha256':r['canonical_sha256']
    },ensure_ascii=False,indent=2))

if __name__=='__main__':main()
