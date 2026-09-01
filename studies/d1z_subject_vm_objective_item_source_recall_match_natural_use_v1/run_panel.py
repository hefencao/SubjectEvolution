"""Execute frozen fresh paired source-recall natural-use arms without assessment."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, is_dataclass, replace
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

import se.subject_vm.runtime as runtime_module
from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
)
from contract import (
    ARM_SCHEMA, CONDITIONS, EFFECTIVE_MATCH_POSITIONS, INITIAL_ENTITIES, MATCH_POSITION_COUNT,
    MAX_ENTITIES, MULTI_EVIDENCE_K, OBJECTIVE_ITEM_CAPACITY,
    OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS, PANEL_SEEDS, PANEL_TICKS, STUDY_ID,
    THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS, verify_target,
)


def _load(name: str, rel: str) -> Any:
    path = PROJECT / rel
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load frozen base module: {rel}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NAT = _load("source_recall_natural_base", "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py")
OBJ = _load("source_recall_objective_base", "studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py")


def subject_vm_config() -> Any:
    base = OBJ.subject_vm_config()
    if int(base.thought_event.recall.multi_evidence_max_results) != MULTI_EVIDENCE_K:
        raise RuntimeError("frozen natural substrate multi-evidence K drifted")
    if int(base.thought_event.capacity_per_subject) != THOUGHT_EVENT_CAPACITY:
        raise RuntimeError("frozen natural substrate ThoughtEvent capacity drifted")
    if int(base.thought_event.retention_ticks) != THOUGHT_EVENT_RETENTION_TICKS:
        raise RuntimeError("frozen natural substrate ThoughtEvent retention drifted")
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
        objective_item_capacity=OBJECTIVE_ITEM_CAPACITY,
        objective_item_reference_token_ports=OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS,
    )
    return replace(base, activation=activation)


def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, np.ndarray):
        return value.tolist()
    if hasattr(value, "item"):
        return value.item()
    if is_dataclass(value):
        return {key: _jsonable(val) for key, val in asdict(value).items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _jsonable(val) for key, val in value.items()}
    return str(value)


def _sha_parts(*parts: Any) -> str:
    digest = hashlib.sha256()
    for part in parts:
        if part is None:
            digest.update(b"<none>")
        elif isinstance(part, np.ndarray):
            arr = np.ascontiguousarray(part)
            digest.update(str(arr.dtype).encode()); digest.update(str(arr.shape).encode()); digest.update(arr.tobytes())
        else:
            digest.update(json.dumps(_jsonable(part), sort_keys=True, separators=(",", ":")).encode())
    return digest.hexdigest()


def _row_hashes(storage: Any, row: int) -> tuple[str, str, str]:
    structural = [np.asarray(getattr(storage, name)[row]) for name in storage.structural_array_names()]
    base = structural + [np.asarray(storage.node_state[row])]
    learned = [np.asarray(storage.node_learned_bias_delta[row]), np.asarray(storage.edge_learned_forward_gate_delta[row])]
    eligibility = [
        np.asarray(storage.node_eligibility_value[row]), np.asarray(storage.node_eligibility_fast_value[row]),
        np.asarray(storage.node_eligibility_age[row]), np.asarray(storage.eligibility_value[row]),
        np.asarray(storage.eligibility_fast_value[row]), np.asarray(storage.eligibility_age[row]),
    ]
    return _sha_parts(*base), _sha_parts(*learned), _sha_parts(*eligibility)


def _match_indices(activation: Any) -> tuple[list[int], list[int]]:
    names = subject_vm_input_port_names(activation)
    all_indices = [i for i, name in enumerate(names) if "-source-recall-position-" in name]
    effective = [
        i for i, name in enumerate(names)
        if "-source-recall-position-" in name
        and any(f"position-{position}-" in name for position in EFFECTIVE_MATCH_POSITIONS)
    ]
    expected_all = int(OBJECTIVE_ITEM_CAPACITY) * int(MATCH_POSITION_COUNT)
    expected_effective = int(OBJECTIVE_ITEM_CAPACITY) * int(MULTI_EVIDENCE_K)
    if len(all_indices) != expected_all or len(effective) != expected_effective:
        raise RuntimeError("source-recall natural-use match port indexing drifted")
    return all_indices, effective


def _structural_supply(storage: Any, rows: np.ndarray, effective_indices: list[int], all_indices: list[int]) -> dict[str, Any]:
    all_set, effective_set = set(all_indices), set(effective_indices)
    records = []
    all_count = effective_count = 0
    for row in np.asarray(rows, dtype=np.int32).tolist():
        for node in np.flatnonzero(storage.node_expressed[row]).tolist():
            port = int(storage.node_input_port[row, node]); gate = float(storage.node_input_gate[row, node])
            if gate == 0.0 or port not in all_set:
                continue
            all_count += 1
            is_effective = port in effective_set
            effective_count += int(is_effective)
            records.append({
                "row": row, "owner_entity_id": int(storage.owner_entity_id[row]),
                "owner_subject_id": int(storage.owner_subject_id[row]), "node": int(node),
                "input_port": port, "input_gate": gate, "effective": bool(is_effective),
            })
    return {"all_abi_binding_count": all_count, "effective_binding_count": effective_count, "bindings": records}


class ActivationCollector:
    def __init__(self, condition: str):
        self.condition = condition
        self.activation_serial = 0
        self.records: list[dict[str, Any]] = []

    def wrapper(self, original: Any):
        def execute(storage: Any, *args: Any, **kwargs: Any) -> Any:
            rows = np.asarray(kwargs["rows"], dtype=np.int32)
            raw_inputs = np.asarray(kwargs["input_values"], dtype=np.float32)
            all_indices, effective_indices = _match_indices(storage.cfg.activation)
            nonmatch_indices = np.asarray([i for i in range(raw_inputs.shape[1]) if i not in set(all_indices)], dtype=np.int64)
            executed_inputs = raw_inputs.copy()
            if self.condition == "source_recall_match_neural_cut":
                executed_inputs[:, all_indices] = 0.0
            call_kwargs = dict(kwargs); call_kwargs["input_values"] = executed_inputs
            pre = []
            tick = int(kwargs["tick"]); ordinal = int(kwargs.get("cognition_ordinal", 1))
            recalled = kwargs.get("recalled_tokens"); feedback = kwargs.get("feedback_values")
            for pos, row in enumerate(rows.tolist()):
                base_sha, learned_sha, eligibility_sha = _row_hashes(storage, row)
                raw_match = raw_inputs[pos, all_indices].astype(np.float32)
                effective_match = raw_inputs[pos, effective_indices].astype(np.float32)
                due_bindings = 0
                effective_set = set(effective_indices)
                for node in np.flatnonzero(storage.node_expressed[row]).tolist():
                    port = int(storage.node_input_port[row, node]); gate = float(storage.node_input_gate[row, node])
                    if port not in effective_set or gate == 0.0 or float(raw_inputs[pos, port]) == 0.0:
                        continue
                    period = int(storage.node_activation_period[row, node])
                    if period > 0 and tick % period == 0:
                        due_bindings += 1
                supply = _structural_supply(storage, np.asarray([row], dtype=np.int32), effective_indices, all_indices)
                rec_row = None if recalled is None else np.asarray(recalled)[pos]
                fb_row = None if feedback is None else np.asarray(feedback)[pos]
                pre.append({
                    "activation_serial": self.activation_serial, "batch_position": pos, "tick": tick,
                    "cognition_ordinal": ordinal, "row": row,
                    "owner_entity_id": int(storage.owner_entity_id[row]), "owner_subject_id": int(storage.owner_subject_id[row]),
                    "raw_match_values": raw_match.tolist(),
                    "effective_match_nonzero_count": int(np.count_nonzero(effective_match)),
                    "effective_structural_binding_count": int(supply["effective_binding_count"]),
                    "active_effective_match_binding_count": int(due_bindings),
                    "raw_input_sha256": _sha_parts(raw_inputs[pos]),
                    "nonmatch_input_sha256": _sha_parts(raw_inputs[pos, nonmatch_indices]),
                    "executed_input_sha256": _sha_parts(executed_inputs[pos]),
                    "raw_context_sha256": _sha_parts(rec_row, fb_row, tick, ordinal),
                    "pre_base_state_sha256": base_sha,
                    "pre_learned_state_sha256": learned_sha,
                    "pre_eligibility_state_sha256": eligibility_sha,
                })
            result = original(storage, *args, **call_kwargs)
            plasticity = result.feedback_plasticity
            for pos, row in enumerate(rows.tolist()):
                post_base, post_learned, post_eligibility = _row_hashes(storage, row)
                feedback_updated = 0
                feedback_l1 = 0.0
                if plasticity is not None:
                    feedback_updated = int(plasticity.updated_nodes[pos]) + int(plasticity.updated_edges[pos])
                    feedback_l1 = float(plasticity.applied_l1_delta[pos])
                item = {
                    **pre[pos],
                    "action_potentials": np.asarray(result.action_potentials[pos], dtype=np.float32).tolist(),
                    "action_potential_sha256": _sha_parts(np.asarray(result.action_potentials[pos], dtype=np.float32)),
                    "post_base_state_sha256": post_base,
                    "post_learned_state_sha256": post_learned,
                    "post_eligibility_state_sha256": post_eligibility,
                    "feedback_updated_targets": feedback_updated,
                    "feedback_applied_l1_delta": feedback_l1,
                    "neural_cut": self.condition == "source_recall_match_neural_cut",
                }
                item["record_serial"] = len(self.records)
                self.records.append(item)
            self.activation_serial += 1
            return result
        return execute


def _run_condition(*, seed: int, condition: str, output_root: Path) -> dict[str, Any]:
    if condition not in CONDITIONS:
        raise ValueError(f"unknown source-recall natural-use condition: {condition}")
    base = NAT.load_config("configs/mvp_small.json")
    subject = subject_vm_config()
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES),
        run=replace(base.run, seed=int(seed), ticks=PANEL_TICKS, metrics_period=PANEL_TICKS + 1, checkpoint_period=PANEL_TICKS + 1),
        subject_vm=subject,
    )
    NAT.validate_config(cfg)
    output_root.mkdir(parents=True, exist_ok=False)
    simulation = NAT.Simulation(cfg, output_root / "run", backend="cpu")
    initial = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    graph_hash = NAT.randomize_graph_structure(simulation.subject_vm, initial, seed=int(seed))
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("source-recall natural-use requires SubjectVM storage")
    all_indices, effective_indices = _match_indices(subject.activation)
    founder_supply = _structural_supply(storage, initial, effective_indices, all_indices)
    collector = ActivationCollector(condition)
    original_execute = runtime_module.execute_activation
    runtime_module.execute_activation = collector.wrapper(original_execute)
    tick_records: list[dict[str, Any]] = []
    try:
        for _ in range(PANEL_TICKS):
            simulation.step()
            tick_records.append(NAT.record_tick(simulation))
    finally:
        runtime_module.execute_activation = original_execute
    base_report = NAT.summarize_records(tick_records, seed=int(seed), graph_hash=graph_hash)
    report = {
        "schema": ARM_SCHEMA,
        "study_id": STUDY_ID,
        "seed": int(seed),
        "condition": condition,
        "ticks": PANEL_TICKS,
        "graph_initializer_sha256": graph_hash,
        "input_port_schema": str(subject.activation.input_port_schema),
        "input_port_width": int(subject_vm_input_port_width(subject.activation)),
        "match_port_indices": all_indices,
        "effective_match_port_indices": effective_indices,
        "multi_evidence_max_results": MULTI_EVIDENCE_K,
        "founder_structural_supply": founder_supply,
        "activation_records": collector.records,
        "base_observer_summary": {k: v for k, v in base_report.items() if k != "tick_records"},
        "observer_feedback_to_subject_or_world": False,
        "goal_or_value_inference_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    (output_root / "arm_report.json").write_text(json.dumps(_jsonable(report), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def run_seed_pair(*, target: Path, output_root: Path, seed: int) -> dict[str, Any]:
    verify_target(project=PROJECT, target=target)
    if int(seed) not in PANEL_SEEDS:
        raise ValueError("seed outside frozen source-recall natural-use panel")
    output_root.mkdir(parents=True, exist_ok=True)
    final_dir = output_root / f"seed_{seed}"
    partial_dir = output_root / f"_partial_seed_{seed}"
    if final_dir.exists() or partial_dir.exists():
        raise FileExistsError(f"single-use seed output already exists: {seed}")
    partial_dir.mkdir()
    try:
        for condition in CONDITIONS:
            _run_condition(seed=int(seed), condition=condition, output_root=partial_dir / condition)
        (partial_dir / "pair_manifest.json").write_text(
            json.dumps({"seed": int(seed), "conditions": list(CONDITIONS), "scientific_assessment_performed": False}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        partial_dir.rename(final_dir)
    except Exception:
        raise
    return {"seed": int(seed), "status": "raw_pair_complete_assessment_not_run", "final_dir": str(final_dir)}


def _worker(args: tuple[str, str, int]) -> dict[str, Any]:
    target, output_root, seed = args
    return run_seed_pair(target=Path(target), output_root=Path(output_root), seed=seed)


def run_panel(*, target: Path, output_root: Path, max_workers: int) -> list[dict[str, Any]]:
    verify_target(project=PROJECT, target=target)
    if output_root.exists():
        raise FileExistsError("formal result root must be absent before single-use execution")
    output_root.mkdir(parents=True)
    args = [(str(target), str(output_root), int(seed)) for seed in PANEL_SEEDS]
    results: list[dict[str, Any]] = []
    workers = len(PANEL_SEEDS) if int(max_workers) == 0 else int(max_workers)
    if workers <= 0:
        raise ValueError("max-workers must be 0 or positive")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_worker, item): item[2] for item in args}
        for future in as_completed(futures):
            results.append(future.result())
    return sorted(results, key=lambda item: int(item["seed"]))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--max-workers", type=int, default=16)
    args = parser.parse_args()
    if args.seed is not None:
        result = run_seed_pair(target=args.target.resolve(), output_root=args.output_root.resolve(), seed=int(args.seed))
    else:
        result = run_panel(target=args.target.resolve(), output_root=args.output_root.resolve(), max_workers=int(args.max_workers))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
