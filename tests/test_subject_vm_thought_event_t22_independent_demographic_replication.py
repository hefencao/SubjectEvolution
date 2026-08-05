from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t22_independent_demographic_replication import (
    ThoughtEventT22Parameters,
)
from se.experiments.subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    OBSERVATION_TICKS,
)


def test_t22_freezes_independent_sources_and_t21_runtime_contract() -> None:
    p = ThoughtEventT22Parameters()
    p.validate()
    assert p.seeds == (13901, 13902, 13903)
    assert p.branch_ticks == 480
    assert p.observation_ticks == OBSERVATION_TICKS
    assert p.health_checkpoints == HEALTH_CHECKPOINTS
    assert p.energy_per_cost_unit == 0.0000078125


def test_t22_definition_pre_registers_mechanism_class_replication() -> None:
    value = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t22_independent_demographic_replication_v1/study.json'
    ).read_text())['authorization']
    assert value['independent_of_t21_sources'] is True
    assert value['mechanism_class_replication_not_seedwise_numeric_matching'] is True
    assert value['birth_driven_class_required'] is True
    assert value['survival_driven_class_required'] is True
    assert value['source_specific_heterogeneity_required'] is True
    assert value['low_cost_lineage_expansion_required'] is True
    assert value['high_cost_lineage_extinction_required'] is True
    assert value['natural_selection_claim'] is False
    assert value['cognitive_value_claim'] is False


def test_t22_formal_fixture_freezes_partial_replication_boundary() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t22_independent_demographic_replication.json'
    ).read_text())
    assert fixture['project_version'] == '0.185.0'
    assert fixture['passed'] is False
    assert fixture['status'] == 't22-independent-demographic-mechanism-replication-not-qualified'
    contract = fixture['independent_replication_contract']
    assert contract['birth_driven_class_replicated'] is True
    assert contract['survival_driven_class_replicated'] is False
    assert contract['source_specific_heterogeneity_replicated'] is True
    assert contract['low_cost_lineage_expansion_replicated'] is True
    assert contract['high_cost_lineage_extinction_replicated'] is True
    assert fixture['cross_source_summary']['final_dominant_flow_vs_equalized'] == [
        'high_birth_suppression',
        'high_birth_suppression',
        'high_birth_suppression',
    ]
    assert [item['complete_direction_transition_count'] for item in fixture['per_seed']] == [7, 3, 4]
