from studies.cognition_subject_vm_post86d_graph_conditional_address_identifiability_review_v1.review import build_review

def test_review():
 v=build_review(); assert v['source_fact_passed']==v['source_fact_total']; assert v['review_contract_passed']==v['review_contract_total']; assert v['motif_partition']['entity_exogenous_nonstatic']==16; assert v['motif_partition']['graph_internal_total']==19
