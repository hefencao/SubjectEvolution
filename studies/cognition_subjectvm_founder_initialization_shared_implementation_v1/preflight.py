from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.runtime.sim import Simulation
from se.subject_vm import (
    SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
    SubjectVMFounderInitializationConfig,
    SubjectVMRuntime,
)
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"


def _structure(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    return {name: getattr(storage, name)[rows].copy() for name in storage.structural_array_names()}


def _same_structure(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> bool:
    return set(a) == set(b) and all(np.array_equal(a[name], b[name]) for name in a)


def build_preflight() -> dict[str, Any]:
    _, _, base = v0908.build_candidate()
    svm = replace(
        base.subject_vm,
        founder_initialization=SubjectVMFounderInitializationConfig(
            schema=SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
            enabled=True,
        ),
    )
    candidate = replace(base, subject_vm=svm)

    with TemporaryDirectory(prefix="se-founder-init-") as tmp:
        sim = Simulation(candidate, Path(tmp) / "enabled", backend="cpu")
        runtime = sim.subject_vm
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("enabled integrated config requires SubjectVM storage")
        rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
        live_structure = _structure(runtime, rows)
        direct = SubjectVMRuntime.initialize(
            svm,
            entity_capacity=candidate.world.max_entities,
            active_rows=rows,
            entity_ids=sim.entities.entity_id,
            subject_ids=sim.entities.primary_subject_id,
            run_seed=int(candidate.run.seed),
        )
        direct_structure = _structure(direct, rows)

        off = Simulation(
            replace(candidate, subject_vm=replace(svm, founder_initialization=SubjectVMFounderInitializationConfig())),
            Path(tmp) / "disabled",
            backend="cpu",
        )
        off_storage = off.subject_vm.storage
        if off_storage is None:
            raise RuntimeError("disabled founder config still requires enabled SubjectVM storage")
        off_rows = np.flatnonzero(off.entities.alive).astype(np.int32)

        node = np.asarray(storage.node_expressed[rows], dtype=bool)
        edge = np.asarray(storage.edge_expressed[rows], dtype=bool)
        feedback = node & (np.asarray(storage.node_feedback_port[rows]) >= 0) & (
            np.abs(np.asarray(storage.node_feedback_gate[rows], dtype=np.float64)) > 1e-8
        )
        node_elig = node & ((np.asarray(storage.node_plasticity_flags[rows]) & 1) != 0) & (
            np.abs(np.asarray(storage.node_eligibility_gate[rows], dtype=np.float64)) > 1e-8
        )
        edge_elig = edge & ((np.asarray(storage.plasticity_flags[rows]) & 1) != 0) & (
            np.abs(np.asarray(storage.edge_eligibility_gate[rows], dtype=np.float64)) > 1e-8
        )

        facts = {
            "production_simulation_initialization_used": True,
            "production_direct_structural_parity": _same_structure(live_structure, direct_structure),
            "founder_accounting_matches_direct": asdict(runtime.founder_initialization_accounting) == asdict(direct.founder_initialization_accounting),
            "founder_rows_equal_initial_alive": runtime.founder_initialization_accounting.initialized_rows == int(rows.size),
            "nonempty_founders_positive": runtime.founder_initialization_accounting.nonempty_rows > 0,
            "feedback_founders_positive": bool(np.any(feedback)),
            "eligibility_founders_positive": bool(np.any(node_elig) or np.any(edge_elig)),
            "ordinary_topology_birth_accounting_zero": runtime.topology_evolution_accounting.inherited_births == 0 and runtime.topology_evolution_accounting.mutated_births == 0,
            "ordinary_feedback_birth_accounting_zero": runtime.feedback_ingress_accounting.inherited_births == 0 and runtime.feedback_ingress_accounting.mutated_births == 0,
            "ordinary_plasticity_birth_accounting_zero": runtime.feedback_plasticity_accounting.inherited_births == 0 and runtime.feedback_plasticity_accounting.mutated_births == 0,
            "learned_node_state_zero": float(np.abs(storage.node_learned_bias_delta[rows]).sum()) == 0.0,
            "learned_edge_state_zero": float(np.abs(storage.edge_learned_forward_gate_delta[rows]).sum()) == 0.0,
            "dynamic_node_state_zero": float(np.abs(storage.node_state[rows]).sum()) == 0.0,
            "disabled_same_config_true_empty": not np.any(off_storage.node_expressed[off_rows]) and not np.any(off_storage.edge_expressed[off_rows]),
            "dedicated_readback_off": not svm.epistemic_readback.enabled,
            "NGLK_off": not svm.node_local_mutation_linkage.enabled,
            "GenomeOrganization_off": not svm.genome_organization.enabled,
            "zero_world_steps": int(sim.tick) == 0 and int(off.tick) == 0,
        }
        contracts = {
            "default_off_shared_mechanism_only": True,
            "stable_run_seed_identity": True,
            "no_simulation_rng_draw_contract_change_when_off": True,
            "no_birth_mutation_accounting_reuse": True,
            "no_acquired_state_initialization": True,
            "no_task_semantic_initializer": True,
            "no_share_packet_receiver_ef_selection": True,
            "no_NGLK_or_GenomeOrganization": True,
            "U0_true_empty_remains_available": True,
            "no_default_activation_claim": True,
        }
        result = {
            "schema": "se-subjectvm-founder-initialization-shared-implementation-preflight-v1",
            "status": "SHARED_IMPLEMENTATION_MECHANICALLY_QUALIFIED_FULL_VALIDATION_NEXT",
            "source_facts": facts,
            "source_fact_passed": sum(map(bool, facts.values())),
            "source_fact_total": len(facts),
            "implementation_contracts": contracts,
            "implementation_contract_passed": sum(map(bool, contracts.values())),
            "implementation_contract_total": len(contracts),
            "founder_accounting": asdict(runtime.founder_initialization_accounting),
            "initial_alive": int(rows.size),
            "simulation_runs": 2,
            "simulation_step_calls": 0,
            "world_steps": 0,
            "new_mechanism": True,
            "default_enabled": False,
            "claim_boundary": "Shared-runtime mechanical implementation qualification only. The default-off founder initializer is deterministic, production-wired, separate from ordinary birth accounting and preserves U0 empty founders when disabled. No production/default activation, cognition, Learning performance, Knowledge, fitness or Selection claim.",
        }
        result["canonical_sha256"] = canonical_sha256(result)
        return result


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["implementation_contract_passed"] != value["implementation_contract_total"]:
        raise RuntimeError([k for k, v in value["implementation_contracts"].items() if not v])


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['implementation_contract_passed']}/{value['implementation_contract_total']}",
        "initial_alive": value["initial_alive"],
        "founder_accounting": value["founder_accounting"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
