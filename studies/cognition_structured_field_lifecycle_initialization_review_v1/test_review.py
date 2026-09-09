from studies.cognition_structured_field_lifecycle_initialization_review_v1.review import build

def test_review():
 v=build(False)
 assert v['fact_passed']==v['fact_total']==12
 assert v['contract_passed']==v['contract_total']==15
 assert v['source']['F_selected_ordinals']==[11,47,67,129,139,150,216,217]
 assert v['mechanical_smoke']['F_actual_tick0_arms']==32
