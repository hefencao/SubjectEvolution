"""SG-54 SG-14-owned resource0 value integration into the original physical chain.

SG-53 reached the original SG-38/44 physical attribution owner with four
result-blind donors whose hereditary modulation gate at the pre-existing
``resolution_resource_delta.0`` coordinate was exactly zero.  That is a
value-carrier-null integration boundary, not a ThoughtEvent-attribution
negative.

SG-54 reuses the already-qualified SG-14 value-selection owner, whose frozen
multi-fact formal includes this exact resource0 Objective-Fact.  Fresh SG-14
neutral-founder selection sources are run unchanged.  Final living donors are
sampled by a deterministic hash of identity only; gate sign/magnitude,
fitness, useful-score, and physical outcomes are unavailable to the selector.
Zero-valued sampled donors are retained.

Only each sampled donor's hereditary resource0 modulation scalar is copied
verbatim into the already-fixed SG-38 VALUE_NODE in a fresh physical
simulation.  No lifetime learned state is transferred.  Development is
observer-only and has no positive success threshold.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..runtime.sim import Simulation
from . import subject_vm_multifact_value_readout_selection_sg14 as sg14
from . import subject_vm_original_thought_attribution_sg38 as sg38
from . import subject_vm_original_attribution_distributed_boundary_sg44 as sg44
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-54"
TARGET_SCHEMA = "se-sg54-sg14-resource0-physical-integration-target-v1"
SELECTION_RECORD_SCHEMA = "se-sg54-sg14-resource0-selection-panel-record-v1"
PHYSICAL_RECORD_SCHEMA = "se-sg54-sg14-resource0-physical-record-v1"
REPORT_SCHEMA = "se-sg54-sg14-resource0-physical-integration-development-report-v1"
EXECUTION_SCHEMA = "se-sg54-sg14-resource0-physical-integration-execution-v1"
PARENT_AUTHORITY = "fc2b0f7d1dd0576461c4ec6ed5e96e5f039bd9a7"

SELECTION_SEEDS = (54001, 54002)
PHYSICAL_SEED_MAP = {54001: 54101, 54002: 54102}
DONOR_PANEL_SIZE = 8
PHYSICAL_WORLDS = sg38.WORLDS
PHYSICAL_RECODINGS = sg38.RECODINGS
EVOLVED_ARMS = (
    "evolved-intact",
    "evolved-causal-recall-cut",
    "evolved-noncausal-recall-cut",
    "evolved-plasticity-write-cut",
)
CONTROL_ARMS = ("zero-value", "controlled-intact")
UNDERLYING_ARM = {
    "evolved-intact": "intact",
    "evolved-causal-recall-cut": "causal-recall-cut",
    "evolved-noncausal-recall-cut": "noncausal-recall-cut",
    "evolved-plasticity-write-cut": "plasticity-write-cut",
    "zero-value": "zero-value",
    "controlled-intact": "intact",
}
DONOR_COORDINATE = "resolution_resource_delta.0"
DONOR_NODE = int(sg14.RESOURCE0_NODE)
DONOR_FEEDBACK_PORT = int(sg14.RESOURCE0_PORT)
EPS = sg14.EPS


@dataclass(frozen=True)
class Parameters:
    selection_seeds: tuple[int, ...] = SELECTION_SEEDS
    donor_panel_size: int = DONOR_PANEL_SIZE
    physical_worlds: tuple[str, ...] = PHYSICAL_WORLDS
    physical_recodings: tuple[str, ...] = PHYSICAL_RECODINGS
    evolved_arms: tuple[str, ...] = EVOLVED_ARMS
    control_arms: tuple[str, ...] = CONTROL_ARMS
    donor_coordinate: str = DONOR_COORDINATE

    def validate(self) -> None:
        if self.selection_seeds != SELECTION_SEEDS or self.donor_panel_size != DONOR_PANEL_SIZE:
            raise ValueError("SG-54 frozen selection/donor panel changed")
        if self.physical_worlds != PHYSICAL_WORLDS or self.physical_recodings != PHYSICAL_RECODINGS:
            raise ValueError("SG-54 original physical panel changed")
        if self.evolved_arms != EVOLVED_ARMS or self.control_arms != CONTROL_ARMS:
            raise ValueError("SG-54 intervention controls changed")
        if self.donor_coordinate != DONOR_COORDINATE:
            raise ValueError("SG-54 fixed physical value coordinate changed")
        if set(self.selection_seeds) & set(sg14.DEVELOPMENT_SEEDS):
            raise ValueError("SG-54 selection seeds overlap SG-14 development")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _identity_hash(seed: int, entity_id: int) -> str:
    return hashlib.sha256(f"SG54-DONOR|{int(seed)}|{int(entity_id)}".encode("ascii")).hexdigest()


def _identity_hash_panel(rows: np.ndarray, *, entity_ids: np.ndarray, seed: int, panel_size: int = DONOR_PANEL_SIZE) -> list[int]:
    """Select final living rows using identity only.

    The function intentionally has no gate, fitness, lineage performance, or
    observer-result argument.  It is suitable for direct unit auditing.
    """
    rows = np.asarray(rows, dtype=np.int32)
    if rows.size < int(panel_size):
        raise RuntimeError(f"SG-54 needs at least {panel_size} final living entities, got {rows.size}")
    ranked = sorted(
        (str(_identity_hash(int(seed), int(entity_ids[int(row)]))), int(entity_ids[int(row)]), int(row))
        for row in rows.tolist()
    )
    return [row for _, _, row in ranked[: int(panel_size)]]


def route_audit() -> dict[str, Any]:
    return {
        "schema": "se-sg54-sg14-resource0-physical-integration-route-audit-v1",
        "status": "ROUTE-FROZEN-SG14-ALIGNED-RESOURCE0-DIRECT-INTEGRATION",
        "main_experiment": "original layered ThoughtEvent physical attribution",
        "sg52_hidden_proxy_extended": False,
        "selection_owner": "SG-14 frozen neutral-founder multi-fact graph-owned value readout selection",
        "selection_parameters_changed": False,
        "selection_sources_fresh": True,
        "donor_rule": "sha256(SG54-DONOR|selection_seed|final_alive_entity_id), first 8",
        "donor_rule_reads_gate": False,
        "donor_rule_reads_gate_sign_or_magnitude": False,
        "donor_rule_reads_fitness": False,
        "donor_rule_reads_useful_score": False,
        "donor_rule_reads_lineage_performance": False,
        "donor_rule_reads_physical_outcome": False,
        "zero_gate_donor_replaced": False,
        "donor_coordinate": DONOR_COORDINATE,
        "donor_coordinate_preexisting_in_sg14_formal": True,
        "donor_coordinate_preexisting_in_sg38_physical_owner": True,
        "other_nonzero_coordinate_remapping_forbidden": True,
        "transferred_state": "one hereditary resource0 node_modulation_gate scalar only",
        "acquired_lifetime_state_transferred": False,
        "controlled_value_role": "fixture-health-control-only",
        "zero_value_control_shared_per_source_world_recoding": True,
        "development_success_threshold": None,
        "formal_evidence": False,
        "claim_boundary": (
            "Development tests whether an unbiased sample of final living value structures produced by the already-qualified "
            "SG-14 owner can carry the pre-existing resource0 hereditary interpretation into the original SG-38/44 physical "
            "ThoughtEvent chain. No donor is selected or replaced using gate sign, fitness, or physical outcome."
        ),
    }


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_sg54.py",
        "src/se/experiments/subject_vm_multifact_value_readout_selection_sg14.py",
        "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
        "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
        "studies/d1z_sg14_evolved_value_physical_attribution_integration_sg54_v1/run_development_resumable_processes.py",
        "studies/d1z_subject_vm_multifact_value_readout_selection_sg14_v1/final/sg14_resource0_observer_reanalysis.json",
        "studies/d1z_evolved_value_physical_attribution_integration_sg53_v1/final/sg53_diagnosis.json",
        "protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json",
        "studies/d1z_subject_vm_multifact_value_readout_selection_sg14_v1/final/sg14_study_report.json",
        "docs/迭代/v0.193_思维链分层归因主实验链路.md",
        "docs/迭代/v0.193_SG54_SG14价值读出接回物理归因.md",
    )


def _sg14_parameters(seed: int) -> sg14.Parameters:
    return sg14.Parameters(seeds=(int(seed),))


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    sg14_target_path = Path("protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json")
    if not sg14_target_path.is_file():
        raise FileNotFoundError(sg14_target_path)
    sg14_target = json.loads(sg14_target_path.read_text(encoding="utf-8"))
    if set(SELECTION_SEEDS) & set(int(v) for v in sg14_target["formal_seeds"]):
        raise ValueError("SG-54 selection seeds overlap SG-14 frozen formal")
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "parameters": json.loads(json.dumps(asdict(p))),
        "sg14_selection_parameters": dict(sg14_target["parameters"]),
        "physical_seed_map": [{"selection_seed": seed, "physical_seed": PHYSICAL_SEED_MAP[seed]} for seed in SELECTION_SEEDS],
        "expected_selection_records": len(SELECTION_SEEDS),
        "expected_donors": len(SELECTION_SEEDS) * DONOR_PANEL_SIZE,
        "expected_donor_physical_records": len(SELECTION_SEEDS) * DONOR_PANEL_SIZE * len(PHYSICAL_WORLDS) * len(PHYSICAL_RECODINGS) * len(EVOLVED_ARMS),
        "expected_control_physical_records": len(SELECTION_SEEDS) * len(PHYSICAL_WORLDS) * len(PHYSICAL_RECODINGS) * len(CONTROL_ARMS),
        "expected_physical_records": 272,
        "route_audit": route_audit(),
        "development_success_threshold": None,
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    core = target_payload()
    identity = []
    for rel in _source_paths():
        path = project / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        identity.append({"path": rel, "sha256": _sha256_file(path)})
    payload = {**core, "source_identity": identity}
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = payload.get("canonical_sha256")
    if _canonical_sha256({k: v for k, v in payload.items() if k != "canonical_sha256"}) != canonical:
        raise ValueError("SG-54 target canonical SHA mismatch")
    source_identity = payload.get("source_identity")
    core = {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}}
    if core != target_payload():
        raise ValueError("SG-54 target scientific payload mismatch")
    if not isinstance(source_identity, list) or not source_identity:
        raise ValueError("SG-54 target source identity missing")
    for row in source_identity:
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"SG-54 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": str(canonical), "source_count": len(source_identity)}


def run_selection_record(*, seed: int, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in SELECTION_SEEDS:
        raise ValueError("SG-54 selection seed outside frozen panel")
    p = _sg14_parameters(int(seed)); p.validate()
    base = load_config(sg14.BASE_CONFIG)
    cfg = sg14._configured_world(base, seed=int(seed), p=p, evolve_readout=True)
    sim = Simulation(cfg, runtime_dir, backend="cpu")
    sim.freeze_genotype = True
    initial = sg14._alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(p.initial_fertility)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    sg14._configure_graph(sim, initial, p, controlled_value=False)
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-54 selection requires SubjectVM storage")
    founder_vectors = [sg14._gate_vector(storage, int(row)) for row in initial.tolist()]
    resource0_supply: list[float] = []
    resource3_supply: list[float] = []
    distractor_supply: list[float] = []
    mutation_sites = {"resource0": 0, "resource3": 0, "distractor": 0, "other": 0}
    resource_budget_exact = True
    action_hasher = hashlib.sha256()

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        resource_budget_exact &= bool(sg14._fixed_global_resource_budget(sim, p))
        before = {
            int(sim.entities.entity_id[row]): sg14._gate_vector(storage, int(row))
            for row in sg14._alive_rows(sim).tolist()
        }
        sim.step()
        intents = sim.last_intents
        if intents is not None:
            actors = np.asarray(intents.carrier_index, dtype=np.int32)
            actions = np.asarray(intents.action, dtype=np.int16)
            actor_ids = np.asarray(sim.entities.entity_id[actors], dtype=np.uint64)
            action_hasher.update(actor_ids.tobytes()); action_hasher.update(actions.tobytes())
        row_by_id = sg14._row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(), strict=True,
        ):
            parent_vector = before[int(parent_id)]
            row = row_by_id.get(int(child_id))
            if row is None:
                raise RuntimeError("SG-54 newborn missing after ordinary birth commit")
            child_vector = sg14._gate_vector(storage, row)
            if all(abs(v) <= EPS for v in parent_vector):
                diffs = np.asarray(child_vector, dtype=np.float64) - np.asarray(parent_vector, dtype=np.float64)
                changed = np.flatnonzero(np.abs(diffs) > EPS)
                if changed.size == 1:
                    idx = int(changed[0]); value = float(child_vector[idx])
                    if idx == 0:
                        mutation_sites["resource0"] += 1; resource0_supply.append(value)
                    elif idx == 1:
                        mutation_sites["resource3"] += 1; resource3_supply.append(value)
                    else:
                        mutation_sites["distractor"] += 1; distractor_supply.append(value)
                elif changed.size:
                    mutation_sites["other"] += 1

    alive = sg14._alive_rows(sim)
    selected_rows = _identity_hash_panel(alive, entity_ids=np.asarray(sim.entities.entity_id), seed=int(seed), panel_size=DONOR_PANEL_SIZE)
    population_vectors = [sg14._gate_vector(storage, int(row)) for row in alive.tolist()]
    panel = []
    for rank, row in enumerate(selected_rows):
        vector = sg14._gate_vector(storage, int(row))
        entity_id = int(sim.entities.entity_id[row])
        panel.append({
            "donor_rank": int(rank),
            "identity_hash": _identity_hash(int(seed), entity_id),
            "entity_id": entity_id,
            "lineage_subject_id": int(sim.entities.lineage_subject_id[row]),
            "generation": int(sim.entities.generation[row]),
            "resource0_hereditary_modulation_gate": float(vector[0]),
            "resource3_hereditary_modulation_gate": float(vector[1]),
            "distractor_hereditary_modulation_gate": float(vector[2]),
            "hereditary_readout_vector_sha256": hashlib.sha256(np.asarray(vector, dtype=np.float32).tobytes()).hexdigest(),
        })
    hard = {
        "founder_readout_exact_neutral": all(all(abs(v) <= EPS for v in vector) for vector in founder_vectors),
        "resource_budget_exact_every_tick": bool(resource_budget_exact),
        "final_alive_supports_frozen_donor_panel": int(alive.size) >= DONOR_PANEL_SIZE,
        "ordinary_resource0_birth_mutation_supply_exercised": int(mutation_sites["resource0"]) > 0,
    }
    return {
        "schema": SELECTION_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-SELECTION-PANEL-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(seed),
        "physical_seed": int(PHYSICAL_SEED_MAP[int(seed)]),
        "route_audit": route_audit(),
        "sg14_parameters": json.loads(json.dumps(asdict(p))),
        "hard_mechanism_gate": hard,
        "final_alive": int(alive.size),
        "total_births": int(sim.total_births),
        "total_deaths": int(sim.total_deaths),
        "neutral_parent_resource0_mutation_supply": sg14._distribution(resource0_supply),
        "neutral_parent_resource3_mutation_supply": sg14._distribution(resource3_supply),
        "neutral_parent_distractor_mutation_supply": sg14._distribution(distractor_supply),
        "neutral_parent_mutation_site_counts": mutation_sites,
        "final_population_resource0_readout": sg14._distribution([v[0] for v in population_vectors]),
        "donor_panel": panel,
        "donor_panel_size": len(panel),
        "donor_panel_resource0_readout": sg14._distribution([row["resource0_hereditary_modulation_gate"] for row in panel]),
        "action_trajectory_fingerprint": action_hasher.hexdigest(),
        "formal_evidence": False,
    }


def _physical_base(*, physical_seed: int, world: str, recoding: str, integration_arm: str, donor_gate: float | None, runtime_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    underlying = UNDERLYING_ARM[integration_arm]
    original_configure = sg38._configure_graph
    injection: dict[str, Any] = {}

    def configure_wrapper(sim: Any, *, responder: int, arm: str, p: Any) -> None:
        original_configure(sim, responder=responder, arm=arm, p=p)
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("SG-54 physical integration requires SubjectVM storage")
        if integration_arm.startswith("evolved-"):
            assert donor_gate is not None
            storage.node_modulation_gate[responder, sg38.VALUE_NODE] = np.float32(donor_gate)
        actual = float(storage.node_modulation_gate[responder, sg38.VALUE_NODE])
        expected = donor_gate if integration_arm.startswith("evolved-") else (0.0 if integration_arm == "zero-value" else 1.0)
        injection.update({
            "integration_arm": integration_arm,
            "underlying_sg38_arm": arm,
            "donor_coordinate": DONOR_COORDINATE,
            "donor_gate": None if donor_gate is None else float(donor_gate),
            "installed_modulation_gate": actual,
            "mapping_exact": bool(np.float32(actual) == np.float32(expected)),
            "feedback_port": int(storage.node_feedback_port[responder, sg38.VALUE_NODE]),
            "feedback_port_matches_sg14_resource0": int(storage.node_feedback_port[responder, sg38.VALUE_NODE]) == DONOR_FEEDBACK_PORT,
            "feedback_port_matches_fixed_physical_loss": int(storage.node_feedback_port[responder, sg38.VALUE_NODE]) == int(sg38.CONTROLLED_LOSS_FEEDBACK_PORT),
            "fresh_acquired_node_l1": float(np.sum(np.abs(storage.node_learned_bias_delta[responder]), dtype=np.float64)),
            "fresh_acquired_edge_l1": float(np.sum(np.abs(storage.edge_learned_forward_gate_delta[responder]), dtype=np.float64)),
            "donor_gate_selected_by_sign": False,
            "donor_gate_selected_by_fitness": False,
        })
        storage.validate_internal()

    sg38._configure_graph = configure_wrapper
    try:
        raw = sg38._run_record(
            seed=int(physical_seed), world=world, recoding=recoding, arm=underlying,
            runtime_dir=runtime_dir, p=sg38.Parameters(seeds=(int(physical_seed),)),
        )
    finally:
        sg38._configure_graph = original_configure
    return raw, injection


def run_donor_physical_record(*, selection_record: dict[str, Any], donor_rank: int, world: str, recoding: str, integration_arm: str, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if integration_arm not in EVOLVED_ARMS:
        raise ValueError("SG-54 donor physical arm outside frozen evolved controls")
    if selection_record.get("schema") != SELECTION_RECORD_SCHEMA or selection_record.get("target_sha256") != target.get("canonical_sha256"):
        raise ValueError("SG-54 selection record identity mismatch")
    panel = selection_record["donor_panel"]
    if not 0 <= int(donor_rank) < len(panel):
        raise ValueError("SG-54 donor rank outside frozen panel")
    donor = panel[int(donor_rank)]
    physical_seed = int(selection_record["physical_seed"])
    donor_gate = float(donor["resource0_hereditary_modulation_gate"])
    raw, injection = _physical_base(physical_seed=physical_seed, world=world, recoding=recoding, integration_arm=integration_arm, donor_gate=donor_gate, runtime_dir=runtime_dir)
    return {
        "schema": PHYSICAL_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-DONOR-PHYSICAL-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(selection_record["selection_seed"]),
        "physical_seed": physical_seed,
        "record_role": "donor",
        "donor_rank": int(donor_rank),
        "donor_identity": donor,
        "world": world,
        "recoding": recoding,
        "integration_arm": integration_arm,
        "injection_audit": injection,
        "sg38_record": raw,
        "formal_evidence": False,
    }


def run_control_physical_record(*, selection_seed: int, world: str, recoding: str, integration_arm: str, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if int(selection_seed) not in SELECTION_SEEDS or integration_arm not in CONTROL_ARMS:
        raise ValueError("SG-54 control record outside frozen panel")
    physical_seed = int(PHYSICAL_SEED_MAP[int(selection_seed)])
    raw, injection = _physical_base(physical_seed=physical_seed, world=world, recoding=recoding, integration_arm=integration_arm, donor_gate=None, runtime_dir=runtime_dir)
    return {
        "schema": PHYSICAL_RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-SHARED-CONTROL-PHYSICAL-RECORD",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(selection_seed),
        "physical_seed": physical_seed,
        "record_role": "control",
        "donor_rank": None,
        "donor_identity": None,
        "world": world,
        "recoding": recoding,
        "integration_arm": integration_arm,
        "injection_audit": injection,
        "sg38_record": raw,
        "formal_evidence": False,
    }


def _selection_path(record_dir: Path, seed: int) -> Path:
    return record_dir / f"{seed}.json"


def _donor_key(seed: int, donor_rank: int, world: str, recoding: str, arm: str) -> str:
    return f"{seed}__d{donor_rank:02d}__{world}__{recoding}__{arm}"


def _control_key(seed: int, world: str, recoding: str, arm: str) -> str:
    return f"{seed}__control__{world}__{recoding}__{arm}"


def assemble_development(*, selection_dir: Path, physical_dir: Path, output_root: Path, target: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    criteria = sg44.FormalCriteria(); criteria.validate()
    selections: dict[int, dict[str, Any]] = {}
    for seed in SELECTION_SEEDS:
        path = _selection_path(selection_dir, seed)
        if not path.is_file(): raise FileNotFoundError(path)
        row = json.loads(path.read_text(encoding="utf-8"))
        if row.get("schema") != SELECTION_RECORD_SCHEMA or row.get("target_sha256") != target.get("canonical_sha256"):
            raise ValueError("SG-54 selection record identity mismatch")
        selections[seed] = row

    source_rows = []
    physical_count = 0
    for seed, selection in selections.items():
        controls_by_combo: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
        controlled_health = []
        for recoding in PHYSICAL_RECODINGS:
            controlled_pair = {}
            for world in PHYSICAL_WORLDS:
                controls = {}
                for arm in CONTROL_ARMS:
                    path = physical_dir / f"{_control_key(seed, world, recoding, arm)}.json"
                    if not path.is_file(): raise FileNotFoundError(path)
                    row = json.loads(path.read_text(encoding="utf-8")); physical_count += 1
                    if row.get("schema") != PHYSICAL_RECORD_SCHEMA or row.get("target_sha256") != target.get("canonical_sha256"):
                        raise ValueError(f"SG-54 control record identity mismatch: {path.name}")
                    controls[arm] = row
                controls_by_combo[(world, recoding)] = controls
                controlled_pair[world] = controls["controlled-intact"]["sg38_record"]
            cm = sg44._record_pair_metrics(controlled_pair["exposure-causal"], controlled_pair["defense-causal"])
            controlled_health.append({
                "recoding": recoding,
                "distributed_reweight_direction": bool(cm["edge_reweight_exposure_to_defense"] > 0 and cm["physical_reweight_exposure_to_defense"] > 0),
                "metrics": cm,
            })

        donor_rows = []
        for donor in selection["donor_panel"]:
            rank = int(donor["donor_rank"])
            by_recoding = {}
            for recoding in PHYSICAL_RECODINGS:
                by_world = {}
                for world in PHYSICAL_WORLDS:
                    arms = {}
                    for arm in EVOLVED_ARMS:
                        path = physical_dir / f"{_donor_key(seed, rank, world, recoding, arm)}.json"
                        if not path.is_file(): raise FileNotFoundError(path)
                        row = json.loads(path.read_text(encoding="utf-8")); physical_count += 1
                        if row.get("schema") != PHYSICAL_RECORD_SCHEMA or row.get("target_sha256") != target.get("canonical_sha256"):
                            raise ValueError(f"SG-54 donor physical record identity mismatch: {path.name}")
                        arms[arm] = row
                    by_world[world] = arms
                exposure = by_world["exposure-causal"]["evolved-intact"]["sg38_record"]
                defense = by_world["defense-causal"]["evolved-intact"]["sg38_record"]
                metrics = sg44._record_pair_metrics(exposure, defense)
                combo_controls = {}
                for world in PHYSICAL_WORLDS:
                    primary = by_world[world]["evolved-intact"]["sg38_record"]
                    controls = {
                        "causal-recall-cut": by_world[world]["evolved-causal-recall-cut"]["sg38_record"],
                        "noncausal-recall-cut": by_world[world]["evolved-noncausal-recall-cut"]["sg38_record"],
                        "plasticity-write-cut": by_world[world]["evolved-plasticity-write-cut"]["sg38_record"],
                        "zero-value": controls_by_combo[(world, recoding)]["zero-value"]["sg38_record"],
                    }
                    combo_controls[world] = sg44._raw_combo_controls(primary, controls, criteria)
                by_recoding[recoding] = {
                    "metrics": metrics,
                    "distributed_reweight_direction": bool(metrics["edge_reweight_exposure_to_defense"] > 0 and metrics["physical_reweight_exposure_to_defense"] > 0),
                    "controls": combo_controls,
                }
            donor_rows.append({"donor": donor, "physical_recodings": by_recoding})
        source_rows.append({
            "selection_seed": seed,
            "physical_seed": int(selection["physical_seed"]),
            "selection_mechanism_healthy": bool(all(selection["hard_mechanism_gate"].values())),
            "selection_resource0_population": selection["final_population_resource0_readout"],
            "donor_panel_resource0": selection["donor_panel_resource0_readout"],
            "donors": donor_rows,
            "controlled_fixture": controlled_health,
        })

    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-COMPLETE-SG14-ALIGNED-RESOURCE0-PHYSICAL-INTEGRATION",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_record_count": len(selections),
        "physical_record_count": physical_count,
        "donor_count": len(SELECTION_SEEDS) * DONOR_PANEL_SIZE,
        "sources": source_rows,
        "route_audit": route_audit(),
        "formal_evidence": False,
        "claim_boundary": route_audit()["claim_boundary"],
    }
    execution = {
        "schema": EXECUTION_SCHEMA,
        "status": "COMPLETE",
        "target_sha256": str(target["canonical_sha256"]),
        "selection_records": len(selections),
        "expected_selection_records": int(target["expected_selection_records"]),
        "physical_records": physical_count,
        "expected_physical_records": int(target["expected_physical_records"]),
    }
    output_root.mkdir(parents=True, exist_ok=True)
    _write_json(output_root / "development_report.json", report); _write_json(output_root / "execution.json", execution)
    return report, execution


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__); sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("write-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("verify-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True)
    p = sub.add_parser("selection-record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--seed", type=int, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("donor-physical-record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--selection-record", type=Path, required=True); p.add_argument("--donor-rank", type=int, required=True); p.add_argument("--world", choices=PHYSICAL_WORLDS, required=True); p.add_argument("--recoding", choices=PHYSICAL_RECODINGS, required=True); p.add_argument("--arm", choices=EVOLVED_ARMS, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("control-physical-record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--selection-seed", type=int, required=True); p.add_argument("--world", choices=PHYSICAL_WORLDS, required=True); p.add_argument("--recoding", choices=PHYSICAL_RECODINGS, required=True); p.add_argument("--arm", choices=CONTROL_ARMS, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("assemble-development"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--selection-dir", type=Path, required=True); p.add_argument("--physical-dir", type=Path, required=True); p.add_argument("--output-root", type=Path, required=True)
    args = ap.parse_args()
    if args.command == "write-target":
        result = write_target(project=args.project.resolve(), output=args.output); print(json.dumps({"target_sha256": result["canonical_sha256"]})); return
    target = json.loads(args.target.read_text(encoding="utf-8")); verify_target(project=args.project.resolve(), target=args.target)
    if args.command == "verify-target": print(json.dumps(verify_target(project=args.project.resolve(), target=args.target), indent=2)); return
    if args.command == "selection-record": _write_json(args.output, run_selection_record(seed=args.seed, runtime_dir=args.runtime_dir, target=target)); return
    if args.command == "donor-physical-record":
        selection = json.loads(args.selection_record.read_text(encoding="utf-8")); _write_json(args.output, run_donor_physical_record(selection_record=selection, donor_rank=args.donor_rank, world=args.world, recoding=args.recoding, integration_arm=args.arm, runtime_dir=args.runtime_dir, target=target)); return
    if args.command == "control-physical-record": _write_json(args.output, run_control_physical_record(selection_seed=args.selection_seed, world=args.world, recoding=args.recoding, integration_arm=args.arm, runtime_dir=args.runtime_dir, target=target)); return
    report, execution = assemble_development(selection_dir=args.selection_dir, physical_dir=args.physical_dir, output_root=args.output_root, target=target); print(json.dumps({"report": report, "execution": execution}, ensure_ascii=False, indent=2))


if __name__ == "__main__": main()
