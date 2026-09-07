from studies.cognition_subject_vm_post86d_mutation_identity_capacity_opportunity_identifiability_review_v1.review import build_review

def test_review_contract():
 d=build_review()
 assert d['source_fact_passed']==d['source_fact_total']
 assert d['review_contract_passed']==d['review_contract_total']
 assert d['decision']['selected_births']==65536
 assert d['planning']['selected']['expected_lineages_ge2_owner_hits']>130
 assert d['planning']['selected']['expected_lineages_ge3_owner_hits']>25
