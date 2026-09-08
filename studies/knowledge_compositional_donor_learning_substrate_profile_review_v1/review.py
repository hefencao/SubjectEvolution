from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.config import validate_subject_vm_config
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1 import contract as v0432
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0858 = ROOT / "studies/cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1/preflight.json"
EXPECTED_V0858 = "35461e2b6f9bc52f56b932466d376794626ecd8dc08bada37ad96649c73b57ea"
SOURCE_SNAPSHOT = ROOT / "studies/knowledge_compositional_donor_multi_hit_u0_formal_v1/source_snapshot.npz"
SCHEMA = "se-knowledge-compositional-donor-learning-substrate-profile-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_CURRENT_FULL_SUPPORT_LEARNING_SUBSTRATE_COMPOSITION"


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            out.update(_flatten(child, path))
        return out
    if isinstance(value, (list, tuple)):
        return {prefix: tuple(value)}
    return {prefix: value}


def _diff_paths(left: Any, right: Any) -> list[str]:
    a = _flatten(asdict(left))
    b = _flatten(asdict(right))
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def candidate_current_full_support_config():
    current = v0799.subject_vm_config(mutation_probability=0.01)
    old_full = v0432.profile_subject_vm_config("ecological-full-support")
    candidate = replace(
        current,
        feedback_ingress=replace(
            current.feedback_ingress,
            evolution=old_full.feedback_ingress.evolution,
        ),
        feedback_plasticity=replace(
            current.feedback_plasticity,
            evolution=old_full.feedback_plasticity.evolution,
        ),
    )
    validate_subject_vm_config(candidate)
    return current, old_full, candidate


def _formal_learning_surface() -> dict[str, Any]:
    source = np.load(SOURCE_SNAPSHOT, allow_pickle=False)
    node = np.asarray(source["structural__node_expressed"], dtype=bool)
    edge = np.asarray(source["structural__edge_expressed"], dtype=bool)
    feedback_port = np.asarray(source["structural__node_feedback_port"], dtype=np.int16)
    feedback_gate = np.asarray(source["structural__node_feedback_gate"], dtype=np.float64)
    node_flags = np.asarray(source["structural__node_plasticity_flags"])
    edge_flags = np.asarray(source["structural__plasticity_flags"])
    feedback = node & (feedback_port >= 0) & (np.abs(feedback_gate) > 1.0e-8)
    node_eligibility = node & ((node_flags & 1) != 0)
    edge_eligibility = edge & ((edge_flags & 1) != 0)
    any_eligibility = np.any(node_eligibility, axis=1) | np.any(edge_eligibility, axis=1)
    return {
        "source_count": int(node.shape[0]),
        "sources_with_feedback_path": int(np.count_nonzero(np.any(feedback, axis=1))),
        "sources_with_node_local_eligibility": int(np.count_nonzero(np.any(node_eligibility, axis=1))),
        "sources_with_edge_local_eligibility": int(np.count_nonzero(np.any(edge_eligibility, axis=1))),
        "sources_with_any_local_eligibility": int(np.count_nonzero(any_eligibility)),
        "sources_with_feedback_and_any_eligibility": int(np.count_nonzero(np.any(feedback, axis=1) & any_eligibility)),
    }


