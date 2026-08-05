from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..runtime.sim import Simulation
from .subject_vm_exact_registered_state import ExactRegisteredStateObserver, write_exact_cells
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import ThoughtEventT14Parameters, _apply_arm, _merge_turnover_subject_vm, _metrics, _state_sha
from .subject_vm_thought_event_t19_lineage_frequency import ARMS, PHENOTYPES, SAFE_SCALE, _install_equal_total_cost, _prepare_source
from .subject_vm_thought_event_t20_temporal_stability import HEALTH_CHECKPOINTS
from .subject_vm_thought_event_t23_exposure_normalized_hazards import T21_PANEL, T22_PANEL, T23_SEEDS, ThoughtEventT23Parameters, _t19_parameters

T25_STUDY_SCHEMA = "se-subject-vm-thought-event-t25-exact-matched-state-study-v1"
T25_RECORD_SCHEMA = "se-subject-vm-thought-event-t25-exact-matched-state-seed-record-v1"


@dataclass(frozen=True)
class ThoughtEventT25Parameters:
    seeds: tuple[int, ...] = T23_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE

    def validate(self) -> None:
        if self.seeds != T23_SEEDS: raise ValueError("T25 source panel changed")
        if (self.source_ticks, self.branch_ticks) != (1, 480): raise ValueError("T25 horizon changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS: raise ValueError("T25 health checkpoints changed")
        if self.initial_population != 128: raise ValueError("T25 initial population changed")
        if float(self.energy_per_cost_unit) != SAFE_SCALE: raise ValueError("T25 safe scale changed")


def _t14(p: ThoughtEventT25Parameters) -> ThoughtEventT14Parameters:
    return ThoughtEventT14Parameters(seeds=p.seeds, source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks, checkpoints=p.health_checkpoints,
        initial_population=p.initial_population, energy_per_cost_unit=p.energy_per_cost_unit)


def _t23(p: ThoughtEventT25Parameters) -> ThoughtEventT23Parameters:
    return ThoughtEventT23Parameters(seeds=p.seeds, source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks, health_checkpoints=p.health_checkpoints,
        initial_population=p.initial_population, energy_per_cost_unit=p.energy_per_cost_unit)


def _snapshot(sim: Simulation, profile: dict[str, Any]) -> dict[int, tuple[str, int, int]]:
    mapping = profile["founder_lineage_to_phenotype"]
    return {int(sim.entities.entity_id[r]): (mapping[str(int(sim.entities.lineage_id[r]))],
            int(sim.entities.lineage_id[r]), int(sim.entities.generation[r]))
            for r in np.flatnonzero(sim.entities.alive).astype(np.int32).tolist()}


def _run_branch(checkpoint: Path, *, arm: str, output: Path, study_root: Path,
                p: ThoughtEventT25Parameters, source_profile: dict[str, Any],
                reference_units_by_tick: dict[int, int] | None = None) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(checkpoint, output, backend="cpu",
                                     until_tick=p.source_ticks + p.branch_ticks)
    equalized_audit = None
    if arm == "accounting-only": _apply_arm(sim, "accounting-only", _t14(p))
    elif arm == "physical-heterogeneous": _apply_arm(sim, "physical-identity", _t14(p))
    elif arm == "zero-content-equal-cost-control": _apply_arm(sim, "zero-content-equal-cost-control", _t14(p))
    elif arm == "no-recall-cost-matched-control": _apply_arm(sim, "no-recall-cost-matched-control", _t14(p))
    elif arm == "physical-equalized-total-cost-control":
        if reference_units_by_tick is None: raise ValueError("equalized schedule required")
        _apply_arm(sim, "physical-identity", _t14(p))
        equalized_audit = _install_equal_total_cost(sim,
            reference_units_by_tick=reference_units_by_tick,
            energy_per_cost_unit=p.energy_per_cost_unit)
    else: raise ValueError(arm)
    export = arm in {"physical-heterogeneous", "physical-equalized-total-cost-control"}
    observer = ExactRegisteredStateObserver(source_profile=source_profile, export_cells=export)
    initial_alive = int(np.count_nonzero(sim.entities.alive)); start_births = int(sim.total_births); start_deaths = int(sim.total_deaths)
    targets = {p.source_ticks + t for t in p.health_checkpoints}
    checkpoints: list[dict[str, Any]] = []
    units_by_tick: dict[int, int] = {}; total_units = 0; total_energy = 0.0
    while sim.tick < p.source_ticks + p.branch_ticks:
        pre = observer.before_step(sim, before=_snapshot(sim, source_profile))
        tick = int(sim.tick); stats = sim.step(); observer.after_step(sim, pre)
        units = int(stats.subject_vm_recall_physical_cost_units); energy = float(stats.subject_vm_recall_physical_energy)
        units_by_tick[tick] = units; total_units += units; total_energy += energy
        if sim.tick in targets:
            checkpoints.append(_metrics(sim, start_births=start_births, start_deaths=start_deaths, initial_alive=initial_alive))
    obs = observer.finalize(); cells = obs.pop("exact_cells", None)
    if export:
        sidecar = output / "exact_registered_state_cells.json.gz"
        meta = write_exact_cells(sidecar, cells or [])
        meta["relative_path"] = sidecar.relative_to(study_root).as_posix()
        obs["exact_cells_sidecar"] = meta
    arena = sim.subject_vm.thought_event_arena
    result = {
        "arm": arm, "initial_alive": initial_alive,
        "checkpoint_records": checkpoints,
        "final_metrics": _metrics(sim, start_births=start_births, start_deaths=start_deaths, initial_alive=initial_alive),
        "physical_cost_units_total": total_units, "physical_energy_total": total_energy,
        "physical_cost_units_by_tick": {str(k): v for k, v in units_by_tick.items()},
        "state_sha256": _state_sha(sim), "action_counts": sim.action_counts.astype(int).tolist(),
        "thought_event_parent_links_retained": 0 if arena is None else int(np.sum(arena.parent_count, dtype=np.int64)),
        "thought_event_parent_links_total": int(sim.subject_vm.thought_event_accounting.parent_links),
        "study_only_no_recall_cost_match": arm == "no-recall-cost-matched-control",
        "study_only_equal_total_cost": arm == "physical-equalized-total-cost-control",
        "exact_registered_state_observer": obs,
    }
    if equalized_audit is not None: result["equalized_cost_audit"] = dict(equalized_audit)
    return result


def _arm_task(source: dict[str, Any], root_path: str, p: ThoughtEventT25Parameters,
              arm: str, schedule: dict[int, int] | None = None) -> dict[str, Any]:
    root = Path(root_path); seed = int(source["seed"])
    return _run_branch(Path(source["checkpoint"]), arm=arm,
        output=root/f"seed_{seed}"/arm, study_root=root, p=p,
        source_profile=source["source_profile"], reference_units_by_tick=schedule)


def _write_seed(source: dict[str, Any], root: Path, arms: dict[str, dict[str, Any]]) -> dict[str, Any]:
    seed = int(source["seed"])
    record = {"schema": T25_RECORD_SCHEMA, "project_version": __version__, "seed": seed,
        "source_panel": "t21-reference" if seed in T21_PANEL else "t22-independent",
        "shared_checkpoint": source["checkpoint_relative"], "shared_checkpoint_sha256": source["checkpoint_sha256"],
        "shared_source_tick": source["shared_source_tick"], "shared_source_alive": source["shared_source_alive"],
        "source_profile": source["source_profile"], "arms": arms}
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root/f"seed_{seed}"/"seed_record.json", record); return record


