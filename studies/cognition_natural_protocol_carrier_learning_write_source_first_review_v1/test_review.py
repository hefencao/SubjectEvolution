from studies.cognition_natural_protocol_carrier_learning_write_source_first_review_v1.review import build_review,validate

def test_review_contract():
    value=build_review();validate(value)
    assert value['protocol_carrier_locality']['node']==5
    assert value['eligibility_probe']['live_coord0']['node5_eligibility']!=0.0
    assert value['eligibility_probe']['wrong_coord1']['node5_eligibility']==0.0
