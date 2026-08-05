"""T4 delayed-information recovery and lineage-echo audit.

The experiment keeps the T3 single latest-prior recall path unchanged and
injects a balanced, experiment-only signal-0 cue into the readout-only node.
The cue is absent on subsequent probe ticks, so any coordinate-30 recovery
must come from a retained ThoughtEvent.  A later opposite cue tests whether
residual echo suppresses new observation.  This is a representational probe,
not an ecological reward task or a language experiment.
"""
from __future__ import annotations

import argparse
import copy
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
import shutil
from typing import Any
from unittest.mock import patch

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..checkpointing import config_sha256
from ..runtime import sim as sim_module
from ..runtime import subject_vm_activation as activation_adapter
from ..runtime.sim import Simulation
from ..subject_vm.config import (
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
)
from .subject_vm_short_paired_study import (
    _canonical_sha256,
    _sha256_file,
    _write_json,
    bootstrap_profile,
    prime_fixed_bootstrap_graph,
)

THOUGHT_EVENT_T4_STUDY_SCHEMA = "se-subject-vm-thought-event-t4-delayed-utility-study-v1"
THOUGHT_EVENT_T4_RECORD_SCHEMA = "se-subject-vm-thought-event-t4-delayed-utility-seed-record-v1"

_ARM_SPECS: dict[str, str | None] = {
    "no-recall": None,
    "identity-recall": "identity",
    "rotate-one-coordinate-control": "rotate-one-coordinate-control",
    "zero-content-equal-cost-control": "zero-content-control",
}


@dataclass(frozen=True)
class ThoughtEventT4Parameters:
    seeds: tuple[int, ...]
    source_ticks: int = 2
    audit_ticks: int = 10
    bootstrap_subjects: int = 16
    capacity_per_subject: int = 16
    retention_ticks: int = 8
    max_parent_count: int = 4
    recall_ingress_node: int = 9
    recall_token_port: int = 30
    recall_gate: float = 0.25
    probe_input_port: int = 8
    counter_cue_lag: int = 4
    backend: str = "auto"

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T4 requires at least three unique seeds")
        if any(int(seed) < 0 for seed in self.seeds):
            raise ValueError("T4 seeds must be non-negative")
        if self.source_ticks != 2 or self.audit_ticks != 10:
            raise ValueError("T4 source/audit ticks are frozen at 2/10")
        if self.bootstrap_subjects != 16:
            raise ValueError("T4 bootstrap_subjects is frozen at 16")
        if self.capacity_per_subject != 16 or self.retention_ticks != 8:
            raise ValueError("T4 arena capacity/retention are frozen at 16/8")
        if self.max_parent_count != 4:
            raise ValueError("T4 max_parent_count is frozen at 4")
        if self.recall_ingress_node != 9 or self.recall_token_port != 30:
            raise ValueError("T4 recall ingress is frozen at node 9 / port 30")
        if float(self.recall_gate) != 0.25:
            raise ValueError("T4 recall gate is frozen at 0.25")
        if self.probe_input_port != 8:
            raise ValueError("T4 controlled cue is frozen at signal-0 input port 8")
        if self.counter_cue_lag != 4:
            raise ValueError("T4 counter cue lag is frozen at 4")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("T4 supports CPU or auto")


def _prepare_output(path: Path, *, overwrite: bool) -> None:
    if path.exists():
        if not overwrite:
            raise FileExistsError(path)
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=False)


def _thought_event_config(
    parameters: ThoughtEventT4Parameters,
    *,
    content_mode: str | None,
) -> SubjectVMThoughtEventConfig:
    recall = SubjectVMThoughtEventRecallConfig()
    if content_mode is not None:
        recall = SubjectVMThoughtEventRecallConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
            enabled=True,
            content_mode=str(content_mode),
            min_age_ticks=1,
            max_ingress_paths=1,
            search_per_slot_cost_units=1,
            read_base_cost_units=1,
            read_per_coordinate_cost_units=1,
            ingress_per_path_cost_units=1,
        )
    return SubjectVMThoughtEventConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
        enabled=True,
        capacity_per_subject=parameters.capacity_per_subject,
        max_parent_count=parameters.max_parent_count,
        retention_ticks=parameters.retention_ticks,
        emission_base_cost_units=1,
        emission_per_coordinate_cost_units=1,
        parent_link_cost_units=1,
        retention_per_event_tick_cost_units=1,
        recall=recall,
    )


