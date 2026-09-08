from __future__ import annotations

from studies.knowledge_compositional_donor_share_feedback_address_correspondence_review_v1.review import (
    build_review,
    validate_review,
)


def test_review_contract() -> None:
    value = build_review()
    validate_review(value)
    assert value["settlement_correspondence"]["ordinary_settlement_feedback_port"] == 25
    assert value["settlement_correspondence"]["native_fact_feedback_port"] == 20
    assert value["next_component"] == "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_SHARE_FEEDBACK_ADDRESS_CORRESPONDENCE_COUNTERFACTUAL"
