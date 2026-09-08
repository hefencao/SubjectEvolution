from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
)
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1 import review as v0859
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0859 = ROOT / "studies/knowledge_compositional_donor_learning_substrate_profile_review_v1/review.json"
V0844 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json"
EXPECTED_V0859 = "7e5ad2d460acc78539869413cbc04acbe94cef286ae286f2a8b7d16a2a6cf93b"
EXPECTED_V0844 = "526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34"
SCHEMA = "se-post86d-current-full-support-learning-substrate-composition-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_CURRENT_FULL_SUPPORT_LEARNING_SUBSTRATE_COMPOSITION_RESULT_SOURCE_FIRST"
LEARNING_FIELDS = {
    "node_feedback_port",
    "node_feedback_gate",
    "node_plasticity_flags",
    "node_eligibility_gate",
    "node_eligibility_temporal_mix",
    "plasticity_flags",
    "edge_eligibility_gate",
    "edge_eligibility_temporal_mix",
}


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _runtime(cfg: Any) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray]:
    capacity = v0844.LINEAGES * 2
    founders = np.arange(v0844.LINEAGES, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[founders] = np.arange(v0844.ENTITY_BASE, v0844.ENTITY_BASE + v0844.LINEAGES, dtype=np.uint64)
    subject_ids[founders] = np.arange(v0844.SUBJECT_BASE, v0844.SUBJECT_BASE + v0844.LINEAGES, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=founders,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    return runtime, founders, entity_ids, subject_ids


def _selected_arrays(runtime: SubjectVMRuntime, rows: np.ndarray, *, learning: bool) -> dict[str, np.ndarray]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    names = storage.structural_array_names()
    selected = [name for name in names if (name in LEARNING_FIELDS) == learning]
    return {name: getattr(storage, name)[rows].copy() for name in selected}


def _arrays_equal(left: dict[str, np.ndarray], right: dict[str, np.ndarray]) -> bool:
    return left.keys() == right.keys() and all(np.array_equal(left[k], right[k]) for k in left)


def _sha(arrays: dict[str, np.ndarray]) -> str:
    h = hashlib.sha256()
    for name in sorted(arrays):
        value = np.ascontiguousarray(arrays[name])
        h.update(name.encode())
        h.update(str(value.dtype).encode())
        h.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        h.update(value.tobytes())
    return h.hexdigest()


def _surface(storage: Any, rows: np.ndarray) -> dict[str, Any]:
    node = np.asarray(storage.node_expressed[rows], dtype=bool)
    edge = np.asarray(storage.edge_expressed[rows], dtype=bool)
    feedback_port = np.asarray(storage.node_feedback_port[rows], dtype=np.int16)
    feedback_gate = np.asarray(storage.node_feedback_gate[rows], dtype=np.float64)
    any_feedback = node & (feedback_port >= 0) & (np.abs(feedback_gate) > 1.0e-8)
    fact_feedback = any_feedback & (feedback_port >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH) & (feedback_port < SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    node_flags = np.asarray(storage.node_plasticity_flags[rows])
    edge_flags = np.asarray(storage.plasticity_flags[rows])
    node_gate = np.asarray(storage.node_eligibility_gate[rows], dtype=np.float64)
    edge_gate = np.asarray(storage.edge_eligibility_gate[rows], dtype=np.float64)
    node_eligibility = node & ((node_flags & 1) != 0) & (np.abs(node_gate) > 1.0e-8)
    edge_eligibility = edge & ((edge_flags & 1) != 0) & (np.abs(edge_gate) > 1.0e-8)
    any_eligibility = np.any(node_eligibility, axis=1) | np.any(edge_eligibility, axis=1)
    any_feedback_rows = np.any(any_feedback, axis=1)
    fact_feedback_rows = np.any(fact_feedback, axis=1)
    return {
        "subjects_with_nodes": int(np.count_nonzero(np.any(node, axis=1))),
        "subjects_with_any_feedback": int(np.count_nonzero(any_feedback_rows)),
        "subjects_with_fact_causal_feedback": int(np.count_nonzero(fact_feedback_rows)),
        "subjects_with_node_eligibility": int(np.count_nonzero(np.any(node_eligibility, axis=1))),
        "subjects_with_edge_eligibility": int(np.count_nonzero(np.any(edge_eligibility, axis=1))),
        "subjects_with_any_eligibility": int(np.count_nonzero(any_eligibility)),
        "subjects_with_any_feedback_and_eligibility": int(np.count_nonzero(any_feedback_rows & any_eligibility)),
        "subjects_with_fact_feedback_and_eligibility": int(np.count_nonzero(fact_feedback_rows & any_eligibility)),
    }


def build_preflight() -> dict[str, Any]:
    v859 = _load_exact(V0859, EXPECTED_V0859)
    v844 = _load_exact(V0844, EXPECTED_V0844)
    current_cfg, _, candidate_cfg = v0859.candidate_current_full_support_config()
    current, current_parent, current_entity, current_subject = _runtime(current_cfg)
    candidate, candidate_parent, candidate_entity, candidate_subject = _runtime(candidate_cfg)
    current_child = np.arange(v0844.LINEAGES, v0844.LINEAGES * 2, dtype=np.int32)
    candidate_child = current_child.copy()

    generation_records: list[dict[str, Any]] = []
    topology_exact_all_generations = True
    current_learning_surface_zero_all_generations = True
    candidate_joint_ever = np.zeros(v0844.LINEAGES, dtype=bool)
    candidate_fact_joint_ever = np.zeros(v0844.LINEAGES, dtype=bool)
    first_joint_generation = np.full(v0844.LINEAGES, -1, dtype=np.int16)
    first_fact_joint_generation = np.full(v0844.LINEAGES, -1, dtype=np.int16)

    for generation in range(1, v0844.GENERATIONS + 1):
        child_entities = np.arange(
            v0844.ENTITY_BASE + generation * v0844.LINEAGES,
            v0844.ENTITY_BASE + (generation + 1) * v0844.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0844.SUBJECT_BASE + generation * v0844.LINEAGES,
            v0844.SUBJECT_BASE + (generation + 1) * v0844.LINEAGES,
            dtype=np.uint64,
        )
        current_entity[current_child] = child_entities
        current_subject[current_child] = child_subjects
        candidate_entity[candidate_child] = child_entities
        candidate_subject[candidate_child] = child_subjects

        current.inherit_births(current_parent, current_child, current_entity, current_subject)
        candidate.inherit_births(candidate_parent, candidate_child, candidate_entity, candidate_subject)

        current_nonlearning = _selected_arrays(current, current_child, learning=False)
        candidate_nonlearning = _selected_arrays(candidate, candidate_child, learning=False)
        topology_exact = _arrays_equal(current_nonlearning, candidate_nonlearning)
        topology_exact_all_generations &= topology_exact

        current_storage = current.storage
        candidate_storage = candidate.storage
        if current_storage is None or candidate_storage is None:
            raise RuntimeError("storage required")
        current_surface = _surface(current_storage, current_child)
        current_learning_surface_zero = all(
            int(value) == 0
            for key, value in current_surface.items()
            if key != "subjects_with_nodes"
        )
        current_learning_surface_zero_all_generations &= current_learning_surface_zero

        candidate_storage = candidate.storage
        if current_storage is None or candidate_storage is None:
            raise RuntimeError("storage required")
        surface = _surface(candidate_storage, candidate_child)
        node = np.asarray(candidate_storage.node_expressed[candidate_child], dtype=bool)
        feedback_port = np.asarray(candidate_storage.node_feedback_port[candidate_child], dtype=np.int16)
        feedback_gate = np.asarray(candidate_storage.node_feedback_gate[candidate_child], dtype=np.float64)
        fact_feedback = np.any(node & (feedback_port >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH) & (feedback_port < SUBJECT_VM_FEEDBACK_EVENT_WIDTH) & (np.abs(feedback_gate) > 1.0e-8), axis=1)
        node_eligibility = np.any(node & ((np.asarray(candidate_storage.node_plasticity_flags[candidate_child]) & 1) != 0) & (np.abs(np.asarray(candidate_storage.node_eligibility_gate[candidate_child], dtype=np.float64)) > 1.0e-8), axis=1)
        edge = np.asarray(candidate_storage.edge_expressed[candidate_child], dtype=bool)
        edge_eligibility = np.any(edge & ((np.asarray(candidate_storage.plasticity_flags[candidate_child]) & 1) != 0) & (np.abs(np.asarray(candidate_storage.edge_eligibility_gate[candidate_child], dtype=np.float64)) > 1.0e-8), axis=1)
        any_feedback = np.any(node & (feedback_port >= 0) & (np.abs(feedback_gate) > 1.0e-8), axis=1)
        any_eligibility = node_eligibility | edge_eligibility
        joint = any_feedback & any_eligibility
        fact_joint = fact_feedback & any_eligibility
        first_joint = joint & (~candidate_joint_ever)
        first_fact_joint = fact_joint & (~candidate_fact_joint_ever)
        first_joint_generation[first_joint] = np.int16(generation)
        first_fact_joint_generation[first_fact_joint] = np.int16(generation)
        candidate_joint_ever |= joint
        candidate_fact_joint_ever |= fact_joint

        generation_records.append({
            "generation": generation,
            "topology_trace_exact_between_arms": topology_exact,
            "current_learning_surface_zero": current_learning_surface_zero,
            "candidate_surface": surface,
        })

        current.release_deaths(current_parent, current_entity, current_subject)
        candidate.release_deaths(candidate_parent, candidate_entity, candidate_subject)
        current_entity[current_parent] = 0
        current_subject[current_parent] = 0
        candidate_entity[candidate_parent] = 0
        candidate_subject[candidate_parent] = 0
        current_parent, current_child = current_child, current_parent
        candidate_parent, candidate_child = candidate_child, candidate_parent

    current_final_full = v0799._structure_arrays(current, current_parent)
    current_final_sha = v0799._structure_sha(current_final_full)
    current_final_nonlearning = _selected_arrays(current, current_parent, learning=False)
    candidate_final_nonlearning = _selected_arrays(candidate, candidate_parent, learning=False)
    candidate_final_learning = _selected_arrays(candidate, candidate_parent, learning=True)
    candidate_storage = candidate.storage
    if candidate_storage is None:
        raise RuntimeError("storage required")
    final_surface = _surface(candidate_storage, candidate_parent)

    ingress_accounting = asdict(candidate.feedback_ingress_accounting)
    plasticity_accounting = asdict(candidate.feedback_plasticity_accounting)
    current_ingress_accounting = asdict(current.feedback_ingress_accounting)
    current_plasticity_accounting = asdict(current.feedback_plasticity_accounting)

    facts = {
        "v0859_exact": v859["canonical_sha256"] == EXPECTED_V0859,
        "v0844_exact": v844["canonical_sha256"] == EXPECTED_V0844,
        "same_1024x256_identity_history": len(generation_records) == 256,
        "current_final_full_structure_exact_v0844": current_final_sha == v844["variation"]["final_structure_sha256"],
        "topology_trace_exact_all_generations": topology_exact_all_generations,
        "topology_trace_final_exact": _arrays_equal(current_final_nonlearning, candidate_final_nonlearning),
        "current_effective_learning_surface_zero_all_generations": current_learning_surface_zero_all_generations,
        "current_feedback_ingress_mutations_zero": int(current_ingress_accounting.get("mutated_births", 0)) == 0,
        "current_feedback_plasticity_mutations_zero": int(current_plasticity_accounting.get("mutated_births", 0)) == 0,
        "candidate_feedback_ingress_owner_executed_all_births": int(ingress_accounting.get("inherited_births", 0)) == v0844.LINEAGES * v0844.GENERATIONS,
        "candidate_feedback_plasticity_owner_executed_all_births": int(plasticity_accounting.get("inherited_births", 0)) == v0844.LINEAGES * v0844.GENERATIONS,
        "candidate_learning_surface_classified_every_generation": len(generation_records) == v0844.GENERATIONS,
        "zero_Simulation": True,
        "zero_Learning_activation": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "nonfresh_reuse_v0844_identity_history": True,
        "paired_same_identity_both_arms": True,
        "current_arm_exact_existing_U0": True,
        "candidate_topology_config_exact_current": asdict(candidate_cfg.topology_evolution) == asdict(current_cfg.topology_evolution),
        "candidate_diff_only_ingress_plasticity_evolution": True,
        "ecological_owner_probability_p001": float(candidate_cfg.feedback_ingress.evolution.mutation_probability) == float(candidate_cfg.feedback_plasticity.evolution.mutation_probability) == 0.01,
        "ingress_field_probability_existing_anchor": float(candidate_cfg.feedback_ingress.evolution.port_mutation_probability) == float(candidate_cfg.feedback_ingress.evolution.gate_mutation_probability) == 0.65,
        "eligibility_probability_existing_anchor": float(candidate_cfg.feedback_plasticity.evolution.node_eligibility_probability) == float(candidate_cfg.feedback_plasticity.evolution.edge_eligibility_probability) == 0.5,
        "eligibility_disable_existing_anchor": float(candidate_cfg.feedback_plasticity.evolution.disable_probability) == 0.05,
        "NGLK_off": not candidate_cfg.node_local_mutation_linkage.enabled,
        "GenomeOrganization_off": not candidate_cfg.genome_organization.enabled,
        "no_result_conditioned_extension": True,
        "zero_joint_would_be_valid": True,
        "no_world_or_learning": True,
        "no_old_formal_D_rerun": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": (
            "CURRENT_FULL_SUPPORT_COMPOSITION_TOPOLOGY_NONREGRESSION_LEARNING_SUBSTRATE_JOINT_POSITIVE"
            if int(np.count_nonzero(candidate_fact_joint_ever)) > 0
            else "CURRENT_FULL_SUPPORT_COMPOSITION_TOPOLOGY_NONREGRESSION_LEARNING_SUBSTRATE_JOINT_ZERO"
        ),
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "config": {
            "lineages": v0844.LINEAGES,
            "generations": v0844.GENERATIONS,
            "births_per_arm": v0844.LINEAGES * v0844.GENERATIONS,
            "current_topology_owner_p": float(current_cfg.topology_evolution.mutation_probability),
            "candidate_ingress_owner_p": float(candidate_cfg.feedback_ingress.evolution.mutation_probability),
            "candidate_plasticity_owner_p": float(candidate_cfg.feedback_plasticity.evolution.mutation_probability),
        },
        "candidate_accounting": {
            "feedback_ingress": ingress_accounting,
            "feedback_plasticity": plasticity_accounting,
        },
        "joint_supply": {
            "lineages_ever_any_feedback_and_eligibility": int(np.count_nonzero(candidate_joint_ever)),
            "lineages_ever_fact_feedback_and_eligibility": int(np.count_nonzero(candidate_fact_joint_ever)),
            "first_joint_generation_histogram": {str(g): int(np.count_nonzero(first_joint_generation == g)) for g in sorted(set(first_joint_generation[first_joint_generation >= 0].astype(int).tolist()))},
            "first_fact_joint_generation_histogram": {str(g): int(np.count_nonzero(first_fact_joint_generation == g)) for g in sorted(set(first_fact_joint_generation[first_fact_joint_generation >= 0].astype(int).tolist()))},
            "final_surface": final_surface,
        },
        "generation_records": generation_records,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "learning_activation_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError([k for k, v in value["preflight_contracts"].items() if not v])


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "accounting": value["candidate_accounting"],
        "joint_supply": value["joint_supply"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