def _run_config(
    base: Any,
    *,
    seed: int,
    parameters: ThoughtEventT4Parameters,
    content_mode: str | None,
) -> Any:
    run = replace(
        base.run,
        seed=int(seed),
        ticks=int(parameters.source_ticks + parameters.audit_ticks),
        metrics_period=100,
        checkpoint_period=1000,
        checkpoint_ticks=(),
        full_checkpoint_enabled=False,
    )
    subject_vm = replace(
        base.subject_vm,
        live_write=replace(base.subject_vm.live_write, enabled=False),
        thought_event=_thought_event_config(parameters, content_mode=content_mode),
    )
    return replace(base, run=run, subject_vm=subject_vm)


def _selected_rows(simulation: Simulation, subject_ids: tuple[int, ...]) -> np.ndarray:
    wanted = np.asarray(subject_ids, dtype=np.uint64)
    mask = simulation.entities.alive & np.isin(
        simulation.entities.primary_subject_id, wanted
    )
    rows = np.flatnonzero(mask).astype(np.int32)
    if rows.size != wanted.size:
        raise ValueError("T4 selected bootstrap subject set changed")
    return rows


def _balanced_cues(subject_ids: tuple[int, ...]) -> dict[int, float]:
    ordered = sorted(int(value) for value in subject_ids)
    if len(ordered) % 2:
        raise ValueError("T4 balanced cue panel requires an even subject count")
    return {subject: (-1.0 if index % 2 == 0 else 1.0) for index, subject in enumerate(ordered)}


def _cue_for_lag(base_cue: float, lag: int, counter_lag: int) -> float:
    if lag == 0:
        return float(base_cue)
    if lag == counter_lag:
        return float(-base_cue)
    return 0.0


def _step_with_controlled_cue(
    simulation: Simulation,
    *,
    subject_ids: tuple[int, ...],
    cue_by_subject: dict[int, float],
    audit_start_tick: int,
    parameters: ThoughtEventT4Parameters,
) -> None:
    original_adapter = activation_adapter.subject_vm_action_potentials
    original_builder = activation_adapter.build_objective_input_ports

    def adapter(sim: Simulation, active: np.ndarray, energy: np.ndarray, local_resources: np.ndarray, information: Any) -> np.ndarray | None:
        active_subjects = sim.entities.primary_subject_id[np.asarray(active, dtype=np.int32)]
        lag = int(sim.tick) - int(audit_start_tick)

        def build(**kwargs: Any) -> np.ndarray:
            values = original_builder(**kwargs)
            for index, subject in enumerate(active_subjects.tolist()):
                cue = cue_by_subject.get(int(subject))
                if cue is not None:
                    values[index, parameters.probe_input_port] = np.float32(
                        _cue_for_lag(cue, lag, parameters.counter_cue_lag)
                    )
            return values

        with patch.object(activation_adapter, "build_objective_input_ports", build):
            return original_adapter(sim, active, energy, local_resources, information)

    with patch.object(sim_module, "subject_vm_action_potentials", adapter):
        simulation.step()


def _event_slot(arena: Any, row: int, event_id: int) -> int:
    matches = np.flatnonzero(
        arena.event_valid[int(row)] & (arena.event_id[int(row)] == np.uint64(event_id))
    )
    if matches.size != 1:
        raise ValueError("T4 parent ThoughtEvent is not uniquely retained")
    return int(matches[0])


