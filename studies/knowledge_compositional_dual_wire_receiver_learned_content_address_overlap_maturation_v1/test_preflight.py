from studies.knowledge_compositional_dual_wire_receiver_learned_content_address_overlap_maturation_v1.preflight import build_preflight,validate_preflight

def test_preflight():
    v=build_preflight();validate_preflight(v)
    assert v['aggregate']['births']==16384
