from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_acquisition_reserve_temporal_competition_review_v1.review import (
    CLASSIFICATION,
    NEXT,
    build_review,
)

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'review.json').read_text())


def test_review_rebuild_exact() -> None:
    assert frozen() == build_review()


def test_source_facts_and_contracts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 10
    assert result['review_contract_passed'] == result['review_contract_total'] == 30
    assert result['selected_source_count'] == 41


def test_saturated_vs_unsaturated_transition_sign() -> None:
    result = frozen()
    sat = result['saturated_next_transition_summary']
    unsat = result['unsaturated_next_transition_summary']
    assert sat['count'] == 1611 and sat['positive_policy_delta_count'] == 1551
    assert sat['positive_policy_delta_rate'] > 0.96
    assert sat['policy_delta']['median'] > 0.02
    assert unsat['count'] == 3480 and unsat['positive_policy_delta_count'] == 207
    assert unsat['positive_policy_delta_rate'] < 0.06
    assert unsat['policy_delta']['median'] < -0.018


def test_driver_is_metabolism_duty_cycle_not_outflow_spike() -> None:
    result = frozen()
    sat = result['saturated_next_transition_summary']
    unsat = result['unsaturated_next_transition_summary']
    assert abs(sat['current_postpolicy_owner_outflow']['mean'] - unsat['current_postpolicy_owner_outflow']['mean']) < 0.002
    assert sat['next_metabolism_income']['mean'] - unsat['next_metabolism_income']['mean'] > 0.035
    assert sat['owner_fraction_of_total_postpolicy_outflow']['central_effective'] > 0.70
    assert unsat['owner_fraction_of_total_postpolicy_outflow']['central_effective'] > 0.70


def test_episode_and_rate_balance_boundaries() -> None:
    result = frozen()
    source = result['source_summary']
    censor = result['censoring_summary']
    assert source['longest_saturated_run']['median'] == 22.0
    assert source['max_saturated_episode_policy_gain']['median'] < 0.46
    assert sum(row['policy_store_availability_envelope_ready_any'] for row in result['source_metrics']) == 7
    assert sum(row['income_minus_outflow_rate'] < -3e-6 for row in result['source_metrics']) == 38
    assert censor['positive_mean_rate_count'] == censor['positive_mean_rate_endpoint_alive_count'] == 3
    assert censor['energy_depleted_dead_count'] == 34 and censor['endpoint_alive_count'] == 7


def test_no_intervention_and_handoff() -> None:
    result = frozen()
    assert result['simulation_runs'] == 0
    assert result['raw_mutation'] is False
    assert result['intervention_authorized'] is False
    assert result['classification'] == CLASSIFICATION
    assert result['next_component'] == NEXT
