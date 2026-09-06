from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1_assessment.assessor import (
    CLASSIFICATION,
    NEXT,
    build_assessment,
)

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'assessment.json').read_text())


def test_assessment_rebuild_exact() -> None:
    assert frozen() == build_assessment()


def test_source_facts_and_contracts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 21
    assert result['assessment_contract_passed'] == result['assessment_contract_total'] == 34
    assert result['fresh_scientific_runs'] == 0
    assert result['raw_mutation'] is False


def test_primary_class_and_ready_boundary() -> None:
    all_panel = frozen()['panel_assessment']['ALL']
    classes = all_panel['primary_class_prevalence']
    assert [classes[name]['count'] for name in (
        'GROSS_INCOME_INSUFFICIENT','GROSS_SUFFICIENT_NEVER_TRANSIENT_READY',
        'TRANSIENT_READY_NOT_POLICY_READY','POLICY_READY',
    )] == [87,41,0,0]
    assert all_panel['gross_sufficient']['count'] == 41
    assert classes['POLICY_READY']['wilson95'][1] < 0.03


def test_natural_object_and_stage2_support() -> None:
    result = frozen()
    support = result['panel_assessment']['ALL']['acquisition_path_support']
    assert support['object_store0_positive_ingress']['count'] == 62
    assert support['raw_share_zero_invariant']['count'] == 128
    gross = result['class_stratified_descriptive']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']
    assert gross['count'] == 41 and gross['typed_na'] is False
    for field in ('harvest_store0_positive','conversion_saturated_any','store_backlog_positive','realized_resource_energy_positive'):
        assert gross['acquisition_path_support'][field]['count'] == 41
    assert gross['acquisition_path_support']['object_store0_positive_ingress']['count'] == 31
    assert gross['acquisition_path_support']['object_store0_negative_outflow']['count'] == 26


def test_empty_ready_classes_are_typed_na() -> None:
    strata = frozen()['class_stratified_descriptive']
    assert strata['TRANSIENT_READY_NOT_POLICY_READY']['typed_na'] is True
    assert strata['POLICY_READY']['typed_na'] is True


def test_key_descriptive_associations_preserve_causal_boundary() -> None:
    result = frozen()
    assoc = result['key_rank_association_descriptive']
    assert abs(assoc['resource_conversion_capacity0']['max_policy_visible_energy']) < 0.1
    assert assoc['realized_resource_energy_total']['tracked_positive_energy_income'] > 0.9
    assert assoc['realized_resource_energy_total']['lifetime_effective_total_outflow'] > 0.9
    assert 0.35 < assoc['realized_resource_energy_total']['max_policy_visible_energy'] < 0.65
    gross = result['class_stratified_descriptive']['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['rank_association_descriptive']
    assert gross['realized_resource_energy_total']['tracked_positive_energy_income'] > 0.9
    assert gross['realized_resource_energy_total']['lifetime_effective_total_outflow'] > 0.9
    assert 0.25 < gross['realized_resource_energy_total']['max_policy_visible_energy'] < 0.55
    assert abs(gross['resource_conversion_capacity0']['max_policy_visible_energy']) < 0.25
    assert result['intervention_authorized'] is False
    assert result['knowledge_utility_qualified'] is False
    assert result['selection_qualified'] is False
    assert result['V7_authorized'] is False


def test_handoff_is_temporal_competition_review() -> None:
    result = frozen()
    assert result['classification'] == CLASSIFICATION
    assert result['next_component'] == NEXT
