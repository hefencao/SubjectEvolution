from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path[:0] = [str(PROJECT), str(PROJECT / "src")]

from se.cfg import validate_config
from se.checkpointing import config_sha256
from se.subject_vm import (
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    SubjectVMTopologyPhysicalCostConfig,
    build_topology_physical_cost_batch,
    subject_vm_input_port_width,
)
from se.subject_vm.profiles import unified_subject_vm_capability_config

SCHEMA = "se-cognition-entity-targeted-movement-unassisted-unified-topology-genesis-preflight-v1"
MECHANICAL_SEEDS = (5510001, 5510002, 5510003)
LINEAGES = 16
GENERATIONS = 4
STANDING_SOURCE_HEALTH_OWNER_PROBABILITY = 0.75
GENERIC_FIELD_PROBABILITY = 0.65
ECOLOGICAL_OWNER_PROBABILITY = 0.01
EXTERNAL_OBSERVED_CURRENT_INPUTS = (23, 29, 35, 41)
EXTERNAL_REFERENCE_TRACE_PORTS = (1, 2, 3, 4)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def topology_config(*, mutation_probability: float) -> SubjectVMTopologyEvolutionConfig:
    p = float(GENERIC_FIELD_PROBABILITY)
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=float(mutation_probability),
        node_expression_probability=p,
        node_operator_probability=p,
        node_phase_probability=p,
        node_input_probability=p,
        node_trace_probability=p,
        node_output_probability=p,
        node_modulation_probability=p,
        edge_expression_probability=p,
        edge_routing_probability=p,
        edge_parameter_probability=p,
        gate_mutation_std=0.25,
        gate_min=-1.5,
        gate_max=1.5,
        bandwidth_mutation_std=0.25,
        bandwidth_min=0.25,
        bandwidth_max=2.0,
        max_activation_phase=3,
        max_expressed_nodes=8,
        max_expressed_edges=8,
        birth_mutation_base_cost_units=2,
        birth_mutation_per_field_cost_units=1,
        physical_cost=SubjectVMTopologyPhysicalCostConfig(
            schema=SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
            enabled=True,
            active_node_cost_units=2,
            active_edge_cost_units=3,
            energy_per_cost_unit=7.8125e-6,
        ),
    )


def subject_vm_config(*, mutation_probability: float):
    cfg = replace(
        unified_subject_vm_capability_config(),
        topology_evolution=topology_config(mutation_probability=mutation_probability),
    )
    # Default linkage is intentionally exact disabled.  NGLK v1 does not own
    # node genesis and its validator forbids co-enabling node expression.
    if cfg.node_local_mutation_linkage.enabled:
        raise RuntimeError("unassisted topology genesis requires NGLK off")
    if cfg.feedback_ingress.evolution.enabled or cfg.feedback_plasticity.evolution.enabled:
        raise RuntimeError("unassisted topology genesis must not enable F1 feedback mutation owners")
    if cfg.interaction_event_reception.enabled:
        raise RuntimeError("unassisted topology genesis must not enable F1 interaction reception")
    return cfg


def _load_frozen422_runner():
    path = PROJECT / "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/run_panel.py"
    name = "unassisted_genesis_frozen422_runner"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen422 runner")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _flat(value: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, item in value.items():
            out.update(_flat(item, f"{prefix}.{key}" if prefix else str(key)))
        return out
    if isinstance(value, (list, tuple)):
        return {prefix: tuple(value)}
    return {prefix: value}


def _diff_paths(left: Any, right: Any) -> list[str]:
    a = _flat(asdict(left)); b = _flat(asdict(right))
    return sorted(key for key in a if a[key] != b[key])


