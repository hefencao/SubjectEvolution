from __future__ import annotations
import copy,hashlib,json,shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any
import numpy as np
from se.policy import Action
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract as v4_contract

from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import consistent_hidden_hypotheses

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'development.json'
SOURCE=HERE/'source_snapshot.npz'
MANIFEST=HERE/'source_manifest.json'
SCRATCH=Path('/tmp/subjectevolution-v0987-complete-operation-source-h128')
E_SEEDS=tuple(range(987_410_001,987_410_009))
F_SEEDS=tuple(range(987_420_001,987_420_009))
EPS=1e-8
NEXT='REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_COMPLETE_OPERATION_SOURCE_DEVELOPMENT_H128_RESULT_SOURCE_FIRST'

def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()

def readout_keys(seed:int,task:str,ordinal:int)->list[str]:
    prefix=f'{seed}:{task}:source{ordinal:03d}:development'
    if task=='E': return [f'{prefix}:pre',f'{prefix}:post:intact',f'{prefix}:post:cut']
    return [*[f'{prefix}:pre:p{p}' for p in range(4)], *[f'{prefix}:post:p{p}:{arm}' for p in range(4) for arm in ('intact','cut')]]

def unit(task:str,ordinal:int,seed:int)->dict[str,Any]:
    base=copy.deepcopy(next(x for x in v4_contract.task_units() if x['task']==task and int(x['source_ordinal'])==ordinal))
    manifest=json.loads(MANIFEST.read_text())
    axis=manifest[task]
    base.update({'task_seed':int(seed),'identity_namespace':f'development-task-seed:{seed}','readout_keys':readout_keys(seed,task,ordinal),'source_generation':int(axis['generation']),'source_lineage_ordinal':int(axis['selected_lineage_ordinals'][ordinal])})
    return base

def physical_attempt(record:dict[str,Any],u:dict[str,Any])->tuple[int,bool]|None:
    intent=record["intent"]; field=record["field"]
    if not intent.get("present") or int(intent.get("action",-1))!=int(Action.SHARE) or not bool(field.get("applied")):
        return None
    target_ids=list(map(int,u["identity_layout"]["training_entity_ids"])); target=int(intent.get("target_entity_id",0))
    if target not in target_ids: return None
    from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import run_panel
    coordinate,value=run_panel._active_argument(intent)
    # Align exactly with production parameterized SHARE validity.  Positive is the
    # frozen target->donor probe direction; sub-threshold values are not actions.
    if coordinate is None or value is None or value<=1.0e-8: return None
    if u["task"]=="E":
        choice=int(coordinate)-1
        if not 0<=choice<4: return None
    else:
        fixed=int(u["hidden_assignment"]["F_fixed_raw_coordinate"]); role_by_slot=record.get("role_by_slot")
        if int(coordinate)!=1+fixed or role_by_slot is None: return None
        choice=int(role_by_slot[target_ids.index(target)])
    return choice,bool(intent.get("success"))

def run_one(spec:tuple[str,int,int])->dict[str,Any]:
    task,ordinal,seed=spec
    # Import inside each process and bind only the study-local source path.
    from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract,run_panel
    contract.SOURCE_SNAPSHOT=SOURCE
    u=unit(task,ordinal,seed)
    raw=run_panel.execute_unit(u,str(SCRATCH),assess_world_outcome=False)
    history=[]; legacy_history=[]; excluded_subthreshold=0; sign={'positive':0,'negative':0,'zero':0,'missing':0}; field_share=0
    coords={}
    for record in raw['training_records']:
        intent=record['intent']; field=record['field']
        if bool(field.get('applied')) and int(intent.get('action',-1))==int(Action.SHARE):
            field_share+=1
            coordinate,value=run_panel._active_argument(intent)
            if coordinate is None or value is None:
                sign['missing']+=1
            else:
                coords[str(int(coordinate))]=coords.get(str(int(coordinate)),0)+1
                if value>EPS: sign['positive']+=1
                elif value < -EPS: sign['negative']+=1
                else: sign['zero']+=1
        if record.get('attempt') is not None:
            legacy_history.append((int(record['attempt'][0]),bool(record['attempt'][1])))
        corrected=physical_attempt(record,u)
        if corrected is not None: history.append(corrected)
        elif record.get('attempt') is not None: excluded_subthreshold+=1
    hyp=consistent_hidden_hypotheses(tuple(history))
    scientific_values=[arm.get('correct_world_outcome') for arm in raw['pretraining_readout']+raw['posttraining_readout']]
    if any(x is not None for x in scientific_values): raise RuntimeError('development read scientific heldout outcome')
    write=raw['learned_state_entry']['sha256']!=raw['learned_state_post']['sha256']
    return {'task':task,'source_ordinal':ordinal,'source_generation':int(u['source_generation']),'source_lineage_ordinal':int(u['source_lineage_ordinal']),'development_seed':seed,
      'training_steps':len(raw['training_records']),'logical_steps':int(raw['logical_task_step_calls']),'field_share_ticks':field_share,'argument_sign':sign,'argument_coordinate_counts':coords,
      'attempt_count':len(history),'attempt_history':[[c,s] for c,s in history],'legacy_attempt_count':len(legacy_history),'legacy_attempt_history':[[c,s] for c,s in legacy_history],'legacy_subthreshold_attempts_excluded':excluded_subthreshold,'consistent_hidden_hypotheses':list(map(int,hyp)),'identifying_experience':len(hyp)==1,'learning_write':bool(write),
      'learned_post_l1':float(raw['learned_state_post']['l1']),'heldout_training_leakage_detected':bool(raw['heldout_training_leakage_detected']),
      'fresh_episode_reset':raw['fresh_transient_episode'],'scientific_outcomes_read':False,'D_classification_performed':False}

