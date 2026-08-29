"""Frozen contract for general ordinary lifetime Learning qualification v1."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION"
TARGET_SCHEMA = "se-subject-vm-general-lifetime-learning-qualification-target-v1"
PAIR_SCHEMA = "se-subject-vm-general-lifetime-learning-qualification-pair-v1"
REPORT_SCHEMA = "se-subject-vm-general-lifetime-learning-qualification-report-v1"
CONDITIONS = ("intact", "feedback_plasticity_write_cut")
COHORTS = {
    "A": tuple(range(95601, 95609)),
    "B": tuple(range(95609, 95617)),
}
PANEL_SEEDS = tuple(seed for name in ("A", "B") for seed in COHORTS[name])
PANEL_TICKS = 128
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
RESULT_SUBDIR = "subject_vm_general_lifetime_learning_qualification_v1"
HISTORICAL_E6_GATE = "FAIL_L1_4_OF_16_BELOW_FROZEN_8_OF_16_UNCHANGED"
IDENTIFIED_LABEL = "GENERAL_LIFETIME_LEARNING_IDENTIFIED"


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
        "docs/迭代/v0.302_Learning资格source-first重设计审查.md",
        "docs/迭代/v0.303_general_lifetime_Learning资格预注册.md",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/README.md",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/contract.py",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/run_probe.py",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/run_panel.py",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/independent_assessment.py",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/study.json",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/fresh_seed_audit.json",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads(
        (project / "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/fresh_seed_audit.json").read_text(
            encoding="utf-8"
        )
    )
    if audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions"):
        raise ValueError("fresh-seed audit is not clean")
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "QUALIFICATION",
        "parent_experiment_id": "SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-REDESIGN-REVIEW",
        "question": (
            "Can existing ordinary feedback-plasticity produce a strict first-write -> "
            "stable-owner persistent learned-state read -> same-owner ordinary canonical "
            "Action change, recurrent across two predeclared fresh cohorts?"
        ),
        "historical_boundary": {
            "v0287_e6_gate": HISTORICAL_E6_GATE,
            "not_an_e6_retry": True,
            "historical_rates_do_not_set_threshold": True,
            "no_old_seed_rerun_or_reassessment": True,
        },
        "panel": {
            "cohorts": {name: list(seeds) for name, seeds in COHORTS.items()},
            "seeds": list(PANEL_SEEDS),
            "ticks_per_arm": PANEL_TICKS,
            "conditions": list(CONDITIONS),
            "cohort_size_rationale": (
                "16 pair tasks fit one explicit max-workers=16 execution wave; two equal "
                "8-pair cohorts are frozen before execution for recurrence and are not "
                "derived from historical outcome rates"
            ),
            "identified_rate_use": "DESCRIPTIVE_ONLY",
        },
        "lifecycle_preflight": {
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "basis": "reused unchanged from the independently exercised v0.275 lineage contract",
        },
        "pair_contract": {
            "Q1": "same initial graph/world; lifecycle safe; write-cut cumulative updated targets and L1 stay zero; observer nonfeedback",
            "Q2": "first intact write is outcome-independent opportunity anchor; no-write/no-owner-reentry are censors",
            "Q3": "ordinary canonical intent + world-resolution signature identical through first-write record",
            "Q4": "a written stable owner has strict-later pre-step intact-vs-cut learned-state difference and ordinary read/re-entry",
            "Q5": "first post-write ordinary Action divergence is carried by a Q4 written stable owner whose learned-state difference already exists pre-step",
            "identified_label": IDENTIFIED_LABEL,
            "candidate_only_or_parameter_only_is_insufficient": True,
        },
        "panel_contract": {
            "each_cohort_requires_evaluable_pair": True,
            "each_cohort_requires_identified_pair": True,
            "success_label": "REPEATABLE_ACROSS_FRESH_COHORTS",
            "no_result_dependent_seed_rescue": True,
            "no_historical_rate_threshold": True,
        },
        "configuration_contract": {
            "existing_feedback_plasticity_only": True,
            "feedback_plasticity_write_cut_only": True,
            "e6_lifecycle_required": False,
            "canonical_ancestry_consumer_required": False,
            "pred_pc0_direct_supervision_required": False,
            "designer_reward_or_correct_action": False,
            "shared_runtime_change": False,
        },
        "execution_contract": {
            "pair_process_isolation": True,
            "max_workers_allowed": [0, 16],
            "max_workers_zero_semantics": "auto=min(16,cpu_count,pair_count)",
            "max_workers_sixteen_semantics": "explicit cap=min(16,pair_count)",
            "worker_count_scientific_identity": False,
            "single_use_result_root": True,
            "first_child_failure_terminates_active_children": True,
            "runner_scientific_assessment": False,
        },
        "artifact_contract": {
            "result_subdir": RESULT_SUBDIR,
            "result_root_policy": "project-external",
            "partial_prefix": "_partial_seed_",
            "final_pair_dir": "seed_<seed>",
            "arm_report": "observation_report.json",
            "panel_report": "panel_report.json",
        },
        "fresh_seed_audit": {
            "schema": audit.get("schema"),
            "candidate_seeds": audit.get("candidate_seeds"),
            "collisions": audit.get("collisions"),
            "all_candidate_seeds_unused": audit.get("all_candidate_seeds_unused"),
            "sources_scanned": audit.get("sources_scanned"),
            "seed_fields_scanned": audit.get("seed_fields_scanned"),
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(project / path)}
            for path in target_source_paths()
        ],
        "claim_boundary": (
            "General ordinary lifetime Learning qualification only. Historical E6 gate "
            "remains failed; Goal/value/fitness/Selection/catalytic claims are not authorized."
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("general lifetime target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("general lifetime target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(v) for v in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("general lifetime target seed panel mismatch")
    if {
        name: tuple(int(v) for v in panel.get("cohorts", {}).get(name, ()))
        for name in COHORTS
    } != COHORTS:
        raise ValueError("general lifetime target cohort mismatch")
    if int(panel.get("ticks_per_arm", -1)) != PANEL_TICKS:
        raise ValueError("general lifetime target tick mismatch")
    if tuple(panel.get("conditions", ())) != CONDITIONS:
        raise ValueError("general lifetime target condition mismatch")
    if payload.get("historical_boundary", {}).get("v0287_e6_gate") != HISTORICAL_E6_GATE:
        raise ValueError("historical E6 gate boundary drifted")
    if payload.get("panel_contract", {}).get("no_historical_rate_threshold") is not True:
        raise ValueError("historical-rate threshold prohibition is missing")
    if payload.get("configuration_contract", {}).get("shared_runtime_change") is not False:
        raise ValueError("general lifetime target unexpectedly changes shared runtime")
    if payload.get("execution_contract", {}).get("max_workers_allowed") != [0, 16]:
        raise ValueError("max-workers contract drifted")
    audit = payload.get("fresh_seed_audit", {})
    if audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions") != []:
        raise ValueError("fresh seed audit is not clean")
    for entry in payload.get("source_identity", ()):
        path = project / str(entry.get("path", ""))
        if not path.is_file() or file_sha256(path) != entry.get("sha256"):
            raise ValueError(f"general lifetime source identity mismatch: {entry.get('path')}")
    return {
        "target_sha256": canonical,
        "seeds": list(PANEL_SEEDS),
        "cohorts": {name: list(seeds) for name, seeds in COHORTS.items()},
        "ticks": PANEL_TICKS,
        "conditions": list(CONDITIONS),
    }


def _audit(record: dict[str, Any]) -> dict[str, Any]:
    audit = record.get("learning_qualification_audit")
    if not isinstance(audit, dict):
        raise ValueError("learning qualification record lacks audit")
    required = (
        "cumulative_updated_targets",
        "cumulative_applied_l1_delta",
        "pre_owner_states",
        "post_owner_states",
        "ordinary_world_signature",
        "ordinary_actions",
    )
    if any(key not in audit for key in required):
        raise ValueError("learning qualification audit is incomplete")
    return audit


def _owner_key(item: dict[str, Any]) -> str:
    return f"{int(item['owner_entity_id'])}:{int(item['owner_subject_id'])}"


def _owner_map(record: dict[str, Any], field: str) -> dict[str, dict[str, Any]]:
    values = _audit(record).get(field, ())
    result: dict[str, dict[str, Any]] = {}
    for item in values:
        key = _owner_key(item)
        if key in result:
            raise ValueError(f"duplicate owner state in {field}: {key}")
        result[key] = item
    return result


def _action_map(record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in _audit(record).get("ordinary_actions", ()):
        key = _owner_key(item)
        if key in result:
            raise ValueError(f"duplicate ordinary action owner: {key}")
        result[key] = item
    return result


def _first_write_record(records: list[dict[str, Any]]) -> int | None:
    prior_targets = 0
    prior_l1 = 0.0
    for index, record in enumerate(records):
        audit = _audit(record)
        targets = int(audit["cumulative_updated_targets"])
        l1 = float(audit["cumulative_applied_l1_delta"])
        if targets < prior_targets or l1 < prior_l1:
            raise ValueError("cumulative learning accounting regressed")
        if targets > prior_targets or l1 > prior_l1:
            return index
        prior_targets, prior_l1 = targets, l1
    return None


def _written_owners(record: dict[str, Any]) -> tuple[str, ...]:
    before = _owner_map(record, "pre_owner_states")
    after = _owner_map(record, "post_owner_states")
    changed: list[str] = []
    for key, post in after.items():
        pre = before.get(key)
        if pre is None:
            if float(post["learned_l1"]) > 0.0:
                changed.append(key)
            continue
        if str(pre["learned_state_sha256"]) != str(post["learned_state_sha256"]):
            changed.append(key)
    return tuple(sorted(changed))


def _arm_integrity(report: dict[str, Any], *, condition: str) -> None:
    if report.get("condition") != condition:
        raise ValueError("arm condition mismatch")
    if int(report.get("ticks_recorded", -1)) != PANEL_TICKS:
        raise ValueError("arm tick coverage mismatch")
    if not bool(report.get("lifecycle_safe_execution", False)):
        raise ValueError("arm lifecycle preflight missing")
    if int(report.get("thought_event_capacity_per_subject", -1)) != THOUGHT_EVENT_CAPACITY:
        raise ValueError("arm capacity mismatch")
    if int(report.get("thought_event_retention_ticks", -1)) != THOUGHT_EVENT_RETENTION_TICKS:
        raise ValueError("arm retention mismatch")
    records = list(report.get("tick_records", ()))
    if len(records) != PANEL_TICKS:
        raise ValueError("arm record count mismatch")
    for record in records:
        _audit(record)


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    """Raw-only Q1-Q5 assessment with opportunity censoring."""
    seed = int(intact.get("seed", -1))
    if seed != int(cut.get("seed", -2)) or seed not in PANEL_SEEDS:
        raise ValueError("pair seed mismatch")
    _arm_integrity(intact, condition="intact")
    _arm_integrity(cut, condition="feedback_plasticity_write_cut")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "INVALID_INITIAL_GRAPH_MISMATCH",
            "valid": False,
            "q2_evaluable": False,
            "identified": False,
        }
    ir = list(intact["tick_records"])
    cr = list(cut["tick_records"])
    cut_zero = all(
        int(_audit(r)["cumulative_updated_targets"]) == 0
        and float(_audit(r)["cumulative_applied_l1_delta"]) == 0.0
        for r in cr
    )
    if not cut_zero:
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "INVALID_CUT_WRITE_ESCAPE",
            "valid": False,
            "q2_evaluable": False,
            "identified": False,
        }
    w = _first_write_record(ir)
    if w is None:
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "NOT_EVALUABLE_NO_WRITE_OPPORTUNITY",
            "valid": True,
            "q2_evaluable": False,
            "identified": False,
            "first_intact_write_record": None,
            "written_owner_keys": [],
        }
    # Q3: exact ordinary intent/world-resolution signature through and including w.
    for index in range(w + 1):
        if _audit(ir[index])["ordinary_world_signature"] != _audit(cr[index])["ordinary_world_signature"]:
            return {
                "schema": PAIR_SCHEMA,
                "seed": seed,
                "status": "INVALID_PREWRITE_DIVERGENCE",
                "valid": False,
                "q2_evaluable": False,
                "identified": False,
                "first_intact_write_record": w,
            }
    written = _written_owners(ir[w])
    if not written:
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "NOT_EVALUABLE_NO_OWNER_REENTRY",
            "valid": True,
            "q2_evaluable": False,
            "identified": False,
            "first_intact_write_record": w,
            "written_owner_keys": [],
        }

    reentry_records_by_owner: dict[str, list[int]] = {key: [] for key in written}
    q4_records_by_owner: dict[str, list[int]] = {key: [] for key in written}
    for index in range(w + 1, PANEL_TICKS):
        ipre = _owner_map(ir[index], "pre_owner_states")
        cpre = _owner_map(cr[index], "pre_owner_states")
        iactions = _action_map(ir[index])
        cactions = _action_map(cr[index])
        for key in written:
            if key not in ipre or key not in cpre or key not in iactions or key not in cactions:
                continue
            reentry_records_by_owner[key].append(index)
            if str(ipre[key]["learned_state_sha256"]) == str(cpre[key]["learned_state_sha256"]):
                continue
            q4_records_by_owner[key].append(index)
    reentry_owners = tuple(sorted(key for key, vals in reentry_records_by_owner.items() if vals))
    if not reentry_owners:
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "NOT_EVALUABLE_NO_OWNER_REENTRY",
            "valid": True,
            "q2_evaluable": False,
            "identified": False,
            "first_intact_write_record": w,
            "written_owner_keys": list(written),
        }
    q4_owners = tuple(sorted(key for key, vals in q4_records_by_owner.items() if vals))
    if not q4_owners:
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "NOT_IDENTIFIED_NO_PERSISTENT_READ_MEDIATION",
            "valid": True,
            "q2_evaluable": True,
            "identified": False,
            "first_intact_write_record": w,
            "written_owner_keys": list(written),
            "reentry_owner_keys": list(reentry_owners),
        }

    # Q5: the first post-write ordinary Action divergence across the pair must be a
    # Q4 written owner and the learned-state difference must already exist pre-step.
    first_action_divergence: int | None = None
    divergence_keys: list[str] = []
    for index in range(w + 1, PANEL_TICKS):
        ia = _action_map(ir[index])
        ca = _action_map(cr[index])
        keys = sorted(set(ia) | set(ca))
        changed = [
            key
            for key in keys
            if key not in ia
            or key not in ca
            or int(ia[key]["action"]) != int(ca[key]["action"])
        ]
        if changed:
            first_action_divergence = index
            divergence_keys = changed
            break
    if first_action_divergence is None:
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "NOT_IDENTIFIED_NO_SAME_OWNER_ACTION_MANIFESTATION",
            "valid": True,
            "q2_evaluable": True,
            "identified": False,
            "first_intact_write_record": w,
            "written_owner_keys": list(written),
            "q4_owner_keys": list(q4_owners),
            "first_action_divergence_record": None,
        }
    d = first_action_divergence
    eligible = [
        key
        for key in divergence_keys
        if key in q4_owners and d in q4_records_by_owner[key]
    ]
    if not eligible:
        return {
            "schema": PAIR_SCHEMA,
            "seed": seed,
            "status": "NOT_IDENTIFIED_FIRST_ACTION_DIVERGENCE_NOT_WRITTEN_OWNER",
            "valid": True,
            "q2_evaluable": True,
            "identified": False,
            "first_intact_write_record": w,
            "written_owner_keys": list(written),
            "q4_owner_keys": list(q4_owners),
            "first_action_divergence_record": d,
            "first_action_divergence_owner_keys": divergence_keys,
        }
    return {
        "schema": PAIR_SCHEMA,
        "seed": seed,
        "status": IDENTIFIED_LABEL,
        "valid": True,
        "q2_evaluable": True,
        "identified": True,
        "first_intact_write_record": w,
        "written_owner_keys": list(written),
        "q4_owner_keys": list(q4_owners),
        "first_action_divergence_record": d,
        "identified_owner_keys": sorted(eligible),
        "cut_zero_writes": True,
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(pairs, key=lambda item: int(item["seed"]))
    if tuple(int(item["seed"]) for item in ordered) != PANEL_SEEDS:
        raise ValueError("panel seed coverage mismatch")
    by_seed = {int(item["seed"]): item for item in ordered}
    invalid = [item for item in ordered if not bool(item.get("valid", False))]
    cohorts: dict[str, dict[str, Any]] = {}
    for name, seeds in COHORTS.items():
        items = [by_seed[seed] for seed in seeds]
        evaluable = sum(bool(item.get("q2_evaluable", False)) for item in items)
        identified = sum(bool(item.get("identified", False)) for item in items)
        cohorts[name] = {
            "seeds": list(seeds),
            "evaluable_pair_count": evaluable,
            "identified_pair_count": identified,
            "identified_over_evaluable": None if evaluable == 0 else identified / evaluable,
            "opportunity_status": "EVALUABLE" if evaluable else "INCONCLUSIVE_OPPORTUNITY",
            "recurrence_supported": bool(evaluable > 0 and identified > 0),
        }
    repeatable = bool(not invalid and all(c["recurrence_supported"] for c in cohorts.values()))
    if invalid:
        status = "INVALID_PANEL"
    elif any(c["evaluable_pair_count"] == 0 for c in cohorts.values()):
        status = "INCONCLUSIVE_OPPORTUNITY"
    elif repeatable:
        status = "REPEATABLE_ACROSS_FRESH_COHORTS"
    else:
        status = "QUALIFICATION_NOT_MET"
    return {
        "schema": REPORT_SCHEMA,
        "study_id": STUDY_ID,
        "status": status,
        "repeatable_across_fresh_cohorts": repeatable,
        "cohorts": cohorts,
        "evaluable_pair_count": sum(bool(item.get("q2_evaluable", False)) for item in ordered),
        "identified_pair_count": sum(bool(item.get("identified", False)) for item in ordered),
        "invalid_pair_count": len(invalid),
        "pairs": ordered,
        "historical_e6_gate_status": HISTORICAL_E6_GATE,
        "historical_rate_threshold_applied": False,
        "selection_or_catalytic_qualification": False,
    }


__all__ = [
    "COHORTS", "CONDITIONS", "HISTORICAL_E6_GATE", "IDENTIFIED_LABEL",
    "PANEL_SEEDS", "PANEL_TICKS", "RESULT_SUBDIR", "STUDY_ID",
    "THOUGHT_EVENT_CAPACITY", "THOUGHT_EVENT_RETENTION_TICKS",
    "assemble_panel", "assess_pair", "build_target", "canonical_sha256",
    "file_sha256", "target_source_paths", "verify_target",
]
