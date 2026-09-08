from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1.preflight import build_preflight, validate_preflight


def test_v0840_token_coactivation_replay() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["source_snapshot"]["endpoint_count"] == 1024
    assert all(value["known_fixture"].values())
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
