import json
from pathlib import Path

from studies.knowledge_natural_readback_generational_depth_route_alignment_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_review_matches_canonical_artifact() -> None:
    assert build_review() == json.loads((HERE / "review.json").read_text())


def test_route_alignment_contracts() -> None:
    review = build_review()
    assert all(review["source_contracts"].values())
    assert all(review["contracts"].values())
    assert review["simulation_runs"] == 0
    assert review["fresh_scientific_runs"] == 0
    assert review["shared_runtime_change"] is False
    assert review["intervention_authorized"] is False
    assert review["next_component"] == "PREFLIGHT_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER"
