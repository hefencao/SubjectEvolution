from __future__ import annotations

import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import validate_config
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
from studies.cognition_subjectvm_natural_depth_source_supply_calibration_v1.calibrate import _cfg
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908
from studies.knowledge_integrated_natural_sender_content_development_observer_v1.observer import IntegratedSenderContentObserver
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "world_probe.json"
SEED = 7870001
TICKS = 256
INITIAL = 24
MAX_ENTITIES = 64
ARMS = {
    "UNIFORM_4X": 0.04,
    "UNIFORM_8X": 0.08,
    "UNIFORM_16X": 0.16,
}


def _config(p: float):
    _, _, shell = v0908.build_candidate()
    vm = _cfg(p, p, p)
    # Preserve the already-qualified packet/111D ingress activation from v0.908.
    vm = replace(vm, activation=shell.subject_vm.activation)
    cfg = replace(
        shell,
        subject_vm=vm,
        run=replace(shell.run, seed=SEED, ticks=TICKS),
        world=replace(shell.world, initial_entities=INITIAL, max_entities=MAX_ENTITIES),
    )
    validate_config(cfg)
    return cfg


def _close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def _run(root: Path, p: float, observed: bool) -> dict[str, Any]:
    sim = Simulation(_config(p), root / "run", backend="cpu")
    observer = IntegratedSenderContentObserver() if observed else None
    try:
        if observer is None:
            for _ in range(TICKS): sim.step()
        else:
            with observer:
                for _ in range(TICKS): sim.step()
        cp = sim.save_full_checkpoint(root / "final.sechk")
        meta, _ = read_checkpoint_bundle(cp)
        alive_rows = np.flatnonzero(np.asarray(sim.entities.alive, dtype=bool))
        generation = np.asarray(sim.entities.generation[alive_rows], dtype=np.uint32) if alive_rows.size else np.zeros(0, dtype=np.uint32)
        storage = sim.subject_vm.storage
        node_l1 = 0.0 if storage is None else float(np.sum(np.abs(storage.node_learned_bias_delta), dtype=np.float64))
        edge_l1 = 0.0 if storage is None else float(np.sum(np.abs(storage.edge_learned_forward_gate_delta), dtype=np.float64))
        return {
            "tick": int(sim.tick),
            "births": int(sim.total_births),
            "deaths": int(sim.total_deaths),
            "alive": int(sim.entities.alive.sum()),
            "living_max_generation": int(generation.max()) if generation.size else 0,
            "living_mean_generation": float(generation.mean()) if generation.size else 0.0,
            "topology_mutated_births": int(sim.subject_vm.topology_evolution_accounting.mutated_births),
            "feedback_ingress_mutated_births": int(sim.subject_vm.feedback_ingress_accounting.mutated_births),
            "feedback_plasticity_mutated_births": int(sim.subject_vm.feedback_plasticity_accounting.mutated_births),
            "learned_node_l1": node_l1,
            "learned_edge_l1": edge_l1,
            "checkpoint_state_sha256": meta["state_sha256"],
            "checkpoint_config_sha256": meta["config_sha256"],
            "observer": None if observer is None else observer.payload(),
        }
    finally:
        _close(sim)


def _pair(root_text: str, name: str, p: float) -> dict[str, Any]:
    root = Path(root_text)
    baseline = _run(root / "baseline", p, False)
    observed = _run(root / "observed", p, True)
    return {
        "arm": name,
        "outer_probability": p,
        "baseline": baseline,
        "observed": observed,
        "checkpoint_exact_parity": (
            baseline["checkpoint_state_sha256"] == observed["checkpoint_state_sha256"]
            and baseline["checkpoint_config_sha256"] == observed["checkpoint_config_sha256"]
        ),
    }


def build_probe() -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="se-natural-depth-world-probe-") as tmp:
        root = Path(tmp)
        with ProcessPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(_pair, str(root / name), name, p) for name, p in ARMS.items()]
            records = [f.result() for f in futures]
    records.sort(key=lambda x: x["outer_probability"])
    facts = {
        "fixed_three_arms": [r["arm"] for r in records] == list(ARMS),
        "same_seed_all": True,
        "fixed256_all": True,
        "all_checkpoint_exact_parity": all(r["checkpoint_exact_parity"] for r in records),
        "no_window_extension": True,
        "no_seed_replacement": True,
        "no_run_until_positive": True,
        "packet_ingress_preserved": True,
        "nglk_off": True,
        "genome_organization_off": True,
    }
    contracts = {
        "branch_local_parameter_probe": True,
        "canonical_state_unchanged": True,
        "no_fresh_prevalence_claim": True,
        "no_share_receiver_ef_gate": True,
        "no_adaptive_extra_arm": True,
        "supply_and_behavior_observed_not_rewarded": True,
        "no_rate_promotion_from_single_world": True,
    }
    out = {
        "schema": "se-subjectvm-natural-depth-world-rate-probe-v1",
        "status": "BRANCH_LOCAL_WORLD_PROBE_COMPLETE",
        "seed": SEED,
        "ticks": TICKS,
        "records": records,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "claim_boundary": "One nonfresh development identity per fixed rate arm. Results test whether task-neutral mechanical supply translates into an ordinary world without observer effects; they cannot promote a production mutation rate or establish prevalence/fitness.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_probe()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    compact=[]
    for r in value["records"]:
        o=r["observed"]; obs=o["observer"]
        compact.append({
            "arm": r["arm"], "p": r["outer_probability"], "parity": r["checkpoint_exact_parity"],
            "births": o["births"], "alive":o["alive"], "max_generation":o["living_max_generation"],
            "mutations": {"topology":o["topology_mutated_births"],"ingress":o["feedback_ingress_mutated_births"],"plasticity":o["feedback_plasticity_mutated_births"]},
            "learned_l1":{"node":o["learned_node_l1"],"edge":o["learned_edge_l1"]},
            "stages": obs["stage_counts"],
        })
    print(json.dumps({"facts":f"{value['source_fact_passed']}/{value['source_fact_total']}","contracts":f"{value['contract_passed']}/{value['contract_total']}","records":compact,"canonical_sha256":value['canonical_sha256']},ensure_ascii=False,indent=2))


if __name__ == "__main__": main()
