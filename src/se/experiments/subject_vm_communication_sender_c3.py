"""Controlled C3 qualification for evolvable Subject-Graph signal emission.

This study qualifies only the sender-side bridge:
ThoughtEvent recall -> ordinary node state -> role-neutral three-carrier readout
-> existing physical direct-message transport -> the already-qualified C1
neutral receiver-event batch.  It does not qualify communication benefit,
language, structured sensory ingress, or semantic carrier ownership.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..runtime.signalling import emit_actor_signals
from ..runtime.sim import Simulation
from ..subject_vm.config import (
    SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_SCHEMA,
    SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA,
    SubjectVMSignalProjectionConfig,
    SubjectVMSignalProjectionEvolutionConfig,
    SubjectVMSignalProjectionPhysicalCostConfig,
)
from ..subject_vm.runtime import SubjectVMRuntime
from ..subject_vm.thought_event import SubjectVMThoughtEventAppendBatch
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import (
    Parameters as ChainParameters,
    _arm_subject_vm,
    _configure_graph,
)

SCHEMA = "se-subject-vm-communication-sender-c3-study-v1"
RECORD_SCHEMA = "se-subject-vm-communication-sender-c3-seed-record-v1"
SEEDS = (15021, 15022, 15023, 15024, 15025, 15026)
CONDITIONS = (
    "thought-content-projection",
    "zero-content-equal-cost",
    "projection-disabled-legacy",
)
SAFE_ENERGY_PER_COST_UNIT = 0.0000078125


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    pairs: int = 12
    recall_port: int = 27
    thought_value: float = 2.0
    carrier_width: int = 3
    output_clip: float = 2.0
    max_active_paths: int = 1
    active_path_cost_units: int = 2
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("C3 seed panel changed")
        if self.pairs != 12 or self.recall_port != 27:
            raise ValueError("C3 paired/recalled-content contract changed")
        if (self.carrier_width, self.max_active_paths) != (3, 1):
            raise ValueError("C3 role-neutral carrier geometry changed")
        if self.output_clip != 2.0 or self.thought_value != 2.0:
            raise ValueError("C3 controlled carrier magnitude changed")
        if self.active_path_cost_units != 2 or self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("C3 physical cost scale changed")


def _projection_config(p: Parameters, *, evolution: bool = False) -> SubjectVMSignalProjectionConfig:
    return SubjectVMSignalProjectionConfig(
        schema=SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA,
        enabled=True,
        carrier_width=p.carrier_width,
        output_clip=p.output_clip,
        max_active_paths=p.max_active_paths,
        evolution=(
            SubjectVMSignalProjectionEvolutionConfig(
                schema=SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=1.0,
                port_mutation_probability=0.0,
                gate_mutation_probability=1.0,
                gate_mutation_std=0.25,
                gate_min=-2.0,
                gate_max=2.0,
            )
            if evolution
            else SubjectVMSignalProjectionEvolutionConfig()
        ),
        physical_cost=SubjectVMSignalProjectionPhysicalCostConfig(
            schema=SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA,
            enabled=True,
            active_path_cost_units=p.active_path_cost_units,
            energy_per_cost_unit=p.energy_per_cost_unit,
        ),
    )


def _condition_config(base: Any, condition: str, p: Parameters) -> Any:
    svm = _arm_subject_vm(base, "intact-chain")
    if condition != "projection-disabled-legacy":
        svm = replace(svm, signal_projection=_projection_config(p))
    return replace(
        base,
        subject_vm=svm,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=0.0,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=max(int(base.information.direct_message_capacity), p.pairs),
        ),
    )


def _append_roots(sim: Simulation, rows: np.ndarray, seed: int, value: float, p: Parameters) -> np.ndarray:
    arena = sim.subject_vm.thought_event_arena
    if arena is None:
        raise ValueError("C3 requires ThoughtEvent arena")
    event_ids = np.uint64(seed) * np.uint64(1_000_000) + np.arange(1, rows.size + 1, dtype=np.uint64)
    tokens = np.zeros((rows.size, 32), dtype=np.float32)
    tokens[:, p.recall_port] = np.float32(value)
    entity_ids = sim.entities.entity_id[rows]
    subject_ids = sim.entities.primary_subject_id[rows]
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=0,
            rows=rows,
            event_ids=event_ids,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
            emitted=np.ones(rows.size, dtype=bool),
            tokens=tokens,
            parent_count=np.zeros(rows.size, dtype=np.uint8),
            parent_event_ids=np.zeros((rows.size, sim.subject_vm.cfg.thought_event.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((rows.size, sim.subject_vm.cfg.thought_event.max_parent_count), dtype=np.float32),
        ),
        owner_entity_ids=entity_ids,
        owner_subject_ids=subject_ids,
        accounting=sim.subject_vm.thought_event_accounting,
    )
    return event_ids


def _plan_payload(plan: Any) -> list[dict[str, Any]]:
    return [
        {
            "channel": int(batch.channel),
            "emitter": str(batch.emitter),
            "cell_ids": np.asarray(batch.cell_ids, dtype=np.int64).astype(int).tolist(),
            "strengths": np.asarray(batch.strengths, dtype=np.float32).astype(float).tolist(),
        }
        for batch in plan.batches
    ]


def _pending_payload(sim: Simulation) -> dict[str, Any]:
    if not sim.information.pending_messages:
        return {"count": 0, "payloads": [], "source_ids": [], "receiver_ids": [], "event_ids": []}
    batches = sim.information.pending_messages
    return {
        "count": int(sum(batch.source_ids.size for batch in batches)),
        "payloads": np.concatenate([batch.payloads for batch in batches]).astype(float).tolist(),
        "source_ids": np.concatenate([batch.source_ids for batch in batches]).astype(int).tolist(),
        "receiver_ids": np.concatenate([batch.receiver_ids for batch in batches]).astype(int).tolist(),
        "event_ids": np.concatenate([batch.event_ids for batch in batches]).astype(int).tolist(),
    }


def _run_condition(base: Any, seed: int, condition: str, p: Parameters, root: Path) -> dict[str, Any]:
    cfg = _condition_config(base, condition, p)
    sim = Simulation(cfg, root / f"seed_{seed}" / condition, backend="cpu")
    senders = np.arange(p.pairs, dtype=np.int32)
    receivers = np.arange(p.pairs, 2 * p.pairs, dtype=np.int32)
    _configure_graph(sim.subject_vm, replace(ChainParameters(), subjects=p.pairs))
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("C3 requires Subject VM storage")
    if condition != "projection-disabled-legacy":
        storage.node_signal_port[senders, 8] = (np.arange(p.pairs) % p.carrier_width).astype(np.int16)
        storage.node_signal_gate[senders, 8] = np.float32(1.0)
    storage.validate_internal()
    content_value = p.thought_value if condition == "thought-content-projection" else 0.0
    event_ids = _append_roots(sim, senders, seed, content_value, p)
    activation = sim.subject_vm.activate(
        rows=senders,
        input_values=np.zeros((p.pairs, 16), dtype=np.float32),
        tick=1,
        output_width=8,
        contribution_trace_rows=senders,
    )
    recalled_ids = np.asarray(
        [int(item["recalled_event_id"]) for item in activation.contribution_trace.records],
        dtype=np.uint64,
    )
    node_state = storage.node_state[senders, 8, 0].copy()
    cells = sim.spatial.cell_ids(sim.entities.x[senders], sim.entities.y[senders])
    local_resources = sim.environment.cell_values(cells)
    energy_before = sim.entities.energy[senders].astype(np.float64).copy()
    plan, direct_count, total_signal_energy, projection = emit_actor_signals(
        sim,
        senders,
        cells,
        local_resources,
        receivers,
        np.ones(p.pairs, dtype=np.float32),
    )
    energy_after = sim.entities.energy[senders].astype(np.float64).copy()
    pending = _pending_payload(sim)
    events = sim.information._receive_direct_events(
        np.arange(2 * p.pairs, dtype=np.int32),
        sim.entities.entity_id,
        np.full(sim.entities.entity_id.shape, 2.0, dtype=np.float32),
        run_seed=cfg.run.seed,
        tick=2,
    )
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "condition": condition,
        "root_event_ids": event_ids.astype(int).tolist(),
        "recalled_event_ids": recalled_ids.astype(int).tolist(),
        "node_state": node_state.astype(float).tolist(),
        "signal_ports": storage.node_signal_port[senders, 8].astype(int).tolist(),
        "signal_gates": storage.node_signal_gate[senders, 8].astype(float).tolist(),
        "projection": None if projection is None else {
            "carriers": projection.carriers.astype(float).tolist(),
            "active_path_count": projection.active_path_count.astype(int).tolist(),
            "cost_units": projection.counted_cost_units.astype(int).tolist(),
            "physical_energy": projection.physical_energy.astype(float).tolist(),
        },
        "public_plan": _plan_payload(plan),
        "direct_message_count": int(direct_count),
        "pending_direct": pending,
        "receiver_events": {
            "size": int(events.size),
            "event_ids": events.event_ids.astype(int).tolist(),
            "source_ids": events.source_ids.astype(int).tolist(),
            "receiver_ids": events.receiver_ids.astype(int).tolist(),
            "emit_ticks": events.emit_ticks.astype(int).tolist(),
            "scheduled_receive_ticks": events.scheduled_receive_ticks.astype(int).tolist(),
            "receive_tick": int(events.receive_tick),
            "carrier_values": events.carrier_values.astype(float).tolist(),
        },
        "energy_before": energy_before.astype(float).tolist(),
        "energy_after": energy_after.astype(float).tolist(),
        "total_signal_energy": float(total_signal_energy),
        "base_signal_cost_per_sender": float(cfg.entities.signal_cost),
        "thought_event_accounting": asdict(sim.subject_vm.thought_event_accounting),
        "recall_accounting": asdict(sim.subject_vm.thought_event_recall_accounting),
        "signal_projection_accounting": asdict(sim.subject_vm.signal_projection_accounting),
    }


def _inheritance_probe(base: Any, seed: int, p: Parameters) -> dict[str, Any]:
    svm = replace(_arm_subject_vm(base, "intact-chain"), signal_projection=_projection_config(p, evolution=True))
    parents = np.arange(3, dtype=np.int32)
    children = np.arange(3, 6, dtype=np.int32)
    entity_ids = np.zeros(6, dtype=np.uint64)
    subject_ids = np.zeros(6, dtype=np.uint64)
    entity_ids[parents] = np.arange(seed * 100 + 1, seed * 100 + 4, dtype=np.uint64)
    subject_ids[parents] = np.arange(seed * 1000 + 1, seed * 1000 + 4, dtype=np.uint64)
    entity_ids[children] = np.arange(seed * 100 + 11, seed * 100 + 14, dtype=np.uint64)
    subject_ids[children] = np.arange(seed * 1000 + 11, seed * 1000 + 14, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=6,
        active_rows=parents,
        entity_ids=entity_ids[parents],
        subject_ids=subject_ids[parents],
    )
    _configure_graph(runtime, replace(ChainParameters(), subjects=3))
    storage = runtime.storage
    assert storage is not None
    storage.node_signal_port[parents, 8] = np.asarray([0, 1, 2], dtype=np.int16)
    storage.node_signal_gate[parents, 8] = np.asarray([0.5, 0.75, 1.0], dtype=np.float32)
    storage.validate_internal()
    parent_ports = storage.node_signal_port[parents, 8].copy()
    parent_gates = storage.node_signal_gate[parents, 8].copy()
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    return {
        "parent_ports": parent_ports.astype(int).tolist(),
        "child_ports": storage.node_signal_port[children, 8].astype(int).tolist(),
        "parent_gates": parent_gates.astype(float).tolist(),
        "child_gates": storage.node_signal_gate[children, 8].astype(float).tolist(),
        "accounting": asdict(runtime.signal_projection_accounting),
    }


def run(config: str | Path, output: str | Path, *, parameters: Parameters = Parameters(), overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    config_path = Path(config).resolve()
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    base = load_config(config_path)
    records = []
    for seed in parameters.seeds:
        per_condition = {
            condition: _run_condition(base, seed, condition, parameters, root)
            for condition in CONDITIONS
        }
        records.append({
            "seed": int(seed),
            "conditions": per_condition,
            "inheritance_probe": _inheritance_probe(base, seed, parameters),
        })
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "conditions": list(CONDITIONS),
        "records": records,
        "carrier_coordinates_semantically_unowned": True,
        "public_environment_signal_field_changed": False,
        "subject_vm_input_port_schema_changed": False,
        "structured_ingress_enabled": False,
        "communication_factorial_run": False,
        "language_or_value_claim_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run(args.config, args.output, overwrite=args.overwrite)
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
