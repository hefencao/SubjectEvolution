from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = (
    ROOT
    / "studies"
    / "d1z_subject_vm_objective_item_trajectory_panel_v1"
    / "analyze_target_switch.py"
)


def _module():
    spec = importlib.util.spec_from_file_location("target_switch_observer", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _report(*, second_target: int, duplicate_join: bool = False) -> dict:
    first_event = {
        "intent_id": 101,
        "entity_id": 7,
    }
    second_event = {
        "intent_id": 102,
        "entity_id": 7,
    }
    if duplicate_join:
        second_event = {"intent_id": 101, "entity_id": 8}
    return {
        "schema": "se-subject-vm-objective-item-trajectory-panel-v1",
        "seed": 92001,
        "tick_records": [
            {
                "tick": 4,
                "candidate_emissions": [
                    {
                        "row": 3,
                        "intent_id": 101,
                        "target_entity_id": 11,
                        "ordinary_route": True,
                        "world_success": False,
                        "cognition_ordinal": 1,
                        "objective_item_parent_id": 0,
                    }
                ],
                "objective_events": [first_event],
            },
            {
                "tick": 5,
                "candidate_emissions": [
                    {
                        "row": 3,
                        "intent_id": 102,
                        "target_entity_id": second_target,
                        "ordinary_route": True,
                        "world_success": True,
                        "cognition_ordinal": 2,
                        "objective_item_parent_id": 91,
                    }
                ],
                "objective_events": [second_event],
            },
        ],
    }


def test_target_switch_requires_stable_proposer_join() -> None:
    module = _module()
    result = module.analyze_report(_report(second_target=12))
    assert result["target_switch_count"] == 1
    assert result["successful_target_switch_count"] == 1
    switch = result["switches"][0]
    assert switch["source_entity_id"] == 7
    assert switch["failure_target_entity_id"] == 11
    assert switch["later_target_entity_id"] == 12


def test_same_target_is_not_a_switch() -> None:
    module = _module()
    result = module.analyze_report(_report(second_target=11))
    assert result["target_switch_count"] == 0
    assert result["targeted_failure_count"] == 1


def test_ambiguous_intent_join_fails_closed() -> None:
    module = _module()
    result = module.analyze_report(_report(second_target=12, duplicate_join=True))
    assert result["target_switch_count"] == 0
    assert result["unjoinable_targeted_candidate_count"] == 1


def test_duplicate_same_entity_intent_is_still_ambiguous() -> None:
    module = _module()
    report = _report(second_target=12)
    report["tick_records"][0]["objective_events"].append(
        {"intent_id": 101, "entity_id": 7}
    )
    result = module.analyze_report(report)
    assert result["target_switch_count"] == 0
    assert result["unjoinable_targeted_candidate_count"] == 1
