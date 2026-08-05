from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from se.experiments.subject_vm_thought_event_t27_bounded_strategy_world_bridge import (
    ARMS,
    DOSE_L2_UPPER_BOUND,
    HEALTH_CHECKPOINTS,
    INTERVENTION_TICKS,
    OBSERVATION_TICKS,
    ThoughtEventT27Parameters,
    _intervention_vectors,
    _load_registry,
    _target_by_seed,
)
from se.policy import ParametricPolicy


def test_t27_parameters_freeze_short_world_bridge_contract() -> None:
    p = ThoughtEventT27Parameters()
    p.validate()
    assert p.branch_ticks == 240
    assert p.intervention_ticks == INTERVENTION_TICKS == 120
    assert p.observation_ticks == OBSERVATION_TICKS
    assert p.health_checkpoints == HEALTH_CHECKPOINTS == (120, 240)
    assert p.dose_l2_upper_bound == DOSE_L2_UPPER_BOUND == 0.08
    assert ARMS == (
        'no-intervention',
        'sham-zero-dose',
        'bounded-donor-direction',
        'equal-dose-orthogonal-control',
    )


def test_t27_registry_is_frozen_before_t27_outcomes() -> None:
    registry = _load_registry(
        'protocols/targets/subject_vm_thought_event_t27_bounded_strategy_bridge_targets_v1.json'
    )
    targets = _target_by_seed(registry)
    assert tuple(sorted(targets)) == (13801, 13802, 13803, 13901, 13902, 13903)
    assert registry['strategy_component'] == 'reproduce-action-row'
    assert registry['target_selection_uses_t27_outcomes'] is False
    assert registry['transient_policy_time_only'] is True
    assert registry['genotype_writeback'] is False
    assert registry['offspring_inheritance'] is False
    assert registry['dose_l2_upper_bound'] == 0.08


def test_t27_intervention_vectors_are_equal_l2_orthogonal_and_bounded() -> None:
    anchor = np.linspace(-0.3, 0.3, ParametricPolicy.STRATEGY_FEATURES, dtype=np.float32)
    donor = anchor + np.linspace(0.1, -0.2, ParametricPolicy.STRATEGY_FEATURES, dtype=np.float32)
    value = _intervention_vectors(
        anchor,
        donor,
        seed=13801,
        group='high',
        dose_upper_bound=0.08,
    )
    targeted = anchor + value['donor_delta']
    equal = anchor + value['orthogonal_delta']
    assert np.isclose(np.linalg.norm(value['donor_delta']), np.linalg.norm(value['orthogonal_delta']), atol=1e-7)
    assert np.linalg.norm(value['donor_delta']) <= 0.08 + 1e-7
    assert abs(value['donor_direction_cosine_with_equal_dose']) <= 1e-6
    assert np.all(targeted <= 0.8) and np.all(targeted >= -0.8)
    assert np.all(equal <= 0.8) and np.all(equal >= -0.8)


def test_t27_study_definition_forbids_inheritance_and_long_horizon_claims() -> None:
    auth = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t27_bounded_strategy_world_bridge_v1/study.json'
    ).read_text())['authorization']
    assert auth['strategy_component'] == 'reproduce-action-row'
    assert auth['equal_l2_orthogonal_control'] is True
    assert auth['genotype_writeback'] is False
    assert auth['offspring_inheritance'] is False
    assert auth['target_selection_uses_t27_outcomes'] is False
    assert auth['required_world_trajectory_divergence_seed_count'] == 4
    assert auth['long_horizon_demographic_claim'] is False
    assert auth['natural_selection_claim'] is False
    assert auth['cognitive_intent_claim'] is False


def test_t27_formal_fixture_freezes_failed_world_bridge_boundary() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t27_bounded_strategy_world_bridge.json'
    ).read_text())
    assert fixture['project_version'] == '0.190.0'
    assert fixture['passed'] is False
    assert fixture['status'] == (
        't27-bounded-strategy-probability-response-did-not-bridge-world-trajectory'
    )
    contract = fixture['turnover_and_control_contract']
    bridge = fixture['world_trajectory_bridge']
    assert contract['all_arms_ready_seed_count'] == 6
    assert contract['control_exact_seed_count'] == 6
    assert contract['target_reachable_seed_count'] == 6
    assert contract['no_intervention_sham_exact_in_all_sources'] is True
    assert contract['equal_l2_orthogonal_control_used'] is True
    assert bridge['same_state_action_change_seed_count'] == 0
    assert bridge['world_trajectory_divergence_seed_count'] == 0
    assert bridge['donor_direction_probability_dominance_seed_count'] == 3
    assert bridge['bridge_qualified'] is False
    assert bridge['direction_specificity_qualified'] is False
    assert fixture['next_stage'].startswith('T28 ')
