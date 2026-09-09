from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v2 import contract, run_panel

HERE=Path(__file__).resolve().parent
OUT=HERE/'preexec_integration.json'
SCRATCH=Path('/tmp/subjectevolution-v0976-preexec-integration')
DEV_E_SEEDS=tuple(range(976_910_001,976_910_009))
DEV_F_SEEDS=tuple(range(976_920_001,976_920_009))


def _fresh_zero(sim:Simulation,row:int)->bool:
 st=sim.subject_vm.storage
 if st is None:return False
 arrays=(st.node_learned_bias_delta,st.edge_learned_forward_gate_delta,st.node_state,st.node_eligibility_value,st.eligibility_value,st.node_policy_eligibility_value,st.edge_policy_eligibility_value)
 return all(np.count_nonzero(a[row])==0 for a in arrays)


def build()->dict[str,Any]:
 import shutil
 shutil.rmtree(SCRATCH,ignore_errors=True);SCRATCH.mkdir(parents=True,exist_ok=True)
 if contract.RESULT_ROOT.exists(): raise RuntimeError('fresh v2 result root must remain absent during preexec')
 source=np.load(contract.SOURCE_SNAPSHOT,allow_pickle=False);body=np.load(contract.BODY_BASELINE,allow_pickle=False)
 records=[]
 try:
  for i in range(contract.SOURCE_COUNT):
   # E one-arm first-policy-step smoke.
   sim=Simulation(contract.task_config(DEV_E_SEEDS[i],'E'),SCRATCH/f'base_E_{i}',backend='cpu')
   try:
    layout=contract.identity_layout('E');run_panel._task_identity(sim,layout);run_panel._assert_no_pre_source_warmup(sim);row=int(layout['donor_row'])
    run_panel._install_body_baseline(sim,donor_row=row,ordinal=i,body=body);run_panel._install_source_structure(sim,donor_row=row,task='E',ordinal=i,source=source)
    before=_fresh_zero(sim,row)
    arm=run_panel._run_readout_arm(sim,SCRATCH/f'arm_E_{i}',key=f'dev:E:{i}',task='E',donor_id=int(layout['donor_entity_id']),target_ids=list(map(int,layout['heldout_entity_ids'])),target_subject_ids=list(map(int,layout['heldout_subject_ids'])),cut=False,hidden_x=0,assess_world_outcome=False)
    after=_fresh_zero(sim,row)
    records.append({'task':'E','source':i,'arms':1,'surface_count':len(arm['field']['records']),'tick':int(arm['field']['tick']),'world_outcome_read':arm['correct_world_outcome'] is not None,'base_fresh_before':before,'base_fresh_after':after})
   finally:run_panel._close(sim)
   # F four permutations, fixed nuisance-only capacity assignment; no formal hidden outcome read.
   sim=Simulation(contract.task_config(DEV_F_SEEDS[i],'F'),SCRATCH/f'base_F_{i}',backend='cpu')
   try:
    layout=contract.identity_layout('F');run_panel._task_identity(sim,layout);run_panel._assert_no_pre_source_warmup(sim);row=int(layout['donor_row'])
    run_panel._install_body_baseline(sim,donor_row=row,ordinal=i,body=body);run_panel._install_source_structure(sim,donor_row=row,task='F',ordinal=i,source=source)
    before=_fresh_zero(sim,row);arms=[]
    for perm in range(4):
     arm=run_panel._run_readout_arm(sim,SCRATCH/f'arm_F_{i}_{perm}',key=f'dev:F:{i}:p{perm}',task='F',donor_id=int(layout['donor_entity_id']),target_ids=list(map(int,layout['heldout_entity_ids'])),target_subject_ids=list(map(int,layout['heldout_subject_ids'])),cut=False,hidden_y=0,fixed_x=0,permutation_index=perm,assess_world_outcome=False)
     arms.append(arm)
    after=_fresh_zero(sim,row)
    records.append({'task':'F','source':i,'arms':4,'surface_counts':[len(a['field']['records']) for a in arms],'ticks':[int(a['field']['tick']) for a in arms],'ranks':[int(a['field']['descriptor_centered_rank']) for a in arms],'reachable':[bool(a['field']['all_four_roles_strict_reachable']) for a in arms],'world_outcome_reads':[a['correct_world_outcome'] is not None for a in arms],'base_fresh_before':before,'base_fresh_after':after})
   finally:run_panel._close(sim)
 finally:source.close();body.close()
 facts={
  'E_8of8':sum(r['task']=='E' and r['arms']==1 and r['surface_count']==1 and r['tick']==0 for r in records)==8,
  'F_8_sources':sum(r['task']=='F' for r in records)==8,
  'F_32_arms':sum(r['arms'] for r in records if r['task']=='F')==32,
  'F_all_surface4':all(all(x==4 for x in r['surface_counts']) for r in records if r['task']=='F'),
  'F_all_tick0':all(all(x==0 for x in r['ticks']) for r in records if r['task']=='F'),
  'F_all_rank3':all(all(x==3 for x in r['ranks']) for r in records if r['task']=='F'),
  'F_all_reachable':all(all(r['reachable']) for r in records if r['task']=='F'),
  'no_world_outcome_read':all((not r['world_outcome_read']) if r['task']=='E' else not any(r['world_outcome_reads']) for r in records),
  'base_sources_fresh_zero_before_after':all(r['base_fresh_before'] and r['base_fresh_after'] for r in records),
  'formal_result_root_absent':not contract.RESULT_ROOT.exists(),
 }
 out={'schema':'se-cognition-structured-field-conditional-ef-v2-preexec-integration-v1','facts':facts,'fact_passed':sum(map(bool,facts.values())),'fact_total':len(facts),'development_simulation_bases':16,'development_simulation_instances_constructed':56,'development_first_policy_step_calls':40,'fresh_H128_steps':0,'formal_seeds_used':False,'v1_consumed_namespace_used':False,'shared_runtime_change':False,'records':records}
 out['canonical_sha256']=contract.canonical_sha256(out)
 return out

def main():
 v=build()
 if v['fact_passed']!=v['fact_total']:raise RuntimeError([k for k,x in v['facts'].items() if not x])
 OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'facts':f"{v['fact_passed']}/{v['fact_total']}",'calls':v['development_first_policy_step_calls'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
