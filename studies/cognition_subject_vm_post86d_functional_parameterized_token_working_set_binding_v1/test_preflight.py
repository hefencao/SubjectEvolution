from studies.cognition_subject_vm_post86d_functional_parameterized_token_working_set_binding_v1.preflight import build_preflight, validate_preflight

def test_v0846_working_set_binding() -> None:
    value=build_preflight(); validate_preflight(value)
    assert value['arms']['valid']['candidate']['action_ids']==[0]
    assert value['arms']['valid']['candidate']['argument_coordinates']==[[2]]
    assert value['arms']['missing_item3']['candidate'] is None
    assert value['arms']['unbound_item3_target']['candidate'] is None
    assert value['arms']['no_item1_feedback']['bound']['item_id']==0
