from __future__ import annotations
import argparse, copy, json, os, subprocess, sys, time
from pathlib import Path
from typing import Any
import numpy as np

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
CORE=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'
ENDPOINT=PROJECT/'studies/heredity_joint_reproduction_ancestry_endpoint_scope_runner_v3'
CUT_DIR=PROJECT/'studies/heredity_joint_reproduction_subjectvm_structural_neutralization_preflight_v1'
for path in (PROJECT/'src',STUDY,CORE,ENDPOINT,CUT_DIR): sys.path.insert(0,str(path))
from contract import EXECUTION_SCHEMA,EXPOSURE_WINDOW_STEPS,POST_LANDMARK_FOLLOWUP_STEPS,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,TRANSACTION_INDEPENDENT_SCHEMA,TRANSACTION_JOINT_SCHEMA,canonical_sha256,verify_target
import runner_core as RC
import endpoint_observer as EO
import cut as CUT
from se.runtime.birth_ancestry import BirthAncestryEventBatch
from se.runtime.sim import Simulation

ARM_I='I'; ARM_J='J'; ARM_J_SH0='J_SH0'
ENDPOINT_NAME='final_living_descendant_ancestry_mass_per_landmark_acting_parent'

def _initial_credit_map(sim:Simulation,parent_ids:set[int])->dict[int,float]:
    rows=np.flatnonzero(sim.entities.alive).astype(np.int32)
    credits={int(sim.entities.entity_id[row]):0.0 for row in rows.tolist()}
    if not parent_ids.issubset(credits): raise RuntimeError('landmark acting parent missing at tick start')
    for eid in parent_ids: credits[eid]=1.0
    return credits

def _apply_ancestry_events(credits:dict[int,float],event:BirthAncestryEventBatch)->tuple[float,int]:
    mass=0.0; pairs=0
    for i in range(event.size):
        child=int(event.child_entity_ids[i]); count=int(event.genetic_parent_count[i]); parents=[int(x) for x in event.genetic_parent_entity_ids[i,:count].tolist()]
        if child in credits or count not in (1,2) or any(parent not in credits for parent in parents): raise RuntimeError('invalid ancestry event identity')
        credit=credits[parents[0]] if count==1 else 0.5*(credits[parents[0]]+credits[parents[1]])
        credits[child]=float(credit); mass+=float(credit); pairs+=int(count==2)
    return mass,pairs

def _living_descendant_mass(sim:Simulation,credits:dict[int,float],excluded:set[int])->float:
    rows=np.flatnonzero(sim.entities.alive).astype(np.int32); ids=[int(sim.entities.entity_id[row]) for row in rows.tolist()]
    if any(eid not in credits for eid in ids): raise RuntimeError('living entity missing ancestry credit')
    return float(sum(credits[eid] for eid in ids if eid not in excluded))

def _step(sim:Simulation,*,structural_cut:bool,record_resolver:bool=False):
    prebirth=CUT.snapshot_alive_structures(sim) if structural_cut else None
    if record_resolver:
        with EO.birth_event_observer(sim) as batches:
            with RC.recording_resolver_step(sim) as resolver_record:
                stats=sim.step()
    else:
        resolver_record=None
        with EO.birth_event_observer(sim) as batches:
            stats=sim.step()
    pre_cut_state=copy.deepcopy(sim._full_checkpoint_state()) if structural_cut else None
    cut_report=CUT.apply_joint_newborn_structural_neutralization(sim,prebirth_structures_by_entity_id=prebirth) if structural_cut else {'joint_newborn_count':0,'applied_count':0,'singleton_birth_count':int(sim.last_birth_allocation.size),'applied':[]}
    if len(batches)>1: raise RuntimeError('multiple birth batches in one step')
    return stats,batches,resolver_record,pre_cut_state,cut_report

