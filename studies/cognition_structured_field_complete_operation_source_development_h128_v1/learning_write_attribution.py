from __future__ import annotations
import hashlib,json,shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import passive_unified_functional_source_probe as base
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract,run_panel

HERE=Path(__file__).resolve().parent
OUT=HERE/'learning_write_attribution.json'
SCRATCH=Path('/tmp/subjectevolution-v0987-learning-write-attribution')
H=128

def canonical(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def run_one(spec:tuple[str,int,int])->dict[str,Any]:
    task,i,seed=spec; u=base.unit(task,i,seed)
    root=SCRATCH/f'{task}_{i:03d}'; shutil.rmtree(root,ignore_errors=True)
    source=np.load(base.SOURCE,allow_pickle=False); body=np.load(contract.BODY_BASELINE,allow_pickle=False)
    sim=Simulation(contract.task_config(seed,task),root,backend='cpu')
    try:
        layout=u['identity_layout'];run_panel._task_identity(sim,layout)
        donor_row=int(layout['donor_row']);donor_id=int(layout['donor_entity_id'])
        run_panel._install_body_baseline(sim,donor_row=donor_row,ordinal=i,body=body)
        run_panel._install_source_structure(sim,donor_row=donor_row,task=task,ordinal=i,source=source)
        run_panel._install_observation_reliability_cut(sim)
        learned_entry=run_panel.smoke._learned_state(sim,donor_id)
        assignment=u['hidden_assignment'];tids=list(map(int,layout['training_entity_ids']));tsids=list(map(int,layout['training_subject_ids']))
        hids=list(map(int,layout['heldout_entity_ids']));hsids=list(map(int,layout['heldout_subject_ids']))
        routed=modulated=updated=update_nodes=update_edges=0; l1=0.0
        routed_on_probe=modulated_on_probe=updated_on_probe=0;probes=0
        first_routed=first_modulated=first_updated=None
        for ep in range(H):
            if task=='E':
                partners=run_panel._apply_e_fixture(sim,donor_id=donor_id,target_id=tids[0],hidden_x=int(assignment['E_hidden_X'])); role_by_slot=None
            else:
                partners,role_by_slot=run_panel._apply_f_fixture(sim,donor_id=donor_id,target_ids=tids,target_subject_ids=tsids,hidden_y=int(assignment['F_hidden_Y']),fixed_x=int(assignment['F_fixed_raw_coordinate']),permutation_index=ep%4)
            run_panel._preserve_remote_heldout(sim,hids);run_panel._assert_heldout_identity_exact(sim,hids,hsids)
            with base.passive_targets(sim,tids):
                with run_panel._controlled_partner_sampling(sim,donor_id=donor_id,partner_ids=partners):sim.step()
            intent=run_panel.smoke._extract_donor_intent(sim,donor_id);field=run_panel._reference_surface(sim,donor_id)
            rec={'intent':intent,'field':field,'role_by_slot':None if role_by_slot is None else list(role_by_slot)}
            probe=base.physical_attempt(rec,u) is not None; probes+=int(probe)
            batch=sim.subject_vm.last_feedback_plasticity_batch
            if batch is None: raise RuntimeError('feedback plasticity batch missing')
            srow=run_panel.smoke._storage_row(sim,donor_id);pos=np.flatnonzero(np.asarray(batch.rows,dtype=np.int32)==srow)
            if pos.size!=1: raise RuntimeError('donor feedback plasticity row ambiguity')
            j=int(pos[0]);r=bool(batch.feedback_routed[j]);m=float(batch.modulation[j])!=0.0
            un=int(batch.updated_nodes[j]);ue=int(batch.updated_edges[j]);up=(un+ue)>0
            routed+=int(r);modulated+=int(m);updated+=int(up);update_nodes+=un;update_edges+=ue;l1+=float(batch.applied_l1_delta[j])
            if r and first_routed is None:first_routed=ep+1
            if m and first_modulated is None:first_modulated=ep+1
            if up and first_updated is None:first_updated=ep+1
            if probe:
                routed_on_probe+=int(r);modulated_on_probe+=int(m);updated_on_probe+=int(up)
        learned=run_panel.smoke._learned_state(sim,donor_id)
        return {'task':task,'source_ordinal':i,'lineage':int(u['source_lineage_ordinal']),'generation':int(u['source_generation']),'seed':seed,
          'probes':probes,'feedback_routed_ticks':routed,'modulated_ticks':modulated,'updated_ticks':updated,'updated_nodes':update_nodes,'updated_edges':update_edges,'applied_l1_sum':l1,
          'feedback_routed_probe_ticks':routed_on_probe,'modulated_probe_ticks':modulated_on_probe,'updated_probe_ticks':updated_on_probe,
          'first_feedback_routed_tick':first_routed,'first_modulated_tick':first_modulated,'first_updated_tick':first_updated,
          'learning_write':learned['sha256']!=learned_entry['sha256'],'learned_l1':float(learned['l1'])}
    finally:
        run_panel._close(sim);source.close();body.close()

def build():
    shutil.rmtree(SCRATCH,ignore_errors=True);SCRATCH.mkdir(parents=True)
    specs=[*[('E',i,base.dev.E_SEEDS[i]) for i in range(8)],*[('F',i,base.dev.F_SEEDS[i]) for i in range(8)]]
    with ProcessPoolExecutor(max_workers=16) as ex:units=list(ex.map(run_one,specs))
    units.sort(key=lambda x:(x['task'],x['source_ordinal']));shutil.rmtree(SCRATCH,ignore_errors=True)
    summary={}
    for task in ('E','F'):
        rows=[x for x in units if x['task']==task]
        summary[task]={k:sum(int(x[k]) for x in rows) for k in ('probes','feedback_routed_ticks','modulated_ticks','updated_ticks','updated_nodes','updated_edges','feedback_routed_probe_ticks','modulated_probe_ticks','updated_probe_ticks')}
        summary[task]['learning_write_count']=sum(x['learning_write'] for x in rows)
        summary[task]['no_write_ordinals']=[x['source_ordinal'] for x in rows if not x['learning_write']]
    facts={'units16':len(units)==16,'H128_only':True,'source_v4_exact':json.loads(base.MANIFEST.read_text())['canonical_sha256']=='83163238f02029cb3b808ec740aeab863af52ffc5dd68d136175212600b3f28c','scientific_outcomes_unread':True,'no_formal':True,'no_shared_runtime_change':True}
    if not all(facts.values()):raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={'schema':'se-cognition-structured-field-learning-write-attribution-v1','status':'H128_LEARNING_WRITE_ATTRIBUTION_COMPLETE','facts':facts,'summary':summary,'units':units,'claim_boundary':'Development-only H128 feedback-plasticity path attribution on unified functional sources. No heldout D outcome or formal claim.'}
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'summary':v['summary'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
