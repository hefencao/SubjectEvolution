"""Run one fresh source-search world and a bounded multi-tick learned/neutral action trace."""
from __future__ import annotations

import argparse
import copy
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
PARENT_DIR = PROJECT / "studies/d1z_subject_vm_sampled_policy_selection_integrated_v2"
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

from se.backend import to_numpy
from se.runtime.sim import Simulation
from contract import (
    ASSIGNMENT_SEEDS, GENERATION_REQUIREMENT, INITIAL_ENTITIES, MAX_ENTITIES,
    POLICY_DECISION_ELIGIBILITY_SCHEMA, FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,
    POST_INTERVENTION_TICKS, RAW_SCHEMA, RESULT_SUBDIR, SOURCE_SEARCH_TICKS,
    STUDY_ID, THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS,
    TRACE_LAYER_ORDER, assignment_indices, canonical_sha256, materialize_structure_arrays,
    selected_structure_descriptors, trace_tick_diagnostic, verify_target, world_spec,
)

# Load the frozen v0.360 observer ancestry under its own contract namespace.
def _load_parent() -> Any:
    cpath = PARENT_DIR / "contract.py"
    cspec = importlib.util.spec_from_file_location("policy_phase_trace_parent_contract", cpath)
    if cspec is None or cspec.loader is None:
        raise RuntimeError("cannot load parent contract")
    parent_contract = importlib.util.module_from_spec(cspec); cspec.loader.exec_module(parent_contract)
    rpath = PARENT_DIR / "run_probe.py"
    rspec = importlib.util.spec_from_file_location("policy_phase_trace_parent_probe", rpath)
    if rspec is None or rspec.loader is None:
        raise RuntimeError("cannot load parent probe")
    module = importlib.util.module_from_spec(rspec)
    previous = sys.modules.get("contract")
    sys.modules["contract"] = parent_contract
    sys.path.insert(0, str(PARENT_DIR))
    try:
        rspec.loader.exec_module(module)
    finally:
        sys.path.remove(str(PARENT_DIR))
        if previous is None:
            sys.modules.pop("contract", None)
        else:
            sys.modules["contract"] = previous
    return module

PARENT = _load_parent()


def _jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray): return value.tolist()
    if isinstance(value, np.generic): return value.item()
    if isinstance(value, dict): return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [_jsonable(v) for v in value]
    return value


def _owner_key(entity_id: int, subject_id: int) -> str:
    return f"{int(entity_id)}:{int(subject_id)}"


def _subject_config() -> Any:
    cfg = PARENT._subject_config()
    if cfg.eligibility.policy_decision_schema != POLICY_DECISION_ELIGIBILITY_SCHEMA:
        raise RuntimeError("sampled-policy decision eligibility schema drift")
    if cfg.feedback_plasticity.eligibility_source_schema != FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA:
        raise RuntimeError("sampled-policy feedback-plasticity source drift")
    return cfg


def _install_panel(source: Simulation, assignment_seed: int, descriptors: list[dict[str, Any]]) -> tuple[dict[str, int], dict[int, int], list[str], list[int]]:
    storage = source.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    arrays, hashes = materialize_structure_arrays(descriptors)
    initial = np.flatnonzero(source.entities.alive).astype(np.int32)
    if int(initial.size) != INITIAL_ENTITIES:
        raise RuntimeError("initial entity count drift")
    lineages = sorted(int(x) for x in source.entities.lineage_id[initial].tolist())
    rows_by_lineage = {int(source.entities.lineage_id[row]): int(row) for row in initial.tolist()}
    canonical_rows = np.asarray([rows_by_lineage[lineage] for lineage in lineages], dtype=np.int32)
    permutation = assignment_indices(assignment_seed)
    indices = np.asarray(permutation, dtype=np.int32)
    for field, values in arrays.items():
        getattr(storage, field)[canonical_rows] = values[indices]
    storage.validate_internal()
    if not all(PARENT.STATIC.static_affordance_record(storage, int(row))["static_policy_learning_affordance"] is True for row in canonical_rows.tolist()):
        raise RuntimeError("installed founder panel is not uniformly static-positive")
    treatment_by_lineage = {str(lineage): int(permutation[i]) for i, lineage in enumerate(lineages)}
    current_by_entity = {
        int(source.entities.entity_id[rows_by_lineage[lineage]]): int(treatment_by_lineage[str(lineage)])
        for lineage in lineages
    }
    return treatment_by_lineage, current_by_entity, hashes, permutation


