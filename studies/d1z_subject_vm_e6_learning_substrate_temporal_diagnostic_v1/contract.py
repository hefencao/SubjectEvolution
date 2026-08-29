"""Frozen contract for the fresh temporal E6 learning-substrate diagnostic."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-DIAGNOSTIC"
TARGET_SCHEMA = "se-subject-vm-e6-learning-substrate-temporal-diagnostic-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-learning-substrate-temporal-diagnostic-arm-report-v1"
PANEL_SCHEMA = "se-subject-vm-e6-learning-substrate-temporal-diagnostic-panel-v1"
MANIFEST_SCHEMA = "se-subject-vm-e6-learning-substrate-temporal-artifact-manifest-v1"
PANEL_SEEDS = tuple(range(95501, 95517))
FROZEN_PRIOR_SEEDS = (
    tuple(range(94001, 94017))
    + tuple(range(95301, 95317))
    + tuple(range(95401, 95417))
)
CONDITIONS = ("intact", "e6_binding_cut")
PANEL_TICKS = 1024
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
RESULT_SUBDIR = "subject_vm_e6_learning_substrate_temporal_diagnostic_v1"
COUNTER_FIELDS = {
    "matched": ("e6_scheduling_accounting_snapshot", "matched"),
    "staged_rows": ("e6_lifecycle_accounting_snapshot", "staged_rows"),
    "consumed_rows": ("e6_lifecycle_accounting_snapshot", "consumed_rows"),
}
DROP_KEYS = (
    "remap_drops", "absent_owner_row_drops", "dead_owner_row_drops",
    "all_rows_absent_drops", "row_drift_drops", "ordinal_drift_drops",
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
        "docs/迭代/v0.292_ThoughtEvent_ID单一事件身份owner修复.md",
        "docs/迭代/v0.294_Learning_substrate_repaired_fresh诊断结果与时序边界.md",
        "docs/迭代/v0.295_Learning_substrate时序prefix可观测性source-first审查.md",
        "docs/迭代/v0.296_Learning_substrate_temporal_prefix_fresh诊断预注册.md",
        "studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/README.md",
        "studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/contract.py",
        "studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/run_probe.py",
        "studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/run_panel.py",
        "studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/study.json",
        "studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    if set(PANEL_SEEDS) & set(FROZEN_PRIOR_SEEDS):
        raise ValueError("fresh temporal diagnostic seeds overlap frozen prior panels")
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_PROBE",
        "parent_experiment_id": "SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-OBSERVABILITY-REVIEW",
        "scientific_parent_experiment_id": "SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-OBSERVABILITY-REVIEW",
        "engineering_prerequisite_experiment_id": "SUBJECT-NN-THOUGHT-EVENT-ID-COLLISION-REPAIR",
        "question": (
            "For fresh intact/cut pairs that causally diverge, are unchanged exposure/lifecycle "
            "readiness predicates already true on the strict intact historical prefix before the first divergent record?"
        ),
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "conditions": list(CONDITIONS),
            "ticks_per_arm": PANEL_TICKS,
            "fresh_against_v0287_v0290_v0294": True,
            "single_use_per_seed_pair": True,
            "no_pool_with_prior_panels": True,
            "fixed_numeric_early_window": None,
            "fixed_numeric_divergence_lookback": None,
        },
        "temporal_predicate_contract": {
            "canonical_temporal_index": "zero-based tick_records record_index",
            "first_divergence": "first record index where intact/cut candidate+ordinary-success tick_signature differs",
            "strict_prefix": "if first divergence index is d, evaluate intact records[:d] and exclude record d",
            "A1_JOINT_OPPORTUNITY": "strict prefix contains >=1 candidate row with nonzero target and exactly one argument coordinate; every prefix candidate-operation reconciliation passes",
            "A2_BINDING_OPPORTUNITY": "strict-prefix matched cumulative counter has positive total consecutive-record increment and no negative increment",
            "B1_STAGE_CONVERSION": "strict-prefix staged_rows cumulative counter has positive total consecutive-record increment and no negative increment",
            "B2_CONSUMPTION_CONVERSION": "strict-prefix consumed_rows cumulative counter has positive total consecutive-record increment and no negative increment; drop composition retained",
            "A_READY": "A1 and A2 on the complete strict prefix",
            "B_READY": "B1 and B2 on the complete strict prefix",
            "first_ready_indices": "audit sidecars only; never replace the complete prefix state",
            "nondivergent_pairs": "censored; no sufficiency/discriminating-support claim from full-horizon readiness",
            "thresholds": "none",
        },
        "outcome_contract": {
            "pair_identity": "same seed, same initial graph, exact target/config/tick identities",
            "cut_isolation": "e6_binding_cut has zero matched/staged/consumed E6 counters while ordinary feedback remains enabled",
            "causal_divergence": "first full-horizon record index where tick signatures differ",
            "behavior_manifestation": "full-horizon total ordinary-success count differs after a causal divergence",
            "no_learning_gate_threshold": True,
            "prior_threshold_reuse_forbidden": True,
        },
        "interpretation_contract": {
            "A_predivergence_necessary": "compatible iff at least one divergent pair exists and every divergent pair is A-ready on records[:d]",
            "B_predivergence_necessary": "compatible iff at least one divergent pair exists and every divergent pair is B-ready on records[:d]",
            "missing_precondition": "reject only that temporal-necessity explanation; not a Learning negative",
            "no_divergence": "diagnostic inconclusive; no sample rescue or seed extension",
            "nondivergent": "censored for necessity; no sufficiency/discriminating-support claim",
            "mechanism_followup": "use result to choose general neural mechanism/owner/identifiability review; never add experiment-specific narrow capability",
            "any_result": "Learning remains separate from v0.287 qualification; Goal/value untested; Selection/catalytic HOLD",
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
            "experiment_specific_neural_special_cases_forbidden": True,
        },
        "execution_contract": {
            "runner": "run_panel.py launches one isolated run_probe.py subprocess per seed",
            "max_workers_allowed": [0, 16],
            "max_workers_zero_semantics": "auto=min(16, os.cpu_count() or 1, panel_seed_count), at least 1",
            "selected_worker_count_is_execution_metadata_only": True,
            "first_child_failure": "terminate active children; preserve all partial artifacts; target is fail-closed",
            "successful_runner_exit": "16 final pairs, zero partial pairs and 32 arm reports; assessment is still a separate command",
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
            {"path": path, "sha256": file_sha256(project / path)} for path in target_source_paths()
        ],
        "claim_boundary": (
            "Fresh temporal precursor development diagnostic only. It diagnoses general neural substrate/owner "
            "readiness and may guide later general mechanism changes; it cannot authorize task-specific neural "
            "special cases, a Learning gate retry, Goal/value, Selection, fitness or catalytic claims."
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("temporal diagnostic target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("temporal diagnostic target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(v) for v in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("temporal diagnostic seed panel mismatch")
    if tuple(panel.get("conditions", ())) != CONDITIONS:
        raise ValueError("temporal diagnostic conditions mismatch")
    if int(panel.get("ticks_per_arm", -1)) != PANEL_TICKS:
        raise ValueError("temporal diagnostic horizon mismatch")
    if panel.get("fixed_numeric_early_window") is not None or panel.get("fixed_numeric_divergence_lookback") is not None:
        raise ValueError("temporal diagnostic must not freeze a fitted numeric window/lookback")
    for entry in payload.get("source_identity", ()):
        source = project / str(entry.get("path", ""))
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"temporal diagnostic source identity mismatch: {entry.get('path')}")
    return {"target_sha256": canonical, "panel_seeds": list(PANEL_SEEDS)}


def _counter_delta_stats(records: list[dict[str, Any]], field: str, key: str) -> dict[str, int]:
    values = [int(dict(r.get(field, {})).get(key, 0)) for r in records]
    deltas = ([values[0]] if values else []) + [b - a for a, b in zip(values, values[1:])]
    return {
        "positive_total": sum(v for v in deltas if v > 0),
        "positive_ticks": sum(v > 0 for v in deltas),
        "negative_ticks": sum(v < 0 for v in deltas),
        "final": values[-1] if values else 0,
    }


def prefix_predicates(records: list[dict[str, Any]], *, prefix_len: int) -> dict[str, Any]:
    if prefix_len < 0 or prefix_len > len(records):
        raise ValueError("prefix_len outside available records")
    prefix = records[:prefix_len]
    joint = 0
    reconciliation_failures = 0
    for record in prefix:
        audit = record.get("producer_audit", {})
        if not bool(audit.get("candidate_keys_reconciled", False)):
            reconciliation_failures += 1
        for candidate in record.get("candidate_emissions", ()):
            target = int(candidate.get("target_entity_id", 0)) != 0
            argc = sum(int(v) >= 0 for v in candidate.get("argument_coordinates", ()))
            if target and argc == 1:
                joint += 1
    matched = _counter_delta_stats(prefix, *COUNTER_FIELDS["matched"])
    staged = _counter_delta_stats(prefix, *COUNTER_FIELDS["staged_rows"])
    consumed = _counter_delta_stats(prefix, *COUNTER_FIELDS["consumed_rows"])
    drops = {
        key: _counter_delta_stats(prefix, "e6_lifecycle_accounting_snapshot", key)
        for key in DROP_KEYS
    }
    a1 = joint > 0 and reconciliation_failures == 0
    a2 = matched["positive_total"] > 0 and matched["negative_ticks"] == 0
    b1 = staged["positive_total"] > 0 and staged["negative_ticks"] == 0
    b2 = consumed["positive_total"] > 0 and consumed["negative_ticks"] == 0
    return {
        "prefix_len": prefix_len,
        "last_included_record_index": prefix_len - 1 if prefix_len else None,
        "joint_exact_one_argument_rows": joint,
        "candidate_key_reconciliation_failures": reconciliation_failures,
        "matched": matched, "staged_rows": staged, "consumed_rows": consumed,
        "lifecycle_drops": drops,
        "A1_JOINT_OPPORTUNITY": a1, "A2_BINDING_OPPORTUNITY": a2,
        "B1_STAGE_CONVERSION": b1, "B2_CONSUMPTION_CONVERSION": b2,
        "A_READY": bool(a1 and a2), "B_READY": bool(b1 and b2),
    }


def first_ready_indices(records: list[dict[str, Any]]) -> dict[str, int | None]:
    first_a = first_b = None
    for prefix_len in range(1, len(records) + 1):
        state = prefix_predicates(records, prefix_len=prefix_len)
        idx = prefix_len - 1
        if first_a is None and state["A_READY"]:
            first_a = idx
        if first_b is None and state["B_READY"]:
            first_b = idx
        if first_a is not None and first_b is not None:
            break
    return {"first_A_ready_index": first_a, "first_B_ready_index": first_b}


def tick_signature(record: dict[str, Any]) -> tuple[Any, ...]:
    candidates = sorted(
        (int(c.get("row", -1)), int(c.get("action_id", -1)), int(c.get("target_entity_id", 0)),
         tuple(int(v) for v in c.get("argument_coordinates", ())))
        for c in record.get("candidate_emissions", ())
    )
    return (tuple(candidates), int(record.get("ordinary_successes", 0)))


def _final_counter(report: dict[str, Any], field: str, key: str) -> int:
    records = report["tick_records"]
    return 0 if not records else int(dict(records[-1].get(field, {})).get(key, 0))


def validate_arm_report(report: dict[str, Any], *, seed: int, condition: str, target_sha256: str) -> None:
    if report.get("schema") != REPORT_SCHEMA or report.get("study_id") != STUDY_ID:
        raise ValueError("arm report schema/study mismatch")
    if int(report.get("seed", -1)) != int(seed) or report.get("condition") != condition:
        raise ValueError("arm report seed/condition mismatch")
    if report.get("target_sha256") != target_sha256:
        raise ValueError("arm report target mismatch")
    if int(report.get("parameters", {}).get("ticks", -1)) != PANEL_TICKS or len(report.get("tick_records", ())) != PANEL_TICKS:
        raise ValueError("arm report horizon/raw completeness mismatch")
    cfg = report.get("configuration_contract", {})
    if bool(cfg.get("observer_accounting_feed_back", True)):
        raise ValueError("observer feedback must remain disabled")
    if bool(cfg.get("emission_credit_binding_enabled")) != (condition == "intact"):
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
    intact_records = intact["tick_records"]
    cut_records = cut["tick_records"]
    first_divergent_index = next(
        (i for i, (a, b) in enumerate(zip(map(tick_signature, intact_records), map(tick_signature, cut_records))) if a != b),
        None,
    )
    divergent = first_divergent_index is not None
    pre = None if first_divergent_index is None else prefix_predicates(intact_records, prefix_len=first_divergent_index)
    audit = first_ready_indices(intact_records)
    intact_success = sum(int(r.get("ordinary_successes", 0)) for r in intact_records)
    cut_success = sum(int(r.get("ordinary_successes", 0)) for r in cut_records)
    if pre is None:
        category = "CENSORED_NO_DIVERGENCE"
    elif pre["B_READY"]:
        category = "PRE_DIVERGENCE_LIFECYCLE_READY"
    elif pre["A_READY"]:
        category = "PRE_DIVERGENCE_EXPOSURE_NO_LIFECYCLE"
    else:
        category = "NO_PRE_DIVERGENCE_EXPOSURE"
    return {
        "seed": seed,
        "same_initial_graph": True,
        "cut_channel_isolated": True,
        "causal_divergence_observed": divergent,
        "first_divergent_record_index": first_divergent_index,
        "pre_divergence_predicates": pre,
        "temporal_category": category,
        "readiness_audit": audit,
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
    a_necessary = bool(divergent) and all(bool(p["pre_divergence_predicates"]["A_READY"]) for p in divergent)
    b_necessary = bool(divergent) and all(bool(p["pre_divergence_predicates"]["B_READY"]) for p in divergent)
    categories = {
        name: sum(p["temporal_category"] == name for p in ordered)
        for name in (
            "NO_PRE_DIVERGENCE_EXPOSURE", "PRE_DIVERGENCE_EXPOSURE_NO_LIFECYCLE",
            "PRE_DIVERGENCE_LIFECYCLE_READY", "CENSORED_NO_DIVERGENCE",
        )
    }
    return {
        "pair_count": len(ordered),
        "causal_divergence_pair_count": len(divergent),
        "nondivergent_censored_pair_count": len(ordered) - len(divergent),
        "behavior_manifestation_pair_count": sum(bool(p["behavior_manifestation_observed"]) for p in ordered),
        "temporal_category_counts": categories,
        "A_predivergence_necessary_compatible": a_necessary,
        "B_predivergence_necessary_compatible": b_necessary,
        "divergent_without_A_precondition_seeds": [p["seed"] for p in divergent if not p["pre_divergence_predicates"]["A_READY"]],
        "divergent_without_B_precondition_seeds": [p["seed"] for p in divergent if not p["pre_divergence_predicates"]["B_READY"]],
        "no_causal_outcome_observed": len(divergent) == 0,
        "nondivergent_sufficiency_claim": False,
        "no_learning_gate_threshold_applied": True,
        "pairs": ordered,
    }
