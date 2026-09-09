from __future__ import annotations

import json
from pathlib import Path

from studies.cognition_operation_codebook_dynamic_parameter_choice_review_v1.review import build_review, validate_review
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent


def test_review_is_reproducible_and_closed() -> None:
    tracked = json.loads((HERE / "review.json").read_text(encoding="utf-8"))
    rebuilt = build_review()
    validate_review(rebuilt)
    assert tracked == rebuilt
    body = dict(tracked); expected = body.pop("canonical_sha256")
    assert canonical_sha256(body) == expected
    assert tracked["owner_audit"]["ORDINARY_ACTION_POLICY"]["generic_categorical_discretization"] is True
    assert tracked["owner_audit"]["OBJECTIVE_ITEM"]["current_graph_reads_candidate_context"] is False
    assert tracked["decision"]["mechanism_admission"] == "DESIGN_ONLY"
    assert tracked["decision"]["shared_runtime_change_authorized"] is False
