"""Run one fresh compact first-write locus/policy-gain world; observer-only instrumentation."""
from __future__ import annotations
import argparse, importlib.util, json, sys
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
MARGIN_DIR=PROJECT/"studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v2"
sys.path.insert(0,str(PROJECT/"src")); sys.path.insert(0,str(STUDY))
from se.runtime.sim import Simulation
from contract import (
    ANCHOR_TIE_BREAK, FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA, FUTURE_POLICY_ACTIVATIONS,
    GENERATION_REQUIREMENT, INITIAL_ENTITIES, MAX_ENTITIES, POLICY_DECISION_ELIGIBILITY_SCHEMA,
    RAW_SCHEMA, RESULT_SUBDIR, SOURCE_SEARCH_TICKS, STUDY_ID, assignment_indices, compact_margin_metrics,
    materialize_structure_arrays, verify_target, world_spec,
)

def _load_margin()->Any:
    path_before=list(sys.path)
    previous=sys.modules.get("contract")
    try:
        cpath=MARGIN_DIR/"contract.py"; cspec=importlib.util.spec_from_file_location("write_locus_margin_contract",cpath)
        if cspec is None or cspec.loader is None: raise RuntimeError("cannot load margin contract")
        mc=importlib.util.module_from_spec(cspec); cspec.loader.exec_module(mc)
        rpath=MARGIN_DIR/"run_probe.py"; rspec=importlib.util.spec_from_file_location("write_locus_margin_probe",rpath)
        if rspec is None or rspec.loader is None: raise RuntimeError("cannot load margin probe")
        mod=importlib.util.module_from_spec(rspec); sys.modules["contract"]=mc; sys.path.insert(0,str(MARGIN_DIR)); rspec.loader.exec_module(mod)
        return mod
    finally:
        sys.path[:]=path_before
        if previous is None: sys.modules.pop("contract",None)
        else: sys.modules["contract"]=previous
MARGIN=_load_margin(); BASE=MARGIN.PARENT

def _validated_target_payload(*,target:Path,verifier=None)->dict[str,Any]:
    check=verify_target if verifier is None else verifier
    summary=check(project=PROJECT,target=target); payload=json.loads(target.read_text(encoding="utf-8"))
    if payload.get("study_id")!=STUDY_ID: raise ValueError("validated target study id drift")
    if payload.get("canonical_sha256")!=summary.get("target_sha256"): raise ValueError("validated target canonical identity mismatch")
    panel=payload.get("structure_panel") or {}
    if panel.get("selected_panel_sha256")!=summary.get("panel_sha256"): raise ValueError("validated target panel identity mismatch")
    if int(summary.get("world_count",-1))!=len(payload.get("worlds") or []): raise ValueError("validated target world count mismatch")
    return payload

def _owner_key(entity_id:int,subject_id:int)->str: return f"{int(entity_id)}:{int(subject_id)}"

def _subject_config()->Any:
    cfg=MARGIN._subject_config()
    if cfg.eligibility.policy_decision_schema!=POLICY_DECISION_ELIGIBILITY_SCHEMA: raise RuntimeError("policy eligibility drift")
    if cfg.feedback_plasticity.eligibility_source_schema!=FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA: raise RuntimeError("feedback source drift")
    if cfg.eligibility.temporal_basis_schema!="single-exponential-scalar-v1": raise RuntimeError("temporal basis drift")
    if float(cfg.feedback_plasticity.step_scale)!=0.1: raise RuntimeError("step scale drift")
    if cfg.eligibility.canonical_decision_ancestry_carrier_schema!="disabled": raise RuntimeError("canonical ancestry carrier must remain disabled")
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
    import contract as C
    if not all(C.AFF.static_affordance_v2_record(storage,int(row))["static_sampled_policy_causal_learning_affordance"] is True for row in canonical_rows.tolist()): raise RuntimeError("installed founder panel is not uniformly v2-positive")
    treatment={str(lineage):int(permutation[i]) for i,lineage in enumerate(lineages)}
    current={int(source.entities.entity_id[rows_by_lineage[lineage]]):int(treatment[str(lineage)]) for lineage in lineages}
    return treatment,current,hashes,permutation

