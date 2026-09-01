"""Zero-Simulation audit of F1-v16 production SubjectVM config identity after NGLK."""
from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as F1
from se.subject_vm import (
    SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
    SubjectVMNodeLocalMutationLinkageConfig,
    validate_subject_vm_config,
)

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-subject-vm-f1v16-nglk-production-config-composition-review-v1"
STUDY_ID = "REVIEW_F1V16_NGLK_MATCHED_STANDING_CONFIG_COMPOSITION_SOURCE_FIRST"
NEXT_P0 = "ENGINEER_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION"
COMPOSE_PATH = PROJECT / "studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/contract.py"
F1_PATH = PROJECT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py"
F1V16_PATH = PROJECT / "src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py"
EXACT_PATH = PROJECT / "studies/d1z_subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/contract.py"

_spec = importlib.util.spec_from_file_location("v0457_modern_f1_composition", COMPOSE_PATH)
if _spec is None or _spec.loader is None:
    raise RuntimeError("could not load modern F1 composition contract")
COMPOSE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(COMPOSE)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, child in value.items():
            name = f"{prefix}.{key}" if prefix else str(key)
            out.update(_flatten(child, name))
        return out
    if isinstance(value, (list, tuple)):
        return {prefix: tuple(value)}
    return {prefix: value}


def _diff(left: Any, right: Any) -> dict[str, tuple[Any, Any]]:
    a = _flatten(asdict(left)); b = _flatten(asdict(right))
    return {key: (a.get(key), b.get(key)) for key in sorted(set(a) | set(b)) if a.get(key) != b.get(key)}


def profile_record(profile: str) -> dict[str, Any]:
    if profile not in {"standing", "ecological"}:
        raise ValueError(profile)
    p = F1.Parameters()
    production = F1._subject_vm_config(p, plasticity_enabled=True, mutation_profile=profile)
    modern = COMPOSE.composed_subject_vm_config(profile)
    linked = replace(
        modern,
        node_local_mutation_linkage=SubjectVMNodeLocalMutationLinkageConfig(
            schema=SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
            enabled=True,
        ),
    )
    validate_subject_vm_config(linked)
    prod_modern = _diff(production, modern)
    modern_linked = _diff(modern, linked)
    top_prod = production.topology_evolution; top_modern = modern.topology_evolution
    return {
        "profile": profile,
        "production": {
            "activation_input_port_schema": production.activation.input_port_schema,
            "trace_token_width": int(production.trace.token_width),
            "thought_event_enabled": bool(production.thought_event.enabled),
            "recall_enabled": bool(production.thought_event.recall.enabled),
            "query_token_ports": list(production.thought_event.recall.request_emission.query_token_ports),
            "topology_owner_probability": float(top_prod.mutation_probability),
            "node_input_probability": float(top_prod.node_input_probability),
            "node_trace_probability": float(top_prod.node_trace_probability),
            "node_modulation_probability": float(top_prod.node_modulation_probability),
            "node_expression_probability": float(top_prod.node_expression_probability),
            "feedback_ingress_owner_probability": float(production.feedback_ingress.evolution.mutation_probability),
            "plasticity_owner_probability": float(production.feedback_plasticity.evolution.mutation_probability),
            "NGLK_enabled": bool(production.node_local_mutation_linkage.enabled),
        },
        "modern": {
            "activation_input_port_schema": modern.activation.input_port_schema,
            "trace_token_width": int(modern.trace.token_width),
            "thought_event_enabled": bool(modern.thought_event.enabled),
            "recall_enabled": bool(modern.thought_event.recall.enabled),
            "query_token_ports": list(modern.thought_event.recall.request_emission.query_token_ports),
            "topology_owner_probability": float(top_modern.mutation_probability),
            "node_input_probability": float(top_modern.node_input_probability),
            "node_trace_probability": float(top_modern.node_trace_probability),
            "node_modulation_probability": float(top_modern.node_modulation_probability),
            "node_expression_probability": float(top_modern.node_expression_probability),
            "feedback_ingress_owner_probability": float(modern.feedback_ingress.evolution.mutation_probability),
            "plasticity_owner_probability": float(modern.feedback_plasticity.evolution.mutation_probability),
            "NGLK_enabled": bool(modern.node_local_mutation_linkage.enabled),
        },
        "modern_plus_NGLK": {
            "NGLK_enabled": bool(linked.node_local_mutation_linkage.enabled),
            "NGLK_schema": linked.node_local_mutation_linkage.schema,
            "validation_passed": True,
        },
        "production_to_modern_diff_count": len(prod_modern),
        "production_to_modern_diff_fields": sorted(prod_modern),
        "modern_to_NGLK_diff_count": len(modern_linked),
        "modern_to_NGLK_diff": {k: list(v) for k, v in modern_linked.items()},
        "owner_probabilities_preserved_production_to_modern": (
            float(top_prod.mutation_probability) == float(top_modern.mutation_probability)
            and float(production.feedback_ingress.evolution.mutation_probability) == float(modern.feedback_ingress.evolution.mutation_probability)
            and float(production.feedback_plasticity.evolution.mutation_probability) == float(modern.feedback_plasticity.evolution.mutation_probability)
        ),
    }


