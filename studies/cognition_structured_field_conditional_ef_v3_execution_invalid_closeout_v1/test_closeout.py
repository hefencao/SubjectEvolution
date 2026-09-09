from studies.cognition_structured_field_conditional_ef_v3_execution_invalid_closeout_v1 import closeout

def test_closeout():
    v=closeout.build()
    assert all(v['facts'].values())
    assert v['formal_result']['final_raw_count']==15
    assert v['formal_result']['scientific_assessment_performed'] is False