def _extend_birth_structure_identity(source:Simulation,current:dict[int,int])->None:
    MARGIN._extend_birth_structure_identity(source,current)

def _copy_mark(value:np.ndarray)->np.ndarray:
    return np.asarray(value,dtype=np.float64).copy()

def _locus_metadata(storage:Any,row:int,kind:str,index:int)->dict[str,Any]:
    if kind=="node":
        return {
          "kind":"node","index":int(index),"stable_id":int(storage.node_id[row,index]),
          "activation_period":int(storage.node_activation_period[row,index]),"activation_phase":int(storage.node_activation_phase[row,index]),
          "output_port":int(storage.node_output_port[row,index]),"output_gate":float(storage.node_output_gate[row,index]),
          "eligibility_gate":float(storage.node_eligibility_gate[row,index]),"operator_id":int(storage.node_operator_id[row,index]),
        }
    return {
      "kind":"edge","index":int(index),"stable_id":int(storage.edge_id[row,index]),
      "source_index":int(storage.edge_source[row,index]),"target_index":int(storage.edge_target[row,index]),
      "source_node_id":int(storage.node_id[row,int(storage.edge_source[row,index])]),"target_node_id":int(storage.node_id[row,int(storage.edge_target[row,index])]),
      "delay":int(storage.edge_delay[row,index]),"phase_mask":int(storage.edge_phase_mask[row,index]),
      "base_forward_gate":float(storage.edge_forward_gate[row,index]),"eligibility_gate":float(storage.edge_eligibility_gate[row,index]),
    }

def _update_latest_nonzero_marks(latest_marks:dict[str,dict[str,Any]],key:str,*,tick:int,sampled_action:int,node_delta:np.ndarray,edge_delta:np.ndarray,mark_abs_sum:float|None,score_abs_sum:float|None)->None:
    node=np.asarray(node_delta,dtype=np.float64); edge=np.asarray(edge_delta,dtype=np.float64)
    entry=latest_marks.get(key)
    if entry is None:
        entry={
          "node_latest_nonzero_mark":np.zeros_like(node),"edge_latest_nonzero_mark":np.zeros_like(edge),
          "node_latest_nonzero_tick":np.full(node.shape,-1,dtype=np.int64),"edge_latest_nonzero_tick":np.full(edge.shape,-1,dtype=np.int64),
          "node_latest_nonzero_action":np.full(node.shape,-1,dtype=np.int16),"edge_latest_nonzero_action":np.full(edge.shape,-1,dtype=np.int16),
        }
        latest_marks[key]=entry
    if np.asarray(entry["node_latest_nonzero_mark"]).shape!=node.shape or np.asarray(entry["edge_latest_nonzero_mark"]).shape!=edge.shape: raise RuntimeError("latest nonzero policy mark shape drift")
    nmask=node!=0.0; emask=edge!=0.0
    entry["node_latest_nonzero_mark"][nmask]=node[nmask]; entry["node_latest_nonzero_tick"][nmask]=int(tick); entry["node_latest_nonzero_action"][nmask]=int(sampled_action)
    entry["edge_latest_nonzero_mark"][emask]=edge[emask]; entry["edge_latest_nonzero_tick"][emask]=int(tick); entry["edge_latest_nonzero_action"][emask]=int(sampled_action)
    entry["last_commit_tick"]=int(tick); entry["last_commit_action"]=int(sampled_action); entry["last_commit_mark_abs_sum"]=mark_abs_sum; entry["last_commit_score_abs_sum"]=score_abs_sum

def _latest_component(latest:dict[str,Any]|None,kind:str,index:int,write_tick:int,decay:float,max_age:int)->tuple[float|None,float|None,int|None,int|None,int|None]:
    if latest is None: return None,None,None,None,None
    ticks=np.asarray(latest[f"{kind}_latest_nonzero_tick"],dtype=np.int64); tick=int(ticks[index])
    if tick<0: return None,None,None,None,None
    elapsed=int(write_tick-tick)
    if elapsed<0: raise RuntimeError("latest nonzero policy mark is from the future")
    raw=float(np.asarray(latest[f"{kind}_latest_nonzero_mark"],dtype=np.float64)[index]); action=int(np.asarray(latest[f"{kind}_latest_nonzero_action"],dtype=np.int16)[index])
    decayed=0.0 if elapsed>max_age else raw*(float(decay)**elapsed)
    return raw,float(decayed),tick,elapsed,action

