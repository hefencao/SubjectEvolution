from pathlib import Path
import json

from se.experiments.subject_vm_eligible_policy_mediation import (
    AGE_EDGES,
    ENERGY_MARGIN_RATIO_EDGES,
    FERTILITY_EDGES,
    LOCAL_RESOURCE_EDGES,
    SCARCITY_EDGES,
)
from se.experiments.subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
)
from se.experiments.subject_vm_thought_event_t24_intent_mediation import (
    ThoughtEventT24Parameters,
)


def test_t24_freezes_t23_panels_scale_horizon_and_controls() -> None:
    p = ThoughtEventT24Parameters()
    p.validate()
    assert p.seeds == T21_PANEL + T22_PANEL
    assert p.branch_ticks == 480
    assert p.energy_per_cost_unit == 0.0000078125


def test_t24_definition_freezes_probability_and_common_support_contract() -> None:
    authorization = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t24_intent_mediation_v1/study.json'
    ).read_text())['authorization']
    assert authorization['full_masked_reproduction_probability_recorded'] is True
    assert authorization['sampled_action_residual_separated'] is True
    assert authorization['beginning_and_policy_time_eligibility_distinguished'] is True
    assert authorization['dedicated_reproduction_cooldown_state_available'] is False
    assert authorization['minimum_lineage_state_common_support'] == 0.25
    assert authorization['natural_selection_claim'] is False
    assert authorization['cognitive_intent_claim'] is False


def test_t24_state_bins_are_pre_registered() -> None:
    assert ENERGY_MARGIN_RATIO_EDGES == (0.02, 0.05, 0.10, 0.20, 0.50, 1.00)
    assert FERTILITY_EDGES == (0.55, 0.65, 0.80, 1.00, 1.50, 2.00)
    assert AGE_EDGES == (40.0, 80.0, 160.0, 240.0, 360.0)
    assert LOCAL_RESOURCE_EDGES == (0.05, 0.15, 0.30, 0.60, 1.00)
    assert SCARCITY_EDGES == (0.10, 0.25, 0.50, 0.75, 0.90)


def test_t24_formal_fixture_freezes_composition_support_and_sampling_boundary() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t24_intent_mediation.json'
    ).read_text())
    assert fixture['project_version'] == '0.187.0'
    assert fixture['passed'] is True
    assert fixture['status'] == (
        'qualified-eligible-state-and-reproduction-propensity-mediation-audit'
    )
    observer = fixture['policy_probability_observer_contract']
    assert observer['observer_exact_in_all_arms'] is True
    assert observer['dedicated_reproduction_cooldown_state_available'] is False
    assert observer['subject_vm_logit_nonzero_count'] == 0
    assert observer['knowledge_logit_nonzero_count'] == 0
    mediation = fixture['registered_mediation_contract']
    assert mediation['common_support_ready'] is True
    assert mediation['minimum_physical_common_support_observed'] > 0.25
    assert mediation['minimum_equalized_common_support_observed'] > 0.25
    assert mediation['maximum_decomposition_reconstruction_residual'] < 1e-12
    result = fixture['cross_panel_mediation_result']
    assert result['seed_group_count'] == 12
    assert result['dominant_component_counts'] == {
        'categorical_sampling_residual': 3,
        'common_state_lineage_composition': 6,
        'exclusive_state_support': 3,
    }
    assert result['probability_direction_matches_sampled_intent_count'] == 11
    assert any('natural selection' in item for item in fixture['forbidden_claims'])
    assert fixture['next_stage'].startswith('T25 ')
