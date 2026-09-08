from studies.cognition_natural_protocol_carrier_learned_only_trace_readback_v1.preflight import build_preflight,validate

def test_preflight_contract():
    v=build_preflight();validate(v)
    assert v['classification']['learned_state_future_trace_causal']=='POSITIVE'
    assert v['classification']['context_gated_to_coord0']=='NO'
    assert all(r['trace_difference_coordinates']==[0] for r in v['readback']['records'])