def _enrich_writer(storage:Any,writer:dict[str,Any],batch:Any,batch_index:int,latest_marks:dict[str,dict[str,Any]],write_tick:int)->dict[str,Any]:
    row=BASE._find_owner_row(storage,int(writer["entity_id"]),int(writer["subject_id"]))
    if row is None: raise RuntimeError("writer owner vanished inside activation")
    pre_node=np.asarray(writer["node"],dtype=np.float64); pre_edge=np.asarray(writer["edge"],dtype=np.float64)
    post_node=np.asarray(storage.node_learned_bias_delta[row],dtype=np.float64); post_edge=np.asarray(storage.edge_learned_forward_gate_delta[row],dtype=np.float64)
    nd=post_node-pre_node; ed=post_edge-pre_edge
    ni=np.flatnonzero(nd!=0.0).astype(np.int32); ei=np.flatnonzero(ed!=0.0).astype(np.int32)
    if int(ni.size)!=int(writer["updated_nodes"]) or int(ei.size)!=int(writer["updated_edges"]): raise RuntimeError("persistent locus count drift")
    aggregate_node=np.asarray(storage.node_policy_eligibility_value[row],dtype=np.float64)
    aggregate_edge=np.asarray(storage.edge_policy_eligibility_value[row],dtype=np.float64)
    age_node=np.asarray(storage.node_policy_eligibility_age[row],dtype=np.int64); age_edge=np.asarray(storage.edge_policy_eligibility_age[row],dtype=np.int64)
    latest=latest_marks.get(str(writer["owner_key"])); cfg=storage.cfg.eligibility; modulation=float(np.asarray(batch.modulation,dtype=np.float64)[batch_index])
    loci=[]
    for kind,indices,deltas,aggregate,ages in (("node",ni,nd,aggregate_node,age_node),("edge",ei,ed,aggregate_edge,age_edge)):
        for index in indices.tolist():
            raw,decayed,ltick,elapsed,laction=_latest_component(latest,kind,index,write_tick,float(cfg.decay),int(cfg.max_age_ticks))
            agg=float(aggregate[index]); delta=float(deltas[index]); proposal=agg*modulation*float(storage.cfg.feedback_plasticity.step_scale)
            item=_locus_metadata(storage,row,kind,index)
            item.update({
              "persistent_delta":delta,"abs_persistent_delta":abs(delta),"write_time_aggregate_policy_eligibility":agg,
              "write_time_aggregate_policy_age":int(ages[index]),"feedback_modulation":modulation,"raw_unclipped_update_proposal":float(proposal),
              "latest_nonzero_policy_net_mark":raw,"latest_nonzero_policy_mark_tick":ltick,"latest_nonzero_policy_mark_action":laction,"latest_nonzero_policy_mark_elapsed_ticks":elapsed,"latest_nonzero_policy_mark_decayed_to_write":decayed,
              "history_residual_after_latest_nonzero":None if decayed is None else float(agg-decayed),
            })
            loci.append(item)
    abs_agg=sum(abs(float(x["write_time_aggregate_policy_eligibility"])) for x in loci)
    abs_latest=sum(abs(float(x["latest_nonzero_policy_mark_decayed_to_write"])) for x in loci if x["latest_nonzero_policy_mark_decayed_to_write"] is not None)
    abs_res=sum(abs(float(x["history_residual_after_latest_nonzero"])) for x in loci if x["history_residual_after_latest_nonzero"] is not None)
    return {
      "write_tick":int(write_tick),"feedback_modulation":modulation,"changed_locus_count":len(loci),"changed_loci":loci,
      "changed_locus_aggregate_policy_l1":float(abs_agg),"changed_locus_latest_nonzero_decayed_policy_l1":float(abs_latest),"changed_locus_history_residual_after_latest_nonzero_l1":float(abs_res),
      "last_policy_commit":None if latest is None else {k:latest.get(k) for k in ("last_commit_tick","last_commit_action","last_commit_mark_abs_sum","last_commit_score_abs_sum")},
    }

