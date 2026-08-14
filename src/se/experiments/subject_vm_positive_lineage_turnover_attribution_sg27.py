"""SG-27 observer-only age/cohort attribution on frozen SG-25 positive-vs-sham paths."""
from __future__ import annotations
from dataclasses import asdict
from pathlib import Path
from typing import Any
import argparse, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

from ..evolution.lifecycle import DeathCause
from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_context_conditioned_joint_opportunity_sg18 import ACQ_EDGE, REP_EDGE, ACQ_READOUT_NODE, REP_READOUT_NODE, _apply_opportunities
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_denovo_context_joint_value_formation_sg19 import EPS, Parameters, _configure_graph, _configured
from .subject_vm_rare_reproduction_sign_invasion_sg25 import (
    ARM_SCHEMA as SG25_ARM_SCHEMA, FOCAL_COUNT, _focal_entities, _mean, _safe_log_ratio, _sign_for_arm,
)

SCHEMA='se-subject-vm-positive-lineage-turnover-attribution-sg27-v1'
ARM_SCHEMA='se-subject-vm-positive-lineage-turnover-attribution-sg27-arm-v1'
ASSESSMENT_SCHEMA='se-subject-vm-positive-lineage-turnover-attribution-sg27-assessment-v1'
STATUS='OBSERVER-ATTRIBUTION-LATER-COHORT-CONVERSION-NO-SINGLE-STABLE-CAUSE'
TARGET=Path('protocols/targets/subject_vm_rare_reproduction_sign_invasion_sg25_v1.json')
SG25_FORMAL=Path('studies/d1z_subject_vm_rare_reproduction_sign_invasion_sg25_v1/formal')
ARMS=('positive-focal','neutral-sham')
AGE_BANDS=((0,8),(9,16),(17,32),(33,None))
ACQ_CHECKPOINTS=(1,2,3)


def _formal_seeds()->tuple[int,...]:
    d=json.loads(TARGET.read_text(encoding='utf-8')); return tuple(int(v) for v in d['formal_seeds'])

def _role_means(storage:Any,sim:Simulation,roles:dict[int,str],edge:int)->dict[str,float]:
    vals={'focal':[],'resident':[]}
    for row in _alive_rows(sim).tolist():
        role=roles.get(int(sim.entities.entity_id[row]));
        if role in vals: vals[role].append(float(storage.edge_learned_forward_gate_delta[row,edge]))
    return {k:_mean(v) for k,v in vals.items()}

def _label(lo:int,hi:int|None)->str: return f'{lo}-{hi}' if hi is not None else f'>={lo}'

def _max_observed_age(r:dict[str,Any],horizon:int)->int:
    if r.get('death_tick') is not None: return int(r['death_tick'])-int(r['birth_tick'])
    return max(-1,(horizon-1)-int(r['birth_tick']))

