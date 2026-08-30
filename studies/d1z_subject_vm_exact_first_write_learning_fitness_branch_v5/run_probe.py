"""Run one frozen exact first-write branch seed and emit raw records only."""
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
from contract import (
    BRANCH_FOLLOWUP_TICKS,
    INITIAL_ENTITIES,
    MAX_ENTITIES,
    PANEL_SEEDS,
    PREINTENT_ENTITY_ARRAY_FIELDS,
    PREINTENT_ENTITY_SCALAR_FIELDS,
    PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS,
    PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS,
    PREINTENT_PROJECTION_SCHEMA,
    PREINTENT_SOCIAL_ARRAY_FIELDS,
    PREINTENT_SOCIAL_SCALAR_FIELDS,
    PREINTENT_SPATIAL_FIELDS,
    PREINTENT_TOP_LEVEL_OWNERS,
    RAW_SCHEMA,
    RESULT_SUBDIR,
    SOURCE_SEARCH_TICKS,
    THOUGHT_EVENT_CAPACITY,
    THOUGHT_EVENT_RETENTION_TICKS,
    canonical_sha256,
    verify_target,
)

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
SPEC = importlib.util.spec_from_file_location("exact_branch_natural_base", BASE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load natural trajectory observer")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)

LEARNED_ARRAYS = ("node_learned_bias_delta", "edge_learned_forward_gate_delta")
EPS = 1e-12


def _close_sim(sim: Any | None) -> None:
    if sim is None:
        return
    for owner in (getattr(sim, "knowledge", None), getattr(sim, "evolution_progress", None), getattr(sim, "metrics", None)):
        close = getattr(owner, "close", None)
        if callable(close):
            close()


def close_simulations(simulations: tuple[Any | None, ...]) -> None:
    """Close every branch owner, preserving the first close error after best effort."""
    first_error: BaseException | None = None
    for sim in simulations:
        try:
            _close_sim(sim)
        except BaseException as exc:
            if first_error is None:
                first_error = exc
    if first_error is not None:
        raise first_error


def finalize_seed_directory(*, partial: Path, final: Path, simulations: tuple[Any | None, ...]) -> None:
    """Close writers while partial exists, then atomically publish the seed directory."""
    if not partial.is_dir():
        raise FileNotFoundError(f"partial seed directory missing: {partial}")
    if final.exists():
        raise FileExistsError(f"final seed directory already exists: {final}")
    close_simulations(simulations)
    partial.rename(final)


def _subject_config() -> Any:
    cfg = BASE.subject_vm_config()
    cfg = replace(
        cfg,
        thought_event=replace(
            cfg.thought_event,
            capacity_per_subject=THOUGHT_EVENT_CAPACITY,
            retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
        ),
    )
    if cfg.feedback_plasticity.emission_credit_binding_enabled or cfg.feedback_plasticity.emission_carrier_consumption_enabled:
        raise RuntimeError("exact branch study requires E6 binding/consumption disabled")
    if cfg.feedback_plasticity.physical_cost.enabled:
        raise RuntimeError("exact branch first-write boundary requires feedback-plasticity physical cost disabled")
    return cfg


def _sha_pickle(value: Any) -> str:
    return hashlib.sha256(pickle.dumps(value, protocol=5)).hexdigest()


def _full_semantic_sha(sim: Any) -> str:
    return _sha_pickle(sim._full_checkpoint_state())


def _host_copy(value: Any) -> np.ndarray:
    return np.ascontiguousarray(np.asarray(value)).copy()


def preintent_world_body_projection(sim: Any) -> dict[str, Any]:
    """Positive allowlist of physical/persistent state before canonical intent."""
    entities = sim.entities
    entity_state = {name: _host_copy(getattr(entities, name)) for name in PREINTENT_ENTITY_ARRAY_FIELDS}
    if hasattr(entities, "resource_store"):
        entity_state["resource_store"] = _host_copy(entities.resource_store)
    entity_state["next_entity_id"] = int(entities.next_entity_id)
    entity_state["free_slots"] = tuple(int(x) for x in entities.free_slots)
    entity_state["free_slot_version"] = int(entities.free_slot_version)

    spatial = sim.spatial
    spatial_state = {
        "grid_x": int(spatial.grid_x), "grid_y": int(spatial.grid_y),
        "width": float(spatial.width), "height": float(spatial.height),
        "periodic": bool(spatial.periodic),
        "sorted_entity_indices": _host_copy(spatial.backend.to_numpy(spatial.sorted_entity_indices)),
        "cell_starts": _host_copy(spatial.backend.to_numpy(spatial.cell_starts)),
        "cell_sizes": _host_copy(spatial.backend.to_numpy(spatial.cell_sizes)),
        "entity_cells": _host_copy(spatial.backend.to_numpy(spatial.entity_cells)),
    }
    social = sim.social
    social_state = {name: _host_copy(getattr(social, name)) for name in PREINTENT_SOCIAL_ARRAY_FIELDS}
    social_state.update({name: copy.deepcopy(getattr(social, name)) for name in PREINTENT_SOCIAL_SCALAR_FIELDS})
    return {
        "schema": PREINTENT_PROJECTION_SCHEMA,
        "tick": int(sim.tick),
        "entities": entity_state,
        "environment": copy.deepcopy(sim.environment),
        "information": copy.deepcopy(sim.information),
        "signal_scheduler": copy.deepcopy(sim.signal_scheduler),
        "spatial": spatial_state,
        "social": social_state,
        "subjects": copy.deepcopy(sim.subjects),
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


def _initial_world_sha(sim: Any) -> str:
    e = sim.entities
    h = hashlib.sha256()
    for name in ("entity_id", "lineage_id", "alive", "x", "y", "energy", "integrity", "fertility", "generation", "genotype"):
        h.update(np.asarray(getattr(e, name)).tobytes(order="C"))
    return h.hexdigest()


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


def _pre_learned_snapshot(sim: Any) -> dict[int, dict[str, Any]]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    result: dict[int, dict[str, Any]] = {}
    for row in np.flatnonzero(storage.occupied).astype(np.int32).tolist():
        eid = int(storage.owner_entity_id[row]); sid = int(storage.owner_subject_id[row])
        result[int(row)] = {
            "entity_id": eid,
            "subject_id": sid,
            "owner_key": _owner_key(eid, sid),
            "node": np.asarray(storage.node_learned_bias_delta[row]).copy(),
            "edge": np.asarray(storage.edge_learned_forward_gate_delta[row]).copy(),
        }
    return result


def _feedback_plasticity_accounting_snapshot(sim: Any) -> dict[str, Any]:
    accounting = sim.subject_vm.feedback_plasticity_accounting
    return {
        "updated_nodes": int(accounting.updated_nodes),
        "updated_edges": int(accounting.updated_edges),
        "total_applied_l1_delta": float(accounting.total_applied_l1_delta),
    }


def _feedback_plasticity_accounting_delta(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    updated_nodes = int(after["updated_nodes"]) - int(before["updated_nodes"])
    updated_edges = int(after["updated_edges"]) - int(before["updated_edges"])
    applied_l1_delta = float(after["total_applied_l1_delta"]) - float(before["total_applied_l1_delta"])
    if updated_nodes < 0 or updated_edges < 0 or applied_l1_delta < -EPS:
        raise RuntimeError("cumulative feedback-plasticity accounting regressed within source search")
    applied_l1_delta = max(0.0, applied_l1_delta)
    return {
        "updated_nodes": updated_nodes,
        "updated_edges": updated_edges,
        "applied_l1_delta": applied_l1_delta,
        "write_occurred": bool(updated_nodes > 0 or updated_edges > 0 or applied_l1_delta > EPS),
    }


def _written_owners_from_persistent_state(sim: Any, pre: dict[int, dict[str, Any]]) -> list[dict[str, Any]]:
    """Recover the stable owners whose learned arrays changed across one whole world tick."""
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    result: list[dict[str, Any]] = []
    for before in pre.values():
        row = _find_owner_row(storage, int(before["entity_id"]), int(before["subject_id"]))
        if row is None:
            continue
        node_before = np.asarray(before["node"])
        edge_before = np.asarray(before["edge"])
        node_after = np.asarray(storage.node_learned_bias_delta[row])
        edge_after = np.asarray(storage.edge_learned_forward_gate_delta[row])
        node_changed = node_after != node_before
        edge_changed = edge_after != edge_before
        if not bool(np.any(node_changed) or np.any(edge_changed)):
            continue
        result.append({
            **before,
            "updated_nodes": int(np.count_nonzero(node_changed)),
            "updated_edges": int(np.count_nonzero(edge_changed)),
            "applied_l1_delta": float(
                np.sum(np.abs(node_after.astype(np.float64) - node_before.astype(np.float64)), dtype=np.float64)
                + np.sum(np.abs(edge_after.astype(np.float64) - edge_before.astype(np.float64)), dtype=np.float64)
            ),
            "post_node_sha256": hashlib.sha256(node_after.tobytes(order="C")).hexdigest(),
            "post_edge_sha256": hashlib.sha256(edge_after.tobytes(order="C")).hexdigest(),
        })
    result.sort(key=lambda x: (x["entity_id"], x["subject_id"]))
    return result


def detect_first_write_owners(
    sim: Any,
    pre: dict[int, dict[str, Any]],
    accounting_before: dict[str, Any],
) -> tuple[list[dict[str, Any]] | None, dict[str, Any]]:
    """Detect a whole-tick write from cumulative accounting, then recover stable owners.

    The activation-local ``last_feedback_plasticity_batch`` is deliberately not read:
    ordered internal microsteps overwrite that field after the ordinary activation.
    """
    accounting_after = _feedback_plasticity_accounting_snapshot(sim)
    delta = _feedback_plasticity_accounting_delta(accounting_before, accounting_after)
    if not delta["write_occurred"]:
        return None, delta
    owners = _written_owners_from_persistent_state(sim, pre)
    if not owners:
        raise RuntimeError("feedback-plasticity accounting advanced without recoverable pre-existing stable learned owner")
    return owners, delta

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
    """Restore only exact pre-write learned arrays for the frozen treated set."""
    for item in written:
        row = _find_owner_row(storage, int(item["entity_id"]), int(item["subject_id"]))
        if row is None:
            raise RuntimeError("treated owner missing during neutral intervention")
        storage.node_learned_bias_delta[row] = np.asarray(item["node"], dtype=storage.node_learned_bias_delta.dtype)
        storage.edge_learned_forward_gate_delta[row] = np.asarray(item["edge"], dtype=storage.edge_learned_forward_gate_delta.dtype)
    storage.validate_internal()


def intervention_scope_exact(learned_storage: Any, neutral_storage: Any, written: list[dict[str, Any]]) -> bool:
    treated_rows: dict[int, dict[str, Any]] = {}
    for item in written:
        lr = _find_owner_row(learned_storage, int(item["entity_id"]), int(item["subject_id"]))
        nr = _find_owner_row(neutral_storage, int(item["entity_id"]), int(item["subject_id"]))
        if lr is None or nr is None or lr != nr:
            return False
        treated_rows[int(lr)] = item
    for name in learned_storage.snapshot_array_names():
        a = np.asarray(getattr(learned_storage, name)); b = np.asarray(getattr(neutral_storage, name))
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
    exp = np.where(valid, np.exp(scaled - maxv), 0.0)
    den = exp.sum(axis=1, keepdims=True)
    if np.any(den <= 0.0):
        raise ValueError("policy row without valid Action")
    return exp / den


def _pre_owner_snapshot(sim: Any) -> dict[int, dict[str, Any]]:
    e = sim.entities
    result: dict[int, dict[str, Any]] = {}
    for row in np.flatnonzero(e.alive).astype(np.int32).tolist():
        eid = int(e.entity_id[row]); sid = int(e.primary_subject_id[row])
        req = float(np.asarray(reproduction_energy_requirement(e.genotype[np.asarray([row], dtype=np.int32)], sim.cfg), dtype=np.float64)[0])
        result[int(row)] = {
            "entity_id": eid, "subject_id": sid, "lineage_id": int(e.lineage_id[row]), "generation": int(e.generation[row]),
            "pre_energy": float(e.energy[row]), "pre_fertility": float(e.fertility[row]), "reproduction_requirement": req,
        }
    return result


def _accepted_parent_keys(sim: Any) -> set[tuple[int, int]]:
    plan = sim.last_birth_allocation
    if plan is None or not plan.size:
        return set()
    req = plan.requests
    return set(zip(
        np.asarray(req.parent_entity_ids, dtype=np.uint64).astype(int).tolist(),
        np.asarray(req.parent_subject_ids, dtype=np.uint64).astype(int).tolist(),
        strict=True,
    ))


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
        base = {
            "entity_id": int(np.asarray(intents.carrier_id)[i]), "subject_id": int(subj[i]), "intent_id": int(np.asarray(intents.intent_id)[i]),
            "final_action": int(np.asarray(intents.action)[i]), "controller_kind": int(kind[i]),
            "target_index": int(np.asarray(intents.target_index)[i]), "target_entity_id": int(target[i]),
            "direction_x": int(np.asarray(intents.direction_x)[i]), "direction_y": int(np.asarray(intents.direction_y)[i]),
            "argument_coordinates": None if args_c is None else np.asarray(args_c)[i].tolist(),
            "argument_values": None if args_v is None else np.asarray(args_v)[i].tolist(),
        }
        canonical.append(base)
        if resolutions is not None:
            downstream.append({
                "entity_id": base["entity_id"], "subject_id": base["subject_id"], "intent_id": base["intent_id"],
                "resolution_success": bool(np.asarray(resolutions.success)[i]), "failure_reason": int(np.asarray(resolutions.failure_reason)[i]),
                "resource_delta": np.asarray(resolutions.resource_delta)[i].tolist(),
                "internal_resource_delta": np.asarray(resolutions.internal_resource_delta)[i].tolist(),
                "energy_cost": float(np.asarray(resolutions.energy_cost)[i]),
            })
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
    accepted = _accepted_parent_keys(sim); e = sim.entities
    owners: list[dict[str, Any]] = []
    for i, row in enumerate(active.tolist()):
        base = dict(pre[int(row)]); key = (base["entity_id"], base["subject_id"])
        post_energy = post_fertility = None
        if bool(e.alive[row]) and int(e.entity_id[row]) == base["entity_id"] and int(e.primary_subject_id[row]) == base["subject_id"]:
            post_energy = float(e.energy[row]); post_fertility = float(e.fertility[row])
        owners.append({
            **base,
            "reproduction_eligible": bool(mask[i, int(Action.REPRODUCE)]),
            "reproduction_probability": float(probs[i, int(Action.REPRODUCE)]),
            "post_energy": post_energy, "post_fertility": post_fertility,
            "accepted_reproduction": key in accepted,
        })
    owners.sort(key=lambda x: (x["entity_id"], x["subject_id"]))
    canonical, downstream = _canonical_intents(sim)
    return {"pre_world_body_sha256": pre_world_body_sha, "canonical_intents": canonical, "downstream_resolutions": downstream, "owners": owners}


def _raw_censor(seed: int, status: str, source_ticks: int, initial_world_sha: str, initial_graph_sha: str) -> dict[str, Any]:
    return {
        "schema": RAW_SCHEMA, "seed": int(seed), "raw_status": status, "branch_created": False,
        "source_ticks_recorded": int(source_ticks), "branch_followup_ticks_recorded": 0,
        "initial_world_sha256": initial_world_sha, "initial_graph_sha256": initial_graph_sha,
        "observer_feedback_to_subject": False, "designer_fitness_or_reward": False,
    }


def run_seed(*, target: Path, output_root: Path, seed: int) -> dict[str, Any]:
    verify_target(project=PROJECT, target=target)
    if seed not in PANEL_SEEDS:
        raise ValueError("seed outside frozen panel")
    if output_root.name != RESULT_SUBDIR:
        raise ValueError("wrong result root")
    output_root.mkdir(parents=True, exist_ok=True)
    final = output_root / f"seed_{seed}"; partial = output_root / f"_partial_seed_{seed}"
    if final.exists() or partial.exists():
        raise FileExistsError("seed output exists; no resume/rerun")
    partial.mkdir()
    source = learned = neutral = None
    try:
        base = BASE.load_config("configs/mvp_small.json"); subject = _subject_config()
        run_ticks = SOURCE_SEARCH_TICKS + BRANCH_FOLLOWUP_TICKS + 4
        cfg = replace(
            base,
            world=replace(base.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES),
            run=replace(base.run, seed=int(seed), ticks=run_ticks, metrics_period=run_ticks + 1, checkpoint_period=run_ticks + 1),
            subject_vm=subject,
        )
        BASE.validate_config(cfg)
        source = BASE.Simulation(cfg, partial / "source_run", backend="cpu")
        initial = np.flatnonzero(source.entities.alive).astype(np.int32)
        initial_world_sha = _initial_world_sha(source)
        initial_graph_sha = BASE.randomize_graph_structure(source.subject_vm, initial, seed=int(seed))
        written: list[dict[str, Any]] | None = None; source_ticks = 0
        first_write_accounting_delta: dict[str, Any] | None = None
        for _ in range(SOURCE_SEARCH_TICKS):
            pre = _pre_learned_snapshot(source)
            accounting_before = _feedback_plasticity_accounting_snapshot(source)
            source.step(); source_ticks += 1
            current, accounting_delta = detect_first_write_owners(source, pre, accounting_before)
            if current is not None:
                written = current
                first_write_accounting_delta = accounting_delta
                break
        if written is None:
            report = _raw_censor(seed, "CENSOR_NO_FIRST_WRITE_OPPORTUNITY", source_ticks, initial_world_sha, initial_graph_sha)
        elif not _all_written_owners_branchable(source, written):
            report = _raw_censor(seed, "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE", source_ticks, initial_world_sha, initial_graph_sha)
            report["first_write_tick"] = int(source.tick); report["first_write_owner_count"] = len(written)
        else:
            source_sha = _full_semantic_sha(source)
            learned = source.clone(partial / "learned_run")
            neutral = source.clone(partial / "neutral_run")
            learned_pre_sha = _full_semantic_sha(learned); neutral_pre_sha = _full_semantic_sha(neutral)
            source_clone_exact = source_sha == learned_pre_sha == neutral_pre_sha
            neutralize_treated_learned_state(neutral.subject_vm.storage, written)
            scope_exact = intervention_scope_exact(learned.subject_vm.storage, neutral.subject_vm.storage, written)
            masked_exact = _masked_full_sha(learned) == _masked_full_sha(neutral)
            boundary = {
                "source_tick": int(source.tick), "treated_owner_keys": [x["owner_key"] for x in written],
                "treated_owner_count": len(written),
                "source_clone_exact": bool(source_clone_exact), "learned_clone_exact": bool(learned_pre_sha == source_sha),
                "neutral_clone_exact_before_intervention": bool(neutral_pre_sha == source_sha),
                "neutral_intervention_scope_exact": bool(scope_exact and masked_exact),
                "future_learning_enabled_both_branches": bool(subject.feedback_plasticity.enabled),
                "pre_intervention_semantic_sha256": source_sha,
                "neutral_masked_post_intervention_matches_learned": bool(masked_exact),
                "write_rows": [{k: v for k, v in x.items() if k not in {"node", "edge"}} for x in written],
                "first_write_observer": "cumulative_tick_accounting_plus_persistent_owner_state_v1",
                "first_write_accounting_delta": first_write_accounting_delta,
            }
            records: list[dict[str, Any]] = []
            for record_index in range(BRANCH_FOLLOWUP_TICKS):
                learned_pre_hash = _preintent_world_body_sha(learned); neutral_pre_hash = _preintent_world_body_sha(neutral)
                lpre = _pre_owner_snapshot(learned); npre = _pre_owner_snapshot(neutral)
                learned.step(); neutral.step()
                records.append({
                    "record_index": record_index,
                    "learned": _branch_record(learned, lpre, learned_pre_hash),
                    "neutral": _branch_record(neutral, npre, neutral_pre_hash),
                })
            report = {
                "schema": RAW_SCHEMA, "seed": int(seed), "raw_status": "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN", "branch_created": True,
                "source_ticks_recorded": source_ticks, "branch_followup_ticks_recorded": len(records),
                "initial_world_sha256": initial_world_sha, "initial_graph_sha256": initial_graph_sha,
                "boundary": boundary, "branch_records": records,
                "observer_feedback_to_subject": False, "designer_fitness_or_reward": False,
            }
        (partial / "observation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        manifest = {"seed": int(seed), "raw_report": "observation_report.json", "scientific_assessment_performed": False}
        (partial / "seed_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result = {"seed": int(seed), "status": report["raw_status"], "branch_created": bool(report["branch_created"])}
    except BaseException:
        try:
            close_simulations((source, learned, neutral))
        except BaseException:
            pass
        raise
    finalize_seed_directory(partial=partial, final=final, simulations=(source, learned, neutral))
    return result


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("--target", required=True, type=Path); p.add_argument("--output-root", required=True, type=Path); p.add_argument("--seed", required=True, type=int)
    a = p.parse_args(); print(json.dumps(run_seed(target=a.target.resolve(), output_root=a.output_root.resolve(), seed=int(a.seed)), ensure_ascii=False))


if __name__ == "__main__":
    main()
