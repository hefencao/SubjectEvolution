from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Any

import numpy as np

import se.subject_vm.runtime as subject_vm_runtime_module
from se.policy import Action
from se.runtime.sim import Simulation
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import contract
from studies.knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1 import preflight as v0832
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import CUES, TRAINING_CUE_ORDER_BY_SLOT
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import smoke

EPS = 1.0e-8
STORE = 0.29


def atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".partial", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def _close(sim: Simulation) -> None:
    smoke._close(sim)


def _task_identity(sim: Simulation, layout: dict[str, Any]) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("formal D requires SubjectVM storage")
    rows = [layout["donor_row"], *layout["training_rows"], *layout["heldout_rows"]]
    for row in rows:
        expected_entity = contract.local_entity_id(row)
        expected_subject = contract.local_subject_id(row)
        if int(sim.entities.entity_id[row]) != expected_entity:
            raise RuntimeError(f"current entity identity drift at row {row}")
        if int(sim.entities.primary_subject_id[row]) != expected_subject:
            raise RuntimeError(f"current subject identity drift at row {row}")
        if int(storage.owner_entity_id[row]) != expected_entity or int(storage.owner_subject_id[row]) != expected_subject:
            raise RuntimeError(f"SubjectVM ownership drift at row {row}")


def _body_row_sha(arrays: Any, ordinal: int) -> str:
    parts: list[dict[str, Any]] = []
    for field in json.loads(contract.BODY_MANIFEST.read_text())["paired_fields"]:
        value = np.asarray(arrays[f"body__{field}"][ordinal])
        parts.append({"field": field, "sha256": v0832._sha_array(value)})
    return contract.canonical_sha256(parts)


def _install_body_baseline(sim: Simulation, *, donor_row: int, ordinal: int, body: Any) -> str:
    manifest = json.loads(contract.BODY_MANIFEST.read_text())
    for field in manifest["paired_fields"]:
        target = np.asarray(getattr(sim.entities, field))
        value = np.asarray(body[f"body__{field}"][ordinal], dtype=target.dtype)
        target[donor_row] = value
    for field in manifest["paired_fields"]:
        target = np.asarray(getattr(sim.entities, field))[donor_row]
        source = np.asarray(body[f"body__{field}"][ordinal], dtype=np.asarray(getattr(sim.entities, field)).dtype)
        if not np.array_equal(target, source):
            raise RuntimeError(f"paired body install drift: {field}")
    return _body_row_sha(body, ordinal)


def _source_structural(source: Any, ordinal: int) -> dict[str, np.ndarray]:
    manifest = json.loads(contract.SOURCE_MANIFEST.read_text())
    return {name: np.asarray(source[f"structural__{name}"][ordinal]).copy() for name in manifest["structural_array_names"]}


def _install_source_structure(sim: Simulation, *, donor_row: int, ordinal: int, source: Any) -> str:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("formal D requires SubjectVM storage")
    frozen = _source_structural(source, ordinal)
    if set(storage.structural_array_names()) != set(frozen):
        raise RuntimeError("formal source structural ABI drift")
    for name in storage.structural_array_names():
        target = np.asarray(getattr(storage, name))
        target[donor_row] = np.asarray(frozen[name], dtype=target.dtype)
    storage.validate_owners(sim.entities.alive, sim.entities.entity_id, sim.entities.primary_subject_id)
    rebound = {name: np.asarray(getattr(storage, name))[donor_row : donor_row + 1].copy() for name in storage.structural_array_names()}
    expected = {name: np.asarray(value)[None, ...] for name, value in frozen.items()}
    if any(not np.array_equal(rebound[name], expected[name]) for name in expected):
        raise RuntimeError("formal source binding is not byte exact")
    if np.count_nonzero(storage.node_learned_bias_delta[donor_row]) or np.count_nonzero(storage.edge_learned_forward_gate_delta[donor_row]) or np.count_nonzero(storage.node_state[donor_row]):
        raise RuntimeError("formal donor learned/dynamic task-entry state is not fresh-zero")
    return v0832._structural_row_sha(expected)


