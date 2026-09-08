from studies.cognition_subject_vm_post86d_functional_parameterized_token_reference_geometry_review_v1.review import build_review, validate_review

def test_v0845_reference_geometry_review() -> None:
    value=build_review(); validate_review(value)
    assert value['witness']['action_name']=='REST'
    assert value['witness']['target_port']==21
    assert value['witness']['target_logical_emission_position']==3
    assert value['witness']['argument_coordinate']==2
    assert value['options']['ordinary_working_set_binding_preflight']['decision']=='SELECT'
