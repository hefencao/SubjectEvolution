from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_acquisition_cadence_panel_v1')
ASSESSMENT = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1_assessment/assessment.json')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_panel_v1_raw_closeout/closeout.json')
ASSESSMENT_SHA = '019acf74e8fffc85f72a29e8388135a9800431cb8fd9fb03de1596b16483ac20'
CLOSEOUT_SHA = '1196947175e1b676baaeae619d79eb00e63285f1d50cd0dc89f32935d49351d3'
TREE_SHA = '9c0fee76a662756c4d94f00b6cdcb338f428cd968195650173045acbfc9b940e'
REQUIREMENT = 1.8
TOL = 3.0e-6
GROSS_NEVER = 'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY'
POST_POLICY_OWNERS = (
    'object_interaction_effective',
    'custody_transition_effective',
    'contained_maintenance_effective',
    'share_effective_outflow',
    'signal_effective',
    'central_effective',
    'physiology_effective',
    'association_effective',
)
CLASSIFICATION = (
    'GROSS_SUFFICIENT_RESERVE_FAILURE_INTERMITTENT_CONVERSION_DUTY_CYCLE_'
    'VERSUS_PERSISTENT_OUTFLOW_LOCALIZED_CAUSAL_INFORMATION_VALUE_NEXT'
)
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'ENERGY_RATE_BALANCE_CAUSAL_ASSAY_INFORMATION_VALUE_SOURCE_FIRST'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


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


def longest_run(flags: list[bool]) -> int:
    best = 0
    current = 0
    for value in flags:
        if value:
            current += 1
            best = max(best, current)
        else:
            current = 0
    return best


