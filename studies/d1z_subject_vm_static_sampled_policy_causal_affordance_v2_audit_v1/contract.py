"""Zero-Simulation sampled-policy causal-overlap static affordance v2 audit.

This study does not change SubjectVM runtime semantics.  It versions the static
capability screen used with sampled-policy causal-ancestry eligibility so that
an otherwise local-eligible mutable parameter must have structural potential to
lie on a same-tick policy-output causal path.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]

V1_PATH = PROJECT / "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py"
V3_PATH = PROJECT / "studies/d1z_subject_vm_sampled_policy_selection_integrated_v3/contract.py"
V4_PATH = PROJECT / "studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/contract.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


V1 = _load("static_affordance_v1_owner", V1_PATH)
V3 = _load("integrated_selection_v3_owner", V3_PATH)
V4 = _load("integrated_selection_v4_owner", V4_PATH)

from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG

STUDY_ID = "SUBJECT-NN-STATIC-SAMPLED-POLICY-CAUSAL-AFFORDANCE-V2-AUDIT"
TARGET_SCHEMA = "se-subject-vm-static-sampled-policy-causal-affordance-v2-audit-target-v1"
AUDIT_SCHEMA = "se-subject-vm-static-sampled-policy-causal-affordance-v2-audit-result-v1"
STATIC_AFFORDANCE_SCHEMA_V1 = "static-policy-learning-affordance-v1"
STATIC_AFFORDANCE_SCHEMA_V2 = "static-sampled-policy-causal-learning-affordance-v2"
INITIAL_ENTITIES = 24
FRESH_FAMILY = "329xxx"
FRESH_STRUCTURE_CANDIDATE_SEEDS = {
    "P1": tuple(range(329101, 329125)),
    "P2": tuple(range(329125, 329149)),
}
FRESH_SEED_REJECTIONS = {
    "324xxx": "external independent token 324921",
    "325xxx": "external independent token 325368",
    "326xxx": "tracked independent token 326993",
    "327xxx": "tracked independent token 327689",
    "328xxx": "tracked independent token 328125",
}


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _endpoint_valid(storage: Any, row: int, source: int, target: int) -> bool:
    return (
        0 <= int(source) < int(storage.node_capacity)
        and 0 <= int(target) < int(storage.node_capacity)
        and bool(storage.node_expressed[int(row), int(source)])
        and bool(storage.node_expressed[int(row), int(target)])
    )


def policy_output_nodes(storage: Any, row: int) -> np.ndarray:
    r = int(row)
    return np.flatnonzero(
        np.asarray(storage.node_expressed[r], dtype=bool)
        & (np.asarray(storage.node_output_port[r]) >= 0)
        & (np.asarray(storage.node_output_gate[r]) != 0.0)
    ).astype(np.int32)


def policy_causal_reachable_nodes(storage: Any, row: int) -> np.ndarray:
    """Static upper bound for same-tick node-value ancestry into policy outputs.

    A downstream propagation edge must already transmit node value in the
    inherited graph: expressed, activation-enabled, zero-delay, positive
    bandwidth and nonzero inherited forward gate.  Zero-delay graph validity
    already requires strictly increasing activation phase, but it is asserted
    here so the static contract remains explicit.
    """
    r = int(row)
    reachable = np.zeros(int(storage.node_capacity), dtype=bool)
    outputs = policy_output_nodes(storage, r)
    reachable[outputs] = True
    if outputs.size == 0 or int(storage.edge_capacity) == 0:
        return reachable

    edges: list[tuple[int, int]] = []
    for edge in np.flatnonzero(np.asarray(storage.edge_expressed[r], dtype=bool)).tolist():
        source = int(storage.edge_source[r, edge])
        target = int(storage.edge_target[r, edge])
        if not _endpoint_valid(storage, r, source, target):
            continue
        if int(storage.edge_phase_mask[r, edge] & ACTIVATION_PHASE_MASK) == 0:
            continue
        if int(storage.edge_delay[r, edge]) != 0:
            continue
        if float(storage.edge_bandwidth[r, edge]) <= 0.0:
            continue
        if float(storage.edge_forward_gate[r, edge]) == 0.0:
            continue
        if int(storage.node_activation_phase[r, source]) >= int(storage.node_activation_phase[r, target]):
            continue
        edges.append((source, target))

    changed = True
    while changed:
        changed = False
        for source, target in edges:
            if bool(reachable[target]) and not bool(reachable[source]):
                reachable[source] = True
                changed = True
    return reachable


def sampled_policy_causal_overlap_record(storage: Any, row: int) -> dict[str, Any]:
    r = int(row)
    reachable = policy_causal_reachable_nodes(storage, r)
    expressed = np.asarray(storage.node_expressed[r], dtype=bool)
    eligible_nodes = (
        expressed
        & ((np.asarray(storage.node_plasticity_flags[r]) & LOCAL_ELIGIBILITY_FLAG) != 0)
        & (np.asarray(storage.node_eligibility_gate[r]) != 0.0)
    )
    node_overlap = eligible_nodes & reachable

    eligible_edge_indices: list[int] = []
    causal_edge_indices: list[int] = []
    for edge in np.flatnonzero(np.asarray(storage.edge_expressed[r], dtype=bool)).tolist():
        source = int(storage.edge_source[r, edge])
        target = int(storage.edge_target[r, edge])
        if not _endpoint_valid(storage, r, source, target):
            continue
        if int(storage.edge_phase_mask[r, edge] & ACTIVATION_PHASE_MASK) == 0:
            continue
        if float(storage.edge_bandwidth[r, edge]) <= 0.0:
            continue
        if int(storage.plasticity_flags[r, edge] & LOCAL_ELIGIBILITY_FLAG) == 0:
            continue
        if float(storage.edge_eligibility_gate[r, edge]) == 0.0:
            continue
        eligible_edge_indices.append(int(edge))
        # The learned parameter is this edge's forward gate itself.  Its local
        # gate derivative can be nonzero even when the inherited forward gate
        # is zero and for a one-tick delayed source.  Only the target must have
        # structural same-tick downstream potential into an Action output.
        if bool(reachable[target]):
            causal_edge_indices.append(int(edge))

    return {
        "policy_output_node_count": int(policy_output_nodes(storage, r).size),
        "policy_causal_reachable_node_count": int(np.count_nonzero(reachable)),
        "local_eligible_node_count": int(np.count_nonzero(eligible_nodes)),
        "local_eligible_policy_causal_node_count": int(np.count_nonzero(node_overlap)),
        "local_eligible_edge_count": int(len(eligible_edge_indices)),
        "local_eligible_policy_causal_edge_count": int(len(causal_edge_indices)),
        "sampled_policy_causal_overlap_potential": bool(np.any(node_overlap) or causal_edge_indices),
    }


def static_affordance_v2_record(storage: Any, row: int) -> dict[str, Any]:
    v1 = V1.static_affordance_record(storage, int(row))
    overlap = sampled_policy_causal_overlap_record(storage, int(row))
    return {
        "schema": STATIC_AFFORDANCE_SCHEMA_V2,
        "historical_schema": STATIC_AFFORDANCE_SCHEMA_V1,
        "structural_arrays_only": True,
        "world_or_fitness_outcome_used": False,
        "policy_output_potential": bool(v1["policy_output_potential"]),
        "fact_causal_modulation_potential": bool(v1["fact_causal_modulation_potential"]),
        "local_eligibility_potential": bool(v1["local_eligibility_potential"]),
        "static_write_affordance_v1": bool(v1["static_write_affordance"]),
        "static_policy_learning_affordance_v1": bool(v1["static_policy_learning_affordance"]),
        **overlap,
        "static_sampled_policy_causal_learning_affordance": bool(
            v1["static_policy_learning_affordance"]
            and overlap["sampled_policy_causal_overlap_potential"]
        ),
    }


def _candidate_runtime(seed: int):
    return V1._candidate_runtime(int(seed))


def candidate_supply(seeds: tuple[int, ...]) -> dict[str, Any]:
    v1_count = 0
    v2_count = 0
    v2_descriptors: list[dict[str, Any]] = []
    per_seed: dict[str, dict[str, int]] = {}
    for seed in seeds:
        runtime = _candidate_runtime(int(seed))
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("static candidate runtime lacks storage")
        seed_v1 = 0
        seed_v2 = 0
        for row in range(INITIAL_ENTITIES):
            record = static_affordance_v2_record(storage, row)
            if record["static_policy_learning_affordance_v1"]:
                seed_v1 += 1
                v1_count += 1
            if not record["static_sampled_policy_causal_learning_affordance"]:
                continue
            seed_v2 += 1
            v2_count += 1
            v2_descriptors.append(
                {
                    "candidate_seed": int(seed),
                    "source_row": int(row),
                    "structural_sha256": V1.structural_hash(storage, row),
                    "affordance_schema": STATIC_AFFORDANCE_SCHEMA_V2,
                }
            )
        per_seed[str(int(seed))] = {"v1": int(seed_v1), "v2": int(seed_v2)}
    first24 = [dict(item) for item in v2_descriptors[:INITIAL_ENTITIES]]
    hashes = [str(item["structural_sha256"]) for item in first24]
    return {
        "candidate_seed_count": int(len(seeds)),
        "v1_positive": int(v1_count),
        "v2_positive": int(v2_count),
        "first24_available": bool(len(first24) == INITIAL_ENTITIES),
        "first24_unique": bool(len(first24) == INITIAL_ENTITIES and len(set(hashes)) == INITIAL_ENTITIES),
        "first24_descriptor_sha256": canonical_sha256(first24) if len(first24) == INITIAL_ENTITIES else None,
        "per_seed": per_seed,
        "descriptors": v2_descriptors,
    }


def _selected_panel_audit(owner: Any, panel: str) -> dict[str, Any]:
    descriptors, _, _ = owner.selected_panel_descriptors(panel)
    cache: dict[int, Any] = {}
    records: list[dict[str, Any]] = []
    for descriptor in descriptors:
        seed = int(descriptor["candidate_seed"])
        row = int(descriptor["source_row"])
        runtime = cache.setdefault(seed, owner.STATIC._candidate_runtime(seed))
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("selected static candidate runtime lacks storage")
        digest = owner.STATIC.structural_hash(storage, row)
        if digest != str(descriptor["structural_sha256"]):
            raise ValueError("historical descriptor structural hash mismatch")
        record = static_affordance_v2_record(storage, row)
        records.append(
            {
                "structure_index": len(records),
                "candidate_seed": seed,
                "source_row": row,
                "structural_sha256": digest,
                "v1": bool(record["static_policy_learning_affordance_v1"]),
                "v2": bool(record["static_sampled_policy_causal_learning_affordance"]),
            }
        )
    return {
        "selected_count": len(records),
        "v1_positive": sum(int(x["v1"]) for x in records),
        "v2_positive": sum(int(x["v2"]) for x in records),
        "disconnected": sum(int(x["v1"] and not x["v2"]) for x in records),
        "records": records,
    }


def historical_selected_audit() -> dict[str, Any]:
    return {
        "V3": {panel: _selected_panel_audit(V3, panel) for panel in ("P1", "P2")},
        "V4": {panel: _selected_panel_audit(V4, panel) for panel in ("P1", "P2")},
    }


def fresh_supply_audit() -> dict[str, Any]:
    return {panel: candidate_supply(FRESH_STRUCTURE_CANDIDATE_SEEDS[panel]) for panel in ("P1", "P2")}


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1"
    return (
        "docs/迭代/v0.380_valid_v4_mediation_alignment_sampled_policy_affordance_source-first审查.md",
        "docs/迭代/v0.381_static_sampled_policy_causal_affordance_v2资格预注册.md",
        f"{base}/README.md",
        f"{base}/contract.py",
        f"{base}/test_contract.py",
        f"{base}/run_audit.py",
        "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py",
        "src/se/subject_vm/policy_decision_eligibility.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/storage.py",
        "pyproject.toml",
        "src/se/__init__.py",
    )


def build_target() -> dict[str, Any]:
    historical = historical_selected_audit()
    fresh = fresh_supply_audit()
    return {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "classifier": {
            "schema": STATIC_AFFORDANCE_SCHEMA_V2,
            "historical_v1_schema": STATIC_AFFORDANCE_SCHEMA_V1,
            "only_structural_arrays": True,
            "world_or_fitness_outcome_used": False,
            "requires_v1_fact_causal_modulation": True,
            "requires_local_eligible_parameter_policy_causal_overlap": True,
            "dynamic_execution_or_policy_mark_guaranteed": False,
            "production_runtime_change": False,
            "historical_v1_rewrite": False,
        },
        "historical_selected_audit": {
            version: {
                panel: {
                    "selected_count": int(data["selected_count"]),
                    "v1_positive": int(data["v1_positive"]),
                    "v2_positive": int(data["v2_positive"]),
                    "disconnected": int(data["disconnected"]),
                }
                for panel, data in panels.items()
            }
            for version, panels in historical.items()
        },
        "fresh_seed_audit": {
            "rejected_families": dict(FRESH_SEED_REJECTIONS),
            "selected_family": FRESH_FAMILY,
            "P1": list(FRESH_STRUCTURE_CANDIDATE_SEEDS["P1"]),
            "P2": list(FRESH_STRUCTURE_CANDIDATE_SEEDS["P2"]),
            "family_rule": "first complete clean independent six-digit family after retired 323xxx",
        },
        "fresh_supply": {
            panel: {
                "candidate_seed_count": int(data["candidate_seed_count"]),
                "v1_positive": int(data["v1_positive"]),
                "v2_positive": int(data["v2_positive"]),
                "first24_available": bool(data["first24_available"]),
                "first24_unique": bool(data["first24_unique"]),
                "first24_descriptor_sha256": data["first24_descriptor_sha256"],
            }
            for panel, data in fresh.items()
        },
        "selection_contract": {
            "fresh_selection_target_authorized": False,
            "same_owner_B2_changed": False,
            "learner_policy_reproduction_changed": False,
            "fitness_or_value_label": False,
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(PROJECT / path)} for path in target_source_paths()
        ],
        "claim_boundary": "Zero-Simulation static capability classification only. v2 is a necessary structural potential under sampled-policy causal-ancestry eligibility; it does not guarantee a policy mark, persistent write, B2, reproduction, fitness, Selection qualification, or authorize an automatic fresh Selection target.",
    }


def verify_target(target: dict[str, Any]) -> None:
    if target.get("schema") != TARGET_SCHEMA or target.get("study_id") != STUDY_ID:
        raise ValueError("target schema/study mismatch")
    if int(target.get("simulation_runs", -1)) != 0 or int(target.get("simulation_step_calls", -1)) != 0:
        raise ValueError("static audit target must be zero-Simulation")
    for item in target.get("source_identity", []):
        path = PROJECT / str(item["path"])
        if file_sha256(path) != str(item["sha256"]):
            raise ValueError(f"target source identity drift: {item['path']}")
    rebuilt = build_target()
    if canonical_sha256(rebuilt) != canonical_sha256(target):
        raise ValueError("target deterministic rebuild mismatch")
