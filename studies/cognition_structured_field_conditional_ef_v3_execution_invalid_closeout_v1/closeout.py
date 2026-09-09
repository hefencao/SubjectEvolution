from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_structured_field_conditional_ef_donor_representation_v3')
HERE=Path(__file__).resolve().parent
OUT=HERE/'closeout.json'

def h(path:Path)->str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
def canon(v)->str:
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def build():
    inv=json.loads((ROOT/'INVOCATION.json').read_text())
    invalid=json.loads((ROOT/'EXECUTION_INVALID.json').read_text())
    raws=sorted((ROOT/'raw').glob('*.json'))
    parsed=[json.loads(p.read_text()) for p in raws]
    e=[x for x in parsed if x['task']=='E']; f=[x for x in parsed if x['task']=='F']
    bad=invalid['invalid_units']
    f4=bad==[{'source_ordinal':4,'task':'F','task_seed':979320005,'error_type':'RuntimeError','error':'F controlled reference identity surface drifted'}]
    f4root=ROOT/'work/F_004_979320005'
    pre=list((f4root/'readout_pre').glob('*'))
    post=list((f4root/'readout_post').glob('*'))
    facts={
      'invocation_head_exact':inv['git_head']=='337fe1d5feb1fd36d7ee0565749bd764e3030f19',
      'target_exact':inv['target_canonical_sha256']=='44cbb782047db62a133847fe026bda25e0974ef23e2bbdccb3a2a891e0f6e32e',
      'max_workers16':inv['max_workers']==16,
      'root_consumed':inv['single_use_namespace_consumed_on_root_creation'] and invalid['result_root_consumed'],
      'no_retry':inv['resume_retry_replacement_forbidden'] and invalid['resume_retry_replacement_forbidden'],
      'assessment_not_performed':not inv['scientific_assessment_performed'],
      'final_raw15':len(parsed)==15 and invalid['final_raw_count']==15,
      'final_E8':len(e)==8,
      'final_F7':len(f)==7,
      'single_invalid_F4':f4,
      'all_final_raw_H128':all(len(x['training_records'])==128 for x in parsed),
      'all_final_raw_zero_leak':all(not x['heldout_training_leakage_detected'] for x in parsed),
      'F4_all_pre_readouts_created':len(pre)==4,
      'F4_post_p0_created_only':len(post)==1 and 'post_p0_intact' in post[0].name,
      'raw_panel_absent':not (ROOT/'raw_panel.json').exists(),
      'assessment_absent':not any(ROOT.glob('*assessment*')),
    }
    if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={
      'schema':'se-cognition-structured-field-conditional-ef-v3-execution-invalid-closeout-v1',
      'status':'EXECUTION_INVALID_POST_H128_F_REFERENCE_SURFACE_DRIFT_SINGLE_UNIT_NO_RERUN',
      'facts':facts,
      'formal_result':{
        'invocation_sha256':h(ROOT/'INVOCATION.json'),'invalid_sha256':h(ROOT/'EXECUTION_INVALID.json'),
        'final_raw_count':15,'final_E_count':8,'final_F_count':7,'invalid_unit_count':1,
        'invalid_unit':bad[0],
        'finalized_raw_logical_steps':sum(int(x['logical_task_step_calls']) for x in parsed),
        'all15_final_raw_authoritative_H128':True,
        'F4_control_flow_reached_post_readout_after_H128':True,
        'F4_pre_readout_steps_completed':4,'F4_post_readout_steps_entered':1,
        'raw_panel_complete':False,'scientific_assessment_performed':False,
        'v3_root_consumed':True,'rerun_resume_replacement_forbidden':True,
      },
      'claim_boundary':'Execution-invalid forensic evidence only. No D classification or pooling of the 15 partial-complete units is authorized. The single F4 post-readout surface failure is not an E/F Learning negative.',
      'next':'REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_POST_H128_REFERENCE_CAPACITY_CONTENTION_SOURCE_FIRST',
    }
    return {**unsigned,'canonical_sha256':canon(unsigned)}
def main():
    v=build(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'final_raw':v['formal_result']['final_raw_count'],'finalized_steps':v['formal_result']['finalized_raw_logical_steps'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__': main()
