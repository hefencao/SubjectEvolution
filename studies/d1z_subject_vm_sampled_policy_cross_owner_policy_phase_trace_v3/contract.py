"""Fresh sampled-policy bounded multi-tick sampled-action divergence trace contract."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-BOUNDED-ACTION-DIVERGENCE-TRACE-V3"
TARGET_SCHEMA = "se-subject-vm-sampled-policy-bounded-action-trace-target-v3"
RAW_SCHEMA = "se-subject-vm-sampled-policy-bounded-action-trace-raw-v3"
PANEL_SCHEMA = "se-subject-vm-sampled-policy-bounded-action-trace-panel-v3"
RESULT_SUBDIR = "subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3"
RUNTIME_BASELINE_VERSION = "0.263.0"
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
SOURCE_SEARCH_TICKS = 256
POST_INTERVENTION_TICKS = 16
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
GENERATION_REQUIREMENT = 1
STRUCTURE_CANDIDATE_SEEDS = tuple(range(318101, 318125))
WORLD_SEEDS = tuple(range(318201, 318217))
ASSIGNMENT_SEEDS = tuple(range(318301, 318317))
WORLD_SPECS = tuple(
    {"ordinal": i, "world_seed": WORLD_SEEDS[i], "assignment_seed": ASSIGNMENT_SEEDS[i]}
    for i in range(len(WORLD_SEEDS))
)
POLICY_DECISION_ELIGIBILITY_SCHEMA = "sampled-categorical-causal-ancestry-score-v1"
FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA = "sampled-policy-decision-v1"
PREINTENT_PROJECTION_SCHEMA = "se-exact-branch-preintent-physical-world-body-v1"
FIRST_WRITE_OBSERVER = "layered pre-death ordinary execute_activation returned-batch/accounting provenance plus pre/post float32 persistent learned-state mutation"
ANCHOR_TIE_BREAK = "earliest world tick, then lexicographic numeric (entity_id, subject_id) among generation>=1 branchable owner-lifetime first persistent writers"
TRACE_LAYER_ORDER = (
    "policy_features",
    "genetic_logits",
    "subject_vm_logits",
    "combined_logits",
    "action_mask",
    "masked_logits",
    "probabilities",
    "cumulative_probabilities",
    "random_context",
    "random_key_uint64",
    "uniform_draw",
    "draw_index",
    "sampled_action",
    "canonical_intent",
)
TRACE_INVALID_STATUSES = (
    "OWNER_COHORT_DIVERGENCE",
    "PROBABILITY_DIVERGENCE_WITHOUT_LOGIT_OR_MASK_DIVERGENCE",
    "SAMPLING_IDENTITY_DIVERGENCE_WITHOUT_SAMPLING_INPUT_DIVERGENCE",
    "SAMPLED_ACTION_DIVERGENCE_WITHOUT_UPSTREAM_TRACE",
    "CANONICAL_INTENT_DIVERGENCE_WITHOUT_UPSTREAM_POLICY_TRACE",
    "PREINTENT_WORLD_DIVERGENCE_BEFORE_ACTION_DIVERGENCE",
)

STATIC_PATH = PROJECT / "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py"
_spec = importlib.util.spec_from_file_location("policy_phase_trace_static_owner", STATIC_PATH)
if _spec is None or _spec.loader is None:
    raise RuntimeError("could not load static-affordance owner")
STATIC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(STATIC)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def candidate_positive_descriptors() -> tuple[list[dict[str, Any]], dict[str, int]]:
    positives: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for seed in STRUCTURE_CANDIDATE_SEEDS:
        runtime = STATIC._candidate_runtime(seed)
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("static candidate storage missing")
        count = 0
        for row in range(INITIAL_ENTITIES):
            record = STATIC.static_affordance_record(storage, row)
            if record["static_policy_learning_affordance"] is not True:
                continue
            count += 1
            positives.append({
                "candidate_seed": int(seed), "source_row": int(row),
                "structural_sha256": STATIC.structural_hash(storage, row),
                "affordance_schema": "static-policy-learning-affordance-v1",
            })
        counts[str(seed)] = count
    return positives, counts


def selected_structure_descriptors() -> tuple[list[dict[str, Any]], dict[str, int], int]:
    positives, counts = candidate_positive_descriptors()
    if len(positives) < INITIAL_ENTITIES:
        raise RuntimeError("fresh static-positive candidate supply is insufficient")
    selected = [dict(x) for x in positives[:INITIAL_ENTITIES]]
    if len({x["structural_sha256"] for x in selected}) != INITIAL_ENTITIES:
        raise RuntimeError("fresh selected static structures are not unique")
    return selected, counts, len(positives)


def materialize_structure_arrays(descriptors: list[dict[str, Any]]) -> tuple[dict[str, np.ndarray], list[str]]:
    if len(descriptors) != INITIAL_ENTITIES:
        raise ValueError("descriptor count must equal initial entity count")
    cache: dict[int, Any] = {}
    selected: list[tuple[Any, int]] = []
    hashes: list[str] = []
    for item in descriptors:
        seed = int(item["candidate_seed"]); row = int(item["source_row"])
        if seed not in STRUCTURE_CANDIDATE_SEEDS:
            raise ValueError("descriptor seed outside frozen candidate block")
        runtime = cache.setdefault(seed, STATIC._candidate_runtime(seed)); storage = runtime.storage
        if storage is None:
            raise RuntimeError("candidate storage missing")
        if STATIC.static_affordance_record(storage, row)["static_policy_learning_affordance"] is not True:
            raise ValueError("descriptor lost static-positive affordance")
        digest = STATIC.structural_hash(storage, row)
        if digest != str(item["structural_sha256"]):
            raise ValueError("descriptor structure hash drift")
        selected.append((storage, row)); hashes.append(digest)
    names = selected[0][0].structural_array_names()
    arrays = {name: np.stack([np.asarray(getattr(storage, name)[row]).copy() for storage, row in selected], axis=0) for name in names}
    return arrays, hashes


def assignment_indices(seed: int) -> list[int]:
    values = np.random.default_rng(int(seed)).permutation(INITIAL_ENTITIES).astype(np.int32).tolist()
    if sorted(values) != list(range(INITIAL_ENTITIES)):
        raise RuntimeError("assignment permutation drift")
    return [int(x) for x in values]


def world_spec(world_seed: int) -> dict[str, int]:
    matches = [x for x in WORLD_SPECS if int(x["world_seed"]) == int(world_seed)]
    if len(matches) != 1:
        raise ValueError("world seed outside frozen target")
    return dict(matches[0])


def _normalize(value: Any) -> Any:
    if isinstance(value, np.ndarray): return value.tolist()
    if isinstance(value, np.generic): return value.item()
    if isinstance(value, dict): return {str(k): _normalize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [_normalize(v) for v in value]
    return value


def _field_equal(a: Any, b: Any) -> bool:
    return canonical_sha256(_normalize(a)) == canonical_sha256(_normalize(b))


def earliest_trace_difference(learned: dict[str, dict[str, Any]], neutral: dict[str, dict[str, Any]], *, treated_owner_key: str) -> dict[str, Any]:
    """Pure fail-closed earliest-layer classifier over stable owner keyed snapshots."""
    owners_l, owners_n = set(learned), set(neutral)
    if owners_l != owners_n:
        diff = sorted(owners_l ^ owners_n)
        return {"status":"INVALID_FAIL_CLOSED","first_layer":"owner_cohort","divergent_owner_keys":diff,"treated_owner_first":treated_owner_key in diff,"cross_owner_first":bool(set(diff)-{treated_owner_key}),"invalid_reason":"OWNER_COHORT_DIVERGENCE"}
    owners = sorted(owners_l, key=lambda key: tuple(int(x) for x in key.split(":")))
    differences: dict[str, list[str]] = {}
    for layer in TRACE_LAYER_ORDER:
        hit = [owner for owner in owners if not _field_equal(learned[owner].get(layer), neutral[owner].get(layer))]
        if hit: differences[layer] = hit
    if not differences:
        return {"status":"COMPLETE_DIAGNOSTIC","first_layer":"none","divergent_owner_keys":[],"all_differences_by_layer":{},"treated_owner_first":False,"cross_owner_first":False,"invalid_reason":None}
    first_layer = next(layer for layer in TRACE_LAYER_ORDER if layer in differences)
    first = differences[first_layer]
    invalid_reason = None
    upstream_logits = any(layer in differences for layer in ("policy_features","genetic_logits","subject_vm_logits","combined_logits","action_mask","masked_logits"))
    upstream_sampling = upstream_logits or any(layer in differences for layer in ("probabilities","cumulative_probabilities","random_context","random_key_uint64","uniform_draw","draw_index"))
    if first_layer in {"probabilities","cumulative_probabilities"} and not upstream_logits:
        invalid_reason = "PROBABILITY_DIVERGENCE_WITHOUT_LOGIT_OR_MASK_DIVERGENCE"
    elif first_layer in {"random_context","random_key_uint64","uniform_draw","draw_index"} and not upstream_logits:
        invalid_reason = "SAMPLING_IDENTITY_DIVERGENCE_WITHOUT_SAMPLING_INPUT_DIVERGENCE"
    elif first_layer == "sampled_action" and not upstream_sampling:
        invalid_reason = "SAMPLED_ACTION_DIVERGENCE_WITHOUT_UPSTREAM_TRACE"
    elif first_layer == "canonical_intent" and not upstream_sampling and "sampled_action" not in differences:
        invalid_reason = "CANONICAL_INTENT_DIVERGENCE_WITHOUT_UPSTREAM_POLICY_TRACE"
    return {
        "status":"INVALID_FAIL_CLOSED" if invalid_reason else "COMPLETE_DIAGNOSTIC",
        "first_layer":first_layer,"divergent_owner_keys":first,"all_differences_by_layer":differences,
        "treated_owner_first":treated_owner_key in first,"cross_owner_first":bool(set(first)-{treated_owner_key}),"invalid_reason":invalid_reason,
    }


def trace_tick_diagnostic(
    learned: dict[str, dict[str, Any]],
    neutral: dict[str, dict[str, Any]],
    *,
    treated_owner_key: str,
) -> dict[str, Any]:
    """Classify one post-intervention tick and localize the first action-level crossing."""
    layer = earliest_trace_difference(learned, neutral, treated_owner_key=treated_owner_key)
    if layer["status"] == "INVALID_FAIL_CLOSED":
        return {
            **layer,
            "action_divergence_layer": None,
            "action_divergent_owner_keys": [],
            "treated_owner_action_first": False,
            "cross_owner_action_first": False,
        }
    owners = sorted(set(learned), key=lambda key: tuple(int(x) for x in key.split(":")))
    sampled = [owner for owner in owners if not _field_equal(learned[owner].get("sampled_action"), neutral[owner].get("sampled_action"))]
    intent = [owner for owner in owners if not _field_equal(learned[owner].get("canonical_intent"), neutral[owner].get("canonical_intent"))]
    action_owners = sorted(set(sampled) | set(intent), key=lambda key: tuple(int(x) for x in key.split(":")))
    action_layer = "sampled_action" if sampled else ("canonical_intent" if intent else None)
    return {
        **layer,
        "action_divergence_layer": action_layer,
        "action_divergent_owner_keys": action_owners,
        "treated_owner_action_first": treated_owner_key in action_owners,
        "cross_owner_action_first": bool(set(action_owners) - {treated_owner_key}),
    }


def summarize_trace_window(records: list[dict[str, Any]], *, treated_owner_key: str, horizon: int = POST_INTERVENTION_TICKS) -> dict[str, Any]:
    """Pure bounded-window assessor used by synthetic tests and the raw-only assessor."""
    if horizon != POST_INTERVENTION_TICKS:
        raise ValueError("trace horizon drift")
    if not 1 <= len(records) <= horizon:
        raise ValueError("trace record count outside frozen horizon")
    first_policy_tick = None
    first_policy_layer = "none"
    first_policy_owner_keys: list[str] = []
    for expected_offset, record in enumerate(records):
        if int(record.get("tick_offset", -1)) != expected_offset:
            return {"status":"INVALID_FAIL_CLOSED","invalid_reason":"TRACE_TICK_OFFSET_DRIFT"}
        tick = trace_tick_diagnostic(record.get("learned") or {}, record.get("neutral") or {}, treated_owner_key=treated_owner_key)
        if tick["status"] == "INVALID_FAIL_CLOSED":
            return {**tick,"status":"INVALID_FAIL_CLOSED","invalid_tick_offset":expected_offset}
        if first_policy_tick is None and tick["first_layer"] != "none":
            first_policy_tick = expected_offset
            first_policy_layer = str(tick["first_layer"])
            first_policy_owner_keys = list(tick["divergent_owner_keys"])
        if tick["action_divergent_owner_keys"]:
            return {
                "status":"COMPLETE_ACTION_DIVERGENCE",
                "action_divergence_tick_offset":expected_offset,
                "action_divergence_layer":tick["action_divergence_layer"],
                "action_divergent_owner_keys":list(tick["action_divergent_owner_keys"]),
                "treated_owner_action_first":bool(tick["treated_owner_action_first"]),
                "cross_owner_action_first":bool(tick["cross_owner_action_first"]),
                "first_policy_tick_offset":first_policy_tick,
                "first_policy_layer":first_policy_layer,
                "first_policy_owner_keys":first_policy_owner_keys,
            }
    if len(records) != horizon:
        return {"status":"INVALID_FAIL_CLOSED","invalid_reason":"TRACE_WINDOW_ENDED_BEFORE_HORIZON_WITHOUT_ACTION_DIVERGENCE"}
    return {
        "status":"COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON",
        "action_divergence_tick_offset":None,
        "action_divergence_layer":None,
        "action_divergent_owner_keys":[],
        "treated_owner_action_first":False,
        "cross_owner_action_first":False,
        "first_policy_tick_offset":first_policy_tick,
        "first_policy_layer":first_policy_layer,
        "first_policy_owner_keys":first_policy_owner_keys,
    }


def target_source_paths() -> tuple[str, ...]:
    paths = (
        "docs/results/SUBJECT_NN_SAMPLED_POLICY_CROSS_OWNER_POLICY_PHASE_TRACE_V1.md",
        "docs/迭代/v0.363_sampled_policy_cross_owner_policy_phase_trace预注册.md",
        "docs/迭代/v0.364_sampled_policy_cross_owner_policy_phase_trace结果与下一步.md",
        "docs/迭代/v0.365_bounded_multi_tick_sampled_action_divergence_trace预注册.md",
        "docs/迭代/v0.366_bounded_action_trace执行中止与transport边界.md",
        "docs/迭代/v0.367_bounded_action_trace_controller_transport_source-first审查.md",
        "docs/迭代/v0.368_full_fd_bounded_action_trace_v3预注册.md",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/contract.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/run_probe.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/independent_assessment.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/target.json",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v2/contract.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v2/run_probe.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v2/independent_assessment.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v2/target.json",
        "studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/contract.py",
        "studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/run_probe.py",
        "studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/target.json",
        "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/README.md",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/contract.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/fresh_seed_audit.json",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/independent_assessment.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/run_panel.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/run_probe.py",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/study.json",
        "studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/test_contract.py",
        "configs/mvp_small.json",
        "src/se/__init__.py",
        "src/se/policy.py",
        "src/se/random_api.py",
        "src/se/runtime/sim.py",
        "src/se/runtime/checkpointing.py",
        "src/se/runtime/observation.py",
        "src/se/runtime/categorical_sampling_trace.py",
        "src/se/runtime/subject_vm_activation.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/thought_event.py",
        "src/se/subject_vm/entity_relation_working_set.py",
        "src/se/subject_vm/ports.py",
    )
    if len(paths) != len(set(paths)): raise RuntimeError("duplicate target source identity path")
    return paths


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    descriptors, counts, total = selected_structure_descriptors(); _, hashes = materialize_structure_arrays(descriptors)
    audit = json.loads((STUDY / "fresh_seed_audit.json").read_text(encoding="utf-8")); source_paths = target_source_paths()
    missing = [p for p in source_paths if not (project / p).is_file()]
    if missing: raise FileNotFoundError(f"target source identity path missing: {missing}")
    unsigned = {
        "schema":TARGET_SCHEMA,"study_id":STUDY_ID,"evidence_class":"PREREGISTRATION",
        "parent_experiment_id":"SUBJECT-NN-SAMPLED-POLICY-BOUNDED-ACTION-TRACE-CONTROLLER-TRANSPORT-REVIEW",
        "runtime_baseline_version":RUNTIME_BASELINE_VERSION,
        "question":"Within a frozen 16-tick post-intervention window, when does a fresh generation>=1 first-persistent-write learned-state cut first cross into sampled Action or canonical intent, and is that first action-level divergence on the treated stable owner or a cross-owner?",
        "frozen_boundaries":{"v0364_panel_status":"COMPLETE_DIAGNOSTIC","v0364_treated_owner_first_worlds":11,"v0364_cross_owner_first_worlds":0,"v0364_sampled_action_divergence_worlds":0,"v0364_raw_reused_or_reassessed":False,"v0366_execution_status":"HALTED_EXTERNAL_CONTROLLER_TRANSPORT_ASSESSMENT_FORBIDDEN","v0366_317xxx_reused":False,"v0367_transport_status":"FULL_FD_DETACHED_CONTROLLER_TRANSPORT_MECHANICALLY_ADMITTED_ZERO_SIM","transport_scientific_identity":False,"same_owner_B2_definition_changed":False,"selection_qualification":False,"baseline_promotion_authorized":False,"latent_ownership_mechanism_admitted":False,"correlated_mutation_mechanism_admitted":False,"shared_runtime_change":False,"new_neural_mechanism":False},
        "structure_panel":{"candidate_seeds":list(STRUCTURE_CANDIDATE_SEEDS),"candidate_positive_count":int(total),"candidate_positive_count_by_seed":counts,"selected_descriptors":descriptors,"selected_structure_hashes":hashes,"selected_panel_sha256":canonical_sha256(descriptors),"selected_count":len(descriptors),"all_static_positive":True},
        "worlds":[dict(x) for x in WORLD_SPECS],
        "source_search_contract":{"ticks_max":SOURCE_SEARCH_TICKS,"initial_entities":INITIAL_ENTITIES,"max_entities":MAX_ENTITIES,"thought_event_capacity":THOUGHT_EVENT_CAPACITY,"thought_event_retention_ticks":THOUGHT_EVENT_RETENTION_TICKS,"inherit_structure_on_birth":True,"mutation_evolution_enabled":False,"sampled_policy_decision_eligibility_schema":POLICY_DECISION_ELIGIBILITY_SCHEMA,"feedback_plasticity_eligibility_source_schema":FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,"first_write_observer":FIRST_WRITE_OBSERVER,"generation_requirement":GENERATION_REQUIREMENT,"anchor_tie_break":ANCHOR_TIE_BREAK,"owner_lifetime_first_persistent_write_only":True,"quantized_nonpersistent_is_not_write":True,"predeath_capture":True,"no_survivor_skip":True},
        "branch_contract":{"treated_owner_count":1,"trusted_clone_exact":True,"scoped_neutralization":True,"future_learning_enabled_both_branches":True,"preintent_projection_schema":PREINTENT_PROJECTION_SCHEMA,"post_intervention_ticks":POST_INTERVENTION_TICKS,"fixed_horizon_not_outcome_tuned":True,"stop_on_first_sampled_action_or_canonical_intent_divergence":True,"no_horizon_extension_after_no_action":True,"categorical_sampling_trace_exact_runtime_kernel":True,"categorical_sampling_trace_observation_only":True,"policy_trace_layer_order":list(TRACE_LAYER_ORDER),"microstep_candidate_identity_summary_observation_only":True,"same_owner_B2_preserved_for_future_selection":True},
        "diagnostic_contract":{"primary_endpoint":"first sampled Action or canonical intent divergence within 16 post-intervention ticks","first_policy_layer_retained_as_upstream_context":True,"treated_vs_cross_owner_action_first_reported":True,"bounded_no_action_status":"COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON","bounded_no_action_is_not_selection_negative":True,"no_selection_gate":True,"no_fitness_or_reproduction_endpoint":True,"no_cross_owner_divergence_auto_mediation":True,"fail_closed_invalid_statuses":list(TRACE_INVALID_STATUSES)+["TRACE_TICK_OFFSET_DRIFT","TRACE_WINDOW_ENDED_BEFORE_HORIZON_WITHOUT_ACTION_DIVERGENCE"],"no_opportunity_is_censor_not_negative":True},
        "execution_contract":{"world_process_isolation":True,"world_count":len(WORLD_SPECS),"max_workers_allowed":[0,16],"worker_count_scientific_identity":False,"single_use_result_root":True,"runner_scientific_assessment":False,"independent_raw_only_assessment":True,"single_use_assessment":True,"mechanical_completeness_before_assessment":{"final_worlds":len(WORLD_SPECS),"observation_reports":len(WORLD_SPECS),"world_manifests":len(WORLD_SPECS),"partials":0}},
        "operational_transport_contract":{"launcher":"setsid -f bash -lc","outer_stdin":"/dev/null","outer_stdout_redirect_required":True,"outer_stderr_redirect_required":True,"controller_pid_sentinel":True,"controller_rc_sentinel":True,"independent_short_polling_only":True,"session_observe_for_controller_forbidden":True,"transport_scientific_identity":False},
        "artifact_contract":{"result_subdir":RESULT_SUBDIR,"result_root_policy":"project-external","partial_prefix":"_partial_","panel_report":"panel_report.json","artifact_manifest":"artifact_manifest.json"},
        "fresh_seed_audit":audit,
        "lineage_regressions":{"v3_key_helper_ast_exact_to_v2_count":14,"v2_science_protocol_exact":True,"shared_runtime_change":False},
        "mechanical_preflight":{"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":27,"static_candidate_positive_total":int(total),"selected_static_unique_count":len(set(hashes)),"shared_runtime_change":False},
        "source_identity":[{"path":p,"sha256":file_sha256(project/p)} for p in source_paths],
        "claim_boundary":"Bounded Action/intent manifestation diagnostic only. It may locate the first sampled Action or canonical-intent divergence within the frozen 16-tick window and report treated versus cross-owner first; it cannot qualify Selection, reinterpret cross-owner divergence as mediation, admit latent ownership, extend the horizon, or promote a baseline.",
    }
    return {**unsigned,"canonical_sha256":canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    data=json.loads(target.read_text(encoding="utf-8")); canonical=data.get("canonical_sha256"); unsigned=dict(data); unsigned.pop("canonical_sha256",None)
    if data.get("schema")!=TARGET_SCHEMA or data.get("study_id")!=STUDY_ID: raise ValueError("target schema/study mismatch")
    if canonical_sha256(unsigned)!=canonical: raise ValueError("target canonical identity mismatch")
    for item in data.get("source_identity",[]):
        path=project/item["path"]
        if not path.is_file() or file_sha256(path)!=item["sha256"]: raise ValueError(f"target source identity drift: {item['path']}")
    if [int(x["world_seed"]) for x in data["worlds"]]!=list(WORLD_SEEDS): raise ValueError("target world seeds drift")
    return data


def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument("--write-target",type=Path); p.add_argument("--verify-target",type=Path); a=p.parse_args()
    if a.write_target is not None:
        if a.write_target.exists(): raise FileExistsError("target already exists; immutable once frozen")
        payload=build_target(project=PROJECT); a.write_target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"canonical_sha256":payload["canonical_sha256"],"file_sha256":file_sha256(a.write_target),"source_identity_count":len(payload["source_identity"])},ensure_ascii=False))
    elif a.verify_target is not None:
        payload=verify_target(project=PROJECT,target=a.verify_target); print(json.dumps({"canonical_sha256":payload["canonical_sha256"],"file_sha256":file_sha256(a.verify_target),"source_identity_count":len(payload["source_identity"])},ensure_ascii=False))
    else: p.error("one target action is required")

if __name__=="__main__": main()
