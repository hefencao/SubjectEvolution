from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
STUDY_ID = "LOCAL_RECIPROCAL_ACCEPTED_REPRODUCTION_PAIRING_OPPORTUNITY_AUDIT"
TARGET_SCHEMA = "subjectevolution-local-reciprocal-reproduction-opportunity-target-v1"
RESULT_SCHEMA = "subjectevolution-local-reciprocal-reproduction-opportunity-result-v1"
PRIMARY_CONTEXT = "natural-subjectvm-inheritance-baseline"
AUX_CONTEXT = "ordinary-dense-replay-encounter-scale"
PRIMARY_SEEDS = tuple(range(401101, 401109))
AUX_SEEDS = tuple(range(401201, 401209))
TICKS = 256
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_reproduction_opportunity_v1")
PAIRING_SCHEMA = "local-reciprocal-accepted-reproduce-hash-greedy-v1"

SOURCE_PATHS = (
    "docs/迭代/v0.470_natural_coparent_acquisition_cost_ancestry_gradient_source-first审查.md",
    "docs/迭代/v0.471_local_reciprocal_accepted_reproduction_opportunity预注册.md",
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/README.md",
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/study.json",
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/fresh_identity_audit.json",
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/contract.py",
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/run_audit.py",
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/test_contract.py",
    "configs/mvp_small.json",
    "configs/mvp_short_replay.json",
    "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    "src/se/runtime/sim.py",
    "src/se/execution.py",
    "src/se/evolution/lifecycle.py",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_target(project: Path = PROJECT) -> dict[str, Any]:
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_ORDINARY_WORLD_OPPORTUNITY_AUDIT",
        "panel": {
            "primary_context": PRIMARY_CONTEXT,
            "primary_seeds": list(PRIMARY_SEEDS),
            "auxiliary_context": AUX_CONTEXT,
            "auxiliary_seeds": list(AUX_SEEDS),
            "ticks_per_seed": TICKS,
            "total_runs": len(PRIMARY_SEEDS) + len(AUX_SEEDS),
            "execution_backend": "cpu-process-isolated",
            "recommended_max_workers": 16,
        },
        "primary_context_contract": {
            "base_config": "configs/mvp_small.json",
            "world_overrides": {"initial_entities": 24, "max_entities": 64},
            "grid": [64, 64],
            "subject_vm_source": "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py::subject_vm_config/randomize_graph_structure",
            "thought_event_capacity_per_subject": 64,
            "thought_event_retention_ticks": 48,
            "basis": "exact natural SubjectVM inheritance baseline mechanics used by v0.276, intact only",
            "qualification_owner": True,
        },
        "auxiliary_context_contract": {
            "base_config": "configs/mvp_short_replay.json",
            "world_overrides": {},
            "grid": [32, 32],
            "initial_entities": 256,
            "max_entities": 384,
            "subject_vm_enabled": False,
            "ticks_override": TICKS,
            "basis": "existing denser ordinary demographic config; encounter-scale descriptive context only",
            "qualification_owner": False,
        },
        "observer_contract": {
            "recombination_enabled": False,
            "genetic_parentage_writes": 0,
            "runtime_changes": 0,
            "resolver_position_surface": "Simulation.last_active + Simulation.last_cells captured before ActionConflictResolver.resolve",
            "accepted_parent_surface": "Simulation.last_birth_allocation.requests.parent_indices/entity_ids",
            "physical_locality": "periodic wrapped Chebyshev cell distance <= 1 (3x3 cells)",
            "policy_partner_samples_used": False,
            "information_partner_detection_used": False,
            "lineage_filter": False,
            "fitness_filter": False,
            "genotype_filter": False,
            "query_goal_probe_filter": False,
            "pairing_schema": PAIRING_SCHEMA,
            "pairing_rule": "construct all unordered local edges among accepted actors; sort by sha256(run_seed,tick,min_entity_id,max_entity_id); greedily take disjoint edges",
            "same_different_legacy_lineage_descriptive_only": True,
        },
        "primary_metrics": [
            "accepted_reproduction_actor_ticks",
            "local_accepted_reproduction_pair_edges",
            "pairable_accepted_actor_ticks",
            "canonical_one_to_one_pair_count",
            "pairable_fraction_of_accepted_births",
            "canonical_paired_fraction_of_accepted_births",
            "ticks_with_at_least_one_local_edge",
            "ticks_with_at_least_one_canonical_pair",
        ],
        "interpretation_contract": {
            "primary_zero": "If pooled primary canonical pair count is zero, record a natural encounter-supply negative and route next to environment/population-density/spatial-scale/encounter review. Do not widen mate radius or admit passive/global donors from this result.",
            "primary_nonzero": "If pooled primary canonical pair count is nonzero, record nonzero natural reciprocal opportunity only and route next to a source-first supply-scale + mixed 1/2-parent ABI + ancestry review. Do not implement runtime pairing automatically.",
            "auxiliary_role": "Auxiliary context may show environment-scale sensitivity but cannot rescue a primary zero or qualify runtime pairing.",
            "no_posthoc_threshold": True,
            "no_rerun_extension_or_seed_rescue": True,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "fresh_identity_audit": json.loads((STUDY / "fresh_identity_audit.json").read_text(encoding="utf-8")),
        "result_root": str(RESULT_ROOT),
        "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in SOURCE_PATHS],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(target: Path, project: Path = PROJECT) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {k:v for k,v in payload.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("target canonical hash mismatch")
    panel = payload["panel"]
    if tuple(panel["primary_seeds"]) != PRIMARY_SEEDS or tuple(panel["auxiliary_seeds"]) != AUX_SEEDS or panel["ticks_per_seed"] != TICKS:
        raise ValueError("target panel mismatch")
    if payload["observer_contract"]["pairing_schema"] != PAIRING_SCHEMA:
        raise ValueError("target pairing schema mismatch")
    for item in payload["source_identity"]:
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"target source identity mismatch: {item['path']}")
    return payload


def classify_result(primary_pair_count: int) -> str:
    if primary_pair_count < 0:
        raise ValueError("pair count must be non-negative")
    return "PRIMARY_ZERO_LOCAL_RECIPROCAL_OPPORTUNITY" if primary_pair_count == 0 else "PRIMARY_NONZERO_LOCAL_RECIPROCAL_OPPORTUNITY"
