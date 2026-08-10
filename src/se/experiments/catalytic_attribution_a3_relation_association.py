"""CAT-A3 non-oracle delayed relation association causal-cut audit.

CAT-A2 qualified bounded effect-conditioned candidates but did not associate a
later consequence.  CAT-A3 asks whether the ordinary interaction relation is
sufficient to resolve those candidates without reading the evaluator's
conditioning event identity.

The selector is deliberately limited to:
  * the ordinary OI1 intent's already-materialized target object relation;
  * the current physical carrier relation for that object; and
  * the bounded CAT-A2 effect-candidate owner.
It never receives ``conditioning_custody_event_id/tick`` or the provenance actor
fields.  Those fields are read only after selection as evaluator ground truth.
No graph input, modulation or live-write is performed.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..policy import Action, ParametricPolicy
from ..env.object_custody import ObjectCustodyTransition
from ..subject_vm import OBJECT_CUSTODY_RELATION_KIND, SubjectVMEffectEligibilityOwner
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from .catalytic_attribution_a0 import Parameters as A0Parameters, _formal_cfg as _a0_formal_cfg, _set_intent_choice
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE="CAT-A3"
TARGET_SCHEMA="se-catalytic-attribution-a3-relation-association-target-v1"
RESULT_SCHEMA="se-catalytic-attribution-a3-relation-association-result-v1"
PARENT_A2_RESULT_SHA256="81c29ea5d01687b39d094308b839c099eaaf8b1576430988a1d552fa134a24c9"
PARENT_A2_COMMIT_SHA="23e0e15792281dcc6dcd029f62f9e2eee560c5ce"
DEVELOPMENT_SEEDS=(3991,3992)
SEEDS=tuple(int.from_bytes(hashlib.sha256(f"{PARENT_A2_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4],"big") & 0x7fffffff for i in range(8))
TICK_OFFSETS=tuple(1_000_000+int.from_bytes(hashlib.sha256(f"{PARENT_A2_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4],"big")%8_000_000 for i in range(8))
ARMS=("matched-relation","mismatched-other-subject","expired-cause","staging-no-candidate","competing-live-effects")

@dataclass(frozen=True)
class Parameters:
    episodes:int=12
    required_sources:int=7
    minimum_supported_consequences:int=6
    capacity_per_subject:int=4
    max_age_ticks:int=2
    def validate(self):
        if (self.episodes,self.required_sources,self.minimum_supported_consequences)!=(12,7,6): raise ValueError("CAT-A3 frozen support changed")
        if (self.capacity_per_subject,self.max_age_ticks)!=(4,2): raise ValueError("CAT-A3 effect candidate lifecycle changed")


def _action_map() -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.RELEASE)
    return tuple(values)


def _cfg(*,seed:int,p:Parameters):
    base=_a0_formal_cfg(seed=seed,p=A0Parameters())
    cfg=replace(
        base,
        run=replace(base.run,seed=int(seed),ticks=32),
        world=replace(base.world,initial_entities=3,max_entities=3),
        policy=replace(base.policy, subject_object_custody_action_map=_action_map()),
    )
    validate_config(cfg); return cfg


def _force_action(sim,*,row:int,action:int)->None:
    strategy=sim.entities.genotype[:,sim.policy.STRATEGY_START:sim.policy.STRATEGY_STOP].reshape(sim.entities.genotype.shape[0],len(Action),sim.policy.STRATEGY_FEATURES)
    strategy[row,:,:]=np.float32(0.0); strategy[row,:,0]=np.float32(-40.0); strategy[row,int(action),0]=np.float32(40.0)


def _setup_contact(sim,*,requester:int,carrier:int,object_index:int)->None:
    store=sim.environment.object_store
    sim.entities.x[:]=np.float32(5.0); sim.entities.y[:]=np.float32(5.0)
    sim.entities.x[[requester,carrier]]=np.float32(40.0); sim.entities.y[[requester,carrier]]=np.float32(40.0)
    for row in (requester,carrier):
        sim.entities.genotype[row,0]=np.float32(1.0); sim.entities.information_store[row]=np.float32(1.0)
        sim.entities.energy[row]=np.float32(sim.cfg.entities.max_energy); sim.entities.integrity[row]=np.float32(1.0)
        sim.entities.fertility[row]=np.float32(0.0); sim.entities.oxygenation[row]=np.float32(1.0)
        sim.entities.tissue_condition[row]=np.float32(1.0); sim.entities.structure_condition[row]=np.float32(1.0); sim.entities.physiology_sensor_multiplier[row]=np.float32(1.0)
    store.x[:]=np.float32(6.0); store.y[:]=np.float32(6.0)
    store.x[object_index]=np.float32(40.0); store.y[object_index]=np.float32(40.0); store.material_state[object_index,0]=np.float32(1.0)


def _observe_effect(owner,*,sim,result,action:int)->None:
    actor_rows=np.flatnonzero(np.asarray(sim.entities.entity_id)==np.uint64(result.actor_entity_id))
    if actor_rows.size!=1: raise RuntimeError("CAT-A3 actor entity identity drift")
    row=int(actor_rows[0]); sid=int(sim.entities.primary_subject_id[row])
    owner.observe_action_effect(event_id=int(result.source_action_event_id),tick=int(result.source_action_event_tick),entity_id=int(result.actor_entity_id),subject_id=sid,action_id=int(action),relation_kind=OBJECT_CUSTODY_RELATION_KIND,relation_id=int(result.object_id),endogenous=int(result.source_action_event_id)>0,success=bool(result.success),previous_state=(int(result.previous_carrier_entity_id),int(result.previous_mode)),resulting_state=(int(result.resulting_carrier_entity_id),int(result.resulting_mode)))


def _effect(sim,owner,*,requester:int,actor:int,object_index:int,action:int=int(Action.REST))->int:
    store=sim.environment.object_store; oid=int(store.object_id[object_index])
    if int(action) != int(Action.SIGNAL) and int(store.carrier_entity_id[object_index])!=0:
        sim.environment.object_custody_system.stage_release(store,object_id=oid)
    _setup_contact(sim,requester=requester,carrier=actor,object_index=object_index)
    for row in range(3): _set_intent_choice(sim,row=row,choice=SubjectObjectIntentChoice.NONE,amount_bias=-4.0); _force_action(sim,row=row,action=int(Action.MOVE_RESOURCE))
    _force_action(sim,row=actor,action=int(action))
    sim.step(); results=sim.last_subject_object_custody_action_results
    if results is None or len(results)!=1: raise RuntimeError(f"CAT-A3 expected one OA1 effect settlement, got {results!r}")
    result=results[0]; _observe_effect(owner,sim=sim,result=result,action=int(action))
    if not result.success: raise RuntimeError("CAT-A3 source effect failed")
    return int(result.source_action_event_id)


def _consequence(sim,owner,*,requester:int,carrier:int,object_index:int)->dict[str,Any]:
    _setup_contact(sim,requester=requester,carrier=carrier,object_index=object_index)
    for row in range(3): _set_intent_choice(sim,row=row,choice=SubjectObjectIntentChoice.NONE,amount_bias=-4.0); _force_action(sim,row=row,action=int(Action.MOVE_RESOURCE))
    _set_intent_choice(sim,row=requester,choice=SubjectObjectIntentChoice.TRANSFER,amount_bias=-4.0)
    tick=int(sim.tick); sim.step()
    intents=sim.last_subject_object_interaction_intents; resolution=sim.last_subject_object_interaction_resolution
    if intents is None or resolution is None or intents.size!=1: raise RuntimeError("CAT-A3 expected one ordinary OI1 intent")
    target_oid=int(intents.object_id[0]); store=sim.environment.object_store
    pos=int(np.searchsorted(store.object_id,np.uint64(target_oid)))
    carrier_entity=int(store.carrier_entity_id[pos])
    carrier_rows=np.flatnonzero(np.asarray(sim.entities.entity_id)==np.uint64(carrier_entity)) if carrier_entity>0 else np.empty(0,dtype=int)
    selected=None; carrier_subject=0
    if carrier_rows.size==1:
        carrier_subject=int(sim.entities.primary_subject_id[int(carrier_rows[0])])
        selected=owner.candidate_for_relation(subject_id=carrier_subject,tick=tick,relation_kind=OBJECT_CUSTODY_RELATION_KIND,relation_id=target_oid)
    # Ground truth is inspected only after relation-key selection above.
    return {
      "tick":tick,"target_object_id":target_oid,"current_carrier_entity_id":carrier_entity,"current_carrier_subject_id":carrier_subject,
      "selected_candidate_event_id":0 if selected is None else int(selected.event_id),
      "failure_reason":int(resolution.failure_reason[0]),"direct_requester_integrity_damage":float(resolution.requester_integrity_damage[0]),
      "evaluator_conditioning_event_id":int(resolution.conditioning_custody_event_id[0]),"evaluator_conditioning_subject_id":int(resolution.conditioning_actor_subject_id[0]),
    }


def _episode(*,seed:int,tick:int,arm:str,runtime_dir:Path,p:Parameters)->dict[str,Any]:
    sim=__import__('se.runtime.sim',fromlist=['Simulation']).Simulation(_cfg(seed=seed,p=p),runtime_dir,backend='cpu')
    requester,responder,other=map(int,np.flatnonzero(sim.entities.alive)[:3]); store=sim.environment.object_store
    if store.count<2: raise RuntimeError("CAT-A3 requires at least two objects")
    oa,ob=0,1; sim.tick=int(tick)
    owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=p.capacity_per_subject,max_age_ticks=p.max_age_ticks)
    source_a=0; source_b=0; live_before=0
    if arm=="matched-relation":
        source_a=_effect(sim,owner,requester=requester,actor=responder,object_index=oa)
        out=_consequence(sim,owner,requester=requester,carrier=responder,object_index=oa)
    elif arm=="mismatched-other-subject":
        source_a=_effect(sim,owner,requester=requester,actor=responder,object_index=oa)
        # Other subject independently establishes the relation that later produces the consequence.
        other_owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=p.capacity_per_subject,max_age_ticks=p.max_age_ticks)
        source_b=_effect(sim,other_owner,requester=requester,actor=other,object_index=ob)
        out=_consequence(sim,owner,requester=requester,carrier=other,object_index=ob)
    elif arm=="expired-cause":
        source_a=_effect(sim,owner,requester=requester,actor=responder,object_index=oa)
        sim.tick=int(sim.tick)+p.max_age_ticks+1
        out=_consequence(sim,owner,requester=requester,carrier=responder,object_index=oa)
    elif arm=="staging-no-candidate":
        oid=int(store.object_id[ob]); _setup_contact(sim,requester=requester,carrier=responder,object_index=ob)
        sim.environment.object_custody_system.stage_attach(store,object_id=oid,carrier_entity_id=int(sim.entities.entity_id[responder]),contained=True)
        out=_consequence(sim,owner,requester=requester,carrier=responder,object_index=ob)
    elif arm=="competing-live-effects":
        # Establish one ordinary effect on relation A, then end that physical
        # state through a second ordinary canonical Action.  The release is the
        # current bounded candidate for relation A and removes A from OA1's
        # carried-object targeting priority without giving the study a target-ID
        # override.  Relation B can then be established ordinarily, leaving two
        # live effect candidates on distinct relations.
        _effect(sim,owner,requester=requester,actor=responder,object_index=oa)
        source_a=_effect(sim,owner,requester=requester,actor=responder,object_index=oa,action=int(Action.SIGNAL))
        source_b=_effect(sim,owner,requester=requester,actor=responder,object_index=ob)
        sid=int(sim.entities.primary_subject_id[responder]); live_before=len(owner.candidates(subject_id=sid,tick=int(sim.tick)))
        out=_consequence(sim,owner,requester=requester,carrier=responder,object_index=ob)
    else: raise ValueError(arm)
    return {"arm":arm,"source_a_event_id":source_a,"source_b_event_id":source_b,"live_candidates_before_competing_consequence":live_before,**out}


def _source(*,source_index:int,seed:int,tick_offset:int,runtime_root:Path,p:Parameters):
    rows=[]
    for aidx,arm in enumerate(ARMS):
        for episode in range(p.episodes):
            rows.append(_episode(seed=seed+aidx*100003+episode,tick=tick_offset+(aidx*p.episodes+episode)*16,arm=arm,runtime_dir=runtime_root/f"source_{source_index}"/arm/f"episode_{episode}",p=p))
    by={arm:[r for r in rows if r['arm']==arm] for arm in ARMS}
    contested=lambda arm:[r for r in by[arm] if r['failure_reason']==int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)]
    m=contested('matched-relation'); mm=contested('mismatched-other-subject'); ex=contested('expired-cause'); st=contested('staging-no-candidate'); cp=contested('competing-live-effects')
    gates={
      'matched_relation_has_enough_real_consequences':len(m)>=p.minimum_supported_consequences,
      'matched_relation_selects_exact_ground_truth_without_event_id_input':len(m)>=p.minimum_supported_consequences and all(r['selected_candidate_event_id']==r['source_a_event_id']==r['evaluator_conditioning_event_id'] for r in m),
      'mismatched_other_subject_relation_rejects_wrong_candidate':len(mm)>=p.minimum_supported_consequences and all(r['selected_candidate_event_id']==0 and r['evaluator_conditioning_event_id']==r['source_b_event_id']!=0 and r['evaluator_conditioning_subject_id']!=0 for r in mm),
      'expired_true_cause_has_no_fallback_candidate':len(ex)>=p.minimum_supported_consequences and all(r['selected_candidate_event_id']==0 and r['evaluator_conditioning_event_id']==r['source_a_event_id']!=0 for r in ex),
      'staging_relation_has_no_candidate_and_no_endogenous_ancestry':len(st)>=p.minimum_supported_consequences and all(r['selected_candidate_event_id']==0 and r['evaluator_conditioning_event_id']==0 for r in st),
      'competing_live_effects_select_target_relation_candidate':len(cp)>=p.minimum_supported_consequences and all(r['live_candidates_before_competing_consequence']==2 and r['selected_candidate_event_id']==r['source_b_event_id']==r['evaluator_conditioning_event_id'] and r['source_a_event_id']!=r['source_b_event_id'] for r in cp),
    }
    return {'source_index':source_index,'seed':seed,'tick_offset':tick_offset,'records':rows,'support':{a:len(contested(a)) for a in ARMS},'gates':gates,'source_qualified':bool(all(gates.values()))}


def _worker(job):
    i,seed,offset,root,params=job; return _source(source_index=i,seed=seed,tick_offset=offset,runtime_root=Path(root),p=Parameters(**params))

def _run_sources(*,runtime_root:Path,p:Parameters,max_workers:int):
    if not 1<=max_workers<=len(SEEDS): raise ValueError('CAT-A3 max_workers outside source count')
    jobs=[(i,s,TICK_OFFSETS[i],str(runtime_root),asdict(p)) for i,s in enumerate(SEEDS)]
    if max_workers==1: rows=[_worker(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool: rows=list(pool.map(_worker,jobs))
    return sorted(rows,key=lambda r:r['source_index'])


def verify_target(path:Path):
    payload=json.loads(path.read_text(encoding='utf-8')); p=Parameters(); p.validate()
    checks={'schema':payload.get('schema')==TARGET_SCHEMA,'stage':payload.get('stage')==STAGE,'status':payload.get('status')=='PREREGISTERED-NONORACLE-RELATION-ASSOCIATION-CAUSAL-CUT','parent_result':payload.get('parent_a2_result_sha256')==PARENT_A2_RESULT_SHA256,'parent_commit':payload.get('parent_a2_commit_sha')==PARENT_A2_COMMIT_SHA,'seeds':tuple(payload.get('seeds',()))==SEEDS,'tick_offsets':tuple(payload.get('tick_offsets',()))==TICK_OFFSETS,'development':tuple(payload.get('development_seeds_excluded',()))==DEVELOPMENT_SEEDS,'parameters':payload.get('parameters')==asdict(p),'action_map':payload.get('ordinary_action_map')=={'REST':'attached-contained','SIGNAL':'release'},'selector_inputs':payload.get('association_selector_inputs')==['ordinary-oi1-target-object-relation','current-physical-carrier-subject','bounded-effect-candidate-owner'],'no_event_oracle':payload.get('conditioning_event_identity_selector_input') is False,'no_consequence_value':payload.get('delayed_consequence_value_selector_input') is False,'no_live_write':payload.get('live_write_authorized') is False}
    return {'valid':bool(all(checks.values())),'checks':checks,'target_sha256':_sha256_file(path)}

def run(*,target_path:Path,output:Path,max_workers:int=1):
    p=Parameters();p.validate();v=verify_target(target_path)
    if not v['valid']: raise ValueError(f'CAT-A3 target invalid: {v}')
    sources=_run_sources(runtime_root=output.parent/f'{output.stem}_runtime',p=p,max_workers=max_workers); names=tuple(sources[0]['gates']); counts={g:sum(bool(s['gates'][g]) for s in sources) for g in names}; qs=sum(bool(s['source_qualified']) for s in sources); q=qs>=p.required_sources
    result={'schema':RESULT_SCHEMA,'stage':STAGE,'status':'QUALIFIED-NONORACLE-RELATION-ASSOCIATION' if q else 'NOT-QUALIFIED-NONORACLE-RELATION-ASSOCIATION','qualified':q,'qualified_sources':qs,'required_sources':p.required_sources,'gate_counts':counts,'source_count':len(sources),'target_sha256':v['target_sha256'],'parameters':asdict(p),'sources':sources,'interpretation_boundary':'CAT-A3 may qualify relation-key association from ordinary interaction target/current carrier to a bounded effect candidate without evaluator conditioning event-ID routing. It remains an attribution-only runtime/evaluator seam and does not deliver consequence value to the graph or authorize modulation/live-write.','next_if_qualified':'Design Subject-owned consequence ingress/credit modulation only after a separate audit establishes what objective interaction fact is available to the involved Subject without leaking evaluator causal identity; then causal-cut modulation must still precede chronic selection.','execution':{'max_workers':int(max_workers),'scientific_target_identity_input':False}}
    _write_json(output,result);return result

def main(argv=None):
    ap=argparse.ArgumentParser(description='CAT-A3 non-oracle relation association audit');sub=ap.add_subparsers(dest='command',required=True);v=sub.add_parser('verify-target');v.add_argument('--target',type=Path,required=True);r=sub.add_parser('run');r.add_argument('--target',type=Path,required=True);r.add_argument('--output',type=Path,required=True);r.add_argument('--max-workers',type=int,default=1);args=ap.parse_args(argv)
    if args.command=='verify-target': print(json.dumps(verify_target(args.target),ensure_ascii=False,indent=2))
    else: print(json.dumps(run(target_path=args.target,output=args.output,max_workers=args.max_workers),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
