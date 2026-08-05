from pathlib import Path
import json

from se import __version__
from se.experiments.subject_vm_thought_event_t15_cost_scale import (
    POSITIVE_SCALES,
    ThoughtEventT15Parameters,
    scale_key,
)


def test_t15_preregistered_panel_and_frozen_sources() -> None:
    parameters = ThoughtEventT15Parameters(seeds=(13701, 13702, 13703))
    parameters.validate()
    assert POSITIVE_SCALES == (0.00003125, 0.0000625, 0.000125, 0.00025, 0.0005)
    assert [scale_key(value) for value in POSITIVE_SCALES] == [
        "0.00003125", "0.0000625", "0.000125", "0.00025", "0.0005"
    ]


def test_t15_study_definition_freezes_no_post_observation_changes() -> None:
    definition = json.loads(
        Path("studies/d1z_subject_vm_thought_event_t15_cost_scale_v1/study.json").read_text()
    )
    authorization = definition["authorization"]
    assert authorization["reused_frozen_seed_panel"] == [13701, 13702, 13703]
    assert authorization["branch_ticks"] == 480
    assert authorization["scales"] == [0.0, 0.00003125, 0.0000625, 0.000125, 0.00025, 0.0005]
    assert authorization["same_t14_health_thresholds"] is True
    assert authorization["scale_added_after_observation"] is False
    assert authorization["seed_replacement_after_observation"] is False
    assert authorization["natural_selection_claim"] is False


def test_t15_formal_fixture_freezes_scale_boundary() -> None:
    fixture_path = Path("tests/fixtures/thought_event_t15_cost_scale.json")
    if not fixture_path.exists():
        return
    fixture = json.loads(fixture_path.read_text())
    assert fixture["project_version"] == "0.178.0"
    assert __version__ == "0.192.0"
    assert fixture["passed"] is False
    qualification = fixture["qualification"]
    assert qualification["accounting_baseline_ready_3_of_3"] is True
    assert qualification["all_equal_cost_control_contracts_passed"] is True
    assert qualification["boundary_found_within_preregistered_panel"] is False
    assert qualification["highest_tested_turnover_safe_scale"] == 0.0
    assert qualification["first_higher_failed_scale"] == 0.00003125
    assert qualification["scale_added_after_observation"] is False
    assert qualification["seed_replacement_after_observation"] is False
