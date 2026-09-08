from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1.preflight import build_preflight, validate_preflight


def test_preflight_contract() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
