from studies.knowledge_epistemic_readback_natural_runtime_request_panel_raw_failure_v1.closeout import build_closeout


def test_forensic_source_facts_all_hold() -> None:
    result = build_closeout()
    assert result["source_fact_passed"] == result["source_fact_total"] == 14


def test_failure_is_not_scientific_negative() -> None:
    result = build_closeout()
    assert result["fresh_identity_consumed"] is True
    assert result["fresh_scientific_outcome_available"] is False
    assert result["runtime_request_qualification"] is False


def test_closeout_forbids_rerun_and_requires_new_family() -> None:
    result = build_closeout()
    contracts = result["closeout_contracts"]
    assert result["closeout_contract_passed"] == result["closeout_contract_total"] == 11
    assert contracts["rerun_resume_overwrite_forbidden"] is True
    assert contracts["new_fresh_family_requires_new_identity_audit_and_preregistration"] is True
