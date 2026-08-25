"""Contract and raw-only assessment for the v0.274 fresh-seed replication."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-NATURAL-PLASTICITY-CROSS-GENERATION-REPLICATION"
TARGET_SCHEMA = "se-subject-vm-natural-plasticity-cross-generation-replication-target-v1"
REPORT_SCHEMA = "se-subject-vm-natural-plasticity-cross-generation-replication-report-v1"
PAIR_SCHEMA = "se-subject-vm-natural-plasticity-cross-generation-replication-pair-v1"
ARM_SCHEMA = "se-subject-vm-natural-plasticity-cross-generation-replication-arm-v1"
CONDITIONS = ("intact", "feedback_plasticity_cut")
PANEL_SEEDS = tuple(range(91601, 91609))
PANEL_TICKS = 256
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
BASE_TARGET_SHA256 = "3a4d934a181bfdb18bbe25b09e5ad207857143a200d857b8e23334178a5d859c"
BASE_IDENTIFIED_SOURCE_COUNT = 5


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.274_自然ordinary-plasticity跨代consequence新鲜种子复现合同.md",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/README.md",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/contract.py",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/run_panel.py",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/study.json",
        "studies/d1z_subject_vm_natural_plasticity_cross_generation_replication_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_NATURAL_CROSS_GENERATION_REPLICATION_AUDIT",
        "replicates_study_id": "SUBJECT-NN-NATURAL-PLASTICITY-CROSS-GENERATION-AUDIT",
        "replication_reference": {
            "base_target_sha256": BASE_TARGET_SHA256,
            "base_panel_seeds": [91301, 91302, 91303, 91304, 91305, 91306, 91307, 91308],
            "base_identified_source_count": BASE_IDENTIFIED_SOURCE_COUNT,
            "descriptive_only": True,
            "not_a_gate": True,
            "no_threshold_or_rescue_derived_from_reference": True,
        },
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "ticks_per_source": PANEL_TICKS,
            "conditions": list(CONDITIONS),
            "execution": "CPU; paired same-seed runs; result root project-external",
            "seeds_are_fresh_and_unused": True,
        },
        "lifecycle_preflight": {
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "capacity_basis": "retention_ticks_plus_one_final_event_per_world_tick_plus_fixed_headroom",
            "reference": "docs/迭代/v0.232_有序面板ThoughtEvent容量治理.md",
            "fail_closed_on_ancestry_or_capacity_error": True,
        },
        "replication_contract": {
            "pair_identification_conditions_match_base_contract": True,
            "no_effect_size_floor": True,
            "no_result_dependent_rerun_extension_or_rescue": True,
            "identified_count_reported_descriptively_against_reference": True,
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(project / path)}
            for path in target_source_paths()
        ],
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
        "configuration_contract": {
            "new_shared_runtime_owner": False,
            "candidate_selection_or_ranking": False,
            "goal_value_reward_inference": False,
            "natural_e6_learning": False,
            "lifetime_learning_qualification": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "paired fresh-seed replication of the natural ordinary-plasticity "
            "cross-generation consequence audit only; no acquired learned-delta "
            "inheritance, general lifetime learning, fitness qualification, lifecycle "
            "selection qualification or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("replication target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("replication target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(value) for value in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("replication target seed panel mismatch")
    if int(panel.get("ticks_per_source", -1)) != PANEL_TICKS:
        raise ValueError("replication target tick panel mismatch")
    if tuple(panel.get("conditions", ())) != CONDITIONS:
        raise ValueError("replication target condition order mismatch")
    lifecycle = payload.get("lifecycle_preflight", {})
    if int(lifecycle.get("thought_event_capacity_per_subject", -1)) != THOUGHT_EVENT_CAPACITY:
        raise ValueError("replication target ThoughtEvent capacity mismatch")
    if int(lifecycle.get("thought_event_retention_ticks", -1)) != THOUGHT_EVENT_RETENTION_TICKS:
        raise ValueError("replication target ThoughtEvent retention mismatch")
    reference = payload.get("replication_reference", {})
    if reference.get("not_a_gate") is not True or reference.get("descriptive_only") is not True:
        raise ValueError("replication reference must stay descriptive and non-gating")
    if str(reference.get("base_target_sha256", "")) != BASE_TARGET_SHA256:
        raise ValueError("replication base target identity mismatch")
    for entry in payload.get("source_identity", ()):
        source = project / str(entry.get("path", ""))
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"replication source identity mismatch: {entry.get('path')}")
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
        raise ValueError(f"replication report field {field} is not a map")
    return {str(key): int(item) for key, item in value.items()}


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    if int(intact.get("seed", -1)) != int(cut.get("seed", -2)):
        raise ValueError("replication pair seed identity mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("replication pair initial graph hash mismatch")
    if intact.get("initial_state_sha256") != cut.get("initial_state_sha256"):
        raise ValueError("replication pair initial state hash mismatch")
    if intact.get("condition") != "intact" or cut.get("condition") != CONDITIONS[1]:
        raise ValueError("replication pair condition order mismatch")
    if not bool(intact.get("lifecycle_safe_execution", False)) or not bool(cut.get("lifecycle_safe_execution", False)):
        raise ValueError("replication pair lifecycle execution incomplete")
    cut_zero = (
        int(cut.get("updated_nodes", -1)) == 0
        and int(cut.get("updated_edges", -1)) == 0
        and float(cut.get("applied_l1_delta", -1.0)) == 0.0
    )
    intact_update = int(intact.get("updated_nodes", 0)) + int(intact.get("updated_edges", 0)) > 0
    structural = bool(intact.get("structural_inheritance_all", False))
    reset = bool(intact.get("newborn_acquired_delta_zero_all", False)) and bool(cut.get("newborn_acquired_delta_zero_all", False))
    identity = bool(intact.get("parent_child_identity_all", False)) and bool(cut.get("parent_child_identity_all", False))
    cross_generation = bool(
        int(intact.get("max_generation", 0)) >= 2
        or int(cut.get("max_generation", 0)) >= 2
    )
    final_alive_difference = _lineage_map(intact, "final_lineage_alive") != _lineage_map(cut, "final_lineage_alive")
    birth_difference = _lineage_map(intact, "accepted_births_by_lineage") != _lineage_map(cut, "accepted_births_by_lineage")
    death_difference = int(intact.get("deaths", 0)) != int(cut.get("deaths", 0))
    outcome_difference = bool(final_alive_difference or birth_difference or death_difference)
    identified = bool(cut_zero and intact_update and structural and reset and identity and cross_generation and outcome_difference)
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
        "cut_zero_feedback_plasticity_writes": cut_zero,
        "intact_natural_update_observed": intact_update,
        "structural_inheritance_checked": structural,
        "parent_child_identity_checked": identity,
        "newborn_learned_delta_reset_checked": reset,
        "cross_generation_opportunity_observed": cross_generation,
        "lineage_final_alive_difference_observed": final_alive_difference,
        "lineage_birth_difference_observed": birth_difference,
        "death_count_difference_observed": death_difference,
        "paired_cross_generation_outcome_difference_observed": outcome_difference,
        "ordinary_plasticity_cross_generation_consequence_replicated": identified,
        "inherited_acquired_content": False,
        "lifetime_learning_qualification": False,
        "fitness_qualification": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "interpretation": (
            "A positive pair only shows that the bounded ordinary-plasticity-mediated "
            "cross-generation outcome signal reappears on a fresh natural seed with "
            "structural heredity and learned-delta reset verified; it is not a learning, "
            "selection or catalytic claim."
        ),
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(pairs, key=lambda item: int(item["seed"]))
    if tuple(int(item["seed"]) for item in ordered) != PANEL_SEEDS:
        raise ValueError("replication panel seed coverage is incomplete")
    identified = sum(bool(item["ordinary_plasticity_cross_generation_consequence_replicated"]) for item in ordered)
    return {
        "schema": REPORT_SCHEMA,
        "study_id": STUDY_ID,
        "panel_seed_count": len(ordered),
        "panel_ticks_per_source": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "lifecycle_safe_execution_source_count": sum(bool(item["lifecycle_safe_execution"]) for item in ordered),
        "cut_zero_write_source_count": sum(bool(item["cut_zero_feedback_plasticity_writes"]) for item in ordered),
        "cross_generation_opportunity_source_count": sum(bool(item["cross_generation_opportunity_observed"]) for item in ordered),
        "ordinary_plasticity_update_source_count": sum(bool(item["intact_natural_update_observed"]) for item in ordered),
        "paired_outcome_difference_source_count": sum(bool(item["paired_cross_generation_outcome_difference_observed"]) for item in ordered),
        "ordinary_plasticity_cross_generation_consequence_replicated_source_count": identified,
        "replication_reference_descriptive_only": {
            "base_target_sha256": BASE_TARGET_SHA256,
            "base_identified_source_count": BASE_IDENTIFIED_SOURCE_COUNT,
            "fresh_identified_source_count": identified,
            "comparison_kind": "descriptive side-by-side counts only; no gate",
        },
        "status": (
            "ORDINARY_PLASTICITY_CROSS_GENERATION_CONSEQUENCE_OBSERVED_IN_FRESH_SUBSET"
            if identified
            else "ORDINARY_PLASTICITY_CROSS_GENERATION_CONSEQUENCE_NOT_REPLICATED_IN_FRESH_SUBSET"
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
            "Paired fresh-seed replication of the natural ordinary-plasticity "
            "cross-generation consequence audit only. No acquired learned-delta "
            "inheritance, general lifetime learning, fitness, lifecycle selection or "
            "catalytic qualification claim."
        ),
    }


__all__ = [
    "ARM_SCHEMA", "BASE_IDENTIFIED_SOURCE_COUNT", "BASE_TARGET_SHA256", "CONDITIONS",
    "PANEL_SEEDS", "PANEL_TICKS", "PAIR_SCHEMA", "REPORT_SCHEMA", "STUDY_ID",
    "TARGET_SCHEMA", "THOUGHT_EVENT_CAPACITY", "THOUGHT_EVENT_RETENTION_TICKS",
    "assemble_panel", "assess_pair", "build_target", "canonical_sha256",
    "file_sha256", "target_source_paths", "verify_target",
]
