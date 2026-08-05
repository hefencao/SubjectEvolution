from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
    ThoughtEventT23Parameters,
)
from se.experiments.subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    OBSERVATION_TICKS,
)


def test_t23_freezes_both_source_panels_and_runtime_contract() -> None:
    p = ThoughtEventT23Parameters()
    p.validate()
    assert p.seeds == T21_PANEL + T22_PANEL
    assert p.branch_ticks == 480
    assert p.observation_ticks == OBSERVATION_TICKS
    assert p.health_checkpoints == HEALTH_CHECKPOINTS
    assert p.energy_per_cost_unit == 0.0000078125


def test_t23_definition_pre_registers_exposure_denominators_without_selection_claim() -> None:
    value = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t23_exposure_normalized_hazards_v1/study.json'
    ).read_text())['authorization']
    assert value['entity_ticks_recorded'] is True
    assert value['eligible_reproduction_entity_ticks_recorded'] is True
    assert value['reproduction_intents_recorded'] is True
    assert value['resource_qualified_intents_recorded'] is True
    assert value['raw_classes_must_reproduce_t21_t22_registry'] is True
    assert value['hazard_normalization_may_change_classification'] is True
    assert value['natural_selection_claim'] is False
    assert value['cognitive_value_claim'] is False


def test_t23_formal_fixture_freezes_exposure_confounded_survival_class() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t23_exposure_normalized_hazards.json'
    ).read_text())
    assert fixture['project_version'] == '0.186.0'
    assert fixture['passed'] is True
    assert fixture['status'] == (
        'qualified-exposure-normalized-hazard-decomposition-'
        'survival-class-exposure-confounded'
    )
    result = fixture['cross_panel_hazard_result']
    assert result['old_survival_raw_seed_count'] == 2
    assert result['old_survival_class_remaining_hazard_dominant_count'] == 0
    assert result['new_birth_raw_seed_count'] == 3
    assert result['new_birth_class_remaining_hazard_dominant_count'] == 3
    assert result['raw_hazard_agreement_vs_equalized_count'] == 4
    assert result['raw_hazard_class_and_direction_agreement_vs_equalized_count'] == 2
    assert result['same_class_direction_reversal_vs_equalized_count'] == 2
    chain = fixture['reproduction_opportunity_chain_result']
    assert chain['resource_qualification_and_birth_conversion_equal_across_physical_equalized'] is True
    assert chain['birth_hazard_difference_localized_to_intent_per_eligible_opportunity'] is True
    assert chain['capacity_or_commit_conversion_explains_birth_hazard_difference'] is False
    assert any('natural selection' in item for item in fixture['forbidden_claims'])
    assert fixture['next_stage'].startswith('T24 ')
