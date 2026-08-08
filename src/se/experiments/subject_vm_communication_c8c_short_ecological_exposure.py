"""COMM-C8c: short role-free ecological exposure qualification.

C8c does not estimate communication benefit.  It only verifies that the C8b2
standing-variation substrate is actually exercised under a real birth/death
turnover world with the ecological transport noise left intact.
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
from ..cfg import load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_communication_c8b_standing_variation import (
    BOOTSTRAP_NODE,
    BOOTSTRAP_SCHEMA_V2,
    prime_role_free_standing_variation,
)
from .subject_vm_communication_target_c7 import Parameters as C7Parameters, _configured as _configured_c7
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

TARGET_SCHEMA = "se-subject-vm-communication-c8c-short-ecological-exposure-target-v1"
STUDY_SCHEMA = "se-subject-vm-communication-c8c-short-ecological-exposure-study-v1"
SEEDS = (15541, 15542, 15543, 15544, 15545, 15546)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    horizon_ticks: int = 64
    initial_population: int = 256
    bootstrap_schema: str = BOOTSTRAP_SCHEMA_V2

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("C8c seed panel changed")
        if self.horizon_ticks != 64 or self.initial_population != 256:
            raise ValueError("C8c horizon/population contract changed")
        if self.bootstrap_schema != BOOTSTRAP_SCHEMA_V2:
            raise ValueError("C8c bootstrap schema changed")


def load_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).resolve()
    payload = json.loads(target_path.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA:
        raise ValueError("unsupported C8c target schema")
    unsigned = dict(payload)
    recorded = str(unsigned.pop("registry_sha256", ""))
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("C8c target checksum mismatch")
    root = target_path.parent.parent.parent
    for key, item in payload["dependencies"].items():
        dependency = root / item["path"]
        if _sha256_file(dependency) != item["file_sha256"]:
            raise ValueError(f"C8c dependency file changed: {key}")
        content = json.loads(dependency.read_text(encoding="utf-8"))
        if str(content.get(item["identity_key"])) != str(item["identity"]):
            raise ValueError(f"C8c dependency identity changed: {key}")
    if 15531 in {int(v) for v in payload["seed_panel"]}:
        raise ValueError("exploratory C8c seed 15531 cannot enter formal panel")
    if bool(payload["formal_long_selection_run"]):
        raise ValueError("C8c must remain a short exposure qualification")
    return payload


def _merged_config(target_path: Path, target: dict[str, Any], seed: int) -> Any:
    root = target_path.parent.parent.parent
    ecological_path = root / target["ecological_base_config"]
    subject_path = root / target["subject_vm_base_config"]
    if _sha256_file(ecological_path) != target["ecological_base_config_file_sha256"]:
        raise ValueError("C8c ecological base checksum mismatch")
    if _sha256_file(subject_path) != target["subject_vm_base_config_file_sha256"]:
        raise ValueError("C8c Subject-VM base checksum mismatch")
    ecological = load_config(ecological_path)
    subject_base = load_config(subject_path)
    c7 = _configured_c7(subject_base, seed, C7Parameters(), evolution=True)
    horizon = int(target["horizon_ticks"])
    run = replace(
        ecological.run,
        seed=int(seed),
        ticks=horizon,
        metrics_period=horizon,
        checkpoint_period=max(int(ecological.run.checkpoint_period), horizon + 1),
        checkpoint_ticks=(),
        full_checkpoint_enabled=False,
    )
    information = replace(
        ecological.information,
        signal_action_emission_schema=c7.information.signal_action_emission_schema,
        direct_message_ingress_schema=c7.information.direct_message_ingress_schema,
        signal_target_selection_schema=c7.information.signal_target_selection_schema,
    )
    cfg = replace(
        ecological,
        run=run,
        world=replace(ecological.world, initial_entities=int(target["initial_population"])),
        # Subject VM is the sole optional action-routing owner.  C8c retains the
        # ecological physical world/physiology/modules but removes the legacy
        # cognition routes exactly as the C7 mechanism baseline did.
        policy=c7.policy,
        knowledge=c7.knowledge,
        differentiation=c7.differentiation,
        subject_vm=c7.subject_vm,
        information=information,
    )
    validate_config(cfg)
    contract = target["merge_contract"]
    observed = {
        "channel_loss": float(cfg.information.channel_loss),
        "receiver_noise": float(cfg.information.receiver_noise),
        "source_noise": float(cfg.information.source_noise),
        "max_signal_delay": int(cfg.information.max_signal_delay),
    }
    expected = {name: contract[name] for name in observed}
    if observed != expected:
        raise ValueError(f"C8c ecological transport noise changed: {observed} != {expected}")
    return cfg


def _run_seed(target_path: Path, target: dict[str, Any], seed: int, root: Path) -> dict[str, Any]:
    cfg = _merged_config(target_path, target, seed)
    sim = Simulation(cfg, root / f"seed_{seed}" / "runtime", backend="cpu")
    founders = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if founders.size != int(target["initial_population"]):
        raise ValueError("C8c initial population mismatch")
    bootstrap = prime_role_free_standing_variation(
        sim.subject_vm, founders, seed=seed, schema=str(target["bootstrap_contract"]["schema"])
    )
    counters = {
        "received_direct_events": 0,
        "births": 0,
        "deaths": 0,
        "signal_projection_rows": 0,
        "target_projection_rows": 0,
        "signal_projection_energy": 0.0,
        "target_projection_energy": 0.0,
        "ticks_with_signal_actions": 0,
    }

    def observe(runtime: Simulation, stats: Any | None) -> None:
        if stats is None:
            return
        info = runtime.last_information
        if info is not None and info.received_signal_events is not None:
            counters["received_direct_events"] += int(info.received_signal_events.size)
        counters["births"] += int(stats.births)
        counters["deaths"] += int(stats.deaths)
        counters["signal_projection_rows"] += int(stats.subject_vm_signal_projection_rows)
        counters["target_projection_rows"] += int(stats.subject_vm_signal_target_projection_rows)
        counters["signal_projection_energy"] += float(stats.subject_vm_signal_projection_energy)
        counters["target_projection_energy"] += float(stats.subject_vm_signal_target_projection_energy)
        if int(stats.signals) > 0:
            counters["ticks_with_signal_actions"] += 1

    summary = sim.run(until_tick=int(target["horizon_ticks"]), tick_observer=observe)
    final_alive_rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("C8c requires Subject VM storage")
    expressed_alive = int(np.count_nonzero(storage.node_expressed[final_alive_rows, BOOTSTRAP_NODE]))
    return {
        "seed": int(seed),
        "bootstrap": bootstrap,
        "initial_alive": int(founders.size),
        "final_tick": int(sim.tick),
        "final_alive": int(final_alive_rows.size),
        "final_alive_bootstrap_node_expressed": expressed_alive,
        "natural_signal_actions": int(sim.action_counts[Action.SIGNAL]),
        **counters,
        "signal_inherited_births": int(sim.subject_vm.signal_projection_accounting.inherited_births),
        "target_inherited_births": int(sim.subject_vm.signal_target_projection_accounting.inherited_births),
        "signal_projection_accounting_physical_energy": float(sim.subject_vm.signal_projection_accounting.physical_energy),
        "target_projection_accounting_physical_energy": float(sim.subject_vm.signal_target_projection_accounting.physical_energy),
        "channel_loss": float(cfg.information.channel_loss),
        "receiver_noise": float(cfg.information.receiver_noise),
        "source_noise": float(cfg.information.source_noise),
        "max_signal_delay": int(cfg.information.max_signal_delay),
        "sender_receiver_roles_assigned": False,
        "signal_action_forced": False,
        "communication_reward_or_value_added": False,
        "resource_or_lineage_feedback_added": False,
        "run_summary_termination_reason": summary.get("termination_reason"),
    }


def run(target: str | Path, output: str | Path, *, overwrite: bool = False) -> dict[str, Any]:
    target_path = Path(target).resolve()
    registered = load_target(target_path)
    p = Parameters(
        seeds=tuple(int(v) for v in registered["seed_panel"]),
        horizon_ticks=int(registered["horizon_ticks"]),
        initial_population=int(registered["initial_population"]),
        bootstrap_schema=str(registered["bootstrap_contract"]["schema"]),
    )
    p.validate()
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    records = [_run_seed(target_path, registered, seed, root) for seed in p.seeds]
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": registered["registry_sha256"],
        "parameters": asdict(p),
        "records": records,
        "prototype_seed_15531_used_for_formal_pass_fail": False,
        "standing_variation_bootstrap_is_evolved_result": False,
        "sender_receiver_roles_assigned": False,
        "communication_reward_or_value_added": False,
        "resource_or_lineage_feedback_added": False,
        "communication_benefit_or_selection_evaluated": False,
        "formal_long_selection_run": False,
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
