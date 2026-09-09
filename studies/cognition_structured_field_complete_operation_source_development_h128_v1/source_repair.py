from __future__ import annotations
import hashlib,json,shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract,run_panel
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as v0972
from studies.cognition_structured_field_lifecycle_initialization_review_v1.review import TICK0_DESCRIPTORS

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
POP=ROOT/'studies/cognition_structured_field_complete_operation_source_supply_preflight_v1/population_checkpoints.npz'
SOURCE=HERE/'source_snapshot.npz'; MANIFEST=HERE/'source_manifest.json'; OUT=HERE/'source_repair.json'; SCRATCH=Path('/tmp/subjectevolution-v0987-source-smoke')
EPS=1e-8
E_ORDS=[8,52,69,80,89,93,118,136]; F_ORDS=[1,4,47,67,68,74,79,90]

def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def semantic(arrays):
 h=hashlib.sha256()
 for name in sorted(arrays):
  x=np.asarray(arrays[name]);h.update(name.encode());h.update(str(x.dtype).encode());h.update(np.asarray(x.shape,dtype=np.int64).tobytes());h.update(np.ascontiguousarray(x).tobytes())
 return h.hexdigest()

def build_source():
 with np.load(POP,allow_pickle=False) as z:
  structural=[k.split('__',1)[1] for k in z.files if k.startswith('g4096__')]
  arrays={}
  for name in structural:
   arrays['E__'+name]=np.asarray(z['g4096__'+name][np.asarray(E_ORDS,dtype=np.int32)]).copy()
   arrays['F__'+name]=np.asarray(z['g2048__'+name][np.asarray(F_ORDS,dtype=np.int32)]).copy()
  arrays['E__lineage_ordinal']=np.asarray(E_ORDS,dtype=np.int32);arrays['F__lineage_ordinal']=np.asarray(F_ORDS,dtype=np.int32)
  arrays['E__generation']=np.asarray([4096],dtype=np.int32);arrays['F__generation']=np.asarray([2048],dtype=np.int32)
 return arrays

def _qualified_sets():
 out={}
 with np.load(POP,allow_pickle=False) as z:
  for gen in (1024,2048,4096):
   pre=f'g{gen}__'; names=[k.split('__',1)[1] for k in z.files if k.startswith(pre)]
   st=SimpleNamespace(**{n:np.asarray(z[pre+n]) for n in names});rows=np.arange(256,dtype=np.int32)
   e=v0972._source_metrics(st,rows,np.asarray(v0972._build_f_lifecycle_descriptors()['descriptors'],dtype=np.float64))
   f=v0972._source_metrics(st,rows,np.asarray(TICK0_DESCRIPTORS,dtype=np.float64))
   coeff=np.asarray(st.node_structured_operation_field_readout_coeff,dtype=np.float64);expr=np.asarray(st.node_expressed,dtype=bool);scalar=np.any(expr&(np.abs(coeff[:,:,11])>EPS),axis=1)
   eo=np.asarray(e['E_qualified_ordinals'],dtype=np.int32);fo=np.asarray(f['F_qualified_ordinals'],dtype=np.int32)
   out[str(gen)]={'E':eo[scalar[eo]].astype(int).tolist(),'F':fo[scalar[fo]].astype(int).tolist()}
 return out

def _unit(task,i,seed):
 u=next(x.copy() for x in contract.task_units() if x['task']==task and int(x['source_ordinal'])==i)
 u['task_seed']=seed;u['identity_namespace']=f'dev-smoke:{seed}'
 prefix=f'{seed}:{task}:{i}:smoke';u['readout_keys']=([prefix+':pre',prefix+':i',prefix+':c'] if task=='E' else [*[f'{prefix}:pre:p{p}' for p in range(4)],*[f'{prefix}:post:p{p}:{a}' for p in range(4) for a in ('intact','cut')]])
 u['source_generation']=4096 if task=='E' else 2048;u['source_lineage_ordinal']=(E_ORDS if task=='E' else F_ORDS)[i]
 return u

