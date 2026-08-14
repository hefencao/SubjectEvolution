"""SG-23 observer-only cross-source newborn cold-start/survival attribution.

Replays only SG-22 conservative-0.63 / conservative-0.90 mixed+sham arms.
All additional state is observer-owned Python bookkeeping.  It never writes to
Simulation, EntityState, Subject VM storage, policy, feedback, or lifecycle.
Each audit arm carries an SG-22 baseline projection that must be bit-equivalent
to the frozen SG-22 formal arm before its observer metrics are admissible.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any
import argparse
import json
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from ..evolution.lifecycle import DeathCause
from .subject_vm_newborn_provisioning_cold_start_sg22 import (
    Parameters,
    _variant_config,
    _physics,
)
from .subject_vm_denovo_context_joint_value_formation_sg19 import _configure_graph
from .subject_vm_context_conditioned_joint_opportunity_sg18 import (
    ACQ_EDGE,
    REP_READOUT_NODE,
    _acq_open,
    _apply_opportunities,
)
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id

SCHEMA = "se-subject-vm-newborn-survival-attribution-sg23-study-v1"
ARM_SCHEMA = "se-subject-vm-newborn-survival-attribution-sg23-arm-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-newborn-survival-attribution-sg23-assessment-v1"
VARIANTS = ("conservative-0.63", "conservative-0.90")
ARMS = tuple(f"{v}-{kind}" for v in VARIANTS for kind in ("mixed", "sham"))
FORMAL_SEEDS = (1718459204, 594068237, 1469975311, 821346955, 195046328, 1085362744, 1532609817, 672419830)
SG22_STUDY = Path("studies/d1z_subject_vm_newborn_provisioning_cold_start_sg22_v1/formal")


def _sg22_frozen_effects() -> dict[int, float]:
    d = json.loads((SG22_STUDY / "sg22_formal_assessment.json").read_text(encoding="utf-8"))
    return {int(r["seed"]): float(r["incremental_final_effect"]) for r in d["per_source"]}


def _summarize_newborns(records: dict[int, dict[str, Any]], group: str) -> dict[str, Any]:
    rec = [r for r in records.values() if r["group"] == group]
    n = len(rec)
    if not n:
        return {"births": 0}

    def frac(pred) -> float:
        return float(sum(1 for r in rec if pred(r)) / n)

    def mean(key: str, *, only=None) -> float:
        vals = [float(r[key]) for r in rec if r.get(key) is not None and (only is None or only(r))]
        return float(np.mean(vals)) if vals else 0.0

    energy_death = lambda r: bool(int(r.get("death_cause", 0)) & int(DeathCause.ENERGY_DEPLETED))
    return {
        "births": n,
        "mean_birth_alive_population": mean("birth_alive_population"),
        "mean_first_acq_wait_ticks": mean("first_acq_wait_ticks"),
        "death_before_first_acq_fraction": frac(lambda r: r.get("death_tick") is not None and r.get("first_acq_tick") is None),
        "energy_death_before_first_acq_fraction": frac(lambda r: r.get("death_tick") is not None and r.get("first_acq_tick") is None and energy_death(r)),
        "first_acq_observed_fraction": frac(lambda r: r.get("first_acq_tick") is not None),
        "first_acq_attempt_fraction": frac(lambda r: bool(r.get("first_acq_attempt", False))),
        "first_acq_success_fraction": frac(lambda r: bool(r.get("first_acq_success", False))),
        "first_acq_success_given_attempt": float(sum(bool(r.get("first_acq_success", False)) for r in rec) / max(1, sum(bool(r.get("first_acq_attempt", False)) for r in rec))),
        "mean_first_acq_energy_pre": mean("first_acq_energy_pre"),
        "mean_first_acq_edge_delta_pre": mean("first_acq_edge_delta_pre"),
        "mean_first_acq_alive_population": mean("first_acq_alive_population"),
        "second_acq_observed_fraction": frac(lambda r: r.get("second_acq_tick") is not None),
        "second_acq_attempt_fraction": frac(lambda r: bool(r.get("second_acq_attempt", False))),
        "second_acq_success_fraction": frac(lambda r: bool(r.get("second_acq_success", False))),
        "mean_second_acq_energy_pre": mean("second_acq_energy_pre"),
        "mean_second_acq_edge_delta_pre": mean("second_acq_edge_delta_pre"),
        "energy_death_within_8_ticks_fraction": frac(lambda r: r.get("death_tick") is not None and int(r["death_tick"]) - int(r["birth_tick"]) <= 8 and energy_death(r)),
        "mean_energy_death_latency_ticks": mean("death_latency_ticks", only=energy_death),
        "final_newborn_survival_fraction": frac(lambda r: bool(r.get("final_alive", False))),
    }


def _run_arm(*, seed: int, arm: str) -> dict[str, Any]:
    if arm not in ARMS:
        raise ValueError(arm)
    variant = next(v for v in VARIANTS if arm.startswith(v + "-"))
    mixed = arm.endswith("-mixed")
    p = Parameters(seeds=(seed,))
    p.validate()
    cfg = _variant_config(seed, p, variant)
    sim = Simulation(cfg, Path("/tmp") / f"sg23-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1)
    sim.entities.fertility[initial] = np.float32(0)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    _configure_graph(sim, initial, p, controlled_value=True)
    st = sim.subject_vm.storage
    assert st is not None

    rows = initial.tolist()
    half = len(rows) // 2
    perm = np.random.default_rng(int(seed) ^ 0x53473231).permutation(len(rows)).tolist()
    gf = {int(idx): ("A" if rank < half else "B") for rank, idx in enumerate(perm)}
    group: dict[int, str] = {}
    for i, row in enumerate(rows):
        g = gf[i]
        group[int(sim.entities.entity_id[row])] = g
        if g == "A" or not mixed:
            st.node_modulation_gate[row, REP_READOUT_NODE] = np.float32(0)

    births = {"A": 0, "B": 0}
    exact = True
    newborn: dict[int, dict[str, Any]] = {}
    acq_index: dict[int, int] = {}

    for tick in range(p.horizon_ticks):
        sim.tick = tick
        acq, _, ok = _apply_opportunities(sim, p, tick)
        exact &= bool(ok)
        alive_pre = _alive_rows(sim)
        row_by_pre = _row_by_entity_id(sim)

        if acq:
            for eid, r in newborn.items():
                row = row_by_pre.get(int(eid))
                if row is None:
                    continue
                k = acq_index.get(int(eid), 0) + 1
                acq_index[int(eid)] = k
                prefix = "first" if k == 1 else ("second" if k == 2 else None)
                if prefix is not None:
                    r[f"{prefix}_acq_tick"] = int(tick)
                    r[f"{prefix}_acq_wait_ticks"] = int(tick - int(r["birth_tick"]))
                    r[f"{prefix}_acq_energy_pre"] = float(sim.entities.energy[row])
                    r[f"{prefix}_acq_edge_delta_pre"] = float(st.edge_learned_forward_gate_delta[row, ACQ_EDGE])
                    r[f"{prefix}_acq_alive_population"] = int(alive_pre.size)

        before_group = dict(group)
        sim.step()

        intents = sim.last_intents
        resolutions = sim.last_resolutions
        if acq and intents is not None and resolutions is not None:
            ids = np.asarray(intents.carrier_id, dtype=np.uint64)
            actions = np.asarray(intents.action, dtype=np.int16)
            success = np.asarray(resolutions.success, dtype=bool)
            for eid, action, succ in zip(ids.tolist(), actions.tolist(), success.tolist(), strict=True):
                r = newborn.get(int(eid))
                if r is None:
                    continue
                k = acq_index.get(int(eid), 0)
                if k not in (1, 2):
                    continue
                prefix = "first" if k == 1 else "second"
                if int(action) == int(Action.HARVEST):
                    r[f"{prefix}_acq_attempt"] = True
                    r[f"{prefix}_acq_success"] = bool(succ)

        deaths = sim.last_death_events
        for eid, cause in zip(np.asarray(deaths.entity_ids, dtype=np.uint64).tolist(), np.asarray(deaths.cause_code, dtype=np.uint8).tolist(), strict=True):
            r = newborn.get(int(eid))
            if r is None or r.get("death_tick") is not None:
                continue
            r["death_tick"] = int(tick)
            r["death_latency_ticks"] = int(tick - int(r["birth_tick"]))
            r["death_cause"] = int(cause)

        row_by = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for pid, cid in zip(np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(), np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(), strict=True):
            g = before_group.get(int(pid))
            if g is None or int(cid) not in row_by:
                continue
            group[int(cid)] = g
            births[g] += 1
            newborn[int(cid)] = {
                "group": g,
                "parent_id": int(pid),
                "birth_tick": int(tick),
                "birth_phase_mod4": int(tick % 4),
                "birth_alive_population": int(len(row_by)),
                "death_tick": None,
                "death_cause": 0,
                "final_alive": False,
                "first_acq_attempt": False,
                "first_acq_success": False,
                "second_acq_attempt": False,
                "second_acq_success": False,
            }

    alive = _alive_rows(sim)
    alive_ids = {int(sim.entities.entity_id[r]) for r in alive.tolist()}
    final = {"A": 0, "B": 0}
    for r in alive.tolist():
        g = group.get(int(sim.entities.entity_id[r]))
        if g:
            final[g] += 1
    for eid, r in newborn.items():
        r["final_alive"] = bool(int(eid) in alive_ids)

    exp = {g: final[g] / half for g in ("A", "B")}
    baseline = {
        "schema": "se-subject-vm-newborn-provisioning-cold-start-sg22-arm-v1",
        "seed": seed,
        "arm": arm,
        "variant": variant,
        "mixed": mixed,
        "physics": _physics(cfg),
        "founders": {"A": half, "B": half},
        "births": births,
        "final": final,
        "expansion": exp,
        "B_over_A_birth_ratio": births["B"] / births["A"] if births["A"] else 0.0,
        "B_over_A_final_ratio": final["B"] / final["A"] if final["A"] else 0.0,
        "schedule_exact": exact,
        "mutation_enabled": False,
        "shared_runtime_changed": False,
    }
    frozen = json.loads((SG22_STUDY / "arms" / f"seed_{seed}__{arm}.json").read_text(encoding="utf-8"))
    baseline_exact = baseline == frozen
    return {
        "schema": ARM_SCHEMA,
        "seed": seed,
        "arm": arm,
        "variant": variant,
        "mixed": mixed,
        "baseline_projection_exact": bool(baseline_exact),
        "baseline_projection": baseline,
        "observer": {
            "A": _summarize_newborns(newborn, "A"),
            "B": _summarize_newborns(newborn, "B"),
            "all_birth_phase_mod4_values": sorted({int(r["birth_phase_mod4"]) for r in newborn.values()}),
            "all_first_acq_wait_values": sorted({int(r["first_acq_wait_ticks"]) for r in newborn.values() if r.get("first_acq_tick") is not None}),
            "newborn_record_count": len(newborn),
        },
        "observer_only": True,
        "shared_runtime_changed": False,
    }


def _worker(job: tuple[int, str]) -> tuple[int, str, dict[str, Any]]:
    seed, arm = job
    return seed, arm, _run_arm(seed=seed, arm=arm)


def run_panel(*, seeds: tuple[int, ...], arm_dir: str | Path, max_workers: int) -> dict[str, Any]:
    root = Path(arm_dir)
    root.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[int, str]] = []
    done: list[str] = []
    for seed in seeds:
        for arm in ARMS:
            f = root / f"seed_{seed}__{arm}.json"
            if f.is_file():
                try:
                    d = json.loads(f.read_text(encoding="utf-8"))
                    if d.get("schema") == ARM_SCHEMA and d.get("seed") == seed and d.get("arm") == arm and d.get("baseline_projection_exact") is True:
                        done.append(f.name)
                        continue
                except Exception:
                    pass
            jobs.append((seed, arm))
    new: list[str] = []
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=mp.get_context("spawn")) as pool:
        fut = {pool.submit(_worker, j): j for j in jobs}
        for x in as_completed(fut):
            seed, arm, d = x.result()
            f = root / f"seed_{seed}__{arm}.json"
            f.write_text(json.dumps(d, indent=2), encoding="utf-8")
            new.append(f.name)
    return {"schema": SCHEMA, "seeds": list(seeds), "max_workers": max_workers, "completed_arm_count": len(done) + len(new), "planned_arm_count": len(seeds) * len(ARMS), "newly_completed": sorted(new)}


def _log_ratio(b: float, a: float) -> float:
    return float(np.log(max(b, 1e-12)) - np.log(max(a, 1e-12)))


def assemble(*, arm_dir: str | Path, output: str | Path) -> dict[str, Any]:
    root = Path(arm_dir)
    frozen_effects = _sg22_frozen_effects()
    rows: list[dict[str, Any]] = []
    metric_names = (
        "death_before_first_acq_fraction",
        "energy_death_before_first_acq_fraction",
        "first_acq_attempt_fraction",
        "first_acq_success_fraction",
        "first_acq_success_given_attempt",
        "mean_birth_alive_population",
        "mean_first_acq_energy_pre",
        "mean_first_acq_edge_delta_pre",
        "mean_first_acq_alive_population",
        "second_acq_attempt_fraction",
        "second_acq_success_fraction",
        "mean_second_acq_energy_pre",
        "mean_second_acq_edge_delta_pre",
        "energy_death_within_8_ticks_fraction",
        "mean_energy_death_latency_ticks",
        "final_newborn_survival_fraction",
    )
    for seed in FORMAL_SEEDS:
        arms = {a: json.loads((root / f"seed_{seed}__{a}.json").read_text(encoding="utf-8")) for a in ARMS}
        if not all(a["baseline_projection_exact"] for a in arms.values()):
            raise ValueError(f"SG-23 baseline replay mismatch for seed {seed}")
        effects: dict[str, float] = {}
        # Provisioning effect on B relative to A, sham-corrected, matching SG-22 treatment assignment.
        for metric in metric_names:
            cm = arms["conservative-0.63-mixed"]["observer"]
            cs = arms["conservative-0.63-sham"]["observer"]
            tm = arms["conservative-0.90-mixed"]["observer"]
            ts = arms["conservative-0.90-sham"]["observer"]
            c = (float(cm["B"].get(metric, 0.0)) - float(cm["A"].get(metric, 0.0))) - (float(cs["B"].get(metric, 0.0)) - float(cs["A"].get(metric, 0.0)))
            t = (float(tm["B"].get(metric, 0.0)) - float(tm["A"].get(metric, 0.0))) - (float(ts["B"].get(metric, 0.0)) - float(ts["A"].get(metric, 0.0)))
            effects[metric] = float(t - c)
        rows.append({
            "seed": seed,
            "sg22_incremental_final_effect": frozen_effects[seed],
            "sg22_effect_sign": "positive" if frozen_effects[seed] > 0 else "nonpositive",
            "observer_effects": effects,
            "birth_phase_values": arms["conservative-0.90-mixed"]["observer"]["all_birth_phase_mod4_values"],
            "first_acq_wait_values": arms["conservative-0.90-mixed"]["observer"]["all_first_acq_wait_values"],
        })

    pos = [r for r in rows if r["sg22_effect_sign"] == "positive"]
    neg = [r for r in rows if r["sg22_effect_sign"] == "nonpositive"]
    comparison: dict[str, Any] = {}
    for metric in metric_names:
        pv = [float(r["observer_effects"][metric]) for r in pos]
        nv = [float(r["observer_effects"][metric]) for r in neg]
        comparison[metric] = {
            "positive_source_mean": float(np.mean(pv)),
            "nonpositive_source_mean": float(np.mean(nv)),
            "between_group_mean_difference": float(np.mean(pv) - np.mean(nv)),
            "positive_source_sign_count": int(sum(v > 0 for v in pv)),
            "nonpositive_source_sign_count": int(sum(v > 0 for v in nv)),
        }

    all_birth_phase = sorted({x for r in rows for x in r["birth_phase_values"]})
    all_wait = sorted({x for r in rows for x in r["first_acq_wait_values"]})
    out = {
        "schema": ASSESSMENT_SCHEMA,
        "formal_sg22_evidence_replayed": True,
        "audit_arm_count": len(FORMAL_SEEDS) * len(ARMS),
        "baseline_projection_exact_arm_count": len(FORMAL_SEEDS) * len(ARMS),
        "positive_effect_sources": [r["seed"] for r in pos],
        "nonpositive_effect_sources": [r["seed"] for r in neg],
        "birth_phase_mod4_values": all_birth_phase,
        "first_acquisition_wait_ticks_values": all_wait,
        "per_source": rows,
        "cross_source_comparison": comparison,
        "observer_only": True,
        "qualification_claim": None,
        "interpretation_boundary": "descriptive cross-source attribution of already-frozen SG-22 formal heterogeneity; no observer value is written to subject/runtime and no new capability is qualified",
        "shared_runtime_changed": False,
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("arm-panel")
    p.add_argument("--seeds", nargs="+", type=int, required=True)
    p.add_argument("--arm-dir", required=True)
    p.add_argument("--max-workers", type=int, required=True)
    a = sp.add_parser("assemble")
    a.add_argument("--arm-dir", required=True)
    a.add_argument("--output", required=True)
    ns = ap.parse_args()
    if ns.cmd == "arm-panel":
        result = run_panel(seeds=tuple(ns.seeds), arm_dir=ns.arm_dir, max_workers=ns.max_workers)
    else:
        result = assemble(arm_dir=ns.arm_dir, output=ns.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