def run_t25_study(turnover_config: str | Path, subject_vm_config: str | Path, *,
                  output_dir: str | Path, parameters: ThoughtEventT25Parameters = ThoughtEventT25Parameters(),
                  overwrite: bool = False) -> dict[str, Any]:
    parameters.validate(); root = Path(output_dir).resolve(); _prepare_output(root, overwrite=overwrite)
    turnover = Path(turnover_config).resolve(); subject = Path(subject_vm_config).resolve()
    merged = _merge_turnover_subject_vm(turnover, subject, root/"merged_source_config.json")
    t19 = _t19_parameters(_t23(parameters), parameters.seeds)
    with ProcessPoolExecutor(max_workers=6) as ex:
        fs = {s: ex.submit(_prepare_source, str(merged), str(root), s, t19) for s in parameters.seeds}
        sources = {s: fs[s].result() for s in parameters.seeds}
    first = ("accounting-only", "physical-heterogeneous", "zero-content-equal-cost-control", "no-recall-cost-matched-control")
    arms: dict[int, dict[str, dict[str, Any]]] = {s: {} for s in parameters.seeds}
    with ProcessPoolExecutor(max_workers=6) as ex:
        fs = {(s,a): ex.submit(_arm_task, sources[s], str(root), parameters, a) for s in parameters.seeds for a in first}
        for key, f in fs.items(): arms[key[0]][key[1]] = f.result()
    with ProcessPoolExecutor(max_workers=6) as ex:
        fs = {}
        for s in parameters.seeds:
            schedule = {int(k): int(v) for k,v in arms[s]["physical-heterogeneous"]["physical_cost_units_by_tick"].items()}
            fs[s] = ex.submit(_arm_task, sources[s], str(root), parameters, "physical-equalized-total-cost-control", schedule)
        for s,f in fs.items(): arms[s]["physical-equalized-total-cost-control"] = f.result()
    records = [_write_seed(sources[s], root, arms[s]) for s in parameters.seeds]
    report = {"schema": T25_STUDY_SCHEMA, "project_version": __version__,
        "turnover_config": turnover.name, "turnover_config_sha256": _sha256_file(turnover),
        "subject_vm_config": subject.name, "subject_vm_config_sha256": _sha256_file(subject),
        "merged_config_sha256": _sha256_file(merged), "parameters": asdict(parameters),
        "source_panels": {"t21-reference": list(T21_PANEL), "t22-independent": list(T22_PANEL)},
        "arms": list(ARMS), "phenotypes": list(PHENOTYPES), "safe_scale": SAFE_SCALE,
        "registered_state_definition": "exact policy features + inherited strategy + authoritative mask + residual logits + temperature",
        "entity_tick_and_random_draw_excluded_from_state": True,
        "exact_lineage_identity_registered_separately": True,
        "matched_replay_uses_common_exact_lineage_state_support": True,
        "exclusive_support_extrapolation_authorized": False,
        "common_random_replay_changes_world_state": False,
        "shared_source_checkpoint_per_seed": True, "mutation_after_branch": False,
        "natural_selection_claim_authorized": False, "ecological_fitness_claim_authorized": False,
        "cognitive_intent_claim_authorized": False, "seed_records": records}
    report["study_sha256"] = _canonical_sha256(report); _write_json(root/"study_report.json", report); return report


def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument("--turnover-config",required=True); ap.add_argument("--subject-vm-config",required=True)
    ap.add_argument("--seeds",default=",".join(map(str,T23_SEEDS))); ap.add_argument("--output",required=True); ap.add_argument("--overwrite",action="store_true")
    a=ap.parse_args(); seeds=tuple(int(x) for x in a.seeds.split(",") if x)
    r=run_t25_study(a.turnover_config,a.subject_vm_config,output_dir=a.output,parameters=ThoughtEventT25Parameters(seeds=seeds),overwrite=a.overwrite)
    print(json.dumps({"study_sha256":r["study_sha256"]}))
if __name__ == "__main__": main()
