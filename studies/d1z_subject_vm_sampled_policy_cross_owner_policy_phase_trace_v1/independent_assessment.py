"""Single-use independent raw-only assessor for policy-phase causal trace diagnostic."""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter
from pathlib import Path
import sys
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
from contract import PANEL_SCHEMA, RAW_SCHEMA, RESULT_SUBDIR, STUDY_ID, WORLD_SEEDS, canonical_sha256, earliest_trace_difference, file_sha256, verify_target

def _assess_world(payload:dict)->dict:
    seed=int(payload["world_seed"]); raw=str(payload.get("raw_status"))
    base={"world_seed":seed,"raw_status":raw}
    if raw=="CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY": return {**base,"status":"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY","first_layer":"none","treated_owner_first":False,"cross_owner_first":False}
    if raw=="INVALID_BRANCH_BOUNDARY": return {**base,"status":"INVALID_FAIL_CLOSED","first_layer":"branch_boundary","invalid_reason":"INVALID_BRANCH_BOUNDARY","treated_owner_first":False,"cross_owner_first":False}
    if raw!="TRACE_COMPLETE_ASSESSMENT_NOT_RUN": return {**base,"status":"INVALID_FAIL_CLOSED","first_layer":"raw_status","invalid_reason":"UNKNOWN_RAW_STATUS","treated_owner_first":False,"cross_owner_first":False}
    boundary=payload.get("boundary",{})
    required=("neutral_clone_exact_before_intervention","neutral_intervention_scope_exact","neutral_masked_post_intervention_matches_source","preintent_world_body_equal","future_learning_enabled_both_branches","structure_identity_exact")
    if not all(boundary.get(k) is True for k in required): return {**base,"status":"INVALID_FAIL_CLOSED","first_layer":"branch_boundary","invalid_reason":"BRANCH_BOUNDARY_FLAG_FALSE","treated_owner_first":False,"cross_owner_first":False}
    trace=payload.get("trace") or {}; learned=trace.get("learned") or {}; neutral=trace.get("neutral") or {}; treated=str(boundary["treated_owner_key"])
    for arm,snapshot in (("learned",learned),("neutral",neutral)):
        artifact=trace.get(f"{arm}_sampling_artifact") or {}
        if int(artifact.get("event_count",-1))!=len(snapshot) or artifact.get("first_tick")!=artifact.get("last_tick"):
            return {**base,"status":"INVALID_FAIL_CLOSED","first_layer":"sampling_artifact","invalid_reason":f"{arm.upper()}_SAMPLING_ARTIFACT_INTEGRITY","treated_owner_first":False,"cross_owner_first":False}
    result=earliest_trace_difference(learned,neutral,treated_owner_key=treated)
    return {**base,**result,"treated_owner_key":treated,"anchor_tick":int(payload["anchor"]["world_tick"])}

def assess(*,target:Path,result_root:Path)->dict:
    info=verify_target(project=PROJECT,target=target)
    if result_root.name!=RESULT_SUBDIR: raise ValueError("wrong result root")
    if list(result_root.glob("_partial_*")): raise RuntimeError("partials present; assessment forbidden")
    panel_path=result_root/"panel_report.json"; manifest_path=result_root/"artifact_manifest.json"
    if panel_path.exists() or manifest_path.exists(): raise FileExistsError("assessment artifacts already exist; no reassessment")
    artifacts=[]; rows=[]
    for seed in WORLD_SEEDS:
        root=result_root/f"world_{seed}"; report=root/"observation_report.json"; world_manifest=root/"world_manifest.json"
        if not report.is_file() or not world_manifest.is_file(): raise FileNotFoundError(root)
        manifest=json.loads(world_manifest.read_text(encoding="utf-8")); report_sha=file_sha256(report)
        if manifest.get("raw_report_sha256")!=report_sha or manifest.get("scientific_assessment_performed") is not False: raise RuntimeError(f"world manifest integrity failed: {seed}")
        payload=json.loads(report.read_text(encoding="utf-8"))
        if payload.get("schema")!=RAW_SCHEMA or int(payload.get("world_seed",-1))!=seed: raise RuntimeError(f"raw schema/seed mismatch: {seed}")
        rows.append(_assess_world(payload)); artifacts.append({"world_seed":seed,"report_path":str(report.relative_to(result_root)),"report_sha256":report_sha,"manifest_path":str(world_manifest.relative_to(result_root)),"manifest_sha256":file_sha256(world_manifest)})
    invalid=[r for r in rows if r["status"]=="INVALID_FAIL_CLOSED"]; censored=[r for r in rows if r["status"].startswith("CENSOR_")]; complete=[r for r in rows if r["status"]=="COMPLETE_DIAGNOSTIC"]
    first_counts=Counter(r.get("first_layer","none") for r in complete); cross=sum(bool(r.get("cross_owner_first")) for r in complete); treated=sum(bool(r.get("treated_owner_first")) for r in complete); no_diff=sum(r.get("first_layer")=="none" for r in complete)
    manifest={"schema":"se-subject-vm-policy-phase-trace-artifact-manifest-v1","study_id":STUDY_ID,"target_canonical_sha256":info["canonical_sha256"],"artifacts":artifacts}; manifest["manifest_sha256"]=canonical_sha256(manifest); manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    panel={"schema":PANEL_SCHEMA,"study_id":STUDY_ID,"status":"INVALID_FAIL_CLOSED" if invalid else "COMPLETE_DIAGNOSTIC","target_canonical_sha256":info["canonical_sha256"],"world_count":len(rows),"complete_diagnostic_worlds":len(complete),"censored_no_opportunity_worlds":len(censored),"invalid_worlds":len(invalid),"first_layer_counts":dict(sorted(first_counts.items())),"treated_owner_first_worlds":treated,"cross_owner_first_worlds":cross,"no_policy_phase_divergence_worlds":no_diff,"world_results":rows,"selection_qualification":False,"baseline_promotion_authorized":False,"distributed_mediation_claimed":False,"latent_ownership_mechanism_admitted":False,"correlated_mutation_mechanism_admitted":False,"artifact_manifest_sha256":manifest["manifest_sha256"],"claim_boundary":"Diagnostic localization only; no Selection verdict and no reinterpretation of cross-owner first divergence as mediation."}
    panel["panel_report_sha256"]=canonical_sha256(panel); panel_path.write_text(json.dumps(panel,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); return panel

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument("--target",required=True,type=Path); p.add_argument("--result-root",required=True,type=Path); a=p.parse_args(); result=assess(target=a.target.resolve(),result_root=a.result_root.resolve())
    print(json.dumps({k:result[k] for k in ("status","complete_diagnostic_worlds","censored_no_opportunity_worlds","invalid_worlds","treated_owner_first_worlds","cross_owner_first_worlds","panel_report_sha256")},ensure_ascii=False))
if __name__=="__main__": main()
