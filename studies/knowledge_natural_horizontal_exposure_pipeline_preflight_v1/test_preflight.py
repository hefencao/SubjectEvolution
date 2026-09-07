import json
from pathlib import Path

from studies.knowledge_natural_horizontal_exposure_pipeline_preflight_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_exposure_pipeline_preflight() -> None:
    result = build_preflight()
    assert result == json.loads((HERE / "preflight.json").read_text())
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 32
    assert result["baseline_record_sha256"] == result["observed_record_sha256"]
    assert result["baseline_harness"]["all_width111"] is True
    assert result["observed_harness"]["all_width111"] is True
    assert result["baseline_harness"]["standing_owner_values"] == [0.75]
    assert result["baseline_harness"]["ecological_owner_values"] == [0.01]
    summary = result["layered_summary"]
    assert summary["graph_call_count"] == 192
    assert summary["signal_commit_call_count"] == summary["freeze_call_count"]
    assert summary["delivery_call_count"] == 192
    assert summary["receive_call_count"] == 192
    assert summary["L5_receiver_commits"] == summary["L5_ingress_rows"]
    assert result["fresh_identity_selected"] is False
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["next_component"] == "PREREGISTER_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_EXPOSURE_PANEL"
