from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RAW_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1_raw_closeout/closeout.json')
ASSESSMENT = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1_assessment/assessment.json')
INFO_REVIEW = Path('studies/knowledge_first_newborn_reserve_vs_post_energy_information_value_review_v1/review.json')

CLOSEOUT_CANONICAL = '57e40031b3e25def997e4c52e86752d516b54c9632b5f3d5e2344448525616d9'
ASSESSMENT_CANONICAL = 'dedd5fabee315d8c1db15090041f9793f7e67a0db1b4d7e4f90f39d5a5101126'
INFO_REVIEW_CANONICAL = 'f4742e15c7b0564248d1462c82d6853175a564ec83c4796052363fa9615f79dc'
REQUIREMENT = 1.8
TOL = 4.0e-6

CLASSES = (
    'GROSS_INCOME_INSUFFICIENT',
    'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY',
    'TRANSIENT_READY_NOT_POLICY_READY',
    'POLICY_READY',
)
OWNER_KEYS = (
    'metabolism_effective_outflow',
    'packet_receive_effective',
    'object_interaction_effective',
    'custody_transition_effective',
    'contained_maintenance_effective',
    'share_effective_outflow',
    'signal_effective',
    'central_effective',
    'physiology_effective',
    'association_effective',
)
INCOME_CHANNELS = (
    'metabolism_harvest_income',
    'harvest_commit_income',
    'share_income',
)

CLASS = 'FRESH65700_RESERVE_FORMATION_TWO_STAGE_ACQUISITION_AND_SUSTAINED_NET_ACCUMULATION_GAP_ENERGY_ACQUISITION_CADENCE_REVIEW_NEXT'
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_IDENTIFIABILITY_SOURCE_FIRST'


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def _quantile(values: list[float], q: float) -> float:
    if not values:
        raise ValueError('quantile requires values')
    ordered = sorted(float(v) for v in values)
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return ordered[lo]
    frac = pos - lo
    return ordered[lo] * (1.0 - frac) + ordered[hi] * frac


def summary(values: list[float]) -> dict[str, float | int]:
    vals = [float(v) for v in values]
    if not vals:
        return {'count': 0}
    return {
        'count': len(vals),
        'min': float(min(vals)),
        'q1': _quantile(vals, 0.25),
        'median': float(statistics.median(vals)),
        'q3': _quantile(vals, 0.75),
        'max': float(max(vals)),
        'mean': float(statistics.mean(vals)),
    }


def _tick_income(record: dict[str, Any]) -> float:
    return float(record['delta_harvest_income']) + float(record['delta_share_income'])


def _max_contiguous_gain(values: list[float]) -> tuple[float, int, int, int]:
    best = 0.0
    best_start = 0
    best_end = -1
    current = 0.0
    current_start = 0
    for index, value in enumerate(values):
        current += float(value)
        if current > best:
            best = current
            best_start = current_start
            best_end = index
        if current < 0.0:
            current = 0.0
            current_start = index + 1
    length = 0 if best_end < best_start else best_end - best_start + 1
    return float(best), int(length), int(best_start), int(best_end)


def _rolling_max(values: list[float], window: int) -> float | None:
    if len(values) < window:
        return None
    running = sum(values[:window])
    best = running
    for index in range(window, len(values)):
        running += values[index] - values[index - window]
        best = max(best, running)
    return float(best)


def _load_rows() -> list[dict[str, Any]]:
    paths = sorted(RAW_ROOT.glob('source_*_*/raw.json'))
    return [json.loads(path.read_text()) for path in paths]


