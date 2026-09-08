from studies.knowledge_compositional_receiver_epistemic_address_composition_review_v1.review import build_review,validate_review

def test_review():
    v=build_review();validate_review(v)
    assert v['route_comparison']['GENERIC_FULL_OPERATION_PLUS_EPISTEMIC_ADDRESS_MATURATION']=='SELECT'
    assert v['budget']['total_births']==16384