def _extract_tick(
    simulation: Simulation,
    *,
    event_tick: int,
    audit_start_tick: int,
    subject_ids: tuple[int, ...],
    cue_by_subject: dict[int, float],
    parameters: ThoughtEventT4Parameters,
) -> dict[str, np.ndarray]:
    arena = simulation.subject_vm.thought_event_arena
    trace = simulation.subject_vm.trace_storage
    if arena is None or trace is None:
        raise ValueError("T4 requires ThoughtEvent arena and legacy trace")
    rows = _selected_rows(simulation, subject_ids)
    mask = arena.event_valid[rows] & (arena.event_tick[rows] == int(event_tick))
    local_rows, slots = np.nonzero(mask)
    if slots.size != len(subject_ids):
        raise ValueError("T4 did not emit one event per selected subject")
    event_rows = rows[local_rows]
    order = np.argsort(arena.subject_id[event_rows, slots], kind="stable")
    event_rows, slots = event_rows[order], slots[order]

    trace_mask = trace.event_valid[rows] & (trace.event_tick[rows] == int(event_tick))
    t_local, t_slots = np.nonzero(trace_mask)
    trace_rows = rows[t_local]
    t_order = np.argsort(trace.subject_id[trace_rows, t_slots], kind="stable")
    trace_rows, t_slots = trace_rows[t_order], t_slots[t_order]
    if slots.size != t_slots.size or not np.array_equal(
        arena.event_id[event_rows, slots], trace.event_id[trace_rows, t_slots]
    ):
        raise ValueError("T4 ThoughtEvent/trace identity mismatch")

    count = slots.size
    parent_event_id = np.zeros(count, dtype=np.uint64)
    parent_tick = np.full(count, -1, dtype=np.int64)
    parent_token = np.zeros((count, arena.token_width), dtype=np.float32)
    root_event_id = np.zeros(count, dtype=np.uint64)
    depth = np.zeros(count, dtype=np.int64)
    for index, (row, slot) in enumerate(zip(event_rows.tolist(), slots.tolist(), strict=True)):
        parent_count = int(arena.parent_count[row, slot])
        if parent_count not in {0, 1}:
            raise ValueError("T4 supports one-parent chains only")
        if parent_count == 1:
            parent_id = int(arena.parent_event_id[row, slot, 0])
            pslot = _event_slot(arena, row, parent_id)
            parent_event_id[index] = np.uint64(parent_id)
            parent_tick[index] = arena.event_tick[row, pslot]
            parent_token[index] = arena.token[row, pslot]

    subjects = arena.subject_id[event_rows, slots].astype(np.uint64)
    lag = int(event_tick) - int(audit_start_tick)
    base_cue = np.asarray([cue_by_subject[int(v)] for v in subjects.tolist()], dtype=np.float32)
    current_cue = np.asarray(
        [_cue_for_lag(float(value), lag, parameters.counter_cue_lag) for value in base_cue],
        dtype=np.float32,
    )
    latest_cue = np.where(lag < parameters.counter_cue_lag, base_cue, -base_cue).astype(np.float32)
    return {
        "event_id": arena.event_id[event_rows, slots].copy(),
        "entity_id": arena.entity_id[event_rows, slots].copy(),
        "subject_id": subjects,
        "tick": np.full(count, int(event_tick), dtype=np.int64),
        "lag": np.full(count, lag, dtype=np.int64),
        "base_cue": base_cue,
        "current_cue": current_cue,
        "latest_cue": latest_cue,
        "token": arena.token[event_rows, slots].copy(),
        "parent_count": arena.parent_count[event_rows, slots].copy(),
        "parent_event_id": parent_event_id,
        "parent_tick": parent_tick,
        "parent_token": parent_token,
        "root_event_id": root_event_id,
        "lineage_depth": depth,
        "action_id": trace.action_id[trace_rows, t_slots].copy(),
        "sampled_probability": trace.sampled_probability[trace_rows, t_slots].copy(),
        "action_potentials": trace.action_potentials[trace_rows, t_slots].copy(),
    }


def _save_npz(path: Path, records: list[dict[str, np.ndarray]]) -> None:
    arrays = {
        key: np.concatenate([record[key] for record in records], axis=0)
        for key in records[0]
    }
    np.savez_compressed(path, **arrays)


