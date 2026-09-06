from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2_raw_closeout.closeout import build_closeout


def test_raw_integrity_facts_all_pass() -> None:
    result = build_closeout()
    assert result["source_fact_passed"] == result["source_fact_total"] == 16


def test_raw_closeout_contracts_all_pass() -> None:
    result = build_closeout()
    assert result["closeout_contract_passed"] == result["closeout_contract_total"] == 8


def test_raw_panel_counts_are_recorded_without_assessment() -> None:
    result = build_closeout()
    assert result["panel_raw"]["P1"]["source_available_count_raw"] == 4
    assert result["panel_raw"]["P2"]["source_available_count_raw"] == 4
    assert result["panel_raw"]["P1"]["runtime_request_primary_count_raw"] == 0
    assert result["panel_raw"]["P2"]["runtime_request_primary_count_raw"] == 0
    assert result["scientific_assessment_performed"] is False


def test_652_is_consumed_and_assessment_is_next() -> None:
    result = build_closeout()
    assert result["fresh_identity_consumed"] is True
    assert result["runtime_request_qualification"] is False
    assert result["next_component"].startswith("ASSESS_")
