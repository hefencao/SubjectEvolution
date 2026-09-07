from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_preregistration_review_v1.review import (
    build_review,
)

HERE = Path(__file__).resolve().parent


def test_overlap_panel_preregistration_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["contract_passed"] == value["contract_total"]
    assert value["future_design"]["source_count"] == 32
    assert value["future_design"]["maximum_world_steps"] == 6144
    assert value["source_gate"]["threshold"] == 8
    assert value["primary_breadth"]["classification_after_source_gate"] == {
        "ZERO": "0/32",
        "SPARSE": "1..7/32",
        "BROAD": ">=8/32",
    }
    assert value["fresh_identity_selected"] is False
    assert value["simulation_runs"] == 0
    assert value["shared_runtime_change"] is False