def _run_arm(
    *,
    base_cfg: Any,
    seed: int,
    arm: str,
    content_mode: str | None,
    root: Path,
    parameters: ThoughtEventT4Parameters,
) -> dict[str, Any]:
    cfg = _run_config(copy.deepcopy(base_cfg), seed=seed, parameters=parameters, content_mode=content_mode)
    arm_root = root / arm / f"seed_{seed}"
    simulation = Simulation(cfg, arm_root / "run", backend=parameters.backend)
    for _ in range(parameters.source_ticks):
        simulation.step()
    arena = simulation.subject_vm.thought_event_arena
    if arena is None or np.any(arena.event_valid):
        raise ValueError("T4 arena must be empty before bootstrap")
    recall_enabled = content_mode is not None
    lineage = prime_fixed_bootstrap_graph(
        simulation,
        bootstrap_subjects=parameters.bootstrap_subjects,
        target_family="edge_forward_gate",
        edge_carrier_enabled=True,
        readout_input_port=11,
        second_readout_input_port=parameters.probe_input_port,
        recall_ingress_node=(parameters.recall_ingress_node if recall_enabled else None),
        recall_token_port=(parameters.recall_token_port if recall_enabled else None),
        recall_gate=(parameters.recall_gate if recall_enabled else 0.0),
    )
    subject_ids = tuple(int(value) for value in lineage["primed_subject_ids"])
    cue_by_subject = _balanced_cues(subject_ids)
    audit_start_tick = int(simulation.tick)
    records: list[dict[str, np.ndarray]] = []
    lifecycle: list[dict[str, Any]] = []
    for _ in range(parameters.audit_ticks):
        event_tick = int(simulation.tick)
        _step_with_controlled_cue(
            simulation,
            subject_ids=subject_ids,
            cue_by_subject=cue_by_subject,
            audit_start_tick=audit_start_tick,
            parameters=parameters,
        )
        record = _extract_tick(
            simulation,
            event_tick=event_tick,
            audit_start_tick=audit_start_tick,
            subject_ids=subject_ids,
            cue_by_subject=cue_by_subject,
            parameters=parameters,
        )
        if not recall_enabled:
            record["root_event_id"] = record["event_id"].copy()
            record["lineage_depth"] = np.zeros(record["event_id"].size, dtype=np.int64)
        elif not records:
            record["root_event_id"] = record["event_id"].copy()
            record["lineage_depth"] = np.zeros(record["event_id"].size, dtype=np.int64)
        else:
            previous = records[-1]
            if not np.array_equal(record["parent_event_id"], previous["event_id"]):
                raise ValueError("T4 latest-parent lineage is not a one-tick chain")
            record["root_event_id"] = previous["root_event_id"].copy()
            record["lineage_depth"] = previous["lineage_depth"] + 1
        records.append(record)
        rows = _selected_rows(simulation, subject_ids)
        lifecycle.append({
            "event_tick": event_tick,
            "stored_events": int(np.count_nonzero(arena.event_valid[rows])),
            "thought_event_accounting": asdict(simulation.subject_vm.thought_event_accounting),
            "recall_accounting": asdict(simulation.subject_vm.thought_event_recall_accounting),
        })
    event_path = arm_root / "thought_events.npz"
    event_path.parent.mkdir(parents=True, exist_ok=True)
    _save_npz(event_path, records)
    record: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T4_RECORD_SCHEMA,
        "project_version": __version__,
        "arm": arm,
        "content_mode": content_mode,
        "seed": int(seed),
        "config_sha256": config_sha256(cfg),
        "bootstrap_subject_ids": list(subject_ids),
        "bootstrap_lineage": lineage,
        "cue_by_subject": {str(k): v for k, v in cue_by_subject.items()},
        "event_file": event_path.relative_to(root).as_posix(),
        "event_file_sha256": _sha256_file(event_path),
        "lifecycle": lifecycle,
        "final_thought_event_accounting": asdict(simulation.subject_vm.thought_event_accounting),
        "final_recall_accounting": asdict(simulation.subject_vm.thought_event_recall_accounting),
        "final_arena": arena.diagnostics(),
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(arm_root / "seed_record.json", record)
    return record


