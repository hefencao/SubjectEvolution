from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_conditional_ef_donor_representation_v1')
HERE=Path(__file__).resolve().parent; OUT=HERE/'closeout.json'
EXPECTED_HEAD='e8a1a4c3b1676855a569f374dc78e32af1d9d0a1'; EXPECTED_TARGET='56b862448ec54ee75f72d62d0c088cbb4ced6a97593d798e741050be74900d3a'
def sha(p:Path)->str:
 h=hashlib.sha256();
 with p.open('rb') as f:
  for c in iter(lambda:f.read(1<<20),b''):h.update(c)
 return h.hexdigest()
def build()->dict[str,Any]:
 inv=json.loads((ROOT/'INVOCATION.json').read_text()); invalid=json.loads((ROOT/'EXECUTION_INVALID.json').read_text()); raws=sorted((ROOT/'raw').glob('*.json'))
 raw_meta=[]
 for p in raws:
  d=json.loads(p.read_text()); raw_meta.append({'name':p.name,'task':d['task'],'source_ordinal':d['source_ordinal'],'task_seed':d['task_seed'],'logical_task_step_calls':d['logical_task_step_calls'],'sha256':sha(p)})
 errs=invalid['invalid_units']
 facts={
  'root_consumed':ROOT.is_dir(),
  'invocation_head_exact':inv['git_head']==EXPECTED_HEAD,
  'target_exact':inv['target_canonical_sha256']==EXPECTED_TARGET,
  'max_workers16':inv['max_workers']==16,
  'invalid_status_exact':invalid['status']=='EXECUTION_INVALID_NO_RERUN',
  'final_raw_count8':invalid['final_raw_count']==8==len(raws),
  'all_raw_are_E':all(x['task']=='E' for x in raw_meta),
  'raw_ordinals0to7':sorted(x['source_ordinal'] for x in raw_meta)==list(range(8)),
  'raw_steps_1048':sum(x['logical_task_step_calls'] for x in raw_meta)==1048,
  'invalid_F_count8':len(errs)==8 and all(x['task']=='F' for x in errs),
  'invalid_F_ordinals0to7':sorted(x['source_ordinal'] for x in errs)==list(range(8)),
  'uniform_keyerror':all(x['error_type']=='KeyError' and x['error']=="'F_fixed_raw_coordinate'" for x in errs),
  'raw_panel_absent':not (ROOT/'raw_panel.json').exists(),
  'assessment_absent':not (ROOT/'assessment.json').exists(),
  'rerun_forbidden':invalid['resume_retry_replacement_forbidden'] is True,
 }
 out={'schema':'se-knowledge-conditional-ef-execution-invalid-closeout-v1','status':'EXECUTION_INVALID_F_KEY_ALIAS_NO_RERUN','facts':facts,'fact_passed':sum(map(bool,facts.values())),'fact_total':len(facts),'invocation_sha256':sha(ROOT/'INVOCATION.json'),'execution_invalid_sha256':sha(ROOT/'EXECUTION_INVALID.json'),'raw_files':raw_meta,'invalid_units':errs,'observed_completed_logical_steps':sum(x['logical_task_step_calls'] for x in raw_meta),'scientific_assessment_performed':False,'result_root_consumed':True,'rerun_resume_replacement_forbidden':True,'root_cause':{'class':'RUNNER_CONTRACT_KEY_ALIAS_MISMATCH','new_contract_key':'F_raw_coordinate','reused_old_helper_required_key':'F_fixed_raw_coordinate','failure_boundary':'F pre-readout before any F authoritative training step','scientific_interpretation':'execution invalid; no F capability or donor-representation verdict'},'next_component':'REVIEW_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_EXECUTION_INVALID_SOURCE_FIRST','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'claim_boundary':'Execution bookkeeping closeout only. The single-use v1 namespace is consumed and cannot be rerun. Eight E raw units exist but no complete raw panel/assessment; partial E raw is not classified. All F units failed at a deterministic runner-key alias before F readout/training, so this is not an F capability negative.'}
 out['canonical_sha256']=canonical_sha256(out); return out
def validate(v):
 if v['fact_passed']!=v['fact_total']:raise RuntimeError([k for k,x in v['facts'].items() if not x])
 if v['scientific_assessment_performed']:raise RuntimeError('assessment forbidden')
def main():
 v=build();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['fact_passed']}/{v['fact_total']}",'completed_steps':v['observed_completed_logical_steps'],'canonical_sha256':v['canonical_sha256'],'next':v['next_component']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
