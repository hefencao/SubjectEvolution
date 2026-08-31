"""Single-use independent raw-only assessor for compact write-locus policy-gain worlds."""
from __future__ import annotations
import argparse, json, statistics, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
from contract import PANEL_SCHEMA,RAW_SCHEMA,RESULT_SUBDIR,STUDY_ID,WORLD_SEEDS,canonical_sha256,compact_margin_metrics,file_sha256,verify_target

def _close(a:float,b:float)->bool: return bool(np.isclose(float(a),float(b),rtol=1e-6,atol=1e-10))

def _assess_world(payload:dict)->dict:
    seed=int(payload["world_seed"]); raw=str(payload.get("raw_status")); base={"world_seed":seed,"raw_status":raw}
    if raw in {"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY","CENSOR_NO_TREATED_OWNER_REENTRY"}: return {**base,"status":raw,"evaluable":False}
    if raw.startswith("INVALID_"): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":raw,"evaluable":False}
    if raw!="NEXT_POLICY_GAIN_CAPTURE_COMPLETE_ASSESSMENT_NOT_RUN": return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"UNKNOWN_RAW_STATUS","evaluable":False}
    b=payload.get("boundary") or {}; required=("neutral_clone_exact_before_intervention","neutral_intervention_scope_exact","neutral_masked_post_intervention_matches_source","preintent_world_body_equal","future_learning_enabled_both_branches","structure_identity_exact")
    if not all(b.get(k) is True for k in required): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"BRANCH_BOUNDARY_FLAG_FALSE","evaluable":False}
    anchor=payload.get("anchor") or {}; write=(anchor.get("write") or {}); obs=(write.get("write_locus_observer") or {}); loci=list(obs.get("changed_loci") or [])
    if not loci: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"MISSING_CHANGED_LOCI","evaluable":False}
    persistent_l1=sum(abs(float(x["persistent_delta"])) for x in loci)
    if not _close(persistent_l1,float(write.get("applied_l1_delta",-1.0))): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"PERSISTENT_L1_LOCUS_MISMATCH","evaluable":False}
    if int(obs.get("changed_locus_count",-1))!=len(loci): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"CHANGED_LOCUS_COUNT_MISMATCH","evaluable":False}
    agg_l1=sum(abs(float(x["write_time_aggregate_policy_eligibility"])) for x in loci)
    latest_values=[x.get("latest_nonzero_policy_mark_decayed_to_write") for x in loci]; latest_present=[v for v in latest_values if v is not None]
    latest_l1=sum(abs(float(v)) for v in latest_present)
    residual_values=[x.get("history_residual_after_latest_nonzero") for x in loci if x.get("history_residual_after_latest_nonzero") is not None]; residual_l1=sum(abs(float(v)) for v in residual_values)
    if not _close(agg_l1,float(obs.get("changed_locus_aggregate_policy_l1",-1.0))) or not _close(latest_l1,float(obs.get("changed_locus_latest_nonzero_decayed_policy_l1",-1.0))) or not _close(residual_l1,float(obs.get("changed_locus_history_residual_after_latest_nonzero_l1",-1.0))): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"POLICY_L1_SUMMARY_MISMATCH","evaluable":False}
    nxt=payload.get("next_policy") or {}; learned=nxt.get("learned") or {}; neutral=nxt.get("neutral") or {}
    try: metrics=compact_margin_metrics(learned,neutral)
    except Exception as exc: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":f"NEXT_POLICY_METRICS:{type(exc).__name__}:{exc}","evaluable":False}
    if learned.get("action_mask")!=neutral.get("action_mask"): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"ACTION_MASK_DIVERGENCE","evaluable":False}
    mask=np.asarray(learned["action_mask"],dtype=bool); sd=np.asarray(learned["subject_vm_logits"],dtype=np.float64)-np.asarray(neutral["subject_vm_logits"],dtype=np.float64); cd=np.asarray(learned["combined_logits"],dtype=np.float64)-np.asarray(neutral["combined_logits"],dtype=np.float64)
    nonzero=np.flatnonzero(sd!=0.0).astype(np.int32).tolist(); valid=[int(i) for i in nonzero if bool(mask[i])]; masked=[int(i) for i in nonzero if not bool(mask[i])]
    exposure="ZERO_LOGIT" if not nonzero else ("MASKED_ONLY" if not valid else "VALID_ACTION_SHIFT")
    max_valid=float(np.max(np.abs(cd[mask]))) if np.any(mask) else 0.0; logit_gain=float(max_valid/persistent_l1); cdf_gain=float(metrics["max_abs_cdf_shift"]/persistent_l1)
    if nxt.get("exposure_class")!=exposure or [int(x) for x in nxt.get("subject_vm_nonzero_ports",[])]!=[int(x) for x in nonzero] or [int(x) for x in nxt.get("valid_shift_ports",[])]!=valid or [int(x) for x in nxt.get("masked_shift_ports",[])]!=masked: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"RUNNER_EXPOSURE_SUMMARY_MISMATCH","evaluable":False}
    if not _close(max_valid,float(nxt.get("max_abs_valid_action_combined_logit_shift",-1.0))) or not _close(logit_gain,float(nxt.get("valid_action_logit_gain_per_write_l1",-1.0))) or not _close(cdf_gain,float(nxt.get("max_abs_cdf_shift_per_write_l1",-1.0))): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"RUNNER_GAIN_SUMMARY_MISMATCH","evaluable":False}
    node_count=sum(x.get("kind")=="node" for x in loci); edge_count=sum(x.get("kind")=="edge" for x in loci)
    latest_nonzero=0; sign_same=0; sign_opposite=0
    for x in loci:
        lv=x.get("latest_nonzero_policy_mark_decayed_to_write"); av=float(x["write_time_aggregate_policy_eligibility"])
        if lv is None or float(lv)==0.0 or av==0.0: continue
        latest_nonzero+=1
        if np.sign(float(lv))==np.sign(av): sign_same+=1
        else: sign_opposite+=1
    return {**base,"status":"COMPLETE_GAIN_DECOMPOSITION","evaluable":True,"structure_index":int(write["treatment_structure_index"]),"anchor_tick":int(anchor["world_tick"]),"treated_owner_key":str(b["treated_owner_key"]),"persistent_write_l1":persistent_l1,"changed_locus_count":len(loci),"changed_node_count":node_count,"changed_edge_count":edge_count,"feedback_modulation":float(obs["feedback_modulation"]),"aggregate_policy_l1_changed_loci":agg_l1,"latest_decayed_policy_l1_changed_loci":latest_l1,"history_residual_l1_changed_loci":residual_l1,"latest_nonzero_locus_count":latest_nonzero,"latest_aggregate_same_sign_count":sign_same,"latest_aggregate_opposite_sign_count":sign_opposite,"exposure_class":exposure,"valid_shift_port_count":len(valid),"masked_shift_port_count":len(masked),"max_abs_valid_action_combined_logit_shift":max_valid,"max_abs_cdf_shift":float(metrics["max_abs_cdf_shift"]),"valid_action_logit_gain_per_write_l1":logit_gain,"max_abs_cdf_shift_per_write_l1":cdf_gain,"sampled_action_diverged":bool(metrics["sampled_action_diverged"]),"canonical_intent_diverged":bool(metrics["canonical_intent_diverged"])}

