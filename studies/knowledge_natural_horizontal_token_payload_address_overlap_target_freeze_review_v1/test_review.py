from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_target_freeze_review_v1.review import (
    TARGET_PATH,
    build_review,
)

HERE = Path(__file__).resolve().parent


def test_overlap_target_freeze_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    target = json.loads(TARGET_PATH.read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["fresh_seed_range"] == [77000101, 77000132]
    assert target["seeds"] == list(range(77000101, 77000133))
    assert target["source_count"] == 32
    assert target["maximum_total_world_steps"] == 6144
    assert target["fresh_identity_selected"] is True
    assert value["candidate_jobs_executed"] == 0
    assert value["simulation_runs"] == 0
    assert value["formal_raw_authorized_after_canonical_only"] is True
