"""Contract and raw-only assessment for the v0.275 fresh-seed causal-cut replication."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-NATURAL-LIFETIME-PLASTICITY-CAUSAL-CUT-REPLICATION"
TARGET_SCHEMA = "se-subject-vm-natural-lifetime-plasticity-causal-cut-replication-target-v1"
REPORT_SCHEMA = "se-subject-vm-natural-lifetime-plasticity-causal-cut-replication-report-v1"
PAIR_SCHEMA = "se-subject-vm-natural-lifetime-plasticity-causal-cut-replication-pair-v1"
CONDITIONS = ("intact", "feedback_plasticity_cut")
PANEL_SEEDS = tuple(range(91701, 91709))
PANEL_TICKS = 128
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
BASE_TARGET_SHA256 = "a76438456fb333923a342e90cc33b99649acf9e27f22f602364c873ca72dd377"
BASE_IDENTIFIED_SOURCE_COUNT = 4
BASE_INTACT_UPDATE_SOURCE_COUNT = 5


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
        "docs/迭代/v0.275_自然lifetime_plasticity因果cut新鲜种子复现合同.md",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/README.md",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/contract.py",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/run_panel.py",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/study.json",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_replication_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_NATURAL_CAUSAL_CUT_REPLICATION_AUDIT",
        "replicates_study_id": "SUBJECT-NN-NATURAL-LIFETIME-PLASTICITY-CAUSAL-CUT",
        "replication_reference": {
            "base_target_sha256": BASE_TARGET_SHA256,
            "base_panel_seeds": [91201, 91202, 91203, 91204, 91205, 91206, 91207, 91208],
            "base_identified_source_count": BASE_IDENTIFIED_SOURCE_COUNT,
            "base_intact_update_source_count": BASE_INTACT_UPDATE_SOURCE_COUNT,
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
            "same_shape_as_base_panel_except_lifecycle_preflight": True,
        },
        "lifecycle_preflight": {
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "capacity_basis": "retention_ticks_plus_one_final_event_per_world_tick_plus_fixed_headroom",
            "reference": "docs/迭代/v0.232_有序面板ThoughtEvent容量治理.md",
            "fail_closed_on_ancestry_or_capacity_error": True,
            "preregistered_before_any_pair_result_was_observed": True,
            "base_default_capacity_per_subject": 12,
            "first_attempt_blocked_by_known_ancestry_fail_closed": True,
        },
        "replication_contract": {
            "pair_identification_conditions_match_base_contract": True,
            "no_effect_size_floor": True,
            "no_result_dependent_rerun_extension_or_rescue": True,
            "identified_count_reported_descriptively_against_reference": True,
            "lifecycle_safe_capacity_override_preregistered_pre_execution": True,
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
        "observed_surface": {
            "lifetime_write_surface": (
                "runtime feedback_plasticity_accounting plus learned node bias and edge gate state"
            ),
            "paired_trajectory_surface": (
                "active stable entity IDs and candidate emission signatures recorded by the base observer"
            ),
            "observer_only": True,
        },
        "configuration_contract": {
            "new_shared_runtime_owner": False,
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
            "goal_value_reward_inference": False,
            "natural_e6_learning": False,
            "lifetime_learning_qualification": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "fresh-seed paired replication of the natural ordinary-plasticity causal-cut "
            "audit only; no E6 causal learning, natural lifetime learning qualification, "
            "target+argument producer closure, cross-generation lifecycle selection or "
            "catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("causal-cut replication target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {
        key: value for key, value in payload.items() if key != "canonical_sha256"
    }
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("causal-cut replication target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(value) for value in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("causal-cut replication target seed panel mismatch")
    if int(panel.get("ticks_per_source", -1)) != PANEL_TICKS:
        raise ValueError("causal-cut replication target tick panel mismatch")
    if tuple(panel.get("conditions", ())) != CONDITIONS:
        raise ValueError("causal-cut replication target condition order mismatch")
    reference = payload.get("replication_reference", {})
    if reference.get("not_a_gate") is not True or reference.get("descriptive_only") is not True:
        raise ValueError("replication reference must stay descriptive and non-gating")
    if str(reference.get("base_target_sha256", "")) != BASE_TARGET_SHA256:
        raise ValueError("replication base target identity mismatch")
    lifecycle = payload.get("lifecycle_preflight", {})
    if int(lifecycle.get("thought_event_capacity_per_subject", -1)) != THOUGHT_EVENT_CAPACITY:
        raise ValueError("causal-cut replication target ThoughtEvent capacity mismatch")
    if int(lifecycle.get("thought_event_retention_ticks", -1)) != THOUGHT_EVENT_RETENTION_TICKS:
        raise ValueError("causal-cut replication target ThoughtEvent retention mismatch")
    if lifecycle.get("fail_closed_on_ancestry_or_capacity_error") is not True:
        raise ValueError("causal-cut replication target lifecycle preflight mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("causal-cut replication source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"causal-cut replication source identity mismatch: {entry.get('path')}"
            )
    return {
        "target_sha256": canonical,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "thought_event_capacity": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
    }


def _audit(record: dict[str, Any]) -> dict[str, Any]:
    audit = record.get("lifetime_audit")
    if not isinstance(audit, dict):
        raise ValueError("causal-cut replication record lacks lifetime audit")
    required = (
        "cumulative_updated_nodes",
        "cumulative_updated_edges",
        "cumulative_applied_l1_delta",
        "active_entity_ids",
        "candidate_signature",
    )
    if any(key not in audit for key in required):
        raise ValueError("causal-cut replication audit is incomplete")
    return audit


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    """Assess one frozen same-seed pair without applying a numerical threshold."""

    if int(intact.get("seed", -1)) != int(cut.get("seed", -2)):
        raise ValueError("causal-cut replication pair seed identity mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("causal-cut replication pair initial graph hash mismatch")
    for arm_name, arm in (("intact", intact), ("cut", cut)):
        if (
            not bool(arm.get("lifecycle_safe_execution", False))
            or int(arm.get("thought_event_capacity_per_subject", -1)) != THOUGHT_EVENT_CAPACITY
            or int(arm.get("thought_event_retention_ticks", -1)) != THOUGHT_EVENT_RETENTION_TICKS
        ):
            raise ValueError(
                f"causal-cut replication {arm_name} arm lifecycle preflight mismatch"
            )
    intact_records = list(intact.get("tick_records", ()))
    cut_records = list(cut.get("tick_records", ()))
    if len(intact_records) != PANEL_TICKS or len(cut_records) != PANEL_TICKS:
        raise ValueError("causal-cut replication pair tick coverage is incomplete")

    intact_audits = [_audit(record) for record in intact_records]
    cut_audits = [_audit(record) for record in cut_records]
    cut_zero_writes = all(
        int(audit["cumulative_updated_nodes"]) == 0
        and int(audit["cumulative_updated_edges"]) == 0
        and float(audit["cumulative_applied_l1_delta"]) == 0.0
        for audit in cut_audits
    )
    intact_update_observed = (
        int(intact_audits[-1]["cumulative_updated_nodes"])
        + int(intact_audits[-1]["cumulative_updated_edges"])
        > 0
    )
    divergent_ticks = [
        index
        for index, (intact_audit, cut_audit) in enumerate(
            zip(intact_audits, cut_audits, strict=True)
        )
        if (
            intact_audit["active_entity_ids"] != cut_audit["active_entity_ids"]
            or intact_audit["candidate_signature"]
            != cut_audit["candidate_signature"]
        )
    ]
    trajectory_divergence_observed = bool(divergent_ticks)
    causal_cut_identified = bool(
        cut_zero_writes
        and intact_update_observed
        and trajectory_divergence_observed
    )
    return {
        "schema": PAIR_SCHEMA,
        "seed": int(intact["seed"]),
        "graph_initializer_sha256": str(intact["graph_initializer_sha256"]),
        "ticks": PANEL_TICKS,
        "same_initial_graph": True,
        "lifecycle_safe_execution": True,
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "cut_zero_feedback_plasticity_writes": cut_zero_writes,
        "intact_natural_update_observed": intact_update_observed,
        "trajectory_divergence_observed": trajectory_divergence_observed,
        "divergent_tick_indices": divergent_ticks,
        "first_divergent_tick": (
            None if not divergent_ticks else int(divergent_ticks[0])
        ),
        "intact_final_updated_nodes": int(
            intact_audits[-1]["cumulative_updated_nodes"]
        ),
        "intact_final_updated_edges": int(
            intact_audits[-1]["cumulative_updated_edges"]
        ),
        "intact_final_applied_l1_delta": float(
            intact_audits[-1]["cumulative_applied_l1_delta"]
        ),
        "cut_final_updated_nodes": int(cut_audits[-1]["cumulative_updated_nodes"]),
        "cut_final_updated_edges": int(cut_audits[-1]["cumulative_updated_edges"]),
        "cut_final_applied_l1_delta": float(
            cut_audits[-1]["cumulative_applied_l1_delta"]
        ),
        "ordinary_plasticity_causal_cut_replicated": causal_cut_identified,
        "natural_lifetime_learning_qualification": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "interpretation": (
            "The pair identifies that the bounded ordinary graph-plasticity causal "
            "trajectory contribution reappears on a fresh seed only when intact writes "
            "and a paired trajectory difference coexist. It is not an E6 learning or "
            "selection claim."
        ),
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(pairs, key=lambda item: int(item["seed"]))
    if tuple(int(item["seed"]) for item in ordered) != PANEL_SEEDS:
        raise ValueError("causal-cut replication panel seed coverage is incomplete")
    complete = all(
        bool(item["same_initial_graph"])
        and bool(item["lifecycle_safe_execution"])
        and bool(item["cut_zero_feedback_plasticity_writes"])
        for item in ordered
    )
    update_sources = sum(
        bool(item["intact_natural_update_observed"]) for item in ordered
    )
    divergence_sources = sum(
        bool(item["trajectory_divergence_observed"]) for item in ordered
    )
    identified_sources = sum(
        bool(item["ordinary_plasticity_causal_cut_replicated"]) for item in ordered
    )
    identified = bool(complete and identified_sources > 0)
    return {
        "schema": REPORT_SCHEMA,
        "study_id": STUDY_ID,
        "panel_seed_count": len(ordered),
        "panel_ticks_per_source": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "lifecycle_safe_execution_source_count": sum(bool(item["lifecycle_safe_execution"]) for item in ordered),
        "same_initial_graph_all_pairs": complete,
        "cut_zero_writes_all_pairs": complete,
        "intact_update_source_count": update_sources,
        "trajectory_divergence_source_count": divergence_sources,
        "causal_cut_replicated_source_count": identified_sources,
        "ordinary_plasticity_causal_cut_replicated": identified,
        "replication_reference_descriptive_only": {
            "base_target_sha256": BASE_TARGET_SHA256,
            "base_identified_source_count": BASE_IDENTIFIED_SOURCE_COUNT,
            "base_intact_update_source_count": BASE_INTACT_UPDATE_SOURCE_COUNT,
            "fresh_identified_source_count": identified_sources,
            "comparison_kind": "descriptive side-by-side counts only; no gate",
        },
        "status": (
            "CAUSAL_CUT_DIVERGENCE_REPLICATED_IN_FRESH_SUBSET"
            if identified
            else "CAUSAL_CUT_DIVERGENCE_NOT_REPLICATED_IN_FRESH_SUBSET"
        ),
        "pairs": ordered,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "natural_lifetime_learning_qualification": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "claim_boundary": (
            "This is a fresh-seed replication of the paired natural ordinary-plasticity "
            "causal-cut result. It does not establish E6 causal learning, natural "
            "lifetime learning qualification, natural target+argument producer/co-exposure "
            "closure, cross-generation lifecycle selection or catalytic qualification."
        ),
    }


__all__ = [
    "BASE_IDENTIFIED_SOURCE_COUNT", "BASE_INTACT_UPDATE_SOURCE_COUNT",
    "BASE_TARGET_SHA256", "CONDITIONS", "PANEL_SEEDS", "PANEL_TICKS",
    "PAIR_SCHEMA", "REPORT_SCHEMA", "STUDY_ID", "TARGET_SCHEMA",
    "assemble_panel", "assess_pair", "build_target", "canonical_sha256",
    "file_sha256", "target_source_paths", "verify_target",
]