def _branch_followup(sim:Simulation,credits:dict[int,float],parent_ids:set[int],parent_count:int,*,structural_cut:bool,landmark_weighted_mass:float,landmark_two_parent_births:int,landmark_accepted:int,landmark_deaths:int,landmark_cut_applied:int)->dict[str,Any]:
    weighted=float(landmark_weighted_mass); pairs=int(landmark_two_parent_births); accepted=int(landmark_accepted); deaths=int(landmark_deaths); cut_applied=int(landmark_cut_applied); checkpoints={}
    for relative in range(1,POST_LANDMARK_FOLLOWUP_STEPS+1):
        stats,batches,_,_,cut_report=_step(sim,structural_cut=structural_cut)
        accepted+=int(stats.reproduction_accepted); deaths+=int(stats.deaths); cut_applied+=int(cut_report['applied_count'])
        if batches:
            m,p=_apply_ancestry_events(credits,batches[0]['event']); weighted+=m; pairs+=p
        if relative in (256,512,1024): checkpoints[str(relative)]=_living_descendant_mass(sim,credits,parent_ids)/parent_count
    return {
      'final_tick':int(sim.tick),'final_alive':int(np.count_nonzero(sim.entities.alive)),
      'cumulative_births_per_initial':float(sim.total_births/sim.cfg.world.initial_entities),
      'successful_reproduce_participant_count_from_landmark':accepted,'ordinary_deaths_from_landmark':deaths,
      ENDPOINT_NAME:_living_descendant_mass(sim,credits,parent_ids)/parent_count,
      'cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent':weighted/parent_count,
      'two_parent_birth_count_from_landmark':pairs,'subjectvm_structural_cut_applied_joint_newborn_count':cut_applied,
      'descendant_ancestry_mass_per_parent_at_post_landmark_steps':checkpoints,
    }

def _event_mass(credits:dict[int,float],batches:list[dict[str,Any]])->tuple[float,int]:
    return (0.0,0) if not batches else _apply_ancestry_events(credits,batches[0]['event'])

