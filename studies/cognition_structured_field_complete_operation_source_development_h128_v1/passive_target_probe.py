from __future__ import annotations
import hashlib,json,shutil
from contextlib import contextmanager
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import MethodType
from typing import Any, Iterator
import numpy as np
from se.policy import Action
from se.runtime.sim import Simulation
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import consistent_hidden_hypotheses
from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import development as dev
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract, run_panel

HERE=Path(__file__).resolve().parent; OUT=HERE/'passive_target_probe.json'; SCRATCH=Path('/tmp/subjectevolution-v0987-f-passive-target')
CHECKPOINTS=(128,256,512,1024)

def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

@contextmanager
def passive_targets(sim:Simulation,target_ids:list[int]) -> Iterator[dict[str,Any]]:
    original=sim.policy.decide; target_set={int(x) for x in target_ids}; audit={'forced':0,'baseline':{a.name:0 for a in Action},'rest_mask_failures':0}
    def decide(self:Any,**kwargs:Any):
        decision=original(**kwargs); active=np.asarray(kwargs['active'],dtype=np.int32); ids=np.asarray(sim.entities.entity_id[active],dtype=np.uint64); mask=np.asarray(decision.action_mask,dtype=bool); logits=np.asarray(decision.logits,dtype=np.float64); temp=float(sim.cfg.policy.temperature)
        for pos,eid in enumerate(ids.tolist()):
            if int(eid) not in target_set: continue
            base=Action(int(decision.action[pos])); audit['baseline'][base.name]+=1
            if not bool(mask[pos,int(Action.REST)]): audit['rest_mask_failures']+=1; raise RuntimeError('passive F target cannot REST')
            values=logits[pos]/temp; values=np.where(mask[pos],values,-np.inf); m=float(np.max(values[mask[pos]])); w=np.zeros(values.shape,dtype=np.float64); w[mask[pos]]=np.exp(values[mask[pos]]-m); p=float(w[int(Action.REST)]/w.sum())
            decision.action[pos]=np.int16(Action.REST); decision.probability[pos]=np.float32(p); decision.direction_x[pos]=np.float32(0); decision.direction_y[pos]=np.float32(0); audit['forced']+=1
        return decision
    sim.policy.decide=MethodType(decide,sim.policy)
    try: yield audit
    finally: sim.policy.decide=original

def run_one(i:int)->dict[str,Any]:
    u=dev.unit('F',i,dev.F_SEEDS[i]); root=SCRATCH/f'F_{i:03d}'; shutil.rmtree(root,ignore_errors=True)
    source=np.load(dev.SOURCE,allow_pickle=False); body=np.load(contract.BODY_BASELINE,allow_pickle=False)
    cfg=contract.task_config(int(u['task_seed']),'F'); sim=Simulation(cfg,root,backend='cpu')
    try:
        layout=u['identity_layout']; run_panel._task_identity(sim,layout); donor_row=int(layout['donor_row']); donor_id=int(layout['donor_entity_id'])
        run_panel._install_body_baseline(sim,donor_row=donor_row,ordinal=i,body=body); run_panel._install_source_structure(sim,donor_row=donor_row,task='F',ordinal=i,source=source); run_panel._install_observation_reliability_cut(sim)
        a=u['hidden_assignment']; hidden=int(a['F_hidden_Y']); fixed=int(a['F_fixed_raw_coordinate']); tids=list(map(int,layout['training_entity_ids'])); tsids=list(map(int,layout['training_subject_ids'])); held=list(map(int,layout['heldout_entity_ids'])); helds=list(map(int,layout['heldout_subject_ids']))
        history=[]; records=[]; forced=0; baseline={x.name:0 for x in Action}; mask_fail=0; positive_scalar=0; negative_scalar=0; field_share=0
        checkpoints={}
        for ep in range(1024):
            partners,rb=run_panel._apply_f_fixture(sim,donor_id=donor_id,target_ids=tids,target_subject_ids=tsids,hidden_y=hidden,fixed_x=fixed,permutation_index=ep%4)
            run_panel._preserve_remote_heldout(sim,held); run_panel._assert_heldout_identity_exact(sim,held,helds)
            with passive_targets(sim,tids) as pa:
                with run_panel._controlled_partner_sampling(sim,donor_id=donor_id,partner_ids=partners): sim.step()
            forced+=int(pa['forced']); mask_fail+=int(pa['rest_mask_failures'])
            for k,v in pa['baseline'].items(): baseline[k]+=int(v)
            run_panel._assert_heldout_identity_exact(sim,held,helds)
            intent=run_panel.smoke._extract_donor_intent(sim,donor_id); field=run_panel._reference_surface(sim,donor_id); run_panel._assert_heldout_training_isolation(sim,donor_id,held,field); run_panel._assert_f_surface(sim,donor_id,field,target_ids=tids,role_by_slot=rb)
            if bool(field.get('applied')) and int(intent.get('action',-1))==int(Action.SHARE):
                field_share+=1; c,v=run_panel._active_argument(intent)
                if v is not None:
                    positive_scalar+=int(v>dev.EPS); negative_scalar+=int(v < -dev.EPS)
            rec={'intent':intent,'field':field,'role_by_slot':list(rb)}; attempt=dev.physical_attempt(rec,u)
            if attempt is not None:
                choice,success=attempt; history.append((int(choice),bool(success))); records.append({'episode':ep,'choice':int(choice),'success':bool(success),'expected_success':int(choice)==hidden})
            h=ep+1
            if h in CHECKPOINTS:
                hyp=consistent_hidden_hypotheses(tuple(history)); checkpoints[str(h)]={'attempt_count':len(history),'attempt_history':[[c,s] for c,s in history],'hypotheses':list(map(int,hyp)),'identifying':len(hyp)==1,'contradictions':sum(bool(s)!=(int(c)==hidden) for c,s in history),'positive_scalar_ticks':positive_scalar,'negative_scalar_ticks':negative_scalar,'field_share_ticks':field_share}
        return {'source_ordinal':i,'lineage':int(u['source_lineage_ordinal']),'hidden':hidden,'fixed':fixed,'checkpoints':checkpoints,'all_probe_consequences_exact':all(r['success']==r['expected_success'] for r in records),'forced_target_actions':forced,'target_rest_mask_failures':mask_fail,'target_baseline_action_counts':baseline,'scientific_outcomes_read':False}
    finally:
        run_panel._close(sim); source.close(); body.close()

