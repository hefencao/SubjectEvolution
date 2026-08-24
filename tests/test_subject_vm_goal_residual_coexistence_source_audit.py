from __future__ import annotations

import ast
import inspect
from dataclasses import fields
from pathlib import Path

from se.subject_vm.entity_relation_working_set import (
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMEntityRelationWorkingSetView,
)
from se.subject_vm.recall_request import (
    SubjectVMCarriedRecallRequest,
    SubjectVMThoughtEventRecallRequest,
)
from se.subject_vm.runtime import SubjectVMRuntime


def _goal_declarations(source: str) -> set[str]:
    tree = ast.parse(source)
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.arg):
            name = node.arg.lower()
            if "goal" in name or "desire" in name:
                names.add(node.arg)
        elif isinstance(node, ast.Name):
            name = node.id.lower()
            if "goal" in name or "desire" in name:
                names.add(node.id)
        elif isinstance(node, ast.Attribute):
            name = node.attr.lower()
            if "goal" in name or "desire" in name:
                names.add(node.attr)
    return names


def test_objective_item_neural_surface_is_neutral_and_sidecar_bounded() -> None:
    source = inspect.getsource(
        SubjectVMEntityRelationWorkingSetView.neural_objective_item_values
    )
    lowered = source.lower()
    for marker in ("present", "feasible", "signed residual", "age", "feedback_valid"):
        assert marker in lowered
    assert "goal" not in lowered
    assert "completion" not in lowered

    view_fields = {field.name for field in fields(SubjectVMEntityRelationWorkingSetView)}
    assert {
        "objective_item_valid",
        "objective_item_residual",
        "objective_item_source_event_ids",
        "objective_item_feedback_valid",
    } <= view_fields
    assert not any("goal" in name.lower() for name in view_fields)


def test_candidate_residual_is_one_shot_and_row_drift_fails_closed() -> None:
    staging = inspect.getsource(SubjectVMRuntime.stage_candidate_residuals)
    activation = inspect.getsource(SubjectVMRuntime.activate)
    assert "one-shot" in staging
    assert "self._staged_candidate_residuals = normalized" in staging
    assert "self._staged_candidate_residuals = None" in activation
    assert "stale residual" in activation
    assert "staged_candidate_residuals = None" in activation


def test_recall_carry_contains_identity_and_address_structure_not_goal_state() -> None:
    carry_fields = {field.name for field in fields(SubjectVMCarriedRecallRequest)}
    request_fields = {field.name for field in fields(SubjectVMThoughtEventRecallRequest)}
    assert {
        "source_tick",
        "entity_ids",
        "subject_ids",
        "source_event_ids",
        "request",
        "carry_serial",
    } <= carry_fields
    assert {"address_entity_ids", "address_relation_event_ids", "excluded_event_ids"} <= request_fields
    assert not any("goal" in name.lower() for name in carry_fields | request_fields)
    assert "semantic Goal" not in inspect.getsource(SubjectVMCarriedRecallRequest)


def test_subject_vm_source_modules_have_no_persistent_goal_owner_declaration() -> None:
    root = Path(__file__).resolve().parents[1]
    paths = (
        root / "src/se/subject_vm/runtime.py",
        root / "src/se/subject_vm/entity_relation_working_set.py",
        root / "src/se/subject_vm/recall_request.py",
        root / "src/se/subject_vm/action_candidate.py",
    )
    declared = set().union(*(_goal_declarations(path.read_text()) for path in paths))
    assert declared == set()
