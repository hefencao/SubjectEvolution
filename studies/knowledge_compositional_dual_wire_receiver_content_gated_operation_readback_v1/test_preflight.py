from studies.knowledge_compositional_dual_wire_receiver_content_gated_operation_readback_v1.preflight import build_preflight,validate_preflight

def test_preflight():
    v=build_preflight();validate_preflight(v)
    assert v['aggregate']['ticks']==8