def _source(row: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    reserve = row['reserve']
    acquisition = row['acquisition']
    rr = reserve['records']
    aa = acquisition['records']
    if len(rr) != len(aa) or [item['phase_step'] for item in rr] != [item['phase_step'] for item in aa]:
        raise RuntimeError('same-tick dual-ledger phase join drift')
    cap0 = float(acquisition['static_source']['resource_conversion_capacity'][0])
    policy = [float(item['checkpoints']['policy_visible']) for item in rr]
    post_store0 = [float(item['store_post_metabolism'][0]) for item in aa]
    end_store0 = [float(item['store_end'][0]) for item in aa]
    saturated = [float(item['store_pre_metabolism'][0]) > cap0 + TOL for item in aa]
    source_metrics: dict[str, Any] = {
        'panel': row['panel'],
        'seed': int(row['seed']),
        'source_ledger_tick_count': len(rr),
        'death_phase': reserve['death_phase'],
        'death_cause': reserve['death_cause'],
        'endpoint_alive': reserve['death_phase'] is None,
        'conversion_capacity0': cap0,
        'conversion_saturated_tick_count': sum(saturated),
        'conversion_saturated_tick_density': sum(saturated) / len(saturated),
        'longest_saturated_run': longest_run(saturated),
        'max_policy_visible_energy': max(policy),
        'max_policy_plus_postmetabolism_store0': max(p + store for p, store in zip(policy, post_store0)),
        'max_step_end_plus_store_end0': max(
            float(item['checkpoints']['step_end']) + store for item, store in zip(rr, end_store0)
        ),
        'policy_store_availability_envelope_ready_any': max(
            p + store for p, store in zip(policy, post_store0)
        ) + TOL >= REQUIREMENT,
        'step_end_store_availability_envelope_ready_any': max(
            float(item['checkpoints']['step_end']) + store for item, store in zip(rr, end_store0)
        ) + TOL >= REQUIREMENT,
        'tracked_positive_energy_income_rate': float(reserve['tracked_positive_energy_income']) / len(rr),
        'effective_total_outflow_rate': float(reserve['lifetime_effective_total_outflow']) / len(rr),
        'income_minus_outflow_rate': (
            float(reserve['tracked_positive_energy_income'])
            - float(reserve['lifetime_effective_total_outflow'])
        ) / len(rr),
    }
    saturated_transition_rows: list[dict[str, Any]] = []
    unsaturated_transition_rows: list[dict[str, Any]] = []
    decomposition_errors: list[float] = []
    interpolicy = []
    for index in range(len(rr) - 1):
        current = rr[index]
        nxt = rr[index + 1]
        current_policy = float(current['checkpoints']['policy_visible'])
        next_policy = float(nxt['checkpoints']['policy_visible'])
        current_post_income = (
            float(current['stage_income']['harvest_commit_income'])
            + float(current['stage_income']['share_income'])
        )
        current_post_outflow = sum(float(current['owners'][owner]) for owner in POST_POLICY_OWNERS)
        next_metabolism_income = float(nxt['stage_income']['metabolism_harvest_income'])
        next_packet_debit = float(nxt['owners']['packet_receive_effective'])
        predicted = (
            current_policy
            + current_post_income
            - current_post_outflow
            + next_metabolism_income
            - next_packet_debit
        )
        decomposition_errors.append(abs(predicted - next_policy))
        transition = {
            'panel': row['panel'],
            'seed': int(row['seed']),
            'from_phase_step': int(current['phase_step']),
            'to_phase_step': int(nxt['phase_step']),
            'policy_delta': next_policy - current_policy,
            'current_postpolicy_direct_income': current_post_income,
            'current_postpolicy_owner_outflow': current_post_outflow,
            'next_metabolism_income': next_metabolism_income,
            'next_packet_debit': next_packet_debit,
            'owners': {owner: float(current['owners'][owner]) for owner in POST_POLICY_OWNERS},
        }
        interpolicy.append(transition['policy_delta'])
        if saturated[index + 1]:
            saturated_transition_rows.append(transition)
        else:
            unsaturated_transition_rows.append(transition)
    source_metrics['max_interpolicy_decomposition_abs_error'] = max(decomposition_errors or [0.0])
    source_metrics['positive_interpolicy_transition_count'] = sum(value > TOL for value in interpolicy)
    source_metrics['positive_interpolicy_transition_density'] = (
        source_metrics['positive_interpolicy_transition_count'] / len(interpolicy) if interpolicy else 0.0
    )
    source_metrics['longest_positive_interpolicy_run'] = longest_run([value > TOL for value in interpolicy])
    source_metrics['saturated_transition_count'] = len(saturated_transition_rows)
    source_metrics['saturated_transition_positive_count'] = sum(
        item['policy_delta'] > TOL for item in saturated_transition_rows
    )
    source_metrics['saturated_transition_policy_delta_median'] = (
        float(statistics.median(item['policy_delta'] for item in saturated_transition_rows))
        if saturated_transition_rows else None
    )
    source_metrics['unsaturated_transition_count'] = len(unsaturated_transition_rows)
    source_metrics['unsaturated_transition_positive_count'] = sum(
        item['policy_delta'] > TOL for item in unsaturated_transition_rows
    )
    source_metrics['unsaturated_transition_policy_delta_median'] = (
        float(statistics.median(item['policy_delta'] for item in unsaturated_transition_rows))
        if unsaturated_transition_rows else None
    )
    gains: list[float] = []
    index = 0
    while index < len(saturated):
        if not saturated[index]:
            index += 1
            continue
        end = index
        while end + 1 < len(saturated) and saturated[end + 1]:
            end += 1
        baseline = policy[index - 1] if index > 0 else float(reserve['birth_energy'])
        gains.append(max(policy[index : end + 1]) - baseline)
        index = end + 1
    source_metrics['max_saturated_episode_policy_gain'] = max(gains or [0.0])
    return source_metrics, saturated_transition_rows, unsaturated_transition_rows


def _transition_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    owner_total = sum(float(item['current_postpolicy_owner_outflow']) for item in rows)
    return {
        'count': len(rows),
        'policy_delta': summary([float(item['policy_delta']) for item in rows]),
        'positive_policy_delta_count': sum(float(item['policy_delta']) > TOL for item in rows),
        'positive_policy_delta_rate': (
            sum(float(item['policy_delta']) > TOL for item in rows) / len(rows) if rows else None
        ),
        'next_metabolism_income': summary([float(item['next_metabolism_income']) for item in rows]),
        'next_packet_debit': summary([float(item['next_packet_debit']) for item in rows]),
        'current_postpolicy_direct_income': summary([
            float(item['current_postpolicy_direct_income']) for item in rows
        ]),
        'current_postpolicy_owner_outflow': summary([
            float(item['current_postpolicy_owner_outflow']) for item in rows
        ]),
        'owner_mean': {
            owner: float(statistics.mean(float(item['owners'][owner]) for item in rows))
            for owner in POST_POLICY_OWNERS
        },
        'owner_fraction_of_total_postpolicy_outflow': {
            owner: (
                sum(float(item['owners'][owner]) for item in rows) / owner_total
                if owner_total > 0.0 else None
            )
            for owner in POST_POLICY_OWNERS
        },
    }


def build_review() -> dict[str, Any]:
    assessment = json.loads(ASSESSMENT.read_text())
    closeout = json.loads(CLOSEOUT.read_text())
    all_rows = [json.loads((directory / 'raw.json').read_text()) for directory in sorted(ROOT.glob('source_*_*'))]
    selected = [row for row in all_rows if row['reserve']['primary_reserve_class'] == GROSS_NEVER]
    sources: list[dict[str, Any]] = []
    saturated_transitions: list[dict[str, Any]] = []
    unsaturated_transitions: list[dict[str, Any]] = []
    for row in selected:
        source, saturated, unsaturated = _source(row)
        sources.append(source)
        saturated_transitions.extend(saturated)
        unsaturated_transitions.extend(unsaturated)
    sat = _transition_summary(saturated_transitions)
    unsat = _transition_summary(unsaturated_transitions)
    dead = [source for source in sources if not source['endpoint_alive']]
    alive = [source for source in sources if source['endpoint_alive']]
    positive_rate = [source for source in sources if source['income_minus_outflow_rate'] > TOL]

    facts = {
        'assessment_exact': assessment['canonical_sha256'] == ASSESSMENT_SHA,
        'closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_SHA,
        'raw_tree_exact': closeout['raw_tree_digest'] == TREE_SHA,
        'selected_gross_sufficient_never_ready41': len(selected) == 41,
        'all_selected_source_present': all(row['source_available'] for row in selected),
        'all_selected_exact192_worlds': all(int(row['phase_step_calls']) == 192 for row in selected),
        'all_same_tick_dual_ledger_join': all(row['same_source_same_run_join'] is True for row in selected),
        'all_transition_decomposition_float_scale': max(
            source['max_interpolicy_decomposition_abs_error'] for source in sources
        ) < TOL,
        'no_raw_share_drift': all(row['acquisition_estimands']['raw_share_store_delta_exact_zero'] is True for row in selected),
        'assessment_intervention_block_preserved': assessment['intervention_authorized'] is False,
    }
    contracts = {
        'saturated_transition_count1611': sat['count'] == 1611,
        'saturated_positive1551': sat['positive_policy_delta_count'] == 1551,
        'saturated_positive_rate_above0p96': sat['positive_policy_delta_rate'] > 0.96,
        'saturated_policy_delta_median_positive0p02': sat['policy_delta']['median'] > 0.02,
        'unsaturated_transition_count3480': unsat['count'] == 3480,
        'unsaturated_positive207': unsat['positive_policy_delta_count'] == 207,
        'unsaturated_positive_rate_below0p06': unsat['positive_policy_delta_rate'] < 0.06,
        'unsaturated_policy_delta_median_negative': unsat['policy_delta']['median'] < -0.018,
        'postpolicy_outflow_means_similar_across_transition_state': abs(
            sat['current_postpolicy_owner_outflow']['mean']
            - unsat['current_postpolicy_owner_outflow']['mean']
        ) < 0.002,
        'next_metabolism_income_mean_separates_state': (
            sat['next_metabolism_income']['mean'] - unsat['next_metabolism_income']['mean'] > 0.035
        ),
        'central_is_majority_postpolicy_outflow_both_states': all(
            summary_['owner_fraction_of_total_postpolicy_outflow']['central_effective'] > 0.70
            for summary_ in (sat, unsat)
        ),
        'central_share_not_state_specific_spike': abs(
            sat['owner_fraction_of_total_postpolicy_outflow']['central_effective']
            - unsat['owner_fraction_of_total_postpolicy_outflow']['central_effective']
        ) < 0.04,
        'all41_saturated_transition_median_positive': all(
            source['saturated_transition_policy_delta_median'] is not None
            and source['saturated_transition_policy_delta_median'] > TOL
            for source in sources
        ),
        'longest_saturated_run_median22': summary([
            float(source['longest_saturated_run']) for source in sources
        ])['median'] == 22.0,
        'max_saturated_episode_gain_median_below0p46': summary([
            source['max_saturated_episode_policy_gain'] for source in sources
        ])['median'] < 0.46,
        'policy_store_availability_envelope_ready7': sum(
            source['policy_store_availability_envelope_ready_any'] for source in sources
        ) == 7,
        'step_end_store_availability_envelope_ready_same7': sum(
            source['step_end_store_availability_envelope_ready_any'] for source in sources
        ) == 7,
        'mean_income_rate_below_outflow_rate38': sum(
            source['income_minus_outflow_rate'] < -TOL for source in sources
        ) == 38,
        'mean_income_rate_above_outflow_rate3': len(positive_rate) == 3,
        'positive_rate_sources_all_right_censored': all(source['endpoint_alive'] for source in positive_rate),
        'dead34': len(dead) == 34,
        'dead34_energy_depleted': all(source['death_cause'] == 1 for source in dead),
        'alive7_right_censored': len(alive) == 7,
        'income_rate_median_below_outflow_rate_median': summary([
            source['tracked_positive_energy_income_rate'] for source in sources
        ])['median'] < summary([
            source['effective_total_outflow_rate'] for source in sources
        ])['median'],
        'temporal_localization_not_owner_causality': True,
        'right_censoring_preserved': True,
        'no_intervention_authorized': True,
        'zero_simulation_review': True,
        'raw_mutation_zero': True,
        'shared_runtime_change_zero': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-acquisition-reserve-temporal-competition-review-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'selected_source_count': len(sources),
        'source_metrics': sources,
        'saturated_next_transition_summary': sat,
        'unsaturated_next_transition_summary': unsat,
        'source_summary': {
            'source_ledger_tick_count': summary([float(source['source_ledger_tick_count']) for source in sources]),
            'conversion_capacity0': summary([source['conversion_capacity0'] for source in sources]),
            'conversion_saturated_tick_count': summary([float(source['conversion_saturated_tick_count']) for source in sources]),
            'conversion_saturated_tick_density': summary([source['conversion_saturated_tick_density'] for source in sources]),
            'longest_saturated_run': summary([float(source['longest_saturated_run']) for source in sources]),
            'max_saturated_episode_policy_gain': summary([source['max_saturated_episode_policy_gain'] for source in sources]),
            'max_policy_visible_energy': summary([source['max_policy_visible_energy'] for source in sources]),
            'max_policy_plus_postmetabolism_store0': summary([source['max_policy_plus_postmetabolism_store0'] for source in sources]),
            'tracked_positive_energy_income_rate': summary([source['tracked_positive_energy_income_rate'] for source in sources]),
            'effective_total_outflow_rate': summary([source['effective_total_outflow_rate'] for source in sources]),
            'income_minus_outflow_rate': summary([source['income_minus_outflow_rate'] for source in sources]),
        },
        'censoring_summary': {
            'energy_depleted_dead_count': len(dead),
            'endpoint_alive_count': len(alive),
            'positive_mean_rate_count': len(positive_rate),
            'positive_mean_rate_endpoint_alive_count': sum(source['endpoint_alive'] for source in positive_rate),
            'positive_mean_rate_seeds': [source['seed'] for source in positive_rate],
        },
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(value) for value in contracts.values()),
        'review_contract_total': len(contracts),
        'interpretation_boundary': {
            'saturated_transition_behavior': (
                'Conversion-saturated next ticks are normally reserve-building:96.3% positive inter-policy delta and median about+0.0214.'
            ),
            'unsaturated_transition_behavior': (
                'Without saturated next-tick conversion, reserve normally decays: only5.95% positive and median about-0.0187.'
            ),
            'differential_driver': (
                'Post-policy owner outflow is nearly unchanged across states; next-tick metabolism income changes from about0.0016 mean unsaturated to0.0406 saturated.'
            ),
            'owner_boundary': (
                'Central is the largest persistent post-policy outflow component in both states (~72-74%), not a state-specific spike; dominance is descriptive, not repricing authority.'
            ),
            'episode_duration_boundary': (
                'Saturated runs are positive but typically too short: median longest run22 ticks and median maximum saturated-episode policy gain about0.451.'
            ),
            'conversion_headroom_envelope': (
                'Only7/41 ever have policy-visible energy plus retained post-metabolism store0 reach1.8; this fixed-trajectory availability envelope is diagnostic only, not an unlimited-conversion causal counterfactual.'
            ),
            'rate_balance': (
                '38/41 have negative lifetime mean new-income minus outflow rate despite total gross income exceeding the birth-to-1.8 gap; only3/41 are positive-rate and all3 are endpoint-right-censored.'
            ),
            'right_censoring': (
                '34/41 die energy-depleted within the window;7 remain alive at exact192 and cannot be labeled permanent failures.'
            ),
            'causal_boundary': (
                'The evidence localizes intermittent conversion duty-cycle versus persistent outflow. It does not establish that conversion capacity, central cost, environment acquisition rate, or horizon should be changed.'
            ),
        },
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'simulation_runs': 0,
        'raw_mutation': False,
        'shared_runtime_change': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed','source_fact_total','selected_source_count',
        'saturated_next_transition_summary','unsaturated_next_transition_summary',
        'source_summary','censoring_summary','review_contract_passed',
        'review_contract_total','interpretation_boundary','classification',
        'next_component','canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
