from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.subject_vm import (
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
    SubjectVMRuntime,
    validate_subject_vm_config,
)
from se.subject_vm.lifecycle import _draw, _identity_seed

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-cognition-subject-vm-input-binding-production-profile-preflight-v1"
IDENTITY_COUNT = 4096
CHILD_ENTITY_BASE = 5_630_000
CHILD_SUBJECT_BASE = 6_630_000
PARENT_ENTITY_ID = 1001
PARENT_SUBJECT_ID = 5001
FIELD_RATE = 0.65
STANDING_OWNER = 0.75
ECOLOGICAL_OWNER = 0.01

TOPOLOGY_NODE_ARRAYS = (
    "node_operator_id",
    "node_activation_phase",
    "node_input_port",
    "node_input_gate",
    "node_trace_port",
    "node_trace_gate",
    "node_modulation_gate",
)
TOPOLOGY_EDGE_ARRAYS = (
    "edge_source",
    "edge_target",
    "edge_forward_gate",
    "edge_bandwidth",
    "edge_delay",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _config(profile: str):
    base = _subject_vm_config(Parameters(), plasticity_enabled=True, mutation_profile=profile)
    candidate = replace(
        base,
        topology_evolution=replace(
            base.topology_evolution,
            node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
            node_input_disable_probability=0.0,
            node_input_presence_probability=FIELD_RATE,
        ),
    )
    validate_subject_vm_config(candidate)
    return base, candidate


def _flat(value: Any, prefix: str = "") -> dict[str, Any]:
    if hasattr(value, "__dataclass_fields__"):
        value = asdict(value)
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in value.items():
            out.update(_flat(v, f"{prefix}.{k}" if prefix else str(k)))
        return out
    return {prefix: value}


def _config_diff(base: Any, candidate: Any) -> dict[str, list[Any]]:
    a, b = _flat(base), _flat(candidate)
    return {k: [a[k], b[k]] for k in a if a[k] != b[k]}


def _runtime(cfg: Any) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([PARENT_ENTITY_ID, 1002], dtype=np.uint64),
        subject_ids=np.asarray([PARENT_SUBJECT_ID, 5002], dtype=np.uint64),
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :] = False
    storage.node_expressed[0, :8] = True
    storage.node_operator_id[0, :8] = np.uint16(0)
    storage.node_activation_period[0, :8] = np.uint16(1)
    storage.node_input_port[0, :] = np.int16(-1)
    storage.node_input_gate[0, :] = np.float32(0.0)
    for node in range(0, 8, 2):
        storage.node_input_port[0, node] = np.int16(node % 4)
        storage.node_input_gate[0, node] = np.float32(0.25)
    storage.edge_expressed[0, :] = False
    storage.edge_expressed[0, :8] = True
    for edge in range(8):
        storage.edge_source[0, edge] = np.int32(edge)
        storage.edge_target[0, edge] = np.int32((edge + 1) % 8)
        storage.edge_forward_gate[0, edge] = np.float32(0.5)
        storage.edge_bandwidth[0, edge] = np.float32(1.0)
        storage.edge_delay[0, edge] = np.uint16(1)
    storage.validate_internal()
    return runtime


def _delta(before: dict[str, Any], after: dict[str, Any]) -> dict[str, int]:
    out: dict[str, int] = {}
    for key, value in before.items():
        if isinstance(value, float):
            continue
        out[key] = int(after[key]) - int(value)
    return out


def _child_topology(runtime: SubjectVMRuntime) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    return {
        name: getattr(storage, name)[1].tolist()
        for name in (*TOPOLOGY_NODE_ARRAYS, *TOPOLOGY_EDGE_ARRAYS)
    }


def _changed_node_hosts(runtime: SubjectVMRuntime) -> set[int]:
    storage = runtime.storage
    assert storage is not None
    changed: set[int] = set()
    for name in TOPOLOGY_NODE_ARRAYS:
        a = getattr(storage, name)[0]
        b = getattr(storage, name)[1]
        if a.ndim == 1:
            indices = np.flatnonzero(a != b)
        else:
            axes = tuple(range(1, a.ndim))
            indices = np.flatnonzero(np.any(a != b, axis=axes))
        changed.update(int(x) for x in indices.tolist())
    return changed


