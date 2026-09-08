from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_result_review_v1.review import build_review, validate_review

def test_review_contract() -> None:
    value=build_review(); validate_review(value)
    assert value['decision']['parameterized_operation_hard_reachability_branch_closed'] is True
    assert value['decision']['old_formal_D_rerun_authorized'] is False
