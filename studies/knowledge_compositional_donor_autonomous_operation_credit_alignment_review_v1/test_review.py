from studies.knowledge_compositional_donor_autonomous_operation_credit_alignment_review_v1.review import build_review, validate_review

def test_review_contract():
 v=build_review(); validate_review(v)
 assert v['aggregate']['sources']==96
 assert all(all(x['coordinate']==4 for x in r['candidate_records']) for r in v['records'])
