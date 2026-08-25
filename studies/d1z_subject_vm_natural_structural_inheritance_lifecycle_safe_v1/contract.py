"""Contract and raw-only assessment helpers for the v0.272 panel."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-NATURAL-STRUCTURAL-INHERITANCE-LIFECYCLE-SAFE"
TARGET_SCHEMA = "se-subject-vm-natural-structural-inheritance-lifecycle-safe-target-v1"
REPORT_SCHEMA = "se-subject-vm-natural-structural-inheritance-lifecycle-safe-report-v1"
PAIR_SCHEMA = "se-subject-vm-natural-structural-inheritance-lifecycle-safe-pair-v1"
ARM_SCHEMA = "se-subject-vm-natural-structural-inheritance-lifecycle-safe-arm-v1"
CONDITIONS = ("intact", "structural_inheritance_cut")
PANEL_SEEDS = tuple(range(91501, 91509))
PANEL_TICKS = 256
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48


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
        "docs/迭代/v0.272_自然结构继承跨代lifecycle-safe前置审计合同.md",
        "studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/README.md",
        "studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/contract.py",
        "studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/run_panel.py",
        "studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/study.json",
        "studies/d1z_subject_vm_natural_structural_inheritance_lifecycle_safe_v1/test_contract.py",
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
        "evidence_class": "DEVELOPMENT_NATURAL_STRUCTURAL_INHERITANCE_AUDIT",
        "base_study_id": "SUBJECT-NN-NATURAL-PLASTICITY-CROSS-GENERATION-AUDIT",
        "supersedes_incomplete_design": {
            "study_id": "SUBJECT-NN-NATURAL-STRUCTURAL-INHERITANCE-LIFECYCLE-LEVERAGE",
            "target_sha256": "0bfcc304e8a8d37c706f239b412e9793b7f254e5ab429b233637b4d38765e9f0",
            "status": "INCOMPLETE_KNOWN_LIFECYCLE_PREFLIGHT_FAILURE",
        },
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "ticks_per_source": PANEL_TICKS,
            "conditions": list(CONDITIONS),
            "execution": "CPU; paired same-seed runs; result root project-external",
        },
        "lifecycle_preflight": {
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "capacity_basis": "retention_ticks_plus_one_final_event_per_world_tick_plus_fixed_headroom",
            "v0232_reference": "docs/迭代/v0.232_有序面板ThoughtEvent容量治理.md",
            "capacity_is_subject_capability_claim": False,
            "fail_closed_on_ancestry_or_capacity_error": True,
        },
        "source_identity": source_identity,
        "intervention": {
            "intact": "existing inherit_structure_on_birth=true path",
            "structural_inheritance_cut": (
                "study-local SubjectVMConfig inherit_structure_on_birth=false"
            ),
            "shared_graph_initializer": True,
            "shared_initial_entity_state": True,
            "shared_world_seed": True,
            "shared_policy_settlement_lifecycle": True,
            "ordinary_feedback_ingress_unchanged": True,
            "e6_lifecycle_enabled": False,
        },
        "heredity_contract": {
            "intact_structural_arrays_parent_copied": True,
            "cut_newborn_uses_existing_initialize_rows": True,
            "dynamic_state_not_inherited_claim": True,
            "learned_node_edge_deltas_reset_at_birth": True,
            "observer_fields_feed_back": False,
        },
        "observed_surface": [
            "lifecycle preflight and ancestry validation",
            "accepted birth/death plans",
            "parent-child stable entity identity",
            "lineage and generation outcome",
            "parent/child structural hash",
            "newborn learned-delta reset",
            "ordinary feedback-plasticity accounting",
        ],
        "support_conditions": {
            "same_initial_graph_and_state_hash_per_pair": True,
            "intact_parent_structural_hash_copied": True,
            "cut_structural_hash_difference_observed": True,
            "newborn_learned_delta_reset": True,
            "accepted_birth_identity_join": True,
            "cross_generation_opportunity_recorded": True,
            "lifecycle_safe_execution": True,
            "no_effect_size_floor": True,
            "no_panel_rescue_or_parameter_change": True,
        },
        "configuration_contract": {
            "new_shared_runtime_owner": False,
            "candidate_selection_or_ranking": False,
            "goal_value_reward_inference": False,
            "natural_e6_learning": False,
            "fitness_qualification": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "paired natural structural-inheritance cross-generation consequence audit only; "
            "no fitness, lifecycle selection, acquired learned-state heredity, lifetime learning "
            "or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("lifecycle-safe target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("lifecycle-safe target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(value) for value in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("lifecycle-safe target seed panel mismatch")
    if int(panel.get("ticks_per_source", -1)) != PANEL_TICKS:
        raise ValueError("lifecycle-safe target tick panel mismatch")
    if tuple(panel.get("conditions", ())) != CONDITIONS:
        raise ValueError("lifecycle-safe target condition order mismatch")
    lifecycle = payload.get("lifecycle_preflight", {})
    if int(lifecycle.get("thought_event_capacity_per_subject", -1)) != THOUGHT_EVENT_CAPACITY:
        raise ValueError("lifecycle-safe target ThoughtEvent capacity mismatch")
    if int(lifecycle.get("thought_event_retention_ticks", -1)) != THOUGHT_EVENT_RETENTION_TICKS:
        raise ValueError("lifecycle-safe target ThoughtEvent retention mismatch")
    for entry in payload.get("source_identity", ()):
        source = project / str(entry.get("path", ""))
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"lifecycle-safe source identity mismatch: {entry.get('path')}")
    return {
        "target_sha256": canonical,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "thought_event_capacity": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
    }


def _lineage_map(report: dict[str, Any], field: str) -> dict[str, int]:
    value = report.get(field, {})
    if not isinstance(value, dict):
        raise ValueError(f"lifecycle-safe report field {field} is not a map")
    return {str(key): int(item) for key, item in value.items()}


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    if int(intact.get("seed", -1)) != int(cut.get("seed", -2)):
        raise ValueError("lifecycle-safe pair seed identity mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("lifecycle-safe pair initial graph hash mismatch")
    if intact.get("initial_state_sha256") != cut.get("initial_state_sha256"):
        raise ValueError("lifecycle-safe pair initial state hash mismatch")
    if intact.get("condition") != "intact" or cut.get("condition") != CONDITIONS[1]:
        raise ValueError("lifecycle-safe pair condition order mismatch")
    if not bool(intact.get("lifecycle_safe_execution", False)) or not bool(
        cut.get("lifecycle_safe_execution", False)
    ):
        raise ValueError("lifecycle-safe pair has incomplete lifecycle execution")
    intact_copy = bool(intact.get("structural_parent_copy_all", False))
    cut_effective = bool(cut.get("structural_cut_all_changed", False))
    cut_exercised = bool(cut.get("structural_cut_exercised", False))
    reset = bool(intact.get("newborn_acquired_delta_zero_all", False)) and bool(
        cut.get("newborn_acquired_delta_zero_all", False)
    )
    identity = bool(intact.get("parent_child_identity_all", False)) and bool(
        cut.get("parent_child_identity_all", False)
    )
    cross_generation = bool(
        int(intact.get("max_generation", 0)) >= 2
        or int(cut.get("max_generation", 0)) >= 2
    )
    final_alive_difference = _lineage_map(intact, "final_lineage_alive") != _lineage_map(
        cut, "final_lineage_alive"
    )
    birth_difference = _lineage_map(intact, "accepted_births_by_lineage") != _lineage_map(
        cut, "accepted_births_by_lineage"
    )
    death_difference = int(intact.get("deaths", 0)) != int(cut.get("deaths", 0))
    outcome_difference = bool(final_alive_difference or birth_difference or death_difference)
    identified = bool(
        intact_copy
        and cut_effective
        and cut_exercised
        and reset
        and identity
        and cross_generation
        and outcome_difference
    )
    return {
        "schema": PAIR_SCHEMA,
        "seed": int(intact["seed"]),
        "graph_initializer_sha256": str(intact["graph_initializer_sha256"]),
        "initial_state_sha256": str(intact["initial_state_sha256"]),
        "lifecycle_safe_execution": True,
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "same_initial_graph": True,
        "same_initial_state": True,
        "intact_structural_parent_copy_checked": intact_copy,
        "cut_structural_difference_checked": cut_effective,
        "structural_inheritance_cut_exercised": cut_exercised,
        "parent_child_identity_checked": identity,
        "newborn_learned_delta_reset_checked": reset,
        "cross_generation_opportunity_observed": cross_generation,
        "lineage_final_alive_difference_observed": final_alive_difference,
        "lineage_birth_difference_observed": birth_difference,
        "death_count_difference_observed": death_difference,
        "paired_cross_generation_outcome_difference_observed": outcome_difference,
        "natural_inherited_structure_cross_generation_consequence_identified": identified,
        "fitness_qualification": False,
        "lifecycle_selection_qualification": False,
        "acquired_learned_state_heredity": False,
        "lifetime_learning_qualification": False,
        "catalytic_qualification": False,
        "interpretation": (
            "A positive pair is only a bounded natural structural-inheritance "
            "cross-generation outcome signal; it is not fitness, selection, "
            "acquired learned-state heredity or catalytic qualification."
        ),
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(pairs, key=lambda item: int(item["seed"]))
    if tuple(int(item["seed"]) for item in ordered) != PANEL_SEEDS:
        raise ValueError("lifecycle-safe panel seed coverage is incomplete")
    identified = sum(
        bool(item["natural_inherited_structure_cross_generation_consequence_identified"])
        for item in ordered
    )
    return {
        "schema": REPORT_SCHEMA,
        "study_id": STUDY_ID,
        "panel_seed_count": len(ordered),
        "panel_ticks_per_source": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "lifecycle_safe_execution_source_count": sum(
            bool(item["lifecycle_safe_execution"]) for item in ordered
        ),
        "cross_generation_opportunity_source_count": sum(
            bool(item["cross_generation_opportunity_observed"]) for item in ordered
        ),
        "intact_structural_copy_source_count": sum(
            bool(item["intact_structural_parent_copy_checked"]) for item in ordered
        ),
        "cut_effective_source_count": sum(
            bool(item["structural_inheritance_cut_exercised"]) for item in ordered
        ),
        "paired_outcome_difference_source_count": sum(
            bool(item["paired_cross_generation_outcome_difference_observed"])
            for item in ordered
        ),
        "natural_inherited_structure_cross_generation_consequence_identified_source_count": identified,
        "status": (
            "STRUCTURAL_INHERITANCE_CONSEQUENCE_IDENTIFIED_IN_NATURAL_SUBSET"
            if identified
            else "STRUCTURAL_INHERITANCE_CONSEQUENCE_NOT_IDENTIFIED"
        ),
        "pairs": ordered,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "fitness_qualification": False,
        "lifecycle_selection_qualification": False,
        "acquired_learned_state_heredity": False,
        "lifetime_learning_qualification": False,
        "catalytic_qualification": False,
        "claim_boundary": (
            "Paired natural structural-inheritance cross-generation consequence audit only. "
            "No fitness, lifecycle selection, acquired learned-state heredity, lifetime "
            "learning or catalytic qualification claim."
        ),
    }


__all__ = [
    "ARM_SCHEMA",
    "CONDITIONS",
    "PANEL_SEEDS",
    "PANEL_TICKS",
    "PAIR_SCHEMA",
    "REPORT_SCHEMA",
    "STUDY_ID",
    "TARGET_SCHEMA",
    "THOUGHT_EVENT_CAPACITY",
    "THOUGHT_EVENT_RETENTION_TICKS",
    "assemble_panel",
    "assess_pair",
    "build_target",
    "canonical_sha256",
    "file_sha256",
    "target_source_paths",
    "verify_target",
]
