"""COMM-C6 prerequisite: role-neutral direct-only runtime ownership audit.

This is a short mechanism qualification, not an ecological communication study.
It removes the two remaining designer-semantic side paths from ordinary SIGNAL
execution while deliberately leaving receiver target selection unchanged and
therefore unqualified as subject-owned behavior.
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
from ..cfg import (
    DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA,
    SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA,
    load_config,
    validate_config,
)
from ..policy import TARGET_SELECTION_FIXED_FIRST_PARTNER_SCHEMA, select_partner_targets
from ..runtime.signalling import emit_actor_signals
from ..runtime.sim import Simulation
from .subject_vm_communication_sender_c3 import Parameters as C3Parameters, _projection_config
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import (
    Parameters as ChainParameters,
    _arm_subject_vm,
    _configure_graph,
)

TARGET_SCHEMA = "se-subject-vm-communication-role-neutral-c6-target-v1"
C6B_TARGET_SCHEMA = "se-subject-vm-communication-role-neutral-c6b-target-v1"
SUPPORTED_TARGET_SCHEMAS = (TARGET_SCHEMA, C6B_TARGET_SCHEMA)
STUDY_SCHEMA = "se-subject-vm-communication-role-neutral-c6-study-v1"
SEEDS = (15301, 15302, 15303, 15304, 15305, 15306)
C6B_SEEDS = (15311, 15312, 15313, 15314, 15315, 15316)
CONTEXTS = ("baseline-semantic-context", "perturbed-semantic-context")


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    pairs: int = 12
    observation_tick: int = 1
    classification_error: float = 1.0
    carrier_value: float | None = None

    def validate(self) -> None:
        if self.seeds not in (SEEDS, C6B_SEEDS):
            raise ValueError("unsupported C6 seed panel")
        if self.pairs != 12 or self.observation_tick != 1:
            raise ValueError("C6 paired/timing contract changed")
        if self.classification_error != 1.0:
            raise ValueError("C6 classification isolation challenge changed")
        if self.seeds == SEEDS and self.carrier_value is not None:
            raise ValueError("historical C6a low-amplitude ramp changed")
        if self.seeds == C6B_SEEDS and self.carrier_value != 2.0:
            raise ValueError("C6b must use the already-qualified C3 carrier value 2.0")


def _load_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).resolve()
    payload = json.loads(target_path.read_text(encoding="utf-8"))
    if payload.get("schema") not in SUPPORTED_TARGET_SCHEMAS:
        raise ValueError("unsupported C6 target schema")
    unsigned = dict(payload)
    recorded = str(unsigned.pop("registry_sha256", ""))
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("C6 target checksum mismatch")
    root = target_path.parent.parent.parent
    dependency_keys = ["c3_decision", "c5_decision", "c5r_target"]
    if "c6a_decision" in payload["dependencies"]:
        dependency_keys.append("c6a_decision")
    for key in dependency_keys:
        item = payload["dependencies"][key]
        dependency = root / item["path"]
        if _sha256_file(dependency) != item["file_sha256"]:
            raise ValueError(f"C6 dependency file changed: {key}")
        content = json.loads(dependency.read_text(encoding="utf-8"))
        identity_key = item["identity_key"]
        if str(content.get(identity_key)) != str(item["identity"]):
            raise ValueError(f"C6 dependency identity changed: {key}")
    if bool(payload["dependencies"]["c5r_result_required_for_c6_prerequisite"]):
        raise ValueError("C6 runtime prerequisite must not depend on observing C5R")
    if not bool(payload["dependencies"]["c5r_result_required_before_evolved_communication_claim"]):
        raise ValueError("C6 cannot bypass C5R before evolved-communication claims")
    return payload


def _configured(base: Any, p: Parameters) -> Any:
    svm = replace(
        _arm_subject_vm(base, "intact-chain"),
        signal_projection=_projection_config(C3Parameters()),
    )
    cfg = replace(
        base,
        subject_vm=svm,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=p.classification_error,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=max(int(base.information.direct_message_capacity), p.pairs),
            signal_action_emission_schema=SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA,
            direct_message_ingress_schema=DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA,
        ),
    )
    validate_config(cfg)
    return cfg


def _configure_projection(sim: Simulation, senders: np.ndarray, p: Parameters) -> np.ndarray:
    _configure_graph(sim.subject_vm, replace(ChainParameters(), subjects=p.pairs))
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("C6 requires Subject VM storage")
    ports = (np.arange(p.pairs) % 3).astype(np.int16)
    values = (
        np.full(p.pairs, np.float32(p.carrier_value), dtype=np.float32)
        if p.carrier_value is not None
        else (0.25 + np.arange(p.pairs, dtype=np.float32) * np.float32(0.05)).astype(np.float32)
    )
    storage.node_signal_port[senders, 8] = ports
    storage.node_signal_gate[senders, 8] = np.float32(1.0)
    storage.node_state[senders, 8, 0] = values
    storage.validate_internal()
    expected = np.zeros((p.pairs, 3), dtype=np.float32)
    expected[np.arange(p.pairs), ports] = values
    return expected


def _context_probe(base: Any, seed: int, context: str, p: Parameters, root: Path) -> dict[str, Any]:
    cfg = _configured(replace(base, run=replace(base.run, seed=seed)), p)
    sim = Simulation(cfg, root / f"seed_{seed}" / context, backend="cpu")
    senders = np.arange(p.pairs, dtype=np.int32)
    receivers = np.arange(p.pairs, 2 * p.pairs, dtype=np.int32)
    expected = _configure_projection(sim, senders, p)
    cells = sim.spatial.cell_ids(sim.entities.x[senders], sim.entities.y[senders])
    local = sim.environment.cell_values(cells).copy()
    if context == "perturbed-semantic-context":
        # These variables are exactly the old designer-semantic public carrier
        # sources.  Role-neutral direct-only signalling must not read them.
        local[:] = np.flip(local, axis=1) * np.float32(7.0) + np.float32(3.0)
        sim.social.group_id[senders] = np.uint64(seed + 1)
        sim.entities.recent_contest_pressure[senders] = np.float32(99.0)
    energy_before = sim.entities.energy[senders].astype(np.float64).copy()
    plan, direct_count, total_energy, projection = emit_actor_signals(
        sim,
        senders,
        cells,
        local,
        receivers,
        np.ones(p.pairs, dtype=np.float32),
    )
    if projection is None:
        raise RuntimeError("C6 direct-only probe requires projection")
    pending = np.concatenate([item.payloads for item in sim.information.pending_messages])
    active = np.arange(2 * p.pairs, dtype=np.int32)
    partners = np.empty((2 * p.pairs, 0), dtype=np.int32)
    observation = sim.information.observe(
        active=active,
        stable_ids=sim.entities.entity_id,
        cell_ids=sim.spatial.cell_ids(sim.entities.x[active], sim.entities.y[active]),
        partners=partners,
        energy=sim.entities.energy,
        group_id=sim.social.group_id,
        sensor_quality=np.full(sim.entities.entity_id.shape, 2.0, dtype=np.float32),
        run_seed=cfg.run.seed,
        tick=p.observation_tick,
    )
    if observation.subject_vm_signals is None:
        raise RuntimeError("C6 role-neutral Subject-VM ingress missing")
    receiver_subject = observation.subject_vm_signals[p.pairs : 2 * p.pairs]
    receiver_policy = observation.signals[p.pairs : 2 * p.pairs]
    receiver_legacy_messages = observation.messages[p.pairs : 2 * p.pairs, 0]
    base_cost = np.full(p.pairs, float(cfg.entities.signal_cost), dtype=np.float64)
    projection_cost = np.asarray(projection.physical_energy, dtype=np.float64)
    actual_debit = energy_before - sim.entities.energy[senders].astype(np.float64)
    return {
        "context": context,
        "public_plan_batch_count": len(plan.batches),
        "direct_message_count": int(direct_count),
        "expected_carriers": expected.astype(float).tolist(),
        "projection_carriers": projection.carriers.astype(float).tolist(),
        "pending_payloads": pending.astype(float).tolist(),
        "receiver_subject_vm_signals": receiver_subject.astype(float).tolist(),
        "receiver_policy_signals": receiver_policy.astype(float).tolist(),
        "receiver_legacy_messages": receiver_legacy_messages.astype(float).tolist(),
        "base_signal_cost": base_cost.astype(float).tolist(),
        "projection_physical_energy": projection_cost.astype(float).tolist(),
        "actual_energy_debit": actual_debit.astype(float).tolist(),
        "total_signal_energy": float(total_energy),
        "classification_error": float(cfg.information.classification_error),
        "signal_action_emission_schema": cfg.information.signal_action_emission_schema,
        "direct_message_ingress_schema": cfg.information.direct_message_ingress_schema,
    }


def _target_selection_audit(p: Parameters) -> dict[str, Any]:
    first = np.arange(p.pairs, 2 * p.pairs, dtype=np.int32)
    second = np.roll(first, 1)
    candidates = np.stack((first, second), axis=1)
    selected = np.asarray(select_partner_targets(candidates, p.pairs), dtype=np.int32)
    return {
        "schema": TARGET_SELECTION_FIXED_FIRST_PARTNER_SCHEMA,
        "candidate_targets": candidates.astype(int).tolist(),
        "selected_targets": selected.astype(int).tolist(),
        "selected_is_first_sampled_partner": bool(np.array_equal(selected, first)),
        "target_selection_subject_owned": False,
    }


def run(target: str | Path, output: str | Path, *, overwrite: bool = False, parameters: Parameters | None = None) -> dict[str, Any]:
    target_path = Path(target).resolve()
    registered = _load_target(target_path)
    if parameters is None:
        parameters = Parameters(
            seeds=tuple(int(v) for v in registered["seed_panel"]),
            carrier_value=registered["runtime_contract"].get("controlled_carrier_value"),
        )
    parameters.validate()
    base_path = target_path.parent.parent.parent / registered["base_config"]
    if _sha256_file(base_path) != registered["base_config_file_sha256"]:
        raise ValueError("C6 base config checksum mismatch")
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    base = load_config(base_path)
    records = []
    for seed in parameters.seeds:
        contexts = {
            context: _context_probe(base, seed, context, parameters, root)
            for context in CONTEXTS
        }
        records.append({
            "seed": seed,
            "contexts": contexts,
            "target_selection_audit": _target_selection_audit(parameters),
        })
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": registered["registry_sha256"],
        "base_config": registered["base_config"],
        "base_config_file_sha256": registered["base_config_file_sha256"],
        "parameters": asdict(parameters),
        "contexts": list(CONTEXTS),
        "records": records,
        "subject_vm_input_port_schema_changed": False,
        "structured_sensory_ingress_enabled": False,
        "c5r_formal_observations_consumed": False,
        "target_selection_changed": False,
        "target_selection_subject_owned": False,
        "evolved_communication_claim_authorized": False,
        "language_claim_authorized": False,
        "gpu_subject_vm_action_path_qualified": False,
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
    result = run(args.target, args.output, overwrite=args.overwrite)
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
