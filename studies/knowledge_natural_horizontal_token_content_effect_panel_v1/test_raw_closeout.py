import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.closeout_raw import (
    build_closeout,
)

HERE = Path(__file__).resolve().parent


def test_fresh76900_raw_closeout_exact() -> None:
    value = build_closeout()
    assert value == json.loads((HERE / "raw_closeout.json").read_text())
    assert value["source_count"] == value["completed_source_count"] == 32
    assert value["partial_source_count"] == 0
    assert value["world_steps_observed"] == value["world_step_budget"] == 6144
    assert value["independent_unit_count"] == 32
    assert value["formal_invocation_count"] == 1
    assert value["nonempty_stderr_log_count"] == 0
    assert value["automatic_rerun_or_resume"] is False
    assert value["event_sha_scope_defect_observed"] is True
    assert value["all_event_pre_normalization_sha_valid"] is True
    assert value["normalized_event_payload_modified_during_closeout"] is False
    assert value["scientific_assessment_performed"] is False
    assert value["zero_sparse_broad_classification_performed"] is False
    assert value["raw_science_interpreted"] is False
    assert value["next_component"] == (
        "ASSESS_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_PANEL"
    )
