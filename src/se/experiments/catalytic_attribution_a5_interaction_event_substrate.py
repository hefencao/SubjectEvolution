"""CAT-A5 low-semantic carrier-side interaction-event substrate audit.

CAT-A4 showed that the causal source lacks a relation-bound direct consequence
carrier.  CAT-A5 qualifies a deliberately narrow materialization substrate
before any Subject Graph ingress: an ordinary OI1 interaction with an object
currently carried by another subject may create a sparse event for that current
physical carrier.  The only carrier coordinates are interaction presence and
realized material-displacement magnitude.

Stable relation/event/receiver IDs remain internal join/routing metadata.  The
batch never carries requester identity, requested amount, interaction kind or
failure reason, requester integrity damage, conditioning event identity,
canonical Action identity, reward/value/fitness, or a credit sign.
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
from ..env.object_custody import ObjectCustodyTransition
from ..policy import Action
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from ..subjects.object_interaction_event import (
    build_carrier_side_object_interaction_events,
    interaction_event_audit_payload,
)
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a3_relation_association import (
    A0Parameters,
    SubjectVMEffectEligibilityOwner,
    _a0_formal_cfg,
    _effect,
    _force_action,
    _set_intent_choice,
    _setup_contact,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE="CAT-A5"
TARGET_SCHEMA="se-catalytic-attribution-a5-interaction-event-substrate-target-v1"
RESULT_SCHEMA="se-catalytic-attribution-a5-interaction-event-substrate-result-v1"
PARENT_A4_RESULT_SHA256="efb1e45fbb0d1665a5125ab080c78c2d910fa8c851a16a9e2cbaf3adccd3fa20"
PARENT_A4_COMMIT_SHA="ef7d6c66a92dcf64726f20590a4e974baff36c94"
SUBSTRATE_COMMIT_SHA="5666225ef56736c7632ec567462997da43336b98"
DEVELOPMENT_SEEDS=(5991,5992)
SEEDS=tuple(int.from_bytes(hashlib.sha256(f"{PARENT_A4_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4],"big") & 0x7fffffff for i in range(8))
TICK_OFFSETS=tuple(1_000_000+int.from_bytes(hashlib.sha256(f"{PARENT_A4_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4],"big")%8_000_000 for i in range(8))
ARMS=("contained-transfer","exposed-transfer","exposed-no-source","no-attempt")


@dataclass(frozen=True)
class Parameters:
    episodes:int=12
    required_sources:int=7
    minimum_supported_events:int=6
    material_amount:float=1.0
    transfer_amount_logit_bias:float=-4.0
    capacity_per_subject:int=4
    max_age_ticks:int=2

    def validate(self)->None:
        if (self.episodes,self.required_sources,self.minimum_supported_events)!=(12,7,6):
            raise ValueError("CAT-A5 frozen panel/gate changed")
        if self.material_amount!=1.0 or self.transfer_amount_logit_bias!=-4.0:
            raise ValueError("CAT-A5 frozen material/intent setup changed")
        if (self.capacity_per_subject,self.max_age_ticks)!=(4,2):
            raise ValueError("CAT-A5 frozen effect candidate lifecycle changed")


def _action_map()->tuple[int,...]:
    values=[int(ObjectCustodyTransition.NONE)]*len(Action)
    values[int(Action.REST)]=int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    values[int(Action.SIGNAL)]=int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    return tuple(values)


def _cfg(*,seed:int,p:Parameters):
    base=_a0_formal_cfg(seed=seed,p=A0Parameters())
    cfg=replace(
        base,
        run=replace(base.run,seed=int(seed),ticks=32),
        world=replace(base.world,initial_entities=3,max_entities=3),
        policy=replace(base.policy,subject_object_custody_action_map=_action_map()),
    )
    validate_config(cfg)
    return cfg


def _ordinary_interaction(sim,*,requester:int,responder:int,object_index:int,transfer:bool,material_amount:float):
    _setup_contact(sim,requester=requester,carrier=responder,object_index=object_index)
    store=sim.environment.object_store
    store.material_state[object_index,:]=np.float32(0.0)
    store.material_state[object_index,0]=np.float32(material_amount)
    for row in range(3):
        _set_intent_choice(sim,row=row,choice=SubjectObjectIntentChoice.NONE,amount_bias=-4.0)
        _force_action(sim,row=row,action=int(Action.MOVE_RESOURCE))
    if transfer:
        _set_intent_choice(sim,row=requester,choice=SubjectObjectIntentChoice.TRANSFER,amount_bias=-4.0)
    sim.step()
    batch=build_carrier_side_object_interaction_events(
        intents=sim.last_subject_object_interaction_intents,
        resolution=sim.last_subject_object_interaction_resolution,
        entities=sim.entities,
        origin="subject-intent-owner",
    )
    staging_batch=build_carrier_side_object_interaction_events(
        intents=sim.last_subject_object_interaction_intents,
        resolution=sim.last_subject_object_interaction_resolution,
        entities=sim.entities,
        origin="explicit-staging",
    )
    return batch,staging_batch


def _episode(*,seed:int,tick:int,arm:str,runtime_dir:Path,p:Parameters)->dict[str,Any]:
    from ..runtime.sim import Simulation
    sim=Simulation(_cfg(seed=seed,p=p),runtime_dir,backend="cpu")
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3])
    sim.tick=int(tick)
    owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=p.capacity_per_subject,max_age_ticks=p.max_age_ticks)
    action=int(Action.REST) if arm=="contained-transfer" else int(Action.SIGNAL)
    source_event=0
    if arm!="no-attempt":
        source_event=_effect(sim,owner,requester=requester,actor=responder,object_index=0,action=action)
    else:
        # Establish an exposed ordinary relation so the no-attempt cut has the
        # same carrier-side physical relation but no OI1 intent/event.
        source_event=_effect(sim,owner,requester=requester,actor=responder,object_index=0,action=int(Action.SIGNAL))
    material=p.material_amount
    transfer=arm!="no-attempt"
    if arm=="exposed-no-source": material=0.0
    batch,staging_batch=_ordinary_interaction(sim,requester=requester,responder=responder,object_index=0,transfer=transfer,material_amount=material)
    resolution=sim.last_subject_object_interaction_resolution
    intents=sim.last_subject_object_interaction_intents
    if not transfer:
        return {
            "arm":arm,"source_event_id":source_event,"failure_reason":-1,"success":False,"settled_amount":0.0,
            "event_size":int(batch.size),"staging_event_size":int(staging_batch.size),"carrier_values":[],"relation_id":0,
            "selected_candidate_event_id":0,"evaluator_conditioning_event_id":0,
        }
    if resolution is None or intents is None or intents.size!=1:
        raise RuntimeError("CAT-A5 expected one ordinary OI1 intent/resolution")
    selected=0
    relation_id=int(intents.object_id[0])
    if batch.size==1:
        receiver_subject=int(batch.receiver_subject_ids[0])
        candidate=owner.candidate_for_relation(subject_id=receiver_subject,tick=int(resolution.settle_tick),relation_kind=1,relation_id=int(batch.relation_ids[0]))
        selected=0 if candidate is None else int(candidate.event_id)
    return {
        "arm":arm,
        "source_event_id":source_event,
        "failure_reason":int(resolution.failure_reason[0]),
        "success":bool(resolution.success[0]),
        "settled_amount":float(resolution.settled_amount[0]),
        "event_size":int(batch.size),
        "staging_event_size":int(staging_batch.size),
        "carrier_values":batch.carrier_values.tolist(),
        "relation_id":relation_id,
        "event_relation_id":0 if batch.size==0 else int(batch.relation_ids[0]),
        "receiver_entity_id":0 if batch.size==0 else int(batch.receiver_entity_ids[0]),
        "receiver_subject_id":0 if batch.size==0 else int(batch.receiver_subject_ids[0]),
        "selected_candidate_event_id":selected,
        "evaluator_conditioning_event_id":int(resolution.conditioning_custody_event_id[0]),
        "direct_requester_integrity_damage":float(resolution.requester_integrity_damage[0]),
    }


def _source(*,source_index:int,seed:int,tick_offset:int,runtime_root:Path,p:Parameters)->dict[str,Any]:
    rows=[]
    for aidx,arm in enumerate(ARMS):
        for episode in range(p.episodes):
            rows.append(_episode(seed=seed+aidx*100003+episode,tick=tick_offset+(aidx*p.episodes+episode)*8,arm=arm,runtime_dir=runtime_root/f"source_{source_index}"/arm/f"episode_{episode}",p=p))
    by={arm:[r for r in rows if r["arm"]==arm] for arm in ARMS}
    contained=[r for r in by["contained-transfer"] if r["failure_reason"]==int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)]
    exposed=[r for r in by["exposed-transfer"] if r["success"] and r["settled_amount"]>0.0]
    nosource=[r for r in by["exposed-no-source"] if r["failure_reason"]==int(SubjectObjectInteractionFailure.NO_SOURCE_MATERIAL)]
    noattempt=by["no-attempt"]
    audit=interaction_event_audit_payload()
    zero=lambda r: r["event_size"]==1 and r["carrier_values"]==[[1.0,0.0]]
    positive=lambda r: r["event_size"]==1 and r["carrier_values"][0][0]==1.0 and r["carrier_values"][0][1]>0.0
    gates={
        "enough_contained_contested_events":len(contained)>=p.minimum_supported_events,
        "enough_exposed_realized_transfer_events":len(exposed)>=p.minimum_supported_events,
        "enough_exposed_no_source_events":len(nosource)>=p.minimum_supported_events,
        "ordinary_event_routes_to_current_carrier_relation":all(r["event_size"]==1 and r["event_relation_id"]==r["relation_id"] and r["receiver_entity_id"]>0 and r["receiver_subject_id"]>0 for r in contained+exposed+nosource),
        "relation_metadata_selects_exact_effect_candidate":all(r["selected_candidate_event_id"]==r["source_event_id"]==r["evaluator_conditioning_event_id"]!=0 for r in contained+exposed+nosource),
        "contained_contest_event_is_presence_plus_zero_displacement":len(contained)>=p.minimum_supported_events and all(zero(r) for r in contained),
        "exposed_success_event_has_positive_realized_displacement":len(exposed)>=p.minimum_supported_events and all(positive(r) for r in exposed),
        "no_source_failure_is_intentionally_ambiguous_with_zero_displacement":len(nosource)>=p.minimum_supported_events and all(zero(r) and r["direct_requester_integrity_damage"]==0.0 for r in nosource),
        "no_attempt_produces_no_carrier_event":all(r["event_size"]==0 for r in noattempt),
        "explicit_staging_origin_produces_no_subject_event":all(r["staging_event_size"]==0 for r in contained+exposed+nosource),
        "event_schema_excludes_privileged_credit_fields":(
            audit["relation_id_subject_visible"] is False and audit["requester_identity_carrier"] is False and audit["interaction_kind_or_failure_reason_carrier"] is False and audit["requester_integrity_damage_carrier"] is False and audit["conditioning_custody_event_identity_carrier"] is False and audit["reward_value_fitness_carrier"] is False and audit["subject_graph_consumer"] is False
        ),
    }
    return {"source_index":source_index,"seed":seed,"tick_offset":tick_offset,"support":{"contained":len(contained),"exposed":len(exposed),"no_source":len(nosource)},"records":rows,"gates":gates,"source_qualified":bool(all(gates.values()))}


def _worker(job):
    i,seed,offset,root,params=job
    return _source(source_index=i,seed=seed,tick_offset=offset,runtime_root=Path(root),p=Parameters(**params))


def _run_sources(*,runtime_root:Path,p:Parameters,max_workers:int):
    if not 1<=max_workers<=len(SEEDS): raise ValueError("CAT-A5 max_workers outside source count")
    jobs=[(i,seed,TICK_OFFSETS[i],str(runtime_root),asdict(p)) for i,seed in enumerate(SEEDS)]
    if max_workers==1: rows=[_worker(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool: rows=list(pool.map(_worker,jobs))
    return sorted(rows,key=lambda r:r["source_index"])


def verify_target(path:Path):
    payload=json.loads(path.read_text(encoding="utf-8"));p=Parameters();p.validate();audit=interaction_event_audit_payload()
    checks={
        "schema":payload.get("schema")==TARGET_SCHEMA,"stage":payload.get("stage")==STAGE,"status":payload.get("status")=="PREREGISTERED-LOW-SEMANTIC-INTERACTION-EVENT-SUBSTRATE-AUDIT",
        "parent_result":payload.get("parent_a4_result_sha256")==PARENT_A4_RESULT_SHA256,"parent_commit":payload.get("parent_a4_commit_sha")==PARENT_A4_COMMIT_SHA,"substrate_commit":payload.get("interaction_event_substrate_commit_sha")==SUBSTRATE_COMMIT_SHA,
        "seeds":tuple(payload.get("seeds",()))==SEEDS,"tick_offsets":tuple(payload.get("tick_offsets",()))==TICK_OFFSETS,"development":tuple(payload.get("development_seeds_excluded",()))==DEVELOPMENT_SEEDS,"parameters":payload.get("parameters")==asdict(p),
        "carrier":payload.get("carrier_coordinates")==audit["carrier_coordinates"],"no_privileged":payload.get("conditioning_event_identity_carrier") is False and payload.get("requester_integrity_damage_carrier") is False and payload.get("failure_reason_carrier") is False,"no_graph":payload.get("subject_graph_consumer") is False,"no_live_write":payload.get("live_write_authorized") is False,
    }
    return {"valid":bool(all(checks.values())),"checks":checks,"target_sha256":_sha256_file(path)}


def run(*,target_path:Path,output:Path,max_workers:int=1):
    p=Parameters();p.validate();v=verify_target(target_path)
    if not v["valid"]: raise ValueError(f"CAT-A5 target invalid: {v}")
    sources=_run_sources(runtime_root=output.parent/f"{output.stem}_runtime",p=p,max_workers=max_workers);names=tuple(sources[0]["gates"]);counts={g:sum(bool(s["gates"][g]) for s in sources) for g in names};qs=sum(bool(s["source_qualified"]) for s in sources);q=qs>=p.required_sources
    result={"schema":RESULT_SCHEMA,"stage":STAGE,"status":"QUALIFIED-LOW-SEMANTIC-INTERACTION-EVENT-SUBSTRATE" if q else "NOT-QUALIFIED-LOW-SEMANTIC-INTERACTION-EVENT-SUBSTRATE","qualified":q,"qualified_sources":qs,"required_sources":p.required_sources,"gate_counts":counts,"source_count":len(sources),"target_sha256":v["target_sha256"],"parameters":asdict(p),"event_audit":interaction_event_audit_payload(),"sources":sources,"interpretation_boundary":"Passing qualifies only carrier-side low-semantic event materialization and internal relation join metadata. It does not schedule/retain an event into Subject VM, assign credit sign/magnitude, expose evaluator ancestry, or authorize modulation/live-write.","next_if_qualified":"Add a bounded pending/reception lifecycle and separately qualify that ordinary involved subjects receive the event at the intended tick without event-ID/semantic leakage; only then test attribution-owned consequence association/modulation causal cuts.","execution":{"max_workers":int(max_workers),"scientific_target_identity_input":False}}
    _write_json(output,result);return result


def main(argv=None):
    ap=argparse.ArgumentParser(description="CAT-A5 interaction-event substrate audit");sub=ap.add_subparsers(dest="command",required=True);v=sub.add_parser("verify-target");v.add_argument("--target",type=Path,required=True);r=sub.add_parser("run");r.add_argument("--target",type=Path,required=True);r.add_argument("--output",type=Path,required=True);r.add_argument("--max-workers",type=int,default=1);args=ap.parse_args(argv)
    if args.command=="verify-target": print(json.dumps(verify_target(args.target),ensure_ascii=False,indent=2))
    else: print(json.dumps(run(target_path=args.target,output=args.output,max_workers=args.max_workers),ensure_ascii=False,indent=2))

if __name__=="__main__": main()
