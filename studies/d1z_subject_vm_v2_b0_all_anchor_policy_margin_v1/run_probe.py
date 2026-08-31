"""Run one fresh first-B0 learned/neutral compact fixed-draw policy-margin world."""
from __future__ import annotations
import argparse, importlib.util, json, sys
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
PARENT_DIR=PROJECT/"studies/d1z_subject_vm_sampled_policy_selection_integrated_v4"
sys.path.insert(0,str(PROJECT/"src")); sys.path.insert(0,str(STUDY))
from se.runtime.sim import Simulation
from contract import (
    ANCHOR_TIE_BREAK, ASSIGNMENT_SEEDS, FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA, GENERATION_REQUIREMENT,
    INITIAL_ENTITIES, MAX_ENTITIES, POLICY_DECISION_ELIGIBILITY_SCHEMA, POST_INTERVENTION_TICKS, RAW_SCHEMA,
    RESULT_SUBDIR, SOURCE_SEARCH_TICKS, STUDY_ID, assignment_indices, materialize_structure_arrays,
    selected_structure_descriptors, verify_target, world_spec,
)

def _load_parent()->Any:
    cpath=PARENT_DIR/"contract.py"; cspec=importlib.util.spec_from_file_location("margin_parent_contract",cpath)
    if cspec is None or cspec.loader is None: raise RuntimeError("cannot load parent contract")
    pc=importlib.util.module_from_spec(cspec); cspec.loader.exec_module(pc)
    rpath=PARENT_DIR/"run_probe.py"; rspec=importlib.util.spec_from_file_location("margin_parent_probe",rpath)
    if rspec is None or rspec.loader is None: raise RuntimeError("cannot load parent probe")
    mod=importlib.util.module_from_spec(rspec); previous=sys.modules.get("contract"); sys.modules["contract"]=pc; sys.path.insert(0,str(PARENT_DIR))
    try: rspec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(PARENT_DIR))
        if previous is None: sys.modules.pop("contract",None)
        else: sys.modules["contract"]=previous
    return mod
PARENT=_load_parent()

def _validated_target_payload(*,target:Path,verifier=None)->dict[str,Any]:
    check=verify_target if verifier is None else verifier
    summary=check(project=PROJECT,target=target)
    payload=json.loads(target.read_text(encoding="utf-8"))
    if payload.get("study_id")!=STUDY_ID: raise ValueError("validated target study id drift")
    if payload.get("canonical_sha256")!=summary.get("target_sha256"): raise ValueError("validated target canonical identity mismatch")
    panel=payload.get("structure_panel") or {}
    if panel.get("selected_panel_sha256")!=summary.get("panel_sha256"): raise ValueError("validated target panel identity mismatch")
    if int(summary.get("world_count",-1))!=len(payload.get("worlds") or []): raise ValueError("validated target world count mismatch")
    return payload

def _owner_key(entity_id:int,subject_id:int)->str: return f"{int(entity_id)}:{int(subject_id)}"

def _subject_config()->Any:
    cfg=PARENT._subject_config()
    if cfg.eligibility.policy_decision_schema!=POLICY_DECISION_ELIGIBILITY_SCHEMA: raise RuntimeError("policy eligibility drift")
    if cfg.feedback_plasticity.eligibility_source_schema!=FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA: raise RuntimeError("feedback source drift")
    return cfg

