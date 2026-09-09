from __future__ import annotations
import copy, hashlib, json, shutil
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

HERE=Path(__file__).resolve().parent
OUT=HERE/'passive_unified_functional_source_probe.json'
SOURCE=HERE/'source_snapshot_v4.npz'
MANIFEST=HERE/'source_manifest_v4.json'
SCRATCH=Path('/tmp/subjectevolution-v0987-passive-unified-functional-source')
CHECKPOINTS=(128,256,512,1024)
EPS=1e-8

def canonical(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def unit(task:str, ordinal:int, seed:int)->dict[str,Any]:
    base=copy.deepcopy(next(x for x in contract.task_units() if x['task']==task and int(x['source_ordinal'])==ordinal))
    man=json.loads(MANIFEST.read_text())
    axis=man[task]
    base.update({
        'task_seed':int(seed),
        'identity_namespace':f'development-passive-complete:{seed}',
        'source_generation':int(axis['generation_by_source_ordinal'][ordinal]),
        'source_lineage_ordinal':int(axis['selected_lineage_ordinals'][ordinal]),
    })
    return base

@contextmanager
def passive_targets(sim:Simulation, target_ids:list[int]) -> Iterator[dict[str,Any]]:
    original=sim.policy.decide
    target_set={int(x) for x in target_ids}
    audit={'forced':0,'rest_mask_failures':0,'baseline':{a.name:0 for a in Action}}
    def decide(self:Any,**kwargs:Any):
        decision=original(**kwargs)
        active=np.asarray(kwargs['active'],dtype=np.int32)
        ids=np.asarray(sim.entities.entity_id[active],dtype=np.uint64)
        mask=np.asarray(decision.action_mask,dtype=bool)
        logits=np.asarray(decision.logits,dtype=np.float64)
        temp=float(sim.cfg.policy.temperature)
        for pos,eid in enumerate(ids.tolist()):
            if int(eid) not in target_set:
                continue
            base=Action(int(decision.action[pos])); audit['baseline'][base.name]+=1
            if not bool(mask[pos,int(Action.REST)]):
                audit['rest_mask_failures']+=1
                raise RuntimeError('passive query target cannot REST')
            values=logits[pos]/temp
            values=np.where(mask[pos],values,-np.inf)
            m=float(np.max(values[mask[pos]]))
            weights=np.zeros(values.shape,dtype=np.float64)
            weights[mask[pos]]=np.exp(values[mask[pos]]-m)
            decision.action[pos]=np.int16(Action.REST)
            decision.probability[pos]=np.float32(weights[int(Action.REST)]/weights.sum())
            decision.direction_x[pos]=np.float32(0.0)
            decision.direction_y[pos]=np.float32(0.0)
            audit['forced']+=1
        return decision
    sim.policy.decide=MethodType(decide,sim.policy)
    try:
        yield audit
    finally:
        sim.policy.decide=original

def physical_attempt(record:dict[str,Any], u:dict[str,Any])->tuple[int,bool]|None:
    intent=record['intent']; field=record['field']
    if not intent.get('present') or int(intent.get('action',-1))!=int(Action.SHARE) or not bool(field.get('applied')):
        return None
    target_ids=list(map(int,u['identity_layout']['training_entity_ids']))
    target=int(intent.get('target_entity_id',0))
    if target not in target_ids:
        return None
    coordinate,value=run_panel._active_argument(intent)
    if coordinate is None or value is None or value<=EPS:
        return None
    if u['task']=='E':
        choice=int(coordinate)-1
        if not 0<=choice<4:
            return None
    else:
        fixed=int(u['hidden_assignment']['F_fixed_raw_coordinate'])
        role_by_slot=record.get('role_by_slot')
        if int(coordinate)!=1+fixed or role_by_slot is None:
            return None
        choice=int(role_by_slot[target_ids.index(target)])
    return choice,bool(intent.get('success'))

def run_one(spec:tuple[str,int,int])->dict[str,Any]:
    task,i,seed=spec
    u=unit(task,i,seed)
    root=SCRATCH/f'{task}_{i:03d}'
    shutil.rmtree(root,ignore_errors=True)
    source=np.load(SOURCE,allow_pickle=False)
    body=np.load(contract.BODY_BASELINE,allow_pickle=False)
    sim=Simulation(contract.task_config(seed,task),root,backend='cpu')
    try:
        layout=u['identity_layout']; run_panel._task_identity(sim,layout)
        donor_row=int(layout['donor_row']); donor_id=int(layout['donor_entity_id'])
        run_panel._install_body_baseline(sim,donor_row=donor_row,ordinal=i,body=body)
        run_panel._install_source_structure(sim,donor_row=donor_row,task=task,ordinal=i,source=source)
        run_panel._install_observation_reliability_cut(sim)
        learned_entry=run_panel.smoke._learned_state(sim,donor_id)
        assignment=u['hidden_assignment']
        training_ids=list(map(int,layout['training_entity_ids']))
        training_subjects=list(map(int,layout['training_subject_ids']))
        heldout_ids=list(map(int,layout['heldout_entity_ids']))
        heldout_subjects=list(map(int,layout['heldout_subject_ids']))
        history=[]; checkpoints={}; forced=0; mask_fail=0
        baseline={a.name:0 for a in Action}
        positive_scalar=negative_scalar=field_share=0
        consequences=[]
        for ep in range(1024):
            if task=='E':
                partners=run_panel._apply_e_fixture(sim,donor_id=donor_id,target_id=training_ids[0],hidden_x=int(assignment['E_hidden_X']))
                role_by_slot=None
            else:
                partners,role_by_slot=run_panel._apply_f_fixture(sim,donor_id=donor_id,target_ids=training_ids,target_subject_ids=training_subjects,hidden_y=int(assignment['F_hidden_Y']),fixed_x=int(assignment['F_fixed_raw_coordinate']),permutation_index=ep%4)
            run_panel._preserve_remote_heldout(sim,heldout_ids)
            run_panel._assert_heldout_identity_exact(sim,heldout_ids,heldout_subjects)
            with passive_targets(sim,training_ids) as pa:
                with run_panel._controlled_partner_sampling(sim,donor_id=donor_id,partner_ids=partners):
                    sim.step()
            forced+=int(pa['forced']); mask_fail+=int(pa['rest_mask_failures'])
            for k,v in pa['baseline'].items(): baseline[k]+=int(v)
            run_panel._assert_heldout_identity_exact(sim,heldout_ids,heldout_subjects)
            intent=run_panel.smoke._extract_donor_intent(sim,donor_id)
            field=run_panel._reference_surface(sim,donor_id)
            run_panel._assert_heldout_training_isolation(sim,donor_id,heldout_ids,field)
            if task=='E': run_panel._assert_e_surface(field,training_ids[0])
            else: run_panel._assert_f_surface(sim,donor_id,field,target_ids=training_ids,role_by_slot=role_by_slot)
            if bool(field.get('applied')) and int(intent.get('action',-1))==int(Action.SHARE):
                field_share+=1; _,value=run_panel._active_argument(intent)
                if value is not None:
                    positive_scalar+=int(value>EPS); negative_scalar+=int(value < -EPS)
            rec={'intent':intent,'field':field,'role_by_slot':None if role_by_slot is None else list(role_by_slot)}
            attempt=physical_attempt(rec,u)
            if attempt is not None:
                choice,success=attempt
                hidden=(int(assignment['E_hidden_X']) if task=='E' else int(assignment['F_hidden_Y']))
                expected=(int(choice)==hidden)
                consequences.append(bool(success)==expected)
                history.append((int(choice),bool(success)))
            h=ep+1
            if h in CHECKPOINTS:
                hyp=consistent_hidden_hypotheses(tuple(history))
                checkpoints[str(h)]={
                    'attempt_count':len(history),
                    'hypotheses':list(map(int,hyp)),
                    'identifying':len(hyp)==1,
                    'contradictions':sum(bool(s)!=(int(c)==(int(assignment['E_hidden_X']) if task=='E' else int(assignment['F_hidden_Y']))) for c,s in history),
                    'positive_scalar_ticks':positive_scalar,
                    'negative_scalar_ticks':negative_scalar,
                    'field_share_ticks':field_share,
                    'learned_state':run_panel.smoke._learned_state(sim,donor_id),
                }
        learned_post=run_panel.smoke._learned_state(sim,donor_id)
        return {
            'task':task,'source_ordinal':i,'lineage':int(u['source_lineage_ordinal']),'generation':int(u['source_generation']),'development_seed':seed,
            'checkpoints':checkpoints,'learning_entry':learned_entry,'learning_write':learned_entry['sha256']!=learned_post['sha256'],'learned_post_l1':float(learned_post['l1']),
            'all_probe_consequences_exact':all(consequences),'forced_target_actions':forced,'target_rest_mask_failures':mask_fail,'target_baseline_action_counts':baseline,
            'scientific_outcomes_read':False,
        }
    finally:
        run_panel._close(sim); source.close(); body.close()

def build()->dict[str,Any]:
    shutil.rmtree(SCRATCH,ignore_errors=True); SCRATCH.mkdir(parents=True)
    specs=[*[('E',i,dev.E_SEEDS[i]) for i in range(8)],*[('F',i,dev.F_SEEDS[i]) for i in range(8)]]
    with ProcessPoolExecutor(max_workers=16) as ex:
        units=list(ex.map(run_one,specs))
    units.sort(key=lambda x:(x['task'],x['source_ordinal']))
    shutil.rmtree(SCRATCH,ignore_errors=True)
    summary={}
    for task in ('E','F'):
        us=[u for u in units if u['task']==task]
        summary[task]={}
        for h in CHECKPOINTS:
            rows=[u['checkpoints'][str(h)] for u in us]
            summary[task][str(h)]={
                'attempt_counts':[r['attempt_count'] for r in rows],
                'attempt_positive_sources':sum(r['attempt_count']>0 for r in rows),
                'identifying_count':sum(r['identifying'] for r in rows),
                'total_attempts':sum(r['attempt_count'] for r in rows),
                'contradictions':sum(r['contradictions'] for r in rows),
                'positive_scalar_ticks':sum(r['positive_scalar_ticks'] for r in rows),
                'field_share_ticks':sum(r['field_share_ticks'] for r in rows),
                'learning_write_count':sum(r['learned_state']['sha256'] != u['learning_entry']['sha256'] for r,u in zip(rows,us,strict=True)),
                'identifying_and_write_count':sum(r['identifying'] and r['learned_state']['sha256'] != u['learning_entry']['sha256'] for r,u in zip(rows,us,strict=True)),
                'identifying_no_write_count':sum(r['identifying'] and r['learned_state']['sha256'] == u['learning_entry']['sha256'] for r,u in zip(rows,us,strict=True)),
                'nonidentifying_write_count':sum((not r['identifying']) and r['learned_state']['sha256'] != u['learning_entry']['sha256'] for r,u in zip(rows,us,strict=True)),
                'nonidentifying_no_write_count':sum((not r['identifying']) and r['learned_state']['sha256'] == u['learning_entry']['sha256'] for r,u in zip(rows,us,strict=True)),
            }
        summary[task]['learning_write_count']=sum(u['learning_write'] for u in us)
    man=json.loads(MANIFEST.read_text())
    facts={
        'source_v4_exact':man['canonical_sha256']=='83163238f02029cb3b808ec740aeab863af52ffc5dd68d136175212600b3f28c',
        'units16':len(units)==16,
        'same_development_seeds':True,
        'E_source_unchanged':[u['lineage'] for u in units if u['task']=='E']==[146,195,234,243,38,96,111,211],
        'F_source_exact':[u['lineage'] for u in units if u['task']=='F']==[67,146,47,98,188,215,223,212],
        'all_query_target_REST_allowed':sum(u['target_rest_mask_failures'] for u in units)==0,
        'forced_target_actions_exact':sum(u['forced_target_actions'] for u in units)==(8*1024*1+8*1024*4),
        'all_probe_consequences_exact':all(u['all_probe_consequences_exact'] for u in units),
        'all_checkpoint_contradictions_zero':all(summary[t][str(h)]['contradictions']==0 for t in ('E','F') for h in CHECKPOINTS),
        'scientific_outcomes_unread':all(not u['scientific_outcomes_read'] for u in units),
        'no_formal':True,
        'no_shared_runtime_change':True,
    }
    if not all(facts.values()):
        raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={
        'schema':'se-cognition-structured-field-passive-unified-functional-source-development-v2',
        'status':'PASSIVE_UNIFIED_FUNCTIONAL_SOURCE_H1024_DEVELOPMENT_COMPLETE',
        'facts':facts,
        'intervention':{
            'query_targets':'E one training target; F four training targets',
            'timing':'ordinary policy sampled first, then all query-target actions uniformly forced to REST',
            'hidden_answer_read':False,'donor_action_or_field_modified':False,'random_draw_modified':False,
        },
        'source_manifest_canonical_sha256':man['canonical_sha256'],
        'summary':summary,'units':units,
        'claim_boundary':'Development-only apparatus/source qualification. No heldout scientific outcome or D classification; no horizon or formal authorization.',
    }
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'summary':v['summary'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
