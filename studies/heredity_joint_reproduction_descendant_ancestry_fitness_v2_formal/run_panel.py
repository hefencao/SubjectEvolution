from __future__ import annotations
import argparse, copy, json, os, subprocess, sys, time
from pathlib import Path
from typing import Any
import numpy as np

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
REPAIR=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'
sys.path.insert(0,str(PROJECT/'src')); sys.path.insert(0,str(STUDY)); sys.path.insert(0,str(REPAIR))
from contract import EXECUTION_SCHEMA,EXPOSURE_WINDOW_STEPS,POST_LANDMARK_FOLLOWUP_STEPS,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,TRANSACTION_INDEPENDENT_SCHEMA,TRANSACTION_JOINT_SCHEMA,canonical_sha256,verify_target
import runner_core as RC
from se.runtime.birth_ancestry import BirthAncestryEventBatch,materialize_birth_ancestry_events
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module


def _birth_event_observer(simulation:Simulation):
    class Ctx:
        def __enter__(self):
            self.original=sim_module.commit_subject_vm_birth_runtime; self.events=[]
            def wrapper(sim,allocation,accepted_parents,newborns):
                self.original(sim,allocation,accepted_parents,newborns)
                if sim is simulation and allocation.size:
                    child=np.asarray(sim.entities.primary_subject_id[newborns],dtype=np.uint64)
                    event=materialize_birth_ancestry_events(allocation,child)
                    self.events.append(copy.deepcopy(event))
                    endpoint=sim.last_birth_ancestry_events
                    if endpoint.size!=event.size or not np.array_equal(endpoint.child_entity_ids,event.child_entity_ids) or not np.array_equal(endpoint.genetic_parent_entity_ids,event.genetic_parent_entity_ids):
                        raise RuntimeError('runtime ancestry endpoint disagrees with materializer')
            sim_module.commit_subject_vm_birth_runtime=wrapper
            return self.events
        def __exit__(self,*args):
            sim_module.commit_subject_vm_birth_runtime=self.original
    return Ctx()


def _initial_credit_map(sim:Simulation,parent_ids:set[int])->dict[int,float]:
    active=np.flatnonzero(sim.entities.alive).astype(np.int32)
    credits={int(sim.entities.entity_id[row]):0.0 for row in active.tolist()}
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
    active=np.flatnonzero(sim.entities.alive).astype(np.int32); ids=[int(sim.entities.entity_id[row]) for row in active.tolist()]
    if any(eid not in credits for eid in ids): raise RuntimeError('living entity missing ancestry credit')
    return float(sum(credits[eid] for eid in ids if eid not in excluded))


