from __future__ import annotations

import hashlib, json
from pathlib import Path
from typing import Any
import sys
import numpy as np

PROJECT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
REPAIR=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'
sys.path.insert(0,str(PROJECT/'src')); sys.path.insert(0,str(REPAIR)); sys.path.insert(0,str(HERE))

import runner_core as R
import endpoint_observer as E
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation

HISTORICAL_SEED=409101
EXPECTED_FIRST_EFFECTIVE_TICK=131
MAX_SEARCH_STEPS=1024
PREFLIGHT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_ancestry_endpoint_scope_preflight_v1')
SCHEMA='subjectevolution-joint-reproduction-ancestry-endpoint-scope-preflight-v1'


def canonical_sha(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def run_preflight(root:PREFLIGHT_ROOT.__class__=PREFLIGHT_ROOT)->dict[str,Any]:
    root=Path(root)
    if root.exists(): raise FileExistsError('endpoint-scope preflight output exists; preserve first run')
    root.mkdir(parents=True)
    cfg=R.build_config(HISTORICAL_SEED,ticks=MAX_SEARCH_STEPS+2,transaction_schema=R.TRANSACTION_INDEPENDENT_SCHEMA)
    source=Simulation(cfg,root/'common_source',backend='cpu'); R.assert_builtin_resolver(source)
    natural=R.natural_module(); initial=np.flatnonzero(source.entities.alive).astype(np.int32)
    graph_sha=natural.randomize_graph_structure(source.subject_vm,initial,seed=HISTORICAL_SEED)
    rolling=root/'tick_start.sechk'; source.save_full_checkpoint(rolling)
    checkpoint_writes=1; exposure=None
    for _ in range(MAX_SEARCH_STEPS):
        tick=int(source.tick)
        with R.recording_resolver_step(source) as observed:
            source.step()
        if observed['effective_joint_event']:
            exposure={'tick':tick,'prospective_plan':observed['prospective_plan'],'prospective_resolutions':observed['prospective_reproduction_resolutions'],'independent_plan':observed['actual_plan'],'independent_resolutions':observed['actual_reproduction_resolutions'],'semantic_state':source._full_checkpoint_state()}
            break
        if observed['prospective_reproduction_resolutions']!=observed['actual_reproduction_resolutions']:
            raise RuntimeError('non-effective scout resolution drift')
        source.save_full_checkpoint(rolling); checkpoint_writes+=1
    if exposure is None or exposure['tick']!=EXPECTED_FIRST_EFFECTIVE_TICK:
        raise RuntimeError(f'historical first effective tick drift: {None if exposure is None else exposure["tick"]}')
    rolling_meta,_=read_checkpoint_bundle(rolling)
    if int(rolling_meta['tick'])!=EXPECTED_FIRST_EFFECTIVE_TICK: raise RuntimeError('rolling checkpoint tick drift')
    final_tick=EXPECTED_FIRST_EFFECTIVE_TICK+1
    independent,imeta=R.restore_branch(rolling,root/'independent',schema=R.TRANSACTION_INDEPENDENT_SCHEMA,final_tick=final_tick)
    joint,jmeta=R.restore_branch(rolling,root/'joint',schema=R.TRANSACTION_JOINT_SCHEMA,final_tick=final_tick)
    if not R.configs_equal_except_transaction(independent,joint): raise RuntimeError('branch config drift')
    if imeta['state_sha256']!=jmeta['state_sha256'] or imeta['state_sha256']!=rolling_meta['state_sha256']: raise RuntimeError('branch source checkpoint mismatch')

    with E.birth_event_observer(independent) as independent_events:
        with R.recording_resolver_step(independent) as independent_record:
            independent.step()
    with E.birth_event_observer(joint) as joint_events:
        with R.recording_resolver_step(joint) as joint_record:
            joint.step()

    replay=R.semantic_leaf_exact_report(exposure['semantic_state'],independent._full_checkpoint_state())
    if replay.get('passed') is not True: raise RuntimeError(f'independent replay mismatch: {replay}')
    if independent_record['actual_plan']!=exposure['independent_plan'] or independent_record['actual_reproduction_resolutions']!=exposure['independent_resolutions']:
        raise RuntimeError('independent landmark replay mismatch')
    if joint_record['actual_plan']!=exposure['prospective_plan'] or joint_record['actual_reproduction_resolutions']!=exposure['prospective_resolutions']:
        raise RuntimeError('joint landmark prospective mismatch')

    if len(independent_events)!=1 or independent_events[0]['event'].size<1:
        raise RuntimeError('historical independent landmark did not exercise committed ordinary birth')
    ie=independent_events[0]
    if ie['runtime_endpoint_published'] is not False or ie['explicit_genetic_parentage'] is not False:
        raise RuntimeError('historical independent landmark did not exercise ordinary unpublished endpoint path')
    if not np.all(np.asarray(ie['event'].genetic_parent_count)==1):
        raise RuntimeError('historical independent event is not ordinary single-parent ancestry')

    if len(joint_events)!=1 or joint_events[0]['event'].size<1:
        raise RuntimeError('historical joint landmark did not exercise committed joint birth')
    je=joint_events[0]
    if je['runtime_endpoint_published'] is not True or je['explicit_genetic_parentage'] is not True:
        raise RuntimeError('historical joint landmark did not exercise explicit published endpoint path')
    if not np.any(np.asarray(je['event'].genetic_parent_count)==2):
        raise RuntimeError('historical joint event lacks two-parent ancestry')

    post_i=independent.save_full_checkpoint(root/'independent_post_landmark.sechk')
    post_j=joint.save_full_checkpoint(root/'joint_post_landmark.sechk')
    result={
      'schema':SCHEMA,'evidence_class':'HISTORICAL_NONFRESH_MECHANICAL_PREFLIGHT','historical_seed':HISTORICAL_SEED,
      'historical_seed_selection_rule':'first seed in already-consumed frozen 409xxx panel; not selected by effect or contrast',
      'fresh_seed_selection_performed':False,'scientific_effect_assessment_performed':False,'selection_qualification':False,'V7_authorized':False,
      'graph_initializer_sha256':graph_sha,'first_effective_joint_tick':EXPECTED_FIRST_EFFECTIVE_TICK,'rolling_checkpoint_write_count_before_landmark':checkpoint_writes,
      'branch_source_state_sha256':rolling_meta['state_sha256'],'disabled_scout_replay_semantic_exact':True,'disabled_scout_replay_semantic_leaf_count':int(replay['semantic_leaf_count']),
      'independent_landmark_plan_exact_to_discarded_scout':True,'prospective_joint_plan_exact_to_enabled_landmark':True,'prospective_joint_resolutions_exact_to_enabled_landmark':True,
      'ordinary_single_parent_analysis_event_size':int(ie['event'].size),'ordinary_single_parent_runtime_endpoint_published':False,'ordinary_single_parent_parent_counts':[int(x) for x in ie['event'].genetic_parent_count.tolist()],
      'joint_explicit_parentage_analysis_event_size':int(je['event'].size),'joint_runtime_endpoint_published':True,'joint_parent_counts':[int(x) for x in je['event'].genetic_parent_count.tolist()],
      'post_observer_independent_checkpoint_ok':post_i.is_file(),'post_observer_joint_checkpoint_ok':post_j.is_file(),
      'simulation_step_calls':int(EXPECTED_FIRST_EFFECTIVE_TICK+1+2),
      'claim_boundary':'Mechanical endpoint-scope/checkpoint/replay evidence on one consumed historical source only; no fresh supply or scientific joint-effect inference.'}
    result['result_canonical_sha256']=canonical_sha(result)
    (root/'preflight_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result

if __name__=='__main__':
    r=run_preflight(); print(json.dumps({'result_canonical_sha256':r['result_canonical_sha256'],'first_effective_joint_tick':r['first_effective_joint_tick'],'ordinary_endpoint_published':r['ordinary_single_parent_runtime_endpoint_published'],'joint_endpoint_published':r['joint_runtime_endpoint_published']}))
