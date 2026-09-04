from __future__ import annotations
import hashlib, importlib.util, json, sys, tempfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import numpy as np

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
CORE=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'
sys.path[:0]=[str(PROJECT/'src'),str(STUDY),str(CORE)]
from recorder import RequestFormationAccumulator
import runner_core as RC
from se.cfg import validate_config
from se.intents import build_intents
from se.policy import Action, PolicyDecision
from se.runtime.sim import Simulation
from se.subject_vm.action_candidate import derive_action_candidates

MECHANICAL_SEED=5380001
ACTION_PORTS=tuple(range(8,16)); ARGUMENT_PORTS=(16,17,18); TOKEN_WIDTH=24
SOURCE_PATHS=(
 'src/se/intents.py','src/se/subject_vm/action_candidate.py','src/se/subject_vm/runtime.py',
 'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
 'studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py',
 'docs/迭代/v0.537_current-observed_entity_targeted_move_social_request_formation_attribution_source-first审查.md',
 'studies/cognition_entity_targeted_movement_request_formation_funnel_recorder_preflight_v1/recorder.py',
 'studies/cognition_entity_targeted_movement_request_formation_funnel_recorder_preflight_v1/run_preflight.py',
)

def sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def close(sim:Simulation)->None: sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()

def load_module(name:str,path:Path):
    spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f'cannot load {path}')
    module=importlib.util.module_from_spec(spec); sys.modules[name]=module; spec.loader.exec_module(module); return module

def decision(action:Action)->PolicyDecision:
    return PolicyDecision(action=np.asarray([int(action)],dtype=np.int16),probability=np.ones(1,dtype=np.float32),entropy=np.zeros(1,dtype=np.float32),direction_x=np.zeros(1,dtype=np.float32),direction_y=np.ones(1,dtype=np.float32),selected_partner=np.asarray([-1],dtype=np.int32),logits=np.zeros((1,len(Action)),dtype=np.float32))

def candidate_surface(*,candidate_action:Action|None,target_bound:bool,policy_action:Action,ambiguous:bool=False):
    stable=np.asarray([101,202],dtype=np.uint64); active=np.asarray([0],dtype=np.int32)
    if candidate_action is None and not ambiguous:
        intents=build_intents(active,stable,decision(policy_action),7)
        runtime=SimpleNamespace(last_emitted_cognition_operation=None,last_candidate_route_accounting=None,last_emitted_action_candidates=None)
        return SimpleNamespace(subject_vm=runtime,last_intents=intents,tick=8)
    tokens=np.zeros((1,TOKEN_WIDTH),dtype=np.float32)
    if ambiguous:
        tokens[0,ACTION_PORTS[int(Action.MOVE_SOCIAL)]]=1.0; tokens[0,ACTION_PORTS[int(Action.SHARE)]]=1.0
    else:
        tokens[0,ACTION_PORTS[int(candidate_action)]]=1.0
    emitted=np.asarray([True],dtype=bool)
    batch,accounting=derive_action_candidates(
        operation_tokens=tokens,emitted=emitted,action_ports=ACTION_PORTS,argument_ports=ARGUMENT_PORTS,
        rows=np.asarray([0],dtype=np.int32),cognition_ordinals=np.asarray([1],dtype=np.int32),
        entity_reference_slots=np.asarray([0 if target_bound else -1],dtype=np.int16),
        entity_reference_entity_ids=np.asarray([202 if target_bound else 0],dtype=np.uint64),
    )
    intents=build_intents(active,stable,decision(policy_action),7,parameterized_candidates=batch)
    operation=SimpleNamespace(emitted=emitted)
    runtime=SimpleNamespace(last_emitted_cognition_operation=operation,last_candidate_route_accounting=accounting,last_emitted_action_candidates=batch)
    return SimpleNamespace(subject_vm=runtime,last_intents=intents,tick=8)

def synthetic_contract()->dict[str,Any]:
    cases={
      'matched': candidate_surface(candidate_action=Action.MOVE_SOCIAL,target_bound=True,policy_action=Action.MOVE_SOCIAL),
      'action_mismatch': candidate_surface(candidate_action=Action.MOVE_SOCIAL,target_bound=True,policy_action=Action.REST),
      'unbound_target': candidate_surface(candidate_action=Action.MOVE_SOCIAL,target_bound=False,policy_action=Action.MOVE_SOCIAL),
      'non_move_candidate': candidate_surface(candidate_action=Action.SHARE,target_bound=True,policy_action=Action.SHARE),
      'ambiguous_action': candidate_surface(candidate_action=None,target_bound=False,policy_action=Action.REST,ambiguous=True),
      'no_operation': candidate_surface(candidate_action=None,target_bound=False,policy_action=Action.REST),
    }
    expected={
      'matched':[1,1,1,1,1,1,1],
      'action_mismatch':[1,1,1,1,0,0,0],
      'unbound_target':[1,1,1,0,0,0,0],
      'non_move_candidate':[1,1,0,0,0,0,0],
      'ambiguous_action':[1,0,0,0,0,0,0],
      'no_operation':[0,0,0,0,0,0,0],
    }
    out={}
    from recorder import STAGES
    for name,sim in cases.items():
        acc=RequestFormationAccumulator(); observed=acc.observe(sim,tick=7)
        vector=[observed[k] for k in STAGES]
        if vector!=expected[name]: raise AssertionError((name,vector,expected[name]))
        out[name]={'stage_counts':observed,'payload':acc.payload()}
    if out['ambiguous_action']['payload']['accounting_totals']['ambiguous_action_rows']!=1:
        raise AssertionError('ambiguous action accounting not preserved')
    if out['unbound_target']['payload']['candidate_route_any_rows']!=1:
        raise AssertionError('unbound matching candidate should remain an admitted generic route but not a target-bound request')
    # Explicit stale/no-operation sequence: second observation must add no stage or accounting counts.
    seq=RequestFormationAccumulator(); seq.observe(cases['matched'],tick=7); before=seq.payload(); seq.observe(cases['no_operation'],tick=8); after=seq.payload()
    if after['stage_counts']!=before['stage_counts'] or after['accounting_totals']!=before['accounting_totals'] or after['calls']!=2:
        raise AssertionError('no-operation tick retained/duplicated prior candidate state')
    out['matched_then_no_operation']={'before':before,'after':after}
    return out

