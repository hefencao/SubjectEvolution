import json
from pathlib import Path

from studies.knowledge_first_newborn_reserve_formation_temporal_decomposition_review_v1.review import (
    CLASS,
    NEXT,
    build_review,
)

HERE = Path(__file__).resolve().parent


def frozen():
    return json.loads((HERE / 'review.json').read_text())


def test_exact_rebuild():
    assert frozen() == build_review()


def test_source_and_review_contracts():
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 14
    assert result['review_contract_passed'] == result['review_contract_total'] == 29


def test_class_counts_and_two_stage_boundary():
    result = frozen()
    assert result['class_counts'] == {
        'GROSS_INCOME_INSUFFICIENT': 50,
        'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY': 12,
        'TRANSIENT_READY_NOT_POLICY_READY': 0,
        'POLICY_READY': 2,
    }
    td = result['temporal_decomposition']
    assert td['never_pre_gross_outflow_debt_ge_gap_count'] == 10
    assert td['ready_pre_gross_outflow_debt_ge_gap_count'] == 0


def test_sustained_net_accumulation_separates_never_and_ready():
    result = frozen()['group_summary']
    never = result['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']
    ready = result['POLICY_READY']
    assert never['pre_gross_net_rate_per_tick']['median'] < 0.0
    assert ready['pre_gross_net_rate_per_tick']['median'] > 0.0
    assert ready['pre_gross_positive_income_tick_density']['median'] > never['pre_gross_positive_income_tick_density']['median']
    ratio = ready['pre_gross_mean_positive_income_per_positive_tick']['median'] / never['pre_gross_mean_positive_income_per_positive_tick']['median']
    assert 0.8 < ratio < 1.25
    assert ready['first_positive_income_latency_ticks']['median'] > never['first_positive_income_latency_ticks']['median']
    assert never['max_contiguous_net_gain_to_gap_ratio']['median'] < 1.0
    assert ready['max_contiguous_net_gain_to_gap_ratio']['median'] > 1.0


def test_path_dependence_is_preserved_not_simplified_to_total_income():
    td = frozen()['temporal_decomposition']
    assert td['never_max_contiguous_net_gain_ge_gap_count'] == 1
    assert td['path_dependent_prior_debt_then_later_full_gap_net_window_count'] == 1
    assert td['path_dependent_prior_debt_then_later_full_gap_net_window_seeds'] == [65700142]


def test_owner_boundary_stays_descriptive():
    result = frozen()
    never = result['group_summary']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']
    assert never['pre_gross_owner_share']['central_effective']['median'] > 0.7
    assert result['interpretation_boundary']['operating_burden'].startswith('central_effective is the largest recorded')
    gross = result['group_summary']['GROSS_INCOME_INSUFFICIENT']
    ready = result['group_summary']['POLICY_READY']
    assert gross['lifetime_income_channel_any_count']['metabolism_harvest_income'] == 40
    assert ready['lifetime_income_channel_any_count']['metabolism_harvest_income'] == 2
    assert result['temporal_decomposition']['central_bundle_status'].startswith('PARK_DECOMPOSITION')
    assert not result['intervention_authorized']


def test_next_component():
    result = frozen()
    assert result['classification'] == CLASS
    assert result['next_component'] == NEXT
    assert result['fresh_scientific_runs'] == 0
    assert not result['shared_runtime_change']
