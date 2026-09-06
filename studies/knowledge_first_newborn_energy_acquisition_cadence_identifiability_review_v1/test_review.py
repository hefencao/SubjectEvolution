import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_acquisition_cadence_identifiability_review_v1.review import CLASS, NEXT, build_review

HERE = Path(__file__).resolve().parent


def frozen():
    return json.loads((HERE / 'review.json').read_text())


def test_exact_rebuild():
    assert frozen() == build_review()


def test_source_and_contracts():
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 22
    assert result['review_contract_passed'] == result['review_contract_total'] == 20


def test_current_f1_delayed_conversion_boundary():
    path = frozen()['production_path']
    assert path['theoretical_channel0_conversion_capacity_range'] == [0.02, 0.06]
    assert path['theoretical_channel0_store_capacity_range'] == [0.6, 1.7999999999999998]
    assert path['store_decay_per_tick'] == 0.002


def test_fresh656_rules_out_harvest_absence_as_general_explanation():
    support = frozen()['fresh656_support']
    assert support['harvest_attempt_any_count'] == 64
    assert support['harvest_success_any_count'] == 64
    assert support['harvest_attempt_total'] == support['harvest_success_total'] == 751
    assert support['realized_without_source_harvest_channel0_count'] == 4
    assert support['harvest_channel0_realized_energy_pearson'] > 0.96


def test_fresh65700_decomposition_is_not_recoverable():
    obs = frozen()['frozen_observability']
    assert obs['fresh65700']['has_per_tick_realized_energy_cadence']
    assert not obs['fresh65700']['has_source_harvest_action_resolution']
    assert not obs['fresh65700']['has_source_conversion_capacity']
    assert not obs['fresh65700']['same_source_ingress_conversion_join_possible']


def test_next_is_development_observer_only():
    result = frozen()
    assert result['classification'] == CLASS
    assert result['next_component'] == NEXT
    assert result['minimal_observer']['scope'].startswith('study-local observer only')
    assert not result['new_fresh_authorized']
    assert not result['intervention_authorized']
    assert result['fresh_scientific_runs'] == 0
    assert not result['shared_runtime_change']
