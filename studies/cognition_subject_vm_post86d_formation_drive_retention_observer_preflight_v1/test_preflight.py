from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.preflight import build_preflight


def test_post86d_formation_drive_retention_observer_preflight() -> None:
    value = build_preflight()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["source_facts"]["checkpoint_exact_parity"] is True
    observer = value["observed"]["observer"]
    assert observer["birth_count"] == value["observed"]["total_births"]
    assert observer["join_misses"] == 0
    assert observer["formation_birth_count"] <= observer["birth_count"]
    assert observer["input_edge_driven_birth_count"] <= observer["formation_birth_count"]
    assert observer["nonzero_trace_birth_count"] <= observer["formation_birth_count"]
