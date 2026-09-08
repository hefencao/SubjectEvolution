from __future__ import annotations
import argparse, json, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.knowledge_compositional_donor_conditional_ef_representation_panel_v2 import contract
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import run_panel as old
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import smoke

def atomic_json(path:Path,v:Any)->None:
 path.parent.mkdir(parents=True,exist_ok=True); fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.partial',dir=path.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 except BaseException:
  try:os.unlink(tmp)
  except FileNotFoundError:pass
  raise
def _source(source:Any,o:int)->dict[str,np.ndarray]:
 m=json.loads(contract.SOURCE_MANIFEST.read_text()); return {n:np.asarray(source[f'structural__{n}'][o]).copy() for n in m['structural_array_names']}
def _install_source(sim:Simulation,row:int,o:int,source:Any)->str:
 st=sim.subject_vm.storage; assert st is not None; snap=_source(source,o)
 if set(snap)!=set(st.structural_array_names()):raise RuntimeError('source ABI drift')
 for n,v in snap.items():getattr(st,n)[row]=np.asarray(v,dtype=getattr(st,n).dtype)
 st.validate_owners(sim.entities.alive,sim.entities.entity_id,sim.entities.primary_subject_id)
 if any(np.count_nonzero(x[row]) for x in (st.node_learned_bias_delta,st.edge_learned_forward_gate_delta,st.node_state,st.node_eligibility_value,st.eligibility_value)):raise RuntimeError('task entry not fresh-zero')
 from studies.knowledge_compositional_donor_conditional_ef_representation_apparatus_v1.preflight import _row_sha
 return _row_sha(snap)
def _install_body(sim:Simulation,row:int,o:int,body:Any)->str:
 m=json.loads(contract.BODY_MANIFEST.read_text()); parts=[]
 from studies.knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1 import preflight as v0832
 for fld in m['paired_fields']:
  arr=getattr(sim.entities,fld); arr[row]=np.asarray(body[f'body__{fld}'][o],dtype=arr.dtype); parts.append({'field':fld,'sha256':v0832._sha_array(np.asarray(arr[row]))})
 return contract.canonical_sha256(parts)
def execute_unit(unit:dict[str,Any],root:str)->dict[str,Any]:
 source=np.load(contract.SOURCE_SNAPSHOT,allow_pickle=False); body=np.load(contract.BODY_BASELINE,allow_pickle=False); uroot=Path(root)/'work'/f"{unit['task']}_{unit['source_ordinal']:03d}_{unit['task_seed']}"; sim=Simulation(contract.task_config(unit['task_seed']),uroot/'authoritative',backend='cpu')
 try:
  layout=unit['identity_layout']; old._task_identity(sim,layout); row=layout['donor_row']; donor=layout['donor_entity_id']; body_sha=_install_body(sim,row,unit['body_baseline_ordinal'],body); structural_sha=_install_source(sim,row,unit['source_ordinal'],source); graph_entry=smoke._graph_state(sim,donor); learned_entry=smoke._learned_state(sim,donor); pre=old._readout(sim,uroot/'readout_pre',unit=unit,phase='pre'); training=[]; a=unit['hidden_assignment']; tids=list(map(int,layout['training_entity_ids'])); hids=list(map(int,layout['heldout_entity_ids']))
  for ep in range(contract.H):
   if unit['task']=='E': old._apply_e_training_fixture(sim,donor_id=donor,training_id=tids[0],heldout_id=hids[0],hidden_x=a['E_hidden_X']); cue=None
   else: cue=old._apply_f_training_fixture(sim,donor_id=donor,training_ids=tids,heldout_ids=hids,hidden_y=a['F_hidden_Y'],fixed_x=a['F_fixed_raw_coordinate'],episode=ep)
   sim.step(); intent=smoke._extract_donor_intent(sim,donor); cand=smoke._candidate_for_donor(sim,donor); attempt=old._training_attempt(intent,task=unit['task'],target_ids=tids,cue_order=cue,fixed_x=a['F_fixed_raw_coordinate'] if unit['task']=='F' else None); training.append({'episode':ep,'tick':int(sim.tick),'cue_order_by_slot':cue,'observation':smoke._training_observation(sim,donor),'candidate':cand,'intent':intent,'attempt':attempt})
  learned_post=smoke._learned_state(sim,donor); post=old._readout(sim,uroot/'readout_post',unit=unit,phase='post'); expected=3 if unit['task']=='E' else 18
  raw={'schema':contract.RAW_UNIT_SCHEMA,'status':'FINAL_RAW_COMPLETE','source_ordinal':unit['source_ordinal'],'source_descriptor':unit['source_descriptor'],'task':unit['task'],'task_seed':unit['task_seed'],'identity_namespace':unit['identity_namespace'],'identity_layout':layout,'hidden_assignment':a,'body_baseline_ordinal':unit['body_baseline_ordinal'],'baseline_body_sha256':body_sha,'bound_structural_sha256':structural_sha,'graph_at_task_entry':graph_entry,'learned_state_entry':learned_entry,'learned_state_post':learned_post,'training_records':training,'pretraining_readout':pre,'posttraining_readout':post,'authoritative_training_step_calls':contract.H,'readout_clone_step_calls':expected,'logical_task_step_calls':contract.H+expected,'scientific_assessment_performed':False}; raw['canonical_sha256']=contract.canonical_sha256(raw); return raw
 finally: smoke._close(sim)