def enabled_config(seed:int,ticks:int):
    base=RC.build_config(seed,ticks=ticks,transaction_schema='local-reciprocal-joint-birth-v1')
    cfg=replace(base,entities=replace(base.entities,natal_dispersal_schema='inherited-energy-costed-isotropic-natal-dispersal-v1',natal_dispersal_max_distance=4.0,natal_dispersal_energy_per_distance=0.01/0.35),policy=replace(base.policy,subject_entity_targeted_movement_mediation_schema='current-observed-entity-targeted-move-social-v1'))
    validate_config(cfg); return cfg

def real_integration()->dict[str,Any]:
    cfg=enabled_config(MECHANICAL_SEED,2)
    with tempfile.TemporaryDirectory(prefix='se-request-funnel-preflight-') as td:
        root=Path(td); source=Simulation(cfg,root/'source',backend='cpu'); RC.assert_builtin_resolver(source)
        natural=RC.natural_module(); initial=np.flatnonzero(source.entities.alive).astype(np.int32); graph_sha=natural.randomize_graph_structure(source.subject_vm,initial,seed=MECHANICAL_SEED)
        checkpoint=root/'tick0.sechk'; source.save_full_checkpoint(checkpoint); close(source)
        observed=Simulation.from_checkpoint(checkpoint,root/'observed',backend='cpu',until_tick=2)
        control=Simulation.from_checkpoint(checkpoint,root/'control',backend='cpu',until_tick=2)
        try:
            RC.assert_builtin_resolver(observed); RC.assert_builtin_resolver(control)
            pre=RC.semantic_leaf_exact_report(observed._full_checkpoint_state(),control._full_checkpoint_state()); assert pre.get('passed') is True
            cut=load_module('request_funnel_frozen_bearing_cut',PROJECT/'studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py')
            acc=RequestFormationAccumulator(); step_reports=[]
            for tick in range(2):
                with cut.bearing_expression_cut() as observed_cut: observed.step()
                obs=acc.observe(observed,tick=tick)
                with cut.bearing_expression_cut() as control_cut: control.step()
                if observed_cut.payload()!=control_cut.payload(): raise AssertionError('bearing-cut audit drift between observer/control')
                state=RC.semantic_leaf_exact_report(observed._full_checkpoint_state(),control._full_checkpoint_state())
                intents=RC.semantic_leaf_exact_report(observed.last_intents,control.last_intents)
                resolutions=RC.semantic_leaf_exact_report(observed.last_resolutions,control.last_resolutions)
                if not all(x.get('passed') is True for x in (state,intents,resolutions)): raise AssertionError((state,intents,resolutions))
                step_reports.append({'tick':tick,'observed':obs,'bearing_cut_audit_exact':True,'state_semantic_leaf_count':int(state.get('semantic_leaf_count',0)),'intent_exact':True,'resolution_exact':True})
            return {'graph_initializer_sha256':graph_sha,'checkpoint_prestate_exact':True,'prestate_semantic_leaf_count':int(pre.get('semantic_leaf_count',0)),'same_frozen_bearing_cut_both_branches':True,'two_step_state_exact':True,'step_reports':step_reports,'recorder_payload':acc.payload(),'mechanical_simulation_instances':3,'mechanical_world_step_calls':4}
        finally: close(observed); close(control)

def build_report()->dict[str,Any]:
    synthetic=synthetic_contract(); integration=real_integration()
    unsigned={
      'schema':'subjectevolution-request-formation-funnel-recorder-preflight-v1','status':'PASS','mechanical_seed':MECHANICAL_SEED,
      'mechanical_seed_is_420_panel_seed':False,'fresh_scientific_runs':0,'fresh_scientific_world_steps':0,'frozen_420_source_rerun':False,
      'shared_runtime_or_config_change':False,'future_seed_family_selected':False,'scientific_assessment_performed':False,
      'synthetic_contract':synthetic,'integration':integration,
      'source_identities':[{'path':p,'sha256':sha(PROJECT/p)} for p in SOURCE_PATHS],
      'claim_boundary':'Nonfresh mechanical observer qualification only. It proves the study-local post-step recorder can separate operation/candidate/MOVE_SOCIAL/target-bound/ordinary-Action-match/route/requested stages and read existing fail-closed accounting without changing runtime state. It does not measure fresh natural request supply, choose a seed family, alter policy/locality/movement/reproduction, requalify contact, or authorize Selection/V7.',
    }
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main()->None:
    report=build_report(); out=STUDY/'preflight.json'; out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':report['status'],'canonical_sha256':report['canonical_sha256'],'mechanical_world_steps':report['integration']['mechanical_world_step_calls']}))
if __name__=='__main__': main()
