from studies.knowledge_compositional_donor_transfer_carrier_quantization_boundary_review_v1.review import build_review, validate_review

def test_review_contract():
 v=build_review(); validate_review(v)
 assert v['aggregate']['donor_positive_sources']==6
 assert v['aggregate']['parameter_wire_distinguishable']==0
 assert v['aggregate']['full_wire_distinguishable']==0
