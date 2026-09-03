"""Study-local SubjectVM structural-composition cut for mechanical preflight.

This module is not imported by production runtime. It consumes only already-
committed joint-birth provenance and a tick-start snapshot of all alive entity
structures. It never chooses a mate/event from heredity and never edits BODY,
parentage, ancestry, action resolution or physical settlement.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import numpy as np

from se.evolution.lifecycle import BirthAllocationPlan, joint_reproduction_birth_request_indices


@dataclass(frozen=True)
class JointNewbornCutBinding:
    birth_request_index: int
    child_row: int
    child_entity_id: int
    compatibility_carrier_entity_id: int


def snapshot_alive_structures(simulation: Any) -> dict[int, dict[str, np.ndarray]]:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage is required")
    entities = simulation.entities
    result: dict[int, dict[str, np.ndarray]] = {}
    for row in np.flatnonzero(entities.alive).astype(np.int32).tolist():
        entity_id = int(entities.entity_id[row])
        if entity_id <= 0 or entity_id in result:
            raise ValueError("alive structural snapshot requires unique positive entity IDs")
        result[entity_id] = {
            name: np.asarray(getattr(storage, name)[row]).copy()
            for name in storage.structural_array_names()
        }
    return result


def joint_newborn_cut_bindings(allocation: BirthAllocationPlan) -> tuple[JointNewbornCutBinding, ...]:
    joint = allocation.requests.joint_participation
    if joint is None:
        return ()
    request_indices = joint_reproduction_birth_request_indices(
        joint, expected_birth_count=allocation.size
    )
    if request_indices.size != int(joint.size):
        raise ValueError("joint cut binding size drift")
    carriers = np.asarray(joint.compatibility_carrier_entity_ids, dtype=np.uint64)
    slots = np.asarray(allocation.slots, dtype=np.int32)
    offspring = np.asarray(allocation.offspring_entity_ids, dtype=np.uint64)
    return tuple(
        JointNewbornCutBinding(
            birth_request_index=int(request_index),
            child_row=int(slots[int(request_index)]),
            child_entity_id=int(offspring[int(request_index)]),
            compatibility_carrier_entity_id=int(carriers[joint_index]),
        )
        for joint_index, request_index in enumerate(request_indices.tolist())
    )


def apply_joint_newborn_structural_neutralization(
    simulation: Any,
    *,
    prebirth_structures_by_entity_id: dict[int, dict[str, np.ndarray]],
) -> dict[str, Any]:
    """Replace only committed joint-newborn structural arrays from carrier snapshots."""
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage is required")
    allocation = simulation.last_birth_allocation
    bindings = joint_newborn_cut_bindings(allocation)
    structural_names = tuple(storage.structural_array_names())
    applied: list[dict[str, int]] = []
    for binding in bindings:
        if int(simulation.entities.entity_id[binding.child_row]) != binding.child_entity_id:
            raise ValueError("joint cut child identity drift")
        snapshot = prebirth_structures_by_entity_id.get(binding.compatibility_carrier_entity_id)
        if snapshot is None:
            raise ValueError("joint cut compatibility carrier missing from pre-birth snapshot")
        if set(snapshot) != set(structural_names):
            raise ValueError("joint cut structural snapshot surface drift")
        for name in structural_names:
            target = getattr(storage, name)
            source = np.asarray(snapshot[name])
            if target[binding.child_row].shape != source.shape or target[binding.child_row].dtype != source.dtype:
                raise ValueError(f"joint cut structural shape/dtype drift: {name}")
            target[binding.child_row] = source
        applied.append(
            {
                "birth_request_index": binding.birth_request_index,
                "child_row": binding.child_row,
                "child_entity_id": binding.child_entity_id,
                "compatibility_carrier_entity_id": binding.compatibility_carrier_entity_id,
            }
        )
    storage.validate_internal()
    return {
        "joint_newborn_count": len(bindings),
        "applied_count": len(applied),
        "singleton_birth_count": int(allocation.size) - len(bindings),
        "applied": applied,
        "structural_array_names": list(structural_names),
    }


__all__ = [
    "JointNewbornCutBinding",
    "apply_joint_newborn_structural_neutralization",
    "joint_newborn_cut_bindings",
    "snapshot_alive_structures",
]
