"""C5 instrumented ecological communication bridge pilot.

This study does not evolve a language or sender/receiver role.  It embeds the
already-qualified C4b causal communication instrument into a real 256-founder
birth/death turnover world.  Pre-branch founder-lineage reservoirs provide
stable study-only sender/receiver pair slots.  At each registered task tick a
C4b instrument supplies the pairwise communication action and sender physical
energy debit; the ecological sender pays that debit and the ecological receiver
pays the registered wrong-choice integrity consequence.

The fixed C4b protocol remains external scientific instrumentation.  Population,
turnover, energy, integrity and resource outcomes are reported separately.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
import shutil
import hashlib
import zipfile
from typing import Any, Iterable

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_communication_causal_c4 import CONDITIONS
from .subject_vm_communication_causal_c4b import (
    ARMS,
    Parameters as C4bParameters,
    _run_arm as run_c4b_arm,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_long_horizon_effectiveness import (
    _merged_config as _thought_chain_merged_config,
    load_registry as _load_thought_chain_source_registry,
)
from .subject_vm_thought_event_t14_turnover import _metrics, _state_sha

TARGET_SCHEMA = "se-subject-vm-communication-ecological-c5-target-v1"
REPLICATION_TARGET_SCHEMA = "se-subject-vm-communication-ecological-c5-replication-target-v1"
SUPPORTED_TARGET_SCHEMAS = (TARGET_SCHEMA, REPLICATION_TARGET_SCHEMA)
STUDY_SCHEMA = "se-subject-vm-communication-ecological-c5-study-v1"
SOURCE_SCHEMA = "se-subject-vm-communication-ecological-c5-source-v1"
BRANCH_SCHEMA = "se-subject-vm-communication-ecological-c5-branch-v1"
PROGRESS_SCHEMA = "se-subject-vm-communication-ecological-c5-progress-v1"
STATUS_SCHEMA = "se-subject-vm-communication-ecological-c5-status-v1"
SEEDS = (15101, 15102, 15103, 15104, 15105, 15106)
REPLICATION_SEEDS = (15201, 15202, 15203, 15204, 15205, 15206)
TASK_TICKS = (64, 128, 192, 256, 320, 384, 448)
CHECKPOINTS = (120, 240, 360, 480)


@dataclass(frozen=True, order=True)
class ShardKey:
    seed: int
    condition: str
    arm: str

    @property
    def slug(self) -> str:
        return f"seed_{self.seed}/{self.condition}/{self.arm}"


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    initial_population: int = 256
    branch_ticks: int = 480
    checkpoints: tuple[int, ...] = CHECKPOINTS
    task_ticks: tuple[int, ...] = TASK_TICKS
    pairs: int = 12
    sender_reservoir_count: int = 12
    receiver_reservoir_count: int = 12
    lineages_per_reservoir: int = 10
    minimum_common_pair_support: int = 8
    wrong_choice_integrity_consequence: float = 0.75
    max_workers: int = 8

    def validate(self) -> None:
        if self.seeds not in (SEEDS, REPLICATION_SEEDS):
            raise ValueError("unsupported C5 seed panel")
        if self.initial_population != 256 or self.branch_ticks != 480:
            raise ValueError("C5 source/horizon changed")
        if self.checkpoints != CHECKPOINTS or self.task_ticks != TASK_TICKS:
            raise ValueError("C5 checkpoint/task schedule changed")
        if (self.pairs, self.sender_reservoir_count, self.receiver_reservoir_count) != (12, 12, 12):
            raise ValueError("C5 pair/reservoir contract changed")
        if self.lineages_per_reservoir != 10 or self.minimum_common_pair_support != 8:
            raise ValueError("C5 reservoir/support contract changed")
        if self.wrong_choice_integrity_consequence != 0.75:
            raise ValueError("C5 integrity consequence changed")
        if not 1 <= int(self.max_workers) <= 12:
            raise ValueError("C5 max_workers must be in [1, 12]")


def _project_root_for_target(path: Path) -> Path:
    resolved = path.resolve()
    if resolved.parent.name != "targets" or resolved.parent.parent.name != "protocols":
        raise ValueError("C5 target must live under protocols/targets")
    return resolved.parent.parent.parent


def load_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).expanduser().resolve()
    payload = json.loads(target_path.read_text(encoding="utf-8"))
    schema = str(payload.get("schema", ""))
    if schema not in SUPPORTED_TARGET_SCHEMAS:
        raise ValueError("unsupported C5 target schema")
    recorded = str(payload.get("registry_sha256", ""))
    unsigned = dict(payload)
    unsigned.pop("registry_sha256", None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("C5 target checksum mismatch")
    expected_seeds = REPLICATION_SEEDS if schema == REPLICATION_TARGET_SCHEMA else SEEDS
    params = Parameters(seeds=expected_seeds, max_workers=int(payload["execution"]["max_workers_default"]))
    params.validate()
    if [int(v) for v in payload["seed_panel"]] != list(expected_seeds):
        raise ValueError("C5 target seed panel changed")
    if payload["formal_panel"]["arms"] != list(ARMS) or payload["formal_panel"]["conditions"] != list(CONDITIONS):
        raise ValueError("C5 target arm/condition panel changed")
    root = _project_root_for_target(target_path)
    source_registry = root / str(payload["source_contract"]["qualified_256_source_registry"])
    c4b_target = root / str(payload["instrument_contract"]["c4b_target"])
    c4b_decision = root / str(payload["instrument_contract"]["c4b_decision"])
    if _sha256_file(source_registry) != str(payload["source_contract"]["qualified_256_source_registry_file_sha256"]):
        raise ValueError("C5 source registry file changed")
    source_payload = _load_thought_chain_source_registry(source_registry)
    if str(source_payload["registry_sha256"]) != str(payload["source_contract"]["qualified_256_source_registry_sha256"]):
        raise ValueError("C5 source registry identity changed")
    c4b_payload = json.loads(c4b_target.read_text())
    c4b_unsigned = dict(c4b_payload)
    c4b_recorded = str(c4b_unsigned.pop("registry_sha256"))
    if c4b_recorded != _canonical_sha256(c4b_unsigned):
        raise ValueError("C5 referenced C4b target checksum mismatch")
    if c4b_recorded != str(payload["instrument_contract"]["c4b_target_registry_sha256"]):
        raise ValueError("C5 C4b target identity changed")
    decision_payload = json.loads(c4b_decision.read_text())
    decision_unsigned = dict(decision_payload)
    decision_recorded = str(decision_unsigned.pop("decision_sha256"))
    if decision_recorded != _canonical_sha256(decision_unsigned):
        raise ValueError("C5 referenced C4b decision checksum mismatch")
    if decision_recorded != str(payload["instrument_contract"]["c4b_decision_sha256"]):
        raise ValueError("C5 C4b decision identity changed")
    if not bool(decision_payload["ecological_communication_factorial_authorized"]):
        raise ValueError("C4b did not authorize C5 ecological factorial")
    task_config = root / str(payload["instrument_contract"]["task_config"])
    if _sha256_file(task_config) != str(payload["instrument_contract"]["task_config_file_sha256"]):
        raise ValueError("C5 task config changed")

    source = payload["source_contract"]
    panel = payload["formal_panel"]
    if (
        int(source["initial_population"]) != params.initial_population
        or int(source["sender_reservoir_count"]) != params.sender_reservoir_count
        or int(source["receiver_reservoir_count"]) != params.receiver_reservoir_count
        or int(source["lineages_per_reservoir"]) != params.lineages_per_reservoir
        or int(source["minimum_common_pair_support"]) != params.minimum_common_pair_support
        or int(panel["horizon_ticks"]) != params.branch_ticks
        or tuple(int(v) for v in panel["checkpoint_ticks"]) != params.checkpoints
        or tuple(int(v) for v in panel["task_ticks"]) != params.task_ticks
        or float(panel["wrong_choice_integrity_consequence"]) != params.wrong_choice_integrity_consequence
    ):
        raise ValueError("C5 frozen source/formal panel contract changed")
    if bool(payload["execution"]["remote_formal_run_authorized"]):
        raise ValueError("C5 formal panel must remain user-local")
    if schema == REPLICATION_TARGET_SCHEMA:
        replication = payload.get("replication_contract", {})
        original_target = root / str(replication.get("original_c5_target", ""))
        original_decision = root / str(replication.get("original_c5_decision", ""))
        if _sha256_file(original_target) != str(replication.get("original_c5_target_file_sha256", "")):
            raise ValueError("C5R original target file changed")
        original_payload = json.loads(original_target.read_text(encoding="utf-8"))
        original_unsigned = dict(original_payload)
        original_recorded = str(original_unsigned.pop("registry_sha256"))
        if original_recorded != _canonical_sha256(original_unsigned):
            raise ValueError("C5R original target checksum mismatch")
        if original_recorded != str(replication.get("original_c5_target_registry_sha256", "")):
            raise ValueError("C5R original target identity changed")
        decision_payload = json.loads(original_decision.read_text(encoding="utf-8"))
        decision_unsigned = dict(decision_payload)
        decision_recorded = str(decision_unsigned.pop("decision_sha256"))
        if decision_recorded != _canonical_sha256(decision_unsigned):
            raise ValueError("C5R original decision checksum mismatch")
        if decision_recorded != str(replication.get("original_c5_decision_sha256", "")):
            raise ValueError("C5R original decision identity changed")
        if not bool(decision_payload.get("independent_replication_authorized")):
            raise ValueError("C5 decision did not authorize independent replication")
        if set(int(v) for v in payload["seed_panel"]) & set(int(v) for v in original_payload["seed_panel"]):
            raise ValueError("C5R seed panel overlaps original C5")
        if bool(replication.get("original_observations_used_for_replication_pass_fail", True)):
            raise ValueError("C5R cannot reuse original C5 observations for pass/fail")
    return payload


def _stable_hash(seed: int, value: int) -> int:
    with np.errstate(over="ignore"):
        x = np.uint64(value) ^ (np.uint64(seed) * np.uint64(0x9E3779B97F4A7C15))
        x ^= x >> np.uint64(30)
        x *= np.uint64(0xBF58476D1CE4E5B9)
        x ^= x >> np.uint64(27)
        x *= np.uint64(0x94D049BB133111EB)
        x ^= x >> np.uint64(31)
    return int(x)


def _build_pair_reservoirs(lineages: np.ndarray, seed: int, p: Parameters) -> tuple[list[dict[str, Any]], list[int]]:
    values = sorted(set(int(v) for v in np.asarray(lineages, dtype=np.uint64).tolist()))
    if len(values) != p.initial_population:
        raise ValueError("C5 source founder lineage count mismatch")
    ordered = sorted(values, key=lambda value: (_stable_hash(seed, value), value))
    registered_count = (p.sender_reservoir_count + p.receiver_reservoir_count) * p.lineages_per_reservoir
    registered = ordered[:registered_count]
    background = ordered[registered_count:]
    reservoirs: list[dict[str, Any]] = []
    for slot in range(p.sender_reservoir_count + p.receiver_reservoir_count):
        start = slot * p.lineages_per_reservoir
        role = "sender" if slot < p.sender_reservoir_count else "receiver"
        pair_slot = slot if role == "sender" else slot - p.sender_reservoir_count
        reservoirs.append({
            "slot": slot,
            "role": role,
            "pair_slot": pair_slot,
            "lineage_ids": registered[start : start + p.lineages_per_reservoir],
        })
    return reservoirs, background


def _representative(sim: Simulation, lineages: list[int]) -> dict[str, int] | None:
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if active.size == 0:
        return None
    candidates = active[np.isin(sim.entities.lineage_id[active], np.asarray(lineages, dtype=np.uint64))]
    if candidates.size == 0:
        return None
    ids = sim.entities.entity_id[candidates]
    row = int(candidates[int(np.argmin(ids))])
    return {
        "row": row,
        "entity_id": int(sim.entities.entity_id[row]),
        "lineage_id": int(sim.entities.lineage_id[row]),
        "generation": int(sim.entities.generation[row]),
    }


def _pair_representatives(sim: Simulation, source: dict[str, Any], p: Parameters) -> list[dict[str, Any]]:
    by_pair: dict[int, dict[str, Any]] = {i: {"pair_slot": i} for i in range(p.pairs)}
    for reservoir in source["reservoirs"]:
        rep = _representative(sim, list(reservoir["lineage_ids"]))
        if rep is not None:
            by_pair[int(reservoir["pair_slot"])][str(reservoir["role"])] = rep
    return [item for item in by_pair.values() if "sender" in item and "receiver" in item]


def _task_seed(seed: int, task_index: int) -> int:
    return int(seed) * 100 + int(task_index) + 1


def _prepare_source(
    *,
    merged_config: str,
    output_root: str,
    seed: int,
    p: Parameters,
    target_registry_sha256: str,
) -> dict[str, Any]:
    root = Path(output_root)
    source_dir = root / "sources" / f"seed_{seed}"
    source_dir.mkdir(parents=True, exist_ok=True)
    base = load_config(merged_config)
    cfg = replace(base, run=replace(base.run, seed=int(seed)))
    sim = Simulation(cfg, source_dir / "runtime", backend="cpu")
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if active.size != p.initial_population:
        raise ValueError("C5 ecological source is not 256-founder")
    reservoirs, background = _build_pair_reservoirs(sim.entities.lineage_id[active], seed, p)
    sim.step()
    checkpoint = sim.save_full_checkpoint(source_dir / "shared_source.sechk")
    verification_path = root / "registry_input_verification.json"
    verification_sha = None
    if verification_path.is_file():
        verification = json.loads(verification_path.read_text(encoding="utf-8"))
        verification_sha = verification.get("verification_sha256")
    payload: dict[str, Any] = {
        "schema": SOURCE_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": str(target_registry_sha256),
        "source_registry_input_verification_sha256": verification_sha,
        "seed": int(seed),
        "source_tick": int(sim.tick),
        "initial_alive": int(np.count_nonzero(sim.entities.alive)),
        "initial_births": int(sim.total_births),
        "initial_deaths": int(sim.total_deaths),
        "initial_harvested_resources": sim.total_harvested_resources.astype(float).tolist(),
        "initial_requested_resources": sim.total_requested_harvest_resources.astype(float).tolist(),
        "checkpoint": checkpoint.relative_to(root).as_posix(),
        "checkpoint_file_sha256": _sha256_file(checkpoint),
        "reservoirs": reservoirs,
        "background_lineages": background,
        "reservoir_assignment_result_independent": True,
        "resource_or_lineage_feedback_used": False,
    }
    payload["source_record_sha256"] = _canonical_sha256(payload)
    _write_json(source_dir / "source_record.json", payload)
    return payload


def _apply_communication_task(
    sim: Simulation,
    *,
    source: dict[str, Any],
    seed: int,
    task_index: int,
    relative_tick: int,
    condition: str,
    arm: str,
    task_base: Any,
    branch_dir: Path,
    p: Parameters,
) -> dict[str, Any]:
    pairs = _pair_representatives(sim, source, p)
    instrument = run_c4b_arm(
        task_base,
        _task_seed(seed, task_index),
        condition,
        arm,
        C4bParameters(),
        branch_dir / "instrument" / f"episode_{task_index}",
    )
    own = np.asarray(instrument["own_cues"], dtype=np.float64)
    actions = np.asarray(instrument["receiver_actions"], dtype=np.int32)
    threshold = float(C4bParameters().receiver_threshold)
    expected_resource = own > threshold
    correct = np.where(
        expected_resource,
        actions == int(Action.MOVE_RESOURCE),
        actions == int(Action.MOVE_SOCIAL),
    )
    sender_debit = np.asarray(instrument["sender_energy_debit"], dtype=np.float64)
    outcomes: list[dict[str, Any]] = []
    for pair in pairs:
        slot = int(pair["pair_slot"])
        sender = pair["sender"]
        receiver = pair["receiver"]
        sender_row = int(sender["row"])
        receiver_row = int(receiver["row"])
        energy_before = float(sim.entities.energy[sender_row])
        integrity_before = float(sim.entities.integrity[receiver_row])
        debit = float(sender_debit[slot])
        damage = 0.0 if bool(correct[slot]) else float(p.wrong_choice_integrity_consequence)
        sim.entities.energy[sender_row] = np.float32(energy_before - debit)
        if damage:
            sim.entities.integrity[receiver_row] = np.float32(integrity_before - damage)
        outcomes.append({
            "pair_slot": slot,
            "sender_entity_id": int(sender["entity_id"]),
            "sender_lineage_id": int(sender["lineage_id"]),
            "sender_generation": int(sender["generation"]),
            "receiver_entity_id": int(receiver["entity_id"]),
            "receiver_lineage_id": int(receiver["lineage_id"]),
            "receiver_generation": int(receiver["generation"]),
            "correct": bool(correct[slot]),
            "sender_energy_debit": debit,
            "receiver_integrity_damage": damage,
            "sender_energy_before": energy_before,
            "sender_energy_after": float(sim.entities.energy[sender_row]),
            "receiver_integrity_before": integrity_before,
            "receiver_integrity_after": float(sim.entities.integrity[receiver_row]),
        })
    return {
        "task_index": int(task_index),
        "relative_tick": int(relative_tick),
        "task_seed": _task_seed(seed, task_index),
        "condition": condition,
        "arm": arm,
        "available_pair_slots": [int(item["pair_slot"]) for item in pairs],
        "completed_pair_slots": [int(item["pair_slot"]) for item in outcomes],
        "completed_count": len(outcomes),
        "correct_count": sum(int(item["correct"]) for item in outcomes),
        "outcomes": outcomes,
        "instrument_projection_cost_units": int(instrument["projection_cost_units"]),
        "instrument_projection_energy": float(instrument["projection_energy"]),
        "instrument_direct_message_count": int(instrument["direct_message_count"]),
        "instrument_receiver_event_count": int(instrument["receiver_event_count"]),
        "instrument_sha256": _canonical_sha256({
            "own_cues": instrument["own_cues"],
            "root_content_values": instrument["root_content_values"],
            "receiver_actions": instrument["receiver_actions"],
            "sender_energy_debit": instrument["sender_energy_debit"],
            "projection_cost_units": instrument["projection_cost_units"],
            "receiver_event_count": instrument["receiver_event_count"],
        }),
        "fixed_c4b_protocol_is_study_instrument": True,
    }


def _outcome_metrics(sim: Simulation, source: dict[str, Any], episodes: list[dict[str, Any]], p: Parameters) -> dict[str, Any]:
    metrics = _metrics(
        sim,
        start_births=int(source["initial_births"]),
        start_deaths=int(source["initial_deaths"]),
        initial_alive=int(source["initial_alive"]),
    )
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    integrity = sim.entities.integrity[active].astype(np.float64)
    energy = sim.entities.energy[active].astype(np.float64)
    initial_harvest = np.asarray(source["initial_harvested_resources"], dtype=np.float64)
    initial_requested = np.asarray(source["initial_requested_resources"], dtype=np.float64)
    outcomes = [item for episode in episodes for item in episode["outcomes"]]
    metrics.update({
        "integrity_sum": float(np.sum(integrity)) if integrity.size else 0.0,
        "integrity_mean": float(np.mean(integrity)) if integrity.size else 0.0,
        "energy_sum": float(np.sum(energy)) if energy.size else 0.0,
        "energy_mean": float(np.mean(energy)) if energy.size else 0.0,
        "harvested_resources": (sim.total_harvested_resources.astype(np.float64) - initial_harvest).astype(float).tolist(),
        "requested_harvest_resources": (sim.total_requested_harvest_resources.astype(np.float64) - initial_requested).astype(float).tolist(),
        "task_completed_total": len(outcomes),
        "task_correct_total": sum(int(item["correct"]) for item in outcomes),
        "task_receiver_integrity_damage_total": float(sum(item["receiver_integrity_damage"] for item in outcomes)),
        "task_sender_energy_debit_total": float(sum(item["sender_energy_debit"] for item in outcomes)),
    })
    return metrics


def _run_branch(
    *,
    source: dict[str, Any],
    output_root: str,
    merged_config: str,
    task_config: str,
    condition: str,
    arm: str,
    p: Parameters,
) -> dict[str, Any]:
    seed = int(source["seed"])
    root = Path(output_root)
    branch_dir = root / "branches" / f"seed_{seed}" / condition / arm
    sim = Simulation.from_checkpoint(
        root / str(source["checkpoint"]),
        branch_dir / "runtime",
        backend="cpu",
        until_tick=int(source["source_tick"]) + p.branch_ticks,
    )
    task_base = load_config(task_config)
    task_by_tick = {tick: index for index, tick in enumerate(p.task_ticks)}
    checkpoint_set = set(p.checkpoints)
    episodes: list[dict[str, Any]] = []
    checkpoint_records: list[dict[str, Any]] = []
    relative_tick = 0
    while relative_tick < p.branch_ticks:
        sim.step()
        relative_tick = int(sim.tick) - int(source["source_tick"])
        if relative_tick in task_by_tick:
            episodes.append(_apply_communication_task(
                sim,
                source=source,
                seed=seed,
                task_index=task_by_tick[relative_tick],
                relative_tick=relative_tick,
                condition=condition,
                arm=arm,
                task_base=task_base,
                branch_dir=branch_dir,
                p=p,
            ))
        if relative_tick in checkpoint_set:
            item = _outcome_metrics(sim, source, episodes, p)
            item["relative_tick"] = relative_tick
            checkpoint_records.append(item)
    payload: dict[str, Any] = {
        "schema": BRANCH_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": str(source["target_registry_sha256"]),
        "seed": seed,
        "condition": condition,
        "arm": arm,
        "source_record_sha256": source["source_record_sha256"],
        "relative_horizon_ticks": p.branch_ticks,
        "checkpoint_records": checkpoint_records,
        "episodes": episodes,
        "final_metrics": _outcome_metrics(sim, source, episodes, p),
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "fixed_sender_receiver_role_inherited": False,
        "language_claim_authorized": False,
    }
    payload["branch_record_sha256"] = _canonical_sha256(payload)
    _write_json(branch_dir / "branch_record.json", payload)
    return payload


def _parameters_for_target(target: dict[str, Any], *, max_workers: int | None = None) -> Parameters:
    return Parameters(
        seeds=tuple(int(v) for v in target["seed_panel"]),
        max_workers=int(target["execution"]["max_workers_default"] if max_workers is None else max_workers),
    )


def run(
    target_path: str | Path,
    output: str | Path,
    *,
    max_workers: int | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    target_path = Path(target_path).expanduser().resolve()
    target = load_target(target_path)
    p = _parameters_for_target(target, max_workers=max_workers)
    p.validate()
    root = Path(output).expanduser().resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    project_root = _project_root_for_target(target_path)
    source_registry = project_root / str(target["source_contract"]["qualified_256_source_registry"])
    merged = _thought_chain_merged_config(source_registry, json.loads(source_registry.read_text()), root)
    task_config = project_root / str(target["instrument_contract"]["task_config"])

    with ProcessPoolExecutor(max_workers=min(p.max_workers, len(p.seeds))) as pool:
        futures = {
            pool.submit(
                _prepare_source, merged_config=str(merged), output_root=str(root),
                seed=seed, p=p, target_registry_sha256=str(target["registry_sha256"])
            ): seed
            for seed in p.seeds
        }
        sources = {seed: futures[seed].result() for seed in p.seeds}

    jobs = []
    with ProcessPoolExecutor(max_workers=p.max_workers) as pool:
        for seed in p.seeds:
            for condition in CONDITIONS:
                for arm in ARMS:
                    jobs.append(pool.submit(
                        _run_branch,
                        source=sources[seed],
                        output_root=str(root),
                        merged_config=str(merged),
                        task_config=str(task_config),
                        condition=condition,
                        arm=arm,
                        p=p,
                    ))
        branches = [future.result() for future in jobs]

    report: dict[str, Any] = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": target["registry_sha256"],
        "parameters": asdict(p),
        "conditions": list(CONDITIONS),
        "arms": list(ARMS),
        "source_records": [sources[seed] for seed in p.seeds],
        "branch_records": sorted(branches, key=lambda item: (int(item["seed"]), str(item["condition"]), str(item["arm"]))),
        "c4b_fixed_protocol_used_only_as_study_instrument": True,
        "sender_receiver_roles_are_study_only_reservoir_slots": True,
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "communication_evolved_or_learned_in_study": False,
        "language_claim_authorized": False,
        "fitness_or_natural_selection_claim_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def expected_shards(target: dict[str, Any]) -> tuple[ShardKey, ...]:
    return tuple(
        ShardKey(int(seed), str(condition), str(arm))
        for seed in target["seed_panel"]
        for condition in target["formal_panel"]["conditions"]
        for arm in target["formal_panel"]["arms"]
    )


def _source_record_path(root: Path, seed: int) -> Path:
    return root / "sources" / f"seed_{seed}" / "source_record.json"


def _branch_dir(root: Path, key: ShardKey) -> Path:
    return root / "branches" / key.slug


def _branch_record_path(root: Path, key: ShardKey) -> Path:
    return _branch_dir(root, key) / "branch_record.json"


def _progress_path(root: Path, key: ShardKey) -> Path:
    return _branch_dir(root, key) / "progress_record.json"


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _validate_canonical(payload: dict[str, Any], sha_key: str, label: str) -> None:
    unsigned = dict(payload)
    expected = str(unsigned.pop(sha_key))
    if expected != _canonical_sha256(unsigned):
        raise ValueError(f"C5 {label} checksum mismatch")


def _load_source_record(
    root: Path,
    seed: int,
    target: dict[str, Any],
    *,
    require_checkpoint: bool = True,
) -> dict[str, Any]:
    path = _source_record_path(root, seed)
    if not path.is_file():
        raise FileNotFoundError(path)
    payload = _load_json(path)
    if payload.get("schema") != SOURCE_SCHEMA:
        raise ValueError("unsupported C5 source record schema")
    _validate_canonical(payload, "source_record_sha256", "source record")
    if int(payload["seed"]) != int(seed):
        raise ValueError("C5 source seed mismatch")
    if str(payload.get("target_registry_sha256")) != str(target["registry_sha256"]):
        raise ValueError("C5 source/target identity mismatch")
    if int(payload["initial_alive"]) != int(target["source_contract"]["initial_population"]):
        raise ValueError("C5 source initial population mismatch")
    if require_checkpoint:
        checkpoint = root / str(payload["checkpoint"])
        if not checkpoint.is_file() or _sha256_file(checkpoint) != str(payload["checkpoint_file_sha256"]):
            raise ValueError("C5 source checkpoint missing or changed")
    return payload


def _validate_branch_record(
    payload: dict[str, Any],
    target: dict[str, Any],
    source: dict[str, Any],
    key: ShardKey,
) -> None:
    if payload.get("schema") != BRANCH_SCHEMA:
        raise ValueError("unsupported C5 branch record schema")
    _validate_canonical(payload, "branch_record_sha256", "branch record")
    if str(payload.get("target_registry_sha256")) != str(target["registry_sha256"]):
        raise ValueError("C5 branch/target identity mismatch")
    if str(payload["source_record_sha256"]) != str(source["source_record_sha256"]):
        raise ValueError("C5 branch/source identity mismatch")
    if (int(payload["seed"]), str(payload["condition"]), str(payload["arm"])) != (
        key.seed, key.condition, key.arm
    ):
        raise ValueError("C5 branch key mismatch")
    if int(payload["relative_horizon_ticks"]) != int(target["formal_panel"]["horizon_ticks"]):
        raise ValueError("C5 branch horizon mismatch")
    if [int(v["relative_tick"]) for v in payload["checkpoint_records"]] != [
        int(v) for v in target["formal_panel"]["checkpoint_ticks"]
    ]:
        raise ValueError("C5 branch checkpoint panel mismatch")
    if [int(v["relative_tick"]) for v in payload["episodes"]] != [
        int(v) for v in target["formal_panel"]["task_ticks"]
    ]:
        raise ValueError("C5 branch task panel mismatch")


def prepare_source(
    target_path: str | Path,
    output_root: str | Path,
    seed: int,
    *,
    overwrite: bool = False,
) -> dict[str, Any]:
    target_path = Path(target_path).expanduser().resolve()
    target = load_target(target_path)
    if int(seed) not in set(int(v) for v in target["seed_panel"]):
        raise ValueError("unexpected C5 source seed")
    root = Path(output_root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    path = _source_record_path(root, int(seed))
    if path.exists() and not overwrite:
        return _load_source_record(root, int(seed), target, require_checkpoint=True)
    source_dir = path.parent
    if overwrite and source_dir.exists():
        shutil.rmtree(source_dir)
    project_root = _project_root_for_target(target_path)
    source_registry = project_root / str(target["source_contract"]["qualified_256_source_registry"])
    merged = _thought_chain_merged_config(source_registry, json.loads(source_registry.read_text()), root)
    p = _parameters_for_target(target)
    return _prepare_source(
        merged_config=str(merged), output_root=str(root), seed=int(seed), p=p,
        target_registry_sha256=str(target["registry_sha256"]),
    )


def prepare_sources(
    target_path: str | Path,
    output_root: str | Path,
    *,
    max_workers: int = 1,
    overwrite: bool = False,
) -> list[dict[str, Any]]:
    target_path = Path(target_path).expanduser().resolve()
    target = load_target(target_path)
    seeds = tuple(int(v) for v in target["seed_panel"])
    root = Path(output_root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    project_root = _project_root_for_target(target_path)
    source_registry = project_root / str(target["source_contract"]["qualified_256_source_registry"])
    _thought_chain_merged_config(source_registry, json.loads(source_registry.read_text()), root)
    if max_workers <= 1:
        return [prepare_source(target_path, output_root, seed, overwrite=overwrite) for seed in seeds]
    records: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=min(max_workers, len(seeds))) as pool:
        futures = {
            pool.submit(prepare_source, target_path, output_root, seed, overwrite=overwrite): seed
            for seed in seeds
        }
        for future in as_completed(futures):
            records.append(future.result())
    return sorted(records, key=lambda item: int(item["seed"]))


def _write_progress(
    path: Path,
    *,
    target: dict[str, Any],
    source: dict[str, Any],
    key: ShardKey,
    relative_tick: int,
    checkpoint: Path,
    checkpoint_records: list[dict[str, Any]],
    episodes: list[dict[str, Any]],
) -> None:
    payload = {
        "schema": PROGRESS_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": target["registry_sha256"],
        "source_record_sha256": source["source_record_sha256"],
        "seed": key.seed,
        "condition": key.condition,
        "arm": key.arm,
        "relative_tick": int(relative_tick),
        "checkpoint": checkpoint.name,
        "checkpoint_file_sha256": _sha256_file(checkpoint),
        "checkpoint_records": checkpoint_records,
        "episodes": episodes,
    }
    payload["progress_sha256"] = _canonical_sha256(payload)
    _write_json(path, payload)


def _load_progress(
    root: Path,
    key: ShardKey,
    target: dict[str, Any],
    source: dict[str, Any],
) -> tuple[Path, list[dict[str, Any]], list[dict[str, Any]], int] | None:
    path = _progress_path(root, key)
    if not path.exists():
        return None
    payload = _load_json(path)
    if payload.get("schema") != PROGRESS_SCHEMA:
        raise ValueError("unsupported C5 progress schema")
    _validate_canonical(payload, "progress_sha256", "progress record")
    if str(payload["target_registry_sha256"]) != str(target["registry_sha256"]):
        raise ValueError("C5 progress/target identity mismatch")
    if str(payload["source_record_sha256"]) != str(source["source_record_sha256"]):
        raise ValueError("C5 progress/source identity mismatch")
    if (int(payload["seed"]), str(payload["condition"]), str(payload["arm"])) != (
        key.seed, key.condition, key.arm
    ):
        raise ValueError("C5 progress key mismatch")
    checkpoint = _branch_dir(root, key) / str(payload["checkpoint"])
    if not checkpoint.is_file() or _sha256_file(checkpoint) != str(payload["checkpoint_file_sha256"]):
        raise ValueError("C5 progress checkpoint missing or changed")
    return checkpoint, list(payload["checkpoint_records"]), list(payload["episodes"]), int(payload["relative_tick"])


def run_shard(
    target_path: str | Path,
    output_root: str | Path,
    *,
    seed: int,
    condition: str,
    arm: str,
    resume: bool = True,
    overwrite: bool = False,
) -> dict[str, Any]:
    target_path = Path(target_path).expanduser().resolve()
    target = load_target(target_path)
    root = Path(output_root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    key = ShardKey(int(seed), str(condition), str(arm))
    if key not in set(expected_shards(target)):
        raise ValueError(f"unexpected C5 shard: {key.slug}")
    source = _load_source_record(root, key.seed, target, require_checkpoint=True)
    branch_dir = _branch_dir(root, key)
    record_path = _branch_record_path(root, key)
    if record_path.exists() and not overwrite:
        payload = _load_json(record_path)
        _validate_branch_record(payload, target, source, key)
        return payload
    if overwrite and branch_dir.exists():
        shutil.rmtree(branch_dir)
    branch_dir.mkdir(parents=True, exist_ok=True)

    progress = None if not resume else _load_progress(root, key, target, source)
    if progress is None:
        sim = Simulation.from_checkpoint(
            root / str(source["checkpoint"]), branch_dir / "runtime", backend="cpu",
            until_tick=int(source["source_tick"]) + int(target["formal_panel"]["horizon_ticks"]),
        )
        checkpoint_records: list[dict[str, Any]] = []
        episodes: list[dict[str, Any]] = []
        relative_tick = 0
    else:
        checkpoint, checkpoint_records, episodes, relative_tick = progress
        sim = Simulation.from_checkpoint(
            checkpoint, branch_dir / "runtime", backend="cpu",
            until_tick=int(source["source_tick"]) + int(target["formal_panel"]["horizon_ticks"]),
        )
        if int(sim.tick) - int(source["source_tick"]) != relative_tick:
            raise ValueError("C5 progress checkpoint tick mismatch")

    project_root = _project_root_for_target(target_path)
    task_base = load_config(project_root / str(target["instrument_contract"]["task_config"]))
    p = _parameters_for_target(target)
    task_by_tick = {int(tick): index for index, tick in enumerate(target["formal_panel"]["task_ticks"])}
    checkpoints = set(int(v) for v in target["formal_panel"]["checkpoint_ticks"])
    horizon = int(target["formal_panel"]["horizon_ticks"])
    while relative_tick < horizon:
        sim.step()
        relative_tick = int(sim.tick) - int(source["source_tick"])
        if relative_tick in task_by_tick:
            index = task_by_tick[relative_tick]
            if any(int(item["task_index"]) == index for item in episodes):
                raise ValueError("C5 task episode would be applied twice")
            episodes.append(_apply_communication_task(
                sim, source=source, seed=key.seed, task_index=index,
                relative_tick=relative_tick, condition=key.condition, arm=key.arm,
                task_base=task_base, branch_dir=branch_dir, p=p,
            ))
        if relative_tick in checkpoints:
            item = _outcome_metrics(sim, source, episodes, p)
            item["relative_tick"] = relative_tick
            checkpoint_records.append(item)
            checkpoint = sim.save_full_checkpoint(branch_dir / f"checkpoint_{relative_tick:04d}.sechk")
            _write_progress(
                _progress_path(root, key), target=target, source=source, key=key,
                relative_tick=relative_tick, checkpoint=checkpoint,
                checkpoint_records=checkpoint_records, episodes=episodes,
            )
    payload = {
        "schema": BRANCH_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": target["registry_sha256"],
        "seed": key.seed,
        "condition": key.condition,
        "arm": key.arm,
        "source_record_sha256": source["source_record_sha256"],
        "relative_horizon_ticks": horizon,
        "checkpoint_records": checkpoint_records,
        "episodes": episodes,
        "final_metrics": _outcome_metrics(sim, source, episodes, p),
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "fixed_sender_receiver_role_inherited": False,
        "language_claim_authorized": False,
    }
    payload["branch_record_sha256"] = _canonical_sha256(payload)
    _write_json(record_path, payload)
    return payload


def shard_status(target_path: str | Path, output_root: str | Path) -> dict[str, Any]:
    target = load_target(target_path)
    root = Path(output_root).expanduser().resolve()
    complete: list[str] = []
    missing: list[str] = []
    invalid: list[dict[str, str]] = []
    for key in expected_shards(target):
        path = _branch_record_path(root, key)
        if not path.exists():
            missing.append(key.slug)
            continue
        try:
            source = _load_source_record(root, key.seed, target, require_checkpoint=True)
            payload = _load_json(path)
            _validate_branch_record(payload, target, source, key)
            complete.append(key.slug)
        except Exception as exc:
            invalid.append({"shard": key.slug, "error": str(exc)})
    return {
        "schema": STATUS_SCHEMA,
        "target_registry_sha256": target["registry_sha256"],
        "expected": len(expected_shards(target)),
        "complete": len(complete),
        "missing": missing,
        "invalid": invalid,
        "ready_to_assemble": not missing and not invalid,
    }


def run_all(
    target_path: str | Path,
    output_root: str | Path,
    *,
    max_workers: int,
    resume: bool = True,
) -> list[dict[str, Any]]:
    target = load_target(target_path)
    prepare_sources(target_path, output_root, max_workers=min(max_workers, 6))
    keys = expected_shards(target)
    if max_workers <= 1:
        return [run_shard(target_path, output_root, seed=k.seed, condition=k.condition, arm=k.arm, resume=resume) for k in keys]
    results: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(
                run_shard, target_path, output_root,
                seed=k.seed, condition=k.condition, arm=k.arm, resume=resume,
            ): k
            for k in keys
        }
        for future in as_completed(futures):
            results.append(future.result())
    return sorted(results, key=lambda item: (int(item["seed"]), str(item["condition"]), str(item["arm"])))


def assemble_study(
    target_path: str | Path,
    output_root: str | Path,
    *,
    output: str | Path | None = None,
) -> dict[str, Any]:
    target_path = Path(target_path).expanduser().resolve()
    target = load_target(target_path)
    root = Path(output_root).expanduser().resolve()
    status = shard_status(target_path, root)
    if not status["ready_to_assemble"]:
        raise ValueError(f"cannot assemble C5: missing={len(status['missing'])}, invalid={len(status['invalid'])}")
    sources = [_load_source_record(root, int(seed), target, require_checkpoint=True) for seed in target["seed_panel"]]
    branches = []
    for key in expected_shards(target):
        source = next(item for item in sources if int(item["seed"]) == key.seed)
        payload = _load_json(_branch_record_path(root, key))
        _validate_branch_record(payload, target, source, key)
        branches.append(payload)
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": target["registry_sha256"],
        "parameters": asdict(_parameters_for_target(target)),
        "conditions": list(CONDITIONS),
        "arms": list(ARMS),
        "source_records": sources,
        "branch_records": branches,
        "sharded_execution": True,
        "all_shards_canonical": True,
        "c4b_fixed_protocol_used_only_as_study_instrument": True,
        "sender_receiver_roles_are_study_only_reservoir_slots": True,
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "communication_evolved_or_learned_in_study": False,
        "language_claim_authorized": False,
        "fitness_or_natural_selection_claim_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    destination = Path(output).expanduser().resolve() if output else root / "study_report.json"
    _write_json(destination, report)
    return report


def pack_final(
    target_path: str | Path,
    result_root: str | Path,
    output: str | Path,
) -> dict[str, Any]:
    """Validate and package the four lightweight local C5/C5R final files."""
    target = load_target(target_path)
    root = Path(result_root).expanduser().resolve()
    required = {
        "status.json": root / "status.json",
        "study_report.json": root / "study_report.json",
        "summary.md": root / "summary.md",
        "assessment.json": root / "assessment.json",
    }
    missing = [name for name, path in required.items() if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"C5 final package missing files: {missing}")
    status = _load_json(required["status.json"])
    if status.get("schema") != STATUS_SCHEMA:
        raise ValueError("unsupported C5 status schema")
    if str(status.get("target_registry_sha256")) != str(target["registry_sha256"]):
        raise ValueError("C5 status/target identity mismatch")
    if not bool(status.get("ready_to_assemble")) or status.get("missing") or status.get("invalid"):
        raise ValueError("C5 status is not complete/canonical")
    expected_count = len(expected_shards(target))
    if int(status.get("expected", -1)) != expected_count or int(status.get("complete", -1)) != expected_count:
        raise ValueError("C5 status branch count mismatch")
    study = _load_json(required["study_report.json"])
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported C5 study schema")
    _validate_canonical(study, "study_sha256", "study report")
    if str(study.get("target_registry_sha256")) != str(target["registry_sha256"]):
        raise ValueError("C5 study/target identity mismatch")
    if len(study.get("source_records", [])) != len(target["seed_panel"]):
        raise ValueError("C5 packaged source count mismatch")
    if len(study.get("branch_records", [])) != expected_count:
        raise ValueError("C5 packaged branch count mismatch")
    assessment = _load_json(required["assessment.json"])
    unsigned = dict(assessment)
    assessment_sha = str(unsigned.pop("assessment_sha256", ""))
    if not assessment_sha or assessment_sha != _canonical_sha256(unsigned):
        raise ValueError("C5 assessment checksum mismatch")
    if str(assessment.get("target_registry_sha256")) != str(target["registry_sha256"]):
        raise ValueError("C5 assessment/target identity mismatch")
    if str(assessment.get("study_sha256")) != str(study["study_sha256"]):
        raise ValueError("C5 assessment/study identity mismatch")
    files = []
    for name, path in required.items():
        data = path.read_bytes()
        files.append({"path": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {
        "schema": "se-subject-vm-communication-ecological-c5-final-bundle-v1",
        "project_version": __version__,
        "target_registry_sha256": target["registry_sha256"],
        "study_sha256": study["study_sha256"],
        "assessment_sha256": assessment_sha,
        "assessment_passed": bool(assessment.get("passed")),
        "files": files,
    }
    manifest["manifest_sha256"] = _canonical_sha256(manifest)
    destination = Path(output).expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, path in required.items():
            archive.write(path, arcname=name)
        archive.writestr("RESULT_BUNDLE_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return {
        "output": str(destination),
        "output_sha256": _sha256_file(destination),
        "manifest_sha256": manifest["manifest_sha256"],
        "assessment_passed": manifest["assessment_passed"],
    }


def run_smoke(target_path: str | Path, output: str | Path, *, overwrite: bool = False) -> dict[str, Any]:
    """Run one 96-tick non-formal branch with two C4b task episodes."""
    target_path = Path(target_path).expanduser().resolve()
    target = load_target(target_path)
    p = Parameters(
        seeds=tuple(int(v) for v in target["seed_panel"]),
        branch_ticks=96, checkpoints=(48, 96), task_ticks=(32, 64), max_workers=1,
    )
    root = Path(output).expanduser().resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    project_root = _project_root_for_target(target_path)
    source_registry = project_root / str(target["source_contract"]["qualified_256_source_registry"])
    merged = _thought_chain_merged_config(source_registry, json.loads(source_registry.read_text()), root)
    source = _prepare_source(
        merged_config=str(merged), output_root=str(root), seed=int(target["seed_panel"][0]), p=p,
        target_registry_sha256=str(target["registry_sha256"]),
    )
    record = _run_branch(
        source=source,
        output_root=str(root),
        merged_config=str(merged),
        task_config=str(project_root / str(target["instrument_contract"]["task_config"])),
        condition="sender-only-asymmetric",
        arm="intact-communication",
        p=p,
    )
    payload = {
        "schema": "se-subject-vm-communication-ecological-c5-smoke-v1",
        "formal_evidence": False,
        "seed": int(target["seed_panel"][0]),
        "condition": record["condition"],
        "arm": record["arm"],
        "source_initial_alive": source["initial_alive"],
        "registered_pair_slots": p.pairs,
        "completed_pair_counts": [item["completed_count"] for item in record["episodes"]],
        "correct_counts": [item["correct_count"] for item in record["episodes"]],
        "final_alive": record["final_metrics"]["alive"],
        "task_sender_energy_debit_total": record["final_metrics"]["task_sender_energy_debit_total"],
        "task_receiver_integrity_damage_total": record["final_metrics"]["task_receiver_integrity_damage_total"],
    }
    payload["smoke_sha256"] = _canonical_sha256(payload)
    _write_json(root / "smoke_report.json", payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="C5 sharded ecological communication local study")
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", required=True)

    prepare = sub.add_parser("prepare-source")
    prepare.add_argument("--target", required=True)
    prepare.add_argument("--output-root", required=True)
    prepare.add_argument("--seed", type=int, required=True)
    prepare.add_argument("--overwrite", action="store_true")

    prepare_all = sub.add_parser("prepare-sources")
    prepare_all.add_argument("--target", required=True)
    prepare_all.add_argument("--output-root", required=True)
    prepare_all.add_argument("--max-workers", type=int, default=1)
    prepare_all.add_argument("--overwrite", action="store_true")

    shard = sub.add_parser("run-shard")
    shard.add_argument("--target", required=True)
    shard.add_argument("--output-root", required=True)
    shard.add_argument("--seed", type=int, required=True)
    shard.add_argument("--condition", choices=CONDITIONS, required=True)
    shard.add_argument("--arm", choices=ARMS, required=True)
    shard.add_argument("--resume", action="store_true")
    shard.add_argument("--overwrite", action="store_true")

    all_parser = sub.add_parser("run-all")
    all_parser.add_argument("--target", required=True)
    all_parser.add_argument("--output-root", required=True)
    all_parser.add_argument("--max-workers", type=int, default=8)
    all_parser.add_argument("--resume", action="store_true")

    pack = sub.add_parser("pack-final")
    pack.add_argument("--target", required=True)
    pack.add_argument("--result-root", required=True)
    pack.add_argument("--output", required=True)

    smoke = sub.add_parser("smoke")
    smoke.add_argument("--target", required=True)
    smoke.add_argument("--output", required=True)
    smoke.add_argument("--overwrite", action="store_true")

    status_parser = sub.add_parser("status")
    status_parser.add_argument("--target", required=True)
    status_parser.add_argument("--output-root", required=True)

    assemble = sub.add_parser("assemble")
    assemble.add_argument("--target", required=True)
    assemble.add_argument("--output-root", required=True)
    assemble.add_argument("--output")

    run_legacy = sub.add_parser("run")
    run_legacy.add_argument("--target", required=True)
    run_legacy.add_argument("--output", required=True)
    run_legacy.add_argument("--max-workers", type=int)
    run_legacy.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()
    if args.command == "verify-target":
        target = load_target(args.target)
        result = {
            "schema": "se-subject-vm-communication-ecological-c5-target-verification-v1",
            "passed": True,
            "target_registry_sha256": target["registry_sha256"],
            "seed_panel": target["seed_panel"],
            "branch_count": len(expected_shards(target)),
            "large_or_long_panel_run_location": target["execution"]["large_or_long_panel_run_location"],
        }
    elif args.command == "prepare-source":
        result = prepare_source(args.target, args.output_root, args.seed, overwrite=args.overwrite)
    elif args.command == "prepare-sources":
        result = prepare_sources(args.target, args.output_root, max_workers=args.max_workers, overwrite=args.overwrite)
    elif args.command == "run-shard":
        result = run_shard(
            args.target, args.output_root, seed=args.seed, condition=args.condition,
            arm=args.arm, resume=args.resume, overwrite=args.overwrite,
        )
    elif args.command == "run-all":
        result = run_all(args.target, args.output_root, max_workers=args.max_workers, resume=args.resume)
    elif args.command == "pack-final":
        result = pack_final(args.target, args.result_root, args.output)
    elif args.command == "smoke":
        result = run_smoke(args.target, args.output, overwrite=args.overwrite)
    elif args.command == "status":
        result = shard_status(args.target, args.output_root)
    elif args.command == "assemble":
        result = assemble_study(args.target, args.output_root, output=args.output)
    elif args.command == "run":
        result = run(args.target, args.output, max_workers=args.max_workers, overwrite=args.overwrite)
    else:  # pragma: no cover
        raise AssertionError(args.command)
    print(json.dumps(result if not isinstance(result, list) else {"records": result}, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