def _summary(rows:list[dict],field:str)->dict:
    vals=[float(r[field]) for r in rows]
    if not vals: return {"count":0}
    return {"count":len(vals),"min":min(vals),"median":float(statistics.median(vals)),"mean":float(statistics.fmean(vals)),"max":max(vals)}

def assess(*,target:Path,result_root:Path)->dict:
    info=verify_target(project=PROJECT,target=target)
    if result_root.name!=RESULT_SUBDIR: raise ValueError("wrong result root")
    if list(result_root.glob("_partial_*")): raise RuntimeError("partials present; assessment forbidden")
    pp=result_root/"panel_report.json"; mp=result_root/"artifact_manifest.json"
    if pp.exists() or mp.exists(): raise FileExistsError("assessment artifacts already exist; no reassessment")
    rows=[]; artifacts=[]
    for seed in WORLD_SEEDS:
        root=result_root/f"world_{seed}"; rp=root/"observation_report.json"; wm=root/"world_manifest.json"
        if not rp.is_file() or not wm.is_file(): raise FileNotFoundError(root)
        manifest=json.loads(wm.read_text()); rsha=file_sha256(rp)
        if manifest.get("raw_report_sha256")!=rsha or manifest.get("scientific_assessment_performed") is not False: raise RuntimeError(f"world manifest integrity {seed}")
        payload=json.loads(rp.read_text())
        if payload.get("schema")!=RAW_SCHEMA or int(payload.get("world_seed",-1))!=seed: raise RuntimeError(f"raw schema/seed {seed}")
        rows.append(_assess_world(payload)); artifacts.append({"world_seed":seed,"report_path":str(rp.relative_to(result_root)),"report_sha256":rsha,"manifest_path":str(wm.relative_to(result_root)),"manifest_sha256":file_sha256(wm)})
    invalid=[r for r in rows if r["status"]=="INVALID_FAIL_CLOSED"]; censored=[r for r in rows if r["status"].startswith("CENSOR_")]; evaluable=[r for r in rows if r.get("evaluable")]
    status="INVALID_FAIL_CLOSED" if invalid else ("INCONCLUSIVE_NO_EVALUABLE_ANCHORS" if not evaluable else "COMPLETE_DESCRIPTIVE_GAIN_DIAGNOSTIC")
    exposure={k:sum(r["exposure_class"]==k for r in evaluable) for k in ("ZERO_LOGIT","MASKED_ONLY","VALID_ACTION_SHIFT")}
    structures=defaultdict(list)
    for r in evaluable: structures[str(r["structure_index"])].append(r)
    structure_summary={k:{"world_count":len(v),"exposure_counts":{c:sum(r["exposure_class"]==c for r in v) for c in exposure},"valid_action_logit_gain_per_write_l1":_summary(v,"valid_action_logit_gain_per_write_l1")} for k,v in sorted(structures.items(),key=lambda x:int(x[0]))}
    artifact={"schema":"se-subject-vm-compact-write-locus-policy-gain-artifact-manifest-v1","study_id":STUDY_ID,"target_sha256":info["target_sha256"],"artifacts":artifacts}; artifact["manifest_sha256"]=canonical_sha256(artifact); mp.write_text(json.dumps(artifact,ensure_ascii=False,indent=2)+'\n')
    panel={"schema":PANEL_SCHEMA,"study_id":STUDY_ID,"status":status,"target_sha256":info["target_sha256"],"world_count":len(rows),"evaluable_worlds":len(evaluable),"censored_worlds":len(censored),"invalid_worlds":len(invalid),"exposure_counts":exposure,"sampled_action_divergence_worlds":sum(bool(r.get("sampled_action_diverged")) for r in evaluable),"metric_summaries":{f:_summary(evaluable,f) for f in ("persistent_write_l1","changed_locus_count","feedback_modulation","aggregate_policy_l1_changed_loci","latest_decayed_policy_l1_changed_loci","history_residual_l1_changed_loci","max_abs_valid_action_combined_logit_shift","max_abs_cdf_shift","valid_action_logit_gain_per_write_l1","max_abs_cdf_shift_per_write_l1")},"latest_aggregate_opposite_sign_locus_count":sum(int(r["latest_aggregate_opposite_sign_count"]) for r in evaluable),"latest_aggregate_same_sign_locus_count":sum(int(r["latest_aggregate_same_sign_count"]) for r in evaluable),"structure_summary":structure_summary,"world_results":rows,"selection_qualification":False,"step_scale_temperature_temporal_tuning_authorized":False,"event_keyed_delayed_consumer_admitted":False,"same_owner_B2_changed":False,"latent_ownership_mechanism_admitted":False,"correlated_mutation_mechanism_admitted":False,"artifact_manifest_sha256":artifact["manifest_sha256"]}
    panel["panel_report_sha256"]=canonical_sha256(panel); pp.write_text(json.dumps(panel,ensure_ascii=False,indent=2)+'\n'); return panel

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--result-root',required=True,type=Path); a=p.parse_args(); r=assess(target=a.target.resolve(),result_root=a.result_root.resolve()); keys=("status","evaluable_worlds","censored_worlds","invalid_worlds","exposure_counts","sampled_action_divergence_worlds","latest_aggregate_opposite_sign_locus_count","panel_report_sha256"); print(json.dumps({k:r[k] for k in keys},ensure_ascii=False))
if __name__=='__main__': main()
