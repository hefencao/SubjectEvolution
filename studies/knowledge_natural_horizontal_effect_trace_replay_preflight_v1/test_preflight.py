import json
from pathlib import Path

from studies.knowledge_natural_horizontal_effect_trace_replay_preflight_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_effect_trace_replay_preflight_exact() -> None:
    value = build_preflight()
    assert value == json.loads((HERE / "preflight.json").read_text())
    assert value["mechanical_contract_passed"] == value["mechanical_contract_total"] == 26
    assert value["baseline_record_sha256"] == value["observed_record_sha256"]
    assert value["natural_l7_source_count"] == 2
    assert value["followup_available_count"] == 2
    assert value["followup_censored_count"] == 0
    assert value["capture_count"] == 8
    assert value["world_capture_count"] == 4
    assert value["internal_capture_count"] == 4
    assert all(row["followup_tick"] == row["tick"] + 1 for row in value["source_results"])
    assert all(row["followup_pre_matches_actual_source_final"] for row in value["source_results"])
    assert all(entry is None for entry in value["pregraph_first_changed_by_source"].values())
    assert value["simulation_runs"] == 2
    assert value["fresh_scientific_runs"] == 0
    assert value["consumed_760_reruns"] == 0
    assert value["shared_runtime_change"] is False
    assert value["natural_effect_qualification"] is False
    assert value["next_component"] == "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_EPISTEMIC_EFFECT_PANEL_PREREGISTRATION"
