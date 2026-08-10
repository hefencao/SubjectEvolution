"""CAT-A6 bounded ordinary interaction-event reception lifecycle audit.

A5 qualified low-semantic carrier-side event materialization. A6 independently
qualifies when that carrier becomes available to the causal-source Subject VM,
how long it is retained, deterministic capacity/order semantics, death/clone/
checkpoint lifecycle, and current behavioral/RNG/world neutrality. It still has
no graph, policy, credit, modulation, or live-write consumer.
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
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SubjectVMEffectEligibilityOwner,
    SubjectVMInteractionEventReceptionConfig,
    SubjectVMInteractionEventReceptionOwner,
)
from ..subjects.object_interaction_event import ReceivedObjectInteractionEventBatch
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a3_relation_association import _effect
from .catalytic_attribution_a5_interaction_event_substrate import (
    Parameters as A5Parameters,
    _cfg as _a5_cfg,
    _force_action,
    _ordinary_interaction,
    _set_intent_choice,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE="CAT-A6"
TARGET_SCHEMA="se-catalytic-attribution-a6-reception-lifecycle-target-v1"
RESULT_SCHEMA="se-catalytic-attribution-a6-reception-lifecycle-result-v1"
PARENT_A5_RESULT_SHA256="f6836584b5bec0755a6579b1ce788aeedba95f68c26eb762558562bc484d9a7c"
PARENT_A5_COMMIT_SHA="bf1d1856e29efcf25ed087dc81629fd464a47a5e"
RECEPTION_SUBSTRATE_COMMIT_SHA="d6b9d960fbc24907b203c9d0fa52c6774c8d12ff"
DEVELOPMENT_SEEDS=(6991,6992)
DEVELOPMENT_TICK_OFFSETS=(9_906_991,9_906_992)
SEEDS=tuple(int.from_bytes(hashlib.sha256(f"{PARENT_A5_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4],"big") & 0x7fffffff for i in range(8))
TICK_OFFSETS=tuple(1_000_000+int.from_bytes(hashlib.sha256(f"{PARENT_A5_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4],"big")%8_000_000 for i in range(8))
ARMS=("contained-transfer","exposed-transfer","exposed-no-source","no-attempt")


@dataclass(frozen=True)
class Parameters:
    episodes:int=10
    required_sources:int=7
    minimum_supported_events:int=6
    capacity_per_subject:int=4
    retention_ticks:int=2
    material_amount:float=1.0
    transfer_amount_logit_bias:float=-4.0

    def validate(self)->None:
        if (self.episodes,self.required_sources,self.minimum_supported_events)!=(10,7,6):
            raise ValueError("CAT-A6 frozen panel/gate changed")
        if (self.capacity_per_subject,self.retention_ticks)!=(4,2):
            raise ValueError("CAT-A6 frozen reception lifecycle changed")
        if self.material_amount!=1.0 or self.transfer_amount_logit_bias!=-4.0:
            raise ValueError("CAT-A6 frozen interaction setup changed")


def _cfg(*,seed:int,p:Parameters,enabled:bool=True):
    base=_a5_cfg(seed=seed,p=A5Parameters())
    reception=(
        SubjectVMInteractionEventReceptionConfig(
            schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
            enabled=True,
            capacity_per_subject=p.capacity_per_subject,
            retention_ticks=p.retention_ticks,
        )
        if enabled else SubjectVMInteractionEventReceptionConfig()
    )
    cfg=replace(base,subject_vm=replace(base.subject_vm,interaction_event_reception=reception))
    validate_config(cfg)
    return cfg


def _quiet(sim:Simulation)->None:
    for row in np.flatnonzero(sim.entities.alive).tolist():
        _set_intent_choice(sim,row=int(row),choice=SubjectObjectIntentChoice.NONE,amount_bias=-4.0)
        _force_action(sim,row=int(row),action=int(Action.MOVE_RESOURCE))


def _interaction_episode(*,seed:int,tick:int,arm:str,runtime_dir:Path,p:Parameters)->dict[str,Any]:
    sim=Simulation(_cfg(seed=seed,p=p,enabled=True),runtime_dir,backend="cpu")
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3])
    sim.tick=int(tick)
    owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=4,max_age_ticks=2)
    action=int(Action.REST) if arm=="contained-transfer" else int(Action.SIGNAL)
    _effect(sim,owner,requester=requester,actor=responder,object_index=0,action=action)
    material=0.0 if arm=="exposed-no-source" else p.material_amount
    transfer=arm!="no-attempt"
    manual,_staging=_ordinary_interaction(
        sim,requester=requester,responder=responder,object_index=0,
        transfer=transfer,material_amount=material,
    )
    integrated=sim.last_subject_object_interaction_event_batch
    reception_before=sim.subject_vm.last_interaction_event_reception
    reception_owner=sim.subject_vm.interaction_event_reception_owner
    if reception_owner is None:
        raise RuntimeError("CAT-A6 reception owner missing")
    pending_before=int(reception_owner.diagnostics()["pending_event_count"])
    event_id=0 if integrated.size==0 else int(integrated.event_ids[0])
    relation_id=0 if integrated.size==0 else int(integrated.relation_ids[0])
    carrier=[] if integrated.size==0 else integrated.carrier_values.tolist()
    interaction_tick=-1 if integrated.size==0 else int(integrated.interaction_ticks[0])
    same_tick_size=0 if reception_before is None else int(reception_before.size)
    _quiet(sim); sim.step()
    delivered=sim.subject_vm.last_interaction_event_reception
    delivered_size=0 if delivered is None else int(delivered.size)
    delivered_event_ids=[] if delivered is None else delivered.event_ids.tolist()
    delivered_relation_ids=[] if delivered is None else delivered.relation_ids.tolist()
    delivered_carrier=[] if delivered is None else delivered.carrier_values.tolist()
    delivery_tick=-1 if delivered is None else int(delivered.tick)
    receiver_sid=int(sim.entities.primary_subject_id[responder])
    retained_delivery=[r.event_id for r in reception_owner.retained_for_subject(subject_id=receiver_sid,tick=delivery_tick)] if delivery_tick>=0 else []
    _quiet(sim); sim.step()
    retained_last_tick=int(sim.tick-1)
    retained_second=[r.event_id for r in reception_owner.retained_for_subject(subject_id=receiver_sid,tick=retained_last_tick)]
    _quiet(sim); sim.step()
    expired=[r.event_id for r in reception_owner.retained_for_subject(subject_id=receiver_sid,tick=int(sim.tick-1))]
    diagnostics=reception_owner.diagnostics()
    return {
        "arm":arm,"event_size":int(integrated.size),"manual_event_size":int(manual.size),
        "event_id":event_id,"relation_id":relation_id,"carrier_values":carrier,
        "interaction_tick":interaction_tick,"same_tick_reception_size":same_tick_size,
        "pending_before_delivery":pending_before,"delivery_size":delivered_size,
        "delivery_event_ids":delivered_event_ids,"delivery_relation_ids":delivered_relation_ids,
        "delivery_carrier_values":delivered_carrier,"delivery_tick":delivery_tick,
        "retained_at_delivery":retained_delivery,"retained_second_tick":retained_second,"retained_after_expiry":expired,
        "reception_diagnostics":diagnostics,
    }


def _death_cut(*,seed:int,tick:int,runtime_dir:Path,p:Parameters)->dict[str,Any]:
    sim=Simulation(_cfg(seed=seed,p=p,enabled=True),runtime_dir,backend="cpu")
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3]); sim.tick=int(tick)
    owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=4,max_age_ticks=2)
    _effect(sim,owner,requester=requester,actor=responder,object_index=0,action=int(Action.SIGNAL))
    sim.entities.age[responder]=int(sim.cfg.entities.max_age)
    _ordinary_interaction(sim,requester=requester,responder=responder,object_index=0,transfer=True,material_amount=p.material_amount)
    materialized=int(sim.last_subject_object_interaction_event_batch.size)
    alive_after=bool(sim.entities.alive[responder])
    pending=sim.subject_vm.interaction_event_reception_owner.diagnostics()["pending_event_count"]
    _quiet(sim); sim.step()
    delivered=sim.subject_vm.last_interaction_event_reception
    return {"materialized":materialized,"receiver_alive_after_event_tick":alive_after,"pending_after_death":int(pending),"next_tick_delivery_size":0 if delivered is None else int(delivered.size)}


def _checkpoint_cut(*,seed:int,tick:int,runtime_dir:Path,p:Parameters)->dict[str,Any]:
    sim=Simulation(_cfg(seed=seed,p=p,enabled=True),runtime_dir/'source',backend="cpu")
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3]); sim.tick=int(tick)
    owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=4,max_age_ticks=2)
    _effect(sim,owner,requester=requester,actor=responder,object_index=0,action=int(Action.REST))
    _ordinary_interaction(sim,requester=requester,responder=responder,object_index=0,transfer=True,material_amount=p.material_amount)
    source_state=sim.subject_vm.interaction_event_reception_owner.snapshot_state()
    clone=sim.clone(runtime_dir/'clone')
    checkpoint=runtime_dir/'pending.sechk'; sim.save_full_checkpoint(checkpoint)
    restored=Simulation.from_checkpoint(checkpoint,runtime_dir/'restored',backend='cpu')
    clone_state=clone.subject_vm.interaction_event_reception_owner.snapshot_state()
    restored_state=restored.subject_vm.interaction_event_reception_owner.snapshot_state()
    for current in (sim,clone,restored):
        _quiet(current); current.step()
    payloads=[]
    for current in (sim,clone,restored):
        batch=current.subject_vm.last_interaction_event_reception
        payloads.append((batch.event_ids.tolist(),batch.relation_ids.tolist(),batch.carrier_values.tolist()))
    return {"clone_state_exact":clone_state==source_state,"checkpoint_state_exact":restored_state==source_state,"delivery_payloads_equal":payloads[0]==payloads[1]==payloads[2],"delivery_size":len(payloads[0][0])}


def _owner_bound_cut(*,seed:int,p:Parameters)->dict[str,Any]:
    owner=SubjectVMInteractionEventReceptionOwner(capacity_per_subject=p.capacity_per_subject,retention_ticks=p.retention_ticks)
    base=1000+(int(seed)%1000)*10
    event_ids=np.asarray([base+5,base+1,base+4,base+2,base+3],dtype=np.uint64)
    n=event_ids.size
    batch=ReceivedObjectInteractionEventBatch(
        schema='carrier-side-object-interaction-event-v1',row_count=1,event_ids=event_ids,
        receiver_rows=np.zeros(n,dtype=np.int32),receiver_entity_ids=np.full(n,11,dtype=np.uint64),
        receiver_subject_ids=np.full(n,101,dtype=np.uint64),relation_ids=np.arange(1,n+1,dtype=np.uint64),
        interaction_ticks=np.full(n,50,dtype=np.int64),
        carrier_values=np.column_stack((np.ones(n,dtype=np.float32),np.arange(n,dtype=np.float32))),
    )
    owner.enqueue(batch,settle_tick=50)
    delivered=owner.advance(tick=51,alive=np.array([True]),entity_ids=np.array([11],dtype=np.uint64),subject_ids=np.array([101],dtype=np.uint64))
    return {"delivered_ids":delivered.event_ids.tolist(),"capacity_evictions":owner.accounting.capacity_evictions,"expected_ids":sorted(event_ids.tolist())[1:]}


def _neutrality_cut(*,seed:int,tick:int,runtime_dir:Path,p:Parameters)->dict[str,Any]:
    def run(enabled:bool,label:str):
        sim=Simulation(_cfg(seed=seed,p=p,enabled=enabled),runtime_dir/label,backend='cpu')
        requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3]); sim.tick=int(tick)
        owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=4,max_age_ticks=2)
        _effect(sim,owner,requester=requester,actor=responder,object_index=0,action=int(Action.REST))
        _ordinary_interaction(sim,requester=requester,responder=responder,object_index=0,transfer=True,material_amount=p.material_amount)
        _quiet(sim); sim.step()
        store=sim.environment.object_store
        return {
            "actions":sim.last_intents.action.tolist(),"energy":sim.entities.energy.tolist(),"integrity":sim.entities.integrity.tolist(),
            "fertility":sim.entities.fertility.tolist(),"resource_store":sim.entities.resource_store.tolist(),
            "object_material":store.material_state.tolist(),"carrier":store.carrier_entity_id.tolist(),"mode":store.custody_mode.tolist(),
            "next_entity_id":int(sim.entities.next_entity_id),"alive":sim.entities.alive.tolist(),
        }
    a=run(True,'enabled'); b=run(False,'disabled')
    return {"world_behavior_exact":a==b}


def _source(*,source_index:int,seed:int,tick_offset:int,runtime_root:Path,p:Parameters)->dict[str,Any]:
    records=[]
    for aidx,arm in enumerate(ARMS):
        for episode in range(p.episodes):
            records.append(_interaction_episode(seed=seed+aidx*100003+episode,tick=tick_offset+(aidx*p.episodes+episode)*16,arm=arm,runtime_dir=runtime_root/f'source_{source_index}'/arm/f'episode_{episode}',p=p))
    event_records=[r for r in records if r['arm']!='no-attempt']
    no_attempt=[r for r in records if r['arm']=='no-attempt']
    death=_death_cut(seed=seed+700001,tick=tick_offset+9000,runtime_dir=runtime_root/f'source_{source_index}'/'death',p=p)
    checkpoint=_checkpoint_cut(seed=seed+700002,tick=tick_offset+10000,runtime_dir=runtime_root/f'source_{source_index}'/'checkpoint',p=p)
    bound=_owner_bound_cut(seed=seed,p=p)
    neutral=_neutrality_cut(seed=seed+700003,tick=tick_offset+11000,runtime_dir=runtime_root/f'source_{source_index}'/'neutral',p=p)
    enough=sum(r['event_size']==1 for r in event_records)>=3*p.minimum_supported_events
    exact_next=all(r['same_tick_reception_size']==0 and r['pending_before_delivery']==1 and r['delivery_size']==1 and r['delivery_tick']==r['interaction_tick']+1 and r['delivery_event_ids']==[r['event_id']] for r in event_records)
    carrier_exact=all(r['delivery_relation_ids']==[r['relation_id']] and r['delivery_carrier_values']==r['carrier_values'] for r in event_records)
    lifecycle=all(r['retained_at_delivery']==[r['event_id']] and r['retained_second_tick']==[r['event_id']] and r['retained_after_expiry']==[] for r in event_records)
    noevent=all(r['event_size']==0 and r['pending_before_delivery']==0 and r['delivery_size']==0 for r in no_attempt)
    gates={
        'enough_ordinary_materialized_events':enough,
        'no_same_tick_reception_and_exact_next_tick_delivery':exact_next,
        'low_semantic_carrier_preserved_with_internal_relation_join':carrier_exact,
        'retention_and_expiry_are_exactly_bounded':lifecycle,
        'no_attempt_produces_no_reception':noevent,
        'receiver_death_clears_pending_before_delivery':death['materialized']==1 and not death['receiver_alive_after_event_tick'] and death['pending_after_death']==0 and death['next_tick_delivery_size']==0,
        'clone_and_checkpoint_preserve_pending_lifecycle':all((checkpoint['clone_state_exact'],checkpoint['checkpoint_state_exact'],checkpoint['delivery_payloads_equal'])) and checkpoint['delivery_size']==1,
        'capacity_and_multi_event_order_are_deterministic':bound['delivered_ids']==bound['expected_ids'] and bound['capacity_evictions']==1,
        'reception_sidecar_is_behavior_rng_world_neutral':neutral['world_behavior_exact'],
        'reception_has_no_graph_policy_credit_consumer':all(
            r['reception_diagnostics'].get('subject_graph_consumer') is False
            and r['reception_diagnostics'].get('policy_consumer') is False
            and r['reception_diagnostics'].get('credit_or_modulation') is False
            and r['reception_diagnostics'].get('relation_id_subject_visible') is False
            and r['reception_diagnostics'].get('event_id_subject_visible') is False
            for r in records
        ),
    }
    fingerprint=hashlib.sha256(json.dumps([(r['event_id'],r['interaction_tick']) for r in event_records],separators=(',',':')).encode()).hexdigest()
    return {'source_index':source_index,'seed':seed,'tick_offset':tick_offset,'source_qualified':bool(all(gates.values())),'gates':gates,'event_fingerprint':fingerprint,'death_cut':death,'checkpoint_cut':checkpoint,'bound_cut':bound,'neutrality_cut':neutral,'records':records}


def _run_one(args):
    return _source(**args)


def _run_sources(*,runtime_root:Path,p:Parameters,max_workers:int)->list[dict[str,Any]]:
    args=[dict(source_index=i,seed=SEEDS[i],tick_offset=TICK_OFFSETS[i],runtime_root=runtime_root,p=p) for i in range(8)]
    if max_workers<=1: rows=[_run_one(value) for value in args]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as executor: rows=list(executor.map(_run_one,args))
    return sorted(rows,key=lambda value:int(value['source_index']))


def build_target(*,development:dict[int,dict[str,Any]]|None=None)->dict[str,Any]:
    p=Parameters(); p.validate(); development=development or {}
    disclosure=[]
    for seed in DEVELOPMENT_SEEDS:
        row=development.get(seed)
        if row is not None:
            disclosure.append(f"Development seed {seed}: {sum(row['gates'].values())}/{len(row['gates'])} mechanism gates passed; formal seed/tick space excludes this run.")
    disclosure += [
        'Reception is next-tick only: an event settled at t cannot alter the policy/graph execution that created it.',
        'relation_id/event_id remain internal lifecycle/join metadata; Subject-visible payload remains A5 two-coordinate carrier only.',
        'Passing does not qualify graph ingress, credit sign/magnitude, modulation, live-write, feedback learning, or chronic selection.',
    ]
    return {
        'schema':TARGET_SCHEMA,'stage':STAGE,'status':'PREREGISTERED-BOUNDED-INTERACTION-EVENT-RECEPTION-LIFECYCLE',
        'parent_a5_result_sha256':PARENT_A5_RESULT_SHA256,'parent_a5_commit_sha':PARENT_A5_COMMIT_SHA,
        'reception_substrate_commit_sha':RECEPTION_SUBSTRATE_COMMIT_SHA,
        'development_seeds_excluded':list(DEVELOPMENT_SEEDS),'development_tick_offsets_excluded':list(DEVELOPMENT_TICK_OFFSETS),'seeds':list(SEEDS),'tick_offsets':list(TICK_OFFSETS),'parameters':asdict(p),
        'reception_tick_rule':'interaction_tick + 1','subject_visible_carrier_width':2,'relation_id_subject_visible':False,'event_id_subject_visible':False,
        'subject_graph_consumer':False,'policy_consumer':False,'credit_or_modulation_consumer':False,'birth_inherits_pending_events':False,'death_clears_pending_events':True,
        'development_disclosure':disclosure,
        'formal_interpretation_boundary':'Passing qualifies only ordinary bounded next-tick reception/retention lifecycle for the already-qualified A5 low-semantic event. It does not qualify attribution credit value/sign, graph ingress, modulation/live-write, feedback learning, or chronic selection.',
        'next_if_qualified':'Preregister an attribution-owned reception-to-effect-candidate binding cut that consumes only A5 carrier plus internal A3 relation association, still without assigning value/sign or writing graph parameters.',
    }


def verify_target(path:Path)->dict[str,Any]:
    payload=json.loads(path.read_text(encoding='utf-8')); p=Parameters(); p.validate()
    checks={
        'schema':payload.get('schema')==TARGET_SCHEMA,'stage':payload.get('stage')==STAGE,'parent':payload.get('parent_a5_result_sha256')==PARENT_A5_RESULT_SHA256,
        'substrate':payload.get('reception_substrate_commit_sha')==RECEPTION_SUBSTRATE_COMMIT_SHA,'dev_seeds':tuple(payload.get('development_seeds_excluded',()))==DEVELOPMENT_SEEDS,'dev_ticks':tuple(payload.get('development_tick_offsets_excluded',()))==DEVELOPMENT_TICK_OFFSETS,'seeds':tuple(payload.get('seeds',()))==SEEDS,'ticks':tuple(payload.get('tick_offsets',()))==TICK_OFFSETS,
        'parameters':payload.get('parameters')==asdict(p),'next_tick':payload.get('reception_tick_rule')=='interaction_tick + 1','carrier_width':payload.get('subject_visible_carrier_width')==2,
        'ids_hidden':payload.get('relation_id_subject_visible') is False and payload.get('event_id_subject_visible') is False,'no_graph':payload.get('subject_graph_consumer') is False,
        'no_policy':payload.get('policy_consumer') is False,'no_credit':payload.get('credit_or_modulation_consumer') is False,'no_birth_inherit':payload.get('birth_inherits_pending_events') is False,'death_clear':payload.get('death_clears_pending_events') is True,
    }
    return {'valid':bool(all(checks.values())),'checks':checks,'target_sha256':_sha256_file(path)}


def run(*,target_path:Path,output:Path,max_workers:int=1):
    p=Parameters();p.validate();verified=verify_target(target_path)
    if not verified['valid']: raise ValueError(f'CAT-A6 target invalid: {verified}')
    sources=_run_sources(runtime_root=output.parent/f'{output.stem}_runtime',p=p,max_workers=max_workers)
    names=tuple(sources[0]['gates']); counts={name:sum(bool(source['gates'][name]) for source in sources) for name in names}; qualified_sources=sum(bool(source['source_qualified']) for source in sources)
    fingerprints=[source['event_fingerprint'] for source in sources]; independent=len(set(fingerprints))==len(fingerprints); qualified=qualified_sources>=p.required_sources and independent
    result={'schema':RESULT_SCHEMA,'stage':STAGE,'status':'QUALIFIED-BOUNDED-INTERACTION-EVENT-RECEPTION-LIFECYCLE' if qualified else 'NOT-QUALIFIED-BOUNDED-INTERACTION-EVENT-RECEPTION-LIFECYCLE','qualified':qualified,'qualified_sources':qualified_sources,'required_sources':p.required_sources,'gate_counts':counts,'source_count':len(sources),'event_fingerprints_unique':independent,'target_sha256':verified['target_sha256'],'parameters':asdict(p),'sources':sources,'interpretation_boundary':'Passing qualifies only ordinary next-tick bounded reception/retention of the A5 low-semantic carrier. Internal event/relation identity remains non-carrier metadata and no graph/policy/credit/modulation/live-write consumer exists.','next_if_qualified':'Test attribution-owned binding between received A5 carrier and A3-selected effect candidate without value/sign assignment before any graph modulation.','execution':{'max_workers':int(max_workers),'scientific_target_identity_input':False}}
    _write_json(output,result); return result


def main(argv=None):
    ap=argparse.ArgumentParser(description='CAT-A6 interaction-event reception lifecycle audit'); sub=ap.add_subparsers(dest='command',required=True)
    v=sub.add_parser('verify-target'); v.add_argument('--target',type=Path,required=True)
    r=sub.add_parser('run'); r.add_argument('--target',type=Path,required=True); r.add_argument('--output',type=Path,required=True); r.add_argument('--max-workers',type=int,default=1)
    args=ap.parse_args(argv)
    if args.command=='verify-target': print(json.dumps(verify_target(args.target),ensure_ascii=False,indent=2))
    else: print(json.dumps(run(target_path=args.target,output=args.output,max_workers=args.max_workers),ensure_ascii=False,indent=2))

if __name__=='__main__': main()
