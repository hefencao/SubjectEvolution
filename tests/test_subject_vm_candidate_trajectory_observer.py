from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ANALYZER = (
    ROOT
    / "studies"
    / "d1z_subject_vm_objective_item_trajectory_panel_v1"
    / "analyze_candidate_trajectory.py"
)


def _module():
    spec = importlib.util.spec_from_file_location("candidate_trajectory_observer", ANALYZER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _record(*, include_later_event: bool = True) -> dict:
    events = [
        {
            "intent_id": 11,
            "policy_intent_id": 11,
            "entity_id": 101,
        }
    ]
    candidates = [
        {
            "row": 0,
            "action_id": 4,
            "target_entity_id": 201,
            "cognition_ordinal": 1,
            "policy_intent_id": 11,
            "intent_id": 11,
            "ordinary_route": False,
            "world_success": None,
            "target_entity_present_after_step": None,
        }
    ]
    residuals = [
        {
            "row": 0,
            "action_id": 4,
            "target_entity_id": 201,
            "cognition_ordinal": 1,
            "residual": -0.5,
            "feasible": False,
        }
    ]
    if include_later_event:
        events.append(
            {
                "intent_id": 22,
                "policy_intent_id": 22,
                "entity_id": 101,
            }
        )
        candidates.append(
            {
                "row": 0,
                "action_id": 4,
                "target_entity_id": 202,
                "cognition_ordinal": 1,
                "policy_intent_id": 22,
                "intent_id": 22,
                "ordinary_route": False,
                "world_success": None,
                "target_entity_present_after_step": None,
            }
        )
        residuals.append(
            {
                "row": 0,
                "action_id": 4,
                "target_entity_id": 202,
                "cognition_ordinal": 1,
                "residual": 0.2,
                "feasible": True,
            }
        )
    return {
        "schema": "se-subject-vm-objective-item-trajectory-panel-v1",
        "seed": 1,
        "tick": 2 if include_later_event else 1,
        "objective_events": events,
        "candidate_emissions": candidates,
        "pre_mask_residuals": residuals,
    }


def test_candidate_trajectory_uses_exact_provenance_and_keeps_negative_transition():
    module = _module()
    first = _record(include_later_event=False)
    second = _record(include_later_event=True)
    # Keep only the second tick's candidate; the helper's first item is the
    # same proposer seed used to construct the synthetic record.
    second["objective_events"] = [second["objective_events"][1]]
    second["candidate_emissions"] = [second["candidate_emissions"][1]]
    second["pre_mask_residuals"] = [second["pre_mask_residuals"][1]]
    # The observer accepts one frozen report containing its tick records.
    second["tick_records"] = [first, second]
    result = module.analyze_report(second)
    assert result["identity_bound_targeted_candidate_count"] == 2
    assert result["negative_residual_to_different_target_count"] == 1
    assert result["target_transition_count"] == 1


def test_candidate_trajectory_drops_missing_intent_instead_of_using_row():
    module = _module()
    record = _record(include_later_event=False)
    record["candidate_emissions"][0]["policy_intent_id"] = 999
    result = module.analyze_report(record)
    assert result["identity_bound_targeted_candidate_count"] == 0
    assert result["identity_unjoinable_targeted_candidate_count"] == 1


def test_candidate_trajectory_accepts_nonordinary_candidate_without_selector():
    module = _module()
    record = _record(include_later_event=False)
    result = module.analyze_report(record)
    assert result["identity_bound_targeted_candidate_count"] == 1
    assert result["ordinary_failure_to_different_target_count"] == 0


def test_candidate_trajectory_distinguishes_absent_residual_sidecar():
    module = _module()
    record = _record(include_later_event=False)
    record["pre_mask_residuals"] = []
    result = module.analyze_report(record)
    assert result["residual_unavailable_targeted_candidate_count"] == 1
    assert result["residual_unavailable_reason_counts"] == {
        "sidecar_absent": 1,
        "key_missing": 0,
        "target_mismatch": 0,
        "key_ambiguous": 0,
    }


def test_candidate_trajectory_distinguishes_target_mismatch_and_ambiguous_key():
    module = _module()
    record = _record(include_later_event=False)
    record["pre_mask_residuals"][0]["target_entity_id"] = 999
    result = module.analyze_report(record)
    assert result["residual_unavailable_reason_counts"] == {
        "sidecar_absent": 0,
        "key_missing": 0,
        "target_mismatch": 1,
        "key_ambiguous": 0,
    }

    ambiguous = _record(include_later_event=False)
    ambiguous["pre_mask_residuals"].append(
        dict(ambiguous["pre_mask_residuals"][0])
    )
    result = module.analyze_report(ambiguous)
    assert result["residual_unavailable_reason_counts"] == {
        "sidecar_absent": 0,
        "key_missing": 0,
        "target_mismatch": 0,
        "key_ambiguous": 1,
    }


def test_candidate_trajectory_joins_exact_relation_bridge_only():
    module = _module()
    first = _record(include_later_event=False)
    second = _record(include_later_event=True)
    second["objective_events"] = [second["objective_events"][1]]
    second["candidate_emissions"] = [second["candidate_emissions"][1]]
    second["pre_mask_residuals"] = [second["pre_mask_residuals"][1]]
    first["working_set_relations"] = [
        {
            "row": 0,
            "event_id": 77,
            "event_tick": 1,
            "source_entity_id": 201,
            "target_entity_id": 202,
        }
    ]
    second["working_set_relations"] = []
    second["tick_records"] = [first, second]
    result = module.analyze_report(second)
    assert result["relation_bound_targeted_candidate_count"] == 1
    assert result["relation_bridge_transition_count"] == 1
    assert result["transitions"][0]["relation_bridge_observed"] is True

    mismatch = _record(include_later_event=False)
    mismatch["working_set_relations"] = [
        {
            "row": 1,
            "event_id": 78,
            "event_tick": 1,
            "source_entity_id": 201,
            "target_entity_id": 202,
        }
    ]
    result = module.analyze_report(mismatch)
    assert result["relation_bound_targeted_candidate_count"] == 0
    assert result["relation_bridge_transition_count"] == 0


def test_candidate_trajectory_separates_lifecycle_marked_residual_absence():
    module = _module()
    record = _record(include_later_event=False)
    record["pre_mask_residuals"] = []
    record["birth_count"] = 1
    record["death_count"] = 0
    record["residual_stage_presence"] = {
        "available": False,
        "count": 0,
        "absence_reason": "lifecycle_marked_absent",
    }
    result = module.analyze_report(record)
    assert result["residual_unavailable_reason_counts"] == {
        "sidecar_absent": 0,
        "key_missing": 0,
        "target_mismatch": 0,
        "key_ambiguous": 0,
    }
    assert result["residual_unavailable_context_counts"] == {
        "lifecycle_marked_absent": 1,
        "unknown_absence": 0,
    }


def test_candidate_trajectory_old_reports_without_relation_or_lifecycle_remain_compatible():
    module = _module()
    result = module.analyze_report(_record(include_later_event=False))
    assert result["relation_bound_targeted_candidate_count"] == 0
    assert result["residual_unavailable_context_counts"] == {
        "lifecycle_marked_absent": 0,
        "unknown_absence": 0,
    }