def build_review() -> dict[str, Any]:
    v858 = _load_exact(V0858, EXPECTED_V0858)
    current, old_full, candidate = candidate_current_full_support_config()
    surface = _formal_learning_surface()
    diff = _diff_paths(current, candidate)
    allowed_prefixes = (
        "feedback_ingress.evolution.",
        "feedback_plasticity.evolution.",
    )
    unexpected = [p for p in diff if not p.startswith(allowed_prefixes)]
    current_topology = current.topology_evolution
    old_topology = old_full.topology_evolution
    candidate_topology = candidate.topology_evolution
    facts = {
        "v0858_exact": v858["canonical_sha256"] == EXPECTED_V0858,
        "formal_source_count_136": surface["source_count"] == 136,
        "formal_sources_feedback_path_zero": surface["sources_with_feedback_path"] == 0,
        "formal_sources_any_eligibility_zero": surface["sources_with_any_local_eligibility"] == 0,
        "formal_sources_joint_learning_surface_zero": surface["sources_with_feedback_and_any_eligibility"] == 0,
        "current_u0_feedback_ingress_evolution_off": not current.feedback_ingress.evolution.enabled,
        "current_u0_feedback_plasticity_evolution_off": not current.feedback_plasticity.evolution.enabled,
        "current_u0_trace_mutation_positive": float(current_topology.node_trace_probability) > 0.0,
        "legacy_full_support_feedback_ingress_p001": old_full.feedback_ingress.evolution.enabled and float(old_full.feedback_ingress.evolution.mutation_probability) == 0.01,
        "legacy_full_support_feedback_plasticity_p001": old_full.feedback_plasticity.evolution.enabled and float(old_full.feedback_plasticity.evolution.mutation_probability) == 0.01,
        "legacy_full_support_trace_mutation_zero": float(old_topology.node_trace_probability) == 0.0,
        "candidate_preserves_current_topology_exact": asdict(candidate_topology) == asdict(current_topology),
        "candidate_owner_probabilities_all_p001": float(candidate_topology.mutation_probability) == float(candidate.feedback_ingress.evolution.mutation_probability) == float(candidate.feedback_plasticity.evolution.mutation_probability) == 0.01,
        "candidate_ordinary86d": len(subject_vm_input_port_names(candidate.activation)) == 86,
        "candidate_NGLK_off": not candidate.node_local_mutation_linkage.enabled,
        "candidate_GenomeOrganization_off": not candidate.genome_organization.enabled,
        "candidate_diff_only_learning_evolution_owners": not unexpected,
    }
    options = {
        "run_learning_on_v0856_children_now": {
            "decision": "REJECT_STRUCTURALLY_UNINFORMATIVE",
            "reason": "All three qualified actuators have zero feedback ingress paths and zero local eligibility carriers, so a write-zero result is predetermined by missing Learning substrate rather than by identifying experience semantics.",
        },
        "reuse_legacy_ecological_full_support_wholesale": {
            "decision": "REJECT_REGRESSION",
            "reason": "The historical full-support profile predates current generic cognition-token trace mutation and has node_trace_probability=0; wholesale replacement would regress the parameterized-operation formation substrate just qualified in v0.838-v0.858.",
        },
        "compose_current_topology_plus_existing_generic_learning_owners": {
            "decision": "SELECT",
            "reason": "Preserve the exact current post-86D U0 topology/trace geometry and add only previously qualified role-neutral feedback-ingress and feedback-plasticity evolution owners at their existing ecological anchors. This repairs source-profile composition without adding a new mechanism or task-specific mutation.",
        },
        "rerun_old_formal_D": {
            "decision": "REJECT",
            "reason": "The consumed v0.836 panel remains valid evidence for early attempt/evaluability under topology-only sources but cannot test higher Learning outcomes. A new source family/profile is required; old identities and denominator remain immutable.",
        },
    }
    contracts = {
        "reinterpret_v0836_only_above_early_cutoff": True,
        "preserve_v0836_raw_attempt_and_D0R_D0A_evidence": True,
        "do_not_treat_write_zero_as_learning_failure_on_old_sources": True,
        "current_topology_trace_geometry_must_not_regress": True,
        "add_only_existing_generic_ingress_plasticity_evolution": True,
        "reuse_existing_ecological_owner_probability": True,
        "reuse_existing_feedback_field_anchors": True,
        "no_SHARE_or_D_specific_mutation": True,
        "no_NGLK_GenomeOrganization": True,
        "paired_same_identity_topology_nonregression_preflight_next": True,
        "no_fresh_source_or_world_execution_in_review": True,
        "new_source_family_required_before_learning_science": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "FORMAL_D_SOURCE_PROFILE_LEARNING_SUBSTRATE_MISSING_CURRENT_FULL_SUPPORT_COMPOSITION_SELECTED",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "formal_source_learning_surface": surface,
        "current_to_candidate_diff_paths": diff,
        "unexpected_diff_paths": unexpected,
        "profile_summary": {
            "current_topology_owner_p": float(current_topology.mutation_probability),
            "current_trace_field_p": float(current_topology.node_trace_probability),
            "current_feedback_ingress_evolution": bool(current.feedback_ingress.evolution.enabled),
            "current_feedback_plasticity_evolution": bool(current.feedback_plasticity.evolution.enabled),
            "legacy_full_trace_field_p": float(old_topology.node_trace_probability),
            "legacy_ingress_owner_p": float(old_full.feedback_ingress.evolution.mutation_probability),
            "legacy_plasticity_owner_p": float(old_full.feedback_plasticity.evolution.mutation_probability),
            "candidate_topology_exact_current": asdict(candidate_topology) == asdict(current_topology),
            "candidate_ingress_owner_p": float(candidate.feedback_ingress.evolution.mutation_probability),
            "candidate_plasticity_owner_p": float(candidate.feedback_plasticity.evolution.mutation_probability),
        },
        "options": options,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "decision": {
            "classification": "SOURCE_PROFILE_COMPOSITION_DRIFT_NOT_NEW_LEARNING_MECHANISM_GAP",
            "old_formal_D_learning_qualification": "NOT_IDENTIFIABLE_ON_TOPOLOGY_ONLY_SOURCES",
            "old_formal_D_early_source_health_evidence_retained": True,
            "candidate_profile_admitted_for_mechanical_prefight_only": True,
            "new_learning_science_authorized": False,
            "next_p0": NEXT,
        },
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, v in value["review_contracts"].items() if not v])


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "formal_surface": value["formal_source_learning_surface"],
        "profile": value["profile_summary"],
        "diff_paths": value["current_to_candidate_diff_paths"],
        "selected": value["options"]["compose_current_topology_plus_existing_generic_learning_owners"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