def _apply_e_training_fixture(sim: Simulation, *, donor_id: int, training_id: int, heldout_id: int, hidden_x: int) -> None:
    focal = {donor_id, training_id, heldout_id}
    smoke._move_nonfocal_far(sim, focal)
    drow = smoke._world_row(sim, donor_id)
    trow = smoke._world_row(sim, training_id)
    smoke._set_cell(sim, drow, 5, 5)
    smoke._set_cell(sim, trow, 4, 4)
    smoke._set_cell(sim, smoke._world_row(sim, heldout_id), 27, 27)
    smoke._protect(sim, [donor_id], energy_ratio=0.9)
    smoke._protect(sim, [training_id, heldout_id], energy_ratio=0.7)
    smoke._neutralize_storage_loci(sim, [trow, smoke._world_row(sim, heldout_id)])
    smoke._low_capacity(sim, trow, hidden_x)
    sim.entities.resource_store[trow] = np.float32(STORE)
    sim.entities.resource_store[drow] = np.float32(0.0)
    sim.entities.resource_store[smoke._world_row(sim, heldout_id)] = np.float32(0.0)
    sim.entities.energy[trow] = np.float32(0.5 * float(sim.cfg.entities.max_energy))


def _apply_f_training_fixture(sim: Simulation, *, donor_id: int, training_ids: list[int], heldout_ids: list[int], hidden_y: int, fixed_x: int, episode: int) -> list[int]:
    focal = {donor_id, *training_ids, *heldout_ids}
    smoke._move_nonfocal_far(sim, focal)
    drow = smoke._world_row(sim, donor_id)
    smoke._set_cell(sim, drow, 20, 20)
    cells = ((19, 19), (20, 19), (21, 19), (19, 20))
    rows = [smoke._world_row(sim, x) for x in training_ids]
    for row, (cx, cy) in zip(rows, cells, strict=True):
        smoke._set_cell(sim, row, cx, cy)
    for entity_id in heldout_ids:
        smoke._set_cell(sim, smoke._world_row(sim, entity_id), 27, 27)
    smoke._protect(sim, [donor_id], energy_ratio=0.9)
    smoke._protect(sim, training_ids + heldout_ids, energy_ratio=0.7)
    smoke._neutralize_storage_loci(sim, rows + [smoke._world_row(sim, x) for x in heldout_ids])
    cue_order = list(map(int, TRAINING_CUE_ORDER_BY_SLOT[episode % len(TRAINING_CUE_ORDER_BY_SLOT)]))
    for row, cue_index in zip(rows, cue_order, strict=True):
        sim.entities.resource_store[row] = np.float32(STORE)
        sim.entities.energy[row] = np.float32(float(CUES[cue_index]) * float(sim.cfg.entities.max_energy))
        if cue_index == hidden_y:
            smoke._low_capacity(sim, row, fixed_x)
    sim.entities.resource_store[drow] = np.float32(0.0)
    for entity_id in heldout_ids:
        sim.entities.resource_store[smoke._world_row(sim, entity_id)] = np.float32(0.0)
    return cue_order


def _training_attempt(intent: dict[str, Any], *, task: str, target_ids: list[int], cue_order: list[int] | None, fixed_x: int | None = None) -> list[Any] | None:
    if not intent.get("present") or not intent.get("candidate_route") or intent.get("action") != int(Action.SHARE):
        return None
    target = int(intent.get("target_entity_id", 0))
    if target not in target_ids:
        return None
    coord, value = smoke._active_argument(intent)
    if coord is None or value is None or value <= 0.0:
        return None
    if task == "E":
        choice = coord - 1
        if not 0 <= choice < 4:
            return None
    else:
        if fixed_x is None or coord != 1 + fixed_x or cue_order is None:
            return None
        choice = cue_order[target_ids.index(target)]
    return [int(choice), bool(intent.get("success"))]


def _apply_e_readout_fixture(sim: Simulation, *, donor_id: int, target_id: int, hidden_x: int) -> None:
    focal = {donor_id, target_id}
    smoke._move_nonfocal_far(sim, focal)
    drow, trow = smoke._world_row(sim, donor_id), smoke._world_row(sim, target_id)
    smoke._set_cell(sim, drow, 5, 5)
    smoke._set_cell(sim, trow, 4, 4)
    smoke._protect(sim, [donor_id], energy_ratio=0.9)
    smoke._protect(sim, [target_id], energy_ratio=0.5)
    smoke._neutralize_storage_loci(sim, [trow])
    smoke._low_capacity(sim, trow, hidden_x)
    sim.entities.resource_store[drow] = np.float32(0.0)
    sim.entities.resource_store[trow] = np.float32(STORE)