def _load_events(root: Path, arm: str, seed: int) -> dict[str, np.ndarray]:
    return dict(np.load(root / arm / f"seed_{seed}" / "thought_events.npz"))


def _compare_arms(root: Path, seed: int) -> dict[str, Any]:
    arrays = {arm: _load_events(root, arm, seed) for arm in _ARM_SPECS}
    reference = arrays["no-recall"]
    semantic_fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_cue",
        "current_cue", "latest_cue", "action_id", "sampled_probability", "action_potentials",
    )
    identity: dict[str, dict[str, bool]] = {}
    for arm, value in arrays.items():
        identity[arm] = {field: bool(np.array_equal(reference[field], value[field])) for field in semantic_fields}
        if not all(identity[arm].values()):
            raise ValueError("T4 arm changed event/action/probe semantics")
    zero = arrays["zero-content-equal-cost-control"]
    if not np.array_equal(reference["token"], zero["token"]):
        raise ValueError("T4 zero-content control changed token")
    return {"seed": int(seed), "semantic_identity": identity, "zero_content_token_identity": True}


def run_thought_event_t4_study(
    config_path: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT4Parameters,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    if not config_source.is_file():
        raise FileNotFoundError(config_source)
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base_cfg = load_config(config_source)
    profiles = {
        arm: bootstrap_profile(
            target_family="edge_forward_gate",
            edge_carrier_enabled=True,
            readout_input_port=11,
            second_readout_input_port=parameters.probe_input_port,
            recall_ingress_node=(parameters.recall_ingress_node if mode is not None else None),
            recall_token_port=(parameters.recall_token_port if mode is not None else None),
            recall_gate=(parameters.recall_gate if mode is not None else 0.0),
        )
        for arm, mode in _ARM_SPECS.items()
    }
    _write_json(root / "bootstrap_profiles.json", profiles)
    records = [
        _run_arm(
            base_cfg=base_cfg,
            seed=int(seed),
            arm=arm,
            content_mode=mode,
            root=root,
            parameters=parameters,
        )
        for arm, mode in _ARM_SPECS.items()
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T4_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "arms": {arm: {"content_mode": mode, "recall_enabled": mode is not None} for arm, mode in _ARM_SPECS.items()},
        "seed_records": records,
        "cross_arm_identity": [_compare_arms(root, int(seed)) for seed in parameters.seeds],
        "controlled_probe": {
            "input_port": parameters.probe_input_port,
            "pulse_lag": 0,
            "counter_cue_lag": parameters.counter_cue_lag,
            "other_lags_current_input_zero": True,
            "balanced_bipolar_cue": True,
            "environment_or_reward_change": False,
        },
        "runtime_learning_mechanism_change": False,
        "single_latest_prior_path_unchanged": True,
        "random_retrieval_enabled": False,
        "query_network_enabled": False,
        "multi_head_enabled": False,
        "retention_policy_change": False,
        "language_or_signal_channel_change": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def _parse_seeds(value: str) -> tuple[int, ...]:
    return tuple(int(item.strip()) for item in value.split(",") if item.strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--seeds", default="12701,12702,12703,12704,12705,12706,12707,12708,12709")
    parser.add_argument("--source-ticks", type=int, default=2)
    parser.add_argument("--audit-ticks", type=int, default=10)
    parser.add_argument("--bootstrap-subjects", type=int, default=16)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_thought_event_t4_study(
        args.config,
        output_dir=args.output,
        overwrite=args.overwrite,
        parameters=ThoughtEventT4Parameters(
            seeds=_parse_seeds(args.seeds),
            source_ticks=args.source_ticks,
            audit_ticks=args.audit_ticks,
            bootstrap_subjects=args.bootstrap_subjects,
            backend=args.backend,
        ),
    )
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
