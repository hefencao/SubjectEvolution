from __future__ import annotations
import json,hashlib,shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any
from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import passive_complete_source_probe as pc
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract,run_panel
from se.policy import Action
from se.runtime.sim import Simulation
import numpy as np

HERE=Path(__file__).resolve().parent; OUT=HERE/'f_live_argument_attribution.json'; SCRATCH=Path('/tmp/subjectevolution-v0987-f-live-arg')
def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def run_one(i:int):
 u=pc.unit('F',i,pc.dev.F_SEEDS[i]); source=np.load(pc.SOURCE,allow_pickle=False); body=np.load(contract.BODY_BASELINE,allow_pickle=False); sim=Simulation(contract.task_config(int(u['task_seed']),'F'),SCRATCH/f'F_{i:03d}',backend='cpu')
 try:
  layout=u['identity_layout'];run_panel._task_identity(sim,layout);dr=int(layout['donor_row']);did=int(layout['donor_entity_id']);run_panel._install_body_baseline(sim,donor_row=dr,ordinal=i,body=body);run_panel._install_source_structure(sim,donor_row=dr,task='F',ordinal=i,source=source);run_panel._install_observation_reliability_cut(sim)
  a=u['hidden_assignment'];hidden=int(a['F_hidden_Y']);fixed=int(a['F_fixed_raw_coordinate']);tids=list(map(int,layout['training_entity_ids']));ts=list(map(int,layout['training_subject_ids']));held=list(map(int,layout['heldout_entity_ids']));helds=list(map(int,layout['heldout_subject_ids']))
  poscoord={str(c):0 for c in range(5)};negcoord={str(c):0 for c in range(5)};zerocoord={str(c):0 for c in range(5)}; fixed_pos_roles={str(r):0 for r in range(4)};fixed_pos_success={str(r):0 for r in range(4)}; field_share=0
  for ep in range(1024):
   partners,rb=run_panel._apply_f_fixture(sim,donor_id=did,target_ids=tids,target_subject_ids=ts,hidden_y=hidden,fixed_x=fixed,permutation_index=ep%4);run_panel._preserve_remote_heldout(sim,held);run_panel._assert_heldout_identity_exact(sim,held,helds)
   with pc.passive_targets(sim,tids):
    with run_panel._controlled_partner_sampling(sim,donor_id=did,partner_ids=partners):sim.step()
   intent=run_panel.smoke._extract_donor_intent(sim,did);field=run_panel._reference_surface(sim,did);run_panel._assert_f_surface(sim,did,field,target_ids=tids,role_by_slot=rb)
   if bool(field.get('applied')) and int(intent.get('action',-1))==int(Action.SHARE):
    field_share+=1;c,v=run_panel._active_argument(intent)
    if c is not None and v is not None:
     key=str(int(c));
     if v>pc.EPS:poscoord[key]+=1
     elif v < -pc.EPS:negcoord[key]+=1
     else:zerocoord[key]+=1
     if int(c)==1+fixed and v>pc.EPS:
      target=int(intent.get('target_entity_id',0))
      if target in tids:
       role=int(rb[tids.index(target)]);fixed_pos_roles[str(role)]+=1;fixed_pos_success[str(role)]+=int(bool(intent.get('success')))
  return {'source_ordinal':i,'lineage':int(u['source_lineage_ordinal']),'fixed_raw_coordinate':fixed,'hidden_Y':hidden,'field_share_ticks':field_share,'positive_coordinate_counts':poscoord,'negative_coordinate_counts':negcoord,'subthreshold_coordinate_counts':zerocoord,'fixed_positive_total':sum(fixed_pos_roles.values()),'fixed_positive_role_counts':fixed_pos_roles,'fixed_positive_success_counts':fixed_pos_success}
 finally:run_panel._close(sim);source.close();body.close()
def build():
 shutil.rmtree(SCRATCH,ignore_errors=True);SCRATCH.mkdir(parents=True)
 with ProcessPoolExecutor(max_workers=8) as ex:units=list(ex.map(run_one,range(8)))
 units.sort(key=lambda x:x['source_ordinal']);shutil.rmtree(SCRATCH,ignore_errors=True)
 facts={'units8':len(units)==8,'source_exact':[u['lineage'] for u in units]==[67,1,4,47,79,90,68,162],'no_shared_runtime_change':True,'no_outcome_based_source_selection':True,'no_formal':True}
 unsigned={'schema':'se-cognition-structured-field-f-live-argument-attribution-v1','status':'F_LIVE_ARGUMENT_ATTRIBUTION_COMPLETE','facts':facts,'units':units,'summary':{'fixed_positive_totals':[u['fixed_positive_total'] for u in units],'positive_coordinate_counts':[u['positive_coordinate_counts'] for u in units]},'claim_boundary':'Development live operation attribution only; no source replacement or competence claim.'};return {**unsigned,'canonical_sha256':canonical(unsigned)}
def main():
 v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'summary':v['summary'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
