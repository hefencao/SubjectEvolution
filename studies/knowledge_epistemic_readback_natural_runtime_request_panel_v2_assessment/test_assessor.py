from pathlib import Path
import json

from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2_assessment.assessor import ASSESSMENT_PATH


def assessment():
    return json.loads(ASSESSMENT_PATH.read_text())


def test_assessment_validity_complete() -> None:
    result = assessment()
    assert result["validity_passed"] == result["validity_total"] == 12


def test_both_source_breadth_gates_fail_at_4_of_32() -> None:
    result = assessment()
    assert result["panel_results"]["P1"]["source_available_count"] == 4
    assert result["panel_results"]["P2"]["source_available_count"] == 4
    assert result["source_availability_qualification"] is False
    assert result["first_failed_gate"] == "SOURCE_AVAILABILITY_BREADTH"


def test_runtime_request_is_zero_but_not_independently_qualified() -> None:
    result = assessment()
    assert result["panel_results"]["P1"]["runtime_request_primary_count"] == 0
    assert result["panel_results"]["P2"]["runtime_request_primary_count"] == 0
    assert result["conditional_zero_request_observed"] is True
    assert result["runtime_request_qualification"] is False


def test_available_sources_paid_projection_but_query_and_request_stay_zero() -> None:
    result = assessment()
    for panel in ("P1", "P2"):
        value = result["panel_results"][panel]
        assert value["available_source_projection_paid_any"] == 4
        assert value["available_source_query_nonzero_any"] == 0
        assert all(pair == [0.0, 0.0] for pair in value["available_source_request_values"])


def test_no_threshold_tuning_or_utility_claim() -> None:
    result = assessment()
    assert result["interpretation"]["do_not_tune_thresholds_or_mutation_from_this_result"] is True
    assert result["knowledge_utility_qualification"] is False
    assert result["selection_qualification"] is False
