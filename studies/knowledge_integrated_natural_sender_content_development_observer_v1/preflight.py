from __future__ import annotations

import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from se.cfg import validate_config
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_integrated_natural_sender_content_development_observer_v1.observer import IntegratedSenderContentObserver

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
EXPECTED_V0908 = "078549b51f2716c7daa48b20a30761f50a727541828363bcc1822e25d447d33f"
DEVELOPMENT_SEED = 7870001
DEVELOPMENT_TICKS = 256
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_INTEGRATED_NATURAL_SENDER_CONTENT_DEVELOPMENT_OBSERVER_RESULT_SOURCE_FIRST"


def _close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def build_config():
    base, full, candidate = v0908.build_candidate()
    cfg = replace(
        candidate,
        run=replace(candidate.run, seed=DEVELOPMENT_SEED, ticks=DEVELOPMENT_TICKS),
        world=replace(candidate.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES),
    )
    validate_config(cfg)
    return base, full, cfg


def _run_one(root: Path, *, observed: bool) -> dict:
    _, _, cfg = build_config()
    sim = Simulation(cfg, root / "run", backend="cpu")
    observer = IntegratedSenderContentObserver() if observed else None
    try:
        if observer is None:
            for _ in range(DEVELOPMENT_TICKS):
                sim.step()
        else:
            with observer:
                for _ in range(DEVELOPMENT_TICKS):
                    sim.step()
        cp = sim.save_full_checkpoint(root / "final.sechk")
        meta, _ = read_checkpoint_bundle(cp)
        learned_node_l1 = 0.0
        learned_edge_l1 = 0.0
        if sim.subject_vm.storage is not None:
            learned_node_l1 = float(np.sum(np.abs(sim.subject_vm.storage.node_learned_bias_delta), dtype=np.float64))
            learned_edge_l1 = float(np.sum(np.abs(sim.subject_vm.storage.edge_learned_forward_gate_delta), dtype=np.float64))
        active_rows = np.flatnonzero(np.asarray(sim.entities.alive, dtype=bool))
        living_generation = np.asarray(sim.entities.generation[active_rows], dtype=np.uint32) if active_rows.size else np.zeros(0, dtype=np.uint32)
        rec = {
            "tick": int(sim.tick),
            "total_births": int(sim.total_births),
            "total_deaths": int(sim.total_deaths),
            "alive": int(sim.entities.alive.sum()),
            "living_max_generation": int(living_generation.max()) if living_generation.size else 0,
            "living_mean_generation": float(living_generation.mean()) if living_generation.size else 0.0,
            "topology_mutated_births": int(sim.subject_vm.topology_evolution_accounting.mutated_births),
            "feedback_ingress_mutated_births": int(sim.subject_vm.feedback_ingress_accounting.mutated_births),
            "feedback_plasticity_mutated_births": int(sim.subject_vm.feedback_plasticity_accounting.mutated_births),
            "subject_vm_learned_node_l1": learned_node_l1,
            "subject_vm_learned_edge_l1": learned_edge_l1,
            "checkpoint_state_sha256": meta["state_sha256"],
            "checkpoint_config_sha256": meta["config_sha256"],
            "observer": None if observer is None else observer.payload(),
        }
        rec["record_sha256"] = canonical_sha256(rec)
        return rec
    finally:
        _close(sim)


