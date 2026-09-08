from studies.cognition_subject_vm_post86d_parameterized_operation_role_drive_cohistory_attribution_v1.preflight import build_preflight, validate_preflight


def test_v0842_role_drive_cohistory_attribution() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert len(value["generation_records"]) == 128
    assert value["final_counts"]["functional_counts"] == {
        "action_target": 2,
        "action_argument": 2,
        "target_argument": 1,
        "triple": 0,
    }
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