def _changed_field_count(delta: dict[str, int]) -> int:
    return (
        delta["node_expression_mutations"]
        + delta["node_operator_mutations"]
        + delta["node_phase_mutations"]
        + delta["node_period_mutations"]
        + delta["node_bias_mutations"]
        + delta["node_input_mutations"]
        + delta["node_trace_mutations"]
        + delta["node_output_mutations"]
        + delta["node_modulation_mutations"]
        + delta["node_retention_mutations"]
        + delta["edge_expression_mutations"]
        + delta["edge_routing_mutations"]
        + 2 * delta["edge_parameter_mutations"]
    )


def _birth(runtime: SubjectVMRuntime, child_entity: int, child_subject: int) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    runtime.release_deaths(
        np.asarray([1], dtype=np.int32),
        storage.owner_entity_id.copy(),
        storage.owner_subject_id.copy(),
    )
    entity_ids = storage.owner_entity_id.copy()
    subject_ids = storage.owner_subject_id.copy()
    entity_ids[1] = np.uint64(child_entity)
    subject_ids[1] = np.uint64(child_subject)
    before = asdict(runtime.topology_evolution_accounting)
    runtime.inherit_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        entity_ids,
        subject_ids,
    )
    after = asdict(runtime.topology_evolution_accounting)
    delta = _delta(before, after)
    changed_fields = _changed_field_count(delta)
    cfg = runtime.storage.cfg.topology_evolution
    expected_cost = 0 if changed_fields == 0 else int(cfg.birth_mutation_base_cost_units) + changed_fields * int(cfg.birth_mutation_per_field_cost_units)
    if delta["birth_mutation_cost_units"] != expected_cost:
        raise RuntimeError(f"birth cost mismatch: {delta['birth_mutation_cost_units']} != {expected_cost}")
    if delta["node_input_mutations"] != delta["node_input_presence_mutations"] + delta["node_input_address_mutations"]:
        raise RuntimeError("input aggregate accounting drift")
    if delta["node_input_mutations"] > 1:
        raise RuntimeError("more than one realized input change in one birth")
    hosts = _changed_node_hosts(runtime)
    if len(hosts) > 1:
        raise RuntimeError(f"NGLK node-local host split: {hosts}")
    seed = _identity_seed(
        parent_entity_id=PARENT_ENTITY_ID,
        child_entity_id=child_entity,
        child_subject_id=child_subject,
    )
    owner_hit = _draw(seed, 80) < float(cfg.mutation_probability)
    if not owner_hit and any(delta[key] for key in delta if key not in {"inherited_births"}):
        raise RuntimeError("topology accounting changed without owner hit")
    return {
        "owner_hit": bool(owner_hit),
        "delta": delta,
        "changed_fields": changed_fields,
        "node_hosts": sorted(hosts),
        "topology": _child_topology(runtime),
    }


