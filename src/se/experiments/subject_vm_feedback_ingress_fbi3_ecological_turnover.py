"""FB-I3 ecological turnover/source-health qualification for Subject VM feedback ingress.

The study deliberately stops short of a feedback-selection claim.  It reuses the
D1-N ecological turnover substrate while stripping legacy optional action routers,
installs a study-only symmetric eight-Action readout scaffold with *zero* founder
feedback paths, and allows only the already-qualified FB-I2 feedback port/gate
mutation to generate feedback-to-Action mappings during ordinary births.

Two matched branches share one source checkpoint per seed:

* ``accounting-only``: feedback ingress evolution enabled, physical settlement off;
* ``physical-cost``: identical evolution with the frozen FB-I2 active-path cost.

Qualification requires sustained real birth/death turnover under the frozen D1-N
source-health contract plus actual feedback mutation/exposure.  No behavior,
fitness, reinforcement-learning, or general graph-topology claim is authorized.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import json
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..analysis.source_health import contract_sha256, evaluate, evaluate_hard_stop, load_contract
from ..cfg import load_config
from ..checkpointing import config_sha256
from ..runtime.sim import Simulation
from ..subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMFeedbackIngressPhysicalCostConfig,
    SubjectVMRegionConfig,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import _merge_turnover_subject_vm, _state_sha

STUDY_SCHEMA = "se-subject-vm-feedback-ingress-fbi3-ecological-turnover-study-v1"
RECORD_SCHEMA = "se-subject-vm-feedback-ingress-fbi3-ecological-turnover-seed-record-v1"
SCAFFOLD_SCHEMA = "role-free-balanced-action-readout-feedback-scaffold-v1"
SEEDS = (13801, 13802, 13803)
ARMS = ("accounting-only", "physical-cost")
SAFE_ENERGY_PER_COST_UNIT = 0.0000078125
D1N_CONTRACT_SHA256 = "963414588390b50bb52ee5b776387c133fac74aafce142c23d995d2773f3e23c"


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    checkpoints: tuple[int, ...] = (120, 240, 360, 480)
    initial_population: int = 128
    scaffold_nodes: int = 8
    max_ingress_paths: int = 4
    mutation_probability: float = 0.55
    field_mutation_probability: float = 0.50
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    active_path_cost_units: int = 2
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("FB-I3 frozen seed panel changed")
        if (self.source_ticks, self.branch_ticks, self.checkpoints) != (1, 480, (120, 240, 360, 480)):
            raise ValueError("FB-I3 source/branch/checkpoint contract changed")
        if self.initial_population != 128 or self.scaffold_nodes != 8:
            raise ValueError("FB-I3 population/scaffold contract changed")
        if self.max_ingress_paths != 4:
            raise ValueError("FB-I3 feedback path bound changed")
        if (self.mutation_probability, self.field_mutation_probability) != (0.55, 0.50):
            raise ValueError("FB-I3 mutation probabilities changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("FB-I3 gate mutation bounds changed")
        if self.active_path_cost_units != 2 or self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("FB-I3 physical cost contract changed")


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    capacities = (8, 1, 1, 1)
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=capacity, edge_capacity=1, update_period=1)
        for name, capacity in zip(SUBJECT_VM_REGION_NAMES, capacities, strict=True)
    )


def _subject_vm_config(p: Parameters, *, evolution: bool, physical: bool) -> SubjectVMConfig:
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=p.max_ingress_paths,
            evolution=(
                SubjectVMFeedbackIngressEvolutionConfig(
                    schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
                    enabled=True,
                    mutation_probability=p.mutation_probability,
                    port_mutation_probability=p.field_mutation_probability,
                    gate_mutation_probability=p.field_mutation_probability,
                    gate_mutation_std=p.gate_mutation_std,
                    gate_min=p.gate_min,
                    gate_max=p.gate_max,
                )
                if evolution
                else SubjectVMFeedbackIngressEvolutionConfig()
            ),
            physical_cost=(
                SubjectVMFeedbackIngressPhysicalCostConfig(
                    schema=SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
                    enabled=True,
                    active_path_cost_units=p.active_path_cost_units,
                    energy_per_cost_unit=p.energy_per_cost_unit,
                )
                if physical
                else SubjectVMFeedbackIngressPhysicalCostConfig()
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _base_config(turnover_config: Path, subject_base_config: Path, merged_path: Path, p: Parameters) -> Any:
    _merge_turnover_subject_vm(turnover_config, subject_base_config, merged_path)
    base = load_config(merged_path)
    if int(base.world.initial_entities) != p.initial_population:
        raise ValueError("FB-I3 requires the frozen 128-founder turnover substrate")
    return replace(base, subject_vm=_subject_vm_config(p, evolution=False, physical=False))


def _apply_branch_config(sim: Simulation, *, physical: bool, p: Parameters) -> None:
    svm = _subject_vm_config(p, evolution=True, physical=physical)
    sim.cfg = replace(sim.cfg, subject_vm=svm)
    sim.entities.cfg = sim.cfg
    sim.subject_vm.cfg = svm
    if sim.subject_vm.storage is not None:
        sim.subject_vm.storage.cfg = svm
    if sim.subject_vm.trace_storage is not None:
        sim.subject_vm.trace_storage.cfg = svm
    if sim.subject_vm.thought_event_arena is not None:
        sim.subject_vm.thought_event_arena.cfg = svm


def prime_balanced_action_readout_scaffold(sim: Simulation, p: Parameters) -> dict[str, Any]:
    """Install a behavior-neutral, role-free Action readout substrate.

    Every founder receives eight identical linear nodes, one for each existing
    Action output port.  All input/feedback/edge/bias/state paths are disabled,
    so the scaffold contributes exactly zero until FB-I2 feedback mutation
    creates a path.  No world state, outcome, lineage performance, or role label
    participates in the bootstrap.
    """
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("FB-I3 requires Subject VM storage")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    storage.initialize_rows(rows, sim.entities.entity_id[rows], sim.entities.primary_subject_id[rows])
    storage.node_expressed[rows] = False
    storage.edge_expressed[rows] = False
    storage.node_input_port[rows] = np.int16(-1)
    storage.node_input_gate[rows] = np.float32(0.0)
    storage.node_output_port[rows] = np.int16(-1)
    storage.node_output_gate[rows] = np.float32(0.0)
    storage.node_feedback_port[rows] = np.int16(-1)
    storage.node_feedback_gate[rows] = np.float32(0.0)
    storage.node_bias[rows] = np.float32(0.0)
    storage.node_state[rows] = np.float32(0.0)
    for node in range(p.scaffold_nodes):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_output_port[rows, node] = np.int16(node)
        storage.node_output_gate[rows, node] = np.float32(1.0)
    storage.validate_internal()
    active_paths = np.sum(storage.node_expressed[rows] & (storage.node_feedback_port[rows] >= 0), axis=1)
    return {
        "schema": SCAFFOLD_SCHEMA,
        "rows": int(rows.size),
        "expressed_nodes_per_row": p.scaffold_nodes,
        "output_ports": list(range(p.scaffold_nodes)),
        "operators_identical": True,
        "output_gates_identical": True,
        "update_period_identical": True,
        "founder_feedback_paths_total": int(np.sum(active_paths, dtype=np.int64)),
        "world_state_used": False,
        "outcome_used": False,
        "lineage_performance_used": False,
        "semantic_action_role_used": False,
        "general_graph_topology_evolution_authorized": False,
    }


def _feedback_path_metrics(sim: Simulation) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("FB-I3 metrics require Subject VM storage")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if rows.size:
        counts = np.sum(storage.node_expressed[rows] & (storage.node_feedback_port[rows] >= 0), axis=1, dtype=np.int64)
        unique_structures = {
            (tuple(storage.node_feedback_port[row].astype(int).tolist()), tuple(np.round(storage.node_feedback_gate[row].astype(float), 7).tolist()))
            for row in rows.tolist()
        }
        valid_fraction = float(np.mean(storage.feedback_valid[rows]))
    else:
        counts = np.zeros(0, dtype=np.int64)
        unique_structures = set()
        valid_fraction = 0.0
    return {
        "active_feedback_paths_total": int(np.sum(counts, dtype=np.int64)),
        "active_feedback_paths_max_per_subject": int(np.max(counts)) if counts.size else 0,
        "subjects_with_active_feedback_path": int(np.count_nonzero(counts > 0)),
        "unique_feedback_structures_alive": int(len(unique_structures)),
        "feedback_carrier_valid_fraction": valid_fraction,
    }


def _demographic_metrics(sim: Simulation, *, start_births: int, initial_alive: int, elapsed_tick: int) -> dict[str, Any]:
    active = np.flatnonzero(sim.entities.alive)
    generation = sim.entities.generation[active].astype(np.float64)
    founders = int(np.count_nonzero(generation == 0.0)) if generation.size else 0
    descendants = int(active.size - founders)
    births = int(sim.total_births - start_births)
    return {
        "tick": int(elapsed_tick),
        "simulation_tick": int(sim.tick),
        "alive": int(active.size),
        "alive_fraction_to_initial": float(active.size / max(initial_alive, 1)),
        "births_total": births,
        "cumulative_births_per_initial": float(births / max(initial_alive, 1)),
        "living_descendants_per_initial": float(descendants / max(initial_alive, 1)),
        "mean_generation": float(np.mean(generation)) if generation.size else 0.0,
        "max_generation": int(np.max(generation)) if generation.size else 0,
        "founder_alive_fraction": float(founders / active.size) if active.size else 0.0,
        "descendant_alive_fraction": float(descendants / active.size) if active.size else 0.0,
    }


def _accounting_snapshot(sim: Simulation) -> dict[str, Any]:
    return asdict(sim.subject_vm.feedback_ingress_accounting)


def _accounting_delta(after: dict[str, Any], before: dict[str, Any]) -> dict[str, Any]:
    return {key: after[key] - before.get(key, 0) for key in after}


def _run_arm(checkpoint: Path, *, arm: str, output: Path, p: Parameters, health_contract_path: Path) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(checkpoint, output, backend="cpu", until_tick=p.source_ticks + p.branch_ticks)
    _apply_branch_config(sim, physical=arm == "physical-cost", p=p)
    contract = load_contract(health_contract_path)
    if contract_sha256(contract) != D1N_CONTRACT_SHA256:
        raise ValueError("FB-I3 D1-N source-health contract identity changed")
    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    accounting_start = _accounting_snapshot(sim)
    checkpoint_records: list[dict[str, Any]] = []
    previous_metrics: dict[str, Any] | None = None
    total_physical_units = 0
    total_physical_energy = 0.0
    max_active_paths = 0
    by_elapsed = {item.tick: item for item in contract.checkpoints}
    for _ in range(p.branch_ticks):
        stats = sim.step()
        total_physical_units += int(stats.subject_vm_feedback_physical_cost_units)
        total_physical_energy += float(stats.subject_vm_feedback_physical_energy)
        elapsed = int(sim.tick - p.source_ticks)
        paths = _feedback_path_metrics(sim)
        max_active_paths = max(max_active_paths, int(paths["active_feedback_paths_max_per_subject"]))
        if elapsed in p.checkpoints:
            metrics = _demographic_metrics(sim, start_births=start_births, initial_alive=initial_alive, elapsed_tick=elapsed)
            checkpoint = by_elapsed[elapsed]
            assessment = evaluate(metrics, checkpoint, previous_metrics)
            hard = evaluate_hard_stop(metrics, checkpoint.hard_stop, previous_metrics)
            assessment["hard_stop"] = hard
            assessment["feedback"] = paths
            checkpoint_records.append(assessment)
            previous_metrics = metrics
    accounting = _accounting_delta(_accounting_snapshot(sim), accounting_start)
    final = checkpoint_records[-1]
    no_hard_stop = not any(bool(item["hard_stop"]["triggered"]) for item in checkpoint_records)
    final_ready = bool(final["ready"])
    mutation_exposed = all(int(accounting[key]) > 0 for key in ("mutated_births", "port_mutations", "gate_mutations"))
    active_exposed = bool(accounting["active_path_units"] > 0 and max_active_paths > 0)
    path_bound = bool(max_active_paths <= p.max_ingress_paths)
    physical_exact = True
    if arm == "physical-cost":
        physical_exact = bool(
            total_physical_units > 0
            and np.isclose(
                total_physical_energy,
                total_physical_units * p.energy_per_cost_unit,
                rtol=0.0,
                atol=1.0e-12,
            )
        )
    else:
        physical_exact = bool(total_physical_units == 0 and total_physical_energy == 0.0)
    qualified = bool(no_hard_stop and final_ready and mutation_exposed and active_exposed and path_bound and physical_exact)
    return {
        "arm": arm,
        "initial_alive": initial_alive,
        "checkpoint_records": checkpoint_records,
        "accounting_delta": accounting,
        "max_active_feedback_paths_per_subject_observed": max_active_paths,
        "physical_cost_units_total": int(total_physical_units),
        "physical_energy_total": float(total_physical_energy),
        "no_hard_stop": no_hard_stop,
        "final_health_ready": final_ready,
        "mutation_exposed": mutation_exposed,
        "active_feedback_path_exposed": active_exposed,
        "path_bound_respected": path_bound,
        "physical_cost_contract_exact": physical_exact,
        "qualified": qualified,
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
    }


def _prepare_source(base: Any, *, seed: int, output: Path, p: Parameters) -> dict[str, Any]:
    source_cfg = replace(base, run=replace(base.run, seed=int(seed), ticks=p.source_ticks + p.branch_ticks))
    source = Simulation(source_cfg, output / "source", backend="cpu")
    scaffold = prime_balanced_action_readout_scaffold(source, p)

    # A matched no-Subject-VM source proves the zero-path scaffold is behavior-neutral
    # for source preparation.  The control is not carried into the ecological arms.
    control_cfg = replace(source_cfg, subject_vm=SubjectVMConfig())
    control = Simulation(control_cfg, output / "source_neutrality_control", backend="cpu")
    source.step()
    control.step()
    neutrality = {
        "state_sha_equal": _state_sha(source) == _state_sha(control),
        "action_counts_equal": bool(np.array_equal(source.action_counts, control.action_counts)),
        "alive_equal": int(np.count_nonzero(source.entities.alive)) == int(np.count_nonzero(control.entities.alive)),
        "births_equal": int(source.total_births) == int(control.total_births),
        "deaths_equal": int(source.total_deaths) == int(control.total_deaths),
    }
    if not all(neutrality.values()):
        raise RuntimeError(f"FB-I3 zero-path scaffold changed source ecology: {neutrality}")
    storage = source.subject_vm.storage
    assert storage is not None
    rows = np.flatnonzero(source.entities.alive).astype(np.int32)
    if np.any(storage.node_feedback_port[rows] >= 0):
        raise RuntimeError("FB-I3 source checkpoint contains a founder feedback path")
    checkpoint = source.save_full_checkpoint(output / "shared_source.sechk")
    return {
        "seed": int(seed),
        "checkpoint": str(checkpoint),
        "checkpoint_sha256": _sha256_file(checkpoint),
        "shared_source_tick": int(source.tick),
        "shared_source_alive": int(np.count_nonzero(source.entities.alive)),
        "source_config_sha256": config_sha256(source.cfg),
        "scaffold": scaffold,
        "source_neutrality": neutrality,
    }


def _prepare_source_task(merged_path: str, seed: int, output: str, p: Parameters) -> dict[str, Any]:
    base = load_config(Path(merged_path))
    base = replace(base, subject_vm=_subject_vm_config(p, evolution=False, physical=False))
    return _prepare_source(base, seed=int(seed), output=Path(output), p=p)


def _run_arm_task(checkpoint: str, arm: str, output: str, p: Parameters, health_contract: str) -> dict[str, Any]:
    return _run_arm(
        Path(checkpoint),
        arm=arm,
        output=Path(output),
        p=p,
        health_contract_path=Path(health_contract),
    )


def run_study(
    turnover_config: str | Path,
    subject_base_config: str | Path,
    health_contract: str | Path,
    *,
    output_dir: str | Path,
    parameters: Parameters = Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    turnover = Path(turnover_config).expanduser().resolve()
    subject_base = Path(subject_base_config).expanduser().resolve()
    health_path = Path(health_contract).expanduser().resolve()
    contract = load_contract(health_path)
    if contract_sha256(contract) != D1N_CONTRACT_SHA256:
        raise ValueError("FB-I3 frozen D1-N source-health contract changed")
    merged_path = root / "merged_source_config.json"
    _base_config(turnover, subject_base, merged_path, parameters)

    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        source_futures = {
            int(seed): executor.submit(
                _prepare_source_task,
                str(merged_path),
                int(seed),
                str(root / f"seed_{seed}"),
                parameters,
            )
            for seed in parameters.seeds
        }
        sources = {seed: future.result() for seed, future in source_futures.items()}

    arm_futures: dict[tuple[int, str], Any] = {}
    with ProcessPoolExecutor(max_workers=len(parameters.seeds) * len(ARMS)) as executor:
        for seed in parameters.seeds:
            source = sources[int(seed)]
            seed_root = root / f"seed_{seed}"
            for arm in ARMS:
                arm_futures[(int(seed), arm)] = executor.submit(
                    _run_arm_task,
                    source["checkpoint"],
                    arm,
                    str(seed_root / arm),
                    parameters,
                    str(health_path),
                )
        arm_results = {key: future.result() for key, future in arm_futures.items()}

    records: list[dict[str, Any]] = []
    for seed in parameters.seeds:
        seed_root = root / f"seed_{seed}"
        source = sources[int(seed)]
        arms = {arm: arm_results[(int(seed), arm)] for arm in ARMS}
        record: dict[str, Any] = {
            "schema": RECORD_SCHEMA,
            "project_version": __version__,
            "seed": int(seed),
            "shared_checkpoint_sha256": source["checkpoint_sha256"],
            "shared_source_tick": source["shared_source_tick"],
            "shared_source_alive": source["shared_source_alive"],
            "source_config_sha256": source["source_config_sha256"],
            "scaffold": source["scaffold"],
            "source_neutrality": source["source_neutrality"],
            "arms": arms,
            "seed_qualified": bool(all(arm_record["qualified"] for arm_record in arms.values())),
        }
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(seed_root / "seed_record.json", record)
        records.append(record)

    qualified_seeds = sum(bool(record["seed_qualified"]) for record in records)
    report: dict[str, Any] = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover.as_posix(),
        "turnover_config_sha256": _sha256_file(turnover),
        "subject_base_config": subject_base.as_posix(),
        "subject_base_config_sha256": _sha256_file(subject_base),
        "source_health_contract": health_path.as_posix(),
        "source_health_contract_file_sha256": _sha256_file(health_path),
        "source_health_contract_canonical_sha256": contract_sha256(contract),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "seed_records": records,
        "qualified_seed_count": int(qualified_seeds),
        "qualified": bool(qualified_seeds == len(parameters.seeds)),
        "shared_source_checkpoint_per_seed": True,
        "parallelization": "source-per-seed-plus-seed-arm-processes-v1",
        "real_simulation_birth_death_turnover": True,
        "role_free_balanced_readout_scaffold": True,
        "founder_feedback_mapping_absent": True,
        "feedback_mutation_after_branch": True,
        "fitness_selection_claim_authorized": False,
        "reinforcement_learning_claim_authorized": False,
        "general_graph_topology_evolution_authorized": False,
        "next_boundary_if_qualified": "bounded fixed-scaffold intact-vs-correspondence-shuffle selection preregistration",
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def verify_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).expanduser().resolve()
    payload = json.loads(target_path.read_text(encoding="utf-8"))
    expected = Parameters()
    expected.validate()
    checks = {
        "schema": payload.get("schema") == "se-subject-vm-feedback-ingress-fbi3-ecological-turnover-target-v1",
        "status": payload.get("status") == "PREREGISTERED",
        "seeds": tuple(payload.get("seeds", ())) == expected.seeds,
        "arms": tuple(payload.get("arms", ())) == ARMS,
        "turnover_sha": _sha256_file(Path(payload["turnover_source_config"])) == payload.get("turnover_source_config_sha256"),
        "subject_base_sha": _sha256_file(Path(payload["subject_base_config"])) == payload.get("subject_base_config_sha256"),
        "health_file_sha": _sha256_file(Path(payload["source_health_contract"])) == payload.get("source_health_contract_file_sha256"),
        "health_canonical_sha": contract_sha256(load_contract(Path(payload["source_health_contract"]))) == D1N_CONTRACT_SHA256 == payload.get("source_health_contract_canonical_sha256"),
        "safe_scale_sha": _sha256_file(Path(payload["safe_scale_evidence"])) == payload.get("safe_scale_evidence_sha256"),
        "standing_variation_sha": _sha256_file(Path(payload["standing_variation_precedent"])) == payload.get("standing_variation_precedent_sha256"),
    }
    result = {
        "schema": "se-subject-vm-feedback-ingress-fbi3-target-verification-v1",
        "target": target_path.as_posix(),
        "checks": checks,
        "passed": bool(all(checks.values())),
    }
    return result


def pack_results(target: str | Path, output_root: str | Path, output: str | Path) -> Path:
    target_path = Path(target).expanduser().resolve()
    root = Path(output_root).expanduser().resolve()
    report_path = root / "study_report.json"
    if not report_path.exists():
        raise FileNotFoundError("FB-I3 study_report.json is missing; formal run is incomplete")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    files: list[tuple[Path, str]] = [(target_path, target_path.name), (report_path, "study_report.json")]
    for record in report.get("seed_records", []):
        seed = int(record["seed"])
        record_path = root / f"seed_{seed}" / "seed_record.json"
        if not record_path.exists():
            raise FileNotFoundError(f"missing seed record: {record_path}")
        files.append((record_path, f"seed_{seed}/seed_record.json"))
    manifest = {
        "schema": "se-subject-vm-feedback-ingress-fbi3-result-bundle-v1",
        "target_sha256": _sha256_file(target_path),
        "study_sha256": report.get("study_sha256"),
        "qualified": report.get("qualified"),
        "files": {arc: _sha256_file(path) for path, arc in files},
    }
    output_path = Path(output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path, arc in files:
            archive.write(path, arcname=arc)
        archive.writestr("RESULT_BUNDLE_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", required=True)

    run = sub.add_parser("run")
    run.add_argument("--target", required=True)
    run.add_argument("--output-root", required=True)
    run.add_argument("--overwrite", action="store_true")

    status = sub.add_parser("status")
    status.add_argument("--target", required=True)
    status.add_argument("--output-root", required=True)

    pack = sub.add_parser("pack-results")
    pack.add_argument("--target", required=True)
    pack.add_argument("--output-root", required=True)
    pack.add_argument("--output", required=True)

    args = parser.parse_args()
    if args.command == "verify-target":
        result = verify_target(args.target)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        raise SystemExit(0 if result["passed"] else 2)
    target = json.loads(Path(args.target).read_text(encoding="utf-8"))
    if args.command == "run":
        verification = verify_target(args.target)
        if not verification["passed"]:
            raise SystemExit("FB-I3 target verification failed")
        report = run_study(
            target["turnover_source_config"],
            target["subject_base_config"],
            target["source_health_contract"],
            output_dir=args.output_root,
            overwrite=args.overwrite,
        )
        print(json.dumps({"study_sha256": report["study_sha256"], "qualified": report["qualified"]}, ensure_ascii=False))
        return
    if args.command == "status":
        root = Path(args.output_root).expanduser().resolve()
        report_path = root / "study_report.json"
        if not report_path.exists():
            found = sorted(path.parent.name for path in root.glob("seed_*/seed_record.json"))
            print(json.dumps({"complete": False, "study_report": False, "seed_records": found}, ensure_ascii=False))
            return
        report = json.loads(report_path.read_text(encoding="utf-8"))
        print(json.dumps({"complete": True, "study_sha256": report.get("study_sha256"), "qualified": report.get("qualified"), "qualified_seed_count": report.get("qualified_seed_count")}, ensure_ascii=False))
        return
    output = pack_results(args.target, args.output_root, args.output)
    print(output)


if __name__ == "__main__":
    main()