def _branch_followup(sim:Simulation,credits:dict[int,float],parent_ids:set[int],parent_count:int,*,landmark_weighted_mass:float,landmark_two_parent_births:int,landmark_accepted:int,landmark_deaths:int)->dict[str,Any]:
    weighted_mass=float(landmark_weighted_mass); pairs=int(landmark_two_parent_births); accepted=int(landmark_accepted); deaths=int(landmark_deaths); checkpoints={}
    for relative in range(1,POST_LANDMARK_FOLLOWUP_STEPS+1):
        with _birth_event_observer(sim) as batches:
            stats=sim.step()
        accepted+=int(stats.reproduction_accepted); deaths+=int(stats.deaths)
        if len(batches)>1: raise RuntimeError('multiple birth batches in one step')
        if batches:
            m,p=_apply_ancestry_events(credits,batches[0]); weighted_mass+=m; pairs+=p
        if relative in (256,512,1024): checkpoints[str(relative)]=_living_descendant_mass(sim,credits,parent_ids)/parent_count
    return {
      'final_tick':int(sim.tick),'final_alive':int(np.count_nonzero(sim.entities.alive)),
      'cumulative_births_per_initial':float(sim.total_births/sim.cfg.world.initial_entities),
      'successful_reproduce_participant_count_from_landmark':accepted,'ordinary_deaths_from_landmark':deaths,
      'final_living_descendant_ancestry_mass_per_landmark_acting_parent':_living_descendant_mass(sim,credits,parent_ids)/parent_count,
      'cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent':weighted_mass/parent_count,
      'two_parent_birth_count_from_landmark':pairs,
      'descendant_ancestry_mass_per_parent_at_post_landmark_steps':checkpoints,
    }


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
        with RC.recording_resolver_step(source) as rec:
            source.step()
        if int(rec['tick'])!=tick: raise RuntimeError('resolver tick drift')
        if rec['effective_joint_event']:
            joint=rec['prospective_plan']['joint_participation']
            if joint is None: raise RuntimeError('effective joint event missing participation')
            parent_ids=set(joint['participant_a_entity_ids']+joint['participant_b_entity_ids']); parent_subjects=set(joint['participant_a_subject_ids']+joint['participant_b_subject_ids'])
            exposure={
              'tick':tick,'prospective_plan':rec['prospective_plan'],'prospective_reproduction_resolutions':rec['prospective_reproduction_resolutions'],
              'discarded_independent_plan':rec['actual_plan'],'discarded_independent_reproduction_resolutions':rec['actual_reproduction_resolutions'],
              'discarded_scout_semantic_state':source._full_checkpoint_state(),'landmark_parent_entity_ids':sorted(parent_ids),'landmark_parent_subject_ids':sorted(parent_subjects),
            }
            break
        if rec['prospective_reproduction_resolutions']!=rec['actual_reproduction_resolutions']: raise RuntimeError('non-effective scout changed reproduction causal resolutions')
        prospective=rec['prospective_plan']; actual=rec['actual_plan']
        for key in ('source_rows','parent_indices','parent_entity_ids','parent_subject_ids'):
            if prospective[key]!=actual[key]: raise RuntimeError('non-effective scout changed accepted births')
        RC.assert_builtin_resolver(source); source.save_full_checkpoint(rolling)
    if exposure is None:
        record={
          'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'graph_initializer_sha256':graph_sha,
          'effective_joint_exposure':False,'common_steps_executed':int(source.tick),'first_effective_exposure_tick':None,'landmark_acting_parent_count':0,
          'validity':{'common_source_independent':True,'built_in_resolver_checkpoint_compatible':True,'no_effective_exposure_by_fixed_window':int(source.tick)==EXPOSURE_WINDOW_STEPS,'seed_replacement_used':False,'window_extension_used':False},
          'primary_delta':None,'secondary_mediation_delta':None,
          'secondary_itt_delta':{'cumulative_births_per_initial':0.0,'final_alive':0.0,'successful_reproduce_participant_count':0.0,'ordinary_deaths':0.0},
          'arms':None,'world_steps':int(source.tick),'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False,
        }
    else:
        metadata,_=RC.read_checkpoint_bundle(rolling)
        if int(metadata['tick'])!=int(exposure['tick']): raise RuntimeError('rolling checkpoint not first effective tick-start')
        final_tick=int(exposure['tick'])+1+POST_LANDMARK_FOLLOWUP_STEPS
        independent,imeta=RC.restore_branch(rolling,partial/'independent',schema=TRANSACTION_INDEPENDENT_SCHEMA,final_tick=final_tick)
        joint,jmeta=RC.restore_branch(rolling,partial/'joint',schema=TRANSACTION_JOINT_SCHEMA,final_tick=final_tick)
        if not RC.configs_equal_except_transaction(independent,joint): raise RuntimeError('branch configs differ outside transaction schema')
        if imeta['state_sha256']!=jmeta['state_sha256'] or imeta['state_sha256']!=metadata['state_sha256']: raise RuntimeError('branch checkpoint identity mismatch')
        parent_ids=set(exposure['landmark_parent_entity_ids']); parent_count=len(parent_ids)
        if parent_count<2: raise RuntimeError('landmark parent cohort too small')
        independent_credits=_initial_credit_map(independent,parent_ids); joint_credits=_initial_credit_map(joint,parent_ids)
        with _birth_event_observer(independent) as independent_births:
            with RC.recording_resolver_step(independent) as independent_record:
                independent_stats=independent.step()
        with _birth_event_observer(joint) as joint_births:
            with RC.recording_resolver_step(joint) as joint_record:
                joint_stats=joint.step()
        replay=RC.semantic_leaf_exact_report(exposure['discarded_scout_semantic_state'],independent._full_checkpoint_state())
        if replay.get('passed') is not True: raise RuntimeError(f'independent landmark replay mismatch: {replay}')
        if independent_record['actual_plan']!=exposure['discarded_independent_plan'] or independent_record['actual_reproduction_resolutions']!=exposure['discarded_independent_reproduction_resolutions']: raise RuntimeError('independent landmark plan/resolution replay mismatch')
        if joint_record['actual_plan']!=exposure['prospective_plan'] or joint_record['actual_reproduction_resolutions']!=exposure['prospective_reproduction_resolutions']: raise RuntimeError('joint landmark differs from prospective scratch plan')
        if len(independent_births)>1 or len(joint_births)>1: raise RuntimeError('multiple landmark birth batches')
        imass=ipairs=0; jmass=jpairs=0
        if independent_births: imass,ipairs=_apply_ancestry_events(independent_credits,independent_births[0])
        if joint_births: jmass,jpairs=_apply_ancestry_events(joint_credits,joint_births[0])
        independent_landmark_birth_count=int(independent.last_birth_allocation.size); joint_landmark_birth_count=int(joint.last_birth_allocation.size)
        independent_metrics=_branch_followup(independent,independent_credits,parent_ids,parent_count,landmark_weighted_mass=imass,landmark_two_parent_births=ipairs,landmark_accepted=int(independent_stats.reproduction_accepted),landmark_deaths=int(independent_stats.deaths))
        joint_metrics=_branch_followup(joint,joint_credits,parent_ids,parent_count,landmark_weighted_mass=jmass,landmark_two_parent_births=jpairs,landmark_accepted=int(joint_stats.reproduction_accepted),landmark_deaths=int(joint_stats.deaths))
        primary=float(joint_metrics['final_living_descendant_ancestry_mass_per_landmark_acting_parent']-independent_metrics['final_living_descendant_ancestry_mass_per_landmark_acting_parent'])
        record={
          'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'graph_initializer_sha256':graph_sha,
          'effective_joint_exposure':True,'common_steps_executed':int(exposure['tick']+1),'first_effective_exposure_tick':int(exposure['tick']),
          'landmark_acting_parent_count':parent_count,'landmark_acting_parent_entity_ids':sorted(parent_ids),
          'validity':{'common_source_independent':True,'built_in_resolver_checkpoint_compatible':True,'rolling_tick_start_checkpoint_exact':True,'branch_configs_equal_except_transaction_schema':True,'independent_landmark_replay_exact_to_discarded_scout':True,'replay_identity_comparator':'src/se/analysis/parity.py::_semantic_leaves exact path/type/value','replay_semantic_leaf_count':int(replay['semantic_leaf_count']),'joint_landmark_exact_to_prospective_scratch_plan':True,'physical_birth_allocation_exact_between_arms_required':False,'study_local_materializer_used_both_arms':True,'legacy_lineage_id_used_for_primary':False,'seed_replacement_used':False,'window_extension_used':False},
          'primary_delta':primary,
          'secondary_mediation_delta':float(joint_metrics['cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent']-independent_metrics['cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent']),
          'secondary_itt_delta':{'cumulative_births_per_initial':float(joint_metrics['cumulative_births_per_initial']-independent_metrics['cumulative_births_per_initial']),'final_alive':int(joint_metrics['final_alive']-independent_metrics['final_alive']),'successful_reproduce_participant_count':int(joint_metrics['successful_reproduce_participant_count_from_landmark']-independent_metrics['successful_reproduce_participant_count_from_landmark']),'ordinary_deaths':int(joint_metrics['ordinary_deaths_from_landmark']-independent_metrics['ordinary_deaths_from_landmark'])},
          'landmark':{'independent_birth_count':independent_landmark_birth_count,'joint_birth_count':joint_landmark_birth_count,'independent_successful_reproduce_participants':int(independent_stats.reproduction_accepted),'joint_successful_reproduce_participants':int(joint_stats.reproduction_accepted)},
          'arms':{'independent-birth-v1':independent_metrics,'local-reciprocal-joint-birth-v1':joint_metrics},
          'world_steps':int(exposure['tick']+1+2*(POST_LANDMARK_FOLLOWUP_STEPS+1)),
          'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False,
        }
    unsigned=dict(record); record['record_sha256']=canonical_sha256(unsigned)
    (partial/'seed_result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    partial.rename(final); return record


def _launch_panel(*,target:Path,result_root:Path,log_dir:Path,max_workers:int)->dict[str,Any]:
    info=verify_target(target)
    if result_root.resolve()!=RESULT_ROOT.resolve(): raise ValueError('run-panel requires frozen result root')
    if max_workers not in (0,16): raise ValueError('max-workers must be 0 or 16')
    if result_root.exists(): raise FileExistsError('formal result root exists; no rerun')
    result_root.mkdir(parents=True); log_dir.mkdir(parents=True,exist_ok=True)
    workers=len(SEEDS) if max_workers==0 else max_workers; pending=list(SEEDS); active={}; completed=[]; failure=None; script=Path(__file__).resolve()
    while pending or active:
        while pending and len(active)<workers and failure is None:
            seed=pending.pop(0); out=(log_dir/f'seed_{seed}.stdout.log').open('w'); err=(log_dir/f'seed_{seed}.stderr.log').open('w')
            proc=subprocess.Popen([sys.executable,str(script),'run-seed','--target',str(target),'--result-root',str(result_root),'--seed',str(seed)],cwd=PROJECT,stdout=out,stderr=err,start_new_session=True)
            active[seed]=(proc,out,err)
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
            active.clear(); raise RuntimeError(f'seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun')
        if pending or active: time.sleep(.2)
    finals=[result_root/f'seed_{seed}'/'seed_result.json' for seed in SEEDS]
    if len(completed)!=len(SEEDS) or list(result_root.glob('_partial_seed_*')) or not all(path.is_file() for path in finals): raise RuntimeError('mechanical panel completeness failed')
    execution={'schema':EXECUTION_SCHEMA,'target_sha256':info['target_sha256'],'requested_max_workers':max_workers,'resolved_max_workers':workers,'completed_source_count':len(completed),'expected_source_count':len(SEEDS),'partial_source_count':0,'scientific_assessment_performed':False,'automatic_resume_rerun_overwrite':False}
    (result_root/'execution.json').write_text(json.dumps(execution,ensure_ascii=False,indent=2)+'\n'); return execution


def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('run-seed'); s.add_argument('--target',required=True,type=Path); s.add_argument('--result-root',required=True,type=Path); s.add_argument('--seed',required=True,type=int)
    p=sub.add_parser('run-panel'); p.add_argument('--target',required=True,type=Path); p.add_argument('--result-root',type=Path,default=RESULT_ROOT); p.add_argument('--log-dir',required=True,type=Path); p.add_argument('--max-workers',required=True,type=int,choices=(0,16))
    a=ap.parse_args()
    if a.cmd=='run-seed':
        result=run_seed(target=a.target.resolve(),result_root=a.result_root.resolve(),seed=a.seed); print(json.dumps({'seed':result['seed'],'record_sha256':result['record_sha256']}))
    else:
        print(json.dumps(_launch_panel(target=a.target.resolve(),result_root=a.result_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=a.max_workers)))
if __name__=='__main__': main()