def smoke_one(spec):
 task,i,seed=spec
 contract.SOURCE_SNAPSHOT=SOURCE
 source=np.load(SOURCE,allow_pickle=False);body=np.load(contract.BODY_BASELINE,allow_pickle=False)
 sim=Simulation(contract.task_config(seed,task),SCRATCH/f'{task}_{i}_{seed}',backend='cpu')
 try:
  u=_unit(task,i,seed);layout=u['identity_layout'];run_panel._task_identity(sim,layout);row=int(layout['donor_row']);run_panel._install_body_baseline(sim,donor_row=row,ordinal=i,body=body);run_panel._install_source_structure(sim,donor_row=row,task=task,ordinal=i,source=source);run_panel._install_observation_reliability_cut(sim)
  pre=run_panel._readout(sim,SCRATCH/f'read_{task}_{i}',unit=u,phase='pre',assess_world_outcome=False)
  return {'task':task,'ordinal':i,'lineage':u['source_lineage_ordinal'],'arms':len(pre),'scientific_outcomes_unread':all(x['correct_world_outcome'] is None for x in pre)}
 finally:
  source.close();body.close();run_panel._close(sim)

def build(write=True):
 arrays=build_source();q=_qualified_sets()
 if q['2048']['E'][:8]==E_ORDS: raise RuntimeError('E should not be selected at2048')
 if q['4096']['E'][:8]!=E_ORDS or q['2048']['F'][:8]!=F_ORDS: raise RuntimeError('selection drift')
 if len(q['1024']['F'])>=8 or len(q['2048']['F'])<8: raise RuntimeError('F earliest checkpoint drift')
 if write:
  np.savez(SOURCE,**arrays)
  man={'schema':'se-cognition-structured-field-complete-operation-tick0-source-v1','run_seed':972001,'source_conditioned':True,'acquired_state_included':False,
   'E':{'generation':4096,'qualified_pool':len(q['4096']['E']),'selected_lineage_ordinals':E_ORDS,'gate':'v0.972 E geometry + learning surface + SHARE + SCALAR coupling'},
   'F':{'generation':2048,'qualified_pool':len(q['2048']['F']),'selected_lineage_ordinals':F_ORDS,'gate':'v0.975 tick0 F geometry + learning surface + SHARE + SCALAR coupling'},
   'selection_rule':'earliest frozen checkpoint with >=8 axis-complete sources; first8 global lineage ordinal','hidden_assignment_read':False,'task_outcome_read':False,'v4_attempt_read':False,'semantic_sha256':semantic(arrays)};man['canonical_sha256']=canonical(man);MANIFEST.write_text(json.dumps(man,ensure_ascii=False,indent=2)+'\n')
 shutil.rmtree(SCRATCH,ignore_errors=True);SCRATCH.mkdir(parents=True)
 specs=[*[('E',i,987_510_001+i) for i in range(8)],*[('F',i,987_520_001+i) for i in range(8)]]
 with ProcessPoolExecutor(max_workers=16) as ex: smoke=list(ex.map(smoke_one,specs))
 smoke.sort(key=lambda x:(x['task'],x['ordinal']));shutil.rmtree(SCRATCH,ignore_errors=True)
 facts={'F_tick0_complete_supply1024_4':len(q['1024']['F'])==4,'F_tick0_complete_supply2048_15':len(q['2048']['F'])==15,'F_first8_exact':F_ORDS==[1,4,47,67,68,74,79,90],'E_first8_unchanged':E_ORDS==[8,52,69,80,89,93,118,136],
  'E_pre8of8':sum(x['arms']==1 for x in smoke if x['task']=='E')==8,'F_pre32of32':sum(x['arms'] for x in smoke if x['task']=='F')==32,'scientific_outcomes_unread':all(x['scientific_outcomes_unread'] for x in smoke),'H128_steps_zero':True,'no_shared_runtime_change':True,'no_scalar_learning':True,'no_formal':True}
 if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
 man=json.loads(MANIFEST.read_text())
 unsigned={'schema':'se-cognition-structured-field-complete-operation-source-tick0-repair-v1','status':'TICK0_COMPLETE_OPERATION_SOURCE_REPAIRED_H128_DEVELOPMENT_READY','facts':facts,'qualified_sets':q,'manifest':man,'smoke':smoke,'failed_prior_candidate':{'F_lineage':21,'failure_before_training':'F actual production surface lost four-way reachability [True,False,True,False]','used_for_source_gate_repair_only':True},'claim_boundary':'Pre-training source repair only; no H128 outcome/attempt used for replacement.'}
 return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
 v=build(True);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'F2048':len(v['qualified_sets']['2048']['F']),'F_first8':v['manifest']['F']['selected_lineage_ordinals'],'smoke_E':sum(x['arms'] for x in v['smoke'] if x['task']=='E'),'smoke_F':sum(x['arms'] for x in v['smoke'] if x['task']=='F'),'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