def derive_source(raw: dict[str, Any]) -> dict[str, Any]:
    records = raw['records']
    birth = float(raw['birth_energy'])
    gap = float(raw['birth_to_requirement_gap'])
    total_income = float(raw['tracked_positive_energy_income'])
    total_outflow = float(raw['lifetime_effective_total_outflow'])
    tick_income = [_tick_income(record) for record in records]
    tick_outflow = [float(record['effective_total_outflow']) for record in records]
    tick_net = [income - outflow for income, outflow in zip(tick_income, tick_outflow, strict=True)]

    first_income_index = next((i for i, value in enumerate(tick_income) if value > TOL), None)
    gross_index = None
    cumulative_income = 0.0
    cumulative_outflow = 0.0
    cumulative_owner = {key: 0.0 for key in OWNER_KEYS}
    cumulative_income_channel = {key: 0.0 for key in INCOME_CHANNELS}
    gross_prefix: dict[str, Any] | None = None
    for index, record in enumerate(records):
        cumulative_income += tick_income[index]
        cumulative_outflow += tick_outflow[index]
        for key in OWNER_KEYS:
            cumulative_owner[key] += float(record['owners'][key])
        for key in INCOME_CHANNELS:
            cumulative_income_channel[key] += float(record['stage_income'][key])
        if gross_index is None and birth + cumulative_income + TOL >= REQUIREMENT:
            gross_index = index
            max_stage_this_tick = max(float(value) for value in record['checkpoints'].values())
            prefix_income_values = tick_income[: index + 1]
            prefix_positive = [value for value in prefix_income_values if value > TOL]
            gross_prefix = {
                'phase_step': int(record['phase_step']),
                'latency_ticks_from_birth': int(record['phase_step']) - int(raw['source_phase']),
                'prefix_record_count': index + 1,
                'cumulative_income': float(cumulative_income),
                'cumulative_outflow': float(cumulative_outflow),
                'outflow_to_gap_ratio': float(cumulative_outflow / gap),
                'net_budget_birth_plus_income_minus_outflow': float(birth + cumulative_income - cumulative_outflow),
                'policy_visible_energy': float(record['checkpoints']['policy_visible']),
                'max_stage_energy_this_tick': float(max_stage_this_tick),
                'step_end_energy': float(record['checkpoints']['step_end']),
                'pre_gross_income_rate_per_tick': float(cumulative_income / (index + 1)),
                'pre_gross_outflow_rate_per_tick': float(cumulative_outflow / (index + 1)),
                'pre_gross_net_rate_per_tick': float((cumulative_income - cumulative_outflow) / (index + 1)),
                'positive_income_tick_count': len(prefix_positive),
                'positive_income_tick_density': float(len(prefix_positive) / (index + 1)),
                'mean_positive_income_per_positive_tick': (
                    float(statistics.mean(prefix_positive)) if prefix_positive else None
                ),
                'median_positive_income_per_positive_tick': (
                    float(statistics.median(prefix_positive)) if prefix_positive else None
                ),
                'owner_totals': {key: float(cumulative_owner[key]) for key in OWNER_KEYS},
                'owner_shares_of_outflow': {
                    key: float(cumulative_owner[key] / cumulative_outflow) if cumulative_outflow > 0 else 0.0
                    for key in OWNER_KEYS
                },
                'income_channel_totals': {
                    key: float(cumulative_income_channel[key]) for key in INCOME_CHANNELS
                },
            }

    max_net, max_net_length, max_net_start, max_net_end = _max_contiguous_gain(tick_net)
    positive_indices = [index for index, value in enumerate(tick_income) if value > TOL]
    spacings = [
        int(records[right]['phase_step']) - int(records[left]['phase_step'])
        for left, right in zip(positive_indices, positive_indices[1:])
    ]
    actual_peak = float(raw['max_any_stage_energy'])
    gross_post_fraction = None
    if gross_index is not None and total_income > TOL:
        prefix_income = sum(tick_income[: gross_index + 1])
        gross_post_fraction = max(float(total_income - prefix_income), 0.0) / total_income

    result = {
        'panel': raw['panel'],
        'seed': int(raw['seed']),
        'source_entity_id': int(raw['source_entity_id']),
        'primary_reserve_class': raw['primary_reserve_class'],
        'source_phase': int(raw['source_phase']),
        'source_ledger_tick_count': int(raw['source_ledger_tick_count']),
        'birth_energy': birth,
        'birth_to_requirement_gap': gap,
        'lifetime_income': total_income,
        'lifetime_outflow': total_outflow,
        'lifetime_income_to_gap_ratio': float(total_income / gap),
        'lifetime_outflow_to_gap_ratio': float(total_outflow / gap),
        'positive_income_tick_count': len(positive_indices),
        'positive_income_tick_density': float(len(positive_indices) / len(records)),
        'first_positive_income_phase': (
            int(records[first_income_index]['phase_step']) if first_income_index is not None else None
        ),
        'first_positive_income_latency_ticks': (
            int(records[first_income_index]['phase_step']) - int(raw['source_phase'])
            if first_income_index is not None else None
        ),
        'positive_income_spacing_ticks': {
            'count': len(spacings),
            'median': float(statistics.median(spacings)) if spacings else None,
            'mean': float(statistics.mean(spacings)) if spacings else None,
            'max': int(max(spacings)) if spacings else None,
        },
        'max_single_tick_income': float(max(tick_income)),
        'max_single_tick_income_to_gap_ratio': float(max(tick_income) / gap),
        'actual_max_stage_energy': actual_peak,
        'actual_peak_gain_from_birth': float(actual_peak - birth),
        'actual_peak_gain_to_gap_ratio': float((actual_peak - birth) / gap),
        'gross_crossing': gross_prefix,
        'post_gross_income_fraction': gross_post_fraction,
        'max_contiguous_net_gain': max_net,
        'max_contiguous_net_gain_to_gap_ratio': float(max_net / gap),
        'max_contiguous_net_gain_length': max_net_length,
        'max_contiguous_net_gain_start_phase': (
            int(records[max_net_start]['phase_step']) if max_net_length else None
        ),
        'max_contiguous_net_gain_end_phase': (
            int(records[max_net_end]['phase_step']) if max_net_length else None
        ),
        'rolling_max_net_gain': {
            str(window): _rolling_max(tick_net, window) for window in (4, 8, 16, 32)
        },
        'rolling_max_net_gain_to_gap_ratio': {
            str(window): (
                float(value / gap) if value is not None else None
            )
            for window in (4, 8, 16, 32)
            for value in [_rolling_max(tick_net, window)]
        },
        'rolling_max_income': {
            str(window): _rolling_max(tick_income, window) for window in (4, 8, 16, 32)
        },
        'lifetime_income_channels': {
            key: float(sum(float(record['stage_income'][key]) for record in records))
            for key in INCOME_CHANNELS
        },
        'lifetime_income_channel_positive_tick_count': {
            key: sum(float(record['stage_income'][key]) > TOL for record in records)
            for key in INCOME_CHANNELS
        },
        'lifetime_income_channel_positive_tick_density': {
            key: float(sum(float(record['stage_income'][key]) > TOL for record in records) / len(records))
            for key in INCOME_CHANNELS
        },
        'death_phase': raw['death_phase'],
        'death_cause': raw['death_cause'],
    }
    return result


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not rows:
        return {'count': 0}
    out: dict[str, Any] = {
        'count': len(rows),
        'lifetime_income_to_gap_ratio': summary([r['lifetime_income_to_gap_ratio'] for r in rows]),
        'lifetime_outflow_to_gap_ratio': summary([r['lifetime_outflow_to_gap_ratio'] for r in rows]),
        'positive_income_tick_density': summary([r['positive_income_tick_density'] for r in rows]),
        'max_single_tick_income_to_gap_ratio': summary([r['max_single_tick_income_to_gap_ratio'] for r in rows]),
        'actual_peak_gain_to_gap_ratio': summary([r['actual_peak_gain_to_gap_ratio'] for r in rows]),
        'max_contiguous_net_gain_to_gap_ratio': summary([r['max_contiguous_net_gain_to_gap_ratio'] for r in rows]),
        'max_contiguous_net_gain_length': summary([r['max_contiguous_net_gain_length'] for r in rows]),
        'rolling_max_net_gain_to_gap_ratio': {
            str(window): summary([
                r['rolling_max_net_gain_to_gap_ratio'][str(window)]
                for r in rows
                if r['rolling_max_net_gain_to_gap_ratio'][str(window)] is not None
            ])
            for window in (4, 8, 16, 32)
        },
        'lifetime_income_channels': {
            key: summary([r['lifetime_income_channels'][key] for r in rows]) for key in INCOME_CHANNELS
        },
        'lifetime_income_channel_any_count': {
            key: sum(r['lifetime_income_channels'][key] > TOL for r in rows) for key in INCOME_CHANNELS
        },
        'lifetime_income_channel_positive_tick_density': {
            key: summary([r['lifetime_income_channel_positive_tick_density'][key] for r in rows])
            for key in INCOME_CHANNELS
        },
    }
    first_income = [r['first_positive_income_latency_ticks'] for r in rows if r['first_positive_income_latency_ticks'] is not None]
    out['first_positive_income_latency_ticks'] = summary(first_income)
    gross = [r for r in rows if r['gross_crossing'] is not None]
    out['gross_crossing_count'] = len(gross)
    if gross:
        out['gross_crossing_latency_ticks'] = summary([r['gross_crossing']['latency_ticks_from_birth'] for r in gross])
        out['pre_gross_income_rate_per_tick'] = summary([r['gross_crossing']['pre_gross_income_rate_per_tick'] for r in gross])
        out['pre_gross_outflow_rate_per_tick'] = summary([r['gross_crossing']['pre_gross_outflow_rate_per_tick'] for r in gross])
        out['pre_gross_net_rate_per_tick'] = summary([r['gross_crossing']['pre_gross_net_rate_per_tick'] for r in gross])
        out['pre_gross_positive_income_tick_density'] = summary([r['gross_crossing']['positive_income_tick_density'] for r in gross])
        out['pre_gross_mean_positive_income_per_positive_tick'] = summary([
            r['gross_crossing']['mean_positive_income_per_positive_tick'] for r in gross
            if r['gross_crossing']['mean_positive_income_per_positive_tick'] is not None
        ])
        out['pre_gross_median_positive_income_per_positive_tick'] = summary([
            r['gross_crossing']['median_positive_income_per_positive_tick'] for r in gross
            if r['gross_crossing']['median_positive_income_per_positive_tick'] is not None
        ])
        out['pre_gross_outflow_to_gap_ratio'] = summary([r['gross_crossing']['outflow_to_gap_ratio'] for r in gross])
        out['reserve_at_gross_crossing_step_end'] = summary([r['gross_crossing']['step_end_energy'] for r in gross])
        out['reserve_at_gross_crossing_max_stage'] = summary([r['gross_crossing']['max_stage_energy_this_tick'] for r in gross])
        out['post_gross_income_fraction'] = summary([r['post_gross_income_fraction'] for r in gross if r['post_gross_income_fraction'] is not None])
        out['pre_gross_owner_total'] = {
            key: summary([r['gross_crossing']['owner_totals'][key] for r in gross]) for key in OWNER_KEYS
        }
        out['pre_gross_owner_share'] = {
            key: summary([r['gross_crossing']['owner_shares_of_outflow'][key] for r in gross]) for key in OWNER_KEYS
        }
        out['pre_gross_income_channels'] = {
            key: summary([r['gross_crossing']['income_channel_totals'][key] for r in gross]) for key in INCOME_CHANNELS
        }
    return out