def validate_only()->dict[str,Any]:
 v=contract.verify_target(True); t=json.loads(contract.TARGET.read_text()); units=contract.task_units()
 if contract.canonical_sha256(units)!=t['task_contract']['task_units_sha256'] or len(units)!=16 or len({u['task_seed'] for u in units})!=16:raise RuntimeError('unit schedule drift')
 if sum(len(u['readout_keys']) for u in units)!=168 or len({k for u in units for k in u['readout_keys']})!=168:raise RuntimeError('readout key drift')
 return {**v,'unit_schedule_sha256':t['task_contract']['task_units_sha256'],'readout_keys':168,'fresh_task_simulations_constructed':0,'Simulation_step_calls':0}
def _clean_head()->str:
 if subprocess.run(['git','diff','--quiet'],cwd=contract.PROJECT).returncode or subprocess.run(['git','diff','--cached','--quiet'],cwd=contract.PROJECT).returncode:raise RuntimeError('runner requires clean git tree')
 if subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=contract.PROJECT,text=True).strip():raise RuntimeError('runner requires no untracked files')
 return subprocess.check_output(['git','rev-parse','HEAD'],cwd=contract.PROJECT,text=True).strip()
def run(max_workers:int)->int:
 if max_workers!=16:raise RuntimeError('prereg fixes --max-workers 16')
 validation=validate_only(); head=_clean_head()
 if contract.RESULT_ROOT.exists():raise RuntimeError('single-use result root consumed')
 contract.RESULT_ROOT.mkdir(parents=True,exist_ok=False); atomic_json(contract.RESULT_ROOT/'INVOCATION.json',{'schema':'se-knowledge-conditional-ef-invocation-v1','git_head':head,'target_sha256':contract.file_sha256(contract.TARGET),'target_canonical_sha256':validation['canonical_sha256'],'max_workers':16,'single_use_namespace_consumed_on_root_creation':True,'resume_retry_replacement_forbidden':True,'scientific_assessment_performed':False})
 finals=[]; failures=[]
 with ProcessPoolExecutor(max_workers=16) as pool:
  fm={pool.submit(execute_unit,u,str(contract.RESULT_ROOT)):u for u in contract.task_units()}
  for fut in as_completed(fm):
   u=fm[fut]; stem=f"{u['task']}_{u['source_ordinal']:03d}_{u['task_seed']}"
   try:
    raw=fut.result(); p=contract.RESULT_ROOT/'raw'/f'{stem}.json'; atomic_json(p,raw); finals.append({'source_ordinal':u['source_ordinal'],'task':u['task'],'task_seed':u['task_seed'],'path':str(p),'sha256':contract.file_sha256(p),'logical_task_step_calls':raw['logical_task_step_calls']})
   except BaseException as exc:
    failures.append({'source_ordinal':u['source_ordinal'],'task':u['task'],'task_seed':u['task_seed'],'error_type':type(exc).__name__,'error':str(exc)})
 finals.sort(key=lambda x:(x['source_ordinal'],x['task']))
 if failures or len(finals)!=16:
  atomic_json(contract.RESULT_ROOT/'EXECUTION_INVALID.json',{'status':'EXECUTION_INVALID_NO_RERUN','final_raw_count':len(finals),'invalid_units':failures,'result_root_consumed':True,'resume_retry_replacement_forbidden':True}); return 2
 total=sum(x['logical_task_step_calls'] for x in finals)
 if total!=2216: atomic_json(contract.RESULT_ROOT/'EXECUTION_INVALID.json',{'status':'EXECUTION_INVALID_NO_RERUN','reason':'step budget drift','observed':total,'expected':2216}); return 2
 panel={'schema':contract.PANEL_SCHEMA,'status':'FINAL_RAW_PANEL_COMPLETE_UNASSESSED','git_head':head,'target_canonical_sha256':validation['canonical_sha256'],'target_file_sha256':contract.file_sha256(contract.TARGET),'unit_count':16,'E_unit_count':8,'F_unit_count':8,'logical_task_step_calls':total,'finals':finals,'scientific_assessment_performed':False,'result_root_consumed':True,'resume_retry_replacement_forbidden':True}; panel['canonical_sha256']=contract.canonical_sha256(panel); atomic_json(contract.RESULT_ROOT/'raw_panel.json',panel); return 0
def main()->int:
 ap=argparse.ArgumentParser();ap.add_argument('--max-workers',type=int,default=16);ap.add_argument('--validate-only',action='store_true');a=ap.parse_args()
 if a.validate_only: print(json.dumps(validate_only(),ensure_ascii=False,indent=2));return 0
 return run(a.max_workers)
if __name__=='__main__':raise SystemExit(main())
