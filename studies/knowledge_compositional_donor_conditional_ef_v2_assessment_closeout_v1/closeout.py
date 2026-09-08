from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_conditional_ef_donor_representation_v2');HERE=Path(__file__).resolve().parent;OUT=HERE/'closeout.json';HEAD='1acd836acd61172a202e39c21e318153f09fbd07';TARGET='81cd928845abc6537f449b9134a44017195fb9c69976de8b3c4bd9f365a5e393'
def sha(p:Path)->str:
 h=hashlib.sha256();
 with p.open('rb') as f:
  for c in iter(lambda:f.read(1<<20),b''):h.update(c)
 return h.hexdigest()
def build()->dict[str,Any]:
 inv=json.loads((ROOT/'INVOCATION.json').read_text());panel=json.loads((ROOT/'raw_panel.json').read_text());a=json.loads((ROOT/'assessment.json').read_text());raws=sorted((ROOT/'raw').glob('*.json'))
 hist=a['primary_full_denominator_histograms'];desc=a['descriptive_decomposition'];units=a['units']
 facts={'head_exact':inv['git_head']==HEAD,'target_exact':panel['target_canonical_sha256']==TARGET==inv['target_canonical_sha256'],'raw_panel_complete':panel['status']=='FINAL_RAW_PANEL_COMPLETE_UNASSESSED','unit16':panel['unit_count']==16 and len(raws)==16,'E8_F8':panel['E_unit_count']==8 and panel['F_unit_count']==8,'steps2216':panel['logical_task_step_calls']==2216,'no_execution_invalid':not(ROOT/'EXECUTION_INVALID.json').exists(),'assessment_complete':a['status']=='FORMAL_D_RAW_ASSESSMENT_COMPLETE_SOURCE_REVIEW_NEXT','assessment_canonical_exact':a['canonical_sha256']=='3d0ac97be513a38b9e3757b4216c1c00aef82d136e1bbb6960fc68758ab4cfce','E_all_D0R':hist['E']['D0R_HELDOUT_READOUT_NOT_EVALUABLE']==8 and sum(hist['E'].values())==8,'F_all_D0R':hist['F']['D0R_HELDOUT_READOUT_NOT_EVALUABLE']==8 and sum(hist['F'].values())==8,'E_identifying0':desc['E']['identifying']==0,'F_identifying0':desc['F']['identifying']==0,'E_write7':desc['E']['write_positive']==7,'F_write7':desc['F']['write_positive']==7,'candidate5_both':desc['E']['candidate_positive']==5 and desc['F']['candidate_positive']==5,'training_attempt0_all':all(u['training_attempt_count']==0 for u in units),'D2_zero':desc['E']['D2']==0 and desc['F']['D2']==0}
 out={'schema':'se-knowledge-conditional-ef-v2-assessment-closeout-v1','status':'V2_COMPLETE_ALL_D0R_ZERO_ATTEMPT_SOURCE_REVIEW_NEXT','facts':facts,'fact_passed':sum(map(bool,facts.values())),'fact_total':len(facts),'invocation_sha256':sha(ROOT/'INVOCATION.json'),'raw_panel_sha256':sha(ROOT/'raw_panel.json'),'assessment_sha256':sha(ROOT/'assessment.json'),'assessment_canonical_sha256':a['canonical_sha256'],'primary_histograms':hist,'descriptive_decomposition':desc,'training_attempt_total':sum(u['training_attempt_count'] for u in units),'result_root_consumed':True,'rerun_forbidden':True,'scientific_assessment_performed':True,'next_component':'REVIEW_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_V2_RESULT_SOURCE_FIRST','claim_boundary':'Complete fresh-v2 source-conditioned panel and frozen independent assessment. Both E/F full8 denominators are D0R and no training attempt is identifying. This does not establish donor representation failure, Learning failure, natural prevalence, transfer or G; source-first attribution is required before any next panel.'}
 out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['fact_passed']!=v['fact_total']:raise RuntimeError([k for k,x in v['facts'].items() if not x])
def main():
 v=build();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['fact_passed']}/{v['fact_total']}",'histograms':v['primary_histograms'],'canonical_sha256':v['canonical_sha256'],'next':v['next_component']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
