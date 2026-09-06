from copy import deepcopy

from studies.knowledge_epistemic_readback_natural_structural_supply_v1.assessor import (
    NEXT_READY,
    assess,
)


def test_assessor_accepts_canonical_raw_and_stops_before_runtime_request() -> None:
    result = assess()
    assert result["validity"] is True
    assert result["classification"] == "STRUCTURAL_SUPPLY_OBSERVED_BOTH_PANELS_DOWNSTREAM_BREADTH_READY"
    assert result["downstream_runtime_request_breadth_ready"] is True
    assert result["next_component"] == NEXT_READY
    assert result["runtime_request_qualification"] is False
    assert result["knowledge_utility_qualification"] is False
    assert result["selection_qualification"] is False


def test_assessor_uses_target_frozen_floor() -> None:
    result = assess()
    assert result["minimum_positive_required_for_valid_execution"] == 0
    assert result["downstream_source_support_floor_per_panel"] == 8
    assert result["panel_results"]["P1"]["source_support_count"] == 25
    assert result["panel_results"]["P2"]["source_support_count"] == 20


def test_assessor_reconstructs_full_budget() -> None:
    result = assess()
    assert result["fixed_births_assessed"] == 18432
    assert result["aggregate_independent_source_count"] == 64
    assert result["aggregate_source_support_count"] == 45
    assert result["aggregate_total_joint_descendants"] == 142
    assert result["first_joint_generation_counts"] == {"1": 19, "2": 24, "3": 37, "none": 6064}
