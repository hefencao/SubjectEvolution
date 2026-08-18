"""PRED-OE0: repeated ordinary-world experience through the existing predictor.

This study closes the integration gap between PRED-SV1 synthetic training and
PRED-OW0 one-tick production wiring. It adds no runtime owner: ordinary final
Actions are committed by PRED-OW0, ordinary ObjectiveEvents settle them, and
existing Action-conditioned binding edges learn repeated consequences.
Prediction is deliberately not consumed by policy in this assay.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..cfg import load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import ACTIVATION_PHASE_MASK, OBJECTIVE_EVENT_DELTA_NAMES, OP_LINEAR
from .subject_vm_context_conditioned_joint_opportunity_sg18 import _apply_opportunities
from .subject_vm_multiopportunity_value_system_sg15 import BASE_CONFIG, _configured_world
from .subject_vm_prediction_ordinary_world_wiring_pow0 import _subject_vm_cfg
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-OE0"
TARGET_SCHEMA = "se-subject-vm-pred-oe0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-oe0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-oe0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "699xx"
DEVELOPMENT_SEEDS = (70101, 70102, 70103, 70104)
ACTION_COUNT = len(Action)
RESOURCE0_FACT_PORT = len(OBJECTIVE_EVENT_DELTA_NAMES)
ENERGY_COST_FACT_PORT = len(OBJECTIVE_EVENT_DELTA_NAMES) + 8
TARGETS = (
    (int(Action.HARVEST), RESOURCE0_FACT_PORT, "harvest_resource0", 1),
    (int(Action.SHARE), RESOURCE0_FACT_PORT, "share_resource0", -1),
    (int(Action.REPRODUCE), ENERGY_COST_FACT_PORT, "reproduce_energy_cost", 1),
)


@dataclass(frozen=True)
class Parameters:
    founders: int = 32
    max_entities: int = 128
    horizon_ticks: int = 80
    burnin_ticks: int = 24
    grid_x: int = 2
    grid_y: int = 2
    initial_energy: float = 10.0
    max_energy: float = 10.0
    maintenance_cost: float = 0.04
    acquisition_period_ticks: int = 4
    acquisition_offset_ticks: int = 2
    acquisition_duration_ticks: int = 1
    acquisition_window_resource_budget: float = 22.4
    baseline_harvest_rate: float = 0.3
    acquisition_window_harvest_rate: float = 1.2
    reproduction_period_ticks: int = 4
    reproduction_offset_ticks: int = 0
    reproduction_duration_ticks: int = 1
    season_fertility: float = 0.5
    off_season_fertility: float = 0.0
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    edge_learning_rate: float = 0.1

    def validate(self) -> None:
        if (self.founders, self.max_entities, self.horizon_ticks, self.burnin_ticks) != (32, 128, 80, 24):
            raise ValueError("PRED-OE0 population/horizon contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("PRED-OE0 grid changed")
        if (self.initial_energy, self.max_energy, self.maintenance_cost) != (10.0, 10.0, 0.04):
            raise ValueError("PRED-OE0 lifecycle exposure fixture changed")
        if (self.acquisition_period_ticks, self.acquisition_offset_ticks, self.acquisition_duration_ticks) != (4, 2, 1):
            raise ValueError("PRED-OE0 acquisition schedule changed")
        if (self.reproduction_period_ticks, self.reproduction_offset_ticks, self.reproduction_duration_ticks) != (4, 0, 1):
            raise ValueError("PRED-OE0 reproduction schedule changed")
        if (self.season_fertility, self.off_season_fertility) != (0.5, 0.0):
            raise ValueError("PRED-OE0 fertility schedule changed")
        if (self.reproduction_threshold, self.reproduction_cost) != (2.8, 1.4):
            raise ValueError("PRED-OE0 reproduction semantics changed")
        if self.edge_learning_rate != 0.1:
            raise ValueError("PRED-OE0 existing prediction learning-rate fixture changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return _canonical_sha256(payload)


def _sg18_like_parameters(seed: int, p: Parameters) -> Any:
    from .subject_vm_context_conditioned_joint_opportunity_sg18 import Parameters as SG18Parameters
    return SG18Parameters(
        seeds=(int(seed),), founders=p.founders, max_entities=p.max_entities,
        horizon_ticks=p.horizon_ticks, grid_x=p.grid_x, grid_y=p.grid_y,
        acquisition_period_ticks=p.acquisition_period_ticks,
        acquisition_offset_ticks=p.acquisition_offset_ticks,
        acquisition_duration_ticks=p.acquisition_duration_ticks,
        acquisition_window_resource_budget=p.acquisition_window_resource_budget,
        baseline_harvest_rate=p.baseline_harvest_rate,
        acquisition_window_harvest_rate=p.acquisition_window_harvest_rate,
        reproduction_period_ticks=p.reproduction_period_ticks,
        reproduction_offset_ticks=p.reproduction_offset_ticks,
        reproduction_duration_ticks=p.reproduction_duration_ticks,
        season_fertility=p.season_fertility, off_season_fertility=p.off_season_fertility,
        maintenance_cost=p.maintenance_cost, initial_energy=p.initial_energy,
        max_energy=p.max_energy, reproduction_threshold=p.reproduction_threshold,
        reproduction_cost=p.reproduction_cost,
    )


def _cfg(*, project: Path, seed: int, binding_write: bool, p: Parameters):
    base = load_config(project / BASE_CONFIG)
    exposure = _sg18_like_parameters(seed, p)
    cfg = _configured_world(base, seed=seed, p=exposure, evolve_readout=False)
    subject_vm = _subject_vm_cfg(action_binding_write_enabled=binding_write)
    subject_vm = replace(
        subject_vm,
        regions=tuple(replace(region, edge_capacity=4) for region in subject_vm.regions),
        prediction=replace(
            subject_vm.prediction,
            candidate_projection_enabled=True,
            max_active_paths=2,
            max_edge_write_paths=4,
            edge_learning_rate=p.edge_learning_rate,
            edge_learned_delta_clip=8.0,
        ),
    )
    cfg = replace(
        cfg,
        run=replace(cfg.run, ticks=1),
        entities=replace(cfg.entities, initial_energy=p.initial_energy, max_energy=p.max_energy),
        subject_vm=subject_vm,
    )
    validate_config(cfg)
    return cfg, exposure


def _install_probe(sim: Simulation) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("PRED-OE0 requires SubjectVM storage")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    actions = np.arange(ACTION_COUNT, dtype=np.int16)
    readouts = (ACTION_COUNT, ACTION_COUNT + 1)
    if storage.node_capacity <= readouts[-1] or storage.edge_capacity < 2 * ACTION_COUNT:
        raise RuntimeError("PRED-OE0 graph capacity insufficient")
    storage.node_expressed[rows[:, None], actions[None, :]] = True
    storage.node_operator_id[rows[:, None], actions[None, :]] = OP_LINEAR
    storage.node_bias[rows[:, None], actions[None, :]] = np.float32(1.0)
    storage.node_output_port[rows[:, None], actions[None, :]] = actions[None, :]
    storage.node_output_gate[rows[:, None], actions[None, :]] = np.float32(0.0)
    for node, port in zip(readouts, (RESOURCE0_FACT_PORT, ENERGY_COST_FACT_PORT), strict=True):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = OP_LINEAR
        storage.node_activation_phase[rows, node] = np.uint8(1)
        storage.node_prediction_port[rows, node] = np.int16(port)
        storage.node_prediction_gate[rows, node] = np.float32(1.0)
    for block, node in enumerate(readouts):
        edges = np.arange(block * ACTION_COUNT, (block + 1) * ACTION_COUNT, dtype=np.int16)
        storage.edge_expressed[rows[:, None], edges[None, :]] = True
        storage.edge_source[rows[:, None], edges[None, :]] = actions[None, :]
        storage.edge_target[rows[:, None], edges[None, :]] = np.int16(node)
        storage.edge_forward_gate[rows[:, None], edges[None, :]] = np.float32(0.0)
        storage.edge_bandwidth[rows[:, None], edges[None, :]] = np.float32(8.0)
        storage.edge_delay[rows[:, None], edges[None, :]] = np.int16(0)
        storage.edge_phase_mask[rows[:, None], edges[None, :]] = np.uint8(ACTIVATION_PHASE_MASK)
    storage.validate_internal()


def _world_state_sha(sim: Simulation) -> str:
    h = hashlib.sha256()
    for name in (
        "entity_id", "alive", "energy", "integrity", "fertility", "x", "y", "vx", "vy",
        "information_store", "genotype", "primary_subject_id",
    ):
        value = getattr(sim.entities, name, None)
        if value is None:
            continue
        arr = np.ascontiguousarray(value)
        h.update(name.encode("utf-8")); h.update(str(arr.dtype).encode("ascii")); h.update(np.asarray(arr.shape, dtype=np.int64).tobytes()); h.update(arr.tobytes())
    resource_store = getattr(sim.entities, "resource_store", None)
    if resource_store is not None:
        arr = np.ascontiguousarray(resource_store); h.update(b"resource_store"); h.update(arr.tobytes())
    env = np.ascontiguousarray(sim.environment.resources)
    h.update(b"environment_resources"); h.update(env.tobytes())
    return h.hexdigest()


def _founder_mask(entity_ids: np.ndarray, founder_ids: np.ndarray) -> np.ndarray:
    return np.isin(np.asarray(entity_ids, dtype=np.uint64), founder_ids, assume_unique=False)


def _run_arm(*, project: Path, seed: int, binding_write: bool, output_dir: Path, p: Parameters) -> dict[str, Any]:
    cfg, exposure = _cfg(project=project, seed=seed, binding_write=binding_write, p=p)
    sim = Simulation(cfg, output_dir, backend="cpu")
    sim.freeze_genotype = True
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    founder_ids = np.asarray(sim.entities.entity_id[initial], dtype=np.uint64).copy()
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(0.0)
    sim.entities.x[initial] = np.float32(0.5); sim.entities.y[initial] = np.float32(0.5)
    _install_probe(sim)

    action_counts = np.zeros(ACTION_COUNT, dtype=np.int64)
    founder_action_counts = np.zeros(ACTION_COUNT, dtype=np.int64)
    target_nonzero = {name: 0 for _, _, name, _ in TARGETS}
    mse_sum = {name: 0.0 for _, _, name, _ in TARGETS}
    mse_count = {name: 0 for _, _, name, _ in TARGETS}
    action_stream = hashlib.sha256(); realized_stream = hashlib.sha256(); world_stream = hashlib.sha256()
    schedule_exact = True

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        _, _, exact = _apply_opportunities(sim, exposure, tick)
        schedule_exact = bool(schedule_exact and exact)
        sim.step()
        settlement = sim.subject_vm.last_prediction_settlement_batch
        intents = sim.last_intents
        if settlement is None or intents is None:
            raise RuntimeError("PRED-OE0 production prediction did not settle")
        actions = np.asarray(intents.action, dtype=np.int16)
        realized = np.asarray(settlement.realized_values, dtype=np.float32)
        predicted = np.asarray(settlement.prediction_values, dtype=np.float32)
        action_counts += np.bincount(actions, minlength=ACTION_COUNT)
        founders = _founder_mask(np.asarray(intents.carrier_id, dtype=np.uint64), founder_ids)
        founder_action_counts += np.bincount(actions[founders], minlength=ACTION_COUNT)
        for action, port, name, _ in TARGETS:
            selected = founders & (actions == int(action))
            target_nonzero[name] += int(np.count_nonzero(np.abs(realized[selected, port]) > 1e-12))
            if tick >= p.burnin_ticks and np.any(selected):
                diff = realized[selected, port].astype(np.float64) - predicted[selected, port].astype(np.float64)
                mse_sum[name] += float(np.sum(diff * diff, dtype=np.float64))
                mse_count[name] += int(np.count_nonzero(selected))
        action_stream.update(actions.tobytes()); realized_stream.update(realized.tobytes())
        world_stream.update(_world_state_sha(sim).encode("ascii"))

    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    alive_ids = np.asarray(sim.entities.entity_id[alive], dtype=np.uint64)
    founder_alive = alive[_founder_mask(alive_ids, founder_ids)]
    all_open = np.ones((founder_alive.size, ACTION_COUNT), dtype=bool)
    projection = sim.subject_vm.project_prediction_candidates(
        founder_alive, tick=p.horizon_ticks, action_mask=all_open
    ) if founder_alive.size else None
    values = np.asarray(projection.values, dtype=np.float32) if projection is not None else np.zeros((0, ACTION_COUNT, 21), dtype=np.float32)
    projection_means = {
        name: float(np.mean(values[:, action, port], dtype=np.float64)) if values.size else 0.0
        for action, port, name, _ in TARGETS
    }
    return {
        "binding_write_enabled": bool(binding_write),
        "action_counts": action_counts.astype(int).tolist(),
        "founder_action_counts": founder_action_counts.astype(int).tolist(),
        "target_nonzero_founder_rows": target_nonzero,
        "late_mse_sum": mse_sum,
        "late_mse_count": mse_count,
        "late_mse": {name: (mse_sum[name] / mse_count[name] if mse_count[name] else None) for _, _, name, _ in TARGETS},
        "projection_means": projection_means,
        "founder_survivors": int(founder_alive.size),
        "final_alive": int(alive.size),
        "total_births": int(sim.total_births),
        "total_deaths": int(sim.total_deaths),
        "resource_schedule_exact_every_tick": bool(schedule_exact),
        "action_stream_sha256": action_stream.hexdigest(),
        "realized_fact_stream_sha256": realized_stream.hexdigest(),
        "ordinary_world_tick_stream_sha256": world_stream.hexdigest(),
        "final_world_state_sha256": _world_state_sha(sim),
        "prediction_accounting": asdict(sim.subject_vm.prediction_accounting),
    }


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    p = Parameters(); p.validate()
    intact = record["intact"]; cut = record["binding_write_cut"]
    exposure = {
        name: int(intact["target_nonzero_founder_rows"][name]) >= p.founders
        for _, _, name, _ in TARGETS
    }
    mse_improved: dict[str, bool] = {}
    mse_ratio: dict[str, float | None] = {}
    for _, _, name, _ in TARGETS:
        i = intact["late_mse"][name]; c = cut["late_mse"][name]
        mse_ratio[name] = (float(i) / float(c)) if i is not None and c not in (None, 0.0) else None
        mse_improved[name] = bool(i is not None and c is not None and float(i) < float(c))
    signs = {
        name: bool(float(intact["projection_means"][name]) * sign > 0.0)
        for _, _, name, sign in TARGETS
    }
    cut_zero = all(abs(float(cut["projection_means"][name])) <= 1e-12 for _, _, name, _ in TARGETS)
    gates = {
        "schedule_exact": bool(intact["resource_schedule_exact_every_tick"] and cut["resource_schedule_exact_every_tick"]),
        "all_eight_actions_compete": bool(np.all(np.asarray(intact["action_counts"], dtype=np.int64) > 0)),
        "all_founders_survive": int(intact["founder_survivors"]) == p.founders,
        "target_effective_exposure": bool(all(exposure.values())),
        "target_late_mse_improves_vs_write_cut": bool(all(mse_improved.values())),
        "learned_surface_target_signs": bool(all(signs.values())),
        "write_cut_projection_exact_zero": bool(cut_zero),
        "paired_action_stream_exact": intact["action_stream_sha256"] == cut["action_stream_sha256"],
        "paired_realized_fact_stream_exact": intact["realized_fact_stream_sha256"] == cut["realized_fact_stream_sha256"],
        "paired_world_tick_stream_exact": intact["ordinary_world_tick_stream_sha256"] == cut["ordinary_world_tick_stream_sha256"],
        "paired_final_world_exact": intact["final_world_state_sha256"] == cut["final_world_state_sha256"],
    }
    return {
        "gates": gates,
        "exposure_by_target": exposure,
        "mse_improved_by_target": mse_improved,
        "late_mse_ratio_intact_over_cut": mse_ratio,
        "projection_sign_by_target": signs,
        "supported": bool(all(gates.values())),
        "status": "SUPPORTED" if all(gates.values()) else ("INCONCLUSIVE_EFFECTIVE_EXPOSURE" if not all(exposure.values()) else "NOT_SUPPORTED"),
    }


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    p = Parameters(); p.validate()
    intact = _run_arm(project=project, seed=seed, binding_write=True, output_dir=output_root / f"seed_{seed}" / "intact", p=p)
    cut = _run_arm(project=project, seed=seed, binding_write=False, output_dir=output_root / f"seed_{seed}" / "binding_write_cut", p=p)
    record = {"schema": RECORD_SCHEMA, "stage": STAGE, "target_sha256": target_sha256, "seed": int(seed), "parameters": asdict(p), "intact": intact, "binding_write_cut": cut}
    record["assessment"] = assess_record(record)
    record["record_sha256"] = _record_sha(record)
    return record


SOURCE_IDENTITY_PATHS = (
    "src/se/runtime/sim.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/subject_vm/prediction.py",
    "src/se/experiments/subject_vm_prediction_ordinary_experience_poe0.py",
    "src/se/experiments/subject_vm_prediction_ordinary_world_wiring_pow0.py",
    "src/se/experiments/subject_vm_context_conditioned_joint_opportunity_sg18.py",
    "src/se/experiments/subject_vm_multiopportunity_value_system_sg15.py",
    "tests/test_subject_vm_prediction_ordinary_experience.py",
    "studies/d1z_subject_vm_prediction_ordinary_experience_poe0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_ordinary_experience_poe0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_ordinary_experience_poe0_v1/owner_audit.json",
    "studies/d1z_subject_vm_prediction_ordinary_experience_poe0_v1/LOCAL_RUN_COMMANDS.md",
    "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json",
    "docs/迭代/v0.193_PRED_OE0_普通连续经验预测学习.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA, "stage": STAGE, "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS), "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": asdict(p),
        "protocol": {
            "world": "ordinary continuous Simulation using reduced SG-18-style periodic acquisition/fertility opportunity schedule; no Action mask/logit override",
            "policy": "ordinary ParametricPolicy with all canonical Actions retained as real competition subject only to production feasibility",
            "prediction": "PRED-OW0 final-Action production commitment + ordinary ObjectiveEvent settlement + existing Action-conditioned binding edge learning",
            "targets": "HARVEST resource0 acquisition, SHARE resource0 debit, REPRODUCE ordinary resolution energy cost",
            "paired_cut": "only action_binding_write_enabled=false; prediction is not consumed by policy in either arm",
            "projection": "post-training read-only candidate projection on surviving founders with an all-canonical diagnostic mask; projection never controls world Action",
        },
        "support_conditions": [
            "Ordinary run samples all eight Actions and all 32 founders survive the exposure horizon.",
            "Each preregistered target has at least 32 founder rows with a nonzero realized target fact; otherwise classify INCONCLUSIVE_EFFECTIVE_EXPOSURE.",
            "After burn-in, intact MSE is strictly lower than paired write-cut for each preregistered target.",
            "Intact read-only learned surface has HARVEST resource0 > 0, SHARE resource0 < 0, and REPRODUCE energy-cost > 0; write-cut is exact zero.",
            "Paired Action stream, realized Objective-Fact stream, per-tick ordinary world state and final ordinary world state are exact-identical.",
            "Independent raw-only assessor reproduces all gates in 4/4 fresh seeds.",
        ],
        "stop_conditions": [
            "Stop rather than retune if effective target exposure is insufficient on frozen fresh seeds.",
            "Stop if a new selector, reward/value/Q owner, Action mask, planner, topology owner, or policy-facing prediction consumer is required.",
            "Stop if prediction learning changes same-seed ordinary Actions, facts, or world trajectory in this isolation assay.",
            "Do not infer delayed multi-step value, general all-Action value semantics, whole-policy optimization, planning, or TOPO-T0 from a positive result.",
        ],
        "claim_boundary": "bounded repeated ordinary production experience can train the already-existing Action-conditioned predictor on preregistered ordinary consequence coordinates without affecting policy/world; not general value or delayed consequence propagation",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload(); payload["source_identity"] = [{"path": path, "sha256": _sha256_file(project / path)} for path in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"] = _canonical_sha256(payload); _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8")); canonical = str(doc.get("canonical_sha256", "")); body = {k:v for k,v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical: raise ValueError("PRED-OE0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value: raise ValueError(f"PRED-OE0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS): raise ValueError("PRED-OE0 source identity path set changed")
    for item in identities:
        if _sha256_file(project / item["path"]) != item["sha256"]: raise ValueError(f"PRED-OE0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target); records=[]
    for seed in DEVELOPMENT_SEEDS:
        record=json.loads((raw_root/f"seed_{seed}.json").read_text(encoding="utf-8")); digest=record.pop("record_sha256")
        if _record_sha(record)!=digest: raise ValueError(f"PRED-OE0 record SHA mismatch seed {seed}")
        record["record_sha256"]=digest
        if record["target_sha256"]!=verification["target_sha256"]: raise ValueError("PRED-OE0 target identity mismatch")
        records.append(record)
    report={
        "schema":REPORT_SCHEMA,"stage":STAGE,"target_sha256":verification["target_sha256"],"source_count":len(records),
        "supported_source_count":sum(bool(r["assessment"]["supported"]) for r in records),
        "all_supported":all(bool(r["assessment"]["supported"]) for r in records),
        "statuses":{str(r["seed"]):r["assessment"]["status"] for r in records},
        "late_mse_ratio_intact_over_cut":{str(r["seed"]):r["assessment"]["late_mse_ratio_intact_over_cut"] for r in records},
        "projection_means":{str(r["seed"]):r["intact"]["projection_means"] for r in records},
        "target_nonzero_founder_rows":{str(r["seed"]):r["intact"]["target_nonzero_founder_rows"] for r in records},
        "record_sha256":{str(r["seed"]):r["record_sha256"] for r in records},
        "claim_boundary":target_payload()["claim_boundary"],
    }
    _write_json(output,report); return report

__all__=["STAGE","DEVELOPMENT_SEEDS","DIAGNOSTIC_SEED_FAMILY","Parameters","TARGETS","run_record","assess_record","target_payload","write_target","verify_target","assemble"]
