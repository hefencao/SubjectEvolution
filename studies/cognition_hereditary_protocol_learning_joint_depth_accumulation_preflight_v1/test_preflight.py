from studies.cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1.preflight import build_preflight, validate

def test_preflight_contract():
    value=build_preflight();validate(value)
    assert value['formal']['checkpoints']==[0,2,4,8]
    assert value['formal']['total_births']==32768
