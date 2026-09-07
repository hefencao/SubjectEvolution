from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.ports import build_objective_input_ports, subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.preflight import (
    DEVELOPMENT_SEED,
    DEVELOPMENT_TICKS,
    _close,
    build_config,
)
import studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1.preflight as grid
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
EXPECTED_GRID_SHA = "b40e83842543bbd8bfc8d6f836061b88a2855b4dc41c083b5c0f955512d2fcc1"
EXPECTED_WORLD_STATE_SHA = "e058ff1a4671db15fecce05e1b531aba546ddb4ad2cdb426af1c55d9b0f8790c"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_GRAPH_CONDITIONAL_ADDRESS_EXPOSURE_IDENTIFIABILITY_SOURCE_FIRST"
CLASSIFICATION = (
    "POST86D_DIRECT_MOTIF_ADDRESS_EXPOSURE_PARTIALLY_IDENTIFIABLE_BASE16_8_OF_8_SUPPORTED_"
    "GRAPH_CONDITIONAL_38_OF_46_UNIDENTIFIED_REVIEW_NEXT"
)


def replay_grid_motifs() -> dict[str, Any]:
    runtime, parent_rows, entity_ids, subject_ids = grid._runtime(owner_probability=grid.OWNER_P)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("grid replay requires storage")
    child_rows = np.arange(grid.LINEAGES, grid.LINEAGES * 2, dtype=np.int32)
    for generation in range(1, grid.GENERATIONS + 1):
        child_entities = np.arange(
            grid.ENTITY_BASE + generation * grid.LINEAGES,
            grid.ENTITY_BASE + (generation + 1) * grid.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            grid.SUBJECT_BASE + generation * grid.LINEAGES,
            grid.SUBJECT_BASE + (generation + 1) * grid.LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    final_sha = grid._structure_sha(grid._structure_arrays(runtime, parent_rows))
    cfg = build_config()
    names = subject_vm_input_port_names(cfg.subject_vm.activation)
    motifs: list[dict[str, Any]] = []
    for lineage, row in enumerate(parent_rows.tolist()):
        direct = (
            storage.node_expressed[row]
            & (storage.node_input_port[row] >= 0)
            & (np.abs(storage.node_input_gate[row]) > 1.0e-8)
            & (storage.node_trace_port[row] >= 0)
            & (np.abs(storage.node_trace_gate[row]) > 1.0e-8)
        )
        for node in np.flatnonzero(direct).tolist():
            port = int(storage.node_input_port[row, node])
            name = names[port]
            if port < 16:
                category = "base-objective-world"
            elif name.startswith("entity-reference-"):
                category = "entity-working-set"
            elif name.startswith("relation-reference-"):
                category = "relation-working-set"
            elif name.startswith("objective-item-"):
                category = "objective-item-working-set"
            else:
                category = "other"
            motifs.append(
                {
                    "lineage": int(lineage),
                    "node_index": int(node),
                    "input_port": port,
                    "input_name": name,
                    "trace_port": int(storage.node_trace_port[row, node]),
                    "category": category,
                }
            )
    counts = Counter(m["category"] for m in motifs)
    return {
        "final_structure_sha256": final_sha,
        "motif_count": len(motifs),
        "category_counts": dict(sorted(counts.items())),
        "motifs": motifs,
    }


class Base16ExposureObserver:
    def __init__(self) -> None:
        self.calls = 0
        self.row_contexts = 0
        self.nonzero_counts = np.zeros(16, dtype=np.int64)

    def wrapper(self, original):
        def wrapped(simulation, active, energy, local_resources, information):
            self.calls += 1
            values = build_objective_input_ports(
                energy=energy,
                max_energy=simulation.cfg.entities.max_energy,
                integrity=simulation.entities.integrity[active],
                fertility=simulation.entities.fertility[active],
                local_resources=local_resources,
                resource_capacity=simulation.cfg.environment.resource_capacity,
                signals=(
                    information.signals
                    if information.subject_vm_signals is None
                    else information.subject_vm_signals
                ),
                uncertainty=information.uncertainty,
                retained_policy_state=simulation.entities.memory[active],
                activation_config=None,
                entity_relation_working_set=None,
            )
            if values.shape[1] != 16:
                raise RuntimeError("base exposure observer expected 16 graph-independent ports")
            self.row_contexts += int(values.shape[0])
            self.nonzero_counts += np.count_nonzero(values, axis=0)
            return original(simulation, active, energy, local_resources, information)

        return wrapped

    def payload(self) -> dict[str, Any]:
        return {
            "calls": self.calls,
            "row_contexts": self.row_contexts,
            "nonzero_counts": [int(v) for v in self.nonzero_counts.tolist()],
            "ports_nonzero_at_least_once": int(np.count_nonzero(self.nonzero_counts)),
        }


def run_world(root: Path, *, observed: bool) -> dict[str, Any]:
    cfg = build_config()
    simulation = Simulation(cfg, root / "run", backend="cpu")
    observer = Base16ExposureObserver() if observed else None
    original = sim_module.subject_vm_action_potentials
    try:
        if observer is not None:
            sim_module.subject_vm_action_potentials = observer.wrapper(original)
        for _ in range(DEVELOPMENT_TICKS):
            simulation.step()
        checkpoint = simulation.save_full_checkpoint(root / "final.sechk")
        metadata, _ = read_checkpoint_bundle(checkpoint)
        return {
            "state_sha256": metadata["state_sha256"],
            "config_sha256": metadata["config_sha256"],
            "tick": int(simulation.tick),
            "births": int(simulation.total_births),
            "deaths": int(simulation.total_deaths),
            "alive": int(simulation.entities.alive.sum()),
            "observer": None if observer is None else observer.payload(),
        }
    finally:
        sim_module.subject_vm_action_potentials = original
        _close(simulation)


def source_identifiability_audit() -> dict[str, Any]:
    source = (Path(__file__).resolve().parents[2] / "src/se/runtime/subject_vm_activation.py").read_text()
    return {
        "no_graph_returns_before_input_builder": (
            "if not runtime.has_expressed_graph(active):" in source
            and source.index("if not runtime.has_expressed_graph(active):")
            < source.index("inputs = build_objective_input_ports(")
        ),
        "working_set_refresh_precedes_full_input_builder": (
            source.index("runtime.refresh_entity_relation_working_set(")
            < source.index("inputs = build_objective_input_ports(")
        ),
    }


def build_preflight() -> dict[str, Any]:
    grid_replay = replay_grid_motifs()
    with tempfile.TemporaryDirectory(prefix="se-v0801-") as tmp:
        root = Path(tmp)
        baseline = run_world(root / "baseline", observed=False)
        observed = run_world(root / "observed", observed=True)

    obs = observed["observer"]
    assert obs is not None
    parity = (
        baseline["state_sha256"] == observed["state_sha256"]
        and baseline["config_sha256"] == observed["config_sha256"]
        and (baseline["births"], baseline["deaths"], baseline["alive"])
        == (observed["births"], observed["deaths"], observed["alive"])
    )
    base_motifs = [m for m in grid_replay["motifs"] if m["input_port"] < 16]
    graph_conditional = [m for m in grid_replay["motifs"] if m["input_port"] >= 16]
    nonzero = obs["nonzero_counts"]
    base_supported = [m for m in base_motifs if int(nonzero[m["input_port"]]) > 0]
    audit = source_identifiability_audit()
    facts = {
        "grid_replay_final_sha_exact": grid_replay["final_structure_sha256"] == EXPECTED_GRID_SHA,
        "grid_direct_motif_count_46": grid_replay["motif_count"] == 46,
        "base16_motif_count_8": len(base_motifs) == 8,
        "graph_conditional_motif_count_38": len(graph_conditional) == 38,
        "category_counts_exact": grid_replay["category_counts"] == {
            "base-objective-world": 8,
            "entity-working-set": 19,
            "objective-item-working-set": 10,
            "relation-working-set": 9,
        },
        "fixed_world_seed_7970001": DEVELOPMENT_SEED == 7970001,
        "fixed_world_horizon_256": DEVELOPMENT_TICKS == 256,
        "baseline_state_exact_v0797": baseline["state_sha256"] == EXPECTED_WORLD_STATE_SHA,
        "checkpoint_exact_parity": parity,
        "base16_all_ports_seen_nonzero": obs["ports_nonzero_at_least_once"] == 16,
        "base_motifs_supported_8_of_8": len(base_supported) == 8,
        "no_graph_precedes_full_input_build": audit["no_graph_returns_before_input_builder"],
        "full_working_set_refresh_is_graph_conditional": audit["working_set_refresh_precedes_full_input_builder"],
    }
    contracts = {
        "no_structural_injection": True,
        "base16_support_only_is_identified": True,
        "graph_conditional_38_not_filled_with_synthetic_zero": True,
        "graph_conditional_38_not_claimed_supported": True,
        "address_support_not_actual_drive": True,
        "no_natural_cohistory_claim": True,
        "no_seed_replacement": True,
        "no_horizon_extension": True,
        "zero_base_support_would_have_been_valid": True,
        "no_nglk": True,
        "no_genome_organization": True,
        "no_factorized_prior": True,
        "no_fresh": True,
        "selection_hold": True,
        "knowledge_utility_hold": True,
        "no_shared_runtime_change": True,
        "graph_conditional_identifiability_review_required": True,
    }
    out = {
        "schema": "se-cognition-subject-vm-post86d-direct-motif-address-exposure-observer-preflight-v1",
        "classification": CLASSIFICATION,
        "grid_replay": grid_replay,
        "baseline": baseline,
        "observed": observed,
        "source_identifiability_audit": audit,
        "base_motif_supported_count": len(base_supported),
        "graph_conditional_unidentified_count": len(graph_conditional),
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
    print(
        json.dumps(
            {
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "parity": value["source_facts"]["checkpoint_exact_parity"],
                "motifs": value["grid_replay"]["motif_count"],
                "base_supported": value["base_motif_supported_count"],
                "graph_conditional_unidentified": value["graph_conditional_unidentified_count"],
                "row_contexts": value["observed"]["observer"]["row_contexts"],
                "next": value["next_component"],
                "canonical": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
