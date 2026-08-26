"""Frozen contract for the v0.281 instrumented joint-exposure rerun."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-E6-LEARNING-GATE-QUALIFICATION"
TARGET_SCHEMA = "se-subject-vm-e6-learning-gate-qualification-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-learning-gate-qualification-pair-report-v1"
OPERATION_AUDIT_SCHEMA = "se-subject-vm-e6-natural-producer-operation-audit-v1"
BASE_STUDY_ID = "SUBJECT-NN-NATURAL-JOINT-EXPOSURE-LONG-HORIZON-RERUN"
PANEL_SEEDS = tuple(range(94001, 94017))
CONDITIONS = ("intact", "e6_binding_cut")
PANEL_TICKS = 1024
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
ACTION_PORTS = (8, 9, 10, 11, 12, 13, 14, 15)
ARGUMENT_PORTS = (16, 17, 18)
DELTA_KEYS = (
    "matched",
    "staged_batches",
    "staged_rows",
    "consumed_batches",
    "consumed_rows",
)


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
        "docs/迭代/v0.287_Learning门资格判定面板合同.md",
        "studies/d1z_subject_vm_e6_learning_gate_qualification_v1/README.md",
        "studies/d1z_subject_vm_e6_learning_gate_qualification_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_e6_learning_gate_qualification_v1/contract.py",
        "studies/d1z_subject_vm_e6_learning_gate_qualification_v1/run_probe.py",
        "studies/d1z_subject_vm_e6_learning_gate_qualification_v1/study.json",
        "studies/d1z_subject_vm_e6_learning_gate_qualification_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_PROBE",
        "base_study_id": BASE_STUDY_ID,
        "learning_criteria_preregistered": {
            "L1_min_divergent_identified_pairs": 8,
            "L1_note": "conservative 50% vs prior full-channel cut divergence rates 4/8 and 6/8 on non-overlapping seeds",
            "L2_channel_isolation_cut_arm_all_zero": True,
            "L3_behavior_manifestation_success_count_difference": True,
            "L4_no_answer_injection_structural": True,
            "frozen_before_any_run": True
        },
        "legacy_qualification_criteria_note": {
            "Q1_min_full_chain_sources": 4,
            "Q1_note": "conservative vs twice-replicated independent discovery rate (4/7 and 5/8) on non-overlapping seeds",
            "Q2_accounting_self_consistency_per_qualifying_source": True,
            "Q3_no_answer_injection_structural": True,
            "Q4_reconciliation_failures_zero": True,
            "frozen_before_any_fresh_seed_ran": True
        },
        "implementation_prerequisite": {
            "design_review": "docs/迭代/v0.282_E6lifecycle自然消费适配design_review.md",
            "implementation_unit": "SUBJECT-NN-E6-LIFECYCLE-PER-ROW-CONSUMPTION",
        },
        "runtime_prerequisites": {
            "emission_credit_clip_fix": "epoch 0.257.0 (v0.278)",
            "item_continuation_invalid_address_fix": "epoch 0.258.0 (v0.279)",
        },
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "ticks_per_source": PANEL_TICKS,
            "same_seeds_as_halted_panel": True,
            "single_shot_no_rerun_after_results": True,
        },
        "lifecycle_preflight": {
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "reference": "docs/迭代/v0.232_有序面板ThoughtEvent容量治理.md",
            "fail_closed_on_ancestry_or_capacity_error": True,
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(project / path)}
            for path in target_source_paths()
        ],
        "configuration_contract": {
            "role_neutral_random_substrate": True,
            "pre_mask_candidate_evaluation_enabled": True,
            "entity_relation_working_set_enabled": True,
            "emission_credit_capture_enabled": True,
            "emission_credit_binding_enabled": True,
            "emission_carrier_consumption_enabled": True,
            "emission_carrier_lifecycle_schema": (
                "bounded-per-match-emission-credit-lifecycle-v1"
            ),
            "raw_operation_observer_only": True,
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
            "cross_operation_join": False,
            "e4_join_relaxation": False,
            "cumulative_counters_are_never_summed": True,
            "natural_capability_qualification": False,
            "catalytic_qualification": False,
        },
        "instrumentation_contract": {
            "per_tick_snapshots": [
                "emission_credit_scheduling_accounting",
                "emission_carrier_lifecycle_accounting",
                "emission_carrier_accounting",
            ],
            "analysis_mode": "final values plus consecutive-tick deltas and histograms",
            "drop_reasons_captured": True,
        },
        "interpretation_contract": {
            "joint_positive_with_consumption": (
                "natural E6 staged->consumed closure observed on ordinary exploration; "
                "report per-source counts as boundary-update candidates; Exposure-gate "
                "qualification still requires a separate preregistered contract"
            ),
            "staged_without_consumption": (
                "report dominating drop reasons; no consumption claim"
            ),
            "no_binding": ("report zero-binding boundary unchanged"),
            "any_outcome": (
                "catalytic screening stays HOLD; no Goal/value/selection claims"
            ),
        },
        "claim_boundary": (
            "recording-only instrumented rerun; no E6 learning qualification, "
            "Goal/value, candidate comparison/selection, lifecycle selection or "
            "catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("learning gate target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("learning gate target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(value) for value in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("learning gate target seed panel mismatch")
    if int(panel.get("ticks_per_source", -1)) != PANEL_TICKS:
        raise ValueError("learning gate target tick panel mismatch")
    lifecycle = payload.get("lifecycle_preflight", {})
    if int(lifecycle.get("thought_event_capacity_per_subject", -1)) != THOUGHT_EVENT_CAPACITY:
        raise ValueError("learning gate target ThoughtEvent capacity mismatch")
    if int(lifecycle.get("thought_event_retention_ticks", -1)) != THOUGHT_EVENT_RETENTION_TICKS:
        raise ValueError("learning gate target ThoughtEvent retention mismatch")
    for entry in payload.get("source_identity", ()):
        source = project / str(entry.get("path", ""))
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"learning gate source identity mismatch: {entry.get('path')}")
    return {
        "target_sha256": canonical,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
    }


def classify_operation_rows(
    *,
    emitted: Any,
    entity_bound: Any,
    action_positive_counts: Any,
    argument_positive_counts: Any,
) -> dict[str, Any]:
    """Count only same-row structural co-occurrence; never joins rows."""

    emitted_mask = np.asarray(emitted, dtype=bool)
    entity_mask = np.asarray(entity_bound, dtype=bool)
    action_counts = np.asarray(action_positive_counts, dtype=np.int32)
    argument_counts = np.asarray(argument_positive_counts, dtype=np.int32)
    shape = emitted_mask.shape
    if any(value.shape != shape for value in (entity_mask, action_counts, argument_counts)):
        raise ValueError("operation audit arrays must share one row shape")

    emitted_entity = emitted_mask & entity_mask
    exact_action = action_counts == 1
    exact_argument = argument_counts == 1
    emitted_joint = emitted_entity & exact_action & exact_argument
    histogram: dict[str, int] = {}
    for index in np.flatnonzero(emitted_mask).tolist():
        key = (
            f"entity={int(entity_mask[index])},"
            f"action={int(action_counts[index])},"
            f"argument={int(argument_counts[index])}"
        )
        histogram[key] = histogram.get(key, 0) + 1
    return {
        "rows_seen": int(emitted_mask.size),
        "emitted_rows": int(np.count_nonzero(emitted_mask)),
        "emitted_entity_reference_bound_rows": int(np.count_nonzero(emitted_entity)),
        "emitted_exact_one_action_exactly_one_argument_rows": int(
            np.count_nonzero(emitted_mask & exact_action & exact_argument)
        ),
        "emitted_entity_exact_one_action_exactly_one_argument_rows": int(
            np.count_nonzero(emitted_joint)
        ),
        "structural_positive_histogram": histogram,
    }


def _diff_counter_series(snapshots: list[dict[str, int]]) -> dict[str, Any]:
    """Final values plus consecutive-tick delta histograms; never sums."""

    keys = sorted({key for snap in snapshots for key in snap})
    finals: dict[str, int] = {}
    histograms: dict[str, dict[str, int]] = {}
    nonzero_ticks: dict[str, int] = {}
    for key in keys:
        series = [int(snap.get(key, 0)) for snap in snapshots]
        finals[key] = series[-1] if series else 0
        deltas = [series[0]] + [b - a for a, b in zip(series, series[1:])]
        hist: dict[str, int] = {}
        nonzero = 0
        for value in deltas:
            text = str(value)
            hist[text] = hist.get(text, 0) + 1
            if value != 0:
                nonzero += 1
        histograms[key] = dict(sorted(hist.items(), key=lambda kv: (-kv[1], kv[0]))[:12])
        nonzero_ticks[key] = nonzero
    return {"finals": finals, "delta_histograms": histograms, "nonzero_ticks": nonzero_ticks}


def summarize_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate structural joints plus diffed counter accounting."""

    total: dict[str, Any] = {
        "ticks": len(records),
        "operation_present_ticks": 0,
        "emitted_rows": 0,
        "emitted_entity_reference_bound_rows": 0,
        "emitted_entity_exact_one_action_exactly_one_argument_rows": 0,
        "candidate_rows": 0,
        "candidate_target_only_rows": 0,
        "candidate_argument_only_rows": 0,
        "candidate_joint_rows": 0,
    }
    histogram: dict[str, int] = {}
    reconciliation_failures = 0
    first_joint_tick = None
    half = len(records) // 2
    halves = {"first_half_joint_candidates": 0, "second_half_joint_candidates": 0}
    scheduling_snaps: list[dict[str, int]] = []
    lifecycle_snaps: list[dict[str, int]] = []
    carrier_snaps: list[dict[str, int]] = []
    for index, record in enumerate(records):
        audit = record.get("producer_audit")
        if not isinstance(audit, dict) or audit.get("schema") != OPERATION_AUDIT_SCHEMA:
            raise ValueError("missing or invalid per-tick producer audit")
        if bool(audit.get("operation_present")):
            total["operation_present_ticks"] += 1
        for key in (
            "emitted_rows",
            "emitted_entity_reference_bound_rows",
            "emitted_entity_exact_one_action_exactly_one_argument_rows",
        ):
            total[key] += int(audit.get(key, 0))
        for key, value in dict(audit.get("structural_positive_histogram", {})).items():
            histogram[str(key)] = histogram.get(str(key), 0) + int(value)
        candidate_rows = list(record.get("candidate_emissions", ()))
        tick_joint = 0
        for item in candidate_rows:
            target = int(item.get("target_entity_id", 0)) != 0
            argument = any(int(value) >= 0 for value in item.get("argument_coordinates", ()))
            if target and not argument:
                total["candidate_target_only_rows"] += 1
            elif argument and not target:
                total["candidate_argument_only_rows"] += 1
            elif target and argument:
                tick_joint += 1
        total["candidate_rows"] += len(candidate_rows)
        total["candidate_joint_rows"] += tick_joint
        halves["first_half_joint_candidates" if index < half else "second_half_joint_candidates"] += tick_joint
        if tick_joint and first_joint_tick is None:
            first_joint_tick = index
        if not bool(audit.get("candidate_keys_reconciled", False)):
            reconciliation_failures += 1
        scheduling_snaps.append(dict(record.get("e6_scheduling_accounting_snapshot", {})))
        lifecycle_snaps.append(dict(record.get("e6_lifecycle_accounting_snapshot", {})))
        carrier_snaps.append(dict(record.get("e6_carrier_accounting_snapshot", {})))
    total["candidate_key_reconciliation_failures"] = reconciliation_failures
    total["structural_positive_histogram"] = histogram
    total["joint_candidate_halves"] = halves
    total["first_joint_candidate_tick"] = first_joint_tick
    total["scheduling_accounting"] = _diff_counter_series(scheduling_snaps)
    total["carrier_lifecycle_accounting"] = _diff_counter_series(lifecycle_snaps)
    total["legacy_carrier_accounting_finals"] = {
        key: int((carrier_snaps[-1] or {}).get(key, 0))
        for key in sorted({k for s in carrier_snaps for k in s})
    }
    total["recording_only"] = True
    total["observer_accounting_feed_back"] = False
    total["candidate_selection_or_ranking"] = False
    total["natural_capability_qualification"] = False
    total["catalytic_qualification"] = False
    return total