def source_route_record() -> dict[str, Any]:
    f1 = F1_PATH.read_text(encoding="utf-8")
    f1v16 = F1V16_PATH.read_text(encoding="utf-8")
    exact = EXACT_PATH.read_text(encoding="utf-8")
    return {
        "production_f1_formal_ecological_uses_old_builder": (
            'subject_vm=_subject_vm_config(' in f1
            and 'mutation_profile="ecological"' in f1
        ),
        "production_f1_standing_uses_old_builder": (
            'variation_cfg = _subject_vm_config(' in f1
            and 'mutation_profile="standing"' in f1
        ),
        "f1v16_imports_production_formal_and_standing_helpers": (
            '_formal_cfg,' in f1v16 and '_prime_learning_standing_variation,' in f1v16
        ),
        "f1v16_run_world_calls_production_formal_cfg": 'cfg = _formal_cfg(seed=seed, p=p)' in f1v16,
        "f1v16_pair_founders_calls_production_standing_helper": '_prime_learning_standing_variation(sim, donors, seed=seed, p=p)' in f1v16,
        "exact_179xxx_static_uses_study_local_modern_composition": "return COMPOSE.composed_subject_vm_config('standing')" in exact,
        "production_imports_study_local_modern_composition": 'd1z_subject_vm_modern_f1_ecology_config_composition_review_v1' in f1,
    }


def source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py",
        "studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/contract.py",
        "studies/d1z_subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/contract.py",
        "studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/lifecycle.py",
        "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md",
        "docs/迭代/v0.451_modern_f1_standing_zero_joint_colocation_and_entry_identifiability_source-first审查.md",
        "docs/迭代/v0.452_exact_f1v16_matched_modern_standing_entry_supply预注册.md",
        "docs/迭代/v0.456_generic_node_local_birth_mutation_host_linkage工程实现.md",
    )


def audit_payload() -> dict[str, Any]:
    profiles = {name: profile_record(name) for name in ("standing", "ecological")}
    routes = source_route_record()
    payload = {
        "schema": SCHEMA,
        "study_id": STUDY_ID,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "runtime_or_birth_instantiated": False,
        "profiles": profiles,
        "source_routes": routes,
        "findings": {
            "NGLK_composes_exactly_with_modern_candidate_config": all(
                r["modern_to_NGLK_diff_count"] == 2 for r in profiles.values()
            ),
            "NGLK_only_changes_linkage_config_fields": all(
                set(r["modern_to_NGLK_diff_fields"] if "modern_to_NGLK_diff_fields" in r else r["modern_to_NGLK_diff"].keys())
                == {"node_local_mutation_linkage.enabled", "node_local_mutation_linkage.schema"}
                for r in profiles.values()
            ),
            "production_F1_subject_vm_surface_is_stale_relative_to_modern_candidate": all(
                r["production_to_modern_diff_count"] > 2 for r in profiles.values()
            ),
            "production_F1_standing_and_ecological_share_stale_builder": (
                routes["production_f1_standing_uses_old_builder"]
                and routes["production_f1_formal_ecological_uses_old_builder"]
            ),
            "exact_179xxx_mechanics_are_F1v16_matched_but_config_is_study_local_modern_candidate": routes[
                "exact_179xxx_static_uses_study_local_modern_composition"
            ],
            "production_authority_currently_does_not_import_study_composition": not routes[
                "production_imports_study_local_modern_composition"
            ],
        },
        "candidate_verdicts": {
            "enable_NGLK_on_current_old_production_F1_config": "REJECT_STALE_CAPABILITY_SURFACE",
            "rerun_exact_static_supply_with_study_local_modern_plus_NGLK": "REJECT_DOES_NOT_QUALIFY_PRODUCTION_SELECTION_ENTRY",
            "patch_only_standing_bootstrap_to_modern_plus_NGLK": "REJECT_SPLIT_STANDING_ECOLOGICAL_CONFIG_IDENTITY",
            "import_study_composition_from_production": "REJECT_AUTHORITY_INVERSION",
            "production_owned_unified_subject_vm_mutation_profile_composition_consumed_by_standing_and_ecological": "ADMIT_ENGINEERING",
            "fresh_supply_or_Selection_before_production_config_integration": "BLOCK",
        },
        "engineering_boundary": {
            "new_neural_semantic_mechanism": False,
            "new_owner": False,
            "new_port_or_query_semantics": False,
            "production_config_authority_integration_only": True,
            "must_preserve_F1_world_reproduction_and_mutation_rates": True,
            "must_preserve_NGLK_as_generic_default_off_capability": True,
            "must_make_standing_ecological_and_static_audit_consume_same_production_owner": True,
            "engineering_version_from": "0.271.0",
            "engineering_version_to": "0.272.0",
            "full_validation_required": True,
            "next_p0": NEXT_P0,
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(PROJECT / path)} for path in source_paths()
        ],
    }
    payload["summary_sha256"] = canonical_sha256(payload)
    return payload


if __name__ == "__main__":
    print(json.dumps(audit_payload(), ensure_ascii=False, sort_keys=True, indent=2))
