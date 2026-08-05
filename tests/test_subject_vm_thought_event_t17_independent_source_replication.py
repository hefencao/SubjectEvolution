from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t17_independent_source_replication import (
    INDEPENDENT_SEEDS,
    REPLICATION_SCALES,
    ThoughtEventT17Parameters,
)


def test_t17_freezes_independent_sources_and_two_boundary_scales() -> None:
    parameters = ThoughtEventT17Parameters()
    parameters.validate()
    assert INDEPENDENT_SEEDS == (13801, 13802, 13803)
    assert set(INDEPENDENT_SEEDS).isdisjoint({13701, 13702, 13703})
    assert REPLICATION_SCALES == (0.000015625, 0.00003125)


def test_t17_definition_freezes_panel_before_observation() -> None:
    definition = json.loads(Path(
        "studies/d1z_subject_vm_thought_event_t17_independent_source_replication_v1/study.json"
    ).read_text())
    authorization = definition["authorization"]
    assert authorization["new_independent_seed_panel"] == [13801, 13802, 13803]
    assert authorization["prior_t16_seed_panel_excluded"] == [13701, 13702, 13703]
    assert authorization["replication_scales"] == [0.000015625, 0.00003125]
    assert authorization["branch_ticks"] == 480
    assert authorization["same_t14_health_thresholds"] is True
    assert authorization["scale_added_after_observation"] is False
    assert authorization["seed_replacement_after_observation"] is False
    assert authorization["natural_selection_claim"] is False


def test_t17_formal_fixture_freezes_replication_failure() -> None:
    fixture = json.loads(Path(
        "tests/fixtures/thought_event_t17_independent_source_replication.json"
    ).read_text())
    assert fixture["project_version"] == "0.180.0"
    assert fixture["passed"] is False
    assert fixture["status"] == "t17-independent-source-safe-scale-replication-failed-higher-failure-replicated"
    qualification = fixture["qualification"]
    assert qualification["accounting_baseline_ready_3_of_3"] is True
    assert qualification["all_equal_cost_control_contracts_passed"] is True
    assert qualification["t16_safe_scale_ready_seed_count"] == 2
    assert qualification["t16_safe_scale_replicated_3_of_3"] is False
    assert qualification["t16_higher_scale_ready_seed_count"] == 2
    assert qualification["t16_higher_failure_replicated"] is True
    assert qualification["scale_added_after_observation"] is False
    assert qualification["seed_replacement_after_observation"] is False
