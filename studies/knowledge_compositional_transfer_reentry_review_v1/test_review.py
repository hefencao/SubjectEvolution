from studies.knowledge_compositional_transfer_reentry_review_v1.review import build_review

def test_review():
    v=build_review()
    assert v['source_fact_passed']==v['source_fact_total']
    assert v['review_contract_passed']==v['review_contract_total']
    assert v['route_review']['design_E_X_F_Y_G_XY_compositional_transfer_qualification']=='SELECT'
    assert v['design_kernel']['single_component_progress']=='exact_zero_by_environment_transition_contract'
