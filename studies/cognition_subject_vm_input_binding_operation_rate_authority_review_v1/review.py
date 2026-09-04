from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.subject_vm import (
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    validate_subject_vm_config,
)

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-cognition-subject-vm-input-binding-operation-rate-authority-review-v1"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


def _flat(value: Any, prefix: str = "") -> dict[str, Any]:
    if hasattr(value, "__dataclass_fields__"):
        value = asdict(value)
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, child in value.items():
            out.update(_flat(child, f"{prefix}.{key}" if prefix else str(key)))
        return out
    return {prefix: value}


def _candidate(profile: str):
    base = _subject_vm_config(Parameters(), plasticity_enabled=True, mutation_profile=profile)
    topo = replace(
        base.topology_evolution,
        node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        node_input_disable_probability=0.0,
        node_input_presence_probability=0.65,
    )
    candidate = replace(base, topology_evolution=topo)
    validate_subject_vm_config(candidate)
    a, b = _flat(base), _flat(candidate)
    diff = {key: [a[key], b[key]] for key in a if a[key] != b[key]}
    return base, candidate, diff


def build_review() -> dict[str, Any]:
    authority = (PROJECT / "docs/迭代/v0.431_existing_generic_birth_mutation_profiles_full_support_source-first审查.md").read_text()
    linkage = (PROJECT / "docs/迭代/v0.456_generic_node_local_birth_mutation_host_linkage工程实现.md").read_text()
    production = (PROJECT / "docs/迭代/v0.458_production_f1_unified_subject_vm_profile工程实现.md").read_text()
    admission = (PROJECT / "docs/迭代/v0.558_generic_subject_vm_input_binding_state_address_mutation_factorization_mechanism_admission_source-first审查.md").read_text()

    authority_facts = {
        "generic_topology_field_anchor_065": "topology / feedback ingress / modulation：**0.65**" in authority,
        "standing_owner_anchor_075": "**0.75**" in authority and "standing birth incidence" in authority,
        "ecological_owner_anchor_001": "**0.01**" in authority and "ecological owner birth incidence" in authority,
        "production_unified_repeats_anchors": "standing owner mutation probability `0.75`" in production and "ecological owner mutation probability `0.01`" in production and "generic field anchor `0.65`" in production,
        "nglk_input_is_generic_node_local_field": "topology 的 node-local operator / phase / input / trace / output" in linkage,
        "presence_admitted_as_generic_topology_field_operation": "presence edit如果后续工程化，应是普通 generic topology field operation" in admission,
    }
    if not all(authority_facts.values()):
        raise RuntimeError(f"rate authority source drift: {authority_facts}")

    profiles: dict[str, Any] = {}
    for name, expected_owner in (("standing", 0.75), ("ecological", 0.01)):
        base, candidate, diff = _candidate(name)
        topo = candidate.topology_evolution
        nglk = asdict(candidate.node_local_mutation_linkage)
        profiles[name] = {
            "owner_mutation_probability": float(topo.mutation_probability),
            "address_field_probability": float(topo.node_input_probability),
            "presence_field_probability": float(topo.node_input_presence_probability),
            "schema": topo.node_input_address_mutation_schema,
            "legacy_disable_probability": float(topo.node_input_disable_probability),
            "nglk": nglk,
            "config_diff_from_current_production": diff,
            "valid": True,
        }
        if float(topo.mutation_probability) != expected_owner:
            raise RuntimeError(f"{name} owner incidence drift")
        if float(topo.node_input_probability) != 0.65 or float(topo.node_input_presence_probability) != 0.65:
            raise RuntimeError(f"{name} generic field anchor drift")
        if set(diff) != {
            "topology_evolution.node_input_address_mutation_schema",
            "topology_evolution.node_input_presence_probability",
        }:
            raise RuntimeError(f"{name} composition scope drift: {diff}")
        if nglk != {"schema": "generic-node-local-birth-mutation-host-linkage-v1", "enabled": True}:
            raise RuntimeError(f"{name} NGLK drift: {nglk}")

    p = 0.65
    combined = {
        "per_field_anchor": p,
        "at_least_one_operation_gate_upper_bound": 1.0 - (1.0 - p) ** 2,
        "preserves_historical_single_input_field_total_incidence": False,
        "reason": "presence is an admitted additional generic field operation; reusing the per-field anchor adds a degree of freedom rather than preserving the old single-field union mass",
        "realized_changes_per_host_birth_max": 1,
        "realized_change_bound_owner": "v0.559 presence-priority atomic composition",
    }

    decision = {
        "classification": "GENERIC_TOPOLOGY_FIELD_RATE_AUTHORITY_TRANSFERS_TO_INPUT_PRESENCE_STANDING_ECOLOGICAL_PROFILE_PREFLIGHT_NEXT",
        "presence_field_probability_authorized_for_profile_preflight": 0.65,
        "address_field_probability": 0.65,
        "standing_owner_probability": 0.75,
        "ecological_owner_probability": 0.01,
        "production_rate_profile_authority_identified": True,
        "fresh_supply_authorized": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_p0": "PREFLIGHT_GENERIC_SUBJECT_VM_INPUT_BINDING_PRESENCE_ADDRESS_PRODUCTION_PROFILE_COMPOSITION",
    }

    body: dict[str, Any] = {
        "schema": SCHEMA,
        "evidence_class": "SOURCE_ARCHITECTURE_RATE_AUTHORITY_REVIEW",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "future_seed_family_selected": False,
        "source_identity": {
            rel: file_sha256(PROJECT / rel)
            for rel in (
                "docs/迭代/v0.431_existing_generic_birth_mutation_profiles_full_support_source-first审查.md",
                "docs/迭代/v0.456_generic_node_local_birth_mutation_host_linkage工程实现.md",
                "docs/迭代/v0.458_production_f1_unified_subject_vm_profile工程实现.md",
                "docs/迭代/v0.558_generic_subject_vm_input_binding_state_address_mutation_factorization_mechanism_admission_source-first审查.md",
                "docs/迭代/v0.561_generic_subject_vm_input_binding_presence_address_operation_factorization工程实现.md",
                "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
                "src/se/subject_vm/config.py",
                "src/se/subject_vm/lifecycle.py",
            )
        },
        "authority_facts": authority_facts,
        "production_profile_candidates": profiles,
        "combined_operation_mass_boundary": combined,
        "decision": decision,
    }
    body["canonical_sha256"] = canonical_sha256(body)
    return body


def main() -> None:
    value = build_review()
    target = STUDY / "review.json"
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"canonical_sha256": value["canonical_sha256"], "classification": value["decision"]["classification"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