def _extend_birth_structure_identity(source: Simulation, current_by_entity: dict[int, int]) -> None:
    allocation = source.last_birth_allocation
    if allocation is None or not allocation.size:
        return
    request = allocation.requests
    for index, child_row in enumerate(np.asarray(allocation.slots, dtype=np.int32).tolist()):
        parent_id = int(np.asarray(request.parent_entity_ids, dtype=np.uint64)[index])
        if parent_id not in current_by_entity:
            raise RuntimeError("newborn parent missing current structure identity")
        child_id = int(source.entities.entity_id[int(child_row)])
        current_by_entity[child_id] = int(current_by_entity[parent_id])


def _canonical_intent_map(sim: Simulation) -> dict[str, dict[str, Any]]:
    canonical, _ = PARENT._canonical_intents(sim)
    result: dict[str, dict[str, Any]] = {}
    for item in canonical:
        key = _owner_key(item["entity_id"], item["subject_id"])
        if key in result:
            raise RuntimeError("duplicate canonical intent owner")
        result[key] = {
            "final_action": int(item["final_action"]),
            "controller_kind": int(item["controller_kind"]),
            "target_index": int(item["target_index"]),
            "target_entity_id": int(item["target_entity_id"]),
            "direction_x": int(item["direction_x"]),
            "direction_y": int(item["direction_y"]),
            "argument_coordinates": item["argument_coordinates"],
            "argument_values": item["argument_values"],
        }
    return result


