from studies.cognition_structured_field_conditional_ef_v2_execution_invalid_closeout_v1.closeout import build, validate


def test_v0977_execution_invalid_closeout() -> None:
    value = build()
    validate(value)
    assert value['fact_passed'] == value['fact_total'] == 20
    assert value['final_raw_count'] == 9
    assert value['all16_authoritative_H128_completed'] is True
    assert value['scientific_assessment_performed'] is False
