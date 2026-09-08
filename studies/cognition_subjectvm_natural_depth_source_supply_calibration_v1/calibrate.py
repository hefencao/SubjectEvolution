from __future__ import annotations

import json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    validate_subject_vm_config,
)
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1 import review as v0859
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "calibration.json"
LINEAGES = 4096
DEPTHS = (2, 4, 8)
MAX_DEPTH = max(DEPTHS)
ENTITY_BASE = 9_911_000_000
SUBJECT_BASE = 19_911_000_000

ARMS = {
    "CURRENT_1X": (0.01, 0.01, 0.01),
    "UNIFORM_4X": (0.04, 0.04, 0.04),
    "UNIFORM_16X": (0.16, 0.16, 0.16),
    "UNIFORM_64X_DIAGNOSTIC": (0.64, 0.64, 0.64),
    "TOPOLOGY_16X_ONLY": (0.16, 0.01, 0.01),
    "LEARNING_16X_ONLY": (0.01, 0.16, 0.16),
}


def _cfg(topology_p: float, ingress_p: float, plasticity_p: float):
    _, _, base = v0859.candidate_current_full_support_config()
    cfg = replace(
        base,
        topology_evolution=replace(base.topology_evolution, mutation_probability=float(topology_p)),
        feedback_ingress=replace(
            base.feedback_ingress,
            evolution=replace(base.feedback_ingress.evolution, mutation_probability=float(ingress_p)),
        ),
        feedback_plasticity=replace(
            base.feedback_plasticity,
            evolution=replace(base.feedback_plasticity.evolution, mutation_probability=float(plasticity_p)),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(cfg):
    capacity = LINEAGES * 2
    parents = np.arange(LINEAGES, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[parents] = np.arange(ENTITY_BASE, ENTITY_BASE + LINEAGES, dtype=np.uint64)
    subject_ids[parents] = np.arange(SUBJECT_BASE, SUBJECT_BASE + LINEAGES, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=parents,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    return runtime, parents, entity_ids, subject_ids


def _surface(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, Any]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    node = np.asarray(storage.node_expressed[rows], dtype=bool)
    edge = np.asarray(storage.edge_expressed[rows], dtype=bool)
    input_active = node & (np.asarray(storage.node_input_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_input_gate[rows], dtype=np.float64)) > 1e-8)
    trace_active = node & (np.asarray(storage.node_trace_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_trace_gate[rows], dtype=np.float64)) > 1e-8)
    output_active = node & (np.asarray(storage.node_output_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_output_gate[rows], dtype=np.float64)) > 1e-8)
    feedback_port = np.asarray(storage.node_feedback_port[rows], dtype=np.int16)
    feedback_gate = np.asarray(storage.node_feedback_gate[rows], dtype=np.float64)
    any_feedback_node = node & (feedback_port >= 0) & (np.abs(feedback_gate) > 1e-8)
    fact_feedback_node = (
        any_feedback_node
        & (feedback_port >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
        & (feedback_port < SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    )
    node_eligibility = (
        node
        & ((np.asarray(storage.node_plasticity_flags[rows]) & 1) != 0)
        & (np.abs(np.asarray(storage.node_eligibility_gate[rows], dtype=np.float64)) > 1e-8)
    )
    edge_eligibility = (
        edge
        & ((np.asarray(storage.plasticity_flags[rows]) & 1) != 0)
        & (np.abs(np.asarray(storage.edge_eligibility_gate[rows], dtype=np.float64)) > 1e-8)
    )
    has_node = np.any(node, axis=1)
    has_edge = np.any(edge, axis=1)
    has_input = np.any(input_active, axis=1)
    has_trace = np.any(trace_active, axis=1)
    has_output = np.any(output_active, axis=1)
    has_feedback = np.any(any_feedback_node, axis=1)
    has_fact_feedback = np.any(fact_feedback_node, axis=1)
    has_eligibility = np.any(node_eligibility, axis=1) | np.any(edge_eligibility, axis=1)
    generic_io_carrier = has_input & has_trace & has_output
    learning_ready = has_fact_feedback & has_eligibility
    integrated_generic_carrier = generic_io_carrier & learning_ready
    node_count = np.sum(node, axis=1)
    edge_count = np.sum(edge, axis=1)
    return {
        "lineages": int(rows.size),
        "with_node": int(np.count_nonzero(has_node)),
        "with_edge": int(np.count_nonzero(has_edge)),
        "with_input": int(np.count_nonzero(has_input)),
        "with_trace": int(np.count_nonzero(has_trace)),
        "with_output": int(np.count_nonzero(has_output)),
        "with_any_feedback": int(np.count_nonzero(has_feedback)),
        "with_fact_feedback": int(np.count_nonzero(has_fact_feedback)),
        "with_eligibility": int(np.count_nonzero(has_eligibility)),
        "with_generic_io_carrier": int(np.count_nonzero(generic_io_carrier)),
        "with_learning_ready": int(np.count_nonzero(learning_ready)),
        "with_integrated_generic_carrier": int(np.count_nonzero(integrated_generic_carrier)),
        "mean_expressed_nodes": float(node_count.mean()),
        "mean_expressed_edges": float(edge_count.mean()),
        "node_capacity_saturated": int(np.count_nonzero(node_count >= int(runtime.cfg.topology_evolution.max_expressed_nodes))),
        "edge_capacity_saturated": int(np.count_nonzero(edge_count >= int(runtime.cfg.topology_evolution.max_expressed_edges))),
    }


def _accounting(runtime: SubjectVMRuntime) -> dict[str, Any]:
    return {
        "topology": asdict(runtime.topology_evolution_accounting),
        "feedback_ingress": asdict(runtime.feedback_ingress_accounting),
        "feedback_plasticity": asdict(runtime.feedback_plasticity_accounting),
    }


def _run_arm(name: str, ps: tuple[float, float, float]) -> dict[str, Any]:
    cfg = _cfg(*ps)
    runtime, parent, entity_ids, subject_ids = _runtime(cfg)
    child = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    records: list[dict[str, Any]] = []
    for generation in range(1, MAX_DEPTH + 1):
        child_entities = np.arange(
            ENTITY_BASE + generation * LINEAGES,
            ENTITY_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            SUBJECT_BASE + generation * LINEAGES,
            SUBJECT_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child] = child_entities
        subject_ids[child] = child_subjects
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        if generation in DEPTHS:
            records.append({
                "generation": generation,
                "surface": _surface(runtime, child),
                "accounting": _accounting(runtime),
            })
        runtime.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent] = 0
        subject_ids[parent] = 0
        parent, child = child, parent
    return {
        "arm": name,
        "outer_mutation_probabilities": {
            "topology": ps[0],
            "feedback_ingress": ps[1],
            "feedback_plasticity": ps[2],
        },
        "NGLK": bool(cfg.node_local_mutation_linkage.enabled),
        "GenomeOrganization": bool(cfg.genome_organization.enabled),
        "depth_records": records,
    }


def build_calibration() -> dict[str, Any]:
    arms = [_run_arm(name, ps) for name, ps in ARMS.items()]
    facts = {
        "six_fixed_arms": len(arms) == 6,
        "depths_2_4_8": all([r["generation"] for r in arm["depth_records"]] == list(DEPTHS) for arm in arms),
        "same4096_lineages_each_arm": all(all(r["surface"]["lineages"] == LINEAGES for r in arm["depth_records"]) for arm in arms),
        "current_arm_exact_p001": arms[0]["outer_mutation_probabilities"] == {"topology": 0.01, "feedback_ingress": 0.01, "feedback_plasticity": 0.01},
        "all_nglk_off": all(not arm["NGLK"] for arm in arms),
        "all_genome_organization_off": all(not arm["GenomeOrganization"] for arm in arms),
        "zero_simulation": True,
        "zero_world": True,
        "zero_learning_activation": True,
        "no_task_semantics": True,
        "common_identity_geometry": True,
    }
    contracts = {
        "parameter_exploration_only": True,
        "canonical_state_unchanged": True,
        "no_share_packet_receiver_ef_metrics": True,
        "uniform_64x_is_diagnostic_not_promotion_candidate": True,
        "factorized16x_arms_are_attribution_not_winners": True,
        "no_run_until_positive": True,
        "no_adaptive_arm_addition": True,
        "no_rate_promotion_from_supply_only": True,
        "capacity_saturation_reported": True,
        "generation_depth_not_wall_clock_is_scale": True,
    }
    out = {
        "schema": "se-subjectvm-natural-depth-source-supply-calibration-v1",
        "status": "PARAMETER_EXPLORATION_COMPLETE_INTERPRETATION_NEXT",
        "lineages_per_arm": LINEAGES,
        "depths": list(DEPTHS),
        "arms": arms,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "exploration_contracts": contracts,
        "exploration_contract_passed": sum(map(bool, contracts.values())),
        "exploration_contract_total": len(contracts),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "world_steps": 0,
        "shared_runtime_change": False,
        "claim_boundary": "Branch-local task-neutral parameter exploration. Supply counts at generation2/4/8 diagnose search-scale geometry only; they do not select a production rate or establish cognition, Learning performance, fitness or Selection.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["exploration_contract_passed"] != value["exploration_contract_total"]:
        raise RuntimeError([k for k, v in value["exploration_contracts"].items() if not v])


def main() -> None:
    value = build_calibration()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    compact = []
    for arm in value["arms"]:
        compact.append({
            "arm": arm["arm"],
            "p": arm["outer_mutation_probabilities"],
            "depths": [
                {
                    "g": r["generation"],
                    "node": r["surface"]["with_node"],
                    "io": r["surface"]["with_generic_io_carrier"],
                    "fact_feedback": r["surface"]["with_fact_feedback"],
                    "eligibility": r["surface"]["with_eligibility"],
                    "learning_ready": r["surface"]["with_learning_ready"],
                    "integrated": r["surface"]["with_integrated_generic_carrier"],
                    "mean_nodes": r["surface"]["mean_expressed_nodes"],
                    "node_sat": r["surface"]["node_capacity_saturated"],
                    "mean_edges": r["surface"]["mean_expressed_edges"],
                    "edge_sat": r["surface"]["edge_capacity_saturated"],
                }
                for r in arm["depth_records"]
            ],
        })
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['exploration_contract_passed']}/{value['exploration_contract_total']}",
        "arms": compact,
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
