"""C4 causal communication factorial over the qualified C1--C3 substrate.

A sender observes a balanced cue only through its own retained ThoughtEvent.
The cue is projected by C3 into one semantically-unowned physical carrier and
transmitted through the existing direct SignalEvent channel.  The receiver's
fixed-bootstrap graph maps the received carrier amplitude into a real policy
action.  Reactive/current-visible trials causally silence communication at the
receiver decision while preserving sender thought/projection/transport work.

This is a communication mechanism experiment, not language or ecological
fitness evidence.  The fixed sender/receiver protocol is an instrument only.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action, ParametricPolicy
from ..runtime.signalling import emit_actor_signals
from ..runtime.sim import Simulation
from ..subject_vm.activation import OP_LINEAR
from ..subject_vm.config import (
    SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA,
    SubjectVMSignalProjectionConfig,
    SubjectVMSignalProjectionPhysicalCostConfig,
)
from ..subject_vm.ports import build_objective_input_ports
from ..subject_vm.thought_event import SubjectVMThoughtEventAppendBatch
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import (
    Parameters as ChainParameters,
    _arm_subject_vm,
    _configure_graph,
    _empty_information,
)

SCHEMA = "se-subject-vm-communication-causal-c4-study-v1"
SEEDS = (15031, 15032, 15033, 15034, 15035, 15036)
CONDITIONS = ("receiver-current-visible", "sender-only-asymmetric")
ARMS = (
    "intact-communication",
    "shuffled-sender-content-equal-cost",
    "zero-content-equal-cost",
    "transport-cut-equal-sender-cost",
    "receiver-cut-equal-sender-transport",
    "no-direct-communication-no-projection-cost",
)
SAFE_SCALE = 0.0000078125


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    pairs: int = 12
    recall_port: int = 27
    low_carrier: float = 1.82
    high_carrier: float = 2.0
    receiver_threshold: float = 1.91
    receiver_output_gate: float = 100.0
    policy_temperature: float = 0.2
    active_path_cost_units: int = 2
    energy_per_cost_unit: float = SAFE_SCALE

    def validate(self) -> None:
        if self.seeds != SEEDS or self.pairs != 12 or self.recall_port != 27:
            raise ValueError("C4 seed/pair/recall contract changed")
        if (self.low_carrier, self.high_carrier, self.receiver_threshold) != (1.82, 2.0, 1.91):
            raise ValueError("C4 carrier code/threshold changed")
        if self.receiver_output_gate != 100.0 or self.policy_temperature != 0.2:
            raise ValueError("C4 receiver policy instrument changed")
        if self.active_path_cost_units != 2 or self.energy_per_cost_unit != SAFE_SCALE:
            raise ValueError("C4 projection cost changed")


def _projection(p: Parameters) -> SubjectVMSignalProjectionConfig:
    return SubjectVMSignalProjectionConfig(
        schema=SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA,
        enabled=True,
        carrier_width=3,
        output_clip=2.0,
        max_active_paths=1,
        physical_cost=SubjectVMSignalProjectionPhysicalCostConfig(
            schema=SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA,
            enabled=True,
            active_path_cost_units=p.active_path_cost_units,
            energy_per_cost_unit=p.energy_per_cost_unit,
        ),
    )


def _svm_for_arm(base: Any, arm: str, p: Parameters) -> Any:
    if arm == "shuffled-sender-content-equal-cost":
        svm = _arm_subject_vm(base, "shuffled-chain-equal-cost")
    elif arm == "zero-content-equal-cost":
        svm = _arm_subject_vm(base, "zero-content-equal-cost")
    else:
        svm = _arm_subject_vm(base, "intact-chain")
    if arm != "no-direct-communication-no-projection-cost":
        svm = replace(svm, signal_projection=_projection(p))
    return svm


def _cue_values(seed: int, count: int, p: Parameters) -> np.ndarray:
    ids = np.uint64(seed) * np.uint64(1_000_000) + np.arange(1, count + 1, dtype=np.uint64)
    with np.errstate(over="ignore"):
        keys = ids ^ (ids >> np.uint64(30))
        keys *= np.uint64(0xBF58476D1CE4E5B9)
        keys ^= keys >> np.uint64(27)
    order = np.argsort(keys, kind="stable")
    values = np.empty(count, dtype=np.float32)
    values[order[: count // 2]] = np.float32(p.low_carrier)
    values[order[count // 2 :]] = np.float32(p.high_carrier)
    return values


def _append_sender_roots(sim: Simulation, senders: np.ndarray, seed: int, values: np.ndarray, p: Parameters) -> np.ndarray:
    arena = sim.subject_vm.thought_event_arena
    if arena is None:
        raise ValueError("C4 requires ThoughtEvent arena")
    event_ids = np.uint64(seed) * np.uint64(1_000_000) + np.arange(1, senders.size + 1, dtype=np.uint64)
    tokens = np.zeros((senders.size, 32), dtype=np.float32)
    tokens[:, p.recall_port] = values
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=0,
            rows=senders,
            event_ids=event_ids,
            entity_ids=sim.entities.entity_id[senders],
            subject_ids=sim.entities.primary_subject_id[senders],
            emitted=np.ones(senders.size, dtype=bool),
            tokens=tokens,
            parent_count=np.zeros(senders.size, dtype=np.uint8),
            parent_event_ids=np.zeros((senders.size, sim.subject_vm.cfg.thought_event.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((senders.size, sim.subject_vm.cfg.thought_event.max_parent_count), dtype=np.float32),
        ),
        owner_entity_ids=sim.entities.entity_id[senders],
        owner_subject_ids=sim.entities.primary_subject_id[senders],
        accounting=sim.subject_vm.thought_event_accounting,
    )
    return event_ids


def _configure_receiver_graph(sim: Simulation, receivers: np.ndarray, p: Parameters) -> None:
    storage = sim.subject_vm.storage
    if storage is None or storage.node_capacity <= 12:
        raise ValueError("C4 receiver graph capacity missing")
    for node, action, output_gate in (
        (11, int(Action.MOVE_RESOURCE), p.receiver_output_gate),
        (12, int(Action.MOVE_SOCIAL), -p.receiver_output_gate),
    ):
        storage.node_expressed[receivers, node] = True
        storage.node_operator_id[receivers, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[receivers, node] = np.uint16(0)
        storage.node_input_port[receivers, node] = np.int16(8)
        storage.node_input_gate[receivers, node] = np.float32(1.0)
        storage.node_bias[receivers, node] = np.float32(-p.receiver_threshold)
        storage.node_recall_port[receivers, node] = np.int16(-1)
        storage.node_recall_gate[receivers, node] = np.float32(0.0)
        storage.node_trace_port[receivers, node] = np.int16(-1)
        storage.node_trace_gate[receivers, node] = np.float32(0.0)
        storage.node_output_port[receivers, node] = np.int16(action)
        storage.node_output_gate[receivers, node] = np.float32(output_gate)
    storage.validate_internal()


def _signals_from_events(sim: Simulation, events: Any, pairs: int, *, enabled: bool) -> np.ndarray:
    result = np.zeros((pairs, 3), dtype=np.float32)
    if not enabled or not events.size:
        return result
    legacy = sim.information._legacy_direct_message_plan(events, sim.cfg.run.seed, 1)
    messages, mask, *_ = legacy.materialize()
    # Receiver rows are 12..23 within active rows 0..23; one message max per pair.
    for pair in range(pairs):
        receiver_row = pairs + pair
        if np.any(mask[receiver_row]):
            result[pair] = messages[receiver_row, np.flatnonzero(mask[receiver_row])[0]]
    return result


def _receiver_actions(sim: Simulation, receivers: np.ndarray, signals: np.ndarray, p: Parameters) -> tuple[np.ndarray, np.ndarray]:
    inputs = build_objective_input_ports(
        energy=sim.entities.energy[receivers],
        max_energy=sim.cfg.entities.max_energy,
        integrity=sim.entities.integrity[receivers],
        fertility=sim.entities.fertility[receivers],
        local_resources=np.zeros((p.pairs, 4), dtype=np.float32),
        resource_capacity=sim.cfg.environment.resource_capacity,
        signals=signals,
        uncertainty=np.zeros((p.pairs, 3), dtype=np.float32),
        retained_policy_state=np.zeros((p.pairs, 4), dtype=np.float32),
    )
    activation = sim.subject_vm.activate(
        rows=receivers,
        input_values=inputs,
        tick=2,
        output_width=len(Action),
        contribution_trace_rows=receivers,
    )
    sim.subject_vm.discard_pending_thought_tokens()
    cfg = replace(sim.cfg, policy=replace(sim.cfg.policy, temperature=p.policy_temperature))
    policy = ParametricPolicy(cfg)
    genotype = np.zeros((p.pairs, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32)
    decision = policy.decide(
        active=np.arange(p.pairs, dtype=np.int32),
        stable_ids=sim.entities.entity_id[receivers],
        energy=sim.entities.energy[receivers],
        integrity=sim.entities.integrity[receivers],
        fertility=np.zeros(p.pairs, dtype=np.float32),
        genotype=genotype,
        memory=np.zeros((p.pairs, 4), dtype=np.float32),
        local_resources=np.zeros((p.pairs, 4), dtype=np.float32),
        resource_gradient=(np.zeros(p.pairs, dtype=np.float32), np.zeros(p.pairs, dtype=np.float32)),
        danger_gradient=(np.zeros(p.pairs, dtype=np.float32), np.zeros(p.pairs, dtype=np.float32)),
        group_direction=(np.zeros(p.pairs, dtype=np.float32), np.zeros(p.pairs, dtype=np.float32)),
        partners=np.zeros((p.pairs, 0), dtype=np.int32),
        info=_empty_information(p.pairs),
        run_seed=sim.cfg.run.seed,
        tick=2,
        subject_vm_potentials=activation.action_potentials,
        position_x=np.zeros(p.pairs, dtype=np.float32),
        position_y=np.zeros(p.pairs, dtype=np.float32),
        capture_categorical_sampling_trace=True,
    )
    return decision.action.astype(np.int32), activation.action_potentials.copy()


def _run_arm(base: Any, seed: int, condition: str, arm: str, p: Parameters, root: Path) -> dict[str, Any]:
    svm = _svm_for_arm(base, arm, p)
    cfg = replace(
        base,
        run=replace(base.run, seed=seed),
        subject_vm=svm,
        information=replace(base.information, channel_loss=0.0, receiver_noise=0.0, classification_error=0.0, source_noise=0.0, max_signal_delay=0, direct_message_capacity=max(base.information.direct_message_capacity, p.pairs)),
    )
    sim = Simulation(cfg, root / f"seed_{seed}" / condition / arm, backend="cpu")
    senders = np.arange(p.pairs, dtype=np.int32)
    receivers = np.arange(p.pairs, 2 * p.pairs, dtype=np.int32)
    _configure_graph(sim.subject_vm, replace(ChainParameters(), subjects=p.pairs))
    _configure_receiver_graph(sim, receivers, p)
    storage = sim.subject_vm.storage
    assert storage is not None
    if arm != "no-direct-communication-no-projection-cost":
        storage.node_signal_port[senders, 8] = np.int16(0)
        storage.node_signal_gate[senders, 8] = np.float32(1.0)
    storage.validate_internal()
    own_cues = _cue_values(seed, p.pairs, p)
    root_ids = _append_sender_roots(sim, senders, seed, own_cues, p)
    sender_activation = sim.subject_vm.activate(
        rows=senders,
        input_values=np.zeros((p.pairs, 16), dtype=np.float32),
        tick=1,
        output_width=len(Action),
        contribution_trace_rows=senders,
    )
    recalled_ids = [int(item["recalled_event_id"]) for item in sender_activation.contribution_trace.records]
    recalled_modes = [item["recall_content_mode"] for item in sender_activation.contribution_trace.records]
    sender_node_state = storage.node_state[senders, 8, 0].copy()
    sim.subject_vm.discard_pending_thought_tokens()
    if arm == "no-direct-communication-no-projection-cost":
        sim.direct_messages_enabled = False
    cells = sim.spatial.cell_ids(sim.entities.x[senders], sim.entities.y[senders])
    local = sim.environment.cell_values(cells)
    energy_before = sim.entities.energy[senders].astype(np.float64).copy()
    _, direct_count, _, projection = emit_actor_signals(sim, senders, cells, local, receivers, np.ones(p.pairs, dtype=np.float32))
    energy_after = sim.entities.energy[senders].astype(np.float64).copy()
    pending_count_before_cut = sum(batch.source_ids.size for batch in sim.information.pending_messages)
    if arm == "transport-cut-equal-sender-cost":
        sim.information.pending_messages.clear()
    events = sim.information._receive_direct_events(
        np.arange(2 * p.pairs, dtype=np.int32),
        sim.entities.entity_id,
        np.full(sim.entities.entity_id.shape, 2.0, dtype=np.float32),
        run_seed=cfg.run.seed,
        tick=1,
    )
    comm_decision_enabled = arm != "receiver-cut-equal-sender-transport"
    communication_signals = _signals_from_events(sim, events, p.pairs, enabled=comm_decision_enabled)
    decision_signals = (
        np.column_stack((own_cues, np.zeros((p.pairs, 2), dtype=np.float32))).astype(np.float32)
        if condition == "receiver-current-visible"
        else communication_signals
    )
    actions, potentials = _receiver_actions(sim, receivers, decision_signals, p)
    expected_resource = own_cues > np.float32(p.receiver_threshold)
    correct = np.where(expected_resource, actions == int(Action.MOVE_RESOURCE), actions == int(Action.MOVE_SOCIAL))
    projection_cost_units = 0 if projection is None else projection.total_counted_cost_units
    projection_energy = 0.0 if projection is None else projection.total_physical_energy
    return {
        "seed": seed,
        "condition": condition,
        "arm": arm,
        "own_cues": own_cues.astype(float).tolist(),
        "root_event_ids": root_ids.astype(int).tolist(),
        "recalled_event_ids": recalled_ids,
        "recall_content_modes": recalled_modes,
        "sender_node_state": sender_node_state.astype(float).tolist(),
        "projected_carriers": None if projection is None else projection.carriers.astype(float).tolist(),
        "projection_active_paths": 0 if projection is None else projection.total_active_paths,
        "projection_cost_units": int(projection_cost_units),
        "projection_energy": float(projection_energy),
        "sender_energy_debit": (energy_before - energy_after).astype(float).tolist(),
        "direct_message_count": int(direct_count),
        "pending_count_before_transport_cut": int(pending_count_before_cut),
        "receiver_event_count": int(events.size),
        "receiver_event_carriers": events.carrier_values.astype(float).tolist(),
        "communication_decision_signals": communication_signals.astype(float).tolist(),
        "decision_signals": decision_signals.astype(float).tolist(),
        "receiver_action_potentials": potentials.astype(float).tolist(),
        "receiver_actions": actions.astype(int).tolist(),
        "correct_count": int(np.count_nonzero(correct)),
        "thought_event_accounting": asdict(sim.subject_vm.thought_event_accounting),
        "recall_accounting": asdict(sim.subject_vm.thought_event_recall_accounting),
        "projection_accounting": asdict(sim.subject_vm.signal_projection_accounting),
        "study_only_transport_cut": arm == "transport-cut-equal-sender-cost",
        "study_only_receiver_decision_cut": arm == "receiver-cut-equal-sender-transport",
        "reactive_communication_decision_edge_silenced": condition == "receiver-current-visible",
    }


def run(config: str | Path, output: str | Path, *, parameters: Parameters = Parameters(), overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    config_path = Path(config).resolve(); root = Path(output).resolve()
    if root.exists():
        if not overwrite: raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    base = load_config(config_path)
    records = [_run_arm(base, seed, condition, arm, parameters, root) for seed in parameters.seeds for condition in CONDITIONS for arm in ARMS]
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "conditions": list(CONDITIONS),
        "arms": list(ARMS),
        "records": records,
        "fixed_protocol_is_scientific_instrument_not_evolved_language": True,
        "carrier_coordinates_semantically_unowned": True,
        "communication_ecological_outcome_run": False,
        "structured_ingress_enabled": False,
        "language_claim_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("--config", required=True); p.add_argument("--output", required=True); p.add_argument("--overwrite", action="store_true"); a=p.parse_args()
    r=run(a.config,a.output,overwrite=a.overwrite); print(json.dumps({"study_sha256":r["study_sha256"]},ensure_ascii=False))


if __name__ == "__main__": main()
