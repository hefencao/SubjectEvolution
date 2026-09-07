from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1.preflight import build_preflight


def test_low_rate_neutral_birth_supply_grid_preflight() -> None:
    value = build_preflight()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["zero_control"]["owner_gate_hits"] == 0
    assert value["variation"]["total_births"] == 16384
    assert value["source_facts"]["same_identity_repeatability_exact"] is True
