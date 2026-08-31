"""Single-use independent raw-only assessor for compact all-anchor policy-margin worlds."""
from __future__ import annotations
import argparse, json, statistics, sys
from pathlib import Path
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
from contract import (
    MIN_EVALUABLE_WORLDS,PANEL_SCHEMA,POST_INTERVENTION_TICKS,RAW_SCHEMA,RESULT_SUBDIR,STUDY_ID,WORLD_SEEDS,
    canonical_sha256,compact_margin_metrics,file_sha256,summarize_world_records,verify_target,
)

def _assess_world(payload:dict)->dict:
    seed=int(payload["world_seed"]); raw=str(payload.get("raw_status")); base={"world_seed":seed,"raw_status":raw}
    if raw=="CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY": return {**base,"status":raw,"offset0_evaluable":False}
    if raw=="INVALID_BRANCH_BOUNDARY": return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"INVALID_BRANCH_BOUNDARY","offset0_evaluable":False}
    if raw!="TRACE_WINDOW_COMPLETE_ASSESSMENT_NOT_RUN": return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"UNKNOWN_RAW_STATUS","offset0_evaluable":False}
    b=payload.get("boundary") or {}
    req=("neutral_clone_exact_before_intervention","neutral_intervention_scope_exact","neutral_masked_post_intervention_matches_source","preintent_world_body_equal","future_learning_enabled_both_branches","structure_identity_exact")
    if not all(b.get(k) is True for k in req): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"BRANCH_BOUNDARY_FLAG_FALSE","offset0_evaluable":False}
    tw=payload.get("trace_window") or {}; records=tw.get("records") or []
    if int(tw.get("horizon_ticks",-1))!=POST_INTERVENTION_TICKS or int(tw.get("executed_post_intervention_ticks",-1))!=len(records): return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"TRACE_COUNT_OR_HORIZON_DRIFT","offset0_evaluable":False}
    if tw.get("window_invalid_reason") is not None: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":str(tw["window_invalid_reason"]),"offset0_evaluable":False}
    if not records: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"MISSING_OFFSET0_RECORD","offset0_evaluable":False}
    try: summary=summarize_world_records(records,str(b["treated_owner_key"]))
    except Exception as exc: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":f"COMPACT_MARGIN_VALIDATION:{type(exc).__name__}:{exc}","offset0_evaluable":False}
    stop=str(tw.get("stop_reason"))
    if summary["bounded_crossing"]:
        if stop!="FIRST_ACTION_OR_INTENT_DIVERGENCE": return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"CROSSING_STOP_RULE_MISMATCH","offset0_evaluable":False}
        status="COMPLETE_BOUNDED_CROSSING"
    elif stop=="HORIZON_EXHAUSTED":
        if len(records)!=POST_INTERVENTION_TICKS: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"EARLY_HORIZON_EXHAUSTION","offset0_evaluable":False}
        status="COMPLETE_NO_CROSSING_WITHIN_HORIZON"
    elif stop=="TREATED_OWNER_LIFETIME_ENDED": status="COMPLETE_OWNER_LIFETIME_CENSOR_AFTER_OFFSET0"
    else: return {**base,"status":"INVALID_FAIL_CLOSED","invalid_reason":"UNKNOWN_VALID_STOP_REASON","offset0_evaluable":False}
    return {**base,"status":status,"offset0_evaluable":True,"treated_owner_key":str(b["treated_owner_key"]),"anchor_tick":int(payload["anchor"]["world_tick"]),**summary}

def _metric_summary(rows:list[dict],name:str)->dict:
    vals=[float(r["offset0"][name]) for r in rows]
    return {"count":len(vals),"min":min(vals),"median":float(statistics.median(vals)),"mean":float(statistics.fmean(vals)),"max":max(vals),"by_world":[{"world_seed":int(r["world_seed"]),"value":float(r["offset0"][name])} for r in rows]}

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
    invalid=[r for r in rows if r["status"]=="INVALID_FAIL_CLOSED"]; censored=[r for r in rows if r["status"].startswith("CENSOR_")]; evaluable=[r for r in rows if r.get("offset0_evaluable")]
    crossings=[r for r in evaluable if r.get("bounded_crossing")]; horizon=[r for r in evaluable if r["status"]=="COMPLETE_NO_CROSSING_WITHIN_HORIZON"]; lifetime=[r for r in evaluable if r["status"]=="COMPLETE_OWNER_LIFETIME_CENSOR_AFTER_OFFSET0"]
    if invalid: status="INVALID_FAIL_CLOSED"
    elif len(evaluable)<MIN_EVALUABLE_WORLDS: status="INCONCLUSIVE_INSUFFICIENT_EVALUABLE_ANCHORS"
    else: status="COMPLETE_MARGIN_DIAGNOSTIC"
    metrics={name:_metric_summary(evaluable,name) for name in ("max_abs_subject_vm_logit_shift","max_abs_combined_logit_shift","probability_total_variation","max_abs_cdf_shift","learned_nearest_boundary_margin","neutral_nearest_boundary_margin")}
    offset0_action=sum(bool(r["offset0"]["sampled_action_diverged"]) for r in evaluable); offset0_intent=sum(bool(r["offset0"]["canonical_intent_diverged"]) for r in evaluable)
    treated_first=sum(bool((r.get("first_action_or_intent_divergence") or {}).get("treated_owner_first")) for r in crossings); cross_first=sum(bool((r.get("first_action_or_intent_divergence") or {}).get("cross_owner_first")) for r in crossings)
    artifact={"schema":"se-subject-vm-v2-b0-all-anchor-policy-margin-artifact-manifest-v1","study_id":STUDY_ID,"target_sha256":info["target_sha256"],"artifacts":artifacts}; artifact["manifest_sha256"]=canonical_sha256(artifact); mp.write_text(json.dumps(artifact,ensure_ascii=False,indent=2)+'\n')
    panel={"schema":PANEL_SCHEMA,"study_id":STUDY_ID,"status":status,"target_sha256":info["target_sha256"],"world_count":len(rows),"evaluable_offset0_worlds":len(evaluable),"censored_no_opportunity_worlds":len(censored),"invalid_worlds":len(invalid),"bounded_crossing_worlds":len(crossings),"bounded_no_crossing_worlds":len(horizon),"owner_lifetime_censor_after_offset0_worlds":len(lifetime),"offset0_sampled_action_divergence_worlds":offset0_action,"offset0_canonical_intent_divergence_worlds":offset0_intent,"treated_owner_first_crossing_worlds":treated_first,"cross_owner_first_crossing_worlds":cross_first,"offset0_metric_summaries":metrics,"world_results":rows,"selection_qualification":False,"learning_rate_or_temperature_tuning_authorized":False,"same_owner_B2_changed":False,"latent_ownership_mechanism_admitted":False,"correlated_mutation_mechanism_admitted":False,"artifact_manifest_sha256":artifact["manifest_sha256"]}
    panel["panel_report_sha256"]=canonical_sha256(panel); pp.write_text(json.dumps(panel,ensure_ascii=False,indent=2)+'\n'); return panel

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--result-root',required=True,type=Path); a=p.parse_args(); r=assess(target=a.target.resolve(),result_root=a.result_root.resolve()); keys=("status","evaluable_offset0_worlds","censored_no_opportunity_worlds","invalid_worlds","bounded_crossing_worlds","offset0_sampled_action_divergence_worlds","offset0_canonical_intent_divergence_worlds","treated_owner_first_crossing_worlds","cross_owner_first_crossing_worlds","panel_report_sha256"); print(json.dumps({k:r[k] for k in keys},ensure_ascii=False))
if __name__=='__main__':main()
