"""Contract helpers for the natural lifetime plasticity causal-cut panel."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-NATURAL-LIFETIME-PLASTICITY-CAUSAL-CUT"
TARGET_SCHEMA = "se-subject-vm-natural-lifetime-plasticity-causal-cut-target-v1"
REPORT_SCHEMA = "se-subject-vm-natural-lifetime-plasticity-causal-cut-report-v1"
PAIR_SCHEMA = "se-subject-vm-natural-lifetime-plasticity-causal-cut-pair-v1"
CONDITIONS = ("intact", "feedback_plasticity_cut")
PANEL_SEEDS = tuple(range(91201, 91209))
PANEL_TICKS = 128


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
        "docs/迭代/v0.269_自然lifetime_plasticity因果cut合同.md",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_v1/README.md",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_v1/contract.py",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_v1/run_panel.py",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_v1/study.json",
        "studies/d1z_subject_vm_natural_lifetime_plasticity_causal_cut_v1/test_contract.py",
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
        "evidence_class": "DEVELOPMENT_NATURAL_CAUSAL_CUT",
        "base_study_id": "SUBJECT-NN-WORLD-INTENT-NATURAL-OBSERVATION",
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "ticks_per_source": PANEL_TICKS,
            "paired_conditions": list(CONDITIONS),
            "execution": "CPU; same seed and source structure per pair; result root project-external",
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
        "support_conditions": {
            "same_initial_graph_hash_per_pair": True,
            "cut_has_zero_feedback_plasticity_writes": True,
            "intact_has_natural_ordinary_update": True,
            "at_least_one_paired_trajectory_difference": True,
            "no_effect_size_floor": True,
            "no_panel_rescue_or_parameter_change": True,
        },
        "configuration_contract": {
            "new_shared_runtime_owner": False,
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
            "goal_value_reward_inference": False,
            "e6_lifecycle_enabled": False,
            "natural_e6_learning": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "paired natural ordinary-plasticity causal-cut evidence only; no E6 causal "
            "learning, natural target+argument producer qualification, cross-generation "
            "lifecycle selection or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("natural lifetime target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {
        key: value for key, value in payload.items() if key != "canonical_sha256"
    }
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("natural lifetime target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(value) for value in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("natural lifetime target seed panel mismatch")
    if int(panel.get("ticks_per_source", -1)) != PANEL_TICKS:
        raise ValueError("natural lifetime target tick panel mismatch")
    if tuple(panel.get("paired_conditions", ())) != CONDITIONS:
        raise ValueError("natural lifetime target condition order mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("natural lifetime source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"natural lifetime source identity mismatch: {entry.get('path')}"
            )
    return {
        "target_sha256": canonical,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
        "conditions": list(CONDITIONS),
    }


def _audit(record: dict[str, Any]) -> dict[str, Any]:
    audit = record.get("lifetime_audit")
    if not isinstance(audit, dict):
        raise ValueError("natural lifetime record lacks lifetime audit")
    required = (
        "cumulative_updated_nodes",
        "cumulative_updated_edges",
        "cumulative_applied_l1_delta",
        "active_entity_ids",
        "candidate_signature",
    )
    if any(key not in audit for key in required):
        raise ValueError("natural lifetime audit is incomplete")
    return audit


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    """Assess one frozen same-seed pair without applying a numerical threshold."""

    if int(intact.get("seed", -1)) != int(cut.get("seed", -2)):
        raise ValueError("natural lifetime pair seed identity mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("natural lifetime pair initial graph hash mismatch")
    intact_records = list(intact.get("tick_records", ()))
    cut_records = list(cut.get("tick_records", ()))
    if len(intact_records) != PANEL_TICKS or len(cut_records) != PANEL_TICKS:
        raise ValueError("natural lifetime pair tick coverage is incomplete")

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
        "natural_ordinary_plasticity_causal_cut_identified": causal_cut_identified,
        "natural_lifetime_learning": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "interpretation": (
            "The pair identifies an ordinary graph-plasticity causal contribution "
            "only when intact writes and a paired trajectory difference coexist. "
            "It does not qualify E6 causal learning or cross-generation selection."
        ),
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(pairs, key=lambda item: int(item["seed"]))
    if tuple(int(item["seed"]) for item in ordered) != PANEL_SEEDS:
        raise ValueError("natural lifetime panel seed coverage is incomplete")
    complete = all(
        bool(item["same_initial_graph"])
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
        bool(item["natural_ordinary_plasticity_causal_cut_identified"])
        for item in ordered
    )
    identified = bool(complete and identified_sources > 0)
    return {
        "schema": REPORT_SCHEMA,
        "study_id": STUDY_ID,
        "panel_seed_count": len(ordered),
        "panel_ticks_per_source": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "same_initial_graph_all_pairs": complete,
        "cut_zero_writes_all_pairs": complete,
        "intact_update_source_count": update_sources,
        "trajectory_divergence_source_count": divergence_sources,
        "causal_cut_identified_source_count": identified_sources,
        "natural_ordinary_plasticity_causal_cut_identified": identified,
        "status": (
            "CAUSAL_CUT_IDENTIFIED_IN_NATURAL_SUBSET"
            if identified
            else "CAUSAL_CUT_NOT_IDENTIFIED"
        ),
        "pairs": ordered,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "natural_lifetime_learning": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "claim_boundary": (
            "This is a paired natural ordinary-plasticity causal-cut result. "
            "It does not establish E6 causal learning, natural target+argument "
            "producer/co-exposure, cross-generation lifecycle selection or catalytic "
            "qualification."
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