def _summarize(records:dict[int,dict[str,Any]],role:str,horizon:int)->dict[str,Any]:
    rec=[r for r in records.values() if r['role']==role]; n=len(rec)
    if not n: return {'births':0}
    def frac(pred): return float(sum(bool(pred(r)) for r in rec)/n)
    def mean_key(key, subset=None):
        v=[float(r[key]) for r in rec if r.get(key) is not None and (subset is None or subset(r))]; return _mean(v)
    age={}
    for lo,hi in AGE_BANDS:
        lab=_label(lo,hi); at=[r for r in rec if _max_observed_age(r,horizon)>=lo]
        dead=[r for r in at if r.get('death_tick') is not None and int(r['death_tick'])-int(r['birth_tick'])>=lo and (hi is None or int(r['death_tick'])-int(r['birth_tick'])<=hi)]
        causes={}
        for name,flag in [('energy',DeathCause.ENERGY_DEPLETED),('integrity',DeathCause.INTEGRITY_DEPLETED),('max_age',DeathCause.MAX_AGE)]:
            causes[name]=float(sum(bool(int(r.get('death_cause',0)) & int(flag)) for r in dead)/len(at)) if at else 0.0
        age[lab]={'at_risk':len(at),'deaths':len(dead),'death_fraction':float(len(dead)/len(at)) if at else 0.0,'cause_fraction_of_at_risk':causes}
    checkpoints={}
    for k in ACQ_CHECKPOINTS:
        rr=[r for r in rec if str(k) in r['acq']]; cp=[r['acq'][str(k)] for r in rr]
        checkpoints[str(k)]={
            'observed_count':len(rr),
            'alive_after_fraction':float(sum(bool(x.get('alive_after')) for x in cp)/len(cp)) if cp else 0.0,
            'attempt_fraction':float(sum(bool(x.get('attempt')) for x in cp)/len(cp)) if cp else 0.0,
            'success_fraction':float(sum(bool(x.get('success')) for x in cp)/len(cp)) if cp else 0.0,
            'parent_alive_fraction':float(sum(bool(x.get('parent_alive')) for x in cp)/len(cp)) if cp else 0.0,
            'parent_simultaneous_harvest_fraction':float(sum(bool(x.get('parent_harvest')) for x in cp)/len(cp)) if cp else 0.0,
            'mean_alive_population':_mean([float(x['alive_population']) for x in cp]),
            'mean_edge_delta_pre':_mean([float(x['edge_delta_pre']) for x in cp]),
        }
    sb={}
    for label,pred in [('0',lambda x:x==0),('1',lambda x:x==1),('2',lambda x:x==2),('>=3',lambda x:x>=3)]:
        rr=[r for r in rec if pred(int(r['successful_acquisitions']))]
        sb[label]={'count':len(rr),'final_survival_fraction':float(sum(bool(r['final_alive']) for r in rr)/len(rr)) if rr else None}
    dead=[r for r in rec if r.get('death_tick') is not None]
    return {
        'births':n,
        'final_survival_fraction':frac(lambda r:r['final_alive']),
        'mean_birth_alive_population':mean_key('birth_alive_population'),
        'mean_death_alive_population_pre':_mean([float(r['death_alive_population_pre']) for r in dead]),
        'mean_death_latency_ticks':_mean([float(r['death_tick']-r['birth_tick']) for r in dead]),
        'age_bands':age,'acquisition_checkpoints':checkpoints,'successful_acquisition_bins':sb,
    }


