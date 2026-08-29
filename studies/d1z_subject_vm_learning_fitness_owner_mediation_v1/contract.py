"""Frozen contract for fresh stable-owner Learning→fitness mediation qualification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-LEARNING-TO-FITNESS-OWNER-MEDIATION-QUALIFICATION"
TARGET_SCHEMA = "se-subject-vm-learning-fitness-owner-mediation-target-v1"
ARM_SCHEMA = "se-subject-vm-learning-fitness-owner-mediation-arm-v1"
PAIR_SCHEMA = "se-subject-vm-learning-fitness-owner-mediation-pair-v1"
PANEL_SCHEMA = "se-subject-vm-learning-fitness-owner-mediation-panel-v1"
CONDITIONS = ("intact", "feedback_plasticity_write_cut")
COHORTS = {"A": tuple(range(97801, 97809)), "B": tuple(range(97809, 97817))}
PANEL_SEEDS = tuple(seed for cohort in ("A", "B") for seed in COHORTS[cohort])
PANEL_TICKS = 256
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
RESULT_SUBDIR = "subject_vm_learning_fitness_owner_mediation_v1"
IDENTIFIED_LABEL = "STABLE_OWNER_LEARNING_TO_FITNESS_MEDIATION_IDENTIFIED"
SUCCESS_LABEL = "REPEATABLE_STABLE_OWNER_LEARNING_TO_FITNESS_MEDIATION"
EPS = 1e-12


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_learning_fitness_owner_mediation_v1"
    return (
        "docs/迭代/v0.314_Learning_to_fitness_owner_mediation_source-first审查.md",
        "docs/迭代/v0.315_Learning_to_fitness_stable_owner资格预注册.md",
        f"{base}/README.md",
        f"{base}/LOCAL_RUN_COMMANDS.md",
        f"{base}/contract.py",
        f"{base}/run_probe.py",
        f"{base}/run_panel.py",
        f"{base}/independent_assessment.py",
        f"{base}/study.json",
        f"{base}/fresh_seed_audit.json",
        f"{base}/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "configs/mvp_small.json",
        "src/se/cfg.py",
        "src/se/policy.py",
        "src/se/execution.py",
        "src/se/runtime/reproduction.py",
        "src/se/runtime/state.py",
        "src/se/runtime/sim.py",
        "src/se/runtime/harvest_commit.py",
        "src/se/runtime/subject_vm_activation.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/storage.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads((project / "studies/d1z_subject_vm_learning_fitness_owner_mediation_v1/fresh_seed_audit.json").read_text())
    if audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions"):
        raise ValueError("fresh-seed audit is not clean")
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "QUALIFICATION",
        "parent_experiment_id": "SUBJECT-NN-SELECTION-LEARNING-FITNESS-MEDIATION-REVIEW",
        "question": "Can existing ordinary lifetime Learning causally reach same-stable-owner accepted reproductive contribution through an auditable M0-M4 prefix-causal path, recurrent across two fresh cohorts?",
        "panel": {
            "cohorts": {name: list(values) for name, values in COHORTS.items()},
            "seeds": list(PANEL_SEEDS),
            "conditions": list(CONDITIONS),
            "ticks_per_arm": PANEL_TICKS,
            "initial_entities": INITIAL_ENTITIES,
            "max_entities": MAX_ENTITIES,
            "planned_arm_runs": len(PANEL_SEEDS) * len(CONDITIONS),
            "budget_basis": "16 fresh pair tasks fit explicit max-workers=16 scheduling; two equal 8-pair cohorts are frozen for recurrence; 256 ticks reuses established cross-generation horizon; none derives from v0.313 outcomes",
        },
        "lifecycle_preflight": {
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "basis": "reuse established lifecycle-safe 64/48 contract",
        },
        "configuration_contract": {
            "existing_feedback_plasticity_only": True,
            "feedback_plasticity_write_cut_only": True,
            "e6_binding_or_consumption_required": False,
            "designer_reward_or_correct_action": False,
            "shared_runtime_change": False,
        },
        "owner_contract": {
            "key": "stable entity_id + subject_id",
            "M0": "first intact write; paired canonical Action/world signatures identical through write record inclusive; cut zero",
            "M1": "strict-later same owner present both arms with learned-state difference",
            "M2": "first post-write canonical Action/world-resolution divergence carried by M1 owner; policy-selected Action equals final intent; any ordinary Action allowed",
            "M3": "same owner reproduction-specific trajectory diverges in eligibility, eligible probability, REPRODUCE final intent/resolution, or accepted-birth state; body state fully recorded",
            "M4": "same owner accepted-parent state differs via exact last_birth_allocation; owner remains aligned through witness",
            "owner_loss_before_M4": "no mediation claim; never removes a primary Selection block in later integrated studies",
            "different_owner_stitching_forbidden": True,
        },
        "observer_contract": {
            "per_tick_pre_owner": ["entity_id", "subject_id", "lineage_id", "generation", "learned_state_sha256", "learned_l1", "energy", "fertility", "reproduction_requirement"],
            "policy": ["energy_feature", "fertility_feature", "reproduction_eligible", "reproduction_probability", "policy_selected_action"],
            "canonical": ["intent_id", "final_action", "controller_kind", "resolution_success", "failure_reason", "resource_delta", "internal_resource_delta", "energy_cost"],
            "post_owner": ["learned_state_sha256", "learned_l1", "energy", "fertility"],
            "fitness": ["accepted_parent_entity_id", "accepted_parent_subject_id"],
            "observer_feedback_to_subject": False,
        },
        "panel_contract": {
            "no_write_or_no_owner_reentry": "CENSOR_OPPORTUNITY_NOT_NEGATIVE",
            "evaluable_without_complete_bridge": "NOT_IDENTIFIED",
            "invalid_first_divergence_owner_mismatch": "FAIL_CLOSED",
            "each_cohort_requires_evaluable_pair": True,
            "each_cohort_requires_identified_pair": True,
            "success_label": SUCCESS_LABEL,
            "identified_rate": "DESCRIPTIVE_ONLY",
            "no_historical_rate_or_magnitude_threshold": True,
        },
        "execution_contract": {
            "pair_process_isolation": True,
            "max_workers_allowed": [0, 16],
            "max_workers_zero_semantics": "auto=min(16,cpu_count,pair_count)",
            "worker_count_scientific_identity": False,
            "single_use_result_root": True,
            "first_child_failure_terminates_active_children": True,
            "partial_resume_or_rerun": False,
            "runner_scientific_assessment": False,
            "independent_raw_only_assessment": True,
            "result_subdir": RESULT_SUBDIR,
        },
        "historical_boundary": {
            "v0313": "frozen 64-arm 2x2 result with recurrent DeltaL_H 0/24; no raw reassessment or threshold fitting",
            "selection": "HOLD",
            "catalytic": "HOLD",
        },
        "fresh_seed_audit": audit,
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
        "claim_boundary": "Learning-to-fitness owner mediation component only. Passing does not by itself qualify Selection or catalytic screening.",
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text())
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("target canonical identity mismatch")
    if tuple(payload["panel"]["seeds"]) != PANEL_SEEDS:
        raise ValueError("target seed mismatch")
    if payload["panel"]["conditions"] != list(CONDITIONS) or int(payload["panel"]["ticks_per_arm"]) != PANEL_TICKS:
        raise ValueError("target panel contract mismatch")
    if payload["execution_contract"]["max_workers_allowed"] != [0, 16]:
        raise ValueError("max-workers contract mismatch")
    for entry in payload["source_identity"]:
        path = project / entry["path"]
        if not path.is_file() or file_sha256(path) != entry["sha256"]:
            raise ValueError(f"source identity mismatch: {entry['path']}")
    return {"target_sha256": canonical, "seeds": list(PANEL_SEEDS), "ticks": PANEL_TICKS, "conditions": list(CONDITIONS)}


def owner_key(item: dict[str, Any]) -> str:
    return f"{int(item['entity_id'])}:{int(item['subject_id'])}"


def owner_map(record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in record.get("owners", []):
        key = owner_key(item)
        if key in result:
            raise ValueError(f"duplicate owner record {key}")
        result[key] = item
    return result


def written_owner_keys(record: dict[str, Any]) -> tuple[str, ...]:
    changed = []
    for item in record.get("owners", []):
        pre = item.get("pre_learned_state_sha256")
        post = item.get("post_learned_state_sha256")
        if pre is not None and post is not None and pre != post:
            changed.append(owner_key(item))
    return tuple(sorted(changed))


def _owner_canonical_tuple(item: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(item["final_action"]),
        bool(item["resolution_success"]),
        int(item["failure_reason"]),
        tuple(item.get("resource_delta", [])),
        tuple(item.get("internal_resource_delta", [])),
        float(item.get("energy_cost", 0.0)),
    )


def _reproduction_specific_diff(a: dict[str, Any], b: dict[str, Any]) -> bool:
    ea, eb = bool(a["reproduction_eligible"]), bool(b["reproduction_eligible"])
    if ea != eb:
        return True
    if ea and eb and abs(float(a["reproduction_probability"]) - float(b["reproduction_probability"])) > EPS:
        return True
    ra = int(a["final_action"]) == 6
    rb = int(b["final_action"]) == 6
    if ra != rb:
        return True
    if (ra or rb) and (bool(a["resolution_success"]) != bool(b["resolution_success"])):
        return True
    return bool(a["accepted_reproduction"]) != bool(b["accepted_reproduction"])


def _arm_integrity(report: dict[str, Any], condition: str) -> None:
    if report.get("schema") != ARM_SCHEMA or report.get("condition") != condition:
        raise ValueError("arm schema/condition mismatch")
    if int(report.get("ticks_recorded", -1)) != PANEL_TICKS:
        raise ValueError("arm tick mismatch")
    if bool(report.get("observer_feedback_to_subject", True)):
        raise ValueError("observer feedback detected")
    if condition == "feedback_plasticity_write_cut":
        if int(report.get("cumulative_updated_targets", -1)) != 0 or abs(float(report.get("cumulative_applied_l1_delta", 1.0))) > EPS:
            raise ValueError("write-cut arm wrote learned state")


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    _arm_integrity(intact, "intact"); _arm_integrity(cut, "feedback_plasticity_write_cut")
    seed = int(intact["seed"])
    if int(cut["seed"]) != seed:
        raise ValueError("seed mismatch")
    if intact.get("initial_graph_sha256") != cut.get("initial_graph_sha256") or intact.get("initial_world_sha256") != cut.get("initial_world_sha256"):
        raise ValueError("paired initial identity mismatch")
    ri, rc = intact["tick_records"], cut["tick_records"]
    if len(ri) != PANEL_TICKS or len(rc) != PANEL_TICKS:
        raise ValueError("tick record count mismatch")

    first_write = None
    written: tuple[str, ...] = ()
    for i, record in enumerate(ri):
        owners = written_owner_keys(record)
        if owners:
            first_write = i; written = owners; break
    if first_write is None:
        return {"schema": PAIR_SCHEMA, "seed": seed, "valid": True, "evaluable": False, "identified": False, "status": "CENSOR_NO_WRITE_OPPORTUNITY", "first_write_record": None}
    if any(ri[i]["ordinary_world_signature_sha256"] != rc[i]["ordinary_world_signature_sha256"] for i in range(first_write + 1)):
        return {"schema": PAIR_SCHEMA, "seed": seed, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_PREWRITE_WORLD_DIVERGENCE", "first_write_record": first_write}

    reentry: set[str] = set()
    for i in range(first_write + 1, PANEL_TICKS):
        ai, ac = owner_map(ri[i]), owner_map(rc[i])
        for key in written:
            if key in ai and key in ac and ai[key]["pre_learned_state_sha256"] != ac[key]["pre_learned_state_sha256"]:
                reentry.add(key)
    if not reentry:
        return {"schema": PAIR_SCHEMA, "seed": seed, "valid": True, "evaluable": False, "identified": False, "status": "CENSOR_NO_OWNER_REENTRY", "first_write_record": first_write, "written_owner_keys": list(written)}

    first_div = next((i for i in range(first_write + 1, PANEL_TICKS) if ri[i]["ordinary_world_signature_sha256"] != rc[i]["ordinary_world_signature_sha256"]), None)
    if first_div is None:
        return {"schema": PAIR_SCHEMA, "seed": seed, "valid": True, "evaluable": True, "identified": False, "status": "EVALUABLE_NO_ORDINARY_DIVERGENCE", "first_write_record": first_write, "written_owner_keys": list(written), "reentered_owner_keys": sorted(reentry)}

    ai, ac = owner_map(ri[first_div]), owner_map(rc[first_div])
    m2 = []
    for key in sorted(reentry):
        if key not in ai or key not in ac:
            continue
        a, b = ai[key], ac[key]
        if a["pre_learned_state_sha256"] == b["pre_learned_state_sha256"]:
            continue
        if _owner_canonical_tuple(a) == _owner_canonical_tuple(b):
            continue
        if not bool(a["policy_selected_matches_final_intent"]) or not bool(b["policy_selected_matches_final_intent"]):
            continue
        if a.get("controller_kind") is None or b.get("controller_kind") is None:
            continue
        m2.append(key)
    if not m2:
        return {"schema": PAIR_SCHEMA, "seed": seed, "valid": False, "evaluable": True, "identified": False, "status": "FIRST_DIVERGENCE_OWNER_MISMATCH", "first_write_record": first_write, "first_divergence_record": first_div, "written_owner_keys": list(written), "reentered_owner_keys": sorted(reentry)}

    witnesses = []
    for key in m2:
        m3 = None; m4 = None; aligned = True
        for i in range(first_div, PANEL_TICKS):
            mi, mc = owner_map(ri[i]), owner_map(rc[i])
            if key not in mi or key not in mc:
                aligned = False; break
            a, b = mi[key], mc[key]
            if m3 is None and _reproduction_specific_diff(a, b):
                m3 = i
            if bool(a["accepted_reproduction"]) != bool(b["accepted_reproduction"]):
                m4 = i
                if m3 is None: m3 = i
                break
        if aligned and m3 is not None and m4 is not None:
            witnesses.append({"owner_key": key, "M1_record": first_div, "M2_record": first_div, "M3_record": m3, "M4_record": m4})
    identified = bool(witnesses)
    return {
        "schema": PAIR_SCHEMA,
        "seed": seed,
        "valid": True,
        "evaluable": True,
        "identified": identified,
        "status": IDENTIFIED_LABEL if identified else "EVALUABLE_NO_COMPLETE_M0_M4_BRIDGE",
        "first_write_record": first_write,
        "first_divergence_record": first_div,
        "written_owner_keys": list(written),
        "reentered_owner_keys": sorted(reentry),
        "M2_owner_keys": m2,
        "witnesses": witnesses,
    }


def cohort_for_seed(seed: int) -> str:
    for name, seeds in COHORTS.items():
        if seed in seeds: return name
    raise ValueError(seed)


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    by_seed = {int(p["seed"]): p for p in pairs}
    if set(by_seed) != set(PANEL_SEEDS):
        raise ValueError("panel seed set mismatch")
    invalid = sum(not bool(p.get("valid")) for p in pairs)
    cohorts = {}
    overall = invalid == 0
    for name, seeds in COHORTS.items():
        rows = [by_seed[s] for s in seeds]
        evaluable = sum(bool(p.get("evaluable")) for p in rows)
        identified = sum(bool(p.get("identified")) for p in rows)
        supported = invalid == 0 and evaluable >= 1 and identified >= 1
        overall = overall and supported
        cohorts[name] = {"pair_count": len(rows), "evaluable_pair_count": evaluable, "identified_pair_count": identified, "supported": supported}
    status = "INVALID_FAIL_CLOSED" if invalid else SUCCESS_LABEL if overall else "NOT_QUALIFIED_OR_INCONCLUSIVE"
    report = {
        "schema": PANEL_SCHEMA,
        "study_id": STUDY_ID,
        "status": status,
        "repeatable_across_fresh_cohorts": bool(overall),
        "pair_count": len(pairs),
        "evaluable_pair_count": sum(bool(p.get("evaluable")) for p in pairs),
        "identified_pair_count": sum(bool(p.get("identified")) for p in pairs),
        "invalid_pair_count": invalid,
        "cohorts": cohorts,
        "pairs": [by_seed[s] for s in PANEL_SEEDS],
        "historical_rate_threshold_applied": False,
        "observer_feedback_to_subject": False,
        "selection_qualification": False,
        "catalytic_qualification": False,
    }
    report["panel_report_sha256"] = canonical_sha256(report)
    return report
