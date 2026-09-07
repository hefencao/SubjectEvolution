import json
from pathlib import Path

from studies.knowledge_natural_horizontal_exposure_panel_design_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_exposure_panel_design_review() -> None:
    result = build_review()
    assert result == json.loads((HERE / "review.json").read_text())
    assert result["source_fact_passed"] == result["source_fact_total"] == 10
    assert result["contract_passed"] == result["contract_total"] == 16
    assert result["selected_source_unit"] == "FULL_EXACT_F1_SEED_TRAJECTORY"
    assert result["source_count"] == 32
    assert result["phase_steps_per_source"] == 192
    assert result["maximum_world_step_budget"] == 6144
    assert result["breadth_floor"] == 8
    assert result["fresh_identity_selected"] is False
    assert result["fresh_execution_authorized"] is False
    assert result["simulation_runs"] == 0
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["next_component"] == "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_EXPOSURE_PANEL_PIPELINE"