def _microstep_identity_by_owner(sim: Simulation, pre: dict[int, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    result = {_owner_key(v["entity_id"], v["subject_id"]): {"recall": None, "candidates": []} for v in pre.values()}
    runtime = sim.subject_vm
    selection = getattr(runtime, "last_thought_event_recall_selection", None)
    if selection is not None:
        rows = np.asarray(selection.rows, dtype=np.int32)
        selected = np.asarray(selection.selected, dtype=bool)
        event_ids = np.asarray(selection.event_ids, dtype=np.uint64)
        event_ticks = np.asarray(selection.event_ticks, dtype=np.int64)
        for i, row in enumerate(rows.tolist()):
            base = pre.get(int(row))
            if base is None: continue
            key = _owner_key(base["entity_id"], base["subject_id"])
            result[key]["recall"] = {"selected":bool(selected[i]),"event_id":int(event_ids[i]),"event_tick":int(event_ticks[i])}
    candidates = getattr(runtime, "last_emitted_action_candidates", None)
    if candidates is not None:
        batch = candidates.normalized()
        rows = np.asarray(batch.rows, dtype=np.int32)
        for i, row in enumerate(rows.tolist()):
            base = pre.get(int(row))
            if base is None: continue
            key = _owner_key(base["entity_id"], base["subject_id"])
            result[key]["candidates"].append({
                "cognition_ordinal":int(np.asarray(batch.cognition_ordinals)[i]),
                "action_id":int(np.asarray(batch.action_ids)[i]),
                "target_entity_id":int(np.asarray(batch.entity_reference_entity_ids)[i]),
                "entity_reference_slot":int(np.asarray(batch.entity_reference_slots)[i]),
            })
    for value in result.values():
        value["candidates"].sort(key=lambda x:(x["cognition_ordinal"],x["action_id"],x["target_entity_id"]))
    return result


def policy_phase_snapshot(sim: Simulation, pre: dict[int, dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], str]:
    decision = sim.last_policy_decision
    if decision is None or decision.features is None or decision.action_mask is None or decision.genetic_logits is None:
        raise RuntimeError("full CPU policy diagnostics required")
    trace = decision.categorical_sampling_trace
    if trace is None:
        raise RuntimeError("exact categorical sampling trace was not captured")
    active = np.asarray(sim.last_active, dtype=np.int32)
    if set(active.tolist()) != set(pre):
        raise RuntimeError("policy trace pre-step/last-active row alignment changed")
    features = np.asarray(to_numpy(decision.features), dtype=np.float32)
    genetic = np.asarray(to_numpy(decision.genetic_logits), dtype=np.float32)
    svm = None if decision.subject_vm_logits is None else np.asarray(to_numpy(decision.subject_vm_logits), dtype=np.float32)
    combined = np.asarray(to_numpy(decision.logits), dtype=np.float32)
    mask = np.asarray(to_numpy(decision.action_mask), dtype=bool)
    action = np.asarray(to_numpy(decision.action), dtype=np.int16)
    masked = np.asarray(to_numpy(trace.masked_logits), dtype=np.float64)
    probs = np.asarray(to_numpy(trace.probabilities), dtype=np.float64)
    cdf = np.asarray(to_numpy(trace.cumulative_probabilities), dtype=np.float64)
    draw = np.asarray(to_numpy(trace.uniform_draw), dtype=np.float64)
    key_values = np.asarray(to_numpy(trace.random_key), dtype=np.uint64)
    draw_index_raw = np.asarray(to_numpy(trace.draw_index), dtype=np.uint64)
    draw_indices = np.full(active.size, int(draw_index_raw.item()), dtype=np.uint64) if draw_index_raw.ndim == 0 else draw_index_raw.reshape(-1)
    intent_map = _canonical_intent_map(sim)
    micro = _microstep_identity_by_owner(sim, pre)
    result: dict[str, dict[str, Any]] = {}
    for i, row in enumerate(active.tolist()):
        base = pre[int(row)]; owner = _owner_key(base["entity_id"], base["subject_id"])
        masked_row = [float(masked[i,j]) if bool(mask[i,j]) else None for j in range(mask.shape[1])]
        result[owner] = {
            "entity_id":int(base["entity_id"]),"subject_id":int(base["subject_id"]),"world_row":int(row),
            "policy_features":features[i].tolist(),"genetic_logits":genetic[i].tolist(),
            "subject_vm_logits":None if svm is None else svm[i].tolist(),"combined_logits":combined[i].tolist(),
            "action_mask":mask[i].tolist(),"masked_logits":masked_row,"probabilities":probs[i].tolist(),"cumulative_probabilities":cdf[i].tolist(),
            "random_context":{"run_seed":int(sim.cfg.run.seed),"tick":int(sim.tick)-1,"phase":int(trace.phase),"stream":int(trace.stream)},
            "random_key_uint64":int(key_values[i]),"uniform_draw":float(draw[i]),"draw_index":int(draw_indices[i]),
            "sampled_action":int(action[i]),"canonical_intent":intent_map.get(owner),
            "microstep_identity_summary":micro.get(owner,{"recall":None,"candidates":[]}),
        }
    global_micro = _jsonable(getattr(runtime := sim.subject_vm, "last_cognitive_microstep_trace", None))
    return result, canonical_sha256(global_micro)


def _safe_close_observation(sim: Simulation | None) -> None:
    if sim is None: return
    try:
        sim._close_observation_outputs()
    except Exception:
        # If no writer was enabled, ordinary close is still safe; preserve real writer errors.
        if getattr(sim, "_categorical_sampling_trace_writer", None) is not None:
            raise


def _trace_artifact_summary(sim: Simulation) -> dict[str, Any]:
    summary = getattr(sim, "_categorical_sampling_trace_summary", None)
    if summary is None:
        raise RuntimeError("categorical trace summary missing after close")
    return {
        "event_count":int(summary.event_count),"first_tick":summary.first_tick,"last_tick":summary.last_tick,
        "trace_path":Path(summary.trace_path).name,"trace_sha256":summary.trace_sha256,
        "manifest_path":Path(summary.manifest_path).name,"manifest_sha256":summary.manifest_sha256,
    }


def run_world(*, target: Path, result_root: Path, world_seed: int) -> dict[str, Any]:
    frozen = verify_target(project=PROJECT, target=target); spec = world_spec(world_seed)
    if result_root.name != RESULT_SUBDIR: raise ValueError("wrong result root")
    final=result_root/f"world_{world_seed}"; partial=result_root/f"_partial_world_{world_seed}"
    if final.exists() or partial.exists(): raise FileExistsError("world result exists; no rerun")
    result_root.mkdir(parents=True,exist_ok=True); partial.mkdir()
    source: Simulation|None=None; neutral: Simulation|None=None; observation_closed=False
    try:
        base=PARENT.BASE.load_config("configs/mvp_small.json"); subject=_subject_config()
        cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=int(world_seed),ticks=SOURCE_SEARCH_TICKS+POST_INTERVENTION_TICKS,metrics_period=SOURCE_SEARCH_TICKS+POST_INTERVENTION_TICKS+1,checkpoint_period=SOURCE_SEARCH_TICKS+POST_INTERVENTION_TICKS+1),subject_vm=subject)
        PARENT.BASE.validate_config(cfg); source=Simulation(cfg,partial/"source_run",backend="cpu")
        descriptors=[dict(x) for x in frozen["structure_panel"]["selected_descriptors"]]
        treatment,current,structure_hashes,permutation=_install_panel(source,int(spec["assignment_seed"]),descriptors)
        owner_seen: set[str]=set(); anchor=None; anchor_delta=None; anchor_capture=None
        for _ in range(SOURCE_SEARCH_TICKS):
            written,delta,capture=PARENT.step_with_predeath_write_capture(source,current_index_by_entity=current,treatment_by_lineage=treatment,panel_hashes=structure_hashes)
            _extend_birth_structure_identity(source,current)
            prior=set(owner_seen); candidates=[]
            for item in written:
                key=str(item["owner_key"])
                if key in prior or int(item["generation"])<GENERATION_REQUIREMENT: continue
                if item.get("structure_identity_exact_at_write") is not True: continue
                if not PARENT._all_written_owners_branchable(source,[item]): continue
                candidates.append(dict(item))
            owner_seen.update(str(item["owner_key"]) for item in written)
            if candidates:
                candidates.sort(key=lambda x:(int(x["entity_id"]),int(x["subject_id"])))
                anchor=candidates[0]; anchor_delta=delta; anchor_capture=capture; break
        if anchor is None:
            report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY","source_ticks_executed":int(source.tick),"anchor":None,"trace":None,"selection_qualification":False,"designer_fitness_or_reward":False,"latent_ownership_mechanism_used":False}
        else:
            source_sha=PARENT._full_semantic_sha(source); neutral=source.clone(partial/"neutral_run"); clone_exact=PARENT._full_semantic_sha(neutral)==source_sha
            PARENT.neutralize_treated_learned_state(neutral.subject_vm.storage,[anchor])
            scope_exact=PARENT.intervention_scope_exact(source.subject_vm.storage,neutral.subject_vm.storage,[anchor])
            masked_exact=PARENT._masked_full_sha(source)==PARENT._masked_full_sha(neutral)
            source_world=PARENT._preintent_world_body_sha(source); neutral_world=PARENT._preintent_world_body_sha(neutral); preworld_equal=source_world==neutral_world
            boundary={"treated_owner_key":str(anchor["owner_key"]),"treated_owner_count":1,"neutral_clone_exact_before_intervention":bool(clone_exact),"neutral_intervention_scope_exact":bool(scope_exact and masked_exact),"neutral_masked_post_intervention_matches_source":bool(masked_exact),"preintent_world_body_equal":bool(preworld_equal),"future_learning_enabled_both_branches":bool(subject.feedback_plasticity.enabled),"owner_generation_requirement":GENERATION_REQUIREMENT,"structure_identity_exact":bool(anchor.get("structure_identity_exact_at_write") is True)}
            if not all((clone_exact,scope_exact,masked_exact,preworld_equal,boundary["structure_identity_exact"])):
                report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"INVALID_BRANCH_BOUNDARY","source_ticks_executed":int(source.tick),"anchor":{"world_tick":int(source.tick),"write":{k:v for k,v in anchor.items() if k not in {"node","edge"}},"first_write_accounting_delta":anchor_delta,"write_capture_integrity":anchor_capture},"boundary":boundary,"trace":None,"selection_qualification":False,"designer_fitness_or_reward":False,"latent_ownership_mechanism_used":False}
            else:
                anchor_tick=int(source.tick)
                treated_owner_key=str(anchor["owner_key"])
                source.enable_categorical_sampling_trace(metadata={"study_id":STUDY_ID,"branch":"learned","world_seed":int(world_seed),"observation_only":True})
                neutral.enable_categorical_sampling_trace(metadata={"study_id":STUDY_ID,"branch":"neutral","world_seed":int(world_seed),"observation_only":True})
                records=[]; stop_reason="HORIZON_EXHAUSTED"; window_invalid_reason=None
                for tick_offset in range(POST_INTERVENTION_TICKS):
                    if PARENT._preintent_world_body_sha(source)!=PARENT._preintent_world_body_sha(neutral):
                        stop_reason="INVALID_TRACE_CONSISTENCY"
                        window_invalid_reason="PREINTENT_WORLD_DIVERGENCE_BEFORE_ACTION_DIVERGENCE"
                        break
                    source_pre=PARENT._pre_owner_snapshot(source); neutral_pre=PARENT._pre_owner_snapshot(neutral)
                    source.step(); neutral.step()
                    learned,learned_micro_sha=policy_phase_snapshot(source,source_pre)
                    neutral_snap,neutral_micro_sha=policy_phase_snapshot(neutral,neutral_pre)
                    record={
                        "tick_offset":int(tick_offset),
                        "world_tick":int(anchor_tick+tick_offset),
                        "learned":learned,
                        "neutral":neutral_snap,
                        "learned_cognitive_microstep_trace_sha256":learned_micro_sha,
                        "neutral_cognitive_microstep_trace_sha256":neutral_micro_sha,
                    }
                    records.append(record)
                    check=trace_tick_diagnostic(learned,neutral_snap,treated_owner_key=treated_owner_key)
                    if check["status"]=="INVALID_FAIL_CLOSED":
                        stop_reason="INVALID_TRACE_CONSISTENCY"
                        window_invalid_reason=str(check["invalid_reason"])
                        break
                    if check["action_divergent_owner_keys"]:
                        stop_reason="FIRST_ACTION_DIVERGENCE"
                        break
                _safe_close_observation(source); _safe_close_observation(neutral); observation_closed=True
                report={
                    "schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),
                    "raw_status":"TRACE_WINDOW_COMPLETE_ASSESSMENT_NOT_RUN","source_ticks_executed":anchor_tick,
                    "anchor":{"world_tick":anchor_tick,"write":{k:v for k,v in anchor.items() if k not in {"node","edge"}},"first_write_accounting_delta":anchor_delta,"write_capture_integrity":anchor_capture},
                    "boundary":boundary,
                    "trace_window":{"layer_order":list(TRACE_LAYER_ORDER),"horizon_ticks":POST_INTERVENTION_TICKS,"executed_post_intervention_ticks":len(records),"stop_reason":stop_reason,"window_invalid_reason":window_invalid_reason,"records":records,"learned_sampling_artifact":_trace_artifact_summary(source),"neutral_sampling_artifact":_trace_artifact_summary(neutral)},
                    "panel_assignment_indices":permutation,"selection_qualification":False,"designer_fitness_or_reward":False,"latent_ownership_mechanism_used":False,"correlated_mutation_mechanism_used":False,
                }
        report_path=partial/"observation_report.json"; report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        manifest={"schema":"se-subject-vm-bounded-action-trace-world-manifest-v3","study_id":STUDY_ID,"world_seed":int(world_seed),"raw_report":"observation_report.json","raw_report_sha256":hashlib.sha256(report_path.read_bytes()).hexdigest(),"scientific_assessment_performed":False}
        (partial/"world_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        result={"world_seed":int(world_seed),"status":"raw_world_complete_assessment_not_run","raw_status":report["raw_status"]}
    except BaseException:
        if not observation_closed:
            for sim in (source,neutral):
                if sim is not None and getattr(sim,"_categorical_sampling_trace_writer",None) is not None:
                    try: sim._close_observation_outputs()
                    except BaseException: pass
        try: PARENT.close_simulations(tuple(x for x in (source,neutral) if x is not None))
        except BaseException: pass
        raise
    PARENT.finalize_arm_directory(partial=partial,final=final,simulations=tuple(x for x in (source,neutral) if x is not None))
    return result


def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument("--target",required=True,type=Path); p.add_argument("--output-root",required=True,type=Path); p.add_argument("--world-seed",required=True,type=int); a=p.parse_args()
    print(json.dumps(run_world(target=a.target.resolve(),result_root=a.output_root.resolve(),world_seed=a.world_seed),ensure_ascii=False))

if __name__=="__main__": main()