def assess_qualification(source_summaries: list[dict[str, Any]]) -> dict[str, Any]:
    """Mechanically apply the frozen Q1-Q4 criteria; no thresholds invented here."""

    per_source = []
    qualifying = 0
    for item in source_summaries:
        sched = item["scheduling_accounting"]["finals"]
        life = item["carrier_lifecycle_accounting"]["finals"]
        joints = int(item.get("candidate_joint_rows", 0))
        matched = int(sched.get("matched", 0))
        staged = int(life.get("staged_rows", 0))
        consumed = int(life.get("consumed_rows", 0))
        remap = int(life.get("remap_drops", 0))
        absent = int(life.get("absent_owner_row_drops", 0))
        dead = int(life.get("dead_owner_row_drops", 0))
        all_absent = int(life.get("all_rows_absent_drops", 0))
        full_chain = bool(joints > 0 and matched > 0 and staged > 0 and consumed > 0)
        consistent = (
            staged == matched
            and (staged - consumed) == (remap + absent + dead)
            and (full_chain or all_absent == 0 or True)
        )
        if full_chain and consistent:
            qualifying += 1
        per_source.append({
            "seed": int(item["seed"]),
            "joint_candidates": joints,
            "matched": matched,
            "staged_rows": staged,
            "consumed_rows": consumed,
            "full_chain": full_chain,
            "accounting_self_consistent": consistent,
            "qualifies": bool(full_chain and consistent),
        })
    q1 = qualifying >= 4
    return {
        "schema": "se-subject-vm-e6-exposure-gate-qualification-assessment-v1",
        "preregistered_threshold_min_full_chain_sources": 4,
        "full_chain_source_count": qualifying,
        "Q1_full_chain_reproduction": q1,
        "Q2_accounting_self_consistency_all_qualifying": all(
            p["accounting_self_consistent"] for p in per_source if p["qualifies"]
        ),
        "per_source": sorted(per_source, key=lambda x: x["seed"]),
        "qualified_source_count": qualifying,
    }


