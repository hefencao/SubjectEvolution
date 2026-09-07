from studies.cognition_subject_vm_post86d_graph_internal_address_reachability_review_v1.review import build_review
def test_review():
 v=build_review();assert v['source_fact_passed']==v['source_fact_total'];assert v['review_contract_passed']==v['review_contract_total'];assert v['motif_counts']=={'total':19,'relation':9,'objective_item':10};assert not v['decision']['owner_gap_identified']
