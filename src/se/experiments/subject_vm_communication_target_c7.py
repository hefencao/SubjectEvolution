"""COMM-C7 short prerequisite: subject-owned role-neutral receiver target selection.

C7 qualifies only the addressing seam.  It keeps the existing sampled partner
candidate set, role-neutral C6b carrier path, and all environment semantics
unchanged.  The Subject Graph projects independent scores into candidate-slot
indices; it does not see receiver roles/classes or stable identities.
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
from ..cfg import (
    SIGNAL_TARGET_SELECTION_SUBJECT_VM_SCHEMA,
    load_config,
    validate_config,
)
from ..runtime.signalling import emit_actor_signals
from ..runtime.sim import Simulation
from ..subject_vm.config import (
    SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_SCHEMA,
    SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_SIGNAL_TARGET_PROJECTION_SCHEMA,
    SubjectVMSignalTargetProjectionConfig,
    SubjectVMSignalTargetProjectionEvolutionConfig,
    SubjectVMSignalTargetProjectionPhysicalCostConfig,
)
from ..subject_vm.runtime import SubjectVMRuntime
from .subject_vm_communication_role_neutral_c6 import (
    C6B_SEEDS,
    Parameters as C6Parameters,
    _configured as _configured_c6,
    _configure_projection as _configure_carrier_projection,
)
from .subject_vm_communication_sender_c3 import SAFE_ENERGY_PER_COST_UNIT
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

TARGET_SCHEMA = "se-subject-vm-communication-target-c7-target-v1"
STUDY_SCHEMA = "se-subject-vm-communication-target-c7-study-v1"
SEEDS = (15401, 15402, 15403, 15404, 15405, 15406)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    senders: int = 12
    target_width: int = 4
    score_clip: float = 4.0
    max_active_paths: int = 1
    carrier_value: float = 2.0
    target_active_path_cost_units: int = 1
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("C7 seed panel changed")
        if (self.senders, self.target_width, self.max_active_paths) != (12, 4, 1):
            raise ValueError("C7 candidate-slot geometry changed")
        if self.score_clip != 4.0 or self.carrier_value != 2.0:
            raise ValueError("C7 controlled score/carrier scale changed")
        if self.target_active_path_cost_units != 1 or self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("C7 target projection physical-cost contract changed")


def _target_projection_config(p: Parameters, *, evolution: bool = True) -> SubjectVMSignalTargetProjectionConfig:
    return SubjectVMSignalTargetProjectionConfig(
        schema=SUBJECT_VM_SIGNAL_TARGET_PROJECTION_SCHEMA,
        enabled=True,
        target_width=p.target_width,
        score_clip=p.score_clip,
        max_active_paths=p.max_active_paths,
        evolution=(
            SubjectVMSignalTargetProjectionEvolutionConfig(
                schema=SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=1.0,
                port_mutation_probability=1.0,
                gate_mutation_probability=1.0,
                gate_mutation_std=0.25,
                gate_min=-2.0,
                gate_max=2.0,
            )
            if evolution
            else SubjectVMSignalTargetProjectionEvolutionConfig()
        ),
        physical_cost=SubjectVMSignalTargetProjectionPhysicalCostConfig(
            schema=SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_SCHEMA,
            enabled=True,
            active_path_cost_units=p.target_active_path_cost_units,
            energy_per_cost_unit=p.energy_per_cost_unit,
        ),
    )


def _load_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).resolve()
    payload = json.loads(target_path.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA:
        raise ValueError("unsupported C7 target schema")
    unsigned = dict(payload)
    recorded = str(unsigned.pop("registry_sha256", ""))
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("C7 target checksum mismatch")
    root = target_path.parent.parent.parent
    for key, item in payload["dependencies"].items():
        dependency = root / item["path"]
        if _sha256_file(dependency) != item["file_sha256"]:
            raise ValueError(f"C7 dependency file changed: {key}")
        content = json.loads(dependency.read_text(encoding="utf-8"))
        if str(content.get(item["identity_key"])) != str(item["identity"]):
            raise ValueError(f"C7 dependency identity changed: {key}")
    if not bool(payload["dependencies"]["c5r_decision"]["replication_qualified"]):
        raise ValueError("C7 requires qualified C5R decision")
    return payload


def _configured(base: Any, seed: int, p: Parameters, *, evolution: bool = True) -> Any:
    c6 = _configured_c6(
        replace(base, run=replace(base.run, seed=seed)),
        C6Parameters(seeds=C6B_SEEDS, pairs=p.senders, carrier_value=p.carrier_value),
    )
    svm = replace(
        c6.subject_vm,
        signal_target_projection=_target_projection_config(p, evolution=evolution),
    )
    cfg = replace(
        c6,
        subject_vm=svm,
        information=replace(
            c6.information,
            signal_target_selection_schema=SIGNAL_TARGET_SELECTION_SUBJECT_VM_SCHEMA,
        ),
    )
    validate_config(cfg)
    return cfg


def _candidate_matrix(receiver_rows: np.ndarray, width: int) -> np.ndarray:
    return np.stack([np.roll(receiver_rows, -slot) for slot in range(width)], axis=1).astype(np.int32)


def _configure_target_projection(sim: Simulation, senders: np.ndarray, seed: int, p: Parameters) -> np.ndarray:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("C7 requires Subject VM storage")
    desired = ((np.arange(p.senders, dtype=np.int32) + int(seed)) % p.target_width).astype(np.int16)
    storage.node_target_port[senders, 8] = desired
    storage.node_target_gate[senders, 8] = np.float32(1.0)
    storage.validate_internal()
    return desired.astype(np.int32)


def _pending_receivers(sim: Simulation) -> np.ndarray:
    if not sim.information.pending_messages:
        return np.empty(0, dtype=np.uint64)
    return np.concatenate([item.receiver_ids for item in sim.information.pending_messages]).astype(np.uint64)


def _runtime_probe(base: Any, seed: int, p: Parameters, root: Path) -> dict[str, Any]:
    cfg = _configured(base, seed, p, evolution=True)
    sim = Simulation(cfg, root / f"seed_{seed}", backend="cpu")
    senders = np.arange(p.senders, dtype=np.int32)
    receivers = np.arange(p.senders, 2 * p.senders, dtype=np.int32)
    _configure_carrier_projection(sim, senders, C6Parameters(seeds=C6B_SEEDS, pairs=p.senders, carrier_value=p.carrier_value))
    desired_slots = _configure_target_projection(sim, senders, seed, p)
    candidates = _candidate_matrix(receivers, p.target_width)
    expected_targets = candidates[np.arange(p.senders), desired_slots]
    fixed_first_targets = candidates[:, 0].copy()
    energy_before = sim.entities.energy[senders].astype(np.float64).copy()
    cells = sim.spatial.cell_ids(sim.entities.x[senders], sim.entities.y[senders])
    local = sim.environment.cell_values(cells)
    plan, direct_count, total_energy, carrier_projection = emit_actor_signals(
        sim,
        senders,
        cells,
        local,
        fixed_first_targets,
        np.ones(p.senders, dtype=np.float32),
        candidate_targets=candidates,
    )
    target_projection = sim.subject_vm.last_signal_target_projection_batch
    if carrier_projection is None or target_projection is None:
        raise RuntimeError("C7 requires carrier and target projection batches")
    pending_receivers = _pending_receivers(sim)
    expected_receiver_ids = sim.entities.entity_id[expected_targets]
    # Identity replacement/permutation control: the graph sees the same slot
    # scores but a different candidate identity in each slot.
    replacement = np.flip(candidates, axis=0).copy()
    replacement_batch = sim.subject_vm.project_signal_target_slots(senders, replacement)
    energy_after = sim.entities.energy[senders].astype(np.float64).copy()
    base_cost = np.full(p.senders, float(cfg.entities.signal_cost), dtype=np.float64)
    carrier_energy = np.asarray(carrier_projection.physical_energy, dtype=np.float64)
    target_energy = np.asarray(target_projection.physical_energy, dtype=np.float64)
    return {
        "seed": int(seed),
        "candidate_targets": candidates.astype(int).tolist(),
        "desired_slots": desired_slots.astype(int).tolist(),
        "selected_slots": target_projection.selected_slots.astype(int).tolist(),
        "selected_targets": target_projection.selected_targets.astype(int).tolist(),
        "fixed_first_targets": fixed_first_targets.astype(int).tolist(),
        "expected_targets": expected_targets.astype(int).tolist(),
        "pending_receiver_ids": pending_receivers.astype(int).tolist(),
        "expected_receiver_ids": expected_receiver_ids.astype(int).tolist(),
        "replacement_candidate_targets": replacement.astype(int).tolist(),
        "replacement_selected_slots": replacement_batch.selected_slots.astype(int).tolist(),
        "replacement_selected_targets": replacement_batch.selected_targets.astype(int).tolist(),
        "public_plan_batch_count": len(plan.batches),
        "direct_message_count": int(direct_count),
        "base_signal_cost": base_cost.astype(float).tolist(),
        "carrier_projection_energy": carrier_energy.astype(float).tolist(),
        "target_projection_energy": target_energy.astype(float).tolist(),
        "actual_energy_debit": (energy_before - energy_after).astype(float).tolist(),
        "total_signal_energy": float(total_energy),
        "target_projection_active_paths": target_projection.active_path_count.astype(int).tolist(),
        "target_projection_cost_units": target_projection.counted_cost_units.astype(int).tolist(),
    }


def _inheritance_probe(base: Any, seed: int, p: Parameters) -> dict[str, Any]:
    cfg = _configured(base, seed, p, evolution=True).subject_vm
    capacity = 2 * p.senders
    parents = np.arange(p.senders, dtype=np.int32)
    children = np.arange(p.senders, 2 * p.senders, dtype=np.int32)
    entity_ids = (np.uint64(seed) * np.uint64(100_000) + np.arange(1, capacity + 1, dtype=np.uint64))
    subject_ids = entity_ids + np.uint64(9_000_000)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=parents,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[parents, 0] = True
    parent_ports = ((np.arange(p.senders, dtype=np.int32) + seed) % p.target_width).astype(np.int16)
    storage.node_target_port[parents, 0] = parent_ports
    storage.node_target_gate[parents, 0] = np.float32(1.0)
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    child_ports = storage.node_target_port[children, 0].copy()
    child_gates = storage.node_target_gate[children, 0].copy()
    accounting = asdict(runtime.signal_target_projection_accounting)
    return {
        "seed": int(seed),
        "parent_ports": parent_ports.astype(int).tolist(),
        "child_ports": child_ports.astype(int).tolist(),
        "child_gates": child_gates.astype(float).tolist(),
        "ports_in_bounds_or_disabled": bool(np.all((child_ports >= -1) & (child_ports < p.target_width))),
        "gates_in_bounds": bool(np.all((child_gates >= -2.0) & (child_gates <= 2.0))),
        "port_changed_count": int(np.count_nonzero(child_ports != parent_ports)),
        "accounting": accounting,
    }


def run(target: str | Path, output: str | Path, *, overwrite: bool = False) -> dict[str, Any]:
    target_path = Path(target).resolve()
    registered = _load_target(target_path)
    p = Parameters(seeds=tuple(int(v) for v in registered["seed_panel"]))
    p.validate()
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    base_path = target_path.parent.parent.parent / registered["base_config"]
    if _sha256_file(base_path) != registered["base_config_file_sha256"]:
        raise ValueError("C7 base config checksum mismatch")
    base = load_config(base_path)
    records = []
    inheritance = []
    for seed in p.seeds:
        records.append(_runtime_probe(base, seed, p, root))
        inheritance.append(_inheritance_probe(base, seed, p))
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": registered["registry_sha256"],
        "parameters": asdict(p),
        "records": records,
        "inheritance_records": inheritance,
        "candidate_discovery_changed": False,
        "partner_sample_count_changed": False,
        "carrier_projection_changed": False,
        "subject_vm_input_port_schema_changed": False,
        "structured_sensory_ingress_enabled": False,
        "semantic_target_roles_added": False,
        "c5r_observations_used_for_c7_pass_fail": False,
        "evolved_communication_claim_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run(args.target, args.output, overwrite=args.overwrite)
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
