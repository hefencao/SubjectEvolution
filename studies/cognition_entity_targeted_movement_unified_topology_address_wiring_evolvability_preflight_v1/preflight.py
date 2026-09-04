"""Zero-Simulation mechanical preflight for unified topology address-wiring evolvability."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, fields, is_dataclass, replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))
if str(PROJECT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT / "src"))

from se.cfg import validate_config
from se.subject_vm import (
    SubjectVMNodeLocalMutationLinkageConfig,
    SubjectVMRuntime,
)
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.topology_evolution import build_topology_physical_cost_batch
from se.experiments.catalytic_feedback_network_incubation_f1 import (
    Parameters as F1Parameters,
    _subject_vm_config as f1_subject_vm_config,
)
from se.experiments.subject_vm_feedback_mixing_standing_variation import (
    prime_role_free_mixing_standing_variation,
)

STUDY = Path(__file__).resolve().parent
REPORT = STUDY / "preflight.json"
SCHEMA = "se-entity-targeted-movement-unified-topology-address-wiring-preflight-v1"
MECHANICAL_SEED = 5_490_001
BIRTH_COUNT = 65_536
DEFAULT_WORKERS = 16
PARENT_ENTITY_ID = 5_490_000_001
PARENT_SUBJECT_ID = 6_490_000_001
CHILD_ENTITY_BASE = 5_491_000_000
CHILD_SUBJECT_BASE = 6_491_000_000
FROZEN_RUNNER = PROJECT / "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/run_panel.py"
FROZEN_RUNNER_CORE = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_frozen_runner() -> Any:
    runner_dir = str(FROZEN_RUNNER_CORE)
    if runner_dir not in sys.path:
        sys.path.insert(0, runner_dir)
    spec = importlib.util.spec_from_file_location("v0549_frozen422_runner", FROZEN_RUNNER)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen422 runner")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def minimal_subject_vm_config(*, profile: str, nglk: bool = True):
    if profile not in {"standing", "ecological"}:
        raise ValueError(profile)
    modern = unified_subject_vm_capability_config()
    f1 = f1_subject_vm_config(F1Parameters(), plasticity_enabled=True, mutation_profile=profile)
    cfg = replace(
        modern,
        topology_evolution=f1.topology_evolution,
        node_local_mutation_linkage=(
            f1.node_local_mutation_linkage
            if nglk
            else SubjectVMNodeLocalMutationLinkageConfig()
        ),
    )
    # No F1-specific feedback/reception stack is admitted by this preflight.
    if cfg.feedback_ingress.evolution.enabled:
        raise RuntimeError("minimal profile unexpectedly enables feedback-ingress evolution")
    if cfg.feedback_plasticity.evolution.enabled:
        raise RuntimeError("minimal profile unexpectedly enables plasticity evolution")
    if cfg.interaction_event_reception.enabled:
        raise RuntimeError("minimal profile unexpectedly enables interaction reception")
    return cfg


def _flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    if is_dataclass(value):
        out: dict[str, Any] = {}
        for field in fields(value):
            name = f"{prefix}.{field.name}" if prefix else field.name
            out.update(_flatten(getattr(value, field.name), name))
        return out
    if isinstance(value, tuple):
        return {prefix: value}
    return {prefix: value}


def _diff(a: Any, b: Any) -> list[tuple[str, Any, Any]]:
    left, right = _flatten(a), _flatten(b)
    return [
        (key, left.get(key), right.get(key))
        for key in sorted(set(left) | set(right))
        if left.get(key) != right.get(key)
    ]


def profile_audit() -> dict[str, Any]:
    frozen_module = _load_frozen_runner()
    frozen = frozen_module.build_config(MECHANICAL_SEED, ticks=1024)
    modern = unified_subject_vm_capability_config()
    standing = minimal_subject_vm_config(profile="standing", nglk=True)
    ecological = minimal_subject_vm_config(profile="ecological", nglk=True)
    standing_full = replace(frozen, subject_vm=standing)
    ecological_full = replace(frozen, subject_vm=ecological)
    validate_config(standing_full)
    validate_config(ecological_full)
    full_diff = _diff(frozen, standing_full)
    outside = [row for row in full_diff if not row[0].startswith("subject_vm.")]
    modern_diff = _diff(frozen.subject_vm, modern)
    names = subject_vm_input_port_names(modern.activation)
    current_ports = [names.index(f"entity-reference-{slot}-observed-current") for slot in range(1, 5)]
    return {
        "frozen422_to_unified_capability_diff_count": len(modern_diff),
        "frozen422_input_width": len(subject_vm_input_port_names(frozen.subject_vm.activation)),
        "unified_input_width": len(names),
        "trace_width": int(modern.trace.token_width),
        "entity_reference_token_ports": list(modern.activation.entity_reference_token_ports),
        "external_observed_current_input_ports": current_ports,
        "standing_full_config_diff_count": len(full_diff),
        "standing_outside_subject_vm_diff_count": len(outside),
        "standing_topology_owner_probability": float(standing.topology_evolution.mutation_probability),
        "ecological_topology_owner_probability": float(ecological.topology_evolution.mutation_probability),
        "node_input_probability": float(standing.topology_evolution.node_input_probability),
        "node_trace_probability": float(standing.topology_evolution.node_trace_probability),
        "node_expression_probability": float(standing.topology_evolution.node_expression_probability),
        "node_output_probability": float(standing.topology_evolution.node_output_probability),
        "edge_expression_probability": float(standing.topology_evolution.edge_expression_probability),
        "nglk_enabled": bool(standing.node_local_mutation_linkage.enabled),
        "feedback_ingress_evolution_enabled": bool(standing.feedback_ingress.evolution.enabled),
        "feedback_plasticity_evolution_enabled": bool(standing.feedback_plasticity.evolution.enabled),
        "interaction_event_reception_enabled": bool(standing.interaction_event_reception.enabled),
        "topology_physical_cost": asdict(standing.topology_evolution.physical_cost),
    }


def _new_runtime(*, nglk: bool) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray]:
    cfg = minimal_subject_vm_config(profile="standing", nglk=nglk)
    entity_ids = np.asarray([PARENT_ENTITY_ID, 0], dtype=np.uint64)
    subject_ids = np.asarray([PARENT_SUBJECT_ID, 0], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    prime_role_free_mixing_standing_variation(
        runtime, np.asarray([0], dtype=np.int32), seed=MECHANICAL_SEED
    )
    return runtime, entity_ids, subject_ids


def _active_projection(storage: Any, row: int, port_name: str, gate_name: str) -> tuple[int, float, int]:
    ports = getattr(storage, port_name)[row]
    active = np.flatnonzero(ports >= 0)
    if active.size > 1:
        raise RuntimeError(f"mechanical parent unexpectedly permits multiple {port_name} paths")
    if not active.size:
        return -1, 0.0, -1
    node = int(active[0])
    return int(ports[node]), float(getattr(storage, gate_name)[row, node]), node


def _empty_hist(width: int) -> list[int]:
    return [0 for _ in range(width)]


def _accounting_dict(value: Any) -> dict[str, int | float]:
    return {key: val for key, val in asdict(value).items()}


def _run_chunk(start: int, stop: int) -> dict[str, Any]:
    modern = unified_subject_vm_capability_config()
    names = subject_vm_input_port_names(modern.activation)
    input_width = len(names)
    trace_width = int(modern.trace.token_width)
    current_map = {
        names.index(f"entity-reference-{slot}-observed-current"): slot
        for slot in range(1, 5)
    }
    feature_maps = {
        feature: {
            names.index(f"entity-reference-{slot}-{feature}"): slot
            for slot in range(1, 5)
        }
        for feature in ("present", "observed-current", "retained-reference", "staleness-fraction")
    }
    on, on_entities, on_subjects = _new_runtime(nglk=True)
    off, off_entities, off_subjects = _new_runtime(nglk=False)
    input_hist = _empty_hist(input_width)
    trace_hist = _empty_hist(trace_width)
    stream_mismatch = 0
    active_both = 0
    on_same_host = 0
    off_same_host = 0
    direct_current_on = 0
    direct_current_off = 0
    feature_matching_on = {key: 0 for key in feature_maps}
    feature_matching_off = {key: 0 for key in feature_maps}
    parent_rows = np.asarray([0], dtype=np.int32)
    child_rows = np.asarray([1], dtype=np.int32)
    for index in range(start, stop):
        child_entity = CHILD_ENTITY_BASE + index
        child_subject = CHILD_SUBJECT_BASE + index
        for entities, subjects, runtime in (
            (on_entities, on_subjects, on),
            (off_entities, off_subjects, off),
        ):
            entities[1] = np.uint64(child_entity)
            subjects[1] = np.uint64(child_subject)
            runtime.inherit_births(parent_rows, child_rows, entities, subjects)
        on_input = _active_projection(on.storage, 1, "node_input_port", "node_input_gate")
        off_input = _active_projection(off.storage, 1, "node_input_port", "node_input_gate")
        on_trace = _active_projection(on.storage, 1, "node_trace_port", "node_trace_gate")
        off_trace = _active_projection(off.storage, 1, "node_trace_port", "node_trace_gate")
        if on_input[:2] != off_input[:2] or on_trace[:2] != off_trace[:2]:
            stream_mismatch += 1
        if on_input[0] >= 0:
            input_hist[on_input[0]] += 1
        if on_trace[0] >= 0:
            trace_hist[on_trace[0]] += 1
        if on_input[0] >= 0 and on_trace[0] >= 0:
            active_both += 1
            if on_input[2] == on_trace[2]:
                on_same_host += 1
            if off_input[2] == off_trace[2]:
                off_same_host += 1
        if on_input[0] in current_map and on_trace[0] == current_map[on_input[0]] and on_input[2] == on_trace[2]:
            direct_current_on += 1
        if off_input[0] in current_map and off_trace[0] == current_map[off_input[0]] and off_input[2] == off_trace[2]:
            direct_current_off += 1
        for feature, mapping in feature_maps.items():
            if on_input[0] in mapping and on_trace[0] == mapping[on_input[0]] and on_input[2] == on_trace[2]:
                feature_matching_on[feature] += 1
            if off_input[0] in mapping and off_trace[0] == mapping[off_input[0]] and off_input[2] == off_trace[2]:
                feature_matching_off[feature] += 1
    return {
        "start": start,
        "stop": stop,
        "births": stop - start,
        "input_hist": input_hist,
        "trace_hist": trace_hist,
        "stream_mismatch": stream_mismatch,
        "active_input_trace_births": active_both,
        "nglk_on_same_host_births": on_same_host,
        "nglk_off_same_host_births": off_same_host,
        "direct_observed_current_matching_trace_nglk_on": direct_current_on,
        "direct_observed_current_matching_trace_nglk_off": direct_current_off,
        "feature_matching_nglk_on": feature_matching_on,
        "feature_matching_nglk_off": feature_matching_off,
        "topology_accounting_nglk_on": _accounting_dict(on.topology_evolution_accounting),
        "topology_accounting_nglk_off": _accounting_dict(off.topology_evolution_accounting),
        "nglk_accounting_on": _accounting_dict(on.node_local_mutation_linkage_accounting),
        "nglk_accounting_off": _accounting_dict(off.node_local_mutation_linkage_accounting),
    }


def _sum_accounting(chunks: list[dict[str, Any]], key: str) -> dict[str, int | float]:
    fields_union = sorted({field for chunk in chunks for field in chunk[key]})
    return {
        field: sum(chunk[key][field] for chunk in chunks)
        for field in fields_union
    }


def _inheritance_fixture() -> dict[str, Any]:
    # Generic coordinate fixture only; it deliberately does not use entity/currentness coordinates.
    cfg = minimal_subject_vm_config(profile="standing", nglk=True)
    cfg = replace(
        cfg,
        topology_evolution=replace(cfg.topology_evolution, mutation_probability=0.0),
    )
    entity_ids = np.asarray([PARENT_ENTITY_ID, PARENT_ENTITY_ID + 1], dtype=np.uint64)
    subject_ids = np.asarray([PARENT_SUBJECT_ID, PARENT_SUBJECT_ID + 1], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    prime_role_free_mixing_standing_variation(runtime, np.asarray([0], dtype=np.int32), seed=MECHANICAL_SEED)
    storage = runtime.storage
    storage.node_input_port[0, 0] = np.int16(0)
    storage.node_input_gate[0, 0] = np.float32(0.5)
    storage.node_trace_port[0, 0] = np.int16(0)
    storage.node_trace_gate[0, 0] = np.float32(-0.5)
    storage.validate_internal()
    runtime.inherit_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        entity_ids,
        subject_ids,
    )
    exact = all(
        np.array_equal(getattr(storage, name)[0], getattr(storage, name)[1])
        for name in storage.structural_array_names()
    )
    cost = build_topology_physical_cost_batch(
        storage, rows=np.asarray([0, 1], dtype=np.int32), tick=0
    )
    return {
        "generic_structural_inheritance_exact": bool(exact),
        "parent_child_expressed_nodes": [int(v) for v in cost.expressed_node_count.tolist()],
        "parent_child_expressed_edges": [int(v) for v in cost.expressed_edge_count.tolist()],
        "parent_child_cost_units": [int(v) for v in cost.counted_cost_units.tolist()],
        "parent_child_energy_cost": [float(v) for v in cost.energy_cost.tolist()],
    }


def _source_paths() -> list[Path]:
    rel = [
        "src/se/subject_vm/profiles.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/topology_evolution.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
        "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/run_panel.py",
        "docs/迭代/v0.548_current-observed_entity_targeted_move_social_unified_topology_evolvability_profile_composition_source-first审查.md",
        "studies/cognition_entity_targeted_movement_unified_topology_address_wiring_evolvability_preflight_v1/preflight.py",
    ]
    return [PROJECT / path for path in rel]


def build_report(*, max_workers: int = DEFAULT_WORKERS) -> dict[str, Any]:
    if max_workers < 1:
        raise ValueError("max_workers must be positive")
    audit = profile_audit()
    chunk_size = BIRTH_COUNT // max_workers
    ranges = []
    start = 0
    for worker in range(max_workers):
        stop = BIRTH_COUNT if worker == max_workers - 1 else start + chunk_size
        ranges.append((start, stop))
        start = stop
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        chunks = list(pool.map(_run_chunk_star, ranges))
    chunks.sort(key=lambda item: item["start"])
    if sum(chunk["births"] for chunk in chunks) != BIRTH_COUNT:
        raise RuntimeError("mechanical birth budget drift")
    input_hist = np.sum(np.asarray([chunk["input_hist"] for chunk in chunks], dtype=np.int64), axis=0)
    trace_hist = np.sum(np.asarray([chunk["trace_hist"] for chunk in chunks], dtype=np.int64), axis=0)
    topo_on = _sum_accounting(chunks, "topology_accounting_nglk_on")
    topo_off = _sum_accounting(chunks, "topology_accounting_nglk_off")
    nglk_on = _sum_accounting(chunks, "nglk_accounting_on")
    nglk_off = _sum_accounting(chunks, "nglk_accounting_off")
    if topo_on != topo_off:
        raise RuntimeError("NGLK changed topology owner/field marginal accounting")
    # edge_parameter is one accounting event but mutates two charged fields:
    # forward gate and bandwidth. All other topology mutation counters map 1:1
    # to changed_fields in the production owner.
    field_mutations = sum(
        int(topo_on[name])
        for name in topo_on
        if name.endswith("_mutations") and name not in {"mutated_births"}
    ) + int(topo_on["edge_parameter_mutations"])
    expected_birth_cost = int(topo_on["mutated_births"]) * 2 + field_mutations
    if expected_birth_cost != int(topo_on["birth_mutation_cost_units"]):
        raise RuntimeError("topology birth mutation cost reconstruction drift")
    active_input = int(input_hist.sum())
    active_trace = int(trace_hist.sum())
    unsigned = {
        "schema": SCHEMA,
        "mechanical_seed": MECHANICAL_SEED,
        "mechanical_identity_budget": BIRTH_COUNT,
        "max_workers": max_workers,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "future_seed_family_selected": False,
        "profile_audit": audit,
        "paired_nglk_contract": {
            "stream_mismatch_count": sum(int(c["stream_mismatch"]) for c in chunks),
            "active_input_trace_births": sum(int(c["active_input_trace_births"]) for c in chunks),
            "nglk_on_same_host_births": sum(int(c["nglk_on_same_host_births"]) for c in chunks),
            "nglk_off_same_host_births": sum(int(c["nglk_off_same_host_births"]) for c in chunks),
            "topology_accounting_exact_between_nglk_on_off": topo_on == topo_off,
            "nglk_on_accounting": nglk_on,
            "nglk_off_accounting": nglk_off,
        },
        "topology_accounting": topo_on,
        "cost_reconstruction": {
            "mutated_birth_base_cost_units": int(topo_on["mutated_births"]) * 2,
            "mutated_field_cost_units": field_mutations,
            "expected_birth_mutation_cost_units": expected_birth_cost,
            "actual_birth_mutation_cost_units": int(topo_on["birth_mutation_cost_units"]),
            "exact": expected_birth_cost == int(topo_on["birth_mutation_cost_units"]),
        },
        "role_neutral_coordinate_supply": {
            "input_active_rows": active_input,
            "input_field_mutations": int(topo_on["node_input_mutations"]),
            "input_disabled_mutations": int(topo_on["node_input_mutations"]) - active_input,
            "input_no_field_mutation_births": BIRTH_COUNT - int(topo_on["node_input_mutations"]),
            "input_active_coordinate_support_count": int(np.count_nonzero(input_hist)),
            "input_coordinate_counts": [int(v) for v in input_hist.tolist()],
            "trace_active_rows": active_trace,
            "trace_field_mutations": int(topo_on["node_trace_mutations"]),
            "trace_disabled_mutations": int(topo_on["node_trace_mutations"]) - active_trace,
            "trace_no_field_mutation_births": BIRTH_COUNT - int(topo_on["node_trace_mutations"]),
            "trace_active_coordinate_support_count": int(np.count_nonzero(trace_hist)),
            "trace_coordinate_counts": [int(v) for v in trace_hist.tolist()],
        },
        "descriptive_address_projection": {
            "direct_observed_current_matching_trace_nglk_on": sum(int(c["direct_observed_current_matching_trace_nglk_on"]) for c in chunks),
            "direct_observed_current_matching_trace_nglk_off": sum(int(c["direct_observed_current_matching_trace_nglk_off"]) for c in chunks),
            "feature_matching_nglk_on": {
                feature: sum(int(c["feature_matching_nglk_on"][feature]) for c in chunks)
                for feature in ("present", "observed-current", "retained-reference", "staleness-fraction")
            },
            "feature_matching_nglk_off": {
                feature: sum(int(c["feature_matching_nglk_off"][feature]) for c in chunks)
                for feature in ("present", "observed-current", "retained-reference", "staleness-fraction")
            },
            "used_for_identity_selection": False,
            "used_as_scientific_prevalence": False,
        },
        "inheritance_fixture": _inheritance_fixture(),
        "source_identity": [
            {"path": str(path.relative_to(PROJECT)), "sha256": file_sha256(path)}
            for path in _source_paths()
        ],
        "claim_boundary": (
            "Mechanical zero-Simulation source-health only. The fixed identity budget executes every paired birth and may demonstrate generic address-wiring reachability; it is not natural prevalence, fitness, contact, Selection, or evidence that ecological 0.01 is adequate. Standing 0.75 is not authorized for world execution."
        ),
    }
    report = {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    return report


def _run_chunk_star(pair: tuple[int, int]) -> dict[str, Any]:
    return _run_chunk(*pair)


def verify_report() -> dict[str, Any]:
    data = json.loads(REPORT.read_text())
    unsigned = {key: value for key, value in data.items() if key != "canonical_sha256"}
    if data.get("canonical_sha256") != canonical_sha256(unsigned):
        raise ValueError("preflight canonical mismatch")
    if int(data["mechanical_identity_budget"]) != BIRTH_COUNT:
        raise ValueError("mechanical identity budget drift")
    if data["simulation_runs"] != 0 or data["simulation_step_calls"] != 0:
        raise ValueError("preflight must remain zero-Simulation")
    return data


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    build = sub.add_parser("build")
    build.add_argument("--max-workers", type=int, default=DEFAULT_WORKERS)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.cmd == "build":
        data = build_report(max_workers=args.max_workers)
        print(json.dumps({"canonical_sha256": data["canonical_sha256"], "mechanical_identity_budget": BIRTH_COUNT}, sort_keys=True))
    else:
        data = verify_report()
        print(json.dumps({"canonical_sha256": data["canonical_sha256"], "mechanical_identity_budget": BIRTH_COUNT}, sort_keys=True))


if __name__ == "__main__":
    main()
