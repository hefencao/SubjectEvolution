from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t21_demographic_contributions import (
    ThoughtEventT21Parameters,
)
from se.experiments.subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    OBSERVATION_TICKS,
)


def test_t21_freezes_same_source_scale_horizon_and_observations() -> None:
    p = ThoughtEventT21Parameters()
    p.validate()
    assert p.seeds == (13801, 13802, 13803)
    assert p.branch_ticks == 480
    assert p.observation_ticks == OBSERVATION_TICKS
    assert p.health_checkpoints == HEALTH_CHECKPOINTS
    assert p.energy_per_cost_unit == 0.0000078125


def test_t21_definition_uses_committed_lifecycle_plans_without_selection_claim() -> None:
    value = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t21_demographic_contributions_v1/study.json'
    ).read_text())['authorization']
    assert value['birth_source'] == 'committed BirthAllocationPlan'
    assert value['death_source'] == 'committed DeathEventPlan'
    assert value['five_arm_controls_unchanged'] is True
    assert value['natural_selection_claim'] is False
    assert value['cognitive_value_claim'] is False


def test_t21_formal_fixture_freezes_demographic_boundary() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t21_demographic_contributions.json'
    ).read_text())
    assert fixture['project_version'] == '0.184.0'
    assert fixture['passed'] is True
    assert fixture['status'] == (
        'qualified-phenotype-specific-demographic-flow-decomposition-'
        'with-source-dependent-reversal-mechanisms'
    )
    assert fixture['turnover_and_control_contract']['all_arms_ready_in_all_sources'] is True
    assert fixture['demographic_accounting_contract']['population_reconstruction_exact_in_all_arms'] is True
    assert fixture['demographic_accounting_contract']['all_direction_transitions_have_measured_flow_differences'] is True
    assert fixture['cross_source_summary']['one_universal_demographic_mechanism_observed'] is False
    assert [item['complete_direction_transition_count'] for item in fixture['per_seed']] == [5, 5, 5]
    assert fixture['per_seed'][0]['final_dominant_flow_vs_equalized'] == 'low_birth_advantage'
    assert fixture['per_seed'][1]['final_dominant_flow_vs_equalized'] == 'low_survival_advantage'
    assert fixture['per_seed'][2]['final_dominant_flow_vs_equalized'] == 'low_survival_advantage'