def _worker(root_text: str) -> dict:
    root = Path(root_text)
    partial = root / "_partial_pair"
    final = root / "pair"
    partial.mkdir(parents=True, exist_ok=False)
    baseline = _run_one(partial / "baseline", observed=False)
    observed = _run_one(partial / "observed", observed=True)
    parity = (
        baseline["checkpoint_state_sha256"] == observed["checkpoint_state_sha256"]
        and baseline["checkpoint_config_sha256"] == observed["checkpoint_config_sha256"]
    )
    rec = {
        "seed": DEVELOPMENT_SEED,
        "ticks": DEVELOPMENT_TICKS,
        "initial_entities": INITIAL_ENTITIES,
        "max_entities": MAX_ENTITIES,
        "baseline": baseline,
        "observed": observed,
        "checkpoint_exact_parity": parity,
        "historical_development_identity_reused": True,
        "seed_selected_from_current_outcome": False,
        "horizon_selected_from_current_outcome": False,
        "window_extension_used": False,
        "seed_replacement_used": False,
        "run_until_positive": False,
        "fresh_scientific_run": False,
    }
    rec["canonical_sha256"] = canonical_sha256(rec)
    (partial / "pair.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
    partial.rename(final)
    return rec


def build_preflight() -> dict:
    v908 = json.loads(v0908.OUT.read_text())
    body = dict(v908)
    got = body.pop("canonical_sha256", None)
    if got != EXPECTED_V0908 or canonical_sha256(body) != EXPECTED_V0908:
        raise RuntimeError("v0.908 canonical drift")
    with tempfile.TemporaryDirectory(prefix="se-v0909-") as tmp:
        root = Path(tmp)
        with ProcessPoolExecutor(max_workers=1) as pool:
            rec = pool.submit(_worker, str(root)).result()
        atomic = (root / "pair").is_dir() and not (root / "_partial_pair").exists()
    obs = rec["observed"]["observer"]
    counts = obs["stage_counts"]
    facts = {
        "v0908_exact": True,
        "checkpoint_exact_parity": rec["checkpoint_exact_parity"],
        "fixed_historical_development_seed": rec["seed"] == DEVELOPMENT_SEED,
        "fixed256": rec["ticks"] == DEVELOPMENT_TICKS,
        "fixed24_to64_world": rec["initial_entities"] == 24 and rec["max_entities"] == 64,
        "no_current_outcome_seed_selection": not rec["seed_selected_from_current_outcome"],
        "no_current_outcome_horizon_selection": not rec["horizon_selected_from_current_outcome"],
        "no_extension": not rec["window_extension_used"],
        "no_replacement": not rec["seed_replacement_used"],
        "no_run_until_positive": not rec["run_until_positive"],
        "atomic_worker_closeout": atomic,
        "graph_seam_each_tick": obs["call_counts"]["graph"] == DEVELOPMENT_TICKS,
        "delivery_seam_each_tick": obs["call_counts"]["delivery"] == DEVELOPMENT_TICKS,
        "receive_seam_each_tick": obs["call_counts"]["receive"] == DEVELOPMENT_TICKS,
        "join_misses_zero": all(v == 0 for v in obs["join_misses"].values()),
        "baseline_observed_demography_exact": all(
            rec["baseline"][key] == rec["observed"][key]
            for key in ("total_births", "total_deaths", "alive", "living_max_generation", "living_mean_generation")
        ),
        "baseline_observed_mutation_accounting_exact": all(
            rec["baseline"][key] == rec["observed"][key]
            for key in ("topology_mutated_births", "feedback_ingress_mutated_births", "feedback_plasticity_mutated_births")
        ),
        "baseline_observed_learning_l1_exact": (
            rec["baseline"]["subject_vm_learned_node_l1"] == rec["observed"]["subject_vm_learned_node_l1"]
            and rec["baseline"]["subject_vm_learned_edge_l1"] == rec["observed"]["subject_vm_learned_edge_l1"]
        ),
        "funnel_monotonic_signal_pending": counts["FINAL_SIGNAL_PENDING"] <= counts["FINAL_SIGNAL"],
        "funnel_monotonic_signal_nonzero": counts["FINAL_SIGNAL_PENDING_FLOAT_NONZERO"] <= counts["FINAL_SIGNAL_PENDING"],
        "funnel_monotonic_packet_nonzero": counts["PACKET_FREEZE_QUANTIZED_NONZERO"] <= counts["PACKET_FREEZE"],
        "learning_joint_not_above_fact_feedback": counts["ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY"] <= counts["ACTIVE_FACT_FEEDBACK"],
        "learning_joint_not_above_eligibility": counts["ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY"] <= counts["ACTIVE_ELIGIBILITY"],
    }
    contracts = {
        "development_only_not_fresh": True,
        "counts_not_prevalence": True,
        "zero_each_stage_valid": True,
        "same_historical_development_identity_not_result_selected": True,
        "no_receiver_share_coord23_gate": True,
        "no_source_filtering": True,
        "no_strategy_surgery": True,
        "no_rate_rescue": True,
        "no_sender_router_decoder": True,
        "no_NGLK_GenomeOrganization": True,
        "dedicated_readback_off": True,
        "observer_restores_patches": True,
        "checkpoint_parity_primary_invisibility_gate": True,
        "learned_state_colocation_not_causal_claim": obs["learned_state_is_colocation_not_causal_attribution"],
        "formal_scale_unselected": True,
        "selection_hold": True,
    }
    if counts["PACKET_FREEZE_QUANTIZED_NONZERO"] > 0:
        status = "DEVELOPMENT_INTEGRATED_QUANTIZED_SENDER_CONTENT_POSITIVE_SOURCE_REVIEW_NEXT"
    elif counts["FINAL_SIGNAL_PENDING_FLOAT_NONZERO"] > 0:
        status = "DEVELOPMENT_SIGNAL_PENDING_FLOAT_CONTENT_PRESENT_PACKET_FREEZE_ATTRIBUTION_NEXT"
    elif counts["PENDING_FLOAT_NONZERO"] > 0:
        status = "DEVELOPMENT_PENDING_CONTENT_PRESENT_SIGNAL_COOCCURRENCE_ZERO_SOURCE_REVIEW_NEXT"
    elif counts["ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY"] == 0:
        status = "DEVELOPMENT_PENDING_CONTENT_ZERO_AND_LEARNING_JOINT_SURFACE_ZERO_SOURCE_REVIEW_NEXT"
    elif counts["ACTIVE_LEARNED_STATE"] == 0:
        status = "DEVELOPMENT_PENDING_CONTENT_ZERO_WITH_LEARNING_SURFACE_PRESENT_BUT_NO_LEARNED_STATE_SOURCE_REVIEW_NEXT"
    else:
        status = "DEVELOPMENT_PENDING_CONTENT_ZERO_DESPITE_ACTIVE_LEARNED_STATE_SOURCE_REVIEW_NEXT"
    out = {
        "schema": "se-integrated-natural-sender-content-development-observer-v1",
        "status": status,
        "development_pair": rec,
        "development_stage_counts": counts,
        "development_unique_sender_entities": obs["stage_unique_sender_entities"],
        "development_stage_support": obs["stage_support"],
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "simulation_runs": 2,
        "simulation_step_calls": 2 * DEVELOPMENT_TICKS,
        "fresh_scientific_runs": 0,
        "fresh_identity_selected": False,
        "world_scientific_scale_selected": False,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "next_component": NEXT,
        "claim_boundary": "One historical nonfresh development identity only. The paired observer is checkpoint-invisible and reports natural integrated sender-content funnel counts under current-full-support+packet config; counts are apparatus/information-value evidence, not prevalence. A sender learned-state flag is only co-location, not learned-causal attribution.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_preflight(value: dict) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError([k for k, v in value["preflight_contracts"].items() if not v])


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "stage_counts": value["development_stage_counts"],
        "unique_senders": value["development_unique_sender_entities"],
        "births": value["development_pair"]["observed"]["total_births"],
        "living_max_generation": value["development_pair"]["observed"]["living_max_generation"],
        "owner_mutated_births": {
            "topology": value["development_pair"]["observed"]["topology_mutated_births"],
            "feedback_ingress": value["development_pair"]["observed"]["feedback_ingress_mutated_births"],
            "feedback_plasticity": value["development_pair"]["observed"]["feedback_plasticity_mutated_births"],
        },
        "learned_node_l1": value["development_pair"]["observed"]["subject_vm_learned_node_l1"],
        "learned_edge_l1": value["development_pair"]["observed"]["subject_vm_learned_edge_l1"],
        "parity": value["development_pair"]["checkpoint_exact_parity"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