def run_seed(*,target:Path,result_root:Path,seed:int)->dict[str,Any]:
    info=verify_target(target)
    if result_root.resolve()!=RESULT_ROOT.resolve(): raise ValueError('run-seed requires frozen result root')
    if seed not in SEEDS: raise ValueError('seed outside frozen panel')
    final=result_root/f'seed_{seed}'; partial=result_root/f'_partial_seed_{seed}'
    if final.exists() or partial.exists(): raise FileExistsError('seed output exists; no rerun')
    partial.mkdir(parents=True)
    cfg=RC.build_config(seed,ticks=EXPOSURE_WINDOW_STEPS+POST_LANDMARK_FOLLOWUP_STEPS,transaction_schema=TRANSACTION_INDEPENDENT_SCHEMA)
    source=Simulation(cfg,partial/'common_source',backend='cpu'); RC.assert_builtin_resolver(source)
    natural=RC.natural_module(); initial=np.flatnonzero(source.entities.alive).astype(np.int32); graph_sha=natural.randomize_graph_structure(source.subject_vm,initial,seed=seed)
    rolling=partial/'tick_start.sechk'; source.save_full_checkpoint(rolling); exposure=None
    for _ in range(EXPOSURE_WINDOW_STEPS):
        tick=int(source.tick)
        with RC.recording_resolver_step(source) as rec: source.step()
        if int(rec['tick'])!=tick: raise RuntimeError('resolver tick drift')
        if rec['effective_joint_event']:
            joint=rec['prospective_plan']['joint_participation']
            if joint is None: raise RuntimeError('effective joint event missing participation')
            parent_ids=set(joint['participant_a_entity_ids']+joint['participant_b_entity_ids'])
            exposure={'tick':tick,'prospective_plan':rec['prospective_plan'],'prospective_reproduction_resolutions':rec['prospective_reproduction_resolutions'],'discarded_independent_plan':rec['actual_plan'],'discarded_independent_reproduction_resolutions':rec['actual_reproduction_resolutions'],'discarded_scout_semantic_state':source._full_checkpoint_state(),'landmark_parent_entity_ids':sorted(parent_ids)}
            break
        if rec['prospective_reproduction_resolutions']!=rec['actual_reproduction_resolutions']: raise RuntimeError('non-effective scout changed reproduction resolutions')
        for key in ('source_rows','parent_indices','parent_entity_ids','parent_subject_ids'):
            if rec['prospective_plan'][key]!=rec['actual_plan'][key]: raise RuntimeError('non-effective scout changed accepted births')
        RC.assert_builtin_resolver(source); source.save_full_checkpoint(rolling)
    if exposure is None:
        deltas={'D_full':0.0,'D_SG':0.0,'D_remaining':0.0,'identity_residual':0.0}
        record={'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'graph_initializer_sha256':graph_sha,'effective_joint_exposure':False,'common_steps_executed':int(source.tick),'first_effective_exposure_tick':None,'landmark_acting_parent_count':0,'validity':{'common_source_independent':True,'built_in_resolver_checkpoint_compatible':True,'no_effective_exposure_by_fixed_window':int(source.tick)==EXPOSURE_WINDOW_STEPS,'all_source_zero_rule_applied':True,'seed_replacement_used':False,'window_extension_used':False},'deltas':deltas,'primary_delta':0.0,'secondary_exposed_conditional_delta':None,'arms':None,'world_steps':int(source.tick),'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False}
    else:
        metadata,_=RC.read_checkpoint_bundle(rolling)
        if int(metadata['tick'])!=int(exposure['tick']): raise RuntimeError('rolling checkpoint not first effective tick-start')
        final_tick=int(exposure['tick'])+1+POST_LANDMARK_FOLLOWUP_STEPS
        arm_i,imeta=RC.restore_branch(rolling,partial/'I',schema=TRANSACTION_INDEPENDENT_SCHEMA,final_tick=final_tick)
        arm_j,jmeta=RC.restore_branch(rolling,partial/'J',schema=TRANSACTION_JOINT_SCHEMA,final_tick=final_tick)
        arm_h,hmeta=RC.restore_branch(rolling,partial/'J_SH0',schema=TRANSACTION_JOINT_SCHEMA,final_tick=final_tick)
        if not RC.configs_equal_except_transaction(arm_i,arm_j) or arm_j.cfg!=arm_h.cfg: raise RuntimeError('branch config contract drift')
        if len({imeta['state_sha256'],jmeta['state_sha256'],hmeta['state_sha256'],metadata['state_sha256']})!=1: raise RuntimeError('branch checkpoint identity mismatch')
        parent_ids=set(exposure['landmark_parent_entity_ids']); parent_count=len(parent_ids)
        if parent_count<2: raise RuntimeError('landmark parent cohort too small')
        ci=_initial_credit_map(arm_i,parent_ids); cj=_initial_credit_map(arm_j,parent_ids); ch=_initial_credit_map(arm_h,parent_ids)
        si,bi,ri,_,cut_i=_step(arm_i,structural_cut=False,record_resolver=True)
        sj,bj,rj,_,cut_j=_step(arm_j,structural_cut=False,record_resolver=True)
        sh,bh,rh,h_pre_cut,cut_h=_step(arm_h,structural_cut=True,record_resolver=True)
        replay=RC.semantic_leaf_exact_report(exposure['discarded_scout_semantic_state'],arm_i._full_checkpoint_state())
        if replay.get('passed') is not True: raise RuntimeError(f'independent landmark replay mismatch: {replay}')
        if ri['actual_plan']!=exposure['discarded_independent_plan'] or ri['actual_reproduction_resolutions']!=exposure['discarded_independent_reproduction_resolutions']: raise RuntimeError('I landmark replay mismatch')
        if rj['actual_plan']!=exposure['prospective_plan'] or rj['actual_reproduction_resolutions']!=exposure['prospective_reproduction_resolutions']: raise RuntimeError('J landmark differs from prospective plan')
        if rh!=rj: raise RuntimeError('J-SH0 production landmark differs from J before cut')
        jh_exact=RC.semantic_leaf_exact_report(arm_j._full_checkpoint_state(),h_pre_cut)
        if jh_exact.get('passed') is not True: raise RuntimeError(f'J/J-SH0 pre-cut landmark state drift: {jh_exact}')
        im,ip=_event_mass(ci,bi); jm,jp=_event_mass(cj,bj); hm,hp=_event_mass(ch,bh)
        mi=_branch_followup(arm_i,ci,parent_ids,parent_count,structural_cut=False,landmark_weighted_mass=im,landmark_two_parent_births=ip,landmark_accepted=int(si.reproduction_accepted),landmark_deaths=int(si.deaths),landmark_cut_applied=0)
        mj=_branch_followup(arm_j,cj,parent_ids,parent_count,structural_cut=False,landmark_weighted_mass=jm,landmark_two_parent_births=jp,landmark_accepted=int(sj.reproduction_accepted),landmark_deaths=int(sj.deaths),landmark_cut_applied=0)
        mh=_branch_followup(arm_h,ch,parent_ids,parent_count,structural_cut=True,landmark_weighted_mass=hm,landmark_two_parent_births=hp,landmark_accepted=int(sh.reproduction_accepted),landmark_deaths=int(sh.deaths),landmark_cut_applied=int(cut_h['applied_count']))
        vi=float(mi[ENDPOINT_NAME]); vj=float(mj[ENDPOINT_NAME]); vh=float(mh[ENDPOINT_NAME])
        d_full=vj-vi; d_sg=vj-vh; d_remaining=vh-vi; residual=d_full-(d_sg+d_remaining)
        if abs(residual)>1e-12: raise RuntimeError('source-level causal decomposition identity drift')
        record={'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'graph_initializer_sha256':graph_sha,'effective_joint_exposure':True,'common_steps_executed':int(exposure['tick']+1),'first_effective_exposure_tick':int(exposure['tick']),'landmark_acting_parent_count':parent_count,'landmark_acting_parent_entity_ids':sorted(parent_ids),'validity':{'common_source_independent':True,'built_in_resolver_checkpoint_compatible':True,'rolling_tick_start_checkpoint_exact':True,'I_vs_J_configs_equal_except_transaction_schema':True,'J_vs_J_SH0_runtime_configs_exact':True,'I_landmark_replay_exact_to_discarded_scout':True,'J_landmark_exact_to_prospective_scratch_plan':True,'J_SH0_production_landmark_exact_to_J_before_cut':True,'J_SH0_pre_cut_semantic_leaf_count':int(jh_exact['semantic_leaf_count']),'J_SH0_cut_owner':'studies/heredity_joint_reproduction_subjectvm_structural_neutralization_preflight_v1/cut.py','J_SH0_cut_post_birth_pre_next_activation':True,'legacy_lineage_id_used_for_primary':False,'hidden_contrast_used_for_treatment_selection':False,'seed_replacement_used':False,'window_extension_used':False},'deltas':{'D_full':d_full,'D_SG':d_sg,'D_remaining':d_remaining,'identity_residual':residual},'primary_delta':d_sg,'secondary_exposed_conditional_delta':d_sg,'landmark':{'I_birth_count':int(arm_i.last_birth_allocation.size),'J_birth_count':int(arm_j.last_birth_allocation.size),'J_SH0_birth_count':int(arm_h.last_birth_allocation.size),'J_SH0_landmark_cut_report':cut_h},'arms':{ARM_I:mi,ARM_J:mj,ARM_J_SH0:mh},'world_steps':int(exposure['tick']+1+3*(POST_LANDMARK_FOLLOWUP_STEPS+1)),'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False}
    unsigned=dict(record); record['record_sha256']=canonical_sha256(unsigned)
    (partial/'seed_result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n'); partial.rename(final); return record

