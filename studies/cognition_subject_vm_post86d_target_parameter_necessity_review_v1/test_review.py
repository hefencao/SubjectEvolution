from studies.cognition_subject_vm_post86d_target_parameter_necessity_review_v1.review import build_review, validate_review

def test_v0847_target_parameter_necessity_review() -> None:
    value=build_review(); validate_review(value)
    assert value['action_parameter_authority_matrix']['SHARE']['target_world_consumed'] is True
    assert value['action_parameter_authority_matrix']['SHARE']['argument_world_consumed'] is True
    assert value['action_parameter_authority_matrix']['REST']['target_world_consumed'] is False
    assert value['standing_SHARE_witness']['active_trace_ports']==[7,12,22]
    assert value['options']['all1024_SHARE_specific_functional_replay']['decision']=='SELECT'
