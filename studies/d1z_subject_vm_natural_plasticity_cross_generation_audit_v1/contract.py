"""Contract and assessment helpers for the natural cross-generation audit."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-NATURAL-PLASTICITY-CROSS-GENERATION-AUDIT"
TARGET_SCHEMA = "se-subject-vm-natural-plasticity-cross-generation-audit-target-v1"
REPORT_SCHEMA = "se-subject-vm-natural-plasticity-cross-generation-audit-report-v1"
PAIR_SCHEMA = "se-subject-vm-natural-plasticity-cross-generation-audit-pair-v1"
CONDITIONS = ("intact", "feedback_plasticity_cut")
PANEL_SEEDS = tuple(range(91301, 91309))
PANEL_TICKS = 256


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.270_自然ordinary-plasticity跨代heredity-fitness前置审计合同.md",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_audit_v1/README.md",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_audit_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_audit_v1/contract.py",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_audit_v1/run_panel.py",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_audit_v1/study.json",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_audit_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    source_identity = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_NATURAL_CROSS_GENERATION_AUDIT",
        "base_study_id": "SUBJECT-NN-NATURAL-LIFETIME-PLASTICITY-CAUSAL-CUT",
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "ticks_per_source": PANEL_TICKS,
            "paired_conditions": list(CONDITIONS),
            "execution": "CPU; same seed and role-neutral graph structure per pair; result root project-external",
        },
        "source_identity": source_identity,
        "intervention": {
            "intact": "existing ordinary SubjectVM feedback-plasticity writes",
            "feedback_plasticity_cut": (
                "study-local execute_activation wrapper sets "
                "enable_feedback_plasticity_writes=false"
            ),
            "shared_config_enabled_in_both_arms": True,
            "graph_initializer_and_world_seed_unchanged": True,
            "ordinary_feedback_ingress_unchanged": True,
            "e6_lifecycle_enabled": False,
        },
        "heredity_contract": {
            "inherit_structure_on_birth": True,
            "structural_array_names_parent_copied": True,
            "dynamic_state_reset": True,
            "learned_node_edge_deltas_reset": True,
            "observer_accounting_feed_back": False,
        },
        "observed_surface": {
            "ordinary_plasticity": "runtime feedback_plasticity_accounting",
            "lifecycle": "birth/death plans with parent stable entity IDs",
            "lineage": "lineage_id, generation, final alive and accepted births",
            "heredity": "parent/child structural hash and newborn learned-delta reset",
            "observer_only": True,
        },
        "support_conditions": {
            "same_initial_graph_hash_per_pair": True,
            "cut_has_zero_feedback_plasticity_writes": True,
            "accepted_birth_identity_join": True,
            "structural_inheritance_checked": True,
            "newborn_learned_delta_reset_checked": True,
            "cross_generation_opportunity_recorded": True,
            "no_effect_size_floor": True,
            "no_panel_rescue_or_parameter_change": True,
        },
        "configuration_contract": {
            "new_shared_runtime_owner": False,
            "candidate_selection_or_ranking": False,
            "goal_value_reward_inference": False,
            "natural_e6_learning": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "paired natural ordinary-plasticity cross-generation consequence audit only; "
            "no acquired learned-delta inheritance, general lifetime learning, fitness "
            "qualification, lifecycle selection qualification or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("natural cross-generation target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("natural cross-generation target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(value) for value in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("natural cross-generation target seed panel mismatch")
    if int(panel.get("ticks_per_source", -1)) != PANEL_TICKS:
        raise ValueError("natural cross-generation target tick panel mismatch")
    if tuple(panel.get("paired_conditions", ())) != CONDITIONS:
        raise ValueError("natural cross-generation target condition order mismatch")
    for entry in payload.get("source_identity", ()):
        source = project / str(entry.get("path", ""))
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"natural cross-generation source identity mismatch: {entry.get('path')}")
    return {
        "target_sha256": canonical,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
        "conditions": list(CONDITIONS),
    }


def _lineage_map(report: dict[str, Any], field: str) -> dict[str, int]:
    value = report.get(field, {})
    if not isinstance(value, dict):
        raise ValueError(f"cross-generation report field {field} is not a map")
    return {str(key): int(item) for key, item in value.items()}


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    if int(intact.get("seed", -1)) != int(cut.get("seed", -2)):
        raise ValueError("cross-generation pair seed identity mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("cross-generation pair initial graph hash mismatch")
    if intact.get("initial_state_sha256") != cut.get("initial_state_sha256"):
        raise ValueError("cross-generation pair initial state hash mismatch")
    cut_zero = (
        int(cut.get("updated_nodes", 0)) == 0
        and int(cut.get("updated_edges", 0)) == 0
        and float(cut.get("applied_l1_delta", 0.0)) == 0.0
    )
    intact_update = int(intact.get("updated_nodes", 0)) + int(intact.get("updated_edges", 0)) > 0
    final_alive_difference = _lineage_map(intact, "final_lineage_alive") != _lineage_map(cut, "final_lineage_alive")
    birth_difference = _lineage_map(intact, "accepted_births_by_lineage") != _lineage_map(cut, "accepted_births_by_lineage")
    outcome_difference = bool(final_alive_difference or birth_difference)
    cross_generation = bool(
        int(intact.get("max_generation", 0)) >= 2
        or int(cut.get("max_generation", 0)) >= 2
    )
    structural = bool(intact.get("structural_inheritance_all", False)) and bool(cut.get("structural_inheritance_all", False))
    reset = bool(intact.get("newborn_acquired_delta_zero_all", False)) and bool(cut.get("newborn_acquired_delta_zero_all", False))
    identified = bool(cut_zero and intact_update and cross_generation and structural and reset and outcome_difference)
    return {
        "schema": PAIR_SCHEMA,
        "seed": int(intact["seed"]),
        "graph_initializer_sha256": str(intact["graph_initializer_sha256"]),
        "initial_state_sha256": str(intact["initial_state_sha256"]),
        "same_initial_graph": True,
        "same_initial_state": True,
        "cut_zero_feedback_plasticity_writes": cut_zero,
        "intact_natural_update_observed": intact_update,
        "cross_generation_opportunity_observed": cross_generation,
        "structural_inheritance_checked": structural,
        "newborn_learned_delta_reset_checked": reset,
        "lineage_final_alive_difference_observed": final_alive_difference,
        "lineage_birth_difference_observed": birth_difference,
        "paired_cross_generation_outcome_difference_observed": outcome_difference,
        "ordinary_plasticity_cross_generation_consequence_identified": identified,
        "inherited_acquired_content": False,
        "lifetime_learning_qualification": False,
        "fitness_qualification": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "interpretation": (
            "A positive pair is only a bounded ordinary-plasticity-mediated "
            "cross-generation outcome signal with structural heredity and "
            "learned-delta reset verified; it is not a selection or catalytic claim."
        ),
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(pairs, key=lambda item: int(item["seed"]))
    if tuple(int(item["seed"]) for item in ordered) != PANEL_SEEDS:
        raise ValueError("natural cross-generation panel seed coverage is incomplete")
    identified = sum(bool(item["ordinary_plasticity_cross_generation_consequence_identified"]) for item in ordered)
    cross_generation = sum(bool(item["cross_generation_opportunity_observed"]) for item in ordered)
    return {
        "schema": REPORT_SCHEMA,
        "study_id": STUDY_ID,
        "panel_seed_count": len(ordered),
        "panel_ticks_per_source": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "cross_generation_opportunity_source_count": cross_generation,
        "ordinary_plasticity_update_source_count": sum(bool(item["intact_natural_update_observed"]) for item in ordered),
        "paired_cross_generation_outcome_difference_source_count": sum(bool(item["paired_cross_generation_outcome_difference_observed"]) for item in ordered),
        "ordinary_plasticity_cross_generation_consequence_identified_source_count": identified,
        "status": (
            "CROSS_GENERATION_CONSEQUENCE_IDENTIFIED_IN_NATURAL_SUBSET"
            if identified
            else "CROSS_GENERATION_CONSEQUENCE_NOT_IDENTIFIED"
        ),
        "pairs": ordered,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "inherited_acquired_content": False,
        "lifetime_learning_qualification": False,
        "fitness_qualification": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "claim_boundary": (
            "Paired natural ordinary-plasticity cross-generation consequence audit only. "
            "No acquired learned-delta inheritance, general lifetime learning, fitness, "
            "lifecycle selection or catalytic qualification claim."
        ),
    }


__all__ = [
    "CONDITIONS",
    "PANEL_SEEDS",
    "PANEL_TICKS",
    "PAIR_SCHEMA",
    "REPORT_SCHEMA",
    "STUDY_ID",
    "TARGET_SCHEMA",
    "assemble_panel",
    "assess_pair",
    "build_target",
    "canonical_sha256",
    "file_sha256",
    "target_source_paths",
    "verify_target",
]