def _run_arm(*,seed:int,arm:str)->dict[str,Any]:
    if arm not in ARMS: raise ValueError(arm)
    p=Parameters(seeds=(seed,)); p.validate(); cfg=_configured(seed,p,evolve_readout=False)
    sim=Simulation(cfg,Path('/tmp')/f'sg27-{seed}-{arm}',backend='cpu'); sim.freeze_genotype=True
    initial=_alive_rows(sim); sim.entities.genotype[initial]=np.float32(0); sim.entities.energy[initial]=np.float32(p.initial_energy); sim.entities.integrity[initial]=np.float32(1); sim.entities.fertility[initial]=np.float32(0); sim.entities.x[initial]=np.float32(.5); sim.entities.y[initial]=np.float32(.5)
    _configure_graph(sim,initial,p,controlled_value=True); st=sim.subject_vm.storage; assert st is not None
    founder_ids=np.asarray(sim.entities.entity_id[initial],dtype=np.uint64); focal_ids=_focal_entities(founder_ids,seed); roles={int(e):('focal' if int(e) in focal_ids else 'resident') for e in founder_ids.tolist()}; sign=_sign_for_arm(arm)
    for row in initial.tolist():
        eid=int(sim.entities.entity_id[row]); st.node_modulation_gate[row,REP_READOUT_NODE]=np.float32(sign if eid in focal_ids else 0.0)
    st.validate_internal()
    schedule_exact=True; off_acq=off_rep=0; births={'focal':0,'resident':0}; attempts={'acquisition':{'focal':0,'resident':0},'reproduction':{'focal':0,'resident':0}}; successes={'acquisition':{'focal':0,'resident':0},'reproduction':{'focal':0,'resident':0}}
    gate_inheritance_mismatch=acquisition_gate_mismatch=reproduction_gate_mismatch=0
    records:dict[int,dict[str,Any]]={}; acq_count:dict[int,int]={}; capacity=[]
    for tick in range(p.horizon_ticks):
        sim.tick=tick; acq_open,rep_open,ok=_apply_opportunities(sim,p,tick); schedule_exact &= bool(ok)
        alive_pre=_alive_rows(sim); row_pre=_row_by_entity_id(sim); alive_pre_count=int(alive_pre.size)
        if acq_open:
            for eid,r in records.items():
                row=row_pre.get(eid)
                if row is None: continue
                k=acq_count.get(eid,0)+1; acq_count[eid]=k
                if k<=3:
                    parent_id=int(r['parent_id']); parent_alive=parent_id in row_pre
                    r['acq'][str(k)]={'tick':tick,'alive_population':alive_pre_count,'edge_delta_pre':float(st.edge_learned_forward_gate_delta[row,ACQ_EDGE]),'attempt':False,'success':False,'alive_after':False,'parent_alive':parent_alive,'parent_harvest':False}
        sim.step()
        intents,resolutions=sim.last_intents,sim.last_resolutions
        action_by_id={}; success_by_id={}
        if intents is not None and resolutions is not None:
            ids=np.asarray(intents.carrier_id,dtype=np.uint64); acts=np.asarray(intents.action,dtype=np.int16); oks=np.asarray(resolutions.success,dtype=bool)
            for eid,a,succ in zip(ids.tolist(),acts.tolist(),oks.tolist(),strict=True):
                eid=int(eid); action_by_id[eid]=int(a); success_by_id[eid]=bool(succ); role=roles.get(eid)
                if role not in ('focal','resident'): continue
                if int(a)==int(Action.HARVEST): attempts['acquisition'][role]+=1; successes['acquisition'][role]+=int(bool(succ)); off_acq += int(not acq_open)
                elif int(a)==int(Action.REPRODUCE): attempts['reproduction'][role]+=1; successes['reproduction'][role]+=int(bool(succ)); off_rep += int(not rep_open)
        row_after=_row_by_entity_id(sim)
        if acq_open:
            for eid,r in records.items():
                k=acq_count.get(eid,0)
                if k not in (1,2,3) or str(k) not in r['acq']: continue
                cp=r['acq'][str(k)]; cp['alive_after']=eid in row_after
                if action_by_id.get(eid)==int(Action.HARVEST): cp['attempt']=True; cp['success']=bool(success_by_id.get(eid,False)); r['successful_acquisitions']+=int(cp['success'])
                if cp['parent_alive'] and action_by_id.get(int(r['parent_id']))==int(Action.HARVEST): cp['parent_harvest']=True
        deaths=sim.last_death_events
        for eid,cause in zip(np.asarray(deaths.entity_ids,dtype=np.uint64).tolist(),np.asarray(deaths.cause_code,dtype=np.uint8).tolist(),strict=True):
            rr=records.get(int(eid))
            if rr is not None and rr.get('death_tick') is None: rr['death_tick']=tick; rr['death_cause']=int(cause); rr['death_alive_population_pre']=alive_pre_count
        plan=sim.last_birth_allocation; capacity.append({'candidate_count':int(plan.requests.capacity_candidate_count),'available_slots':int(plan.requests.capacity_available_slots)})
        for pid,cid in zip(np.asarray(plan.requests.parent_entity_ids,dtype=np.uint64).tolist(),np.asarray(plan.offspring_entity_ids,dtype=np.uint64).tolist(),strict=True):
            role=roles.get(int(pid)); child_row=row_after.get(int(cid))
            if role not in ('focal','resident') or child_row is None: continue
            roles[int(cid)]=role; births[role]+=1
            records[int(cid)]={'role':role,'parent_id':int(pid),'birth_tick':tick,'birth_alive_population':int(len(row_after)),'death_tick':None,'death_cause':0,'death_alive_population_pre':None,'successful_acquisitions':0,'acq':{},'final_alive':False}
            expected=sign if role=='focal' else 0.0; actual_rep=float(st.node_modulation_gate[child_row,REP_READOUT_NODE]); actual_acq=float(st.node_modulation_gate[child_row,ACQ_READOUT_NODE])
            if not np.isclose(actual_rep,expected,atol=EPS): gate_inheritance_mismatch+=1
            if not np.isclose(actual_acq,p.controlled_readout_gate,atol=EPS): acquisition_gate_mismatch+=1
            if not np.isclose(actual_rep,expected,atol=EPS): reproduction_gate_mismatch+=1
    alive=_alive_rows(sim); alive_ids={int(sim.entities.entity_id[r]) for r in alive.tolist()}; final={'focal':0,'resident':0}; energy={'focal':[],'resident':[]}
    for row in alive.tolist():
        role=roles.get(int(sim.entities.entity_id[row]));
        if role in final: final[role]+=1; energy[role].append(float(sim.entities.energy[row]))
    for eid,r in records.items(): r['final_alive']=eid in alive_ids
    facq=_role_means(st,sim,roles,ACQ_EDGE); frep=_role_means(st,sim,roles,REP_EDGE)
    baseline={
        'schema':SG25_ARM_SCHEMA,'study_schema':'se-subject-vm-rare-reproduction-sign-invasion-sg25-study-v1','seed':seed,'arm':arm,'parameters':asdict(p),'founders':{'focal':FOCAL_COUNT,'resident':p.founders-FOCAL_COUNT},'focal_founder_entity_ids':sorted(focal_ids),'focal_reproduction_sign':float(sign),'schedule_exact':bool(schedule_exact),'off_acquisition_attempts':int(off_acq),'off_reproduction_attempts':int(off_rep),'gate_inheritance_mismatch':int(gate_inheritance_mismatch),'acquisition_gate_mismatch':int(acquisition_gate_mismatch),'reproduction_gate_mismatch':int(reproduction_gate_mismatch),'births':births,'attempts':attempts,'successes':successes,'final_alive':final,'final_energy_mean':{k:_mean(v) for k,v in energy.items()},'observed_edge_delta_mean':{'acquisition':dict(facq),'reproduction':dict(frep)},'final_edge_delta_mean':{'acquisition':facq,'reproduction':frep},'final_log_focal_resident_expansion':_safe_log_ratio(final['focal'],final['resident']),'birth_log_focal_resident_expansion':_safe_log_ratio(births['focal']+FOCAL_COUNT,births['resident']+(p.founders-FOCAL_COUNT)),'reproduction_attempt_log_focal_resident_expansion':_safe_log_ratio(attempts['reproduction']['focal']+FOCAL_COUNT,attempts['reproduction']['resident']+(p.founders-FOCAL_COUNT)),'shared_runtime_changed':False,
    }
    baseline_json=json.loads(json.dumps(baseline,ensure_ascii=False)); frozen=json.loads((SG25_FORMAL/'arms'/f'seed_{seed}__{arm}.json').read_text(encoding='utf-8')); exact=baseline_json==frozen
    saturation=sum(int(x['candidate_count']>x['available_slots']) for x in capacity)
    return {'schema':ARM_SCHEMA,'seed':seed,'arm':arm,'baseline_projection_exact':exact,'baseline_projection':baseline_json,'observer':{'focal':_summarize(records,'focal',p.horizon_ticks),'resident':_summarize(records,'resident',p.horizon_ticks),'capacity_saturation_tick_count':saturation,'capacity_max_candidate_count':max((x['candidate_count'] for x in capacity),default=0),'capacity_min_available_slots':min((x['available_slots'] for x in capacity),default=0)},'observer_only':True,'shared_runtime_changed':False}


