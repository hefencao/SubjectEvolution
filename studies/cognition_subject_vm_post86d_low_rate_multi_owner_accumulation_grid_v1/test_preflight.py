from studies.cognition_subject_vm_post86d_low_rate_multi_owner_accumulation_grid_v1.preflight import (
    build_preflight,
)


def test_low_rate_multi_owner_accumulation_grid() -> None:
    value = build_preflight()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["zero_control"]["owner_gate_hits"] == 0
    assert value["variation"]["total_births"] == 65536
    assert value["variation"]["prefix16_exact"] is True
    assert value["source_facts"]["same_identity_repeatability_exact"] is True
