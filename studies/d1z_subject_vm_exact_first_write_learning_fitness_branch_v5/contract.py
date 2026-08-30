"""Frozen contract for exact first-write full-world Learning→fitness branch qualification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V5"
TARGET_SCHEMA = "se-subject-vm-exact-first-write-learning-fitness-target-v5"
RAW_SCHEMA = "se-subject-vm-exact-first-write-learning-fitness-raw-v5"
SEED_SCHEMA = "se-subject-vm-exact-first-write-learning-fitness-seed-v5"
PANEL_SCHEMA = "se-subject-vm-exact-first-write-learning-fitness-panel-v5"
COHORTS = {"A": tuple(range(98501, 98509)), "B": tuple(range(98509, 98517))}
PANEL_SEEDS = tuple(seed for cohort in ("A", "B") for seed in COHORTS[cohort])
SOURCE_SEARCH_TICKS = 128
BRANCH_FOLLOWUP_TICKS = 256
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
RESULT_SUBDIR = "subject_vm_exact_first_write_learning_fitness_branch_v5"
IDENTIFIED_LABEL = "EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_BRANCH_IDENTIFIED"
SUCCESS_LABEL = "REPEATABLE_EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_BRANCH"
EPS = 1e-12
PREINTENT_PROJECTION_SCHEMA = "se-exact-branch-preintent-physical-world-body-v1"
PREINTENT_ENTITY_ARRAY_FIELDS = (
    "entity_id", "alive", "x", "y", "vx", "vy", "energy", "integrity",
    "oxygenation", "tissue_condition", "structure_condition", "metabolic_fatigue",
    "mobilization_messenger", "maintenance_messenger", "messenger_precursor",
    "physiology_sensor_multiplier", "material", "information_store", "fertility",
    "age", "generation", "lineage_id", "primary_subject_id", "lineage_subject_id",
    "genotype", "working_memory_capacity", "knowledge_capacity_bytes",
    "relation_capacity", "knowledge_attention_capacity", "harvested_energy_total",
    "shared_energy_received_total", "recent_contest_pressure",
)
PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS = ("resource_store",)
PREINTENT_ENTITY_SCALAR_FIELDS = ("next_entity_id", "free_slots", "free_slot_version")
PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS = ("memory", "working_memory_q", "working_memory_previous_observation_q")
PREINTENT_SPATIAL_FIELDS = ("grid_x", "grid_y", "width", "height", "periodic", "sorted_entity_indices", "cell_starts", "cell_sizes", "entity_cells")
PREINTENT_SOCIAL_ARRAY_FIELDS = (
    "target", "effective_capacity", "trust", "familiarity", "last_interaction",
    "last_decay_tick", "interest_given", "interest_received", "interest_window_start",
    "interest_knowledge_value", "interest_knowledge_evidence",
    "interest_knowledge_window_start", "group_id", "group_age", "group_dir_x", "group_dir_y",
)
PREINTENT_SOCIAL_SCALAR_FIELDS = ("group_labels_dirty", "last_group_update_tick", "next_group_decay_due_tick", "last_group_update_reason", "last_group_dirty_reason")
PREINTENT_TOP_LEVEL_OWNERS = ("tick", "entities", "environment", "information", "signal_scheduler", "spatial", "social", "subjects")


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v5"
    return (
        "docs/迭代/v0.317_first_divergence_owner_identifiability_source-first审查.md",
        "docs/迭代/v0.318_exact_first_write_branch_Learning_to_fitness资格预注册.md",
        "docs/迭代/v0.319_exact_first_write_branch_Learning_to_fitness执行中止.md",
        "docs/迭代/v0.320_exact_first_write_branch_finalization修复与fresh资格预注册.md",
        "docs/迭代/v0.321_exact_first_write_branch_no_write_opportunity边界.md",
        "docs/迭代/v0.322_exact_first_write_detector_lifecycle_source-first审查.md",
        "docs/迭代/v0.323_first_write_detector_repair与fresh_exact_branch预注册.md",
        "docs/迭代/v0.324_exact_first_write_branch_v3_clone_identity_fail_closed.md",
        "docs/迭代/v0.325_Simulation_clone_semantic_identity_source-first审查.md",
        "docs/迭代/v0.326_Simulation_clone_last_knowledge_policy_plan_parity修复.md",
        "docs/迭代/v0.327_clone_parity修复后fresh_exact_branch预注册.md",
        "docs/迭代/v0.328_exact_first_write_branch_v4_preintent_world_divergence_fail_closed.md",
        "docs/迭代/v0.329_preintent_world_hash_surface_source-first审查.md",
        "docs/迭代/v0.330_phase_correct_preintent_projection与fresh_exact_branch预注册.md",
        "docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_V2_DETECTOR_INVALID_AUDIT.md",
        "docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_V3_INVALID_CLONE_IDENTITY.md",
        "docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_V4_INVALID_PREINTENT_WORLD_DIVERGENCE.md",
        "docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_V4_PREINTENT_HASH_SURFACE_INVALID_AUDIT.md",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/target.json",
        "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/run_probe.py",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v2/target.json",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v2/run_probe.py",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v3/target.json",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v3/run_probe.py",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v4/target.json",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v4/run_probe.py",
        f"{base}/README.md", f"{base}/LOCAL_RUN_COMMANDS.md", f"{base}/contract.py",
        f"{base}/run_probe.py", f"{base}/run_panel.py", f"{base}/independent_assessment.py",
        f"{base}/study.json", f"{base}/fresh_seed_audit.json", f"{base}/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "pyproject.toml", "src/se/__init__.py",
        "configs/mvp_small.json", "src/se/cfg.py", "src/se/policy.py", "src/se/execution.py",
        "src/se/runtime/reproduction.py", "src/se/runtime/state.py", "src/se/runtime/sim.py",
        "src/se/runtime/checkpointing.py", "src/se/runtime/harvest_commit.py",
        "src/se/runtime/subject_vm_activation.py", "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/activation.py", "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/storage.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit_path = project / "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v5/fresh_seed_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions"):
        raise ValueError("fresh seed audit is not clean")
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "QUALIFICATION",
        "parent_experiment_id": "SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V4",
        "runtime_baseline_version": "0.263.0",
        "question": "Does a naturally produced first lifetime learned-state update, isolated at an exact same-world branch boundary, causally change a treated stable owner's canonical intent and later accepted reproductive contribution, recurrent across fresh cohorts?",
        "panel": {
            "cohorts": {k: list(v) for k, v in COHORTS.items()}, "seeds": list(PANEL_SEEDS),
            "source_search_ticks": SOURCE_SEARCH_TICKS, "branch_followup_ticks": BRANCH_FOLLOWUP_TICKS,
            "initial_entities": INITIAL_ENTITIES, "max_entities": MAX_ENTITIES, "seed_task_count": len(PANEL_SEEDS),
            "budget_basis": "16 fresh source tasks fit one explicit max-workers=16 process wave; two equal 8-seed cohorts are frozen for recurrence. Source search 128 and branch follow-up 256 are unchanged from v1/v2/v3/v4 and were not adjusted from v4 outcomes. v4 was pre-intent-observer invalid, so its invalid/evaluable labels are not used to tune budget.",
        },
        "lifecycle_preflight": {"thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY, "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS},
        "mechanical_preflight": {"preregistration_simulation_runs": 0, "synthetic_and_finalization_tests_passed": 25, "close_before_rename_fake_regression": True, "tick_cumulative_first_write_detector_regression": True, "trusted_clone_parity_repair_full_validated": True, "trusted_clone_parity_engineering_version": "0.263.0", "positive_preintent_projection_regressions_passed": 4, "scientific_assessor_ast_exact_equal_to_v4": True, "branch_science_helpers_ast_exact_equal_to_v4": True},
        "source_contract": {
            "ordinary_natural_feedback_plasticity": True, "e6_binding_or_consumption": False,
            "feedback_plasticity_physical_cost_enabled": False,
            "first_write_definition": "first world tick whose cumulative feedback-plasticity accounting increases; treated stable owners recovered only from exact pre/post learned-array changes",
            "first_write_observer": "world-tick cumulative accounting delta + pre/post stable-owner learned state; activation-local last_feedback_plasticity_batch forbidden",
            "pre_intent_world_body_observer": "positive allowlist; no _full_checkpoint_state subtraction; agent cognitive/policy and checkpoint diagnostic/accounting surfaces excluded",
            "pre_intent_projection_schema": PREINTENT_PROJECTION_SCHEMA,
            "pre_intent_top_level_owners": list(PREINTENT_TOP_LEVEL_OWNERS),
            "pre_intent_entity_array_fields": list(PREINTENT_ENTITY_ARRAY_FIELDS),
            "pre_intent_optional_entity_array_fields": list(PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS),
            "pre_intent_entity_scalar_fields": list(PREINTENT_ENTITY_SCALAR_FIELDS),
            "pre_intent_entity_cognitive_fields_excluded": list(PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS),
            "pre_intent_spatial_fields": list(PREINTENT_SPATIAL_FIELDS),
            "pre_intent_social_array_fields": list(PREINTENT_SOCIAL_ARRAY_FIELDS),
            "pre_intent_social_scalar_fields": list(PREINTENT_SOCIAL_SCALAR_FIELDS),
            "pre_intent_whole_owner_snapshots": ["environment", "information", "signal_scheduler", "subjects"],
            "pre_intent_forbidden_surfaces": ["subject_vm", "knowledge", "last_*", "control_arbiter", "group_label_planner", "evolution_progress", "diagnostics", "accounting/counters"],
            "first_write_is_pre_outcome_branch_anchor": True,
            "no_write_within_search_horizon": "CENSOR_NO_FIRST_WRITE_OPPORTUNITY",
            "written_owner_not_branchable_at_boundary": "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE_NO_SURVIVOR_SUBSETTING",
        },
        "branch_contract": {
            "boundary": "end of first-write tick after world settlement",
            "clone_api": "Simulation.clone trusted semantic paired-counterfactual clone",
            "branches": ["learned", "neutral"],
            "treated_owner_set": "all stable owners written on first-write record",
            "neutral_intervention": "restore only treated owners node_learned_bias_delta and edge_learned_forward_gate_delta to exact pre-write arrays",
            "all_other_semantic_state_exact_before_intervention": True,
            "intervention_changes_only_learned_arrays": True,
            "future_feedback_plasticity_enabled_both_branches": True,
            "branch_result_feedback_to_source": False,
        },
        "qualification_contract": {
            "B0": "exact branch boundary and treatment owner integrity",
            "B1": "learned/neutral clones exact before intervention; neutral changes only treated learned arrays to pre-write state; future Learning remains enabled",
            "B2": "first post-branch GLOBAL CANONICAL INTENT divergence only; resolution-only is not manifestation; first divergent owner set must be nonempty subset of treated owners",
            "B3": "same B2 owner differs in reproduction-relevant body/policy state; indirect ordinary HARVEST/MOVE routes allowed",
            "B4": "same B2 owner differs in exact accepted reproduction via last_birth_allocation; cross-owner stitching forbidden",
            "B5": "each fresh cohort requires >=1 evaluable and >=1 identified seed; invalid seeds fail-close panel",
            "effect_floor": "ZERO_ONLY_NO_HISTORICAL_RATE_OR_MAGNITUDE_THRESHOLD",
        },
        "canonical_intent_signature": ["owner_entity_id", "owner_subject_id", "final_action", "controller_kind", "target_index", "target_entity_id", "direction_x", "direction_y", "argument_coordinates", "argument_values"],
        "resolution_fields_are_downstream_only": True,
        "pre_intent_world_body_equality_required": True,
        "different_owner_stitching_forbidden": True,
        "panel_contract": {
            "censors": ["CENSOR_NO_FIRST_WRITE_OPPORTUNITY", "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE"],
            "invalids": ["INVALID_EMPTY_OR_DUPLICATE_TREATMENT_OWNER_SET", "INVALID_TREATMENT_OWNER_COUNT", "INVALID_TREATMENT_WRITE_SET_MISMATCH", "INVALID_BRANCH_CLONE_IDENTITY", "INVALID_INTERVENTION_SCOPE", "INVALID_FUTURE_LEARNING_DISABLED", "INVALID_PREINTENT_WORLD_DIVERGENCE", "FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH"],
            "each_cohort_requires_evaluable_seed": True, "each_cohort_requires_identified_seed": True,
            "identified_rate": "DESCRIPTIVE_ONLY", "success_label": SUCCESS_LABEL,
        },
        "execution_contract": {
            "seed_process_isolation": True, "max_workers_allowed": [0, 16],
            "max_workers_zero_semantics": "auto=min(16,cpu_count,seed_count)", "worker_count_scientific_identity": False,
            "single_use_result_root": True, "first_child_failure_terminates_active_children": True,
            "partial_resume_or_rerun": False, "runner_scientific_assessment": False,
            "independent_raw_only_assessment": True, "result_subdir": RESULT_SUBDIR,
            "finalization_order": "close-all-simulation-writers-before-atomic-partial-to-final-rename",
            "close_failure_keeps_partial_and_forbids_final": True,
        },
        "historical_boundary": {
            "v0316": "frozen INVALID_FAIL_CLOSED; no 978xx raw reassessment or rule rescue",
            "v0319": "v1 execution halted mechanically; 979xx retired",
            "v0321_v0322": "v2 completed mechanically but B0 first-write observer was posthoc INVALID_OBSERVER_AUDIT; 980xx retired and not reassessed",
            "v0324_v0326": "v3 completed mechanically but failed closed on branch clone identity; 981xx retired. v0.325-v0.326 repaired trusted clone parity at 0.263.0; historical 981xx remain invalid",
            "v0328_v0329": "v4 completed mechanically and cleared clone B1, but panel was invalid on an over-broad full-checkpoint-minus-SubjectVM pre-intent observer; 982xx retired and not reassessed",
            "replacement_scope": "study-local phase-correct positive pre-intent physical/world-body projection only; B0-B5, network, value-neutral contract, runtime and 128/256 horizons unchanged",
            "selection": "HOLD", "catalytic": "HOLD"
        },
        "fresh_seed_audit": audit,
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
        "claim_boundary": "Passing qualifies only exact-branch Learning-to-fitness owner mediation. It does not alone qualify Selection or catalytic screening and introduces no new neural/reward/fitness mechanism.",
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("target canonical identity mismatch")
    if tuple(int(x) for x in payload["panel"]["seeds"]) != PANEL_SEEDS:
        raise ValueError("target seed panel mismatch")
    if int(payload["panel"]["source_search_ticks"]) != SOURCE_SEARCH_TICKS or int(payload["panel"]["branch_followup_ticks"]) != BRANCH_FOLLOWUP_TICKS:
        raise ValueError("target horizon mismatch")
    if payload["execution_contract"]["max_workers_allowed"] != [0, 16]:
        raise ValueError("max-workers contract mismatch")
    if payload["resolution_fields_are_downstream_only"] is not True:
        raise ValueError("resolution boundary drifted")
    for entry in payload["source_identity"]:
        path = project / str(entry["path"])
        if not path.is_file() or file_sha256(path) != entry["sha256"]:
            raise ValueError(f"source identity mismatch: {entry['path']}")
    return {"target_sha256": canonical, "seeds": list(PANEL_SEEDS), "source_search_ticks": SOURCE_SEARCH_TICKS, "branch_followup_ticks": BRANCH_FOLLOWUP_TICKS}


def owner_key(item: dict[str, Any]) -> str:
    return f"{int(item['entity_id'])}:{int(item['subject_id'])}"


def _intent_tuple(item: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(item["final_action"]), int(item["controller_kind"]), int(item["target_index"]), int(item["target_entity_id"]),
        int(item["direction_x"]), int(item["direction_y"]),
        None if item.get("argument_coordinates") is None else tuple(item["argument_coordinates"]),
        None if item.get("argument_values") is None else tuple(item["argument_values"]),
    )


def intent_map(branch_record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in branch_record.get("canonical_intents", []):
        key = owner_key(item)
        if key in result:
            raise ValueError(f"duplicate canonical intent owner: {key}")
        result[key] = item
    return result


def owner_map(branch_record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in branch_record.get("owners", []):
        key = owner_key(item)
        if key in result:
            raise ValueError(f"duplicate branch owner: {key}")
        result[key] = item
    return result


def differing_intent_owners(a: dict[str, Any], b: dict[str, Any]) -> tuple[str, ...]:
    ma, mb = intent_map(a), intent_map(b)
    keys = sorted(set(ma) | set(mb))
    return tuple(k for k in keys if k not in ma or k not in mb or _intent_tuple(ma[k]) != _intent_tuple(mb[k]))


def _reproduction_state_diff(a: dict[str, Any], b: dict[str, Any]) -> bool:
    if bool(a["reproduction_eligible"]) != bool(b["reproduction_eligible"]):
        return True
    for field in ("pre_energy", "pre_fertility", "post_energy", "post_fertility"):
        av, bv = a.get(field), b.get(field)
        if av is None or bv is None:
            if av != bv: return True
        elif abs(float(av) - float(bv)) > EPS:
            return True
    if bool(a["reproduction_eligible"]) and bool(b["reproduction_eligible"]):
        if abs(float(a["reproduction_probability"]) - float(b["reproduction_probability"])) > EPS:
            return True
    return False


def assess_seed(report: dict[str, Any]) -> dict[str, Any]:
    if report.get("schema") != RAW_SCHEMA:
        raise ValueError("raw schema mismatch")
    seed = int(report["seed"])
    if seed not in PANEL_SEEDS:
        raise ValueError("seed outside panel")
    if bool(report.get("observer_feedback_to_subject", True)) or bool(report.get("designer_fitness_or_reward", True)):
        raise ValueError("observer/designer feedback detected")
    raw_status = str(report.get("raw_status"))
    source_ticks = int(report.get("source_ticks_recorded", -1))
    if not 1 <= source_ticks <= SOURCE_SEARCH_TICKS:
        raise ValueError("source search tick count outside frozen horizon")
    if not bool(report.get("branch_created", False)):
        if raw_status not in {"CENSOR_NO_FIRST_WRITE_OPPORTUNITY", "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE"}:
            raise ValueError("non-branch report has invalid censor status")
        if int(report.get("branch_followup_ticks_recorded", -1)) != 0:
            raise ValueError("censored report unexpectedly contains branch followup")
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": True, "evaluable": False, "identified": False, "status": raw_status}
    if raw_status != "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN":
        raise ValueError("branch report raw status mismatch")
    if int(report.get("branch_followup_ticks_recorded", -1)) != BRANCH_FOLLOWUP_TICKS:
        raise ValueError("branch followup metadata mismatch")
    boundary = report.get("boundary", {})
    treated = tuple(sorted(str(x) for x in boundary.get("treated_owner_keys", [])))
    if not treated or len(set(treated)) != len(treated):
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_EMPTY_OR_DUPLICATE_TREATMENT_OWNER_SET"}
    if int(boundary.get("treated_owner_count", -1)) != len(treated):
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_TREATMENT_OWNER_COUNT"}
    write_keys = tuple(sorted(str(x.get("owner_key")) for x in boundary.get("write_rows", [])))
    if write_keys != treated:
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_TREATMENT_WRITE_SET_MISMATCH"}
    clone_flags = ("source_clone_exact", "learned_clone_exact", "neutral_clone_exact_before_intervention")
    if any(boundary.get(k) is not True for k in clone_flags):
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_BRANCH_CLONE_IDENTITY"}
    if boundary.get("neutral_intervention_scope_exact") is not True or boundary.get("neutral_masked_post_intervention_matches_learned") is not True:
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_INTERVENTION_SCOPE"}
    if boundary.get("future_learning_enabled_both_branches") is not True:
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_FUTURE_LEARNING_DISABLED"}
    records = report.get("branch_records", [])
    if len(records) != BRANCH_FOLLOWUP_TICKS:
        raise ValueError("branch followup record count mismatch")
    first_div = None; div_owners: tuple[str, ...] = ()
    for i, rec in enumerate(records):
        learned, neutral = rec["learned"], rec["neutral"]
        if first_div is None and learned["pre_world_body_sha256"] != neutral["pre_world_body_sha256"]:
            return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": True, "identified": False, "status": "INVALID_PREINTENT_WORLD_DIVERGENCE", "record": i}
        diff = differing_intent_owners(learned, neutral)
        if diff:
            first_div = i; div_owners = diff; break
    if first_div is None:
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": True, "evaluable": True, "identified": False, "status": "EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE", "treated_owner_keys": list(treated)}
    if not set(div_owners).issubset(set(treated)):
        return {"schema": SEED_SCHEMA, "seed": seed, "valid": False, "evaluable": True, "identified": False, "status": "FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH", "first_divergence_record": first_div, "treated_owner_keys": list(treated), "first_divergent_owner_keys": list(div_owners)}
    witnesses = []
    for key in div_owners:
        m3 = None; m4 = None; aligned = True
        for i in range(first_div, BRANCH_FOLLOWUP_TICKS):
            la, na = owner_map(records[i]["learned"]), owner_map(records[i]["neutral"])
            if key not in la or key not in na:
                aligned = False; break
            if m3 is None and _reproduction_state_diff(la[key], na[key]):
                m3 = i
            if bool(la[key]["accepted_reproduction"]) != bool(na[key]["accepted_reproduction"]):
                m4 = i
                if m3 is None: m3 = i
                break
        if aligned and m3 is not None and m4 is not None:
            witnesses.append({"owner_key": key, "B2_record": first_div, "B3_record": m3, "B4_record": m4})
    identified = bool(witnesses)
    return {
        "schema": SEED_SCHEMA, "seed": seed, "valid": True, "evaluable": True, "identified": identified,
        "status": IDENTIFIED_LABEL if identified else "EVALUABLE_NO_COMPLETE_B0_B4_BRIDGE",
        "first_divergence_record": first_div, "treated_owner_keys": list(treated), "first_divergent_owner_keys": list(div_owners), "witnesses": witnesses,
    }


def assemble_panel(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_seed = {int(x["seed"]): x for x in rows}
    if set(by_seed) != set(PANEL_SEEDS):
        raise ValueError("panel seed set mismatch")
    invalid = sum(not bool(x.get("valid")) for x in rows)
    cohorts: dict[str, Any] = {}; overall = invalid == 0
    for name, seeds in COHORTS.items():
        subset = [by_seed[s] for s in seeds]
        ev = sum(bool(x.get("evaluable")) for x in subset); ident = sum(bool(x.get("identified")) for x in subset); inv = sum(not bool(x.get("valid")) for x in subset)
        supported = invalid == 0 and ev >= 1 and ident >= 1
        overall = overall and supported
        cohorts[name] = {"seed_count": len(subset), "evaluable_seed_count": ev, "identified_seed_count": ident, "invalid_seed_count": inv, "supported": supported}
    status = "INVALID_FAIL_CLOSED" if invalid else SUCCESS_LABEL if overall else "NOT_QUALIFIED_OR_INCONCLUSIVE"
    result = {
        "schema": PANEL_SCHEMA, "study_id": STUDY_ID, "status": status, "repeatable_across_fresh_cohorts": bool(overall),
        "seed_count": len(rows), "evaluable_seed_count": sum(bool(x.get("evaluable")) for x in rows),
        "identified_seed_count": sum(bool(x.get("identified")) for x in rows), "invalid_seed_count": invalid,
        "cohorts": cohorts, "seeds": [by_seed[s] for s in PANEL_SEEDS], "historical_rate_threshold_applied": False,
        "observer_feedback_to_subject": False, "selection_qualification": False, "catalytic_qualification": False,
    }
    result["panel_report_sha256"] = canonical_sha256(result)
    return result