def _worker(job:tuple[int,str])->tuple[int,str,dict[str,Any]]: seed,arm=job; return seed,arm,_run_arm(seed=seed,arm=arm)
def run_panel(*,arm_dir:str|Path,max_workers:int)->dict[str,Any]:
    seeds=_formal_seeds(); root=Path(arm_dir); root.mkdir(parents=True,exist_ok=True); jobs=[]; done=[]
    for seed in seeds:
        for arm in ARMS:
            f=root/f'seed_{seed}__{arm}.json'
            if f.is_file():
                try:
                    d=json.loads(f.read_text(encoding='utf-8'))
                    if d.get('schema')==ARM_SCHEMA and d.get('baseline_projection_exact') is True: done.append(f.name); continue
                except Exception: pass
            jobs.append((seed,arm))
    if jobs:
        with ProcessPoolExecutor(max_workers=min(max_workers,len(jobs)),mp_context=mp.get_context('spawn')) as pool:
            fut={pool.submit(_worker,j):j for j in jobs}
            for x in as_completed(fut):
                seed,arm,d=x.result()
                if not d['baseline_projection_exact']: raise RuntimeError(f'SG-27 frozen projection mismatch: {seed}/{arm}')
                f=root/f'seed_{seed}__{arm}.json'; tmp=f.with_suffix('.json.tmp'); tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(f); done.append(f.name)
    return {'schema':SCHEMA,'completed':sorted(done),'pending':[],'max_workers':max_workers,'baseline_projection_exact_count':len(done)}

