from __future__ import annotations
from dataclasses import asdict
from typing import Any
import numpy as np

from studies.cognition_hereditary_trace_input_protocol_formation_retention_preflight_v1.instrument import protocol_profile
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1.preflight import _learning_surface

CHECKPOINTS = (0, 2, 4, 8)


def row_profile(storage, row: int) -> dict[str, Any]:
    p = protocol_profile(storage, int(row))
    learning = _learning_surface(storage, int(row))
    protocol = bool(p["protocol_present"])
    fact_ready = bool(learning["fact_feedback_and_eligibility"])
    local = False
    if protocol:
        for node in np.flatnonzero(storage.node_expressed[int(row)]).tolist():
            ip = int(storage.node_input_port[int(row), node])
            tp = int(storage.node_trace_port[int(row), node])
            if (
                87 <= ip <= 110
                and ip - 87 == tp
                and bool(int(storage.node_plasticity_flags[int(row), node]) & 1)
                and abs(float(storage.node_eligibility_gate[int(row), node])) > 1.0e-8
            ):
                local = True
                break
    return {
        "protocol_present": protocol,
        "protocol_coordinates": list(p["protocol_coordinates"]),
        "same_node_protocol_present": bool(p["same_node_protocol_present"]),
        "fact_feedback": bool(learning["fact_causal_feedback"]),
        "any_eligibility": bool(learning["any_eligibility"]),
        "fact_learning_ready": fact_ready,
        "protocol_fact_learning_joint": bool(protocol and fact_ready),
        "protocol_local_eligibility": bool(protocol and local),
    }


def population_snapshot(storage, rows: np.ndarray, generation: int) -> dict[str, Any]:
    normalized = np.asarray(rows, dtype=np.int32)
    profiles = [row_profile(storage, int(row)) for row in normalized.tolist()]
    coordinate_counts = np.zeros(24, dtype=np.int64)
    for profile in profiles:
        for coordinate in profile["protocol_coordinates"]:
            coordinate_counts[int(coordinate)] += 1
    return {
        "generation": int(generation),
        "rows": int(normalized.size),
        "protocol": sum(x["protocol_present"] for x in profiles),
        "same_node_protocol": sum(x["same_node_protocol_present"] for x in profiles),
        "fact_feedback": sum(x["fact_feedback"] for x in profiles),
        "any_eligibility": sum(x["any_eligibility"] for x in profiles),
        "fact_learning_ready": sum(x["fact_learning_ready"] for x in profiles),
        "protocol_fact_learning_joint": sum(x["protocol_fact_learning_joint"] for x in profiles),
        "protocol_local_eligibility": sum(x["protocol_local_eligibility"] for x in profiles),
        "protocol_coordinate_counts": coordinate_counts.astype(int).tolist(),
        "profiles": profiles,
    }


def transition_summary(parent_profiles: list[dict[str, Any]], child_profiles: list[dict[str, Any]]) -> dict[str, int]:
    if len(parent_profiles) != len(child_profiles):
        raise ValueError("parent/child profile lengths differ")
    out = {
        "rows": len(parent_profiles),
        "protocol_retained": 0,
        "protocol_lost": 0,
        "protocol_de_novo": 0,
        "fact_learning_ready_retained": 0,
        "fact_learning_ready_lost": 0,
        "fact_learning_ready_de_novo": 0,
        "joint_retained": 0,
        "joint_lost": 0,
        "joint_de_novo": 0,
    }
    for parent, child in zip(parent_profiles, child_profiles, strict=True):
        pp = bool(parent["protocol_present"]); cp = bool(child["protocol_present"])
        pr = bool(parent["fact_learning_ready"]); cr = bool(child["fact_learning_ready"])
        pj = bool(parent["protocol_fact_learning_joint"]); cj = bool(child["protocol_fact_learning_joint"])
        out["protocol_retained"] += int(pp and cp)
        out["protocol_lost"] += int(pp and not cp)
        out["protocol_de_novo"] += int(not pp and cp)
        out["fact_learning_ready_retained"] += int(pr and cr)
        out["fact_learning_ready_lost"] += int(pr and not cr)
        out["fact_learning_ready_de_novo"] += int(not pr and cr)
        out["joint_retained"] += int(pj and cj)
        out["joint_lost"] += int(pj and not cj)
        out["joint_de_novo"] += int(not pj and cj)
    return out


def accounting_snapshot(runtime) -> dict[str, dict[str, Any]]:
    return {
        "topology": asdict(runtime.topology_evolution_accounting),
        "feedback_ingress": asdict(runtime.feedback_ingress_accounting),
        "feedback_plasticity": asdict(runtime.feedback_plasticity_accounting),
    }


def accounting_delta(before: dict[str, dict[str, Any]], after: dict[str, dict[str, Any]]) -> dict[str, dict[str, float | int]]:
    out: dict[str, dict[str, float | int]] = {}
    for owner in before:
        delta: dict[str, float | int] = {}
        for key, old in before[owner].items():
            new = after[owner][key]
            if isinstance(old, bool) or not isinstance(old, (int, float)) or not isinstance(new, (int, float)):
                continue
            value = new - old
            delta[key] = int(value) if isinstance(old, int) and isinstance(new, int) else float(value)
        out[owner] = delta
    return out


def generation_entity_ids(generation: int, lineages: int, *, entity_base: int, subject_base: int) -> tuple[np.ndarray, np.ndarray]:
    offset = int(generation) * int(lineages)
    return (
        np.arange(int(entity_base) + offset, int(entity_base) + offset + int(lineages), dtype=np.uint64),
        np.arange(int(subject_base) + offset, int(subject_base) + offset + int(lineages), dtype=np.uint64),
    )


def advance_generation(
    runtime,
    *,
    parent_rows: np.ndarray,
    child_rows: np.ndarray,
    entity_ids: np.ndarray,
    subject_ids: np.ndarray,
    child_entities: np.ndarray,
    child_subjects: np.ndarray,
    generation: int,
) -> tuple[dict[str, Any], dict[str, Any]]:
    parents = np.asarray(parent_rows, dtype=np.int32)
    children = np.asarray(child_rows, dtype=np.int32)
    if parents.shape != children.shape or parents.shape != child_entities.shape or parents.shape != child_subjects.shape:
        raise ValueError("generation arrays must align")
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    parent_snapshot = population_snapshot(storage, parents, int(generation) - 1)
    before = accounting_snapshot(runtime)
    entity_ids[children] = np.asarray(child_entities, dtype=np.uint64)
    subject_ids[children] = np.asarray(child_subjects, dtype=np.uint64)
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    after = accounting_snapshot(runtime)
    child_snapshot = population_snapshot(storage, children, int(generation))
    transition = transition_summary(parent_snapshot["profiles"], child_snapshot["profiles"])
    runtime.release_deaths(parents, entity_ids.copy(), subject_ids.copy())
    occupied = np.flatnonzero(storage.occupied)
    if not np.array_equal(occupied, children):
        raise RuntimeError("generation buffer occupancy drift")
    if not np.array_equal(storage.owner_entity_id[children], child_entities):
        raise RuntimeError("child entity identity drift")
    if not np.array_equal(storage.owner_subject_id[children], child_subjects):
        raise RuntimeError("child subject identity drift")
    return child_snapshot, {
        "generation": int(generation),
        "transition": transition,
        "accounting_delta": accounting_delta(before, after),
    }