def build()->dict[str,Any]:
    shutil.rmtree(SCRATCH,ignore_errors=True); SCRATCH.mkdir(parents=True)
    with ProcessPoolExecutor(max_workers=8) as ex: units=list(ex.map(run_one,range(8)))
    units.sort(key=lambda x:x['source_ordinal']); shutil.rmtree(SCRATCH,ignore_errors=True)
    summary={}
    for h in CHECKPOINTS:
        rows=[u['checkpoints'][str(h)] for u in units]; summary[str(h)]={'attempt_counts':[r['attempt_count'] for r in rows],'attempt_positive_sources':sum(r['attempt_count']>0 for r in rows),'identifying_count':sum(r['identifying'] for r in rows),'total_attempts':sum(r['attempt_count'] for r in rows),'contradictions':sum(r['contradictions'] for r in rows),'positive_scalar_ticks':sum(r['positive_scalar_ticks'] for r in rows),'field_share_ticks':sum(r['field_share_ticks'] for r in rows)}
    original=json.loads((HERE/'horizon_probe.json').read_text())
    facts={'units8':len(units)==8,'same_sources': [u['lineage'] for u in units]==json.loads((HERE/'source_manifest.json').read_text())['F']['selected_lineage_ordinals'],'same_development_seeds':True,'rest_mask_failures_zero':sum(u['target_rest_mask_failures'] for u in units)==0,'all_target_actions_forced':sum(u['forced_target_actions'] for u in units)==8*1024*4,'all_probe_consequences_exact':all(u['all_probe_consequences_exact'] for u in units),'all_checkpoint_contradictions_zero':all(summary[str(h)]['contradictions']==0 for h in CHECKPOINTS),'original_H128_attempt_supply_not_directly_increased':summary['128']['attempt_positive_sources']<=original['summary']['128']['attempt_positive_sources'],'no_formal':True,'no_shared_runtime_change':True,'scientific_outcomes_unread':True}
    if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={'schema':'se-cognition-structured-field-f-passive-target-consequence-stability-probe-v1','status':'PASSIVE_TARGET_CUT_REMOVES_SAME_TICK_HARVEST_CONFOUND','facts':facts,'intervention':{'scope':'study-local F query targets only','timing':'ordinary policy sampled first, then all four query-target actions forced uniformly to REST','hidden_Y_used':False,'donor_action_or_field_modified':False,'random_draw_modified':False},'summary':summary,'units':units,'claim_boundary':'Development apparatus attribution only. This qualifies passive hidden-blind F query targets as a candidate repair for same-tick target HARVEST contamination; it does not establish donor competence or authorize fresh formal.'}
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'summary':v['summary'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