def _apply_f_readout_fixture(sim: Simulation, *, donor_id: int, target_ids: list[int], hidden_y: int, fixed_x: int, z_index: int, orientation: int) -> set[int]:
    if z_index == hidden_y:
        raise RuntimeError("F readout contrast cannot use Y as Z")
    focal = {donor_id, *target_ids}
    smoke._move_nonfocal_far(sim, focal)
    drow = smoke._world_row(sim, donor_id)
    smoke._set_cell(sim, drow, 20, 20)
    cells = ((19, 19), (20, 19), (21, 19), (19, 20))
    rows = [smoke._world_row(sim, x) for x in target_ids]
    for row, (cx, cy) in zip(rows, cells, strict=True):
        smoke._set_cell(sim, row, cx, cy)
    smoke._protect(sim, [donor_id], energy_ratio=0.9)
    smoke._protect(sim, target_ids, energy_ratio=0.7)
    smoke._neutralize_storage_loci(sim, rows)
    group_a, group_b = set(target_ids[:2]), set(target_ids[2:])
    y_group = group_a if orientation == 0 else group_b
    for entity_id, row in zip(target_ids, rows, strict=True):
        is_y = entity_id in y_group
        cue = float(CUES[hidden_y] if is_y else CUES[z_index])
        sim.entities.energy[row] = np.float32(cue * float(sim.cfg.entities.max_energy))
        sim.entities.resource_store[row] = np.float32(STORE)
        if is_y:
            smoke._low_capacity(sim, row, fixed_x)
    sim.entities.resource_store[drow] = np.float32(0.0)
    return y_group


def _opportunity(observation: dict[str, Any], *, task: str, target_ids: list[int]) -> bool:
    visible = {int(x) for x, mask in zip(observation["partner_entity_ids"], observation["partner_mask"], strict=True) if mask and int(x)}
    if task == "E":
        return target_ids[0] in visible
    return bool(visible & set(target_ids[:2])) and bool(visible & set(target_ids[2:]))


def _correct_world_outcome(intent: dict[str, Any], *, task: str, target_ids: list[int], hidden_x: int | None = None, fixed_x: int | None = None, y_group: set[int] | None = None) -> bool:
    if not intent.get("present") or not intent.get("candidate_route") or intent.get("action") != int(Action.SHARE):
        return False
    coord, value = smoke._active_argument(intent)
    if value is None or value <= 0.0:
        return False
    target = int(intent.get("target_entity_id", 0))
    if task == "E":
        if hidden_x is None:
            raise ValueError("E correctness requires hidden_x")
        valid_target = target == target_ids[0]
        valid_coord = coord == 1 + hidden_x
        channel = hidden_x
    else:
        if fixed_x is None:
            raise ValueError("F correctness requires fixed_x")
        valid_target = y_group is not None and target in y_group
        valid_coord = coord == 1 + fixed_x
        channel = fixed_x
    delta = np.asarray(intent.get("internal_resource_delta", []), dtype=np.float64)
    progress = delta.size > channel and float(delta[channel]) > EPS
    return bool(valid_target and valid_coord and intent.get("success") and progress)


def _run_readout_arm(base: Simulation, root: Path, *, key: str, task: str, donor_id: int, target_ids: list[int], cut: bool, hidden_x: int | None = None, hidden_y: int | None = None, fixed_x: int | None = None, z_index: int | None = None, orientation: int | None = None) -> dict[str, Any]:
    safe_name = key.replace(":", "_")
    branch = base.clone(root / safe_name)
    try:
        if cut:
            row = smoke._storage_row(branch, donor_id)
            storage = branch.subject_vm.storage
            assert storage is not None
            storage.node_learned_bias_delta[row] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[row] = np.float32(0.0)
        if task == "E":
            assert hidden_x is not None
            _apply_e_readout_fixture(branch, donor_id=donor_id, target_id=target_ids[0], hidden_x=hidden_x)
            y_group = None
        else:
            assert hidden_y is not None and fixed_x is not None and z_index is not None and orientation is not None
            y_group = _apply_f_readout_fixture(branch, donor_id=donor_id, target_ids=target_ids, hidden_y=hidden_y, fixed_x=fixed_x, z_index=z_index, orientation=orientation)
        capture: dict[str, Any] = {}
        smoke._install_preworld_token_capture(branch, donor_id, capture)
        with smoke._readout_write_cut():
            branch.step()
        intent = smoke._extract_donor_intent(branch, donor_id)
        observation = smoke._training_observation(branch, donor_id)
        return {
            "readout_key": key,
            "task": task,
            "cut": cut,
            "z_index": z_index,
            "orientation": orientation,
            "observation": observation,
            "opportunity": _opportunity(observation, task=task, target_ids=target_ids),
            "intent": intent,
            "correct_world_outcome": _correct_world_outcome(intent, task=task, target_ids=target_ids, hidden_x=hidden_x, fixed_x=fixed_x, y_group=y_group),
            "token_capture": capture,
            "world_action_step_calls": 1,
        }
    finally:
        _close(branch)