def _install_panel(source:Simulation,assignment_seed:int,descriptors:list[dict[str,Any]])->tuple[dict[str,int],dict[int,int],list[str],list[int]]:
    storage=source.subject_vm.storage
    if storage is None: raise RuntimeError("SubjectVM storage required")
    arrays,hashes=materialize_structure_arrays(descriptors)
    initial=np.flatnonzero(source.entities.alive).astype(np.int32)
    if int(initial.size)!=INITIAL_ENTITIES: raise RuntimeError("initial entity count drift")
    lineages=sorted(int(x) for x in source.entities.lineage_id[initial].tolist())
    rows_by_lineage={int(source.entities.lineage_id[row]):int(row) for row in initial.tolist()}
    canonical_rows=np.asarray([rows_by_lineage[x] for x in lineages],dtype=np.int32)
    permutation=assignment_indices(assignment_seed); indices=np.asarray(permutation,dtype=np.int32)
    for field,values in arrays.items(): getattr(storage,field)[canonical_rows]=values[indices]
    storage.validate_internal()
    # v2 is a structural necessary floor; re-check after installation rather than only trusting descriptors.
    import contract as C
    if not all(C.AFF.static_affordance_v2_record(storage,int(row))["static_sampled_policy_causal_learning_affordance"] is True for row in canonical_rows.tolist()): raise RuntimeError("installed founder panel is not uniformly v2-positive")
    treatment={str(lineage):int(permutation[i]) for i,lineage in enumerate(lineages)}
    current={int(source.entities.entity_id[rows_by_lineage[lineage]]):int(treatment[str(lineage)]) for lineage in lineages}
    return treatment,current,hashes,permutation

def _extend_birth_structure_identity(source:Simulation,current:dict[int,int])->None:
    allocation=source.last_birth_allocation
    if allocation is None or not allocation.size:return
    request=allocation.requests
    for i,child_row in enumerate(np.asarray(allocation.slots,dtype=np.int32).tolist()):
        parent_id=int(np.asarray(request.parent_entity_ids,dtype=np.uint64)[i])
        if parent_id not in current: raise RuntimeError("newborn parent missing current structure identity")
        current[int(source.entities.entity_id[int(child_row)])]=int(current[parent_id])

def _compact_owner(snapshot:dict[str,Any],key:str)->dict[str,Any]:
    item=snapshot["owners"].get(key)
    if item is None: raise KeyError(key)
    if item.get("subject_vm_logits") is None: raise RuntimeError("treated owner SubjectVM logits unavailable")
    return {k:item[k] for k in (
        "entity_id","subject_id","world_row","subject_vm_logits","combined_logits","action_mask","probabilities","cumulative_probabilities",
        "random_key_uint64","uniform_draw","draw_index","sampled_action","recomputed_action","canonical_intent"
    )}

def _owner_sets(snapshot:dict[str,Any])->set[str]: return set(str(k) for k in snapshot.get("owners",{}))

def _divergent_owner_keys(learned:dict[str,Any],neutral:dict[str,Any],field:str)->list[str]:
    la,na=learned["owners"],neutral["owners"]
    if set(la)!=set(na): raise RuntimeError("owner cohort divergence")
    return [k for k in sorted(la) if not PARENT._sidecar_field_equal(la[k].get(field),na[k].get(field))]

