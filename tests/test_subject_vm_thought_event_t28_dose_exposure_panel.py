from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_thought_event_t28_dose_exposure_panel import (
    BASELINE_ARMS,
    DOSE_ARMS,
    DOSE_PANEL,
    GLOBAL_FEASIBLE_L2_LOWER_BOUND,
    HEALTH_CHECKPOINTS,
    INTERVENTION_TICKS,
    OBSERVATION_TICKS,
    ThoughtEventT28Parameters,
    _load_registry,
    _target_by_seed,
)


def test_t28_parameters_freeze_preregistered_dose_panel() -> None:
    p = ThoughtEventT28Parameters()
    p.validate()
    assert p.branch_ticks == 120
    assert p.intervention_ticks == INTERVENTION_TICKS == 120
    assert p.observation_ticks == OBSERVATION_TICKS
    assert p.health_checkpoints == HEALTH_CHECKPOINTS == (120,)
    assert p.dose_panel == DOSE_PANEL == (0.08, 0.16, 0.24, 0.32, 0.40)
    assert max(DOSE_PANEL) < GLOBAL_FEASIBLE_L2_LOWER_BOUND
    assert BASELINE_ARMS == ('no-intervention', 'sham-zero-dose')
    assert DOSE_ARMS == ('bounded-donor-direction', 'equal-dose-orthogonal-control')


def test_t28_registry_preserves_t27_targets_and_feasible_panel() -> None:
    registry = _load_registry(
        'protocols/targets/subject_vm_thought_event_t28_dose_exposure_targets_v1.json'
    )
    targets = _target_by_seed(registry)
    assert tuple(sorted(targets)) == (13801, 13802, 13803, 13901, 13902, 13903)
    assert tuple(registry['dose_panel_l2']) == DOSE_PANEL
    assert registry['global_feasible_l2_lower_bound'] == GLOBAL_FEASIBLE_L2_LOWER_BOUND
    assert min(registry['source_feasible_l2_bounds'].values()) == GLOBAL_FEASIBLE_L2_LOWER_BOUND
    assert registry['target_selection_uses_t28_outcomes'] is False
    assert registry['dose_selection_uses_t28_outcomes'] is False
    assert registry['genotype_writeback'] is False
    assert registry['offspring_inheritance'] is False


def test_t28_study_definition_forbids_adaptive_dose_and_long_horizon_claims() -> None:
    auth = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t28_dose_exposure_panel_v1/study.json'
    ).read_text())['authorization']
    assert auth['dose_panel_l2'] == [0.08, 0.16, 0.24, 0.32, 0.40]
    assert auth['followup_ticks'] == 0
    assert auth['required_same_state_action_change_seed_count'] == 4
    assert auth['required_world_trajectory_divergence_seed_count'] == 4
    assert auth['dose_added_after_outcomes'] is False
    assert auth['target_selection_uses_t28_outcomes'] is False
    assert auth['long_horizon_demographic_claim'] is False
    assert auth['natural_selection_claim'] is False
    assert auth['cognitive_intent_claim'] is False


def test_t28_formal_fixture_freezes_no_qualified_dose_boundary() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t28_dose_exposure_panel.json'
    ).read_text())
    assert fixture['project_version'] == '0.191.0'
    assert fixture['passed'] is False
    assert fixture['status'] == 't28-no-bounded-dose-qualified-categorical-world-bridge'
    assert fixture['baseline_contract']['control_exact_seed_count'] == 6
    panel = fixture['dose_panel_contract']
    assert panel['dose_panel_l2'] == [0.08, 0.16, 0.24, 0.32, 0.40]
    assert panel['lowest_qualified_bridge_dose_l2'] is None
    summaries = fixture['dose_summaries']
    assert [item['targeted_action_crossing_seed_count'] for item in summaries] == [0, 1, 1, 1, 2]
    assert [item['equal_dose_action_crossing_seed_count'] for item in summaries] == [0, 0, 0, 0, 2]
    assert [item['targeted_world_divergence_seed_count'] for item in summaries] == [0, 1, 1, 1, 2]
    assert all(item['health_ready_seed_count'] == 6 for item in summaries)
    assert all(item['control_exact_seed_count'] == 6 for item in summaries)
    assert fixture['next_stage'].startswith('T29 audit exact categorical draw margins')