def build_review() -> dict[str, Any]:
    closeout = json.loads(CLOSEOUT.read_text())
    assessment = json.loads(ASSESSMENT.read_text())
    info = json.loads(INFO_REVIEW.read_text())
    raw_rows = _load_rows()
    derived = [derive_source(raw) for raw in raw_rows]
    class_counts = {name: sum(r['primary_reserve_class'] == name for r in derived) for name in CLASSES}
    groups = {name: [r for r in derived if r['primary_reserve_class'] == name] for name in CLASSES}
    never = groups['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']
    ready = groups['POLICY_READY']
    gross_sufficient = never + groups['TRANSIENT_READY_NOT_POLICY_READY'] + ready

    source_facts = {
        'raw_closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_CANONICAL,
        'assessment_exact': assessment['canonical_sha256'] == ASSESSMENT_CANONICAL,
        'information_value_review_exact': info['canonical_sha256'] == INFO_REVIEW_CANONICAL,
        'raw_count_64': len(raw_rows) == 64,
        'all_source_present': all(bool(raw['source_available']) for raw in raw_rows),
        'all_exact192': all(int(raw['phase_step_calls']) == 192 for raw in raw_rows),
        'ledger_records_match_declared_count': all(len(raw['records']) == int(raw['source_ledger_tick_count']) for raw in raw_rows),
        'tick_income_nonnegative': all(_tick_income(record) >= -TOL for raw in raw_rows for record in raw['records']),
        'class_counts_exact_50_12_0_2': class_counts == {
            'GROSS_INCOME_INSUFFICIENT': 50,
            'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY': 12,
            'TRANSIENT_READY_NOT_POLICY_READY': 0,
            'POLICY_READY': 2,
        },
        'all_gross_sufficient_have_theoretical_crossing': all(r['gross_crossing'] is not None for r in gross_sufficient),
        'all_gross_insufficient_have_no_theoretical_crossing': all(r['gross_crossing'] is None for r in groups['GROSS_INCOME_INSUFFICIENT']),
        'gross_sufficient_count_14': len(gross_sufficient) == 14,
        'pre_gross_refined_owner_residual_float_scale': all(
            abs(float(record['unattributed_effective_outflow'])) < TOL
            for raw in raw_rows
            if raw['primary_reserve_class'] in {'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY', 'POLICY_READY'}
            for record in raw['records']
            if int(record['phase_step']) <= int(derive_source(raw)['gross_crossing']['phase_step'])
        ),
        'fresh65700_permanently_consumed': bool(closeout['classification'].startswith('FRESH65700_TIME_PROFILE_RAW_COMPLETE_SINGLE_USE_CONSUMED')),
    }

    group_summary = {name: _group_summary(rows) for name, rows in groups.items()}
    never_debt_ge_gap = [r for r in never if r['gross_crossing']['outflow_to_gap_ratio'] >= 1.0]
    ready_debt_ge_gap = [r for r in ready if r['gross_crossing']['outflow_to_gap_ratio'] >= 1.0]
    never_contiguous_ge_gap = [r for r in never if r['max_contiguous_net_gain_to_gap_ratio'] >= 1.0]
    ready_contiguous_ge_gap = [r for r in ready if r['max_contiguous_net_gain_to_gap_ratio'] >= 1.0]
    never_path_dependent = [
        r for r in never
        if r['gross_crossing']['outflow_to_gap_ratio'] >= 1.0
        and r['max_contiguous_net_gain_to_gap_ratio'] >= 1.0
        and r['actual_peak_gain_to_gap_ratio'] < 1.0
    ]
    never_low_debt_low_window = [
        r for r in never
        if r['gross_crossing']['outflow_to_gap_ratio'] < 1.0
        and r['max_contiguous_net_gain_to_gap_ratio'] < 1.0
    ]

    temporal_decomposition = {
        'gross_income_insufficient_support': len(groups['GROSS_INCOME_INSUFFICIENT']),
        'gross_sufficient_never_transient_support': len(never),
        'policy_ready_support': len(ready),
        'never_pre_gross_outflow_debt_ge_gap_count': len(never_debt_ge_gap),
        'never_pre_gross_outflow_debt_ge_gap_seeds': [r['seed'] for r in never_debt_ge_gap],
        'ready_pre_gross_outflow_debt_ge_gap_count': len(ready_debt_ge_gap),
        'never_max_contiguous_net_gain_ge_gap_count': len(never_contiguous_ge_gap),
        'never_max_contiguous_net_gain_ge_gap_seeds': [r['seed'] for r in never_contiguous_ge_gap],
        'ready_max_contiguous_net_gain_ge_gap_count': len(ready_contiguous_ge_gap),
        'path_dependent_prior_debt_then_later_full_gap_net_window_count': len(never_path_dependent),
        'path_dependent_prior_debt_then_later_full_gap_net_window_seeds': [r['seed'] for r in never_path_dependent],
        'low_pre_gross_debt_but_no_full_gap_net_window_count': len(never_low_debt_low_window),
        'low_pre_gross_debt_but_no_full_gap_net_window_seeds': [r['seed'] for r in never_low_debt_low_window],
        'dominant_population_level_stage': 'gross income acquisition insufficient in 50/64 sources',
        'gross_sufficient_failure_stage': 'income arrives over time while ongoing operating outflow prevents a sustained positive net-accumulation window in 12/14 gross-sufficient sources',
        'single_burst_hypothesis': 'DISFAVORED_DESCRIPTIVE_BOTH_GROUPS_MAX_SINGLE_TICK_INCOME_SIMILAR_SCALE',
        'transient_loss_hypothesis': 'NO_OBSERVED_SUPPORT_0_OF64_FROM_V0707',
        'energy_acquisition_cadence_signal': 'metabolism-harvest income frequency separates gross-insufficient, never-transient and ready groups more strongly than single-tick income size',
        'central_bundle_status': 'PARK_DECOMPOSITION_UNTIL_ENERGY_ACQUISITION_CADENCE_IDENTIFIABILITY_REVIEW',
        'cost_intervention_authority': 'NOT_AUTHORIZED_DESCRIPTIVE_TIMING_ONLY',
    }

    never_summary = group_summary['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']
    ready_summary = group_summary['POLICY_READY']
    gross_insufficient_summary = group_summary['GROSS_INCOME_INSUFFICIENT']
    contracts = {
        'zero_simulation': True,
        'raw_mutation_zero': True,
        'no_new_fresh': True,
        'gross_insufficient_is_majority_stage': temporal_decomposition['gross_income_insufficient_support'] == 50,
        'never_pre_gross_net_rate_median_negative': never_summary['pre_gross_net_rate_per_tick']['median'] < 0.0,
        'ready_pre_gross_net_rate_median_positive': ready_summary['pre_gross_net_rate_per_tick']['median'] > 0.0,
        'never_pre_gross_outflow_gap_median_above_one': never_summary['pre_gross_outflow_to_gap_ratio']['median'] > 1.0,
        'ready_pre_gross_outflow_gap_median_below_one': ready_summary['pre_gross_outflow_to_gap_ratio']['median'] < 1.0,
        'ready_pre_gross_positive_income_density_higher': (
            ready_summary['pre_gross_positive_income_tick_density']['median']
            > never_summary['pre_gross_positive_income_tick_density']['median']
        ),
        'positive_tick_mean_amount_same_scale': (
            0.8 < (
                ready_summary['pre_gross_mean_positive_income_per_positive_tick']['median']
                / never_summary['pre_gross_mean_positive_income_per_positive_tick']['median']
            ) < 1.25
        ),
        'first_income_not_earlier_in_ready': (
            ready_summary['first_positive_income_latency_ticks']['median']
            > never_summary['first_positive_income_latency_ticks']['median']
        ),
        'max_single_tick_income_scale_nearly_equal': abs(
            ready_summary['max_single_tick_income_to_gap_ratio']['median']
            - never_summary['max_single_tick_income_to_gap_ratio']['median']
        ) < 0.01,
        'never_pre_gross_debt_ge_gap_10_of12': len(never_debt_ge_gap) == 10,
        'ready_pre_gross_debt_ge_gap_zero_of2': len(ready_debt_ge_gap) == 0,
        'never_full_gap_contiguous_net_window_one_of12': len(never_contiguous_ge_gap) == 1,
        'ready_full_gap_contiguous_net_window_two_of2': len(ready_contiguous_ge_gap) == 2,
        'gross_insufficient_income_gap_median_below_0p1': gross_insufficient_summary['lifetime_income_to_gap_ratio']['median'] < 0.1,
        'never_positive_income_density_median_above_gross_insufficient': (
            never_summary['positive_income_tick_density']['median']
            > gross_insufficient_summary['positive_income_tick_density']['median']
        ),
        'central_pre_gross_owner_share_is_descriptive_majority_never': never_summary['pre_gross_owner_share']['central_effective']['median'] > 0.7,
        'central_pre_gross_owner_share_is_descriptive_majority_ready': ready_summary['pre_gross_owner_share']['central_effective']['median'] > 0.6,
        'gross_insufficient_metabolism_income_any_40_of50': gross_insufficient_summary['lifetime_income_channel_any_count']['metabolism_harvest_income'] == 40,
        'never_metabolism_income_any_12_of12': never_summary['lifetime_income_channel_any_count']['metabolism_harvest_income'] == 12,
        'ready_metabolism_income_any_2_of2': ready_summary['lifetime_income_channel_any_count']['metabolism_harvest_income'] == 2,
        'metabolism_income_tick_density_orders_groups': (
            gross_insufficient_summary['lifetime_income_channel_positive_tick_density']['metabolism_harvest_income']['median']
            < never_summary['lifetime_income_channel_positive_tick_density']['metabolism_harvest_income']['median']
            < ready_summary['lifetime_income_channel_positive_tick_density']['metabolism_harvest_income']['median']
        ),
        'harvest_commit_income_zero_all_groups': all(
            group_summary[name]['lifetime_income_channel_any_count']['harvest_commit_income'] == 0
            for name in ('GROSS_INCOME_INSUFFICIENT', 'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY', 'POLICY_READY')
        ),
        'packet_pre_gross_owner_nonzero_sparse_never': sum(
            r['gross_crossing']['owner_totals']['packet_receive_effective'] > TOL for r in never
        ) <= 1,
        'parameter_intervention_not_authorized': True,
        'central_subowner_causality_not_claimed': True,
        'rare_post_energy_remains_parked': True,
    }

    result = {
        'schema': 'se-first-newborn-reserve-formation-temporal-decomposition-review-v1',
        'source_facts': source_facts,
        'source_fact_passed': sum(source_facts.values()),
        'source_fact_total': len(source_facts),
        'class_counts': class_counts,
        'group_summary': group_summary,
        'temporal_decomposition': temporal_decomposition,
        'source_rows': derived,
        'review_contracts': contracts,
        'review_contract_passed': sum(contracts.values()),
        'review_contract_total': len(contracts),
        'interpretation_boundary': {
            'two_stage_bottleneck': '50/64 fail gross acquisition first; among14 gross-sufficient,12 fail sustained net reserve formation and2 become policy-ready',
            'operating_burden': 'central_effective is the largest recorded pre-gross owner share in both never and ready groups, so its size alone does not separate outcome groups; it remains a coarse descriptive aggregate and its subowner decomposition is parked behind acquisition-cadence identifiability',
            'income_pattern': 'policy-ready sources do not get their first positive income earlier and do not have materially larger positive-tick or max-single-tick income; they have denser positive-income ticks and higher pre-gross income rate, favoring cadence/sustained accumulation over first-hit timing or one-burst size',
            'income_stage_localization': 'metabolism_harvest_income is the recurring energy-entry channel and its positive-tick density orders gross-insufficient < never-transient < policy-ready; harvest_commit_income is zero in all64 source lifetimes, while SHARE is secondary',
            'path_dependence': 'one never-ready source later has a contiguous net-positive interval larger than the full birth-to-threshold gap but still never reaches threshold because reserve was already depleted before that interval',
            'intervention': 'No cost, environment, packet, readback or reproduction tuning is authorized from this descriptive decomposition.',
        },
        'classification': CLASS,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canonical_sha256(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    concise = {
        'source_fact_passed': result['source_fact_passed'],
        'source_fact_total': result['source_fact_total'],
        'class_counts': result['class_counts'],
        'temporal_decomposition': result['temporal_decomposition'],
        'decisive_group_medians': {
            'gross_insufficient_income_to_gap': result['group_summary']['GROSS_INCOME_INSUFFICIENT']['lifetime_income_to_gap_ratio'],
            'never_pre_gross_net_rate': result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['pre_gross_net_rate_per_tick'],
            'never_pre_gross_positive_income_density': result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['pre_gross_positive_income_tick_density'],
            'ready_pre_gross_positive_income_density': result['group_summary']['POLICY_READY']['pre_gross_positive_income_tick_density'],
            'never_pre_gross_mean_positive_tick_income': result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['pre_gross_mean_positive_income_per_positive_tick'],
            'ready_pre_gross_mean_positive_tick_income': result['group_summary']['POLICY_READY']['pre_gross_mean_positive_income_per_positive_tick'],
            'ready_pre_gross_net_rate': result['group_summary']['POLICY_READY']['pre_gross_net_rate_per_tick'],
            'never_pre_gross_outflow_to_gap': result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['pre_gross_outflow_to_gap_ratio'],
            'ready_pre_gross_outflow_to_gap': result['group_summary']['POLICY_READY']['pre_gross_outflow_to_gap_ratio'],
            'never_max_contiguous_net_to_gap': result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['max_contiguous_net_gain_to_gap_ratio'],
            'ready_max_contiguous_net_to_gap': result['group_summary']['POLICY_READY']['max_contiguous_net_gain_to_gap_ratio'],
            'never_central_pre_gross_share': result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['pre_gross_owner_share']['central_effective'],
            'ready_central_pre_gross_share': result['group_summary']['POLICY_READY']['pre_gross_owner_share']['central_effective'],
            'gross_insufficient_metabolism_income_tick_density': result['group_summary']['GROSS_INCOME_INSUFFICIENT']['lifetime_income_channel_positive_tick_density']['metabolism_harvest_income'],
            'never_metabolism_income_tick_density': result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['lifetime_income_channel_positive_tick_density']['metabolism_harvest_income'],
            'ready_metabolism_income_tick_density': result['group_summary']['POLICY_READY']['lifetime_income_channel_positive_tick_density']['metabolism_harvest_income'],
        },
        'review_contract_passed': result['review_contract_passed'],
        'review_contract_total': result['review_contract_total'],
        'classification': result['classification'],
        'next_component': result['next_component'],
        'canonical_sha256': result['canonical_sha256'],
    }
    print(json.dumps(concise, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
