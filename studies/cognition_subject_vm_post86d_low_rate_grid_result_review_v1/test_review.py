from studies.cognition_subject_vm_post86d_low_rate_grid_result_review_v1.review import build_review
def test_review():
 v=build_review();assert v['source_fact_passed']==v['source_fact_total'];assert v['review_contract_passed']==v['review_contract_total'];assert v['options']['fixed_address_exposure_observer']['decision']=='SELECT';assert v['simulation_runs']==0