def profile_audit() -> dict[str, Any]:
    runner = _load_frozen422_runner()
    frozen = runner.build_config(5510000, ticks=1024)
    standing = replace(
        frozen,
        subject_vm=subject_vm_config(
            mutation_probability=STANDING_SOURCE_HEALTH_OWNER_PROBABILITY
        ),
    )
    ecological = replace(
        frozen,
        subject_vm=subject_vm_config(mutation_probability=ECOLOGICAL_OWNER_PROBABILITY),
    )
    validate_config(standing); validate_config(ecological)
    standing_diff = _diff_paths(frozen, standing)
    ecological_diff = _diff_paths(frozen, ecological)
    if [p for p in standing_diff if not p.startswith("subject_vm.")]:
        raise RuntimeError("standing unassisted profile changed non-SubjectVM config")
    if [p for p in ecological_diff if not p.startswith("subject_vm.")]:
        raise RuntimeError("ecological unassisted profile changed non-SubjectVM config")
    cfg = standing.subject_vm
    topo = cfg.topology_evolution
    return {
        "frozen422_input_width": int(subject_vm_input_port_width(frozen.subject_vm.activation)),
        "current_unified_input_width": int(subject_vm_input_port_width(cfg.activation)),
        "trace_width": int(cfg.trace.token_width),
        "standing_full_config_sha256": config_sha256(standing),
        "ecological_full_config_sha256": config_sha256(ecological),
        "standing_full_config_diff_count": len(standing_diff),
        "ecological_full_config_diff_count": len(ecological_diff),
        "outside_subject_vm_diff_count": 0,
        "standing_owner_probability": float(topo.mutation_probability),
        "ecological_owner_probability": ECOLOGICAL_OWNER_PROBABILITY,
        "generic_field_probability": GENERIC_FIELD_PROBABILITY,
        "node_expression_probability": float(topo.node_expression_probability),
        "node_input_probability": float(topo.node_input_probability),
        "node_trace_probability": float(topo.node_trace_probability),
        "node_output_probability": float(topo.node_output_probability),
        "edge_expression_probability": float(topo.edge_expression_probability),
        "edge_routing_probability": float(topo.edge_routing_probability),
        "edge_parameter_probability": float(topo.edge_parameter_probability),
        "node_period_probability": float(topo.node_period_probability),
        "node_bias_probability": float(topo.node_bias_probability),
        "node_retention_probability": float(topo.node_retention_probability),
        "nglk_enabled": bool(cfg.node_local_mutation_linkage.enabled),
        "feedback_ingress_evolution_enabled": bool(cfg.feedback_ingress.evolution.enabled),
        "feedback_plasticity_evolution_enabled": bool(cfg.feedback_plasticity.evolution.enabled),
        "interaction_event_reception_enabled": bool(cfg.interaction_event_reception.enabled),
        "movement_schema": standing.policy.subject_entity_targeted_movement_mediation_schema,
        "reproduction_transaction_schema": standing.entities.reproduction_transaction_schema,
        "natal_dispersal_schema": standing.entities.natal_dispersal_schema,
        "partner_samples": int(standing.policy.partner_samples),
        "information_channel_loss": float(standing.information.channel_loss),
    }


