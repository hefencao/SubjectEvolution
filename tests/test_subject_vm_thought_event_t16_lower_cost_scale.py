from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t16_lower_cost_scale import (
    POSITIVE_SCALES,
    ThoughtEventT16Parameters,
    scale_key,
)


def test_t16_preregistered_lower_panel_and_frozen_sources() -> None:
    parameters = ThoughtEventT16Parameters(seeds=(13701, 13702, 13703))
    parameters.validate()
    assert POSITIVE_SCALES == (
        0.000001953125,
        0.00000390625,
        0.0000078125,
        0.000015625,
        0.00003125,
    )
    assert [scale_key(value) for value in POSITIVE_SCALES] == [
        "0.000001953125",
        "0.00000390625",
        "0.0000078125",
        "0.000015625",
        "0.00003125",
    ]


def test_t16_definition_freezes_panel_before_observation() -> None:
    definition = json.loads(
        Path("studies/d1z_subject_vm_thought_event_t16_lower_cost_scale_v1/study.json").read_text()
    )
    authorization = definition["authorization"]
    assert authorization["reused_frozen_seed_panel"] == [13701, 13702, 13703]
    assert authorization["branch_ticks"] == 480
    assert authorization["known_t15_failed_upper_bound_retested"] == 0.00003125
    assert authorization["same_t14_health_thresholds"] is True
    assert authorization["scale_added_after_observation"] is False
    assert authorization["seed_replacement_after_observation"] is False
    assert authorization["natural_selection_claim"] is False


def test_t16_formal_fixture_freezes_positive_boundary() -> None:
    fixture = json.loads(
        Path("tests/fixtures/thought_event_t16_lower_cost_scale.json").read_text()
    )
    assert fixture["project_version"] == "0.179.0"
    assert fixture["passed"] is True
    qualification = fixture["qualification"]
    assert qualification["accounting_baseline_ready_3_of_3"] is True
    assert qualification["all_equal_cost_control_contracts_passed"] is True
    assert qualification["boundary_found_within_preregistered_panel"] is True
    assert qualification["highest_tested_turnover_safe_scale"] == 0.000015625
    assert qualification["first_higher_failed_scale"] == 0.00003125
    assert qualification["scale_added_after_observation"] is False
    assert qualification["seed_replacement_after_observation"] is False
