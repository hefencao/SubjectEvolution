from studies.cognition_structured_field_ef_identifying_supply_review_v1 import review

def test_review():
    value=review.build()
    assert all(value['facts'].values())
    assert value['decision']['selected']=='REQUALIFY_COMPLETE_OPERATION_SOURCE_BEFORE_ANY_SCALAR_LEARNER'
    assert value['fixed972001_pool_probe']['checkpoints']['4096']['E']['scalar_any']>=8
    assert value['fixed972001_pool_probe']['checkpoints']['4096']['F']['scalar_any']>=8
