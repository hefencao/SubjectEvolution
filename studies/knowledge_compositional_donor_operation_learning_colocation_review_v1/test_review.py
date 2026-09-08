from studies.knowledge_compositional_donor_operation_learning_colocation_review_v1.review import build_review,validate_review

def test_review_contract()->None:
 v=build_review(); validate_review(v)
 assert v['selected_next']=='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_LEARNING_SUBSTRATE_COLOCATION_ENVELOPE'