def _launch_panel(*,target:Path,result_root:Path,log_dir:Path,max_workers:int)->dict[str,Any]:
    info=verify_target(target)
    if result_root.resolve()!=RESULT_ROOT.resolve(): raise ValueError('run-panel requires frozen result root')
    if max_workers not in (0,16): raise ValueError('max-workers must be 0 or 16')
    if result_root.exists(): raise FileExistsError('formal result root exists; no rerun')
    if log_dir.exists(): raise FileExistsError('execution log dir exists; no rerun')
    result_root.mkdir(parents=True); log_dir.mkdir(parents=True); workers=len(SEEDS) if max_workers==0 else min(16,len(SEEDS)); pending=list(SEEDS); active={}; completed=[]; failure=None; script=Path(__file__).resolve()
    while pending or active:
        while pending and len(active)<workers and failure is None:
            seed=pending.pop(0); out=(log_dir/f'seed_{seed}.stdout.log').open('w'); err=(log_dir/f'seed_{seed}.stderr.log').open('w'); proc=subprocess.Popen([sys.executable,str(script),'run-seed','--target',str(target),'--result-root',str(result_root),'--seed',str(seed)],cwd=PROJECT,stdout=out,stderr=err,start_new_session=True); active[seed]=(proc,out,err)
        for seed,(proc,out,err) in list(active.items()):
            rc=proc.poll()
            if rc is None: continue
            out.close(); err.close(); active.pop(seed)
            if rc!=0 and failure is None: failure=(seed,int(rc))
            elif rc==0: completed.append(seed)
        if failure:
            for proc,out,err in active.values():
                if proc.poll() is None:
                    try: os.killpg(proc.pid,15)
                    except ProcessLookupError: pass
            for proc,out,err in active.values():
                try: proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    if proc.poll() is None:
                        try: os.killpg(proc.pid,9)
                        except ProcessLookupError: pass
                    proc.wait()
                if not out.closed: out.close()
                if not err.closed: err.close()
            raise RuntimeError(f'seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun')
        if pending or active: time.sleep(.2)
    finals=[result_root/f'seed_{seed}'/'seed_result.json' for seed in SEEDS]
    if len(completed)!=len(SEEDS) or list(result_root.glob('_partial_seed_*')) or not all(path.is_file() for path in finals): raise RuntimeError('panel completeness failed')
    execution={'schema':EXECUTION_SCHEMA,'target_sha256':info['target_sha256'],'requested_max_workers':max_workers,'resolved_max_workers':workers,'completed_source_count':len(completed),'expected_source_count':len(SEEDS),'partial_source_count':0,'scientific_assessment_performed':False,'automatic_resume_rerun_overwrite':False}; (result_root/'execution.json').write_text(json.dumps(execution,ensure_ascii=False,indent=2)+'\n'); return execution

def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('run-seed'); s.add_argument('--target',required=True,type=Path); s.add_argument('--result-root',required=True,type=Path); s.add_argument('--seed',required=True,type=int)
    p=sub.add_parser('run-panel'); p.add_argument('--target',required=True,type=Path); p.add_argument('--result-root',type=Path,default=RESULT_ROOT); p.add_argument('--log-dir',required=True,type=Path); p.add_argument('--max-workers',required=True,type=int,choices=(0,16))
    a=ap.parse_args(); print(json.dumps({'seed':a.seed,'record_sha256':run_seed(target=a.target.resolve(),result_root=a.result_root.resolve(),seed=a.seed)['record_sha256']}) if a.cmd=='run-seed' else json.dumps(_launch_panel(target=a.target.resolve(),result_root=a.result_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=a.max_workers)))
if __name__=='__main__': main()
