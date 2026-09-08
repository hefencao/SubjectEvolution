import json
from pathlib import Path

from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1.closeout_raw import build_closeout

HERE = Path(__file__).resolve().parent


def test_formal_raw_closeout_exact() -> None:
    value = build_closeout()
    assert value == json.loads((HERE / "raw_closeout.json").read_text())
    assert value["completed_unit_count"] == 272
    assert value["E_unit_count"] == value["F_unit_count"] == 136
    assert value["partial_artifact_count"] == value["invalid_unit_count"] == 0
    assert value["formal_invocation_count"] == 1
    assert value["logical_task_step_calls"] == 37672
    assert value["readout_step_calls"] == 2856
    assert value["all_final_pointer_sha_valid"] is True
    assert value["all_raw_unit_canonical_sha_valid"] is True
    assert value["raw_unit_identity_schedule_exact"] is True
    assert value["readout_key_schedule_exact"] is True
    assert value["scientific_assessment_performed"] is False
    assert value["scientific_distribution_aggregated"] is False
    assert value["D_classification_performed"] is False
    assert value["external_raw_payload_modified_during_closeout"] is False
    assert value["fresh_namespace_permanently_consumed"] is True
    assert value["next_component"].startswith("ASSESS_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE")