def step_with_write_locus_capture(sim:Any,*,current_index_by_entity:dict[int,int],treatment_by_lineage:dict[str,int],panel_hashes:list[str],latest_marks:dict[str,dict[str,Any]])->tuple[list[dict[str,Any]],dict[str,Any],dict[str,Any]]:
    storage=sim.subject_vm.storage
    if storage is None: raise RuntimeError("SubjectVM storage required")
    original_exec=BASE.subject_vm_runtime_module.execute_activation
    runtime_cls=type(sim.subject_vm); original_commit=runtime_cls.commit_policy_decision_eligibility
    accounting_before=BASE._feedback_plasticity_accounting_snapshot(sim)
    writers=[]; quantized=[]; batch_summary=None; ordinary_calls=0; internal_calls=0; enriched_by_owner={}

    def wrapped_exec(exec_storage:Any,*args:Any,**kwargs:Any)->Any:
        nonlocal ordinary_calls,internal_calls,batch_summary
        if exec_storage is not storage: return original_exec(exec_storage,*args,**kwargs)
        if "enable_feedback_plasticity_writes" not in kwargs: raise RuntimeError("execute_activation omitted explicit write mode")
        writes_enabled=bool(kwargs["enable_feedback_plasticity_writes"]); rows=np.asarray(kwargs.get("rows"),dtype=np.int32); pre=None
        if writes_enabled:
            ordinary_calls+=1
            if ordinary_calls>1: raise RuntimeError("multiple ordinary feedback activations in one tick")
            pre=BASE._capture_activation_prestate(sim,exec_storage,rows,current_index_by_entity=current_index_by_entity,treatment_by_lineage=treatment_by_lineage,panel_hashes=panel_hashes)
        else: internal_calls+=1
        result=original_exec(exec_storage,*args,**kwargs); batch=result.feedback_plasticity
        if not writes_enabled:
            if batch is not None: raise RuntimeError("internal activation produced feedback batch")
            return result
        if batch is None or pre is None: raise RuntimeError("ordinary activation lacks feedback batch")
        current_writers,current_quantized,current_summary=BASE._capture_persistent_writers_from_returned_batch(exec_storage,pre,batch)
        batch_rows=np.asarray(batch.rows,dtype=np.int32)
        for item in current_writers:
            row=BASE._find_owner_row(exec_storage,int(item["entity_id"]),int(item["subject_id"]))
            if row is None: raise RuntimeError("writer row missing")
            pos=np.flatnonzero(batch_rows==int(row))
            if pos.size!=1: raise RuntimeError("writer batch row not unique")
            obs=_enrich_writer(exec_storage,item,batch,int(pos[0]),latest_marks,int(batch.tick)); item["write_locus_observer"]=obs; enriched_by_owner[str(item["owner_key"])]=obs
        writers.extend(current_writers); quantized.extend(current_quantized); batch_summary=current_summary
        return result

    def wrapped_commit(runtime_self:Any,*args:Any,**kwargs:Any)->Any:
        if runtime_self is not sim.subject_vm: return original_commit(runtime_self,*args,**kwargs)
        rows=np.asarray(kwargs.get("rows"),dtype=np.int32); tick=int(kwargs.get("tick")); actions=np.asarray(kwargs.get("sampled_actions"),dtype=np.int16)
        before_node=np.asarray(storage.node_policy_eligibility_value[rows],dtype=np.float64).copy(); before_edge=np.asarray(storage.edge_policy_eligibility_value[rows],dtype=np.float64).copy()
        batch=original_commit(runtime_self,*args,**kwargs)
        after_node=np.asarray(storage.node_policy_eligibility_value[rows],dtype=np.float64); after_edge=np.asarray(storage.edge_policy_eligibility_value[rows],dtype=np.float64)
        node_delta=after_node-before_node; edge_delta=after_edge-before_edge
        for bi,row in enumerate(rows.tolist()):
            key=_owner_key(int(storage.owner_entity_id[row]),int(storage.owner_subject_id[row]))
            _update_latest_nonzero_marks(latest_marks,key,tick=tick,sampled_action=int(actions[bi]),node_delta=node_delta[bi],edge_delta=edge_delta[bi],mark_abs_sum=None if batch is None else float(np.asarray(batch.mark_abs_sum,dtype=np.float64)[bi]),score_abs_sum=None if batch is None else float(np.asarray(batch.score_abs_sum,dtype=np.float64)[bi]))
        return batch

    BASE.subject_vm_runtime_module.execute_activation=wrapped_exec; runtime_cls.commit_policy_decision_eligibility=wrapped_commit
    try: sim.step()
    finally:
        BASE.subject_vm_runtime_module.execute_activation=original_exec; runtime_cls.commit_policy_decision_eligibility=original_commit
    if ordinary_calls!=1 or batch_summary is None: raise RuntimeError("world tick did not expose one ordinary feedback batch")
    delta=BASE._feedback_plasticity_accounting_delta(accounting_before,BASE._feedback_plasticity_accounting_snapshot(sim))
    if not BASE.batch_accounting_coverage_exact(delta,batch_summary): raise RuntimeError("batch/accounting coverage mismatch")
    return writers,delta,{"ordinary_activation_calls":ordinary_calls,"internal_microstep_calls":internal_calls,"captured_persistent_writer_count":len(writers),"quantized_nonpersistent_update_count":len(quantized),"ordinary_batch_aggregate":batch_summary,"enriched_writer_count":len(enriched_by_owner),"capture_surface":"study-local policy-commit before/after marks + returned feedback batch + exact learned-array persistent locus diff"}

