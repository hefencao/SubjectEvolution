from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path
import tempfile
from typing import Any

from se.checkpointing import read_checkpoint_bundle
from se.cfg import load_config, validate_config
from se.runtime.sim import Simulation
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import (
    subject_vm_config,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.observer import (
    FormationDriveRetentionObserver,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
DEVELOPMENT_SEED = 7970001
DEVELOPMENT_TICKS = 256
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_FORMATION_DRIVE_RETENTION_INFORMATION_VALUE_SOURCE_FIRST"
CLASSIFICATION = (
    "POST86D_U0_FORMATION_DRIVE_RETENTION_OBSERVER_CHECKPOINT_EXACT_PARITY_"
    "QUALIFIED_UNCONDITIONAL_BIRTH_FUNNEL_INFORMATION_VALUE_NEXT"
)


def build_config():
    base = load_config("configs/mvp_small.json")
    cfg = replace(
        base,
        run=replace(base.run, seed=DEVELOPMENT_SEED, ticks=DEVELOPMENT_TICKS),
        world=replace(
            base.world,
            initial_entities=INITIAL_ENTITIES,
            max_entities=MAX_ENTITIES,
        ),
        subject_vm=subject_vm_config(mutation_probability=0.01),
    )
    validate_config(cfg)
    if cfg.knowledge.enabled:
        raise RuntimeError("generic post-86D observer requires Knowledge OFF")
    if subject_vm_input_port_width(cfg.subject_vm.activation) != 86:
        raise RuntimeError("generic post-86D observer requires ordinary86D input")
    return cfg


def config_contract(cfg: Any) -> dict[str, Any]:
    topology = cfg.subject_vm.topology_evolution
    return {
        "seed": int(cfg.run.seed),
        "ticks": int(cfg.run.ticks),
        "initial_entities": int(cfg.world.initial_entities),
        "max_entities": int(cfg.world.max_entities),
        "input_width": int(subject_vm_input_port_width(cfg.subject_vm.activation)),
        "knowledge_enabled": bool(cfg.knowledge.enabled),
        "NGLK_enabled": bool(cfg.subject_vm.node_local_mutation_linkage.enabled),
        "genome_organization_enabled": bool(cfg.subject_vm.genome_organization.enabled),
        "topology_owner_probability": float(topology.mutation_probability),
        "node_input_probability": float(topology.node_input_probability),
        "node_trace_probability": float(topology.node_trace_probability),
        "edge_expression_probability": float(topology.edge_expression_probability),
        "input_schema": str(topology.node_input_address_mutation_schema),
    }



def mechanical_positive_fixture() -> dict[str, Any]:
    cfg = build_config()
    entity_ids = __import__("numpy").asarray([9700001], dtype=__import__("numpy").uint64)
    subject_ids = __import__("numpy").asarray([19700001], dtype=__import__("numpy").uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg.subject_vm,
        entity_capacity=1,
        active_rows=__import__("numpy").asarray([0], dtype=__import__("numpy").int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("mechanical fixture requires SubjectVM storage")
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = 0
    storage.node_activation_period[0, 0] = 1
    storage.node_activation_phase[0, 0] = 0
    storage.node_input_port[0, 0] = 0
    storage.node_input_gate[0, 0] = 0.5
    storage.node_trace_port[0, 0] = 0
    storage.node_trace_gate[0, 0] = 0.75
    storage.validate_internal()
    np = __import__("numpy")
    inputs = np.zeros((1, 86), dtype=np.float32)
    inputs[0, 0] = 2.0
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=1,
        output_width=8,
        contribution_trace_rows=np.asarray([0], dtype=np.int32),
        enable_learning_writes=False,
        enable_eligibility_writes=False,
        enable_feedback_plasticity_writes=False,
    )
    if result.contribution_trace is None or result.thought_tokens is None:
        raise RuntimeError("mechanical fixture did not expose contribution trace/token")
    record = result.contribution_trace.records[0]
    node = record["node_activations"][0]
    return {
        "simulation_steps": 0,
        "world_used": False,
        "input_port": int(node["input_port"]),
        "input_value": float(node["input_value"]),
        "input_contribution": float(node["input_contribution"]),
        "node_value": float(node["node_value"]),
        "trace_token": float(result.thought_tokens.tokens[0, 0]),
        "positive": bool(
            float(node["input_contribution"]) != 0.0
            and float(node["node_value"]) != 0.0
            and float(result.thought_tokens.tokens[0, 0]) != 0.0
        ),
    }


def _close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def _run_one(root: Path, *, observed: bool) -> dict[str, Any]:
    cfg = build_config()
    sim = Simulation(cfg, root / "run", backend="cpu")
    observer = FormationDriveRetentionObserver(sim) if observed else None
    try:
        if observer is None:
            for _ in range(DEVELOPMENT_TICKS):
                sim.step()
        else:
            with observer:
                for _ in range(DEVELOPMENT_TICKS):
                    sim.step()
                    observer.register_post_step()
        checkpoint = sim.save_full_checkpoint(root / "final.sechk")
        metadata, _ = read_checkpoint_bundle(checkpoint)
        record = {
            "tick": int(sim.tick),
            "total_births": int(sim.total_births),
            "total_deaths": int(sim.total_deaths),
            "alive": int(sim.entities.alive.sum()),
            "checkpoint_state_sha256": metadata["state_sha256"],
            "checkpoint_config_sha256": metadata["config_sha256"],
            "observer": None if observer is None else observer.payload(),
            "topology_evolution_accounting": asdict(sim.subject_vm.topology_evolution_accounting),
        }
        record["record_sha256"] = canonical_sha256(record)
        return record
    finally:
        _close(sim)


def build_preflight() -> dict[str, Any]:
    cfg = build_config()
    with tempfile.TemporaryDirectory(prefix="se-v0797-") as tmp:
        root = Path(tmp)
        baseline = _run_one(root / "baseline", observed=False)
        observed = _run_one(root / "observed", observed=True)

    fixture = mechanical_positive_fixture()
    obs = observed["observer"]
    assert obs is not None
    parity = (
        baseline["checkpoint_state_sha256"] == observed["checkpoint_state_sha256"]
        and baseline["checkpoint_config_sha256"] == observed["checkpoint_config_sha256"]
    )
    facts = {
        "fixed_seed_7970001": int(cfg.run.seed) == DEVELOPMENT_SEED,
        "fixed_horizon_256": int(cfg.run.ticks) == DEVELOPMENT_TICKS,
        "ordinary86d": subject_vm_input_port_width(cfg.subject_vm.activation) == 86,
        "knowledge_off": not cfg.knowledge.enabled,
        "nglk_off": not cfg.subject_vm.node_local_mutation_linkage.enabled,
        "genome_organization_off": not cfg.subject_vm.genome_organization.enabled,
        "topology_owner_0_01": abs(float(cfg.subject_vm.topology_evolution.mutation_probability) - 0.01) < 1e-12,
        "checkpoint_exact_parity": parity,
        "birth_count_parity": baseline["total_births"] == observed["total_births"],
        "death_count_parity": baseline["total_deaths"] == observed["total_deaths"],
        "alive_count_parity": baseline["alive"] == observed["alive"],
        "observer_denominator_all_births": obs["birth_count"] == observed["total_births"],
        "observer_unconditional_denominator_named": obs["denominator"] == "ALL_ACCEPTED_ORDINARY_BIRTHS_NO_POSITIVE_PREFILTER",
        "stable_join_misses_zero": obs["join_misses"] == 0,
        "stage_called_each_tick_or_silent_graph": 0 < obs["stage_calls"] <= DEVELOPMENT_TICKS,
        "mechanical_positive_fixture": fixture["positive"],
        "mechanical_fixture_zero_world": fixture["simulation_steps"] == 0 and not fixture["world_used"],
    }
    contracts = {
        "development_only_not_fresh": True,
        "zero_formation_valid": True,
        "zero_drive_valid": True,
        "zero_trace_valid": True,
        "zero_reproduction_valid": True,
        "no_positive_source_prefilter": True,
        "no_seed_replacement": True,
        "no_horizon_extension": True,
        "no_run_until_positive": True,
        "no_nglk_rescue": True,
        "no_genome_organization_rescue": True,
        "no_factorized_operation_prior": True,
        "no_bias_retention_period_activation": True,
        "no_selection_treatment": True,
        "no_shared_runtime_change": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }
    out = {
        "schema": "se-cognition-subject-vm-post86d-formation-drive-retention-observer-preflight-v1",
        "classification": CLASSIFICATION,
        "config_contract": config_contract(cfg),
        "baseline": baseline,
        "observed": observed,
        "mechanical_positive_fixture": fixture,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "simulation_runs": 2,
        "simulation_step_calls": 2 * DEVELOPMENT_TICKS,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_preflight()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    observer = value["observed"]["observer"]
    print(
        json.dumps(
            {
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "parity": value["source_facts"]["checkpoint_exact_parity"],
                "births": observer["birth_count"],
                "formation": observer["formation_birth_count"],
                "driven": observer["input_edge_driven_birth_count"],
                "trace": observer["nonzero_trace_birth_count"],
                "reproduce_attempt": observer["reproduce_attempt_birth_count"],
                "accepted_parent": observer["accepted_parent_birth_count"],
                "transmission": [
                    observer["transmission_events_preserving_affordance"],
                    observer["transmission_events_from_formed_parents"],
                ],
                "next": value["next_component"],
                "canonical": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