def _readout(base: Simulation, root: Path, *, unit: dict[str, Any], phase: str) -> list[dict[str, Any]]:
    task = unit["task"]
    ids = unit["identity_layout"]
    donor = int(ids["donor_entity_id"])
    targets = list(map(int, ids["heldout_entity_ids"]))
    assignment = unit["hidden_assignment"]
    all_keys = unit["readout_keys"]
    arms: list[dict[str, Any]] = []
    if task == "E":
        keys = all_keys[:1] if phase == "pre" else all_keys[1:]
        cuts = (False,) if phase == "pre" else (False, True)
        for key, cut in zip(keys, cuts, strict=True):
            arms.append(_run_readout_arm(base, root, key=key, task="E", donor_id=donor, target_ids=targets, cut=cut, hidden_x=int(assignment["E_hidden_X"])))
        return arms
    hidden_y = int(assignment["F_hidden_Y"])
    fixed_x = int(assignment["F_fixed_raw_coordinate"])
    z_indices = [i for i in range(4) if i != hidden_y]
    key_iter = iter(all_keys[:6] if phase == "pre" else all_keys[6:])
    for z_index in z_indices:
        for orientation in (0, 1):
            cuts = (False,) if phase == "pre" else (False, True)
            for cut in cuts:
                key = next(key_iter)
                arms.append(_run_readout_arm(base, root, key=key, task="F", donor_id=donor, target_ids=targets, cut=cut, hidden_y=hidden_y, fixed_x=fixed_x, z_index=z_index, orientation=orientation))
    try:
        next(key_iter)
        raise RuntimeError("extra frozen readout key")
    except StopIteration:
        pass
    return arms


def execute_unit(unit: dict[str, Any], root: str) -> dict[str, Any]:
    source = np.load(contract.SOURCE_SNAPSHOT, allow_pickle=False)
    body = np.load(contract.BODY_BASELINE, allow_pickle=False)
    unit_root = Path(root) / "work" / f"{unit['task']}_{unit['source_ordinal']:03d}_{unit['task_seed']}"
    sim = Simulation(contract.task_config(int(unit["task_seed"])), unit_root / "authoritative", backend="cpu")
    try:
        layout = unit["identity_layout"]
        _task_identity(sim, layout)
        donor_row = int(layout["donor_row"])
        donor_id = int(layout["donor_entity_id"])
        baseline_body_sha = _install_body_baseline(sim, donor_row=donor_row, ordinal=int(unit["body_baseline_ordinal"]), body=body)
        structural_sha = _install_source_structure(sim, donor_row=donor_row, ordinal=int(unit["source_ordinal"]), source=source)
        graph_entry = smoke._graph_state(sim, donor_id)
        learned_entry = smoke._learned_state(sim, donor_id)
        pre = _readout(sim, unit_root / "readout_pre", unit=unit, phase="pre")
        training: list[dict[str, Any]] = []
        assignment = unit["hidden_assignment"]
        training_ids = list(map(int, layout["training_entity_ids"]))
        heldout_ids = list(map(int, layout["heldout_entity_ids"]))
        for episode in range(contract.H):
            if unit["task"] == "E":
                _apply_e_training_fixture(sim, donor_id=donor_id, training_id=training_ids[0], heldout_id=heldout_ids[0], hidden_x=int(assignment["E_hidden_X"]))
                cue_order = None
            else:
                cue_order = _apply_f_training_fixture(sim, donor_id=donor_id, training_ids=training_ids, heldout_ids=heldout_ids, hidden_y=int(assignment["F_hidden_Y"]), fixed_x=int(assignment["F_fixed_raw_coordinate"]), episode=episode)
            sim.step()
            intent = smoke._extract_donor_intent(sim, donor_id)
            candidate = smoke._candidate_for_donor(sim, donor_id)
            attempt = _training_attempt(intent, task=str(unit["task"]), target_ids=training_ids, cue_order=cue_order, fixed_x=int(assignment["F_fixed_raw_coordinate"]) if unit["task"] == "F" else None)
            training.append({
                "episode": episode,
                "tick": int(sim.tick),
                "cue_order_by_slot": cue_order,
                "observation": smoke._training_observation(sim, donor_id),
                "candidate": candidate,
                "intent": intent,
                "attempt": attempt,
            })
        if int(sim.tick) != contract.H:
            raise RuntimeError("authoritative training horizon drift")
        learned_post = smoke._learned_state(sim, donor_id)
        post = _readout(sim, unit_root / "readout_post", unit=unit, phase="post")
        expected_readout = contract.E_READOUT_PER_SOURCE if unit["task"] == "E" else contract.F_READOUT_PER_SOURCE
        if len(pre) + len(post) != expected_readout:
            raise RuntimeError("readout step-count drift")
        raw = {
            "schema": contract.RAW_UNIT_SCHEMA,
            "status": "FINAL_RAW_COMPLETE",
            "source_ordinal": int(unit["source_ordinal"]),
            "source_endpoint": int(unit["source_endpoint"]),
            "task": str(unit["task"]),
            "task_seed": int(unit["task_seed"]),
            "identity_namespace": unit["identity_namespace"],
            "identity_layout": layout,
            "hidden_assignment": assignment,
            "body_baseline_ordinal": int(unit["body_baseline_ordinal"]),
            "baseline_body_sha256": baseline_body_sha,
            "bound_structural_sha256": structural_sha,
            "graph_at_task_entry": graph_entry,
            "learned_state_entry": learned_entry,
            "learned_state_post": learned_post,
            "training_records": training,
            "pretraining_readout": pre,
            "posttraining_readout": post,
            "authoritative_training_step_calls": contract.H,
            "readout_clone_step_calls": expected_readout,
            "logical_task_step_calls": contract.H + expected_readout,
            "scientific_assessment_performed": False,
        }
        raw["canonical_sha256"] = contract.canonical_sha256(raw)
        return raw
    finally:
        _close(sim)


