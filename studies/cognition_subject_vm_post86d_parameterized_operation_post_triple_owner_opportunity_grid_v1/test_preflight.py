from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1.preflight import build_preflight, validate_preflight


def test_v0844_post_triple_owner_opportunity_grid() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["variation"]["generations"] == 256
    assert value["variation"]["births"] == 262_144
    assert value["same_identity_repeatability_exact"] is True
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
