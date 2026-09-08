from __future__ import annotations

import json
from pathlib import Path

from studies.cognition_subject_vm_post86d_structural_to_functional_cohistory_review_v1 import review


def test_v0851_structural_to_functional_source_review_is_exact() -> None:
    actual = review.build_review()
    review.validate_review(actual)
    frozen = json.loads((Path(__file__).resolve().parent / "review.json").read_text(encoding="utf-8"))
    assert actual == frozen
