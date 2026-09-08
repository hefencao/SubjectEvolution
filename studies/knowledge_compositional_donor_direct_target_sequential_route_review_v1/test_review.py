from studies.knowledge_compositional_donor_direct_target_sequential_route_review_v1 import review
def test_review():
 v=review.build_review();review.validate_review(v);assert v['canonical_sha256']==review.canonical_sha256({k:x for k,x in v.items() if k!='canonical_sha256'})