def _compact_report_anchor(anchor:dict[str,Any])->dict[str,Any]:
    return {k:v for k,v in anchor.items() if k not in {"node","edge"}}

def _add_next_policy_schedule(storage:Any,row:int,loci:list[dict[str,Any]],next_tick:int)->list[dict[str,Any]]:
    out=[]
    for item in loci:
        x=dict(item)
        if x["kind"]=="node": x["next_policy_due"]=bool(int(next_tick)%int(x["activation_period"])==0)
        else:
            target=int(x["target_index"]); period=int(storage.node_activation_period[row,target]); x["target_activation_period"]=period; x["target_activation_phase"]=int(storage.node_activation_phase[row,target]); x["target_due_next_policy"]=bool(int(next_tick)%period==0)
        out.append(x)
    return out

def _next_policy_summary(learned:dict[str,Any],neutral:dict[str,Any],write_l1:float)->dict[str,Any]:
    if learned["action_mask"]!=neutral["action_mask"]: raise RuntimeError("treated owner Action mask diverged before policy draw")
    metrics=compact_margin_metrics(learned,neutral); mask=np.asarray(learned["action_mask"],dtype=bool)
    sd=np.asarray(learned["subject_vm_logits"],dtype=np.float64)-np.asarray(neutral["subject_vm_logits"],dtype=np.float64)
    cd=np.asarray(learned["combined_logits"],dtype=np.float64)-np.asarray(neutral["combined_logits"],dtype=np.float64)
    nonzero=np.flatnonzero(sd!=0.0).astype(np.int32).tolist(); valid=[int(i) for i in nonzero if bool(mask[i])]; masked=[int(i) for i in nonzero if not bool(mask[i])]
    if not nonzero: exposure="ZERO_LOGIT"
    elif not valid: exposure="MASKED_ONLY"
    else: exposure="VALID_ACTION_SHIFT"
    max_valid=float(np.max(np.abs(cd[mask]))) if np.any(mask) else 0.0
    return {"exposure_class":exposure,"subject_vm_nonzero_ports":[int(x) for x in nonzero],"valid_shift_ports":valid,"masked_shift_ports":masked,"max_abs_valid_action_combined_logit_shift":max_valid,"valid_action_logit_gain_per_write_l1":None if write_l1<=0 else float(max_valid/write_l1),"max_abs_cdf_shift_per_write_l1":None if write_l1<=0 else float(metrics["max_abs_cdf_shift"]/write_l1),"margin_metrics":metrics}