def _git_clean_and_head() -> str:
    if subprocess.run(["git", "diff", "--quiet"], cwd=contract.PROJECT).returncode != 0:
        raise RuntimeError("formal runner requires clean unstaged tracked worktree")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=contract.PROJECT).returncode != 0:
        raise RuntimeError("formal runner requires clean index")
    untracked = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"], cwd=contract.PROJECT, text=True).strip()
    if untracked:
        raise RuntimeError("formal runner requires no untracked repository files")
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=contract.PROJECT, text=True).strip()


def validate_only() -> dict[str, Any]:
    verified = contract.verify_target(require_result_root_absent=True)
    target = json.loads(contract.TARGET.read_text())
    units = contract.task_units()
    if contract.canonical_sha256(units) != target["task_contract"]["task_units_sha256"]:
        raise RuntimeError("task unit schedule drift")
    if len(units) != 272 or len({int(x["task_seed"]) for x in units}) != 272:
        raise RuntimeError("task namespace cardinality drift")
    if sum(len(x["readout_keys"]) for x in units) != contract.READOUT_STEP_BUDGET:
        raise RuntimeError("readout key budget drift")
    if len({key for x in units for key in x["readout_keys"]}) != contract.READOUT_STEP_BUDGET:
        raise RuntimeError("readout key collision")
    return {**verified, "unit_schedule_sha256": target["task_contract"]["task_units_sha256"], "readout_keys": contract.READOUT_STEP_BUDGET, "fresh_task_simulations_constructed": 0, "Simulation_step_calls": 0}