def _structure_arrays(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    assert storage is not None
    return {name: getattr(storage, name)[rows].copy() for name in storage.structural_array_names()}


def _structure_sha(arrays: dict[str, np.ndarray]) -> str:
    h = hashlib.sha256()
    for name in sorted(arrays):
        value = np.ascontiguousarray(arrays[name])
        h.update(name.encode())
        h.update(str(value.dtype).encode())
        h.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        h.update(value.tobytes())
    return h.hexdigest()


def _rows_equal(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> np.ndarray:
    count = next(iter(a.values())).shape[0]
    equal = np.ones(count, dtype=bool)
    for name in a:
        axes = tuple(range(1, a[name].ndim))
        equal &= np.all(a[name] == b[name], axis=axes)
    return equal


def _metrics(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    node = storage.node_expressed[rows]
    edge = storage.edge_expressed[rows]
    input_active = node & (storage.node_input_port[rows] >= 0)
    trace_active = node & (storage.node_trace_port[rows] >= 0)
    output_active = node & (storage.node_output_port[rows] >= 0)
    direct_matching_nodes = 0
    for input_port, trace_port in zip(
        EXTERNAL_OBSERVED_CURRENT_INPUTS, EXTERNAL_REFERENCE_TRACE_PORTS, strict=True
    ):
        direct_matching_nodes += int(
            np.count_nonzero(
                node
                & (storage.node_input_port[rows] == int(input_port))
                & (storage.node_trace_port[rows] == int(trace_port))
            )
        )
    specialized_empty = bool(
        np.all(storage.node_feedback_port[rows] == -1)
        and np.all(storage.node_recall_port[rows] == -1)
        and np.all(storage.node_signal_port[rows] == -1)
        and np.all(storage.node_target_port[rows] == -1)
    )
    relation_capable = 0
    for row in rows.tolist():
        edges = np.flatnonzero(storage.edge_expressed[row])
        has_inter = bool(
            edges.size
            and np.any(storage.edge_source[row, edges] != storage.edge_target[row, edges])
        )
        if (
            np.count_nonzero(storage.node_expressed[row]) >= 2
            and has_inter
            and np.any(storage.node_expressed[row] & (storage.node_input_port[row] >= 0))
            and np.any(storage.node_expressed[row] & (storage.node_output_port[row] >= 0))
        ):
            relation_capable += 1
    return {
        "subjects_with_nodes": int(np.count_nonzero(np.any(node, axis=1))),
        "subjects_with_edges": int(np.count_nonzero(np.any(edge, axis=1))),
        "subjects_with_generic_input": int(np.count_nonzero(np.any(input_active, axis=1))),
        "subjects_with_trace_projection": int(np.count_nonzero(np.any(trace_active, axis=1))),
        "subjects_with_action_output": int(np.count_nonzero(np.any(output_active, axis=1))),
        "subjects_with_input_and_trace": int(np.count_nonzero(np.any(input_active, axis=1) & np.any(trace_active, axis=1))),
        "relation_capable_subjects": int(relation_capable),
        "direct_external_currentness_matching_trace_nodes": int(direct_matching_nodes),
        "max_expressed_nodes": int(np.max(np.count_nonzero(node, axis=1), initial=0)),
        "max_expressed_edges": int(np.max(np.count_nonzero(edge, axis=1), initial=0)),
        "specialized_ingress_remained_empty": specialized_empty,
    }


def _cost_audit(runtime: SubjectVMRuntime, rows: np.ndarray, *, tick: int) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    batch = build_topology_physical_cost_batch(storage, rows=rows, tick=tick)
    expected = (
        batch.expressed_node_count.astype(np.int64) * 2
        + batch.expressed_edge_count.astype(np.int64) * 3
    )
    return {
        "closed_form_exact": bool(np.array_equal(batch.counted_cost_units, expected)),
        "total_node_count": int(np.sum(batch.expressed_node_count)),
        "total_edge_count": int(np.sum(batch.expressed_edge_count)),
        "total_cost_units": int(np.sum(batch.counted_cost_units)),
        "total_energy": float(np.sum(batch.energy_cost)),
    }


def _runtime(seed: int, *, mutate: bool) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray]:
    cfg = subject_vm_config(
        mutation_probability=(STANDING_SOURCE_HEALTH_OWNER_PROBABILITY if mutate else 0.0)
    )
    capacity = LINEAGES * 2
    active = np.arange(LINEAGES, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[active] = np.arange(1, LINEAGES + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[active] = np.arange(1, LINEAGES + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    rt = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=active,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    return rt, active, entity_ids, subject_ids


def run_arm(seed: int, *, mutate: bool) -> dict[str, Any]:
    rt, parent_rows, entity_ids, subject_ids = _runtime(seed, mutate=mutate)
    storage = rt.storage
    assert storage is not None
    founder = _structure_arrays(rt, parent_rows)
    founder_sha = _structure_sha(founder)
    founder_empty = bool(
        not np.any(storage.node_expressed[parent_rows])
        and not np.any(storage.edge_expressed[parent_rows])
        and np.all(storage.node_input_port[parent_rows] == -1)
        and np.all(storage.node_trace_port[parent_rows] == -1)
        and np.all(storage.node_output_port[parent_rows] == -1)
    )
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    previous = founder
    retained_variant_eligible = 0
    retained_variant_exact = 0
    generation_records: list[dict[str, Any]] = []
    for generation in range(1, GENERATIONS + 1):
        entity_ids[child_rows] = np.arange(1, LINEAGES + 1, dtype=np.uint64) + np.uint64(seed * 100000 + generation * 1000)
        subject_ids[child_rows] = np.arange(1, LINEAGES + 1, dtype=np.uint64) + np.uint64(seed * 1000000 + generation * 1000)
        before = asdict(rt.topology_evolution_accounting)
        rt.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        current = _structure_arrays(rt, child_rows)
        equal_parent = _rows_equal(previous, current)
        previous_variant = ~_rows_equal(founder, previous)
        retained_variant_eligible += int(np.count_nonzero(previous_variant))
        retained_variant_exact += int(np.count_nonzero(previous_variant & equal_parent))
        after = asdict(rt.topology_evolution_accounting)
        delta = {
            key: (float(after[key]) - float(before[key]) if isinstance(after[key], float) else int(after[key]) - int(before[key]))
            for key in after
        }
        generation_records.append({
            "generation": generation,
            "births": LINEAGES,
            "changed_from_parent_count": int(np.count_nonzero(~equal_parent)),
            "metrics": _metrics(rt, child_rows),
            "cost": _cost_audit(rt, child_rows, tick=generation),
            "accounting_delta": delta,
        })
        rt.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        previous = current
    final = _structure_arrays(rt, parent_rows)
    final_metrics = _metrics(rt, parent_rows)
    final_cost = _cost_audit(rt, parent_rows, tick=100)
    snapshot = rt.snapshot_state()
    clone = rt.clone()
    restored = SubjectVMRuntime.restore(
        rt.cfg,
        entity_capacity=LINEAGES * 2,
        payload=snapshot,
        alive=entity_ids != 0,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    clone_exact = _structure_sha(_structure_arrays(clone, parent_rows)) == _structure_sha(final)
    checkpoint_exact = _structure_sha(_structure_arrays(restored, parent_rows)) == _structure_sha(final)
    # Direct exact structural inheritance into an unused child row, with no mutation call.
    probe_parent = np.asarray([int(parent_rows[0])], dtype=np.int32)
    probe_child = np.asarray([int(child_rows[0])], dtype=np.int32)
    storage.inherit_structure(
        probe_parent,
        probe_child,
        np.asarray([np.uint64(seed * 100000 + 99001)]),
        np.asarray([np.uint64(seed * 1000000 + 99001)]),
    )
    inherited = _structure_arrays(rt, probe_child)
    parent_one = _structure_arrays(rt, probe_parent)
    inheritance_exact = bool(_rows_equal(parent_one, inherited)[0])
    accounting = asdict(rt.topology_evolution_accounting)
    zero_exact = bool(
        founder_empty
        and final_metrics["subjects_with_nodes"] == 0
        and final_metrics["subjects_with_edges"] == 0
        and int(accounting["mutated_births"]) == 0
    )
    variation_healthy = bool(
        founder_empty
        and int(accounting["mutated_births"]) > 0
        and final_metrics["subjects_with_nodes"] > 0
        and final_metrics["subjects_with_edges"] > 0
        and final_metrics["subjects_with_generic_input"] > 0
        and final_metrics["subjects_with_trace_projection"] > 0
        and final_metrics["subjects_with_action_output"] > 0
        and final_metrics["max_expressed_nodes"] <= 8
        and final_metrics["max_expressed_edges"] <= 8
        and final_metrics["specialized_ingress_remained_empty"]
        and retained_variant_exact > 0
    )
    return {
        "seed": int(seed),
        "mutate": bool(mutate),
        "founder_empty_exact": founder_empty,
        "founder_structure_sha256": founder_sha,
        "total_births": LINEAGES * GENERATIONS,
        "generation_records": generation_records,
        "final_metrics": final_metrics,
        "final_cost": final_cost,
        "retained_variant_eligible": retained_variant_eligible,
        "retained_variant_exact": retained_variant_exact,
        "clone_exact": clone_exact,
        "checkpoint_exact": checkpoint_exact,
        "direct_structural_inheritance_exact": inheritance_exact,
        "topology_accounting": accounting,
        "final_structure_sha256": _structure_sha(final),
        "arm_qualified": zero_exact if not mutate else variation_healthy,
    }


def run_seed(seed: int) -> dict[str, Any]:
    zero = run_arm(seed, mutate=False)
    variation = run_arm(seed, mutate=True)
    repeat = run_arm(seed, mutate=True)
    repeatability_exact = bool(
        variation["final_structure_sha256"] == repeat["final_structure_sha256"]
        and variation["topology_accounting"] == repeat["topology_accounting"]
        and variation["generation_records"] == repeat["generation_records"]
    )
    return {
        "seed": int(seed),
        "zero_control": zero,
        "variation": variation,
        "repeatability_exact": repeatability_exact,
        "seed_qualified": bool(zero["arm_qualified"] and variation["arm_qualified"] and repeatability_exact),
    }


def build_report() -> dict[str, Any]:
    records = [run_seed(seed) for seed in MECHANICAL_SEEDS]
    mutation_fields = (
        "node_expression_mutations",
        "node_operator_mutations",
        "node_phase_mutations",
        "node_input_mutations",
        "node_trace_mutations",
        "node_output_mutations",
        "node_modulation_mutations",
        "edge_expression_mutations",
        "edge_routing_mutations",
        "edge_parameter_mutations",
    )
    totals = {name: 0 for name in mutation_fields}
    for record in records:
        acc = record["variation"]["topology_accounting"]
        for name in mutation_fields:
            totals[name] += int(acc[name])
    projection = {
        "final_direct_external_currentness_matching_trace_nodes": sum(
            int(r["variation"]["final_metrics"]["direct_external_currentness_matching_trace_nodes"])
            for r in records
        ),
        "used_for_qualification": False,
        "used_for_identity_selection": False,
        "used_as_scientific_prevalence": False,
    }
    unsigned = {
        "schema": SCHEMA,
        "mechanical_seeds": list(MECHANICAL_SEEDS),
        "mechanical_seed_count": len(MECHANICAL_SEEDS),
        "lineages_per_seed": LINEAGES,
        "replacement_generations": GENERATIONS,
        "variation_births_per_seed": LINEAGES * GENERATIONS,
        "zero_control_births_per_seed": LINEAGES * GENERATIONS,
        "repeatability_probe_births_per_seed": LINEAGES * GENERATIONS,
        "mechanical_birth_executions_total": len(MECHANICAL_SEEDS) * LINEAGES * GENERATIONS * 3,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "future_seed_family_selected": False,
        "fixed_or_random_scaffold_used": False,
        "nglk_enabled": False,
        "standing_source_health_owner_probability": STANDING_SOURCE_HEALTH_OWNER_PROBABILITY,
        "generic_field_probability": GENERIC_FIELD_PROBABILITY,
        "ecological_owner_probability_not_executed": ECOLOGICAL_OWNER_PROBABILITY,
        "profile_audit": profile_audit(),
        "seed_records": records,
        "panel_mutation_totals": totals,
        "all_registered_genesis_mutation_families_exercised": all(v > 0 for v in totals.values()),
        "all_seeds_qualified": all(bool(r["seed_qualified"]) for r in records),
        "descriptive_address_projection": projection,
        "claim_boundary": "Nonfresh zero-Simulation mechanical source-health only. It tests current-unified empty-founder generic topology/trace genesis, heredity, cost and repeatability with NGLK off. Address projection is descriptive only; ecological supply, world behavior, contact/reproduction/fitness, Selection and V7 are not qualified.",
    }
    if not unsigned["all_registered_genesis_mutation_families_exercised"]:
        raise RuntimeError("mechanical panel missed a registered genesis mutation family")
    if not unsigned["all_seeds_qualified"]:
        raise RuntimeError("mechanical seed qualification failed")
    report = {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}
    return report


def write_report(path: Path) -> dict[str, Any]:
    report = build_report()
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=STUDY / "preflight.json")
    args = ap.parse_args()
    report = write_report(args.output)
    print(json.dumps({"canonical_sha256": report["canonical_sha256"], "all_seeds_qualified": report["all_seeds_qualified"]}))


if __name__ == "__main__":
    main()
