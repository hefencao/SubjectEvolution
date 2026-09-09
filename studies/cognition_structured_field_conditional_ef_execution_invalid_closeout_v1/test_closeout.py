from studies.cognition_structured_field_conditional_ef_execution_invalid_closeout_v1.closeout import build, validate

def test_closeout():
    value = build(); validate(value)
    assert value['fact_passed'] == value['fact_total'] == 15
    assert value['H128_training_steps_completed'] == 0
    assert value['tick0_repair_search']['existing_neutral6d_tick0_common_four_role_geometry_found'] == 0
