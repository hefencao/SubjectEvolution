"""Run one frozen integrated Selection primary arm and raw mediation sidecars only."""
from __future__ import annotations

import argparse
import copy
from dataclasses import replace
import hashlib
import importlib.util
import json
import pickle
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

from se.policy import Action
from se.runtime.reproduction import reproduction_energy_requirement
from se.random_api import RandomContext, Stream, categorical_from_logits_with_trace
from se.runtime.sim import Simulation
from se.subject_vm import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
)
from se.subject_vm import runtime as subject_vm_runtime_module
from contract import (
    ARM_SCHEMA, ASSIGNMENTS, BLOCKS, BRANCH_SCHEMA, BRANCH_SCHEDULE_SEEDS, CELLS, INITIAL_ENTITIES, MAX_ENTITIES,
    PANEL_TICKS, POLICY_DECISION_ELIGIBILITY_SCHEMA, FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA, PREINTENT_ENTITY_ARRAY_FIELDS, PREINTENT_ENTITY_SCALAR_FIELDS,
    PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS, PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS,
    PREINTENT_PROJECTION_SCHEMA, PREINTENT_SOCIAL_ARRAY_FIELDS, PREINTENT_SOCIAL_SCALAR_FIELDS,
    RESULT_SUBDIR, STATIC, STATIC_AFFORDANCE_SCHEMA, THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS,
    block_by_id, heredity_on, materialize_panel_arrays, mediation_pair_ordinals_for_arm,
    panel_descriptor_sha, selected_panel_descriptors, structure_pairs, verify_target, differing_intent_owners,
)

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
SPEC = importlib.util.spec_from_file_location("integrated_selection_natural_base", BASE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load natural trajectory observer")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)

LEARNED_ARRAYS = ("node_learned_bias_delta", "edge_learned_forward_gate_delta")
EPS = 1e-12
CAPTURE_L1_RTOL = 1e-5
CAPTURE_L1_ATOL = 1e-7


def _report_provenance() -> dict[str, Any]:
    return {"static_affordance_schema": STATIC_AFFORDANCE_SCHEMA}


def _close_sim(sim: Any | None) -> None:
    if sim is None:
        return
    for owner in (getattr(sim, "knowledge", None), getattr(sim, "evolution_progress", None), getattr(sim, "metrics", None)):
        close = getattr(owner, "close", None)
        if callable(close):
            close()


def close_simulations(simulations: tuple[Any | None, ...]) -> None:
    first_error: BaseException | None = None
    for sim in simulations:
        try:
            _close_sim(sim)
        except BaseException as exc:
            if first_error is None:
                first_error = exc
    if first_error is not None:
        raise first_error


def finalize_arm_directory(*, partial: Path, final: Path, simulations: tuple[Any | None, ...]) -> None:
    if not partial.is_dir():
        raise FileNotFoundError(f"partial arm directory missing: {partial}")
    if final.exists():
        raise FileExistsError(f"final arm directory already exists: {final}")
    close_simulations(simulations)
    partial.rename(final)


def _subject_config()->Any:
    cfg=BASE.subject_vm_config()
    cfg=replace(
        cfg,
        inherit_structure_on_birth=True,
        thought_event=replace(cfg.thought_event,capacity_per_subject=THOUGHT_EVENT_CAPACITY,retention_ticks=THOUGHT_EVENT_RETENTION_TICKS),
        eligibility=replace(
            cfg.eligibility,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
        ),
        feedback_plasticity=replace(
            cfg.feedback_plasticity,
            eligibility_source_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
        ),
    )
    if not cfg.feedback_plasticity.enabled: raise RuntimeError('ordinary feedback plasticity must remain enabled')
    if cfg.eligibility.policy_decision_schema != POLICY_DECISION_ELIGIBILITY_SCHEMA: raise RuntimeError('sampled-policy decision eligibility schema drift')
    if cfg.feedback_plasticity.eligibility_source_schema != FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA: raise RuntimeError('sampled-policy feedback-plasticity source drift')
    if cfg.feedback_plasticity.emission_credit_binding_enabled or cfg.feedback_plasticity.emission_carrier_consumption_enabled: raise RuntimeError('sampled-policy diagnostic requires E6 binding/consumption disabled')
    if cfg.feedback_plasticity.physical_cost.enabled: raise RuntimeError('sampled-policy diagnostic keeps feedback-plasticity physical-cost boundary')
    if cfg.topology_evolution.enabled or cfg.feedback_ingress.evolution.enabled or cfg.feedback_plasticity.evolution.enabled: raise RuntimeError('mutation evolution must remain disabled')
    return cfg


def _sha(chunks: list[bytes]) -> str:
    return hashlib.sha256(b"".join(chunks)).hexdigest()


def _sha_pickle(value: Any) -> str:
    return hashlib.sha256(pickle.dumps(value, protocol=5)).hexdigest()


def _full_semantic_sha(sim: Any) -> str:
    return _sha_pickle(sim._full_checkpoint_state())


def _host_copy(value: Any) -> np.ndarray:
    return np.ascontiguousarray(np.asarray(value)).copy()


def preintent_world_body_projection(sim: Any) -> dict[str, Any]:
    entities = sim.entities
    entity_state = {name: _host_copy(getattr(entities, name)) for name in PREINTENT_ENTITY_ARRAY_FIELDS}
    for name in PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS:
        if hasattr(entities, name):
            entity_state[name] = _host_copy(getattr(entities, name))
    for name in PREINTENT_ENTITY_SCALAR_FIELDS:
        value = getattr(entities, name)
        entity_state[name] = tuple(int(x) for x in value) if name == "free_slots" else int(value)
    spatial = sim.spatial
    spatial_state = {
        "grid_x": int(spatial.grid_x), "grid_y": int(spatial.grid_y), "width": float(spatial.width), "height": float(spatial.height), "periodic": bool(spatial.periodic),
        "sorted_entity_indices": _host_copy(spatial.backend.to_numpy(spatial.sorted_entity_indices)),
        "cell_starts": _host_copy(spatial.backend.to_numpy(spatial.cell_starts)), "cell_sizes": _host_copy(spatial.backend.to_numpy(spatial.cell_sizes)),
        "entity_cells": _host_copy(spatial.backend.to_numpy(spatial.entity_cells)),
    }
    social = sim.social
    social_state = {name: _host_copy(getattr(social, name)) for name in PREINTENT_SOCIAL_ARRAY_FIELDS}
    social_state.update({name: copy.deepcopy(getattr(social, name)) for name in PREINTENT_SOCIAL_SCALAR_FIELDS})
    return {
        "schema": PREINTENT_PROJECTION_SCHEMA, "tick": int(sim.tick), "entities": entity_state,
        "environment": copy.deepcopy(sim.environment), "information": copy.deepcopy(sim.information),
        "signal_scheduler": copy.deepcopy(sim.signal_scheduler), "spatial": spatial_state,
        "social": social_state, "subjects": copy.deepcopy(sim.subjects),
    }


def _preintent_world_body_sha(sim: Any) -> str:
    return _sha_pickle(preintent_world_body_projection(sim))


def _masked_full_sha(sim: Any) -> str:
    state = sim._full_checkpoint_state()
    svm = state.get("subject_vm")
    if isinstance(svm, dict):
        storage = svm.get("storage")
        if isinstance(storage, dict):
            arrays = storage.get("arrays")
            if isinstance(arrays, dict):
                for name in LEARNED_ARRAYS:
                    if name in arrays:
                        arrays[name] = np.zeros_like(np.asarray(arrays[name]))
    return _sha_pickle(state)


def _world_identity(sim: Simulation) -> str:
    e = sim.entities
    return _sha([np.asarray(getattr(e, n)).tobytes() for n in ("entity_id", "lineage_id", "alive", "x", "y", "energy", "integrity", "fertility", "generation", "genotype")])


def _snapshot(storage: Any, rows: np.ndarray) -> dict[str, np.ndarray]:
    return {name: np.asarray(getattr(storage, name)[rows]).copy() for name in storage.structural_array_names()}


def _hash_row(storage: Any, row: int) -> str:
    return _sha([np.asarray(getattr(storage, name)[row]).tobytes() for name in storage.structural_array_names()])


def _learned(storage: Any, row: int) -> float:
    return float(np.abs(storage.node_learned_bias_delta[row]).sum(dtype=np.float64) + np.abs(storage.edge_learned_forward_gate_delta[row]).sum(dtype=np.float64))


def _row_nonstructural_hash(storage: Any, row: int) -> str:
    structural = set(storage.structural_array_names())
    chunks: list[bytes] = []
    for name, value in sorted(vars(storage).items()):
        if name in structural or not isinstance(value, np.ndarray) or value.ndim < 1 or int(value.shape[0]) != int(storage.entity_capacity):
            continue
        chunks.extend((name.encode(), np.asarray(value[row]).tobytes()))
    return _sha(chunks)


def _entity_row_hash(entities: Any, row: int) -> str:
    chunks: list[bytes] = []
    capacity = int(entities.alive.size)
    for name, value in sorted(vars(entities).items()):
        if not isinstance(value, np.ndarray) or value.ndim < 1 or int(value.shape[0]) != capacity:
            continue
        chunks.extend((name.encode(), np.asarray(value[row]).tobytes()))
    return _sha(chunks)


def assignment_indices(seed: int, assignment: str) -> list[int]:
    if assignment not in ASSIGNMENTS:
        raise ValueError(assignment)
    p = np.random.default_rng(int(seed)).permutation(INITIAL_ENTITIES).astype(np.int32).tolist()
    if assignment == "A":
        return [int(x) for x in p]
    q = list(map(int, p)); pos = {s: i for i, s in enumerate(q)}
    for a, b in structure_pairs():
        ia, ib = pos[a], pos[b]
        q[ia], q[ib] = q[ib], q[ia]
        pos[a], pos[b] = ib, ia
    return q


def reciprocal_ok(a: list[int], b: list[int]) -> bool:
    if sorted(a) != list(range(INITIAL_ENTITIES)) or sorted(b) != list(range(INITIAL_ENTITIES)):
        return False
    posa = {s: i for i, s in enumerate(a)}; posb = {s: i for i, s in enumerate(b)}
    return all(posb[x] == posa[y] and posb[y] == posa[x] for x, y in structure_pairs())


def replacement_index(*, child_entity_id: int, replacement_seed: int, parent_structure_index: int) -> int:
    if not 0 <= parent_structure_index < INITIAL_ENTITIES:
        raise ValueError("parent structure index")
    digest = hashlib.sha256(f"{int(replacement_seed)}:{int(child_entity_id)}".encode()).digest()
    rank = int.from_bytes(digest[:8], "little") % (INITIAL_ENTITIES - 1)
    return int(rank if rank < parent_structure_index else rank + 1)


def _apply_structure(storage: Any, row: int, panel: dict[str, np.ndarray], index: int) -> None:
    for name, values in panel.items():
        getattr(storage, name)[int(row)] = values[int(index)]


def _inc(values: dict[str, int], key: int, value: int = 1) -> None:
    values[str(int(key))] = values.get(str(int(key)), 0) + int(value)


def _owner_key(entity_id: int, subject_id: int) -> str:
    return f"{int(entity_id)}:{int(subject_id)}"


def _find_owner_row(storage: Any, entity_id: int, subject_id: int) -> int | None:
    rows = np.flatnonzero(
        np.asarray(storage.occupied, dtype=bool)
        & (np.asarray(storage.owner_entity_id, dtype=np.uint64) == np.uint64(entity_id))
        & (np.asarray(storage.owner_subject_id, dtype=np.uint64) == np.uint64(subject_id))
    )
    if rows.size > 1:
        raise RuntimeError("stable SubjectVM owner mapped to multiple rows")
    return None if rows.size == 0 else int(rows[0])


def _feedback_plasticity_accounting_snapshot(sim: Any) -> dict[str, Any]:
    acc = sim.subject_vm.feedback_plasticity_accounting
    return {"updated_nodes": int(acc.updated_nodes), "updated_edges": int(acc.updated_edges), "total_applied_l1_delta": float(acc.total_applied_l1_delta)}


def _feedback_plasticity_accounting_delta(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    nodes = int(after["updated_nodes"]) - int(before["updated_nodes"])
    edges = int(after["updated_edges"]) - int(before["updated_edges"])
    l1 = float(after["total_applied_l1_delta"]) - float(before["total_applied_l1_delta"])
    if nodes < 0 or edges < 0 or l1 < -EPS:
        raise RuntimeError("cumulative feedback-plasticity accounting regressed")
    l1 = max(0.0, l1)
    return {"updated_nodes": nodes, "updated_edges": edges, "applied_l1_delta": l1, "write_occurred": bool(nodes > 0 or edges > 0 or l1 > EPS)}


def _capture_activation_prestate(
    sim: Any,
    storage: Any,
    rows: np.ndarray,
    *,
    current_index_by_entity: dict[int, int],
    treatment_by_lineage: dict[str, int],
    panel_hashes: list[str],
) -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
    entities = sim.entities
    for row in np.asarray(rows, dtype=np.int32).tolist():
        if not bool(storage.occupied[row]):
            raise RuntimeError("ordinary feedback-plasticity activation row is not occupied")
        eid = int(storage.owner_entity_id[row]); sid = int(storage.owner_subject_id[row])
        if not bool(entities.alive[row]) or int(entities.entity_id[row]) != eid or int(entities.primary_subject_id[row]) != sid:
            raise RuntimeError("ordinary feedback-plasticity activation owner/world identity mismatch")
        lineage = int(entities.lineage_id[row]); current = current_index_by_entity.get(eid); treatment = treatment_by_lineage.get(str(lineage))
        if current is None or treatment is None:
            raise RuntimeError("ordinary feedback-plasticity activation owner missing structure identity")
        if not 0 <= int(current) < len(panel_hashes):
            raise RuntimeError("ordinary feedback-plasticity activation structure index out of range")
        structure_hash = _hash_row(storage, row)
        result[int(row)] = {
            "entity_id": eid,
            "subject_id": sid,
            "owner_key": _owner_key(eid, sid),
            "generation": int(entities.generation[row]),
            "lineage_id": lineage,
            "treatment_structure_index": int(treatment),
            "current_structure_index": int(current),
            "current_structure_hash": structure_hash,
            "structure_identity_exact_at_write": bool(int(current) == int(treatment) and structure_hash == str(panel_hashes[int(current)])),
            "node": np.asarray(storage.node_learned_bias_delta[row]).copy(),
            "edge": np.asarray(storage.edge_learned_forward_gate_delta[row]).copy(),
        }
    return result


def _capture_persistent_writers_from_returned_batch(storage: Any, pre: dict[int, dict[str, Any]], batch: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Separate runtime mathematical updates from actual float32 persistent mutations."""
    rows = np.asarray(batch.rows, dtype=np.int32)
    expected_rows = np.asarray(list(pre), dtype=np.int32)
    if not np.array_equal(rows, expected_rows):
        raise RuntimeError("ordinary feedback-plasticity batch rows drifted from activation rows")
    nodes = np.asarray(batch.updated_nodes, dtype=np.int64)
    edges = np.asarray(batch.updated_edges, dtype=np.int64)
    l1 = np.asarray(batch.applied_l1_delta, dtype=np.float64)
    if nodes.shape != rows.shape or edges.shape != rows.shape or l1.shape != rows.shape:
        raise RuntimeError("ordinary feedback-plasticity batch shape mismatch")
    writers: list[dict[str, Any]] = []
    quantized_nonpersistent: list[dict[str, Any]] = []
    for i, row in enumerate(rows.tolist()):
        before = pre[int(row)]
        if not bool(storage.occupied[row]) or int(storage.owner_entity_id[row]) != int(before["entity_id"]) or int(storage.owner_subject_id[row]) != int(before["subject_id"]):
            raise RuntimeError("ordinary feedback-plasticity owner row changed inside execute_activation")
        nb = np.asarray(before["node"]); eb = np.asarray(before["edge"])
        na = np.asarray(storage.node_learned_bias_delta[row]); ea = np.asarray(storage.edge_learned_forward_gate_delta[row])
        nc = na != nb; ec = ea != eb
        persistent_nodes = int(np.count_nonzero(nc)); persistent_edges = int(np.count_nonzero(ec))
        persistent_l1 = float(
            np.sum(np.abs(na.astype(np.float64) - nb.astype(np.float64)), dtype=np.float64)
            + np.sum(np.abs(ea.astype(np.float64) - eb.astype(np.float64)), dtype=np.float64)
        )
        batch_positive = bool(int(nodes[i]) > 0 or int(edges[i]) > 0 or float(l1[i]) > EPS)
        persistent = bool(persistent_nodes > 0 or persistent_edges > 0 or persistent_l1 > 0.0)
        if persistent_nodes > int(nodes[i]) or persistent_edges > int(edges[i]):
            raise RuntimeError("persistent learned-array changes exceed feedback-plasticity batch update counts")
        if persistent and not batch_positive:
            raise RuntimeError("persistent learned-array mutation lacks same-row feedback-plasticity batch support")
        common = {
            "owner_key": before["owner_key"], "entity_id": int(before["entity_id"]), "subject_id": int(before["subject_id"]),
            "batch_updated_nodes": int(nodes[i]), "batch_updated_edges": int(edges[i]), "batch_applied_l1_delta": float(l1[i]),
        }
        if not persistent:
            if batch_positive:
                quantized_nonpersistent.append({**common, "status": "QUANTIZED_NONPERSISTENT_UPDATE"})
            continue
        writers.append({
            **before,
            "updated_nodes": persistent_nodes,
            "updated_edges": persistent_edges,
            "applied_l1_delta": persistent_l1,
            "batch_updated_nodes": int(nodes[i]),
            "batch_updated_edges": int(edges[i]),
            "batch_applied_l1_delta": float(l1[i]),
            "post_node_sha256": hashlib.sha256(na.tobytes(order="C")).hexdigest(),
            "post_edge_sha256": hashlib.sha256(ea.tobytes(order="C")).hexdigest(),
        })
    writers.sort(key=lambda x: (x["entity_id"], x["subject_id"]))
    quantized_nonpersistent.sort(key=lambda x: (x["entity_id"], x["subject_id"]))
    summary = {
        "updated_nodes": int(np.sum(nodes, dtype=np.int64)),
        "updated_edges": int(np.sum(edges, dtype=np.int64)),
        "applied_l1_delta": float(np.sum(l1, dtype=np.float64)),
        "write_occurred": bool(np.any(nodes > 0) or np.any(edges > 0) or np.any(l1 > EPS)),
    }
    return writers, quantized_nonpersistent, summary


def batch_accounting_coverage_exact(delta: dict[str, Any], batch_summary: dict[str, Any]) -> bool:
    return bool(
        int(batch_summary["updated_nodes"]) == int(delta["updated_nodes"])
        and int(batch_summary["updated_edges"]) == int(delta["updated_edges"])
        and np.isclose(
            float(batch_summary["applied_l1_delta"]),
            float(delta["applied_l1_delta"]),
            rtol=CAPTURE_L1_RTOL,
            atol=CAPTURE_L1_ATOL,
        )
        and bool(batch_summary["write_occurred"]) == bool(delta["write_occurred"])
    )


def step_with_predeath_write_capture(
    sim: Any,
    *,
    current_index_by_entity: dict[int, int],
    treatment_by_lineage: dict[str, int],
    panel_hashes: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    """Run one source world tick and capture actual persistent writers before death release."""
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    original = subject_vm_runtime_module.execute_activation
    accounting_before = _feedback_plasticity_accounting_snapshot(sim)
    writers: list[dict[str, Any]] = []
    quantized_nonpersistent: list[dict[str, Any]] = []
    batch_summary: dict[str, Any] | None = None
    ordinary_calls = 0
    internal_calls = 0

    def wrapped(exec_storage: Any, *args: Any, **kwargs: Any) -> Any:
        nonlocal ordinary_calls, internal_calls, batch_summary
        if exec_storage is not storage:
            return original(exec_storage, *args, **kwargs)
        if "enable_feedback_plasticity_writes" not in kwargs:
            raise RuntimeError("target execute_activation call omitted explicit feedback-plasticity write mode")
        writes_enabled = bool(kwargs["enable_feedback_plasticity_writes"])
        rows = np.asarray(kwargs.get("rows"), dtype=np.int32)
        pre = None
        if writes_enabled:
            ordinary_calls += 1
            if ordinary_calls > 1:
                raise RuntimeError("multiple ordinary feedback-plasticity activations occurred within one world tick")
            pre = _capture_activation_prestate(
                sim, exec_storage, rows,
                current_index_by_entity=current_index_by_entity,
                treatment_by_lineage=treatment_by_lineage,
                panel_hashes=panel_hashes,
            )
        else:
            internal_calls += 1
        result = original(exec_storage, *args, **kwargs)
        batch = result.feedback_plasticity
        if not writes_enabled:
            if batch is not None:
                raise RuntimeError("internal microstep unexpectedly produced feedback-plasticity batch")
            return result
        if batch is None or pre is None:
            raise RuntimeError("ordinary feedback-plasticity activation did not return a batch")
        current_writers, current_quantized, current_summary = _capture_persistent_writers_from_returned_batch(exec_storage, pre, batch)
        writers.extend(current_writers)
        quantized_nonpersistent.extend(current_quantized)
        batch_summary = current_summary
        return result

    subject_vm_runtime_module.execute_activation = wrapped
    try:
        sim.step()
    finally:
        subject_vm_runtime_module.execute_activation = original
    if ordinary_calls != 1 or batch_summary is None:
        raise RuntimeError("world tick did not expose exactly one ordinary feedback-plasticity activation batch")
    delta = _feedback_plasticity_accounting_delta(accounting_before, _feedback_plasticity_accounting_snapshot(sim))
    if not batch_accounting_coverage_exact(delta, batch_summary):
        raise RuntimeError("whole-tick cumulative feedback-plasticity accounting does not match returned ordinary batch aggregate")
    return writers, delta, {
        "ordinary_activation_calls": int(ordinary_calls),
        "internal_microstep_calls": int(internal_calls),
        "captured_persistent_writer_count": len(writers),
        "quantized_nonpersistent_update_count": len(quantized_nonpersistent),
        "quantized_nonpersistent_updates": quantized_nonpersistent,
        "ordinary_batch_aggregate": batch_summary,
        "capture_surface": "layered study-local execute_activation: returned batch/accounting provenance + pre/post float32 persistent learned-state mutation",
    }


def _all_written_owners_branchable(sim: Any, written: list[dict[str, Any]]) -> bool:
    storage = sim.subject_vm.storage
    if storage is None:
        return False
    e = sim.entities
    for item in written:
        row = _find_owner_row(storage, item["entity_id"], item["subject_id"])
        if row is None or not bool(e.alive[row]) or int(e.entity_id[row]) != int(item["entity_id"]) or int(e.primary_subject_id[row]) != int(item["subject_id"]):
            return False
    return True


def neutralize_treated_learned_state(storage: Any, written: list[dict[str, Any]]) -> None:
    for item in written:
        row = _find_owner_row(storage, int(item["entity_id"]), int(item["subject_id"]))
        if row is None:
            raise RuntimeError("treated owner missing during neutral intervention")
        storage.node_learned_bias_delta[row] = np.asarray(item["node"], dtype=storage.node_learned_bias_delta.dtype)
        storage.edge_learned_forward_gate_delta[row] = np.asarray(item["edge"], dtype=storage.edge_learned_forward_gate_delta.dtype)
    storage.validate_internal()


def intervention_scope_exact(source_storage: Any, neutral_storage: Any, written: list[dict[str, Any]]) -> bool:
    treated_rows: dict[int, dict[str, Any]] = {}
    for item in written:
        sr = _find_owner_row(source_storage, int(item["entity_id"]), int(item["subject_id"]))
        nr = _find_owner_row(neutral_storage, int(item["entity_id"]), int(item["subject_id"]))
        if sr is None or nr is None or sr != nr:
            return False
        treated_rows[int(sr)] = item
    for name in source_storage.snapshot_array_names():
        a = np.asarray(getattr(source_storage, name)); b = np.asarray(getattr(neutral_storage, name))
        if name not in LEARNED_ARRAYS:
            if not np.array_equal(a, b):
                return False
            continue
        mask = np.ones(a.shape[0], dtype=bool)
        if treated_rows:
            mask[np.asarray(sorted(treated_rows), dtype=np.int32)] = False
        if not np.array_equal(a[mask], b[mask]):
            return False
        for row, item in treated_rows.items():
            expected = item["node"] if name == "node_learned_bias_delta" else item["edge"]
            if not np.array_equal(b[row], np.asarray(expected, dtype=b.dtype)):
                return False
    return True


def _softmax(logits: np.ndarray, mask: np.ndarray, temperature: float) -> np.ndarray:
    raw = np.asarray(logits, dtype=np.float64); valid = np.asarray(mask, dtype=bool)
    scaled = np.where(valid, raw / float(temperature), -np.inf)
    maxv = np.max(scaled, axis=1, keepdims=True)
    exp = np.where(valid, np.exp(scaled - maxv), 0.0); den = exp.sum(axis=1, keepdims=True)
    if np.any(den <= 0.0):
        raise ValueError("policy row without valid Action")
    return exp / den


def _pre_owner_snapshot(sim: Any) -> dict[int, dict[str, Any]]:
    e = sim.entities
    result: dict[int, dict[str, Any]] = {}
    for row in np.flatnonzero(e.alive).astype(np.int32).tolist():
        eid = int(e.entity_id[row]); sid = int(e.primary_subject_id[row])
        req = float(np.asarray(reproduction_energy_requirement(e.genotype[np.asarray([row], dtype=np.int32)], sim.cfg), dtype=np.float64)[0])
        result[int(row)] = {"entity_id": eid, "subject_id": sid, "lineage_id": int(e.lineage_id[row]), "generation": int(e.generation[row]), "pre_energy": float(e.energy[row]), "pre_fertility": float(e.fertility[row]), "reproduction_requirement": req}
    return result


def _accepted_parent_keys(sim: Any) -> set[tuple[int, int]]:
    plan = sim.last_birth_allocation
    if plan is None or not plan.size:
        return set()
    req = plan.requests
    return set(zip(np.asarray(req.parent_entity_ids, dtype=np.uint64).astype(int).tolist(), np.asarray(req.parent_subject_ids, dtype=np.uint64).astype(int).tolist(), strict=True))


def _canonical_intents(sim: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    intents = sim.last_intents; resolutions = sim.last_resolutions
    if intents is None:
        return [], []
    n = int(np.asarray(intents.intent_id).size)
    subjects = getattr(intents, "proposer_subject_id", None); kinds = getattr(intents, "controller_kind", None)
    target_ids = getattr(intents, "target_entity_id", None); args_c = getattr(intents, "argument_coordinates", None); args_v = getattr(intents, "argument_values", None)
    subj = np.zeros(n, dtype=np.uint64) if subjects is None else np.asarray(subjects, dtype=np.uint64)
    kind = np.full(n, -1, dtype=np.int16) if kinds is None else np.asarray(kinds, dtype=np.int16)
    target = np.zeros(n, dtype=np.uint64) if target_ids is None else np.asarray(target_ids, dtype=np.uint64)
    canonical: list[dict[str, Any]] = []; downstream: list[dict[str, Any]] = []
    for i in range(n):
        item = {
            "entity_id": int(np.asarray(intents.carrier_id)[i]), "subject_id": int(subj[i]), "intent_id": int(np.asarray(intents.intent_id)[i]),
            "final_action": int(np.asarray(intents.action)[i]), "controller_kind": int(kind[i]), "target_index": int(np.asarray(intents.target_index)[i]),
            "target_entity_id": int(target[i]), "direction_x": int(np.asarray(intents.direction_x)[i]), "direction_y": int(np.asarray(intents.direction_y)[i]),
            "argument_coordinates": None if args_c is None else np.asarray(args_c)[i].tolist(), "argument_values": None if args_v is None else np.asarray(args_v)[i].tolist(),
        }
        canonical.append(item)
        if resolutions is not None:
            downstream.append({"entity_id": item["entity_id"], "subject_id": item["subject_id"], "intent_id": item["intent_id"], "resolution_success": bool(np.asarray(resolutions.success)[i]), "failure_reason": int(np.asarray(resolutions.failure_reason)[i]), "resource_delta": np.asarray(resolutions.resource_delta)[i].tolist(), "internal_resource_delta": np.asarray(resolutions.internal_resource_delta)[i].tolist(), "energy_cost": float(np.asarray(resolutions.energy_cost)[i])})
    canonical.sort(key=lambda x: (x["entity_id"], x["subject_id"], x["intent_id"])); downstream.sort(key=lambda x: (x["entity_id"], x["subject_id"], x["intent_id"]))
    return canonical, downstream


def _branch_record(sim: Any, pre: dict[int, dict[str, Any]], pre_world_body_sha: str) -> dict[str, Any]:
    decision = sim.last_policy_decision
    if decision is None or decision.features is None or decision.action_mask is None:
        raise RuntimeError("full CPU policy diagnostics required")
    active = np.asarray(sim.last_active, dtype=np.int32)
    if set(active.tolist()) != set(pre):
        raise RuntimeError("branch pre-step/last-active row alignment changed")
    logits = np.asarray(decision.logits, dtype=np.float64); mask = np.asarray(decision.action_mask, dtype=bool); probs = _softmax(logits, mask, sim.cfg.policy.temperature)
    accepted = _accepted_parent_keys(sim); e = sim.entities; owners: list[dict[str, Any]] = []
    for i, row in enumerate(active.tolist()):
        base = dict(pre[int(row)]); key = (base["entity_id"], base["subject_id"]); post_energy = post_fertility = None
        if bool(e.alive[row]) and int(e.entity_id[row]) == base["entity_id"] and int(e.primary_subject_id[row]) == base["subject_id"]:
            post_energy = float(e.energy[row]); post_fertility = float(e.fertility[row])
        owners.append({**base, "reproduction_eligible": bool(mask[i, int(Action.REPRODUCE)]), "reproduction_probability": float(probs[i, int(Action.REPRODUCE)]), "post_energy": post_energy, "post_fertility": post_fertility, "accepted_reproduction": key in accepted})
    owners.sort(key=lambda x: (x["entity_id"], x["subject_id"]))
    canonical, downstream = _canonical_intents(sim)
    return {"pre_world_body_sha256": pre_world_body_sha, "canonical_intents": canonical, "downstream_resolutions": downstream, "owners": owners}


def _compact_policy_snapshot(sim: Any, pre: dict[int, dict[str, Any]]) -> dict[str, Any]:
    decision = sim.last_policy_decision
    if decision is None or decision.genetic_logits is None or decision.action_mask is None:
        raise RuntimeError("full CPU policy diagnostics required for compact sidecar")
    active = np.asarray(sim.last_active, dtype=np.int32)
    if set(active.tolist()) != set(pre):
        raise RuntimeError("sidecar pre-step/last-active row alignment changed")
    genetic = np.asarray(decision.genetic_logits, dtype=np.float32)
    svm = None if decision.subject_vm_logits is None else np.asarray(decision.subject_vm_logits, dtype=np.float32)
    combined = np.asarray(decision.logits, dtype=np.float32)
    mask = np.asarray(decision.action_mask, dtype=bool)
    actual = np.asarray(decision.action, dtype=np.int16)
    stable_ids = np.asarray([int(pre[int(row)]["entity_id"]) for row in active.tolist()], dtype=np.uint64)
    ctx = RandomContext(int(sim.cfg.run.seed), int(sim.tick) - 1, phase=50, stream=Stream.POLICY_ACTION)
    recomputed, _, _, trace = categorical_from_logits_with_trace(
        ctx, stable_ids, combined, temperature=sim.cfg.policy.temperature, mask=mask,
        draw_index=0, validate_mask=False,
    )
    if trace is None:
        raise RuntimeError("stateless categorical trace recomputation missing")
    recomputed_np = np.asarray(recomputed, dtype=np.int16)
    observer_valid = bool(np.array_equal(recomputed_np, actual))
    probs = np.asarray(trace.probabilities, dtype=np.float64)
    cdf = np.asarray(trace.cumulative_probabilities, dtype=np.float64)
    keys = np.asarray(trace.random_key, dtype=np.uint64)
    draws = np.asarray(trace.uniform_draw, dtype=np.float64)
    canonical, _ = _canonical_intents(sim)
    canonical_by_owner = {_owner_key(int(x["entity_id"]), int(x["subject_id"])): x for x in canonical}
    owners: dict[str, dict[str, Any]] = {}
    for i, row in enumerate(active.tolist()):
        base = pre[int(row)]; key = _owner_key(int(base["entity_id"]), int(base["subject_id"]))
        owners[key] = {
            "entity_id": int(base["entity_id"]), "subject_id": int(base["subject_id"]), "world_row": int(row),
            "genetic_logits": genetic[i].tolist(),
            "subject_vm_logits": None if svm is None else svm[i].tolist(),
            "combined_logits": combined[i].tolist(), "action_mask": mask[i].tolist(),
            "probabilities": probs[i].tolist(), "cumulative_probabilities": cdf[i].tolist(),
            "random_key_uint64": int(keys[i]), "uniform_draw": float(draws[i]), "draw_index": 0,
            "sampled_action": int(actual[i]), "recomputed_action": int(recomputed_np[i]),
            "canonical_intent": canonical_by_owner.get(key),
        }
    return {
        "observer_valid": observer_valid,
        "invalid_reason": None if observer_valid else "INVALID_OBSERVER_RECOMPUTED_ACTION_MISMATCH",
        "owners": owners,
    }


def _sidecar_field_equal(a: Any, b: Any) -> bool:
    if isinstance(a, list) or isinstance(b, list):
        try:
            return bool(np.array_equal(np.asarray(a), np.asarray(b)))
        except Exception:
            return a == b
    return a == b


def _earliest_policy_difference(learned: dict[str, Any], neutral: dict[str, Any]) -> dict[str, Any] | None:
    la, na = learned["owners"], neutral["owners"]
    if set(la) != set(na):
        return {"invalid_reason": "OWNER_COHORT_DIVERGENCE", "layer": None, "owner_keys": sorted(set(la) ^ set(na))}
    layers = (
        "genetic_logits", "subject_vm_logits", "combined_logits", "action_mask",
        "probabilities", "cumulative_probabilities", "random_key_uint64", "uniform_draw", "sampled_action",
    )
    for layer in layers:
        diff = [key for key in sorted(la) if not _sidecar_field_equal(la[key].get(layer), na[key].get(layer))]
        if diff:
            return {"invalid_reason": None, "layer": layer, "owner_keys": diff}
    return None


def _sidecar_owner_subset(snapshot: dict[str, Any], owner_keys: list[str]) -> dict[str, Any]:
    return {key: snapshot["owners"][key] for key in owner_keys if key in snapshot["owners"]}


def _update_policy_sidecar(
    raw: dict[str, Any], *, record_index: int, learned_policy: dict[str, Any], neutral_policy: dict[str, Any],
    learned_record: dict[str, Any], neutral_record: dict[str, Any],
) -> None:
    side = raw["policy_sidecar"]
    for snap in (learned_policy, neutral_policy):
        if snap.get("observer_valid") is not True:
            side["observer_valid"] = False
            side["invalid_reason"] = str(snap.get("invalid_reason") or "INVALID_POLICY_SIDECAR")
            return
    if side["earliest_policy_difference"] is None:
        diff = _earliest_policy_difference(learned_policy, neutral_policy)
        if diff is not None:
            if diff.get("invalid_reason"):
                side["observer_valid"] = False; side["invalid_reason"] = str(diff["invalid_reason"]); return
            treated = set(str(x) for x in raw["boundary"]["treated_owner_keys"])
            side["earliest_policy_difference"] = {
                "record_index": int(record_index), "layer": str(diff["layer"]),
                "owner_keys": list(diff["owner_keys"]),
                "treated_owner_overlap": sorted(treated.intersection(diff["owner_keys"])),
            }
    if side["B2_candidate_policy_snapshot"] is None:
        intent_diff = list(differing_intent_owners(learned_record, neutral_record))
        if intent_diff:
            keys = sorted(set(intent_diff) | set(str(x) for x in raw["boundary"]["treated_owner_keys"]))
            side["B2_candidate_policy_snapshot"] = {
                "record_index": int(record_index), "raw_first_divergent_owner_keys": intent_diff,
                "learned": _sidecar_owner_subset(learned_policy, keys),
                "neutral": _sidecar_owner_subset(neutral_policy, keys),
            }


def _side_specs(block_id: str, assignment: str) -> list[dict[str, Any]]:
    specs = []
    pairs = structure_pairs()
    for pi in mediation_pair_ordinals_for_arm(block_id, assignment):
        s1, s2 = pairs[pi]
        specs.append({"pair_ordinal": pi, "structures": [s1, s2], "structure_side": s1, "side_orientation": 1})
        specs.append({"pair_ordinal": pi, "structures": [s1, s2], "structure_side": s2, "side_orientation": -1})
    return specs


def run_arm(*, target: Path, result_root: Path, block_id: str, assignment: str, cell: str) -> dict[str, Any]:
    verify_target(project=PROJECT, target=target)
    block = block_by_id(block_id)
    if assignment not in ASSIGNMENTS or cell not in CELLS:
        raise ValueError("outside frozen arm")
    if result_root.name != RESULT_SUBDIR:
        raise ValueError("wrong result root")
    name = f"{block_id}__{assignment}__{cell}"; final = result_root / name; partial = result_root / f"_partial_{name}"
    if final.exists() or partial.exists():
        raise FileExistsError("arm exists; no rerun")
    result_root.mkdir(parents=True, exist_ok=True); partial.mkdir()
    source: Simulation | None = None; neutral_sims: list[Simulation] = []
    try:
        base = BASE.load_config("configs/mvp_small.json"); subject = _subject_config()
        cfg = replace(base, world=replace(base.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES), run=replace(base.run, seed=int(block["world_seed"]), ticks=PANEL_TICKS, metrics_period=PANEL_TICKS + 1, checkpoint_period=PANEL_TICKS + 1), subject_vm=subject)
        BASE.validate_config(cfg)
        source = Simulation(cfg, partial / "source_run", backend="cpu")
        initial = np.flatnonzero(source.entities.alive).astype(np.int32); world_sha = _world_identity(source); storage = source.subject_vm.storage
        if storage is None:
            raise RuntimeError("storage required")
        if int(initial.size) != INITIAL_ENTITIES:
            raise RuntimeError("initial entity count drifted")
        descriptors, _, _ = selected_panel_descriptors(block["panel"])
        panel_snapshot, panel_hashes = materialize_panel_arrays(block["panel"], descriptors)
        descriptor_sha = panel_descriptor_sha(block["panel"])
        panel_sha = hashlib.sha256(json.dumps(panel_hashes, separators=(",", ":")).encode()).hexdigest()
        lineages = [int(x) for x in source.entities.lineage_id[initial].tolist()]; ordered = sorted(lineages)
        rows_by_lineage = {int(source.entities.lineage_id[r]): int(r) for r in initial.tolist()}; canonical_rows = np.asarray([rows_by_lineage[x] for x in ordered], dtype=np.int32)
        perm = assignment_indices(int(block["assignment_seed"]), assignment); perm_arr = np.asarray(perm, dtype=np.int32)
        for field, values in panel_snapshot.items():
            getattr(storage, field)[canonical_rows] = values[perm_arr]
        storage.validate_internal()
        initial_static = [STATIC.static_affordance_v2_record(storage, int(row))["static_sampled_policy_causal_learning_affordance"] is True for row in canonical_rows.tolist()]
        if not all(initial_static):
            raise RuntimeError("installed founder panel is not uniformly static-positive")
        treatment_by_lineage = {str(lin): int(perm[i]) for i, lin in enumerate(ordered)}
        current_index_by_entity = {int(source.entities.entity_id[rows_by_lineage[lin]]): int(treatment_by_lineage[str(lin)]) for lin in ordered}
        aperm = assignment_indices(int(block["assignment_seed"]), "A"); bperm = assignment_indices(int(block["assignment_seed"]), "B")

        accepted: dict[str, int] = {}; desc: dict[str, int] = {}; first_desc: dict[str, int] = {}
        parent_checks: list[bool] = []; reset_checks: list[bool] = []; copy_checks: list[bool] = []
        replacement_diff: list[bool] = []; replacement_panel: list[bool] = []; replacement_static: list[bool] = []; replacement_nonstruct: list[bool] = []; replacement_timing: list[bool] = []
        replacement_count = 0; deaths = 0
        side_specs = _side_specs(block_id, assignment) if cell == "H1" else []
        branches: dict[int, dict[str, Any]] = {int(spec["structure_side"]): {"spec": spec, "state": "UNANCHORED", "neutral": None, "raw": None} for spec in side_specs}
        owner_ever_persistently_written: set[str] = set()

        for _ in range(PANEL_TICKS):
            source_pre_hash = None; source_owner_pre = None; neutral_pre: dict[int, tuple[str, dict[int, dict[str, Any]]]] = {}
            active = [entry for entry in branches.values() if entry["state"] == "ACTIVE"]
            if active:
                source_pre_hash = _preintent_world_body_sha(source); source_owner_pre = _pre_owner_snapshot(source)
                for entry in active:
                    neutral = entry["neutral"]
                    neutral_pre[int(entry["spec"]["structure_side"])] = (_preintent_world_body_sha(neutral), _pre_owner_snapshot(neutral))

            e = source.entities; pre_parent: dict[int, dict[str, Any]] = {}
            for row in np.flatnonzero(e.alive).tolist():
                eid = int(e.entity_id[row]); idx = current_index_by_entity.get(eid)
                if idx is None:
                    raise RuntimeError("alive entity missing current structure index")
                pre_parent[eid] = {"lineage": int(e.lineage_id[row]), "generation": int(e.generation[row]), "structure_index": int(idx), "structure_hash": _hash_row(storage, int(row))}

            if cell == "H1":
                written, accounting_delta, write_capture = step_with_predeath_write_capture(
                    source,
                    current_index_by_entity=current_index_by_entity,
                    treatment_by_lineage=treatment_by_lineage,
                    panel_hashes=panel_hashes,
                )
            else:
                source.step(); written, accounting_delta, write_capture = [], {}, {}
            tick = int(source.tick)

            if active:
                assert source_pre_hash is not None and source_owner_pre is not None
                learned_record = _branch_record(source, source_owner_pre, source_pre_hash)
                learned_policy = _compact_policy_snapshot(source, source_owner_pre)
                for entry in active:
                    neutral: Simulation = entry["neutral"]
                    side = int(entry["spec"]["structure_side"]); n_hash, n_pre = neutral_pre[side]
                    neutral.step()
                    neutral_record = _branch_record(neutral, n_pre, n_hash)
                    neutral_policy = _compact_policy_snapshot(neutral, n_pre)
                    record_index = len(entry["raw"]["branch_records"])
                    entry["raw"]["branch_records"].append({"record_index": record_index, "world_tick": tick, "learned": learned_record, "neutral": neutral_record})
                    _update_policy_sidecar(entry["raw"], record_index=record_index, learned_policy=learned_policy, neutral_policy=neutral_policy, learned_record=learned_record, neutral_record=neutral_record)

            e = source.entities
            alloc = source.last_birth_allocation
            if alloc is not None and alloc.size:
                req = alloc.requests
                for i, child_row0 in enumerate(np.asarray(alloc.slots, dtype=np.int32).tolist()):
                    child_row = int(child_row0); parent_id = int(req.parent_entity_ids[i]); parent = pre_parent.get(parent_id)
                    if parent is None:
                        parent_checks.append(False); continue
                    child_id = int(e.entity_id[child_row]); lineage = int(e.lineage_id[child_row]); treatment = treatment_by_lineage.get(str(lineage))
                    if treatment is None:
                        raise RuntimeError("newborn lineage missing founder treatment")
                    _inc(accepted, treatment)
                    if int(parent["generation"]) >= 1:
                        _inc(desc, treatment); first_desc.setdefault(str(treatment), tick)
                    before_hash = _hash_row(storage, child_row); copy_checks.append(before_hash == str(parent["structure_hash"]))
                    parent_checks.append(lineage == int(parent["lineage"]) and int(e.generation[child_row]) == int(parent["generation"]) + 1 and child_id == int(alloc.offspring_entity_ids[i]))
                    reset_checks.append(_learned(storage, child_row) == 0.0)
                    if heredity_on(cell):
                        current_index_by_entity[child_id] = int(parent["structure_index"])
                    else:
                        entity_before = _entity_row_hash(e, child_row); nonstruct_before = _row_nonstructural_hash(storage, child_row)
                        ri = replacement_index(child_entity_id=child_id, replacement_seed=int(block["replacement_seed"]), parent_structure_index=int(parent["structure_index"]))
                        _apply_structure(storage, child_row, panel_snapshot, ri); storage.validate_internal(); replacement_count += 1
                        after_hash = _hash_row(storage, child_row)
                        replacement_diff.append(ri != int(parent["structure_index"]) and after_hash != str(parent["structure_hash"]))
                        replacement_panel.append(after_hash == panel_hashes[ri]); replacement_static.append(STATIC.static_affordance_v2_record(storage, child_row)["static_sampled_policy_causal_learning_affordance"] is True)
                        replacement_nonstruct.append(entity_before == _entity_row_hash(e, child_row) and nonstruct_before == _row_nonstructural_hash(storage, child_row)); replacement_timing.append(True)
                        current_index_by_entity[child_id] = ri
            dp = source.last_death_events; deaths += 0 if dp is None else int(dp.entity_indices.size)

            prior_written = set(owner_ever_persistently_written)
            if cell == "H1" and written:
                for side, entry in branches.items():
                    if entry["state"] != "UNANCHORED":
                        continue
                    candidates: list[dict[str, Any]] = []
                    for item in written:
                        key = str(item["owner_key"])
                        if key in prior_written:
                            continue
                        if int(item["generation"]) < 1:
                            continue
                        if int(item["treatment_structure_index"]) != side or int(item["current_structure_index"]) != side or item.get("structure_identity_exact_at_write") is not True:
                            continue
                        candidates.append(dict(item))
                    if not candidates:
                        continue
                    spec = entry["spec"]
                    if not _all_written_owners_branchable(source, candidates):
                        entry["state"] = "CENSORED"; entry["raw"] = {
                            "schema": BRANCH_SCHEMA, **spec, "raw_status": "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE", "anchor_tick": tick,
                            "treated_owner_keys": [x["owner_key"] for x in candidates],
                            "write_rows": [{k: v for k, v in x.items() if k not in {"node", "edge"}} for x in candidates],
                            "first_write_observer": "layered pre-death ordinary execute_activation batch/accounting provenance + persistent float32 learned-state mutation; no survivor subsetting", "write_capture_integrity": write_capture,
                            "branch_records": [],
                        }
                        continue
                    if tick >= PANEL_TICKS:
                        entry["state"] = "CENSORED"; entry["raw"] = {"schema": BRANCH_SCHEMA, **spec, "raw_status": "CENSOR_NO_POST_ANCHOR_ENDPOINT_WINDOW", "anchor_tick": tick, "branch_records": []}
                        continue
                    source_sha = _full_semantic_sha(source); neutral = source.clone(partial / f"neutral_pair{int(spec['pair_ordinal'])}_side{side}")
                    neutral_sims.append(neutral); neutral_pre_sha = _full_semantic_sha(neutral); clone_exact = neutral_pre_sha == source_sha
                    neutralize_treated_learned_state(neutral.subject_vm.storage, candidates)
                    scope_exact = intervention_scope_exact(source.subject_vm.storage, neutral.subject_vm.storage, candidates)
                    masked_exact = _masked_full_sha(source) == _masked_full_sha(neutral)
                    raw = {
                        "schema": BRANCH_SCHEMA, **spec, "raw_status": "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN", "anchor_tick": tick,
                        "boundary": {
                            "treated_owner_keys": [x["owner_key"] for x in candidates], "treated_owner_count": len(candidates),
                            "neutral_clone_exact_before_intervention": bool(clone_exact), "neutral_intervention_scope_exact": bool(scope_exact and masked_exact),
                            "neutral_masked_post_intervention_matches_source": bool(masked_exact), "future_learning_enabled_both_branches": bool(subject.feedback_plasticity.enabled),
                            "owner_generation_requirement": 1, "structure_identity_exact": True, "pre_intervention_semantic_sha256": source_sha,
                            "write_rows": [{k: v for k, v in x.items() if k not in {"node", "edge"}} for x in candidates],
                            "first_write_observer": "side-specific owner-lifetime first write from study-local pre-death ordinary execute_activation capture",
                            "first_write_accounting_delta": accounting_delta,
                            "write_capture_integrity": write_capture,
                        },
                        "branch_records": [],
                        "policy_sidecar": {
                            "schema": "se-subject-vm-integrated-compact-policy-sidecar-v1",
                            "observer_valid": True, "invalid_reason": None,
                            "earliest_policy_difference": None, "B2_candidate_policy_snapshot": None,
                        },
                    }
                    entry.update({"state": "ACTIVE", "neutral": neutral, "raw": raw})
            owner_ever_persistently_written.update(str(x["owner_key"]) for x in written)

        mediation_branches = []
        if cell == "H1":
            for entry in branches.values():
                if entry["state"] == "UNANCHORED":
                    spec = entry["spec"]
                    entry["raw"] = {"schema": BRANCH_SCHEMA, **spec, "raw_status": "CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY", "anchor_tick": None, "branch_records": []}
                mediation_branches.append(entry["raw"])
            mediation_branches.sort(key=lambda x: (int(x["pair_ordinal"]), int(x["structure_side"])))

        acc = source.subject_vm.feedback_plasticity_accounting; h0 = not heredity_on(cell); birth_count = sum(accepted.values())
        report = {
            "schema": ARM_SCHEMA, "study_id": "SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V6", "block_id": block_id, "panel": block["panel"], "cohort": block["cohort"],
            "world_seed": int(block["world_seed"]), "assignment_seed": int(block["assignment_seed"]), "replacement_seed": int(block["replacement_seed"]),
            "branch_schedule_seed": int(BRANCH_SCHEDULE_SEEDS[(block["panel"], block["cohort"])]),
            "assignment": assignment, "cell": cell, "learning_writes_enabled": True, "parent_structure_identity_heredity_enabled": heredity_on(cell),
            "ticks_recorded": PANEL_TICKS, "world_identity_sha256": world_sha,
            "structure_panel_sha256": panel_sha, "structure_panel_descriptor_sha256": descriptor_sha, "structure_hash_by_index": {str(i): h for i, h in enumerate(panel_hashes)},
            "initial_static_policy_learning_affordance_all": all(initial_static), **_report_provenance(),
            "treatment_structure_index_by_lineage": treatment_by_lineage, "assignment_indices": perm, "reciprocal_assignment_integrity": reciprocal_ok(aperm, bperm),
            "designated_mediation_pair_ordinals": mediation_pair_ordinals_for_arm(block_id, assignment) if cell == "H1" else [], "mediation_branches": mediation_branches,
            "descendant_parent_births_by_treatment_structure_index": dict(sorted(desc.items(), key=lambda x: int(x[0]))),
            "accepted_births_by_treatment_structure_index": dict(sorted(accepted.items(), key=lambda x: int(x[0]))), "first_descendant_parent_birth_tick_by_treatment_structure_index": dict(sorted(first_desc.items(), key=lambda x: int(x[0]))),
            "birth_count": birth_count, "death_count": deaths, "parent_child_identity_all": all(parent_checks), "parent_child_identity_checks": len(parent_checks),
            "newborn_acquired_delta_zero_all": all(reset_checks), "newborn_acquired_delta_checks": len(reset_checks), "parent_copy_pre_replacement_all": all(copy_checks), "parent_copy_pre_replacement_checks": len(copy_checks),
            "inherit_structure_on_birth": True, "neutral_replacement_enabled": h0, "neutral_replacement_count": replacement_count,
            "neutral_replacement_parent_identity_different_all": all(replacement_diff) if h0 else True, "neutral_replacement_source_panel_all": all(replacement_panel) if h0 else True,
            "neutral_replacement_static_positive_all": all(replacement_static) if h0 else True,
            "neutral_replacement_nonstructural_unchanged_all": all(replacement_nonstruct) if h0 else True, "neutral_replacement_before_next_activation_all": all(replacement_timing) if h0 else True,
            "cumulative_updated_targets": int(acc.updated_nodes + acc.updated_edges), "cumulative_applied_l1_delta": float(acc.total_applied_l1_delta),
            "policy_decision_eligibility_schema": POLICY_DECISION_ELIGIBILITY_SCHEMA,
            "feedback_plasticity_eligibility_source_schema": FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,
            "E6_binding_or_consumption_enabled": False, "mutation_evolution_enabled": False,
            "sampled_policy_credit_superiority_claimed": False, "latent_ownership_mechanism_used": False, "correlated_mutation_mechanism_used": False,
            "observer_lineage_or_structure_feedback": False, "designer_fitness_or_reward": False,
        }
        (partial / "observation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        manifest = {"schema": "se-subject-vm-sampled-policy-balanced-integrated-arm-manifest-v6", "block_id": block_id, "assignment": assignment, "cell": cell, "raw_report": "observation_report.json", "raw_report_sha256": hashlib.sha256((partial / "observation_report.json").read_bytes()).hexdigest(), "scientific_assessment_performed": False}
        (partial / "arm_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result = {"block_id": block_id, "assignment": assignment, "cell": cell, "status": "raw_arm_complete_assessment_not_run", "mediation_branch_count": len(mediation_branches)}
    except BaseException:
        try:
            close_simulations(tuple([source, *neutral_sims]))
        except BaseException:
            pass
        raise
    finalize_arm_directory(partial=partial, final=final, simulations=tuple([source, *neutral_sims]))
    return result


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("--target", required=True, type=Path); p.add_argument("--output-root", required=True, type=Path)
    p.add_argument("--block", required=True); p.add_argument("--assignment", required=True, choices=ASSIGNMENTS); p.add_argument("--cell", required=True, choices=CELLS)
    a = p.parse_args(); print(json.dumps(run_arm(target=a.target.resolve(), result_root=a.output_root.resolve(), block_id=a.block, assignment=a.assignment, cell=a.cell), ensure_ascii=False))


if __name__ == "__main__":
    main()