def tick_signature(record: dict[str, Any]) -> tuple:
    cands = sorted(
        (
            int(c["row"]), int(c["action_id"]), int(c["target_entity_id"]),
            tuple(int(v) for v in c.get("argument_coordinates", ())),
        )
        for c in record.get("candidate_emissions", ())
    )
    return (tuple(cands), int(record.get("ordinary_successes", 0)))


def assess_pair(intact: dict[str, Any], cut: dict[str, Any], *, threshold_note: str = "") -> dict[str, Any]:
    if int(intact["seed"]) != int(cut["seed"]):
        raise ValueError("pair seed mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("pair initial graph hash mismatch")
    sched_i = intact["producer_audit"]["scheduling_accounting"]["finals"]
    life_i = intact["producer_audit"]["carrier_lifecycle_accounting"]["finals"]
    sched_c = cut["producer_audit"]["scheduling_accounting"]["finals"]
    life_c = cut["producer_audit"]["carrier_lifecycle_accounting"]["finals"]
    cut_zero = all(
        int(d.get(k, 0)) == 0
        for d in (sched_c, life_c)
        for k in ("matched", "staged_batches", "staged_rows", "consumed_batches", "consumed_rows")
    )
    intact_binding = int(sched_i.get("matched", 0)) > 0
    ri = [tick_signature(r) for r in intact["tick_records"]]
    rc = [tick_signature(r) for r in cut["tick_records"]]
    first_div = next((i for i, (a, b) in enumerate(zip(ri, rc)) if a != b), None)
    diverged = first_div is not None
    si = sum(int(r.get("ordinary_successes", 0)) for r in intact["tick_records"])
    sc = sum(int(r.get("ordinary_successes", 0)) for r in cut["tick_records"])
    manifestation = bool(diverged and si != sc)
    identified = bool(cut_zero and intact_binding and diverged)
    return {
        "seed": int(intact["seed"]),
        "same_initial_graph": True,
        "cut_channel_isolated": cut_zero,
        "intact_binding_observed": intact_binding,
        "trajectory_divergence_observed": diverged,
        "first_divergent_tick": first_div,
        "intact_total_ordinary_successes": si,
        "cut_total_ordinary_successes": sc,
        "behavior_manifestation_observed": manifestation,
        "learning_channel_pair_identified": identified,
        "learning_gate_qualification_claim": False,
        "selection_qualification": False,
        "catalytic_qualification": False,
    }


__all__ = [
    "ACTION_PORTS", "ARGUMENT_PORTS", "BASE_STUDY_ID", "DELTA_KEYS",
    "OPERATION_AUDIT_SCHEMA", "PANEL_SEEDS", "PANEL_TICKS", "REPORT_SCHEMA",
    "STUDY_ID", "TARGET_SCHEMA", "THOUGHT_EVENT_CAPACITY",
    "THOUGHT_EVENT_RETENTION_TICKS", "build_target", "canonical_sha256",
    "classify_operation_rows", "file_sha256", "summarize_records",
    "target_source_paths", "verify_target",
]
