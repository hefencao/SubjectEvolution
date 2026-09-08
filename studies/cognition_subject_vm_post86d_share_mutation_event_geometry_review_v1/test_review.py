from studies.cognition_subject_vm_post86d_share_mutation_event_geometry_review_v1.review import build_review, validate_review

def test_review_contract():
 v=build_review(); validate_review(v); assert v['simulation_runs']==0 and v['fresh_scientific_runs']==0
