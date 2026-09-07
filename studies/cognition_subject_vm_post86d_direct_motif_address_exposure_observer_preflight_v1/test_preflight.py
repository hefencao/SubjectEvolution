from studies.cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1.preflight import build_preflight

def test_preflight_contract():
    value = build_preflight()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["base_motif_supported_count"] == 8
    assert value["graph_conditional_unidentified_count"] == 38
    assert value["source_facts"]["checkpoint_exact_parity"]
