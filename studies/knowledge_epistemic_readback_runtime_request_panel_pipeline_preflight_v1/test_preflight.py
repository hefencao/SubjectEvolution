from studies.knowledge_epistemic_readback_runtime_request_panel_pipeline_preflight_v1.preflight import (
    CLASSIFICATION,
    NEXT_COMPONENT,
    build_preflight,
)


def test_all_source_facts_pass():
    result = build_preflight()
    assert result["source_fact_passed"] == result["source_fact_total"] == 12


def test_all_mechanical_contracts_pass():
    result = build_preflight()
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 12


def test_preflight_blocks_fresh_panel_and_selects_shared_lifecycle_review():
    result = build_preflight()
    assert result["classification"] == CLASSIFICATION
    assert result["next_component"] == NEXT_COMPONENT
    assert result["runtime_request_panel_preregistration_authorized"] is False
    assert result["fresh_scientific_runs"] == 0


def test_development_diagnostics_cover_both_baseline_and_composed_failure():
    result = build_preflight()
    assert result["development_simulation_runs"] == 2
    assert result["development_simulation_step_calls"] == 146
    assert result["baseline_diagnostic_sha256"] != result["composed_diagnostic_sha256"]
