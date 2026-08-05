from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t18_independent_lower_cost_scale import (
    POSITIVE_SCALES,
    ThoughtEventT18Parameters,
)


def test_t18_freezes_independent_sources_and_lower_binary_panel() -> None:
    parameters = ThoughtEventT18Parameters(seeds=(13801, 13802, 13803))
    parameters.validate()
    assert POSITIVE_SCALES == (
        0.0000009765625,
        0.000001953125,
        0.00000390625,
        0.0000078125,
        0.000015625,
    )


def test_t18_definition_freezes_panel_before_observation() -> None:
    definition = json.loads(Path(
        "studies/d1z_subject_vm_thought_event_t18_independent_lower_cost_scale_v1/study.json"
    ).read_text())
    authorization = definition["authorization"]
    assert authorization["independent_seed_panel"] == [13801, 13802, 13803]
    assert authorization["positive_scales"][-1] == 0.000015625
    assert authorization["same_t14_health_thresholds"] is True
    assert authorization["scale_added_after_observation"] is False
    assert authorization["seed_replacement_after_observation"] is False
    assert authorization["natural_selection_claim"] is False


def test_t18_formal_fixture_freezes_independent_lower_boundary() -> None:
    fixture = json.loads(Path(
        "tests/fixtures/thought_event_t18_independent_lower_cost_scale.json"
    ).read_text())
    assert fixture["project_version"] == "0.181.0"
    assert fixture["passed"] is True
    assert fixture["status"] == "qualified-independent-source-lower-turnover-safe-physical-recall-cost-scale-boundary"
    qualification = fixture["qualification"]
    assert qualification["accounting_baseline_ready_3_of_3"] is True
    assert qualification["all_equal_cost_control_contracts_passed"] is True
    assert qualification["highest_tested_turnover_safe_scale"] == 0.0000078125
    assert qualification["first_higher_failed_scale"] == 0.000015625
    assert qualification["cross_panel_replication_supported"] is True
    assert qualification["scale_added_after_observation"] is False
    assert qualification["seed_replacement_after_observation"] is False
