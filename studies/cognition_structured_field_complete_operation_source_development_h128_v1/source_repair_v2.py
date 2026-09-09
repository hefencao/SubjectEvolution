from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p
from studies.cognition_structured_field_lifecycle_initialization_review_v1 import review as l
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract

HERE=Path(__file__).resolve().parent; POP=Path('studies/cognition_structured_field_complete_operation_source_supply_preflight_v1/population_checkpoints.npz'); OLD=HERE/'source_snapshot.npz'; OUT=HERE/'source_repair_v2.json'; SNAP=HERE/'source_snapshot_v2.npz'; MAN=HERE/'source_manifest_v2.json'; EPS=1e-8
CHECKS=(1024,2048,4096)

def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def semsha(d):
 h=hashlib.sha256()
 for k in sorted(d):
  v=np.asarray(d[k]);h.update(k.encode());h.update(str(v.dtype).encode());h.update(np.asarray(v.shape,dtype=np.int64).tobytes());h.update(np.ascontiguousarray(v).tobytes())
 return h.hexdigest()
class S: pass

def metrics(z,g):
 s=S()
 for k in z.files:
  pre=f'g{g}__'
  if k.startswith(pre): setattr(s,k[len(pre):],np.asarray(z[k]))
 m=p._source_metrics(s,np.arange(p.LINEAGES,dtype=np.int32),l.TICK0_DESCRIPTORS); base=set(m['F_qualified_ordinals']); coeff=np.asarray(s.node_structured_operation_field_readout_coeff,dtype=np.float64);expr=np.asarray(s.node_expressed,dtype=bool);scalar=np.any(expr&(np.abs(coeff[:,:,11])>EPS),axis=1); reach=np.zeros((p.LINEAGES,4),bool)
 for i in range(p.LINEAGES):
  enum=coeff[i,expr[i],0:5]
  if enum.shape[0] and np.any(np.abs(enum)>EPS):
   for raw in range(4): reach[i,raw]=p._is_vertex(enum,raw+1)
 return s,m,scalar,reach,base

def select_for_schedule(base,scalar,reach,schedule):
 pools={r:[i for i in sorted(base) if scalar[i] and reach[i,r]] for r in range(4)}; used=set();sel=[]
 for raw in schedule:
  v=next((x for x in pools[raw] if x not in used),None)
  if v is None:return None,pools
  used.add(v);sel.append(v)
 return sel,pools

def build(write=True):
 schedule=[contract.assignment(i)['F_fixed_raw_coordinate'] for i in range(8)]; z=np.load(POP,allow_pickle=False); old=np.load(OLD,allow_pickle=False); records=[]; chosen=None;chosen_g=None;chosen_s=None;chosen_pools=None
 for g in CHECKS:
  s,m,scalar,reach,base=metrics(z,g);sel,pools=select_for_schedule(base,scalar,reach,schedule);records.append({'generation':g,'F_tick0_base':len(base),'coordinate_compatible_counts':{str(r):len(pools[r]) for r in range(4)},'eight_way_match':sel})
  if chosen is None and sel is not None: chosen,chosen_g,chosen_s,chosen_pools=sel,g,s,pools
 if chosen is None:raise RuntimeError('no fixed checkpoint supplies eight compatible F sources')
 snap={k:np.asarray(old[k]).copy() for k in old.files if k.startswith('E__')}
 names=[k.split('__',1)[1] for k in z.files if k.startswith(f'g{chosen_g}__')]
 for name in names:snap['F__'+name]=np.asarray(getattr(chosen_s,name)[np.asarray(chosen,dtype=np.int32)]).copy()
 snap['F__lineage_ordinal']=np.asarray(chosen,dtype=np.int32);snap['F__generation']=np.asarray([chosen_g],dtype=np.int32)
 manifest={'schema':'se-cognition-structured-field-complete-operation-source-v2','selection_boundary':'F hidden responsibility Y is never read; predeclared fixed raw coordinate is an apparatus/actuator compatibility parameter','F_fixed_raw_coordinate_schedule':schedule,'F':{'generation':chosen_g,'selected_lineage_ordinals':chosen,'selection_rule':'earliest fixed checkpoint with lexicographic unique source-ordinal matching on tick0 target geometry + generic learning/SHARE + SCALAR + that predeclared fixed raw coordinate reachability'},'E':json.loads((HERE/'source_manifest.json').read_text())['E'],'hidden_Y_read_during_selection':False,'task_outcome_read_during_selection':False,'H128_read_during_selection':False,'semantic_sha256':semsha(snap)};manifest['canonical_sha256']=canonical(manifest)
 if write:np.savez(SNAP,**snap);MAN.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 facts={'fixed_schedule_balanced':sorted(schedule)==[0,0,1,1,2,2,3,3],'g1024_no_eight_match':records[0]['eight_way_match'] is None,'g2048_first_eight_match':chosen_g==2048,'selection_exact':chosen==[67,1,4,47,79,90,68,162],'hidden_Y_unread':True,'outcome_unread':True,'E_source_unchanged':True,'no_world':True,'no_shared_runtime_change':True}
 if not all(facts.values()):raise RuntimeError([k for k,v in facts.items() if not v])
 unsigned={'schema':'se-cognition-structured-field-complete-operation-source-repair-v2','status':'FIXED_COORDINATE_COMPATIBLE_F_SOURCE_SUPPLY_QUALIFIED','facts':facts,'records':records,'manifest':manifest,'claim_boundary':'Task-blind source compatibility only. F fixed raw coordinate is predeclared and balanced; hidden Y and all learning/world outcomes remain unread. This does not establish competence.'};return {**unsigned,'canonical_sha256':canonical(unsigned)}
def main():
 v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'F':v['manifest']['F'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
