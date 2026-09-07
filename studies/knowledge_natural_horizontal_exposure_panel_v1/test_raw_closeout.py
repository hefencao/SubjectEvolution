import json
from pathlib import Path

from studies.knowledge_natural_horizontal_exposure_panel_v1.closeout_raw import build_closeout

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_raw_closeout_exact() -> None:
    value = build_closeout()
    assert value == json.loads((HERE / "raw_closeout.json").read_text())
    assert value["source_count"] == value["completed_source_count"] == 32
    assert value["partial_source_count"] == 0
    assert value["world_steps_observed"] == value["world_step_budget"] == 6144
    assert value["formal_invocation_count"] == 1
    assert value["nonempty_stderr_log_count"] == 0
    assert value["scientific_assessment_performed"] is False
    assert value["breadth_classification_performed"] is False
    assert value["bottleneck_classification_performed"] is False
    assert value["science_payload_interpreted"] is False
    assert value["automatic_resume_rerun_overwrite"] is False
    assert value["next_component"] == "ASSESS_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_EXPOSURE_PANEL"
