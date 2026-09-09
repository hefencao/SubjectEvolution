from studies.cognition_structured_field_conditional_ef_v4_formal_result_v1.result import build, validate

def test_v4_formal_result() -> None:
    value=build(); validate(value)
    assert value['fact_passed']==value['fact_total']==18
    assert value['D2']=={'E':0,'F':0}