def _did(pos:dict[str,Any],sham:dict[str,Any],getter)->float: return float((getter(pos['observer']['focal'])-getter(pos['observer']['resident']))-(getter(sham['observer']['focal'])-getter(sham['observer']['resident'])))
def assemble(*,arm_dir:str|Path,output:str|Path)->dict[str,Any]:
    sg25=json.loads((SG25_FORMAL/'sg25_formal_assessment.json').read_text(encoding='utf-8')); seeds=_formal_seeds(); final_effect=dict(zip(seeds,map(float,sg25['positive_invasion_effects']),strict=True)); root=Path(arm_dir); per=[]
    for seed in seeds:
        pos=json.loads((root/f'seed_{seed}__positive-focal.json').read_text()); sham=json.loads((root/f'seed_{seed}__neutral-sham.json').read_text())
        if not(pos['baseline_projection_exact'] and sham['baseline_projection_exact']): raise ValueError('SG-27 inadmissible non-exact observer arm')
        row={'seed':seed,'sg25_final_positive_invasion_effect':final_effect[seed],'capacity_saturation_ticks_positive':pos['observer']['capacity_saturation_tick_count'],'capacity_saturation_ticks_sham':sham['observer']['capacity_saturation_tick_count']}
        row['offspring_final_survival_did']=_did(pos,sham,lambda x:float(x['final_survival_fraction']))
        row['mean_birth_alive_population_did']=_did(pos,sham,lambda x:float(x['mean_birth_alive_population']))
        row['mean_death_alive_population_pre_did']=_did(pos,sham,lambda x:float(x['mean_death_alive_population_pre']))
        row['mean_death_latency_did']=_did(pos,sham,lambda x:float(x['mean_death_latency_ticks']))
        row['age_bands']={}
        for lo,hi in AGE_BANDS:
            lab=_label(lo,hi); row['age_bands'][lab]={'death_fraction_did':_did(pos,sham,lambda x,l=lab:float(x['age_bands'][l]['death_fraction']))}
            for cause in ('energy','integrity','max_age'):
                row['age_bands'][lab][f'{cause}_cause_fraction_did']=_did(pos,sham,lambda x,l=lab,c=cause:float(x['age_bands'][l]['cause_fraction_of_at_risk'][c]))
        row['acquisition_checkpoints']={}
        for k in ACQ_CHECKPOINTS:
            kk=str(k); row['acquisition_checkpoints'][kk]={}
            for metric in ('alive_after_fraction','attempt_fraction','success_fraction','parent_alive_fraction','parent_simultaneous_harvest_fraction','mean_alive_population','mean_edge_delta_pre'):
                row['acquisition_checkpoints'][kk][metric+'_did']=_did(pos,sham,lambda x,m=metric,k2=kk:float(x['acquisition_checkpoints'][k2][m]))
        row['successful_acquisition_bins']={}
        for b in ('0','1','2','>=3'):
            cells=[pos['observer'][r]['successful_acquisition_bins'][b] for r in ('focal','resident')]+[sham['observer'][r]['successful_acquisition_bins'][b] for r in ('focal','resident')]
            if all(int(c['count'])>0 and c['final_survival_fraction'] is not None for c in cells):
                row['successful_acquisition_bins'][b]={'all_cells_nonempty':True,'final_survival_did':_did(pos,sham,lambda x,b2=b:float(x['successful_acquisition_bins'][b2]['final_survival_fraction']))}
            else: row['successful_acquisition_bins'][b]={'all_cells_nonempty':False,'final_survival_did':None}
        per.append(row)
    def desc(rows):
        def stat(vals): return {'positive_count':sum(v>0 for v in vals),'negative_count':sum(v<0 for v in vals),'zero_count':sum(v==0 for v in vals),'mean':_mean(vals),'values':vals}
        out={'source_count':len(rows),'offspring_final_survival_did':stat([r['offspring_final_survival_did'] for r in rows]),'mean_birth_alive_population_did':stat([r['mean_birth_alive_population_did'] for r in rows]),'mean_death_alive_population_pre_did':stat([r['mean_death_alive_population_pre_did'] for r in rows]),'mean_death_latency_did':stat([r['mean_death_latency_did'] for r in rows]),'age_bands':{},'acquisition_checkpoints':{}}
        for lo,hi in AGE_BANDS:
            lab=_label(lo,hi); out['age_bands'][lab]={k:stat([r['age_bands'][lab][k] for r in rows]) for k in ('death_fraction_did','energy_cause_fraction_did','integrity_cause_fraction_did','max_age_cause_fraction_did')}
        for k in ACQ_CHECKPOINTS:
            kk=str(k); out['acquisition_checkpoints'][kk]={m:stat([r['acquisition_checkpoints'][kk][m] for r in rows]) for m in per[0]['acquisition_checkpoints'][kk]}
        out['successful_acquisition_bins']={}
        for b in ('0','1','2','>=3'):
            vals=[float(r['successful_acquisition_bins'][b]['final_survival_did']) for r in rows if r['successful_acquisition_bins'][b]['all_cells_nonempty'] and r['successful_acquisition_bins'][b]['final_survival_did'] is not None]
            out['successful_acquisition_bins'][b]={'available_source_count':len(vals),'final_survival_did':stat(vals) if vals else {'positive_count':0,'negative_count':0,'zero_count':0,'mean':0.0,'values':[]}}
        return out
    positive=[r for r in per if r['sg25_final_positive_invasion_effect']>0]; nonpositive=[r for r in per if r['sg25_final_positive_invasion_effect']<=0]
    out={'schema':ASSESSMENT_SCHEMA,'status':STATUS,'observer_only':True,'qualified_capability_claim':False,'baseline_projection_exact_count':16,'capacity_saturation_arm_count':sum(int(r['capacity_saturation_ticks_positive']>0)+int(r['capacity_saturation_ticks_sham']>0) for r in per),'all_sources':desc(per),'grouped_by_frozen_sg25_final_sign':{'positive':desc(positive),'nonpositive':desc(nonpositive)},'per_source':per,'interpretation_boundary':'The observer may localize when birth leverage is lost, but descriptive age/density/parent-overlap correlations do not qualify a causal lifecycle owner.','shared_runtime_changed':False}
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); return out

def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); p=sub.add_parser('run-panel'); p.add_argument('--arm-dir',required=True); p.add_argument('--max-workers',type=int,required=True); p.add_argument('--execution-output'); p=sub.add_parser('assemble'); p.add_argument('--arm-dir',required=True); p.add_argument('--output',required=True); a=ap.parse_args()
    if a.cmd=='run-panel':
        out=run_panel(arm_dir=a.arm_dir,max_workers=a.max_workers)
        if a.execution_output: Path(a.execution_output).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(out,ensure_ascii=False,indent=2))
    else: print(json.dumps(assemble(arm_dir=a.arm_dir,output=a.output),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