def run_world(*,target:Path,result_root:Path,world_seed:int)->dict[str,Any]:
    frozen=_validated_target_payload(target=target); spec=world_spec(world_seed)
    if result_root.name!=RESULT_SUBDIR: raise ValueError("wrong result root")
    final=result_root/f"world_{world_seed}"; partial=result_root/f"_partial_world_{world_seed}"
    if final.exists() or partial.exists(): raise FileExistsError("world result exists; no rerun")
    result_root.mkdir(parents=True,exist_ok=True); partial.mkdir()
    source:Simulation|None=None; neutral:Simulation|None=None
    try:
        base=PARENT.BASE.load_config("configs/mvp_small.json"); subject=_subject_config()
        cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=int(world_seed),ticks=SOURCE_SEARCH_TICKS+POST_INTERVENTION_TICKS,metrics_period=SOURCE_SEARCH_TICKS+POST_INTERVENTION_TICKS+1,checkpoint_period=SOURCE_SEARCH_TICKS+POST_INTERVENTION_TICKS+1),subject_vm=subject)
        PARENT.BASE.validate_config(cfg); source=Simulation(cfg,partial/"source_run",backend="cpu")
        descriptors=[dict(x) for x in frozen["structure_panel"]["selected_descriptors"]]
        treatment,current,hashes,permutation=_install_panel(source,int(spec["assignment_seed"]),descriptors)
        owner_seen:set[str]=set(); anchor=None; anchor_delta=None; anchor_capture=None
        for _ in range(SOURCE_SEARCH_TICKS):
            written,delta,capture=PARENT.step_with_predeath_write_capture(source,current_index_by_entity=current,treatment_by_lineage=treatment,panel_hashes=hashes)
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
            report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY","source_ticks_executed":int(source.tick),"anchor":None,"trace_window":None,"selection_qualification":False}
        else:
            source_sha=PARENT._full_semantic_sha(source); neutral=source.clone(partial/"neutral_run"); clone_exact=PARENT._full_semantic_sha(neutral)==source_sha
            PARENT.neutralize_treated_learned_state(neutral.subject_vm.storage,[anchor])
            scope_exact=PARENT.intervention_scope_exact(source.subject_vm.storage,neutral.subject_vm.storage,[anchor]); masked_exact=PARENT._masked_full_sha(source)==PARENT._masked_full_sha(neutral)
            preworld_equal=PARENT._preintent_world_body_sha(source)==PARENT._preintent_world_body_sha(neutral)
            treated=str(anchor["owner_key"])
            boundary={"treated_owner_key":treated,"treated_owner_count":1,"neutral_clone_exact_before_intervention":bool(clone_exact),"neutral_intervention_scope_exact":bool(scope_exact and masked_exact),"neutral_masked_post_intervention_matches_source":bool(masked_exact),"preintent_world_body_equal":bool(preworld_equal),"future_learning_enabled_both_branches":bool(subject.feedback_plasticity.enabled),"owner_generation_requirement":GENERATION_REQUIREMENT,"structure_identity_exact":bool(anchor.get("structure_identity_exact_at_write") is True),"anchor_tie_break":ANCHOR_TIE_BREAK}
            if not all((clone_exact,scope_exact,masked_exact,preworld_equal,boundary["structure_identity_exact"])):
                report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"INVALID_BRANCH_BOUNDARY","source_ticks_executed":int(source.tick),"anchor":{"world_tick":int(source.tick),"write":{k:v for k,v in anchor.items() if k not in {"node","edge"}},"first_write_accounting_delta":anchor_delta,"write_capture_integrity":anchor_capture},"boundary":boundary,"trace_window":None,"selection_qualification":False}
            else:
                anchor_tick=int(source.tick); records=[]; stop_reason="HORIZON_EXHAUSTED"; invalid_reason=None
                for offset in range(POST_INTERVENTION_TICKS):
                    if PARENT._preintent_world_body_sha(source)!=PARENT._preintent_world_body_sha(neutral): invalid_reason="PREINTENT_WORLD_DIVERGENCE_BEFORE_ACTION_DIVERGENCE"; stop_reason="INVALID_TRACE_CONSISTENCY"; break
                    spre=PARENT._pre_owner_snapshot(source); npre=PARENT._pre_owner_snapshot(neutral)
                    skeys={_owner_key(v["entity_id"],v["subject_id"]) for v in spre.values()}; nkeys={_owner_key(v["entity_id"],v["subject_id"]) for v in npre.values()}
                    if skeys!=nkeys: invalid_reason="OWNER_COHORT_DIVERGENCE"; stop_reason="INVALID_TRACE_CONSISTENCY"; break
                    if treated not in skeys:
                        if offset==0: invalid_reason="TREATED_OWNER_MISSING_AT_OFFSET0"; stop_reason="INVALID_TRACE_CONSISTENCY"
                        else: stop_reason="TREATED_OWNER_LIFETIME_ENDED"
                        break
                    source.step(); neutral.step()
                    ls=PARENT._compact_policy_snapshot(source,spre); ns=PARENT._compact_policy_snapshot(neutral,npre)
                    if ls.get("observer_valid") is not True or ns.get("observer_valid") is not True: invalid_reason="OBSERVER_RECOMPUTED_ACTION_MISMATCH"; stop_reason="INVALID_TRACE_CONSISTENCY"; break
                    if _owner_sets(ls)!=_owner_sets(ns): invalid_reason="OWNER_COHORT_DIVERGENCE"; stop_reason="INVALID_TRACE_CONSISTENCY"; break
                    if int(ls["owners"][treated]["random_key_uint64"])!=int(ns["owners"][treated]["random_key_uint64"]) or float(ls["owners"][treated]["uniform_draw"])!=float(ns["owners"][treated]["uniform_draw"]): invalid_reason="TREATED_OWNER_RANDOM_IDENTITY_DIVERGENCE"; stop_reason="INVALID_TRACE_CONSISTENCY"; break
                    diff=PARENT._earliest_policy_difference(ls,ns)
                    if diff is not None and diff.get("invalid_reason"): invalid_reason=str(diff["invalid_reason"]); stop_reason="INVALID_TRACE_CONSISTENCY"; break
                    action_keys=_divergent_owner_keys(ls,ns,"sampled_action"); intent_keys=_divergent_owner_keys(ls,ns,"canonical_intent")
                    records.append({"tick_offset":int(offset),"world_tick":int(anchor_tick+offset),"treated_owner_key":treated,"learned":_compact_owner(ls,treated),"neutral":_compact_owner(ns,treated),"earliest_policy_difference":None if diff is None else {"layer":str(diff["layer"]),"owner_keys":list(diff["owner_keys"]),"treated_owner_overlap":[treated] if treated in diff["owner_keys"] else []},"action_divergent_owner_keys":action_keys,"intent_divergent_owner_keys":intent_keys,"all_owner_recomputed_action_exact":True})
                    if action_keys or intent_keys: stop_reason="FIRST_ACTION_OR_INTENT_DIVERGENCE"; break
                report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"TRACE_WINDOW_COMPLETE_ASSESSMENT_NOT_RUN","source_ticks_executed":anchor_tick,"anchor":{"world_tick":anchor_tick,"write":{k:v for k,v in anchor.items() if k not in {"node","edge"}},"first_write_accounting_delta":anchor_delta,"write_capture_integrity":anchor_capture},"boundary":boundary,"trace_window":{"horizon_ticks":POST_INTERVENTION_TICKS,"executed_post_intervention_ticks":len(records),"stop_reason":stop_reason,"window_invalid_reason":invalid_reason,"records":records},"panel_assignment_indices":permutation,"selection_qualification":False,"designer_fitness_or_reward":False,"latent_ownership_mechanism_used":False,"correlated_mutation_mechanism_used":False}
        rp=partial/"observation_report.json"; rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
        import hashlib
        manifest={"schema":"se-subject-vm-v2-b0-all-anchor-policy-margin-world-manifest-v1","study_id":STUDY_ID,"world_seed":int(world_seed),"raw_report":"observation_report.json","raw_report_sha256":hashlib.sha256(rp.read_bytes()).hexdigest(),"scientific_assessment_performed":False}
        (partial/"world_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
        result={"world_seed":int(world_seed),"status":"raw_world_complete_assessment_not_run","raw_status":report["raw_status"]}
    except BaseException:
        try:PARENT.close_simulations(tuple(x for x in (source,neutral) if x is not None))
        except BaseException:pass
        raise
    PARENT.finalize_arm_directory(partial=partial,final=final,simulations=tuple(x for x in (source,neutral) if x is not None))
    return result

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--result-root',required=True,type=Path); p.add_argument('--world-seed',required=True,type=int); a=p.parse_args(); print(json.dumps(run_world(target=a.target.resolve(),result_root=a.result_root.resolve(),world_seed=int(a.world_seed)),ensure_ascii=False))
if __name__=='__main__':main()
