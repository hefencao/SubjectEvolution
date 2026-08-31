"""Frozen contract for generic SubjectVM node intrinsic-parameter source health."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-GENERIC-NODE-INTRINSIC-PARAMETER-EVOLVABILITY-SOURCE-HEALTH-V1"
TARGET_SCHEMA = "se-subject-vm-node-intrinsic-evolvability-source-health-target-v1"
RECORD_SCHEMA = "se-subject-vm-node-intrinsic-evolvability-source-health-record-v1"
REPORT_SCHEMA = "se-subject-vm-node-intrinsic-evolvability-source-health-report-v1"
MECHANISM_COMMIT = "34d7563ff492"
MECHANISM_COMMIT_FULL = "34d7563ff492b7464aed6f2b23dc9c894124bf4e"
SEED_DERIVATION_PREFIX = f"{MECHANISM_COMMIT_FULL}|v0.402|node-intrinsic-source-health|"
RESULT_SUBDIR = "subject_vm_node_intrinsic_evolvability_source_health_v1"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def derived_seeds() -> tuple[int, ...]:
    out: list[int] = []
    for index in range(3):
        digest = hashlib.sha256(f"{SEED_DERIVATION_PREFIX}{index}".encode()).digest()
        out.append(int.from_bytes(digest[:4], "big") & 0x7FFFFFFF)
    if len(set(out)) != 3:
        raise RuntimeError("source-health seed collision")
    return tuple(out)


SEEDS = derived_seeds()


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    lineages: int = 16
    replacement_generations: int = 4
    max_activation_period: int = 4
    bias_mutation_std: float = 0.25
    bias_min: float = -1.0
    bias_max: float = 1.0
    retention_mutation_std: float = 0.20
    retention_min: float = 0.0
    retention_max: float = 0.90
    generic_field_probability: float = 0.75
    intrinsic_field_probability: float = 1.0
    max_expressed_nodes: int = 8
    max_expressed_edges: int = 8

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("source-health seed panel changed")
        if (self.lineages, self.replacement_generations) != (16, 4):
            raise ValueError("source-health replacement geometry changed")
        if self.max_activation_period != 4:
            raise ValueError("period bound changed")
        if (self.bias_mutation_std, self.bias_min, self.bias_max) != (0.25, -1.0, 1.0):
            raise ValueError("bias mutation contract changed")
        if (self.retention_mutation_std, self.retention_min, self.retention_max) != (0.20, 0.0, 0.90):
            raise ValueError("retention coexistence contract changed")
        if (self.generic_field_probability, self.intrinsic_field_probability) != (0.75, 1.0):
            raise ValueError("mutation probabilities changed")
        if (self.max_expressed_nodes, self.max_expressed_edges) != (8, 8):
            raise ValueError("structure bounds changed")


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_node_intrinsic_evolvability_source_health_v1"
    return (
        "docs/迭代/v0.402_generic_node_intrinsic_period_bias_source_health资格预注册.md",
        f"{base}/README.md",
        f"{base}/LOCAL_RUN_COMMANDS.md",
        f"{base}/contract.py",
        f"{base}/run_probe.py",
        f"{base}/test_contract.py",
        "pyproject.toml",
        "src/se/__init__.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/topology_evolution.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/storage.py",
        "tests/test_subject_vm_node_intrinsic_evolvability_v0401.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    p = Parameters(); p.validate()
    unsigned: dict[str, Any] = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "mechanism_commit": MECHANISM_COMMIT_FULL,
        "engineering_version": "0.266.0",
        "runtime_schema": "se-subject-vm-runtime-v26",
        "question": "Does the FULL-validated generic node activation-period/base-bias birth-evolvability component produce role-neutral bounded standing variation with exact heredity and coexist cleanly with existing SG-06A topology and SG-13 retention mutation?",
        "seeds": list(SEEDS),
        "seed_derivation": "sha256(mechanism commit | v0.402 | node-intrinsic-source-health | index), first31bits",
        "seed_derivation_index_range": "0..2",
        "parameters": {
            "lineages": p.lineages,
            "replacement_generations": p.replacement_generations,
            "max_activation_period": p.max_activation_period,
            "bias_mutation_std": p.bias_mutation_std,
            "bias_min": p.bias_min,
            "bias_max": p.bias_max,
            "retention_mutation_std": p.retention_mutation_std,
            "retention_min": p.retention_min,
            "retention_max": p.retention_max,
            "generic_field_probability": p.generic_field_probability,
            "intrinsic_field_probability": p.intrinsic_field_probability,
            "max_expressed_nodes": p.max_expressed_nodes,
            "max_expressed_edges": p.max_expressed_edges,
        },
        "arms": [
            "enabled-zero-mutation-template-control",
            "intrinsic-period-bias-only",
            "intrinsic-plus-generic-topology-retention-coexistence",
        ],
        "founder_template": {
            "expressed_nodes_per_subject": 2,
            "expressed_edges_per_subject": 1,
            "activation_period": 1,
            "base_bias": 0.0,
            "retention": 0.0,
            "generic_input_output_scaffold": True,
            "semantic_label_or_task_answer": False,
        },
        "qualification_gate": {
            "all_3_seeds_qualified": True,
            "zero_mutation_control_exact_across_4_generations": True,
            "intrinsic_only_period_mutation_positive_each_seed": True,
            "intrinsic_only_bias_mutation_positive_each_seed": True,
            "intrinsic_only_nondefault_period_and_bias_present_each_seed": True,
            "period_bounds_exact": [1, p.max_activation_period],
            "bias_bounds_exact": [p.bias_min, p.bias_max],
            "mutated_variant_exact_heredity_probe_each_seed": True,
            "newborn_learned_delta_reset_preserved": True,
            "stable_identity_output_port_recoding_intrinsic_trajectory_exact": True,
            "same_seed_repeatability_exact": True,
            "clone_and_checkpoint_structural_exact": True,
            "default_off_config_identity_exact": True,
            "coexistence_period_bias_retention_positive_across_panel": True,
            "coexistence_existing_generic_mutation_families_positive_across_panel": True,
            "coexistence_structure_bounds_respected": True,
        },
        "mechanical_preflight": {
            "preregistration_simulation_runs": 0,
            "contract_tests_passed": 10,
            "synthetic_smoke_seed": 999,
            "synthetic_smoke_lineages": 2,
            "synthetic_smoke_generations": 2,
            "synthetic_smoke_qualified": True,
            "formal_seeds_executed_before_freeze": False,
            "formal_result_root_exists_before_freeze": False,
        },
        "execution_contract": {
            "direct_subject_vm_runtime_only": True,
            "simulation_class_forbidden": True,
            "fitness_selection_enabled": False,
            "world_environment_used": False,
            "reward_value_or_action_outcome_used": False,
            "formal_seed_count": 3,
            "formal_execution_after_clean_prereg_commit_only": True,
            "single_use_result_root": True,
            "result_subdir": RESULT_SUBDIR,
            "result_root_policy": "project-external",
        },
        "claim_boundary": "Qualifies only generic period/base-bias reachability, heredity, bounds, role-neutrality, repeatability and coexistence with already-qualified topology/retention mutation. It does not qualify Selection, V7, policy improvement, task performance, latent ownership, correlated motif mutation, or tuning.",
        "not_authorized_even_if_qualified": [
            "Selection V7",
            "fitness selection",
            "policy/task qualification",
            "step_scale or temperature tuning",
            "same-owner B2 relaxation",
            "latent ownership",
            "correlated motif mutation",
        ],
        "preregistration_simulation_runs": 0,
        "source_identity": [
            {"path": rel, "sha256": file_sha256(project / rel)} for rel in target_source_paths()
        ],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path | None = None) -> dict[str, Any]:
    target = target or (STUDY / "target.json")
    data = json.loads(target.read_text())
    canonical = data.get("canonical_sha256")
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if data.get("schema") != TARGET_SCHEMA or data.get("study_id") != STUDY_ID:
        raise ValueError("target schema/study identity drift")
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("target canonical identity drift")
    if data.get("mechanism_commit") != MECHANISM_COMMIT_FULL:
        raise ValueError("mechanism commit drift")
    if tuple(int(x) for x in data.get("seeds", [])) != SEEDS:
        raise ValueError("seed derivation drift")
    if data.get("preregistration_simulation_runs") != 0:
        raise ValueError("preregistration Simulation count drift")
    execution = data.get("execution_contract", {})
    if execution.get("simulation_class_forbidden") is not True or execution.get("fitness_selection_enabled") is not False:
        raise ValueError("source-health execution contract drift")
    for item in data.get("source_identity", []):
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"source drift: {item['path']}")
    return {
        "verified": True,
        "canonical_sha256": str(canonical),
        "file_sha256": file_sha256(target),
        "source_identity_count": len(data["source_identity"]),
        "seeds": list(SEEDS),
    }
