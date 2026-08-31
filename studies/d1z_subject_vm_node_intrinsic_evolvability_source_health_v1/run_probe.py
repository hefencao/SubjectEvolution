"""Direct-runtime source-health runner for v0.402 intrinsic node evolvability."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import load_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import load_subject_vm_config

from contract import (
    PROJECT,
    RECORD_SCHEMA,
    REPORT_SCHEMA,
    SEEDS,
    Parameters,
    canonical_sha256,
    verify_target,
)


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1) for name in SUBJECT_VM_REGION_NAMES)


def _topology_config(p: Parameters, *, arm: str) -> SubjectVMTopologyEvolutionConfig:
    zero = arm == "enabled-zero-mutation-template-control"
    intrinsic = arm in {"intrinsic-period-bias-only", "intrinsic-plus-generic-topology-retention-coexistence"}
    coexist = arm == "intrinsic-plus-generic-topology-retention-coexistence"
    generic = p.generic_field_probability if coexist else 0.0
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=0.0 if zero else 1.0,
        node_expression_probability=generic,
        node_operator_probability=generic,
        node_phase_probability=generic,
        node_period_probability=p.intrinsic_field_probability if intrinsic else 0.0,
        node_bias_probability=p.intrinsic_field_probability if intrinsic else 0.0,
        bias_mutation_std=p.bias_mutation_std if intrinsic else 0.0,
        bias_min=p.bias_min if intrinsic else 0.0,
        bias_max=p.bias_max if intrinsic else 0.0,
        node_input_probability=generic,
        node_output_probability=generic,
        node_modulation_probability=generic,
        node_retention_probability=generic,
        retention_mutation_std=p.retention_mutation_std if coexist else 0.0,
        retention_min=p.retention_min if coexist else 0.0,
        retention_max=p.retention_max if coexist else 0.0,
        edge_expression_probability=generic,
        edge_routing_probability=generic,
        edge_parameter_probability=generic,
        gate_mutation_std=0.25,
        gate_min=-1.0,
        gate_max=1.0,
        bandwidth_mutation_std=0.25,
        bandwidth_min=0.25,
        bandwidth_max=2.0,
        max_activation_phase=3,
        max_activation_period=p.max_activation_period if intrinsic else 0,
        max_expressed_nodes=p.max_expressed_nodes,
        max_expressed_edges=p.max_expressed_edges,
        birth_mutation_base_cost_units=2,
        birth_mutation_per_field_cost_units=1,
    )


def _subject_config(p: Parameters, *, arm: str) -> SubjectVMConfig:
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=2,
        inherit_structure_on_birth=True,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        topology_evolution=_topology_config(p, arm=arm),
    )
    validate_subject_vm_config(cfg)
    return cfg



def _heredity_subject_config(p: Parameters) -> SubjectVMConfig:
    """Mutation-off storage where acquired feedback-plasticity deltas are legal to seed before birth."""
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        inherit_structure_on_birth=True,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=2, token_clip=8.0, capacity_per_subject=4, retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA, decay=0.5, clip=4.0, max_age_ticks=4,
        ),
        topology_evolution=_topology_config(p, arm="enabled-zero-mutation-template-control"),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA, enabled=True, fact_clip=8.0, max_ingress_paths=4,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA, enabled=True, modulation_clip=4.0,
            step_scale=0.25, node_bias_delta_clip=0.5, edge_forward_gate_delta_clip=0.5,
            node_bias_bound=4.0, edge_forward_gate_bound=4.0, max_l1_delta_per_tick=1.0,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _initialize_heredity_probe(p: Parameters, *, seed: int) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    cfg = _heredity_subject_config(p)
    capacity = p.lineages * 2
    a = np.arange(p.lineages, dtype=np.int32); b = np.arange(p.lineages, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64); subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(cfg, entity_capacity=capacity, active_rows=a, entity_ids=entity_ids, subject_ids=subject_ids)
    return runtime, a, b, entity_ids, subject_ids

def _initialize(p: Parameters, *, seed: int, arm: str, output_port: int = 1) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    cfg = _subject_config(p, arm=arm)
    capacity = p.lineages * 2
    a = np.arange(p.lineages, dtype=np.int32)
    b = np.arange(p.lineages, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(cfg, entity_capacity=capacity, active_rows=a, entity_ids=entity_ids, subject_ids=subject_ids)
    storage = runtime.storage
    assert storage is not None
    # Generic two-node/one-edge template. Output-port recoding is used only as a role-neutrality probe.
    for row in a.tolist():
        storage.node_expressed[row, 0:2] = True
        storage.node_operator_id[row, 0:2] = np.uint16(0)
        storage.node_activation_period[row, 0:2] = np.uint16(1)
        storage.node_activation_phase[row, 0] = np.uint16(0)
        storage.node_activation_phase[row, 1] = np.uint16(1)
        storage.node_bias[row, 0:2] = np.float32(0.0)
        storage.node_retention[row, 0:2] = np.float32(0.0)
        storage.node_input_port[row, 0] = np.int16(0)
        storage.node_input_gate[row, 0] = np.float32(0.5)
        storage.node_output_port[row, 1] = np.int16(output_port)
        storage.node_output_gate[row, 1] = np.float32(0.5)
        storage.edge_expressed[row, 0] = True
        storage.edge_source[row, 0] = np.int32(0)
        storage.edge_target[row, 0] = np.int32(1)
        storage.edge_delay[row, 0] = np.uint16(0)
        storage.edge_forward_gate[row, 0] = np.float32(0.5)
        storage.edge_bandwidth[row, 0] = np.float32(1.0)
    return runtime, a, b, entity_ids, subject_ids


def _structural_arrays(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage; assert storage is not None
    return {name: np.asarray(getattr(storage, name)[rows]).copy() for name in storage.structural_array_names()}


def _intrinsic_digest(runtime: SubjectVMRuntime, rows: np.ndarray) -> str:
    storage = runtime.storage; assert storage is not None
    payload = {
        "period": storage.node_activation_period[rows].tolist(),
        "bias": storage.node_bias[rows].tolist(),
        "expressed": storage.node_expressed[rows].tolist(),
    }
    return canonical_sha256(payload)


def _arrays_exact(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> bool:
    return all(k in b and np.array_equal(v, b[k]) for k, v in a.items())


def _bounds(runtime: SubjectVMRuntime, rows: np.ndarray, p: Parameters) -> dict[str, Any]:
    storage = runtime.storage; assert storage is not None
    mask = storage.node_expressed[rows]
    periods = storage.node_activation_period[rows][mask]
    biases = storage.node_bias[rows][mask]
    nodes = np.count_nonzero(storage.node_expressed[rows], axis=1)
    edges = np.count_nonzero(storage.edge_expressed[rows], axis=1)
    return {
        "period_min": int(np.min(periods, initial=p.max_activation_period)),
        "period_max": int(np.max(periods, initial=1)),
        "bias_min": float(np.min(biases, initial=0.0)),
        "bias_max": float(np.max(biases, initial=0.0)),
        "period_bounds_ok": bool(np.all((periods >= 1) & (periods <= p.max_activation_period))),
        "bias_bounds_ok": bool(np.all((biases >= p.bias_min - 1e-7) & (biases <= p.bias_max + 1e-7))),
        "structure_bounds_ok": bool(np.all(nodes <= p.max_expressed_nodes) and np.all(edges <= p.max_expressed_edges)),
        "nondefault_period_count": int(np.count_nonzero(periods != 1)),
        "nonzero_bias_count": int(np.count_nonzero(np.abs(biases) > 1e-8)),
    }


def _run_arm(p: Parameters, *, seed: int, arm: str, output_port: int = 1) -> dict[str, Any]:
    runtime, parent_rows, child_rows, entity_ids, subject_ids = _initialize(p, seed=seed, arm=arm, output_port=output_port)
    founder = _structural_arrays(runtime, parent_rows)
    generation_digests: list[str] = []
    generation_bounds: list[dict[str, Any]] = []
    for generation in range(1, p.replacement_generations + 1):
        entity_ids[child_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000 + generation * 1000)
        subject_ids[child_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000 + generation * 1000)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        generation_digests.append(_intrinsic_digest(runtime, child_rows))
        generation_bounds.append(_bounds(runtime, child_rows, p))
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0; subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
    final = _structural_arrays(runtime, parent_rows)
    storage = runtime.storage; assert storage is not None
    clone = runtime.clone()
    snap = runtime.snapshot_state()
    restored = SubjectVMRuntime.restore(runtime.cfg, entity_capacity=p.lineages * 2, payload=snap, alive=entity_ids != 0, entity_ids=entity_ids, subject_ids=subject_ids)
    accounting = asdict(runtime.topology_evolution_accounting)
    result = {
        "arm": arm,
        "output_port": int(output_port),
        "config_sha256": config_sha256(replace(load_config(PROJECT / "configs/mvp_small.json"), subject_vm=runtime.cfg)),
        "generation_intrinsic_digests": generation_digests,
        "generation_bounds": generation_bounds,
        "founder_to_final_structural_exact": _arrays_exact(founder, final),
        "final_intrinsic_sha256": _intrinsic_digest(runtime, parent_rows),
        "final_structural_sha256": canonical_sha256({k: v.tolist() for k, v in final.items()}),
        "final_bounds": _bounds(runtime, parent_rows, p),
        "topology_accounting": accounting,
        "clone_structural_exact": _arrays_exact(final, _structural_arrays(clone, parent_rows)),
        "checkpoint_structural_exact": _arrays_exact(final, _structural_arrays(restored, parent_rows)),
    }
    return result


def _mutated_variant_heredity_probe(p: Parameters, *, seed: int) -> dict[str, Any]:
    varied, rows, _, _, _ = _initialize(p, seed=seed, arm="intrinsic-period-bias-only")
    # One production birth guarantees a period+bias mutation because both field probabilities are 1.
    storage = varied.storage; assert storage is not None
    child = np.array([p.lineages], dtype=np.int32); parent = np.array([0], dtype=np.int32)
    entity_ids = storage.owner_entity_id.copy(); subject_ids = storage.owner_subject_id.copy()
    entity_ids[child] = np.uint64(seed * 100000 + 90001); subject_ids[child] = np.uint64(seed * 1000000 + 90001)
    varied.inherit_births(parent, child, entity_ids, subject_ids)
    source_arrays = _structural_arrays(varied, child)

    control, ca, cb, ce, cs = _initialize_heredity_probe(p, seed=seed + 1)
    cstore = control.storage; assert cstore is not None
    for name, values in source_arrays.items():
        getattr(cstore, name)[ca[0]] = values[0]
    expressed = np.flatnonzero(cstore.node_expressed[ca[0]])
    if expressed.size:
        cstore.node_learned_bias_delta[ca[0], expressed] = np.float32(0.375)
    edges = np.flatnonzero(cstore.edge_expressed[ca[0]])
    if edges.size:
        cstore.edge_learned_forward_gate_delta[ca[0], edges] = np.float32(0.25)
    ce[cb[0]] = np.uint64(seed * 100000 + 91001); cs[cb[0]] = np.uint64(seed * 1000000 + 91001)
    control.inherit_births(ca[:1], cb[:1], ce, cs)
    child_arrays = _structural_arrays(control, cb[:1])
    structural_exact = _arrays_exact(source_arrays, child_arrays)
    learned_zero = bool(
        np.all(cstore.node_learned_bias_delta[cb[0]] == 0.0)
        and np.all(cstore.edge_learned_forward_gate_delta[cb[0]] == 0.0)
    )
    return {"structural_exact": structural_exact, "newborn_learned_delta_zero": learned_zero}


def _default_off_identity_exact(p: Parameters) -> bool:
    base = load_config(PROJECT / "configs/mvp_small.json")
    legacy = _subject_config(p, arm="enabled-zero-mutation-template-control")
    payload = strip_inactive_extensions(asdict(replace(base, subject_vm=legacy)))
    topo = payload["subject_vm"]["topology_evolution"]
    names = ("node_period_probability", "max_activation_period", "node_bias_probability", "bias_mutation_std", "bias_min", "bias_max")
    stripped = all(name not in topo for name in names)
    roundtrip = load_subject_vm_config(asdict(legacy))
    return bool(stripped and config_sha256(replace(base, subject_vm=legacy)) == config_sha256(replace(base, subject_vm=roundtrip)))


def _seed_record(p: Parameters, *, seed: int) -> dict[str, Any]:
    control = _run_arm(p, seed=seed, arm="enabled-zero-mutation-template-control")
    intrinsic = _run_arm(p, seed=seed, arm="intrinsic-period-bias-only")
    repeat = _run_arm(p, seed=seed, arm="intrinsic-period-bias-only")
    recoded = _run_arm(p, seed=seed, arm="intrinsic-period-bias-only", output_port=7)
    coexist = _run_arm(p, seed=seed, arm="intrinsic-plus-generic-topology-retention-coexistence")
    heredity = _mutated_variant_heredity_probe(p, seed=seed)
    ia = intrinsic["topology_accounting"]; ca = coexist["topology_accounting"]
    intrinsic_exact_repeat = bool(
        intrinsic["generation_intrinsic_digests"] == repeat["generation_intrinsic_digests"]
        and intrinsic["topology_accounting"] == repeat["topology_accounting"]
    )
    role_recode_exact = bool(
        intrinsic["generation_intrinsic_digests"] == recoded["generation_intrinsic_digests"]
        and int(ia["node_period_mutations"]) == int(recoded["topology_accounting"]["node_period_mutations"])
        and int(ia["node_bias_mutations"]) == int(recoded["topology_accounting"]["node_bias_mutations"])
    )
    qualified = bool(
        control["founder_to_final_structural_exact"]
        and int(control["topology_accounting"]["mutated_births"]) == 0
        and int(ia["node_period_mutations"]) > 0
        and int(ia["node_bias_mutations"]) > 0
        and intrinsic["final_bounds"]["nondefault_period_count"] > 0
        and intrinsic["final_bounds"]["nonzero_bias_count"] > 0
        and intrinsic["final_bounds"]["period_bounds_ok"]
        and intrinsic["final_bounds"]["bias_bounds_ok"]
        and intrinsic["clone_structural_exact"] and intrinsic["checkpoint_structural_exact"]
        and heredity["structural_exact"] and heredity["newborn_learned_delta_zero"]
        and intrinsic_exact_repeat and role_recode_exact
        and int(ca["node_period_mutations"]) > 0 and int(ca["node_bias_mutations"]) > 0 and int(ca["node_retention_mutations"]) > 0
        and coexist["final_bounds"]["period_bounds_ok"] and coexist["final_bounds"]["bias_bounds_ok"] and coexist["final_bounds"]["structure_bounds_ok"]
        and coexist["clone_structural_exact"] and coexist["checkpoint_structural_exact"]
    )
    record = {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "control": control,
        "intrinsic_only": intrinsic,
        "intrinsic_repeatability_exact": intrinsic_exact_repeat,
        "role_recode_output_ports": [1, 7],
        "role_recode_intrinsic_trajectory_exact": role_recode_exact,
        "mutated_variant_heredity_probe": heredity,
        "coexistence": coexist,
        "default_off_config_identity_exact": _default_off_identity_exact(p),
        "seed_qualified": qualified,
    }
    record["record_sha256"] = canonical_sha256(record)
    return record


def _coexistence_coverage(records: list[dict[str, Any]]) -> dict[str, Any]:
    fields = (
        "node_expression_mutations", "node_operator_mutations", "node_phase_mutations",
        "node_input_mutations", "node_output_mutations", "node_modulation_mutations",
        "node_retention_mutations", "edge_expression_mutations", "edge_routing_mutations",
        "edge_parameter_mutations", "node_period_mutations", "node_bias_mutations",
    )
    totals = {name: 0 for name in fields}
    for record in records:
        accounting = record["coexistence"]["topology_accounting"]
        for name in fields:
            totals[name] += int(accounting[name])
    return {"totals": totals, "all_registered_families_positive": all(v > 0 for v in totals.values())}


def run_study(*, target: Path, output_root: Path) -> dict[str, Any]:
    verification = verify_target(target=target)
    if output_root.exists() and any(output_root.iterdir()):
        raise FileExistsError(f"single-use output root not empty: {output_root}")
    output_root.mkdir(parents=True, exist_ok=True)
    target_data = json.loads(target.read_text())
    params = target_data["parameters"]
    p = Parameters(
        seeds=tuple(target_data["seeds"]), lineages=int(params["lineages"]), replacement_generations=int(params["replacement_generations"]),
        max_activation_period=int(params["max_activation_period"]), bias_mutation_std=float(params["bias_mutation_std"]),
        bias_min=float(params["bias_min"]), bias_max=float(params["bias_max"]), retention_mutation_std=float(params["retention_mutation_std"]),
        retention_min=float(params["retention_min"]), retention_max=float(params["retention_max"]), generic_field_probability=float(params["generic_field_probability"]),
        intrinsic_field_probability=float(params["intrinsic_field_probability"]), max_expressed_nodes=int(params["max_expressed_nodes"]), max_expressed_edges=int(params["max_expressed_edges"]),
    )
    p.validate()
    records = [_seed_record(p, seed=seed) for seed in p.seeds]
    for record in records:
        path = output_root / f"seed_{record['seed']}.json"
        path.write_text(json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    coverage = _coexistence_coverage(records)
    qualified = bool(
        all(r["seed_qualified"] and r["default_off_config_identity_exact"] for r in records)
        and coverage["all_registered_families_positive"]
    )
    report = {
        "schema": REPORT_SCHEMA,
        "target_canonical_sha256": verification["canonical_sha256"],
        "target_file_sha256": verification["file_sha256"],
        "seed_count": len(records),
        "qualified_seed_count": sum(bool(r["seed_qualified"]) for r in records),
        "coexistence_mutation_coverage": coverage,
        "qualified": qualified,
        "selection_qualification": False,
        "V7_authorized": False,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "claim_boundary": target_data["claim_boundary"],
        "seed_record_sha256": {str(r["seed"]): r["record_sha256"] for r in records},
    }
    report["study_sha256"] = canonical_sha256(report)
    (output_root / "study_report.json").write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    manifest = {
        "schema": "se-subject-vm-node-intrinsic-evolvability-source-health-artifact-manifest-v1",
        "target_file_sha256": verification["file_sha256"],
        "study_sha256": report["study_sha256"],
        "files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output_root.glob("*.json")) if p.name != "artifact_manifest.json"},
    }
    (output_root / "artifact_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target"); verify.add_argument("--target", required=True)
    run = sub.add_parser("run"); run.add_argument("--target", required=True); run.add_argument("--output-root", required=True)
    args = parser.parse_args()
    if args.command == "verify-target":
        out = verify_target(target=Path(args.target))
    else:
        out = run_study(target=Path(args.target), output_root=Path(args.output_root))
    print(json.dumps(out, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
