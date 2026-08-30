"""Run one frozen generation>=1 structural Learning-affordance reacquisition world."""
from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

from se.cfg import load_config, validate_config
from se.runtime.sim import Simulation
from se.subject_vm import runtime as subject_vm_runtime_module
from contract import (
    INITIAL_ENTITIES, MAX_ENTITIES, PANEL_TICKS, RAW_SCHEMA, RESULT_SUBDIR,
    THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS,
    materialize_panel_arrays, run_by_id, static_affordance_record, verify_target,
)

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
SPEC = importlib.util.spec_from_file_location("generation1_affordance_formal_base", BASE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load natural trajectory observer")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)

EPS = 1e-12
CAPTURE_L1_RTOL = 1e-5
CAPTURE_L1_ATOL = 1e-7


def _close_sim(sim: Any | None) -> None:
    if sim is None:
        return
    for owner in (
        getattr(sim, "knowledge", None),
        getattr(sim, "evolution_progress", None),
        getattr(sim, "metrics", None),
    ):
        close = getattr(owner, "close", None)
        if callable(close):
            close()


def finalize_run_directory(*, partial: Path, final: Path, simulation: Any | None) -> None:
    if not partial.is_dir():
        raise FileNotFoundError(f"partial run directory missing: {partial}")
    if final.exists():
        raise FileExistsError(f"final run directory already exists: {final}")
    _close_sim(simulation)
    partial.rename(final)


def _subject_config() -> Any:
    cfg = BASE.subject_vm_config()
    cfg = replace(
        cfg,
        inherit_structure_on_birth=True,
        thought_event=replace(
            cfg.thought_event,
            capacity_per_subject=THOUGHT_EVENT_CAPACITY,
            retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
        ),
    )
    if not cfg.feedback_plasticity.enabled:
        raise RuntimeError("ordinary feedback plasticity must remain enabled")
    if cfg.feedback_plasticity.emission_credit_binding_enabled or cfg.feedback_plasticity.emission_carrier_consumption_enabled:
        raise RuntimeError("reacquisition diagnostic requires E6 binding/consumption disabled")
    if cfg.feedback_plasticity.physical_cost.enabled:
        raise RuntimeError("persistent-write observer requires feedback-plasticity physical cost disabled")
    if cfg.topology_evolution.enabled:
        raise RuntimeError("reacquisition diagnostic must keep generic topology evolution disabled")
    if cfg.feedback_ingress.evolution.enabled:
        raise RuntimeError("reacquisition diagnostic must keep feedback-ingress evolution disabled")
    if cfg.feedback_plasticity.evolution.enabled:
        raise RuntimeError("reacquisition diagnostic must keep feedback-plasticity evolution disabled")
    return cfg


def _learned_zero(storage: Any, row: int) -> bool:
    return bool(
        np.count_nonzero(np.asarray(storage.node_learned_bias_delta[int(row)])) == 0
        and np.count_nonzero(np.asarray(storage.edge_learned_forward_gate_delta[int(row)])) == 0
    )


def _install_frozen_panel(sim: Simulation, descriptors: list[dict[str, Any]], panel: str) -> tuple[list[str], dict[int, int], dict[str, int]]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if int(rows.size) != INITIAL_ENTITIES:
        raise RuntimeError("initial entity count drifted")
    arrays, hashes = materialize_panel_arrays(panel, descriptors)
    for name, values in arrays.items():
        getattr(storage, name)[rows] = np.asarray(values)
    storage.validate_internal()
    current_index_by_entity: dict[int, int] = {}
    treatment_by_lineage: dict[str, int] = {}
    for structure_index, row in enumerate(rows.tolist()):
        if _hash_row(storage, row) != str(hashes[structure_index]):
            raise RuntimeError("installed structure hash drifted")
        if static_affordance_record(storage, row)["static_policy_learning_affordance"] is not True:
            raise RuntimeError("installed structure is not static policy-learning affordance positive")
        eid = int(sim.entities.entity_id[row])
        lineage = int(sim.entities.lineage_id[row])
        current_index_by_entity[eid] = int(structure_index)
        key = str(lineage)
        if key in treatment_by_lineage:
            raise RuntimeError("initial lineage identity duplicated across structure treatments")
        treatment_by_lineage[key] = int(structure_index)
    return hashes, current_index_by_entity, treatment_by_lineage


def _parent_snapshot(sim: Simulation, current_index_by_entity: dict[int, int]) -> dict[int, dict[str, Any]]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    result: dict[int, dict[str, Any]] = {}
    e = sim.entities
    for row in np.flatnonzero(e.alive).astype(np.int32).tolist():
        eid = int(e.entity_id[row])
        index = current_index_by_entity.get(eid)
        if index is None:
            raise RuntimeError("alive parent missing frozen structure index")
        result[eid] = {
            "lineage_id": int(e.lineage_id[row]),
            "generation": int(e.generation[row]),
            "structure_index": int(index),
            "structure_hash": _hash_row(storage, row),
        }
    return result


def _record_births(
    sim: Simulation,
    pre_parent: dict[int, dict[str, Any]],
    panel_hashes: list[str],
    current_index_by_entity: dict[int, int],
    treatment_by_lineage: dict[str, int],
) -> tuple[list[bool], list[bool], list[bool]]:
    plan = sim.last_birth_allocation
    if plan is None or not plan.size:
        return [], [], []
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    e = sim.entities
    identity_checks: list[bool] = []
    structural_checks: list[bool] = []
    reset_checks: list[bool] = []
    req = plan.requests
    for i, child_row0 in enumerate(np.asarray(plan.slots, dtype=np.int32).tolist()):
        child_row = int(child_row0)
        parent_id = int(req.parent_entity_ids[i])
        parent = pre_parent.get(parent_id)
        if parent is None:
            identity_checks.append(False); structural_checks.append(False); reset_checks.append(False)
            continue
        child_id = int(e.entity_id[child_row])
        child_lineage = int(e.lineage_id[child_row])
        structure_index = int(parent["structure_index"])
        identity_checks.append(
            child_id == int(plan.offspring_entity_ids[i])
            and child_lineage == int(parent["lineage_id"])
            and int(e.generation[child_row]) == int(parent["generation"]) + 1
            and int(e.primary_subject_id[child_row]) > 0
        )
        child_hash = _hash_row(storage, child_row)
        structural_checks.append(
            child_hash == str(parent["structure_hash"])
            and child_hash == str(panel_hashes[structure_index])
        )
        reset_checks.append(_learned_zero(storage, child_row))
        current_index_by_entity[child_id] = structure_index
        expected = treatment_by_lineage.get(str(child_lineage))
        if expected is None or int(expected) != structure_index:
            raise RuntimeError("newborn lineage/treatment structure identity drifted")
    return identity_checks, structural_checks, reset_checks


def _sha(chunks: list[bytes]) -> str:
    return hashlib.sha256(b"".join(chunks)).hexdigest()

def _hash_row(storage: Any, row: int) -> str:
    return _sha([np.asarray(getattr(storage, name)[row]).tobytes() for name in storage.structural_array_names()])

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


def run_one(*, target: Path, output_root: Path, run_id: str) -> dict[str, Any]:
    target_info = verify_target(project=PROJECT, target=target)
    task = run_by_id(run_id)
    if output_root.name != RESULT_SUBDIR:
        raise ValueError(f"output root must end with {RESULT_SUBDIR}")
    if not output_root.is_dir():
        raise FileNotFoundError("formal result root must be created by run_panel")
    partial = output_root / f"_partial_run_{run_id}"
    final = output_root / f"run_{run_id}"
    if partial.exists() or final.exists():
        raise FileExistsError("run identity already has partial/final artifacts")
    payload = json.loads(target.read_text(encoding="utf-8"))
    descriptors = payload["structure_panels"][task["panel"]]["selected_descriptors"]
    partial.mkdir(parents=False)
    simulation: Simulation | None = None
    finalized = False
    try:
        base = load_config("configs/mvp_small.json")
        cfg = replace(
            base,
            world=replace(base.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES),
            run=replace(
                base.run,
                seed=int(task["world_seed"]),
                ticks=PANEL_TICKS,
                metrics_period=PANEL_TICKS + 1,
                checkpoint_period=PANEL_TICKS + 1,
            ),
            subject_vm=_subject_config(),
        )
        validate_config(cfg)
        simulation = Simulation(cfg, partial / "sim", backend="cpu")
        panel_hashes, current_index_by_entity, treatment_by_lineage = _install_frozen_panel(
            simulation, descriptors, str(task["panel"])
        )
        initial_static_all = all(
            static_affordance_record(simulation.subject_vm.storage, row)["static_policy_learning_affordance"] is True
            for row in np.flatnonzero(simulation.entities.alive).astype(np.int32).tolist()
        )
        identity_checks: list[bool] = []
        structural_checks: list[bool] = []
        reset_checks: list[bool] = []
        capture_checks: list[bool] = []
        reacquired: set[int] = set()
        first_event_by_structure: dict[str, dict[str, Any]] = {}
        writer_event_count = 0
        quantized_nonpersistent_count = 0
        birth_count = 0
        death_count = 0
        max_generation = 0
        for _ in range(PANEL_TICKS):
            pre_parent = _parent_snapshot(simulation, current_index_by_entity)
            writers, delta, capture = step_with_predeath_write_capture(
                simulation,
                current_index_by_entity=current_index_by_entity,
                treatment_by_lineage=treatment_by_lineage,
                panel_hashes=panel_hashes,
            )
            capture_checks.append(
                int(capture["ordinary_activation_calls"]) == 1
                and int(capture["captured_persistent_writer_count"]) == len(writers)
            )
            quantized_nonpersistent_count += int(capture["quantized_nonpersistent_update_count"])
            for writer in writers:
                if int(writer["generation"]) < 1:
                    continue
                if writer["structure_identity_exact_at_write"] is not True:
                    continue
                if int(writer["current_structure_index"]) != int(writer["treatment_structure_index"]):
                    continue
                index = int(writer["current_structure_index"])
                writer_event_count += 1
                reacquired.add(index)
                first_event_by_structure.setdefault(
                    str(index),
                    {
                        "world_tick": int(simulation.tick),
                        "structure_index": index,
                        "owner_key": str(writer["owner_key"]),
                        "generation": int(writer["generation"]),
                        "updated_nodes": int(writer["updated_nodes"]),
                        "updated_edges": int(writer["updated_edges"]),
                        "applied_l1_delta": float(writer["applied_l1_delta"]),
                    },
                )
            ids, structs, resets = _record_births(
                simulation,
                pre_parent,
                panel_hashes,
                current_index_by_entity,
                treatment_by_lineage,
            )
            identity_checks.extend(ids); structural_checks.extend(structs); reset_checks.extend(resets)
            birth_count += len(ids)
            deaths = simulation.last_death_events
            death_count += 0 if deaths is None else int(deaths.entity_indices.size)
            active = np.flatnonzero(simulation.entities.alive).astype(np.int32)
            if active.size:
                max_generation = max(max_generation, int(np.max(simulation.entities.generation[active])))
        report = {
            "schema": RAW_SCHEMA,
            "study_id": payload["study_id"],
            "run_id": run_id,
            "panel": task["panel"],
            "cohort": task["cohort"],
            "world_seed": int(task["world_seed"]),
            "target_sha256": target_info["target_sha256"],
            "structure_panel_sha256": payload["structure_panels"][task["panel"]]["selected_panel_sha256"],
            "ticks_recorded": PANEL_TICKS,
            "initial_static_policy_learning_affordance_all": bool(initial_static_all),
            "structural_inheritance_all": all(structural_checks),
            "structural_inheritance_checks": len(structural_checks),
            "newborn_acquired_delta_zero_all": all(reset_checks),
            "newborn_acquired_delta_checks": len(reset_checks),
            "parent_child_identity_all": all(identity_checks),
            "parent_child_identity_checks": len(identity_checks),
            "layered_capture_integrity_all": bool(capture_checks) and all(capture_checks),
            "layered_capture_tick_count": len(capture_checks),
            "generation1_persistent_writer_event_count": int(writer_event_count),
            "reacquired_structure_indices": sorted(reacquired),
            "reacquired_structure_count": len(reacquired),
            "first_reacquisition_event_by_structure": dict(sorted(first_event_by_structure.items(), key=lambda x: int(x[0]))),
            "quantized_nonpersistent_update_count": int(quantized_nonpersistent_count),
            "birth_count": int(birth_count),
            "death_count": int(death_count),
            "max_generation": int(max_generation),
            "mutation_evolution_enabled": False,
            "observer_feedback_to_subject": False,
            "designer_fitness_or_reward": False,
            "selection_qualification_performed": False,
            "correlated_mutation_mechanism_used": False,
            "de_novo_enrichment_performed": False,
        }
        (partial / "observation_report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        manifest = {
            "schema": "se-subject-vm-generation1-structural-learning-affordance-reacquisition-run-manifest-v1",
            "run_id": run_id,
            "panel": task["panel"],
            "cohort": task["cohort"],
            "world_seed": int(task["world_seed"]),
            "target_sha256": target_info["target_sha256"],
            "scientific_assessment_performed": False,
            "raw_report_sha256": hashlib.sha256((partial / "observation_report.json").read_bytes()).hexdigest(),
        }
        (partial / "run_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        finalize_run_directory(partial=partial, final=final, simulation=simulation)
        finalized = True
        simulation = None
        return report
    finally:
        if simulation is not None:
            _close_sim(simulation)
        if finalized and partial.exists():
            raise RuntimeError("finalized run unexpectedly retained partial directory")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--run-id", required=True, choices=tuple(run["id"] for run in __import__("contract").RUNS))
    args = parser.parse_args()
    report = run_one(
        target=args.target.resolve(), output_root=args.output_root.resolve(), run_id=str(args.run_id)
    )
    print(json.dumps({
        "status": "raw_run_complete_assessment_not_run",
        "run_id": report["run_id"],
        "reacquired_structure_count": report["reacquired_structure_count"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
