from __future__ import annotations

import json

from studies.knowledge_compositional_donor_generic_feedback_address_search_support_review_v1.review import (
    OUT,
    canonical_sha256,
    validate_review,
)


def test_frozen_review_artifact() -> None:
    value = json.loads(OUT.read_text(encoding="utf-8"))
    body = dict(value)
    expected = body.pop("canonical_sha256")
    assert canonical_sha256(body) == expected
    validate_review(value)
    assert value["joint_supply_diagnostic"]["same_birth_joint_indices"] == []
    assert value["selected_next"]["descendants_per_source"] == 8192
