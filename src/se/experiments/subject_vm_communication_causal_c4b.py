"""C4b independent causal communication factorial with balanced content control.

C4 v1 showed that its generic deterministic cross-subject shuffle did not
reliably destroy a binary sender cue.  C4b keeps the entire physical protocol,
receiver instrument, costs, task demands, and qualification thresholds frozen,
but replaces that manipulation with a study-only balanced opposite-content
control.  Within each seed the six low and six high cue contents are exchanged
bijectively, preserving the exact content multiset while breaking each
sender's own-cue content 12/12.

This control is a scientific intervention, not a runtime communication mode or
an evolved language.  C4 v1 observations are not used in C4b pass/fail.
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
from ..policy import Action
from ..runtime.signalling import emit_actor_signals
from ..runtime.sim import Simulation
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import Parameters as ChainParameters, _arm_subject_vm, _configure_graph
from .subject_vm_communication_causal_c4 import (
    SAFE_SCALE,
    CONDITIONS,
    _append_sender_roots,
    _configure_receiver_graph,
    _cue_values,
    _projection,
    _receiver_actions,
    _signals_from_events,
)

SCHEMA = "se-subject-vm-communication-causal-c4b-study-v1"
SEEDS = (15041, 15042, 15043, 15044, 15045, 15046)
ARMS = (
    "intact-communication",
    "balanced-opposite-content-equal-cost",
    "zero-content-equal-cost",
    "transport-cut-equal-sender-cost",
    "receiver-cut-equal-sender-transport",
    "no-direct-communication-no-projection-cost",
)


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
            raise ValueError("C4b seed/pair/recall contract changed")
        if (self.low_carrier, self.high_carrier, self.receiver_threshold) != (1.82, 2.0, 1.91):
            raise ValueError("C4b carrier code/threshold changed")
        if self.receiver_output_gate != 100.0 or self.policy_temperature != 0.2:
            raise ValueError("C4b receiver policy instrument changed")
        if self.active_path_cost_units != 2 or self.energy_per_cost_unit != SAFE_SCALE:
            raise ValueError("C4b projection cost changed")


def _svm_for_arm(base: Any, arm: str, p: Parameters) -> Any:
    # The balanced opposite control manipulates the root content itself and
    # therefore uses ordinary identity recall.  This preserves recall/search/
    # read/ingress accounting exactly without adding a new runtime control mode.
    if arm == "zero-content-equal-cost":
        svm = _arm_subject_vm(base, "zero-content-equal-cost")
    else:
        svm = _arm_subject_vm(base, "intact-chain")
    if arm != "no-direct-communication-no-projection-cost":
        svm = replace(svm, signal_projection=_projection(p))
    return svm


def _balanced_opposite_donor_indices(own_cues: np.ndarray, p: Parameters) -> np.ndarray:
    values = np.asarray(own_cues, dtype=np.float32)
    low = np.flatnonzero(values < np.float32(p.receiver_threshold))
    high = np.flatnonzero(values > np.float32(p.receiver_threshold))
    if low.size != high.size or low.size * 2 != values.size:
        raise ValueError("C4b requires an exactly balanced binary cue panel")
    donor = np.empty(values.size, dtype=np.int32)
    donor[low] = high
    donor[high] = low
    if len(np.unique(donor)) != values.size:
        raise ValueError("C4b donor mapping must be bijective")
    if np.any((values[donor] > np.float32(p.receiver_threshold)) == (values > np.float32(p.receiver_threshold))):
        raise ValueError("C4b donor mapping failed to invert every cue class")
    return donor


def _run_arm(base: Any, seed: int, condition: str, arm: str, p: Parameters, root: Path) -> dict[str, Any]:
    svm = _svm_for_arm(base, arm, p)
    cfg = replace(
        base,
        run=replace(base.run, seed=seed),
        subject_vm=svm,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=0.0,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=max(base.information.direct_message_capacity, p.pairs),
        ),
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
    donor_indices = np.arange(p.pairs, dtype=np.int32)
    root_values = own_cues.copy()
    if arm == "balanced-opposite-content-equal-cost":
        donor_indices = _balanced_opposite_donor_indices(own_cues, p)
        root_values = own_cues[donor_indices].copy()
    root_ids = _append_sender_roots(sim, senders, seed, root_values, p)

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
    _, direct_count, _, projection = emit_actor_signals(
        sim,
        senders,
        cells,
        local,
        receivers,
        np.ones(p.pairs, dtype=np.float32),
    )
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
    correct = np.where(
        expected_resource,
        actions == int(Action.MOVE_RESOURCE),
        actions == int(Action.MOVE_SOCIAL),
    )
    projection_cost_units = 0 if projection is None else projection.total_counted_cost_units
    projection_energy = 0.0 if projection is None else projection.total_physical_energy
    donor_event_ids = (
        np.uint64(seed) * np.uint64(1_000_000)
        + donor_indices.astype(np.uint64)
        + np.uint64(1)
    )
    return {
        "seed": seed,
        "condition": condition,
        "arm": arm,
        "own_cues": own_cues.astype(float).tolist(),
        "root_content_values": root_values.astype(float).tolist(),
        "control_donor_pair_indices": donor_indices.astype(int).tolist(),
        "control_donor_event_ids": donor_event_ids.astype(int).tolist(),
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
        "balanced_opposite_content_control": arm == "balanced-opposite-content-equal-cost",
        "study_only_transport_cut": arm == "transport-cut-equal-sender-cost",
        "study_only_receiver_decision_cut": arm == "receiver-cut-equal-sender-transport",
        "reactive_communication_decision_edge_silenced": condition == "receiver-current-visible",
    }


def run(
    config: str | Path,
    output: str | Path,
    *,
    parameters: Parameters = Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    config_path = Path(config).resolve()
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    base = load_config(config_path)
    records = [
        _run_arm(base, seed, condition, arm, parameters, root)
        for seed in parameters.seeds
        for condition in CONDITIONS
        for arm in ARMS
    ]
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "conditions": list(CONDITIONS),
        "arms": list(ARMS),
        "predecessor_c4_v1_used_for_pass_fail": False,
        "changed_factor_from_c4_v1": "generic shuffled content control replaced by balanced opposite-content intervention",
        "balanced_opposite_control_preserves_global_content_multiset": True,
        "fixed_protocol_is_scientific_instrument_not_evolved_language": True,
        "carrier_coordinates_semantically_unowned": True,
        "communication_ecological_outcome_run": False,
        "structured_ingress_enabled": False,
        "language_claim_authorized": False,
        "outcome_driven_threshold_or_carrier_tuning_used": False,
        "runtime_recall_control_mode_added": False,
        "records": records,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--overwrite", action="store_true")
    a = p.parse_args()
    r = run(a.config, a.output, overwrite=a.overwrite)
    print(json.dumps({"study_sha256": r["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