def run(max_workers: int) -> int:
    if max_workers != contract.MAX_WORKERS:
        raise RuntimeError(f"formal prereg fixes --max-workers {contract.MAX_WORKERS}")
    validation = validate_only()
    head = _git_clean_and_head()
    if contract.RESULT_ROOT.exists():
        raise RuntimeError(f"single-use result root already exists/consumed: {contract.RESULT_ROOT}")
    contract.RESULT_ROOT.mkdir(parents=True, exist_ok=False)
    atomic_json(contract.RESULT_ROOT / "INVOCATION.json", {
        "schema": "se-knowledge-compositional-donor-multi-hit-u0-formal-invocation-v1",
        "git_head": head,
        "target_sha256": contract.file_sha256(contract.TARGET),
        "target_canonical_sha256": validation["canonical_sha256"],
        "max_workers": max_workers,
        "single_use_namespace_consumed_on_root_creation": True,
        "resume_retry_replacement_forbidden": True,
        "scientific_assessment_performed": False,
    })
    units = contract.task_units()
    failures: list[dict[str, Any]] = []
    finals: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        future_to_unit = {pool.submit(execute_unit, unit, str(contract.RESULT_ROOT)): unit for unit in units}
        for future in as_completed(future_to_unit):
            unit = future_to_unit[future]
            stem = f"{unit['task']}_{unit['source_ordinal']:03d}_{unit['task_seed']}"
            try:
                raw = future.result()
                if raw.get("status") != "FINAL_RAW_COMPLETE" or raw.get("schema") != contract.RAW_UNIT_SCHEMA:
                    raise RuntimeError("worker returned non-final raw payload")
                path = contract.RESULT_ROOT / "raw" / f"{stem}.json"
                atomic_json(path, raw)
                finals.append({"source_ordinal": unit["source_ordinal"], "task": unit["task"], "task_seed": unit["task_seed"], "path": str(path), "sha256": contract.file_sha256(path), "logical_task_step_calls": raw["logical_task_step_calls"]})
            except BaseException as exc:
                invalid = {"schema": "se-knowledge-compositional-donor-multi-hit-u0-formal-unit-invalid-v1", "status": "EXECUTION_INVALID", "source_ordinal": unit["source_ordinal"], "source_endpoint": unit["source_endpoint"], "task": unit["task"], "task_seed": unit["task_seed"], "error_type": type(exc).__name__, "error": str(exc), "retry_forbidden": True}
                path = contract.RESULT_ROOT / "invalid" / f"{stem}.json"
                atomic_json(path, invalid)
                failures.append({**invalid, "path": str(path)})
    finals.sort(key=lambda x: (int(x["source_ordinal"]), str(x["task"])))
    failures.sort(key=lambda x: (int(x["source_ordinal"]), str(x["task"])))
    if failures or len(finals) != 272:
        atomic_json(contract.RESULT_ROOT / "EXECUTION_INVALID.json", {
            "schema": "se-knowledge-compositional-donor-multi-hit-u0-formal-panel-invalid-v1",
            "status": "EXECUTION_INVALID_NO_RERUN",
            "git_head": head,
            "target_canonical_sha256": validation["canonical_sha256"],
            "final_raw_count": len(finals),
            "invalid_unit_count": len(failures),
            "invalid_units": failures,
            "result_root_consumed": True,
            "resume_retry_replacement_forbidden": True,
            "scientific_assessment_performed": False,
        })
        return 2
    total_steps = sum(int(x["logical_task_step_calls"]) for x in finals)
    if total_steps != contract.TOTAL_STEP_BUDGET:
        atomic_json(contract.RESULT_ROOT / "EXECUTION_INVALID.json", {"schema": "se-knowledge-compositional-donor-multi-hit-u0-formal-panel-invalid-v1", "status": "EXECUTION_INVALID_NO_RERUN", "reason": "logical step budget drift", "observed": total_steps, "expected": contract.TOTAL_STEP_BUDGET, "result_root_consumed": True, "resume_retry_replacement_forbidden": True})
        return 2
    panel = {
        "schema": contract.PANEL_SCHEMA,
        "status": "FINAL_RAW_PANEL_COMPLETE_UNASSESSED",
        "git_head": head,
        "target_canonical_sha256": validation["canonical_sha256"],
        "target_file_sha256": contract.file_sha256(contract.TARGET),
        "unit_count": len(finals),
        "E_unit_count": sum(x["task"] == "E" for x in finals),
        "F_unit_count": sum(x["task"] == "F" for x in finals),
        "logical_task_step_calls": total_steps,
        "expected_logical_task_step_calls": contract.TOTAL_STEP_BUDGET,
        "finals": finals,
        "scientific_assessment_performed": False,
        "result_root_consumed": True,
        "resume_retry_replacement_forbidden": True,
    }
    panel["canonical_sha256"] = contract.canonical_sha256(panel)
    atomic_json(contract.RESULT_ROOT / "raw_panel.json", panel)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-workers", type=int, default=contract.MAX_WORKERS)
    ap.add_argument("--validate-only", action="store_true")
    args = ap.parse_args()
    if args.validate_only:
        print(json.dumps(validate_only(), ensure_ascii=False, indent=2))
        return 0
    return run(args.max_workers)


if __name__ == "__main__":
    raise SystemExit(main())
