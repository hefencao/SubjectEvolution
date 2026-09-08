from studies.knowledge_compositional_donor_direct_autonomous_full_operation_learning_surface_envelope_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract() -> None:
    value = build_preflight(); validate_preflight(value)
    assert value['source']['entity_id'] == 8882001771
    assert value['aggregate']['no_topology_hits'] + value['aggregate']['topology_hits'] == 8192
    assert value['aggregate']['nonlearning_nohit_exact'] == value['aggregate']['no_topology_hits']
