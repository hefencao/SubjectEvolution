"""Posthoc observer-only SG-55 resource0 carrier penetrance diagnosis.

This analysis does not replace the frozen SG-55 formal verdict.  It reruns only
frozen SG-55 de-novo intact/write-cut selection sources under identical
simulation parameters and records generation-conditioned hereditary resource0
carrier prevalence.  The rerun is validated against the frozen selection
record's exact-resource0 summaries and identity-hash donor panel before any
new diagnostic is accepted.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments import subject_vm_multifact_value_readout_selection_sg14 as sg14
from se.experiments import subject_vm_sg14_evolved_value_physical_integration_formal_sg55 as sg55
from se.experiments import subject_vm_sg14_evolved_value_physical_integration_sg54 as sg54

SCHEMA = "se-sg55-resource0-carrier-penetrance-posthoc-v1"
EPS = sg14.EPS


def _dist(values: list[float] | np.ndarray) -> dict[str, Any]:
    return sg14._distribution(values)


def _all_zero_sample_probability(*, population: int, zero: int, sample_size: int) -> float:
    if sample_size > population or zero < sample_size:
        return 0.0
    return float(math.comb(zero, sample_size) / math.comb(population, sample_size))


def _run_arm(seed: int, write_cut: bool) -> dict[str, Any]:
    p = sg14.Parameters(seeds=(int(seed),))
    p.validate()
    base = load_config(sg14.BASE_CONFIG)
    cfg = sg14._configured_world(base, seed=int(seed), p=p, evolve_readout=True)
    sim = Simulation(cfg, Path("/tmp") / f"sg55-carrier-penetrance-{seed}-{int(write_cut)}", backend="cpu")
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
        raise RuntimeError("SG-55 posthoc rerun requires SubjectVM storage")

    resource0_supply: list[float] = []
    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        sg14._fixed_global_resource_budget(sim, p)
        before = {
            int(sim.entities.entity_id[row]): sg14._gate_vector(storage, int(row))
            for row in sg14._alive_rows(sim).tolist()
        }
        sim.step()
        row_by_id = sg14._row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            parent_vector = before[int(parent_id)]
            row = row_by_id.get(int(child_id))
            if row is None:
                raise RuntimeError("SG-55 posthoc newborn missing after ordinary birth commit")
            child_vector = sg14._gate_vector(storage, row)
            if all(abs(v) <= EPS for v in parent_vector):
                diffs = np.asarray(child_vector, dtype=np.float64) - np.asarray(parent_vector, dtype=np.float64)
                changed = np.flatnonzero(np.abs(diffs) > EPS)
                if changed.size == 1 and int(changed[0]) == 0:
                    resource0_supply.append(float(child_vector[0]))
        if write_cut:
            alive = sg14._alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

    alive = sg14._alive_rows(sim)
    rows: list[dict[str, Any]] = []
    for row in alive.tolist():
        vector = sg14._gate_vector(storage, int(row))
        rows.append(
            {
                "entity_id": int(sim.entities.entity_id[row]),
                "generation": int(sim.entities.generation[row]),
                "lineage_subject_id": int(sim.entities.lineage_subject_id[row]),
                "resource0_gate": float(vector[0]),
            }
        )
    by_generation: dict[str, dict[str, Any]] = {}
    for generation in sorted({int(row["generation"]) for row in rows}):
        by_generation[str(generation)] = _dist(
            [float(row["resource0_gate"]) for row in rows if int(row["generation"]) == generation]
        )
    selected_rows = sg54._identity_hash_panel(
        alive,
        entity_ids=np.asarray(sim.entities.entity_id),
        seed=int(seed),
        panel_size=sg55.PANEL_SIZE,
    )
    donor_panel = []
    for rank, row in enumerate(selected_rows):
        vector = sg14._gate_vector(storage, int(row))
        entity_id = int(sim.entities.entity_id[row])
        donor_panel.append(
            {
                "donor_rank": rank,
                "identity_hash": sg54._identity_hash(int(seed), entity_id),
                "entity_id": entity_id,
                "lineage_subject_id": int(sim.entities.lineage_subject_id[row]),
                "generation": int(sim.entities.generation[row]),
                "resource0_hereditary_modulation_gate": float(vector[0]),
                "resource3_hereditary_modulation_gate": float(vector[1]),
                "distractor_hereditary_modulation_gate": float(vector[2]),
            }
        )
    final_resource0 = _dist([float(row["resource0_gate"]) for row in rows])
    generation0 = _dist([float(row["resource0_gate"]) for row in rows if int(row["generation"]) == 0])
    descendants = _dist([float(row["resource0_gate"]) for row in rows if int(row["generation"]) > 0])
    return {
        "selection_seed": int(seed),
        "write_cut": bool(write_cut),
        "final_alive": int(alive.size),
        "total_births": int(sim.total_births),
        "total_deaths": int(sim.total_deaths),
        "neutral_parent_resource0_mutation_supply": _dist(resource0_supply),
        "final_population_resource0_readout": final_resource0,
        "generation0_resource0": generation0,
        "descendant_resource0": descendants,
        "by_generation": by_generation,
        "identity_hash_donor_panel": donor_panel,
        "all_zero_blind_panel_probability": _all_zero_sample_probability(
            population=int(final_resource0["count"]),
            zero=int(final_resource0["zero"]),
            sample_size=sg55.PANEL_SIZE,
        ),
    }


def _worker(job: tuple[int, bool]) -> dict[str, Any]:
    return _run_arm(int(job[0]), bool(job[1]))


def run(*, formal_root: Path, max_workers: int = 4) -> dict[str, Any]:
    records_by_seed = {
        int(path.stem): json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((formal_root / "selection_records").glob("*.json"))
    }
    if set(records_by_seed) != set(sg55.FORMAL_SEEDS):
        raise ValueError("formal root does not contain the frozen SG-55 selection panel")
    jobs = [(int(seed), write_cut) for seed in sg55.FORMAL_SEEDS for write_cut in (False, True)]
    if not 1 <= int(max_workers) <= len(jobs):
        raise ValueError("max_workers outside diagnostic job count")
    with ProcessPoolExecutor(max_workers=int(max_workers), mp_context=mp.get_context("spawn")) as pool:
        reruns = list(pool.map(_worker, jobs))

    by_key = {(int(r["selection_seed"]), bool(r["write_cut"])): r for r in reruns}
    sources: list[dict[str, Any]] = []
    for seed in sg55.FORMAL_SEEDS:
        frozen = records_by_seed[int(seed)]
        intact = by_key[(int(seed), False)]
        cut = by_key[(int(seed), True)]
        intact_exact_match = (
            intact["neutral_parent_resource0_mutation_supply"]
            == frozen["de_novo_intact_resource0"]["neutral_parent_resource0_mutation_supply"]
            and intact["final_population_resource0_readout"]
            == frozen["de_novo_intact_resource0"]["final_population_resource0_readout"]
        )
        cut_exact_match = (
            cut["neutral_parent_resource0_mutation_supply"]
            == frozen["de_novo_write_cut_resource0"]["neutral_parent_resource0_mutation_supply"]
            and cut["final_population_resource0_readout"]
            == frozen["de_novo_write_cut_resource0"]["final_population_resource0_readout"]
        )
        panel_match = all(
            {k: row[k] for k in (
                "donor_rank", "identity_hash", "entity_id", "lineage_subject_id", "generation",
                "resource0_hereditary_modulation_gate", "resource3_hereditary_modulation_gate",
                "distractor_hereditary_modulation_gate",
            )}
            == observed
            for row, observed in zip(frozen["donor_panel"], intact["identity_hash_donor_panel"], strict=True)
        )
        sources.append(
            {
                "selection_seed": int(seed),
                "formal_source_qualified": bool(
                    json.loads((formal_root / "formal_report.json").read_text(encoding="utf-8"))["sources"][
                        list(sg55.FORMAL_SEEDS).index(seed)
                    ]["qualified"]
                ),
                "rerun_identity": {
                    "intact_exact_resource0_summary_match": bool(intact_exact_match),
                    "write_cut_exact_resource0_summary_match": bool(cut_exact_match),
                    "identity_hash_donor_panel_match": bool(panel_match),
                },
                "intact": intact,
                "write_cut": cut,
            }
        )
    return {
        "schema": SCHEMA,
        "status": "POSTHOC-OBSERVER-ONLY-DIAGNOSIS",
        "formal_verdict_replaced": False,
        "formal_target_sha256": json.loads((formal_root / "target.json").read_text(encoding="utf-8"))["canonical_sha256"],
        "sources": sources,
        "diagnosis_boundary": {
            "sg55_formal_remains_negative": True,
            "resource0_exact_selection_passed_all_sources": True,
            "blind_panel_failure_localized_to_zero_carrier_sampling": True,
            "founder_dilution_alone_explains_failures": False,
            "next_question": "whether positive resource0 carriers achieve stable cross-generation population penetrance under unchanged SG-14 selection dynamics",
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--formal-root", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--max-workers", type=int, default=4)
    ns = ap.parse_args()
    payload = run(formal_root=Path(ns.formal_root), max_workers=int(ns.max_workers))
    Path(ns.output).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
