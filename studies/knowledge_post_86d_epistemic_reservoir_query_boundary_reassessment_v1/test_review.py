from studies.knowledge_post_86d_epistemic_reservoir_query_boundary_reassessment_v1.review import build_review


def test_all_source_facts_pass() -> None:
    review = build_review()
    assert review["source_facts_passed"] == review["source_facts_total"] == 10


def test_v0634_direct_preflight_is_blocked() -> None:
    review = build_review()
    conclusions = review["conclusions"]
    assert conclusions["later_reservoir_readback_problem_remains_real"] is True
    assert conclusions["v0634_content_query_is_role_neutral"] is False
    assert conclusions["v0634_query_is_actuator_address_orthogonal"] is False
    assert conclusions["v0634_external_request_is_independent_of_local_query_content"] is False
    assert conclusions["v0634_lowest_copy_id_tie_is_age_neutral"] is False
    assert conclusions["v0634_mechanical_preflight_should_remain_next"] is False


def test_next_action_is_nonaliased_architecture_review() -> None:
    review = build_review()
    assert review["conclusions"]["next_action"] == (
        "REVIEW_POST_86D_EPISTEMIC_RESERVOIR_NONALIASED_READBACK_ARCHITECTURES"
    )
    assert "ORIGINAL_PREFLIGHT_BLOCKED" in review["classification"]