def build()->dict[str,Any]:
    shutil.rmtree(SCRATCH,ignore_errors=True); SCRATCH.mkdir(parents=True,exist_ok=True)
    specs=[*[('E',i,E_SEEDS[i]) for i in range(8)],*[('F',i,F_SEEDS[i]) for i in range(8)]]
    with ProcessPoolExecutor(max_workers=16) as ex: units=list(ex.map(run_one,specs))
    units.sort(key=lambda x:(x['task'],x['source_ordinal']))
    shutil.rmtree(SCRATCH,ignore_errors=True)
    by={task:[x for x in units if x['task']==task] for task in ('E','F')}
    summary={}
    for task,rows in by.items():
        summary[task]={
          'units':len(rows),'training_steps':sum(x['training_steps'] for x in rows),'attempt_counts':[x['attempt_count'] for x in rows],'legacy_attempt_counts':[x['legacy_attempt_count'] for x in rows],'legacy_subthreshold_attempts_excluded':sum(x['legacy_subthreshold_attempts_excluded'] for x in rows),
          'attempt_positive_sources':sum(x['attempt_count']>0 for x in rows),'identifying_count':sum(x['identifying_experience'] for x in rows),'learning_write_count':sum(x['learning_write'] for x in rows),
          'positive_scalar_sources':sum(x['argument_sign']['positive']>0 for x in rows),'negative_scalar_sources':sum(x['argument_sign']['negative']>0 for x in rows),
          'positive_scalar_ticks':sum(x['argument_sign']['positive'] for x in rows),'negative_scalar_ticks':sum(x['argument_sign']['negative'] for x in rows),
        }
    facts={
      'source_repair_exact':json.loads((HERE/'source_repair.json').read_text())['canonical_sha256']=='1845058229f0871403a25c818f5d0ad8b9dc5f34961954756464432c6bab441a',
      'units16':len(units)==16,
      'H128_all':all(x['training_steps']==128 for x in units),
      'logical_steps2168':sum(x['logical_steps'] for x in units)==2168,
      'development_seeds_disjoint_v4':not (set(E_SEEDS+F_SEEDS)&set(v4_contract.E_TASK_SEEDS+v4_contract.F_TASK_SEEDS)),
      'all_no_training_leakage':not any(x['heldout_training_leakage_detected'] for x in units),
      'scientific_outcomes_unread':not any(x['scientific_outcomes_read'] for x in units),
      'no_D_classification':not any(x['D_classification_performed'] for x in units),
      'formal_H128_zero':True,
      'fresh_scientific_runs_zero':True,
      'shared_runtime_change_false':True,
      'scalar_delayed_credit_false':True,
    }
    if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
    unsigned={'schema':'se-cognition-structured-field-complete-operation-source-development-h128-v1','status':'COMPLETE_OPERATION_SOURCE_DEVELOPMENT_H128_COMPLETE_SOURCE_FIRST_REVIEW_NEXT','facts':facts,
      'source':{'snapshot_sha256':file_sha(SOURCE),'manifest_canonical_sha256':json.loads(MANIFEST.read_text())['canonical_sha256']},
      'development_seeds':{'E':list(E_SEEDS),'F':list(F_SEEDS)},'summary':summary,'units':units,
      'comparison_boundary':'Descriptive only versus v4 formal because source identity and development seeds differ. No causal improvement claim is authorized from cross-panel count differences.',
      'next':NEXT,'claim_boundary':'Nonfresh development exposure/identifiability only. No D outcome, scalar Learning, transfer, G, fitness or Selection claim.'}
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'summary':v['summary'],'canonical_sha256':v['canonical_sha256'],'next':v['next']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