def _panel(profile: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    base, cfg = _config(profile)
    diff = _config_diff(base, cfg)
    expected_diff = {
        "topology_evolution.node_input_address_mutation_schema",
        "topology_evolution.node_input_presence_probability",
    }
    if set(diff) != expected_diff:
        raise RuntimeError(f"production profile diff drift: {diff}")
    runtime = _runtime(cfg)
    records: list[dict[str, Any]] = []
    aggregate = {
        "owner_hits": 0,
        "mutated_births": 0,
        "node_input_mutations": 0,
        "node_input_presence_mutations": 0,
        "node_input_address_mutations": 0,
        "node_input_address_suppressed_by_presence": 0,
        "node_input_address_unbound_noops": 0,
        "node_input_address_same_noops": 0,
        "birth_mutation_cost_units": 0,
        "nglk_host_violations": 0,
        "max_realized_input_changes_per_birth": 0,
    }
    digest = hashlib.sha256()
    for i in range(IDENTITY_COUNT):
        child_entity = CHILD_ENTITY_BASE + i
        child_subject = CHILD_SUBJECT_BASE + i
        rec = _birth(runtime, child_entity, child_subject)
        records.append(rec)
        aggregate["owner_hits"] += int(rec["owner_hit"])
        for key in (
            "mutated_births",
            "node_input_mutations",
            "node_input_presence_mutations",
            "node_input_address_mutations",
            "node_input_address_suppressed_by_presence",
            "node_input_address_unbound_noops",
            "node_input_address_same_noops",
            "birth_mutation_cost_units",
        ):
            aggregate[key] += int(rec["delta"][key])
        aggregate["max_realized_input_changes_per_birth"] = max(
            aggregate["max_realized_input_changes_per_birth"], int(rec["delta"]["node_input_mutations"])
        )
        digest.update(json.dumps({"i": i, "owner": rec["owner_hit"], "delta": rec["delta"], "topology": rec["topology"]}, sort_keys=True, separators=(",", ":")).encode())
    topo = cfg.topology_evolution
    return {
        "profile": profile,
        "owner_probability": float(topo.mutation_probability),
        "address_field_probability": float(topo.node_input_probability),
        "presence_field_probability": float(topo.node_input_presence_probability),
        "nglk_enabled": bool(cfg.node_local_mutation_linkage.enabled),
        "config_diff_from_current_production": diff,
        "aggregate": aggregate,
        "record_digest": digest.hexdigest(),
    }, records


def build_preflight() -> dict[str, Any]:
    standing, srec = _panel("standing")
    ecological, erec = _panel("ecological")
    subset_violations = 0
    subset_topology_mismatches = 0
    subset_accounting_mismatches = 0
    ecological_owner_hits = 0
    topology_counter_keys = tuple(k for k in srec[0]["delta"] if k not in {"inherited_births"})
    for a, b in zip(srec, erec, strict=True):
        if b["owner_hit"]:
            ecological_owner_hits += 1
            if not a["owner_hit"]:
                subset_violations += 1
            if a["topology"] != b["topology"]:
                subset_topology_mismatches += 1
            if any(a["delta"][k] != b["delta"][k] for k in topology_counter_keys):
                subset_accounting_mismatches += 1
    if subset_violations or subset_topology_mismatches or subset_accounting_mismatches:
        raise RuntimeError("standing/ecological deterministic subset identity failed")
    if ecological_owner_hits == 0:
        raise RuntimeError("fixed mechanical identity budget did not exercise ecological topology owner")

    base_standing, _ = _config("standing")
    tree_q = replace(
        base_standing,
        topology_evolution=replace(
            base_standing.topology_evolution,
            node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
            node_input_disable_probability=0.2,
            node_input_presence_probability=0.0,
        ),
    )
    validate_subject_vm_config(tree_q)

    body: dict[str, Any] = {
        "schema": SCHEMA,
        "evidence_class": "MECHANICAL_PRODUCTION_PROFILE_PREFLIGHT",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "future_seed_family_selected": False,
        "runtime_birth_executions": IDENTITY_COUNT * 2,
        "mechanical_identity": {
            "count": IDENTITY_COUNT,
            "child_entity_range": [CHILD_ENTITY_BASE, CHILD_ENTITY_BASE + IDENTITY_COUNT - 1],
            "child_subject_range": [CHILD_SUBJECT_BASE, CHILD_SUBJECT_BASE + IDENTITY_COUNT - 1],
            "budget_fixed_before_execution": True,
            "run_until_positive": False,
        },
        "source_identity": {
            rel: file_sha256(PROJECT / rel)
            for rel in (
                "src/se/subject_vm/lifecycle.py",
                "src/se/subject_vm/config.py",
                "src/se/subject_vm/topology_evolution.py",
                "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
                "docs/迭代/v0.562_generic_subject_vm_input_binding_operation_rate_authority_source-first审查.md",
            )
        },
        "standing": standing,
        "ecological": ecological,
        "paired_identity": {
            "ecological_owner_hits": ecological_owner_hits,
            "ecological_hits_subset_of_standing": True,
            "topology_identity_exact_on_ecological_owner_hit_subset": True,
            "accounting_identity_exact_on_ecological_owner_hit_subset": True,
            "subset_violations": 0,
            "topology_mismatches": 0,
            "accounting_mismatches": 0,
        },
        "compatibility": {
            "legacy_production_base_schema": base_standing.topology_evolution.node_input_address_mutation_schema,
            "legacy_presence_probability": float(base_standing.topology_evolution.node_input_presence_probability),
            "tree_q_mode_still_valid": True,
            "tree_q_fixture": 0.2,
        },
        "classification": "PRODUCTION_STANDING_ECOLOGICAL_INPUT_OPERATION_PROFILE_COMPOSITION_MECHANICALLY_QUALIFIED_SOURCE_HEALTH_DESIGN_REVIEW_NEXT",
        "fresh_supply_authorized": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_p0": "REVIEW_GENERIC_SUBJECT_VM_INPUT_BINDING_OPERATION_SOURCE_HEALTH_ESTIMAND_BUDGET",
    }
    body["canonical_sha256"] = canonical_sha256(body)
    return body


def main() -> None:
    value = build_preflight()
    target = STUDY / "preflight.json"
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"canonical_sha256": value["canonical_sha256"], "classification": value["classification"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
