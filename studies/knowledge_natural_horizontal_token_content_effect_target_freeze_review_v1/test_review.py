import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_effect_target_freeze_review_v1.review import (
    build_review,
)

HERE = Path(__file__).resolve().parent


def test_target_freeze_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"] == 18
    assert value["review_contract_passed"] == value["review_contract_total"] == 27
    assert value["fresh_seed_range"] == [76900101, 76900132]
    assert value["fresh_source_count"] == 32
    assert value["world_step_budget"] == 6144
    assert value["simulation_runs"] == value["fresh_scientific_runs"] == 0
    assert value["candidate_jobs_executed"] == 0
    assert value["formal_raw_authorized_after_canonical_only"] is True
