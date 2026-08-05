from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    MINIMUM_TERMINAL_SUPPORT_POINTS,
    OBSERVATION_TICKS,
    ThoughtEventT20Parameters,
)


def test_t20_freezes_dense_readonly_observation_contract() -> None:
    p = ThoughtEventT20Parameters()
    p.validate()
    assert OBSERVATION_TICKS == tuple(range(40, 481, 40))
    assert HEALTH_CHECKPOINTS == (120, 240, 360, 480)
    assert MINIMUM_TERMINAL_SUPPORT_POINTS == 4
    assert (MINIMUM_TERMINAL_SUPPORT_POINTS - 1) * 40 == 120


def test_t20_definition_preserves_health_and_interpretation_boundaries() -> None:
    value = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t20_temporal_stability_v1/study.json'
    ).read_text())['authorization']
    assert value['seed_panel'] == [13801, 13802, 13803]
    assert value['observation_ticks'] == list(OBSERVATION_TICKS)
    assert value['health_checkpoints'] == list(HEALTH_CHECKPOINTS)
    assert value['dense_observations_read_only'] is True
    assert value['natural_selection_claim'] is False
    assert value['cognitive_value_claim'] is False


def test_t20_formal_fixture_freezes_temporal_boundary() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t20_temporal_stability.json'
    ).read_text())
    assert fixture['project_version'] == '0.183.0'
    assert fixture['passed'] is False
    assert fixture['status'] == 't20-temporal-stability-not-qualified'
    assert fixture['turnover_and_control_contract']['all_arms_ready_in_all_sources'] is True
    assert fixture['turnover_and_control_contract']['content_and_no_recall_controls_exact'] is True
    assert fixture['turnover_and_control_contract']['equal_total_cost_control_exact'] is True
    assert fixture['temporal_stability']['final_complete_direction_seed_count'] == 3
    assert fixture['temporal_stability']['terminal_stability_seed_count'] == 1
    assert fixture['temporal_stability']['temporal_stability_qualified'] is False
    by_seed = {item['seed']: item for item in fixture['per_seed']}
    assert by_seed[13801]['terminal_consecutive_support_points'] == 3
    assert by_seed[13802]['terminal_consecutive_support_points'] == 5
    assert by_seed[13803]['terminal_consecutive_support_points'] == 1
    assert all(item['complete_direction_reversal_count'] == 2 for item in by_seed.values())
