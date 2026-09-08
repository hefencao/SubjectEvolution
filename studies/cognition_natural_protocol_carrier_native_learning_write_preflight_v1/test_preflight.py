from studies.cognition_natural_protocol_carrier_native_learning_write_preflight_v1.preflight import build_preflight,validate

def test_preflight_contract():
    v=build_preflight();validate(v)
    assert v['arms']['live']['learned']['nonzero_nodes']==[5]
    assert v['arms']['wrong_input']['learned']['total_l1']==0.0
    assert v['arms']['feedback_cut']['learned']['total_l1']==0.0
    assert v['arms']['writer_cut']['learned']['total_l1']==0.0