def run_world(*,target:Path,result_root:Path,world_seed:int)->dict[str,Any]:
    frozen=_validated_target_payload(target=target); spec=world_spec(world_seed)
    if result_root.name!=RESULT_SUBDIR: raise ValueError("wrong result root")
    final=result_root/f"world_{world_seed}"; partial=result_root/f"_partial_world_{world_seed}"
    if final.exists() or partial.exists(): raise FileExistsError("world result exists; no rerun")
    result_root.mkdir(parents=True,exist_ok=True); partial.mkdir(); source=None; neutral=None
    try:
        base=BASE.BASE.load_config("configs/mvp_small.json"); subject=_subject_config()
        cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=int(world_seed),ticks=SOURCE_SEARCH_TICKS+FUTURE_POLICY_ACTIVATIONS,metrics_period=SOURCE_SEARCH_TICKS+FUTURE_POLICY_ACTIVATIONS+1,checkpoint_period=SOURCE_SEARCH_TICKS+FUTURE_POLICY_ACTIVATIONS+1),subject_vm=subject)
        BASE.BASE.validate_config(cfg); source=Simulation(cfg,partial/"source_run",backend="cpu")
        descriptors=[dict(x) for x in frozen["structure_panel"]["selected_descriptors"]]; treatment,current,hashes,permutation=_install_panel(source,int(spec["assignment_seed"]),descriptors)
        owner_seen=set(); latest_marks={}; anchor=None; anchor_delta=None; anchor_capture=None
        for _ in range(SOURCE_SEARCH_TICKS):
            written,delta,capture=step_with_write_locus_capture(source,current_index_by_entity=current,treatment_by_lineage=treatment,panel_hashes=hashes,latest_marks=latest_marks)
            _extend_birth_structure_identity(source,current); prior=set(owner_seen); candidates=[]
            for item in written:
                key=str(item["owner_key"])
                if key in prior or int(item["generation"])<GENERATION_REQUIREMENT: continue
                if item.get("structure_identity_exact_at_write") is not True or not BASE._all_written_owners_branchable(source,[item]): continue
                if "write_locus_observer" not in item: raise RuntimeError("persistent writer lacks locus observer")
                candidates.append(dict(item))
            owner_seen.update(str(item["owner_key"]) for item in written)
            if candidates:
                candidates.sort(key=lambda x:(int(x["entity_id"]),int(x["subject_id"]))); anchor=candidates[0]; anchor_delta=delta; anchor_capture=capture; break
        if anchor is None:
            report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY","source_ticks_executed":int(source.tick),"anchor":None,"next_policy":None,"selection_qualification":False}
        else:
            source_sha=BASE._full_semantic_sha(source); neutral=source.clone(partial/"neutral_run"); clone_exact=BASE._full_semantic_sha(neutral)==source_sha
            BASE.neutralize_treated_learned_state(neutral.subject_vm.storage,[anchor]); scope_exact=BASE.intervention_scope_exact(source.subject_vm.storage,neutral.subject_vm.storage,[anchor]); masked_exact=BASE._masked_full_sha(source)==BASE._masked_full_sha(neutral); preworld_equal=BASE._preintent_world_body_sha(source)==BASE._preintent_world_body_sha(neutral)
            treated=str(anchor["owner_key"]); boundary={"treated_owner_key":treated,"treated_owner_count":1,"neutral_clone_exact_before_intervention":bool(clone_exact),"neutral_intervention_scope_exact":bool(scope_exact and masked_exact),"neutral_masked_post_intervention_matches_source":bool(masked_exact),"preintent_world_body_equal":bool(preworld_equal),"future_learning_enabled_both_branches":bool(subject.feedback_plasticity.enabled),"owner_generation_requirement":GENERATION_REQUIREMENT,"structure_identity_exact":bool(anchor.get("structure_identity_exact_at_write") is True),"anchor_tie_break":ANCHOR_TIE_BREAK}
            compact_anchor={"world_tick":int(source.tick),"write":_compact_report_anchor(anchor),"first_write_accounting_delta":anchor_delta,"write_capture_integrity":anchor_capture}
            if not all((clone_exact,scope_exact,masked_exact,preworld_equal,boundary["structure_identity_exact"])):
                report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"INVALID_BRANCH_BOUNDARY","source_ticks_executed":int(source.tick),"anchor":compact_anchor,"boundary":boundary,"next_policy":None,"selection_qualification":False}
            else:
                spre=BASE._pre_owner_snapshot(source); npre=BASE._pre_owner_snapshot(neutral); skeys={_owner_key(v["entity_id"],v["subject_id"]) for v in spre.values()}; nkeys={_owner_key(v["entity_id"],v["subject_id"]) for v in npre.values()}
                if skeys!=nkeys or treated not in skeys:
                    report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"CENSOR_NO_TREATED_OWNER_REENTRY" if treated not in skeys else "INVALID_OWNER_COHORT","source_ticks_executed":int(source.tick),"anchor":compact_anchor,"boundary":boundary,"next_policy":None,"selection_qualification":False}
                else:
                    next_tick=int(source.tick); row=BASE._find_owner_row(source.subject_vm.storage,int(anchor["entity_id"]),int(anchor["subject_id"]));
                    if row is None: raise RuntimeError("treated owner missing before next policy")
                    obs=dict(anchor["write_locus_observer"]); obs["changed_loci"]=_add_next_policy_schedule(source.subject_vm.storage,row,list(obs["changed_loci"]),next_tick); compact_anchor["write"]["write_locus_observer"]=obs
                    if BASE._preintent_world_body_sha(source)!=BASE._preintent_world_body_sha(neutral): raise RuntimeError("preintent world mismatch before next policy")
                    source.step(); neutral.step(); ls=BASE._compact_policy_snapshot(source,spre); ns=BASE._compact_policy_snapshot(neutral,npre)
                    if ls.get("observer_valid") is not True or ns.get("observer_valid") is not True or MARGIN._owner_sets(ls)!=MARGIN._owner_sets(ns): raise RuntimeError("next-policy observer invalid")
                    learned=MARGIN._compact_owner(ls,treated); neutral_owner=MARGIN._compact_owner(ns,treated)
                    if int(learned["random_key_uint64"])!=int(neutral_owner["random_key_uint64"]) or float(learned["uniform_draw"])!=float(neutral_owner["uniform_draw"]): raise RuntimeError("next-policy fixed draw identity mismatch")
                    next_summary=_next_policy_summary(learned,neutral_owner,float(anchor["applied_l1_delta"])); next_summary.update({"world_tick":next_tick,"treated_owner_key":treated,"learned":learned,"neutral":neutral_owner})
                    report={"schema":RAW_SCHEMA,"study_id":STUDY_ID,"world_seed":int(world_seed),"assignment_seed":int(spec["assignment_seed"]),"raw_status":"NEXT_POLICY_GAIN_CAPTURE_COMPLETE_ASSESSMENT_NOT_RUN","source_ticks_executed":int(source.tick)-1,"anchor":compact_anchor,"boundary":boundary,"next_policy":next_summary,"panel_assignment_indices":permutation,"selection_qualification":False,"designer_fitness_or_reward":False,"event_keyed_delayed_consumer_used":False,"latent_ownership_mechanism_used":False,"correlated_mutation_mechanism_used":False}
        rp=partial/"observation_report.json"; rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
        import hashlib
        manifest={"schema":"se-subject-vm-compact-write-locus-policy-gain-world-manifest-v1","study_id":STUDY_ID,"world_seed":int(world_seed),"raw_report":"observation_report.json","raw_report_sha256":hashlib.sha256(rp.read_bytes()).hexdigest(),"scientific_assessment_performed":False}
        (partial/"world_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n"); result={"world_seed":int(world_seed),"status":"raw_world_complete_assessment_not_run","raw_status":report["raw_status"]}
    except BaseException:
        try: BASE.close_simulations(tuple(x for x in (source,neutral) if x is not None))
        except BaseException: pass
        raise
    BASE.finalize_arm_directory(partial=partial,final=final,simulations=tuple(x for x in (source,neutral) if x is not None)); return result

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--result-root',required=True,type=Path); p.add_argument('--world-seed',required=True,type=int); a=p.parse_args(); print(json.dumps(run_world(target=a.target.resolve(),result_root=a.result_root.resolve(),world_seed=int(a.world_seed)),ensure_ascii=False))
if __name__=='__main__': main()
