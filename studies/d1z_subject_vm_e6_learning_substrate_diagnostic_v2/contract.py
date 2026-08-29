"""Frozen contract for the repaired fresh E6 learning-substrate diagnostic."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-REPAIRED"
TARGET_SCHEMA = "se-subject-vm-e6-learning-substrate-diagnostic-target-v2"
REPORT_SCHEMA = "se-subject-vm-e6-learning-substrate-diagnostic-arm-report-v2"
PANEL_SCHEMA = "se-subject-vm-e6-learning-substrate-diagnostic-panel-v2"
MANIFEST_SCHEMA = "se-subject-vm-e6-learning-substrate-artifact-manifest-v2"
PANEL_SEEDS = tuple(range(95401, 95417))
FROZEN_PRIOR_SEEDS = tuple(range(94001, 94017)) + tuple(range(95301, 95317))
CONDITIONS = ("intact", "e6_binding_cut")
PANEL_TICKS = 1024
EARLY_WINDOW_TICKS = 64
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
RESULT_SUBDIR = "subject_vm_e6_learning_substrate_diagnostic_v2"
COUNTER_FIELDS = {
    "matched": ("e6_scheduling_accounting_snapshot", "matched"),
    "staged_rows": ("e6_lifecycle_accounting_snapshot", "staged_rows"),
    "consumed_rows": ("e6_lifecycle_accounting_snapshot", "consumed_rows"),
}
DROP_KEYS = (
    "remap_drops",
    "absent_owner_row_drops",
    "dead_owner_row_drops",
    "all_rows_absent_drops",
    "row_drift_drops",
    "ordinal_drift_drops",
)


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.289_Learning_substrate可观测前提source-first审查.md",
        "docs/迭代/v0.290_Learning_substrate解释判别fresh诊断预注册.md",
        "docs/迭代/v0.292_ThoughtEvent_ID单一事件身份owner修复.md",
        "docs/迭代/v0.293_Learning_substrate_repaired_fresh诊断预注册.md",
        "studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/README.md",
        "studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/contract.py",
        "studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/run_probe.py",
        "studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/study.json",
        "studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    if set(PANEL_SEEDS) & set(FROZEN_PRIOR_SEEDS):
        raise ValueError("fresh diagnostic seeds overlap a frozen prior diagnostic/qualification panel")
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_PROBE",
        "parent_experiment_id": "SUBJECT-NN-THOUGHT-EVENT-ID-COLLISION-REPAIR",
        "scientific_parent_experiment_id": "SUBJECT-NN-E6-LEARNING-SUBSTRATE-OBSERVABILITY-REVIEW",
        "engineering_prerequisite_experiment_id": "SUBJECT-NN-THOUGHT-EVENT-ID-COLLISION-REPAIR",
        "question": (
            "Do outcome-independent early exposure/lifecycle readiness predicates discriminate "
            "fresh substrate pairs that later show an E6-binding causal trajectory divergence?"
        ),
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "conditions": list(CONDITIONS),
            "ticks_per_arm": PANEL_TICKS,
            "early_window_ticks": EARLY_WINDOW_TICKS,
            "fresh_against_v0287": True,
            "fresh_against_v0290": True,
            "single_use_per_seed_pair": True,
            "no_pool_with_v0287": True,
            "no_pool_with_v0290": True,
        },
        "predicate_contract": {
            "A1_JOINT_OPPORTUNITY": "intact first-64 ticks contain >=1 candidate row with target and exactly one argument; all candidate-operation key reconciliations pass",
            "A2_BINDING_OPPORTUNITY": "intact first-64 matched cumulative counter has positive total consecutive-tick increment and no negative increment",
            "B1_STAGE_CONVERSION": "intact first-64 staged_rows cumulative counter has positive total consecutive-tick increment and no negative increment",
            "B2_CONSUMPTION_CONVERSION": "intact first-64 consumed_rows cumulative counter has positive total consecutive-tick increment and no negative increment; lifecycle drop composition is retained",
            "categories": [
                "NO_EARLY_EXPOSURE",
                "EARLY_EXPOSURE_NO_LIFECYCLE",
                "EARLY_LIFECYCLE_READY",
            ],
            "thresholds": "none; predicates are binary structural/readiness facts and the panel is diagnostic, not a gate retry",
        },
        "outcome_contract": {
            "pair_identity": "same seed, same initial graph, exact target/config/tick identities",
            "cut_isolation": "e6_binding_cut has zero matched/staged/consumed E6 counters while ordinary feedback remains enabled",
            "causal_divergence": "first full-window tick where candidate+ordinary-success signature differs between arms",
            "behavior_manifestation": "full-window total ordinary-success count differs after a causal divergence",
            "no_learning_gate_threshold": True,
            "v0287_threshold_reuse_forbidden": True,
            "v0290_partial_pooling_forbidden": True,
        },
        "interpretation_contract": {
            "no_divergence": "diagnostic inconclusive; no Learning negative and no sample rescue",
            "A_ready_necessary": "compatible only if every divergent pair is A-ready; discriminating support additionally requires at least one non-divergent non-A-ready pair",
            "B_ready_necessary": "compatible only if every divergent pair is B-ready; discriminating support additionally requires at least one A-ready non-divergent B-not-ready pair",
            "AB_ready_nondivergent": "counterexample to A/B sufficiency; does not imply value or selection",
            "any_result": "Learning remains separate from v0.287 qualification; Selection and catalytic screening remain HOLD",
        },
        "configuration_contract": {
            "intact_vs_cut_only_difference": "emission_credit_binding_enabled plus required lifecycle-schema fallback",
            "ordinary_feedback_enabled_both_arms": True,
            "emission_carrier_consumption_enabled_both_arms": True,
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
            "runtime_baseline_version": "0.261.0",
            "world_event_identity_owner": "single canonical ordinary policy intent_id; parameterized provenance remains in explicit sidecars",
            "shared_runtime_change": False,
        },
        "artifact_contract": {
            "result_root_resolver": "se-workspace path result",
            "relative_subdir": RESULT_SUBDIR,
            "pair_output": "seed_<seed>/<condition>/observation_report.json",
            "partial_pair_prefix": "_partial_seed_<seed>",
            "completed_pair_never_rerun": True,
            "partial_pair_fail_closed_no_resume": True,
            "assessment_requires_all_32_identity-valid_arm_reports": True,
            "manifest": "artifact_manifest.json with per-arm SHA-256 before panel outcome report",
            "panel": "panel_report.json with canonical SHA-256 and manifest SHA-256",
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(project / path)}
            for path in target_source_paths()
        ],
        "claim_boundary": (
            "Fresh repaired-baseline explanation-discriminating development diagnostic only. It is not a retry, "
            "extension or rescue of either the v0.287 Learning gate panel or the halted v0.290 diagnostic, "
            "and makes no Goal/value, Selection, fitness or catalytic claim."
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("diagnostic target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("diagnostic target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(v) for v in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("diagnostic seed panel mismatch")
    if tuple(panel.get("conditions", ())) != CONDITIONS:
        raise ValueError("diagnostic condition mismatch")
    if int(panel.get("ticks_per_arm", -1)) != PANEL_TICKS:
        raise ValueError("diagnostic tick horizon mismatch")
    if int(panel.get("early_window_ticks", -1)) != EARLY_WINDOW_TICKS:
        raise ValueError("diagnostic early window mismatch")
    for entry in payload.get("source_identity", ()):
        source = project / str(entry.get("path", ""))
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"diagnostic source identity mismatch: {entry.get('path')}")
    return {"target_sha256": canonical, "panel_seeds": list(PANEL_SEEDS)}


def _counter_delta_stats(records: list[dict[str, Any]], field: str, key: str, *, limit: int) -> dict[str, int]:
    values = [int(dict(r.get(field, {})).get(key, 0)) for r in records[:limit]]
    deltas = ([values[0]] if values else []) + [b - a for a, b in zip(values, values[1:])]
    return {
        "positive_total": sum(v for v in deltas if v > 0),
        "positive_ticks": sum(v > 0 for v in deltas),
        "negative_ticks": sum(v < 0 for v in deltas),
        "final": values[-1] if values else 0,
    }


def early_predicates(records: list[dict[str, Any]]) -> dict[str, Any]:
    if len(records) < EARLY_WINDOW_TICKS:
        raise ValueError("arm report is shorter than the frozen early window")
    window = records[:EARLY_WINDOW_TICKS]
    joint = 0
    reconciliation_failures = 0
    for record in window:
        audit = record.get("producer_audit", {})
        if not bool(audit.get("candidate_keys_reconciled", False)):
            reconciliation_failures += 1
        for candidate in record.get("candidate_emissions", ()):
            target = int(candidate.get("target_entity_id", 0)) != 0
            argc = sum(int(v) >= 0 for v in candidate.get("argument_coordinates", ()))
            if target and argc == 1:
                joint += 1
    matched = _counter_delta_stats(window, *COUNTER_FIELDS["matched"], limit=EARLY_WINDOW_TICKS)
    staged = _counter_delta_stats(window, *COUNTER_FIELDS["staged_rows"], limit=EARLY_WINDOW_TICKS)
    consumed = _counter_delta_stats(window, *COUNTER_FIELDS["consumed_rows"], limit=EARLY_WINDOW_TICKS)
    drops = {
        key: _counter_delta_stats(window, "e6_lifecycle_accounting_snapshot", key, limit=EARLY_WINDOW_TICKS)
        for key in DROP_KEYS
    }
    a1 = joint > 0 and reconciliation_failures == 0
    a2 = matched["positive_total"] > 0 and matched["negative_ticks"] == 0
    b1 = staged["positive_total"] > 0 and staged["negative_ticks"] == 0
    b2 = consumed["positive_total"] > 0 and consumed["negative_ticks"] == 0
    a_ready = bool(a1 and a2)
    b_ready = bool(b1 and b2)
    if not a_ready:
        category = "NO_EARLY_EXPOSURE"
    elif not b_ready:
        category = "EARLY_EXPOSURE_NO_LIFECYCLE"
    else:
        category = "EARLY_LIFECYCLE_READY"
    return {
        "window_ticks": EARLY_WINDOW_TICKS,
        "joint_exact_one_argument_rows": joint,
        "candidate_key_reconciliation_failures": reconciliation_failures,
        "matched": matched,
        "staged_rows": staged,
        "consumed_rows": consumed,
        "lifecycle_drops": drops,
        "A1_JOINT_OPPORTUNITY": a1,
        "A2_BINDING_OPPORTUNITY": a2,
        "B1_STAGE_CONVERSION": b1,
        "B2_CONSUMPTION_CONVERSION": b2,
        "A_READY": a_ready,
        "B_READY": b_ready,
        "substrate_category": category,
    }


def tick_signature(record: dict[str, Any]) -> tuple[Any, ...]:
    candidates = sorted(
        (
            int(c.get("row", -1)), int(c.get("action_id", -1)), int(c.get("target_entity_id", 0)),
            tuple(int(v) for v in c.get("argument_coordinates", ())),
        )
        for c in record.get("candidate_emissions", ())
    )
    return (tuple(candidates), int(record.get("ordinary_successes", 0)))


def _final_counter(report: dict[str, Any], field: str, key: str) -> int:
    records = report["tick_records"]
    return 0 if not records else int(dict(records[-1].get(field, {})).get(key, 0))


def validate_arm_report(report: dict[str, Any], *, seed: int, condition: str, target_sha256: str) -> None:
    if report.get("schema") != REPORT_SCHEMA or report.get("study_id") != STUDY_ID:
        raise ValueError("arm report schema/study mismatch")
    if int(report.get("seed", -1)) != int(seed):
        raise ValueError("arm report seed mismatch")
    if report.get("condition") != condition:
        raise ValueError("arm report condition mismatch")
    if report.get("target_sha256") != target_sha256:
        raise ValueError("arm report target mismatch")
    if int(report.get("parameters", {}).get("ticks", -1)) != PANEL_TICKS:
        raise ValueError("arm report tick parameter mismatch")
    if len(report.get("tick_records", ())) != PANEL_TICKS:
        raise ValueError("arm report raw tick count mismatch")
    cfg = report.get("configuration_contract", {})
    if bool(cfg.get("observer_accounting_feed_back", True)):
        raise ValueError("observer feedback must remain disabled")
    expected_binding = condition == "intact"
    if bool(cfg.get("emission_credit_binding_enabled")) != expected_binding:
        raise ValueError("arm binding configuration mismatch")
    if not bool(cfg.get("ordinary_feedback_enabled", False)):
        raise ValueError("ordinary feedback must remain enabled in both arms")


def assess_pair(intact: dict[str, Any], cut: dict[str, Any], *, target_sha256: str) -> dict[str, Any]:
    seed = int(intact.get("seed", -1))
    validate_arm_report(intact, seed=seed, condition="intact", target_sha256=target_sha256)
    validate_arm_report(cut, seed=seed, condition="e6_binding_cut", target_sha256=target_sha256)
    if int(cut.get("seed", -1)) != seed:
        raise ValueError("pair seed mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("pair initial graph hash mismatch")
    pred = early_predicates(intact["tick_records"])
    cut_zero = all(
        _final_counter(cut, field, key) == 0
        for field, key in (
            ("e6_scheduling_accounting_snapshot", "matched"),
            ("e6_lifecycle_accounting_snapshot", "staged_rows"),
            ("e6_lifecycle_accounting_snapshot", "consumed_rows"),
        )
    )
    if not cut_zero:
        raise ValueError("cut arm is not isolated")
    ri = [tick_signature(r) for r in intact["tick_records"]]
    rc = [tick_signature(r) for r in cut["tick_records"]]
    first_divergent_tick = next((i for i, (a, b) in enumerate(zip(ri, rc)) if a != b), None)
    divergent = first_divergent_tick is not None
    intact_success = sum(int(r.get("ordinary_successes", 0)) for r in intact["tick_records"])
    cut_success = sum(int(r.get("ordinary_successes", 0)) for r in cut["tick_records"])
    return {
        "seed": seed,
        "same_initial_graph": True,
        "cut_channel_isolated": True,
        "early_predicates": pred,
        "causal_divergence_observed": divergent,
        "first_divergent_tick": first_divergent_tick,
        "behavior_manifestation_observed": bool(divergent and intact_success != cut_success),
        "intact_total_ordinary_successes": intact_success,
        "cut_total_ordinary_successes": cut_success,
        "learning_gate_qualification_claim": False,
        "selection_qualification": False,
        "catalytic_qualification": False,
    }


def assess_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    if [int(p["seed"]) for p in sorted(pairs, key=lambda x: int(x["seed"]))] != list(PANEL_SEEDS):
        raise ValueError("panel must contain every frozen fresh seed exactly once")
    ordered = sorted(pairs, key=lambda x: int(x["seed"]))
    divergent = [p for p in ordered if p["causal_divergence_observed"]]
    nondivergent = [p for p in ordered if not p["causal_divergence_observed"]]
    a_necessary = bool(divergent) and all(p["early_predicates"]["A_READY"] for p in divergent)
    a_discriminates = a_necessary and any(not p["early_predicates"]["A_READY"] for p in nondivergent)
    b_necessary = bool(divergent) and all(p["early_predicates"]["B_READY"] for p in divergent)
    b_discriminates = b_necessary and any(
        p["early_predicates"]["A_READY"] and not p["early_predicates"]["B_READY"]
        for p in nondivergent
    )
    categories = {name: {"divergent": 0, "nondivergent": 0} for name in (
        "NO_EARLY_EXPOSURE", "EARLY_EXPOSURE_NO_LIFECYCLE", "EARLY_LIFECYCLE_READY"
    )}
    for pair in ordered:
        bucket = categories[pair["early_predicates"]["substrate_category"]]
        bucket["divergent" if pair["causal_divergence_observed"] else "nondivergent"] += 1
    ab_counterexamples = sum(
        p["early_predicates"]["A_READY"] and p["early_predicates"]["B_READY"] and not p["causal_divergence_observed"]
        for p in ordered
    )
    return {
        "pair_count": len(ordered),
        "causal_divergence_pair_count": len(divergent),
        "behavior_manifestation_pair_count": sum(bool(p["behavior_manifestation_observed"]) for p in ordered),
        "category_cross_tab": categories,
        "A_ready_necessary_compatible": a_necessary,
        "A_ready_discriminating_support": a_discriminates,
        "B_ready_necessary_compatible": b_necessary,
        "B_ready_discriminating_support": b_discriminates,
        "AB_ready_nondivergent_counterexample_count": ab_counterexamples,
        "no_causal_outcome_observed": len(divergent) == 0,
        "no_learning_gate_threshold_applied": True,
        "pairs": ordered,
    }
