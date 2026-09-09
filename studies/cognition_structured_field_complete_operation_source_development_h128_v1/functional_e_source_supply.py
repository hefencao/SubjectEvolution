from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from types import MethodType
import numpy as np,json,shutil
from se.policy import Action
from se.runtime.sim import Simulation
from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1 import preflight as p
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract,run_panel
from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import passive_complete_source_probe as pc
POP={4096:'studies/cognition_structured_field_complete_operation_source_supply_preflight_v1/population_checkpoints.npz',8192:'studies/cognition_structured_field_complete_operation_source_development_h128_v1/population_checkpoint_8192.npz'};EPS=1e-8
class S:pass
class Src:
 def __init__(self,d):self.d=d;self.files=list(d)
 def __getitem__(self,k):return self.d[k]
@contextmanager
def force(sim,did,tid):
 orig=sim.policy.decide
 def w(self,**kw):
  d=orig(**kw);a=np.asarray(kw['active'],dtype=np.int32);ids=np.asarray(sim.entities.entity_id[a],dtype=np.uint64);m=np.asarray(d.action_mask,dtype=bool)
  for j,e in enumerate(ids.tolist()):
   if int(e)==did:
    if not m[j,int(Action.SHARE)]:raise RuntimeError('share masked')
    d.action[j]=np.int16(Action.SHARE)
   elif int(e)==tid:
    if not m[j,int(Action.REST)]:raise RuntimeError('rest masked')
    d.action[j]=np.int16(Action.REST);d.direction_x[j]=0;d.direction_y[j]=0
  return d
 sim.policy.decide=MethodType(w,sim.policy)
 try:yield
 finally:sim.policy.decide=orig

def load(g):
 z=np.load(POP[g],allow_pickle=False);s=S();pre=f'g{g}__'
 for k in z.files:
  if k.startswith(pre):setattr(s,k[len(pre):],np.asarray(z[k]))
 m=p._source_metrics(s,np.arange(256,dtype=np.int32),np.asarray(p._build_f_lifecycle_descriptors()['descriptors'],dtype=np.float64));coeff=np.asarray(s.node_structured_operation_field_readout_coeff,dtype=np.float64);expr=np.asarray(s.node_expressed,dtype=bool);sc=np.any(expr&(np.abs(coeff[:,:,11])>p.EPS),axis=1);pool=[x for x in m['E_qualified_ordinals'] if sc[x]];arr={n:np.asarray(getattr(s,n)).copy() for n in s.__dict__};z.close();return pool,arr

def ev(a):
 g,so,lin,arr=a;seed=987_440_001+so;u=pc.unit('E',so,seed);one={f'E__{n}':np.asarray(v[lin:lin+1]).copy() for n,v in arr.items()};src=Src(one);body=np.load(contract.BODY_BASELINE,allow_pickle=False);sim=Simulation(contract.task_config(seed,'E'),Path(f'/tmp/v0987-efunc-{g}-{so}-{lin}'),backend='cpu')
 try:
  lay=u['identity_layout'];run_panel._task_identity(sim,lay);dr=int(lay['donor_row']);did=int(lay['donor_entity_id']);tid=int(lay['training_entity_ids'][0]);run_panel._install_body_baseline(sim,donor_row=dr,ordinal=so,body=body);run_panel._install_source_structure(sim,donor_row=dr,task='E',ordinal=0,source=src);run_panel._install_observation_reliability_cut(sim);partners=run_panel._apply_e_fixture(sim,donor_id=did,target_id=tid,hidden_x=0);trow=run_panel.smoke._world_row(sim,tid);run_panel.smoke._neutralize_storage_loci(sim,[trow])
  with force(sim,did,tid):
   with run_panel._controlled_partner_sampling(sim,donor_id=did,partner_ids=partners):
    with run_panel.smoke._readout_write_cut():sim.step()
  b=sim.subject_vm.last_structured_operation_field_readout_batch;row=run_panel.smoke._storage_row(sim,did);pos=int(np.flatnonzero(np.asarray(b.rows)==row)[0]);scalar=float(np.asarray(b.scalar_values)[pos]);probs=np.asarray(b.argument_probabilities[pos],dtype=float).tolist();return {'g':g,'so':so,'lin':lin,'scalar':scalar,'functional':scalar>EPS,'probs':probs}
 finally:run_panel._close(sim);body.close()
def matching(options):
 def dfs(i,used,sel):
  if i==8:return sel.copy()
  for x in options[i]:
   if x[1] in used:continue
   used.add(x[1]);sel.append(x);r=dfs(i+1,used,sel)
   if r:return r
   sel.pop();used.remove(x[1])
  return None
 return dfs(0,set(),[])
def main():
 rows=[]
 for g in (4096,8192):
  pool,arr=load(g);spec=[(g,so,lin,arr) for so in range(8) for lin in pool]
  with ProcessPoolExecutor(max_workers=16) as ex:rows.extend(ex.map(ev,spec))
  opts={i:sorted((r['g'],r['lin']) for r in rows if r['so']==i and r['functional']) for i in range(8)};m=matching(opts);print('g through',g,'counts',{i:len(opts[i]) for i in opts},'match',m)
  if m:
   open('studies/cognition_structured_field_complete_operation_source_development_h128_v1/functional_e_source_supply.json','w').write(json.dumps({'rows':rows,'options':{str(i):opts[i] for i in opts},'matching':m},indent=2)+'\n');break
if __name__=='__main__':main()
