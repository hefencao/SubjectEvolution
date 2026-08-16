"""SG-56 long-horizon resource0 carrier penetrance mechanistic development.

SG-55 formally failed 5/8 because three fixed eight-donor panels sampled only
resource0-zero survivors, while all eight fresh sources passed the preregistered
exact-resource0 intact/write-cut direction gate.  SG-56 does not replace or
rescue SG-55.  It asks a narrower mechanism question: under the unchanged SG-14
world, mutation, learning, and lifecycle-selection rules, does a positively
selected hereditary resource0 carrier expand across generations as founder
turnover proceeds?

The only scientific change from the frozen SG-14 de-novo selection arm is the
continuous observation horizon: 4x the original 240 ticks, with frozen
checkpoints at 240/480/720/960.  No outcome-dependent stopping, donor sampling,
physical-attribution fixture, new reward, or selector is present.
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
from . import subject_vm_sg14_evolved_value_physical_integration_formal_sg55 as sg55
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-56"
TARGET_SCHEMA = "se-sg56-resource0-carrier-penetrance-target-v1"
RECORD_SCHEMA = "se-sg56-resource0-carrier-penetrance-record-v1"
REPORT_SCHEMA = "se-sg56-resource0-carrier-penetrance-development-report-v1"
EXECUTION_SCHEMA = "se-sg56-resource0-carrier-penetrance-execution-v1"
PARENT_AUTHORITY = "4babb0dc8fbb916fcb145d0579baa5e032a393c8"
DEVELOPMENT_SEEDS = (2014963162, 501501621, 740840817, 1914527503)
ARMS = ("intact", "write-cut")
CHECKPOINT_TICKS = (240, 480, 720, 960)
BASE_HORIZON_TICKS = 240
HORIZON_TICKS = 960
EPS = sg14.EPS


@dataclass(frozen=True)
class Parameters:
    founders: int = 48
    max_entities: int = 384
    horizon_ticks: int = HORIZON_TICKS
    grid_x: int = 2
    grid_y: int = 2
    energy_budget_per_tick: float = 4.8
    fertility_budget_per_tick: float = 2.4
    maintenance_cost: float = 0.04
    initial_energy: float = 3.2
    max_energy: float = 5.0
    initial_fertility: float = 0.5
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    feedback_signal_gate: float = 8.0
    controlled_readout_gate: float = 1.0
    mutation_gate_std: float = 12.0
    mutation_gate_min: float = -12.0
    mutation_gate_max: float = 12.0

    def validate(self) -> None:
        if (self.founders, self.max_entities) != (48, 384):
            raise ValueError("SG-56 population contract changed")
        if self.horizon_ticks != 4 * BASE_HORIZON_TICKS or CHECKPOINT_TICKS[-1] != self.horizon_ticks:
            raise ValueError("SG-56 long-horizon/checkpoint contract changed")
        if CHECKPOINT_TICKS != (240, 480, 720, 960):
            raise ValueError("SG-56 checkpoint contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-56 SG-14 grid changed")
        if (self.energy_budget_per_tick, self.fertility_budget_per_tick) != (4.8, 2.4):
            raise ValueError("SG-56 SG-14 material budget changed")
        if (self.feedback_signal_gate, self.controlled_readout_gate) != (8.0, 1.0):
            raise ValueError("SG-56 SG-14 feedback/readout contract changed")
        if (self.mutation_gate_std, self.mutation_gate_min, self.mutation_gate_max) != (12.0, -12.0, 12.0):
            raise ValueError("SG-56 SG-14 mutation contract changed")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/subject_vm_resource0_carrier_penetrance_sg56.py",
        "src/se/experiments/subject_vm_multifact_value_readout_selection_sg14.py",
        "src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_formal_sg55.py",
        "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json",
        "protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json",
        "studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/final/sg55_formal_assessment.json",
        "studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/final/sg55_carrier_penetrance_posthoc.json",
        "docs/results/SG55_SOURCE_LEVEL_RESOURCE0_PHYSICAL_FORMAL.md",
        "studies/d1z_subject_vm_resource0_carrier_penetrance_sg56_v1/run_development_resumable_processes.py",
        "docs/迭代/v0.193_SG56_resource0价值载体跨代渗透诊断.md",
    )


def route_audit() -> dict[str, Any]:
    return {
        "schema": "se-sg56-resource0-carrier-penetrance-route-audit-v1",
        "status": "DEVELOPMENT-FROZEN-MECHANISTIC-DIAGNOSIS",
        "sg55_formal_replaced": False,
        "sg55_formal_gate_changed": False,
        "donor_panel_present": False,
        "physical_attribution_fixture_present": False,
        "designer_reward_present": False,
        "outcome_dependent_stop_present": False,
        "sg14_world_changed": False,
        "sg14_mutation_changed": False,
        "sg14_learning_changed": False,
        "sg14_selection_changed": False,
        "only_scientific_change": "continuous observation horizon 240 -> 960 with frozen checkpoints",
        "claim_scope": "resource0 carrier population penetrance / cross-generation expansion mechanism; not evolved-value physical integration qualification",
    }


def _sg14_target() -> dict[str, Any]:
    return json.loads(Path("protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json").read_text(encoding="utf-8"))


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    sg14_target = _sg14_target()
    frozen = dict(sg14_target["parameters"])
    expected = asdict(p)
    for key, value in frozen.items():
        if key == "horizon_ticks":
            if int(value) != BASE_HORIZON_TICKS:
                raise ValueError("SG-56 SG-14 base horizon identity changed")
            continue
        if key in expected and expected[key] != value:
            raise ValueError(f"SG-56 changed frozen SG-14 parameter: {key}")
    historical = set(int(v) for v in sg14_target["formal_seeds"]) | set(int(v) for v in sg14.DEVELOPMENT_SEEDS) | set(int(v) for v in sg55.FORMAL_SEEDS)
    if historical & set(DEVELOPMENT_SEEDS):
        raise ValueError("SG-56 development seeds overlap frozen SG-14/55 sources")
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "arms": list(ARMS),
        "base_sg14_horizon_ticks": BASE_HORIZON_TICKS,
        "horizon_ticks": HORIZON_TICKS,
        "checkpoint_ticks": list(CHECKPOINT_TICKS),
        "sg14_parameters_except_horizon": {k: v for k, v in frozen.items() if k != "horizon_ticks"},
        "expected_records": len(DEVELOPMENT_SEEDS) * len(ARMS),
        "development_success_threshold": None,
        "observer_metrics": [
            "generation0_fraction",
            "mean_generation",
            "resource0_positive_negative_zero_prevalence",
            "descendant_resource0_prevalence",
            "cumulative_neutral_parent_resource0_mutation_supply",
            "parent-sign birth rate per entity-tick exposure",
            "sign-specific death rate per entity-tick exposure",
            "intact-minus-write-cut checkpoint contrasts",
        ],
        "route_audit": route_audit(),
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    import os
    old = Path.cwd()
    try:
        os.chdir(project)
        core = target_payload()
    finally:
        os.chdir(old)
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
        raise ValueError("SG-56 target canonical SHA mismatch")
    import os
    old = Path.cwd()
    try:
        os.chdir(project)
        core = target_payload()
    finally:
        os.chdir(old)
    if {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}} != core:
        raise ValueError("SG-56 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"SG-56 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": str(canonical), "source_count": len(payload.get("source_identity", []))}


def _sign(value: float) -> str:
    if value > EPS:
        return "positive"
    if value < -EPS:
        return "negative"
    return "zero"


def _distribution(values: list[float] | np.ndarray) -> dict[str, Any]:
    row = sg14._distribution(values)
    count = int(row["count"])
    row["carrier_prevalence"] = float((int(row["positive"]) + int(row["negative"])) / count) if count else 0.0
    row["positive_prevalence"] = float(int(row["positive"]) / count) if count else 0.0
    row["negative_prevalence"] = float(int(row["negative"]) / count) if count else 0.0
    return row


def _rate(count: int, exposure: int) -> float:
    return float(count / exposure) if exposure else 0.0


def _population_snapshot(sim: Simulation, storage: Any) -> dict[str, Any]:
    alive = sg14._alive_rows(sim)
    generations = np.asarray(sim.entities.generation[alive], dtype=np.int64)
    gates = np.asarray([sg14._gate_vector(storage, int(row))[0] for row in alive.tolist()], dtype=np.float64)
    gen0 = gates[generations == 0]
    descendants = gates[generations > 0]
    return {
        "alive": int(alive.size),
        "generation0_count": int(np.count_nonzero(generations == 0)),
        "generation0_fraction": float(np.mean(generations == 0)) if generations.size else 0.0,
        "mean_generation": float(np.mean(generations)) if generations.size else 0.0,
        "max_generation": int(np.max(generations)) if generations.size else 0,
        "resource0_all": _distribution(gates),
        "resource0_generation0": _distribution(gen0),
        "resource0_descendants": _distribution(descendants),
    }


def run_record(*, seed: int, arm: str, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS:
        raise ValueError("SG-56 seed outside frozen development panel")
    if arm not in ARMS:
        raise ValueError("SG-56 arm outside frozen panel")
    p = Parameters(); p.validate()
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
        raise RuntimeError("SG-56 requires SubjectVM storage")

    resource_budget_exact = True
    resource0_supply: list[float] = []
    cumulative_exposure = {k: 0 for k in ("positive", "negative", "zero")}
    cumulative_births = {k: 0 for k in ("positive", "negative", "zero")}
    cumulative_deaths = {k: 0 for k in ("positive", "negative", "zero")}
    interval_exposure = {k: 0 for k in cumulative_exposure}
    interval_births = {k: 0 for k in cumulative_births}
    interval_deaths = {k: 0 for k in cumulative_deaths}
    checkpoints: list[dict[str, Any]] = []

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        resource_budget_exact &= bool(sg14._fixed_global_resource_budget(sim, p))
        before: dict[int, dict[str, Any]] = {}
        for row in sg14._alive_rows(sim).tolist():
            eid = int(sim.entities.entity_id[row])
            vector = sg14._gate_vector(storage, int(row))
            sign = _sign(float(vector[0]))
            before[eid] = {"vector": vector, "sign": sign}
            cumulative_exposure[sign] += 1
            interval_exposure[sign] += 1

        sim.step()
        row_by_id = sg14._row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            parent = before[int(parent_id)]
            parent_sign = str(parent["sign"])
            cumulative_births[parent_sign] += 1
            interval_births[parent_sign] += 1
            row = row_by_id.get(int(child_id))
            if row is None:
                raise RuntimeError("SG-56 newborn missing after ordinary birth commit")
            child_vector = sg14._gate_vector(storage, row)
            parent_vector = parent["vector"]
            if all(abs(float(v)) <= EPS for v in parent_vector):
                diffs = np.asarray(child_vector, dtype=np.float64) - np.asarray(parent_vector, dtype=np.float64)
                changed = np.flatnonzero(np.abs(diffs) > EPS)
                if changed.size == 1 and int(changed[0]) == 0:
                    resource0_supply.append(float(child_vector[0]))

        after_ids = {int(sim.entities.entity_id[row]) for row in sg14._alive_rows(sim).tolist()}
        for eid, row in before.items():
            if eid not in after_ids:
                sign = str(row["sign"])
                cumulative_deaths[sign] += 1
                interval_deaths[sign] += 1

        if arm == "write-cut":
            alive = sg14._alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

        completed_tick = tick + 1
        if completed_tick in CHECKPOINT_TICKS:
            snapshot = _population_snapshot(sim, storage)
            snapshot.update(
                {
                    "tick": completed_tick,
                    "neutral_parent_resource0_mutation_supply": _distribution(resource0_supply),
                    "interval_parent_sign_births": dict(interval_births),
                    "interval_sign_deaths": dict(interval_deaths),
                    "interval_entity_tick_exposure": dict(interval_exposure),
                    "interval_parent_sign_birth_rate": {k: _rate(interval_births[k], interval_exposure[k]) for k in interval_exposure},
                    "interval_sign_death_rate": {k: _rate(interval_deaths[k], interval_exposure[k]) for k in interval_exposure},
                    "cumulative_parent_sign_births": dict(cumulative_births),
                    "cumulative_sign_deaths": dict(cumulative_deaths),
                    "cumulative_entity_tick_exposure": dict(cumulative_exposure),
                    "total_births": int(sim.total_births),
                    "total_deaths": int(sim.total_deaths),
                }
            )
            checkpoints.append(snapshot)
            interval_exposure = {k: 0 for k in interval_exposure}
            interval_births = {k: 0 for k in interval_births}
            interval_deaths = {k: 0 for k in interval_deaths}

    if [int(row["tick"]) for row in checkpoints] != list(CHECKPOINT_TICKS):
        raise RuntimeError("SG-56 checkpoint collection incomplete")
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-RECORD",
        "formal_evidence": False,
        "target_sha256": str(target["canonical_sha256"]),
        "selection_seed": int(seed),
        "arm": arm,
        "resource_budget_exact_every_tick": bool(resource_budget_exact),
        "checkpoints": checkpoints,
        "route_audit": route_audit(),
    }


def _record_map(records: list[dict[str, Any]], target_sha: str) -> dict[tuple[int, str], dict[str, Any]]:
    out: dict[tuple[int, str], dict[str, Any]] = {}
    for row in records:
        if row.get("schema") != RECORD_SCHEMA or row.get("target_sha256") != target_sha:
            raise ValueError("SG-56 record identity mismatch")
        key = (int(row["selection_seed"]), str(row["arm"]))
        if key in out:
            raise ValueError(f"duplicate SG-56 record: {key}")
        out[key] = row
    expected = {(seed, arm) for seed in DEVELOPMENT_SEEDS for arm in ARMS}
    if set(out) != expected:
        raise ValueError("SG-56 assembly requires complete frozen panel")
    return out


def _checkpoint_map(record: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {int(row["tick"]): row for row in record["checkpoints"]}


def assemble(*, records: list[dict[str, Any]], output_root: Path, target: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    target_sha = str(target["canonical_sha256"])
    by_key = _record_map(records, target_sha)
    sources: list[dict[str, Any]] = []
    for seed in DEVELOPMENT_SEEDS:
        intact = by_key[(seed, "intact")]
        cut = by_key[(seed, "write-cut")]
        im = _checkpoint_map(intact); cm = _checkpoint_map(cut)
        contrasts = []
        for tick in CHECKPOINT_TICKS:
            i = im[tick]; c = cm[tick]
            contrasts.append(
                {
                    "tick": tick,
                    "generation0_fraction_intact_minus_cut": float(i["generation0_fraction"] - c["generation0_fraction"]),
                    "resource0_positive_prevalence_intact_minus_cut": float(i["resource0_all"]["positive_prevalence"] - c["resource0_all"]["positive_prevalence"]),
                    "resource0_carrier_prevalence_intact_minus_cut": float(i["resource0_all"]["carrier_prevalence"] - c["resource0_all"]["carrier_prevalence"]),
                    "descendant_positive_prevalence_intact_minus_cut": float(i["resource0_descendants"]["positive_prevalence"] - c["resource0_descendants"]["positive_prevalence"]),
                    "resource0_mean_intact_minus_cut": float(i["resource0_all"]["mean"] - c["resource0_all"]["mean"]),
                    "positive_parent_birth_rate_intact_minus_cut": float(i["interval_parent_sign_birth_rate"]["positive"] - c["interval_parent_sign_birth_rate"]["positive"]),
                    "zero_parent_birth_rate_intact_minus_cut": float(i["interval_parent_sign_birth_rate"]["zero"] - c["interval_parent_sign_birth_rate"]["zero"]),
                }
            )
        sources.append(
            {
                "selection_seed": seed,
                "mechanism_healthy": bool(intact["resource_budget_exact_every_tick"] and cut["resource_budget_exact_every_tick"]),
                "intact": intact,
                "write_cut": cut,
                "checkpoint_contrasts": contrasts,
            }
        )
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-COMPLETE-NO-QUALIFICATION-GATE",
        "formal_evidence": False,
        "target_sha256": target_sha,
        "source_count": len(sources),
        "record_count": len(records),
        "sources": sources,
        "route_audit": route_audit(),
        "claim_boundary": route_audit()["claim_scope"],
    }
    execution = {
        "schema": EXECUTION_SCHEMA,
        "status": "COMPLETE",
        "target_sha256": target_sha,
        "records": len(records),
        "expected_records": int(target["expected_records"]),
    }
    output_root.mkdir(parents=True, exist_ok=True)
    _write_json(output_root / "development_report.json", report)
    _write_json(output_root / "execution.json", execution)
    return report, execution


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("write-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("verify-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True)
    p = sub.add_parser("record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--seed", type=int, required=True); p.add_argument("--arm", choices=ARMS, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("assemble"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--record-dir", type=Path, required=True); p.add_argument("--output-root", type=Path, required=True)
    args = ap.parse_args(); project = args.project.resolve()
    if args.command == "write-target":
        print(json.dumps({"target_sha256": write_target(project=project, output=args.output)["canonical_sha256"]})); return
    target = json.loads(args.target.read_text(encoding="utf-8")); verified = verify_target(project=project, target=args.target)
    if args.command == "verify-target":
        print(json.dumps(verified, indent=2)); return
    if args.command == "record":
        _write_json(args.output, run_record(seed=args.seed, arm=args.arm, runtime_dir=args.runtime_dir, target=target)); return
    records = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(args.record_dir.glob("*.json"))]
    report, execution = assemble(records=records, output_root=args.output_root, target=target)
    print(json.dumps({"report": report, "execution": execution}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
