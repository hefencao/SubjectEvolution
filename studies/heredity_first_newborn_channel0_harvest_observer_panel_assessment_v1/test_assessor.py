import json
from pathlib import Path

from studies.heredity_first_newborn_channel0_harvest_observer_panel_assessment_v1.assessor import build_assessment

HERE = Path(__file__).resolve().parent


def test_assessment_matches_artifact_and_frozen_denominator() -> None:
    assessment = build_assessment()
    assert assessment == json.loads((HERE / "assessment.json").read_text())
    assert assessment["source_fact_passed"] == assessment["source_fact_total"] == 11
    all32 = assessment["all32"]
    assert all32["source_count"] == 32
    assert all32["harvest_event_count"] == 122
    assert all32["realized_selected0"] == 36
    assert all32["actual_gathered0_positive_events"] == 36
    assert all32["all_keyed_reconstruction_exact"] is True
    assert assessment["simulation_runs"] == 0
    assert assessment["raw_mutation"] is False
    assert assessment["scientific_replay_runs"] == 0
    assert assessment["intervention_authorized"] is False
    assert assessment["knowledge_readback_claim_authorized"] is False
    assert assessment["next_component"] == "REVIEW_GENERIC_FIRST_NEWBORN_CHANNEL0_OBSERVER_MIXED_OWNER_ROUTE_HARD_STOP"
