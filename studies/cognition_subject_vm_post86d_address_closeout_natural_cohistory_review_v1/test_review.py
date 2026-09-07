from studies.cognition_subject_vm_post86d_address_closeout_natural_cohistory_review_v1.review import build_review

def test_review_contract():
 v=build_review()
 assert v['source_fact_passed']==v['source_fact_total']==12
 assert v['review_contract_passed']==v['review_contract_total']==22
 assert v['decision']['selected_worlds']==128 and v['decision']['selected_ticks_per_world']==256
 assert not v['decision']['fresh_identity_selected'] and v['simulation_runs']==0
