"""PRED-IT0: persist bounded microstep cognition in the existing ThoughtEvent DAG."""
from __future__ import annotations
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import hashlib, json
import numpy as np

from ..policy import Action
from ..subject_vm import (
    OP_LINEAR, SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
    SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA,
    SubjectVMCognitiveMicrostepConfig, SubjectVMThoughtEventRecallAccounting,
    validate_subject_vm_config,
)
from ..subject_vm.thought_event_causal_ancestry_v2 import resolve_causal_action_thought_ancestry
from ..runtime import subject_vm_activation as adapter
from . import subject_vm_prediction_query_emission as qe0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE='PRED-IT0'
TARGET_SCHEMA='se-subject-vm-pred-it0-target-v1'
RECORD_SCHEMA='se-subject-vm-pred-it0-record-v1'
REPORT_SCHEMA='se-subject-vm-pred-it0-development-report-v1'
DIAGNOSTIC_SEED_FAMILIES=('721xx','723xx')
DEVELOPMENT_SEEDS=(72401,72402,72403,72404)

@dataclass(frozen=True)
class Parameters:
    subjects:int=16
    microsteps:int=1
    active_recall_node:int=4
    mixed_request_stride:int=2
    def validate(self):
        if (self.subjects,self.microsteps,self.active_recall_node,self.mixed_request_stride)!=(16,1,4,2): raise ValueError('PRED-IT0 fixture changed')

def _enable(rt, *, persistence:bool, active_recall:bool=True):
    p=Parameters(); micro=SubjectVMCognitiveMicrostepConfig(
        schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA, enabled=True,max_microsteps=p.microsteps,
        exclude_previous_recalled_event=True,
        intermediate_thought_event_schema=(SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA if persistence else 'disabled'),
        persist_intermediate_thought_events=persistence,
    )
    cfg=replace(rt.cfg,thought_event=replace(rt.cfg.thought_event,recall=replace(rt.cfg.thought_event.recall,cognitive_microstep=micro)))
    validate_subject_vm_config(cfg); rt.cfg=cfg; assert rt.storage is not None and rt.thought_event_arena is not None
    rt.storage.cfg=cfg; rt.thought_event_arena.cfg=cfg
    if active_recall:
        n=p.active_recall_node; rt.storage.node_expressed[:,n]=True; rt.storage.node_operator_id[:,n]=OP_LINEAR
        rt.storage.node_activation_period[:,n]=np.uint16(1);rt.storage.node_activation_phase[:,n]=np.uint8(0)
        rt.storage.node_recall_port[:,n]=np.int16(0);rt.storage.node_recall_gate[:,n]=np.float32(1.0)
        rt.storage.validate_internal()
    return rt

def _sim(rt,p:qe0.Parameters):
    rows=np.arange(p.subjects,dtype=np.int32); s=rt.storage; assert s is not None
    return SimpleNamespace(subject_vm=rt,tick=p.activation_tick,execution_backend='cpu',requested_backend='cpu',
      cfg=SimpleNamespace(entities=SimpleNamespace(max_energy=10.0),environment=SimpleNamespace(resource_capacity=np.ones(4,np.float32)*10)),
      entities=SimpleNamespace(alive=np.ones(p.subjects,bool),entity_id=s.owner_entity_id.copy(),primary_subject_id=s.owner_subject_id.copy(),integrity=np.ones(p.subjects,np.float32),fertility=np.ones(p.subjects,np.float32),memory=np.zeros((p.subjects,2),np.float32)),
      knowledge=SimpleNamespace(observation=None),_stage_subject_vm_activation_contribution_trace=lambda _x:None,_subject_vm_activation_contribution_rows=lambda active:np.asarray(active,np.int32)),rows

def _run(rt,f,p,*,seed:int,source:str='neutral-predictor'):
    initial=qe0._initial_request(f,p,source=source); rt.consume_carried_recall_request=lambda **_kw:initial
    old=adapter.build_objective_input_ports; adapter.build_objective_input_ports=lambda **_kw:np.zeros((p.subjects,16),np.float32)
    try:
        sim,rows=_sim(rt,p); before=rt.thought_event_arena.event_valid.copy(); tick=sim.tick
        adapter.subject_vm_action_potentials(sim,rows,np.ones(p.subjects,np.float32)*5,np.zeros((p.subjects,4),np.float32),SimpleNamespace(signals=np.zeros((p.subjects,1),np.float32),subject_vm_signals=None,uncertainty=np.zeros(p.subjects,np.float32)))
    finally: adapter.build_objective_input_ports=old
    trace=dict(rt.last_cognitive_microstep_trace or {})
    final_ids=np.asarray([seed*1_000_000+900_000+i for i in range(p.subjects)],np.uint64)
    rt.commit_objective_events(qe0._objective(rt,tick=p.activation_tick,ids=final_ids))
    ar=rt.thought_event_arena; assert ar is not None and rt.storage is not None
    rows_out=[]
    committed_event_counts=[]
    for i,row in enumerate(rows.tolist()):
        fid=int(final_ids[i]); fs=ar._event_slot(row,fid); assert fs is not None
        internal_slots=np.flatnonzero(
            ar.event_valid[row]
            & (ar.event_tick[row] == np.int64(p.activation_tick))
            & (ar.cognition_ordinal[row] == np.uint8(1))
        )
        if internal_slots.size > 1:
            raise RuntimeError('PRED-IT0 fixture produced multiple ordinal-1 internal events for one row')
        islot=None if internal_slots.size==0 else int(internal_slots[0])
        iid=0 if islot is None else int(np.uint64(ar.event_id[row,islot]))
        ancestry=resolve_causal_action_thought_ancestry(ar,subject_id=int(rt.storage.owner_subject_id[row]),source_action_event_id=fid,max_depth=4)
        rows_out.append({
            'row':row,
            'internal_id':iid,
            'internal_ordinal':(-1 if islot is None else int(ar.cognition_ordinal[row,islot])),
            'internal_parents':([] if islot is None else [int(np.uint64(v)) for v in ar.parent_event_id[row,islot,:int(ar.parent_count[row,islot])].tolist()]),
            'final_id':fid,
            'final_ordinal':int(ar.cognition_ordinal[row,fs]),
            'final_parents':[int(np.uint64(v)) for v in ar.parent_event_id[row,fs,:int(ar.parent_count[row,fs])].tolist()],
            'ancestry_ids':[int(v) for v in ancestry.resolved_event_ids],
            'missing':[int(v) for v in ancestry.missing_parent_event_ids],
        })
        committed_event_counts.append(1 + int(islot is not None))
    latest=ar.select_latest_prior(rows,tick=p.activation_tick+1,accounting=SubjectVMThoughtEventRecallAccounting())
    return {
        'tick_unchanged':tick==p.activation_tick,
        'trace':trace,
        'rows':rows_out,
        'latest_ids':[int(np.uint64(v)) for v in latest.event_ids.tolist()],
        'committed_event_count_per_row':committed_event_counts,
    }

def run_record(*,project:Path,seed:int,target_sha256:str,output_root:Path)->dict[str,Any]:
    del project,output_root; pp=Parameters();pp.validate(); p=qe0.Parameters(); base=qe0._runtime(p); f=qe0._fixture(base,seed,p)
    intact=_run(_enable(base.clone(),persistence=True,active_recall=True),f,p,seed=seed,source='neutral-predictor')
    solver=_run(_enable(base.clone(),persistence=True,active_recall=True),f,p,seed=seed+100,source='general-solver')
    no_persist=_run(_enable(base.clone(),persistence=False,active_recall=True),f,p,seed=seed+200)
    selector_only=_run(_enable(base.clone(),persistence=True,active_recall=False),f,p,seed=seed+300)
    mixed_rt=_enable(base.clone(),persistence=True,active_recall=True); stopped=np.arange(p.subjects,dtype=np.int32)[1::2]; mixed_rt.storage.node_feedback_gate[stopped,0]=0.; mixed_rt.storage.validate_internal(); mixed=_run(mixed_rt,f,p,seed=seed+400)
    r={'schema':RECORD_SCHEMA,'stage':STAGE,'target_sha256':target_sha256,'seed':seed,'parameters':asdict(pp),'match_ids':f['match_ids'].astype(int).tolist(),'target_ids':f['target_ids'].astype(int).tolist(),'intact':intact,'solver':solver,'persistence_cut':no_persist,'selector_only':selector_only,'mixed':mixed}
    r['assessment']=assess_record(r);r['record_sha256']=_canonical_sha256({k:v for k,v in r.items() if k!='record_sha256'});return r

def assess_record(r):
    match=np.asarray(r['match_ids'],np.uint64);target=np.asarray(r['target_ids'],np.uint64);n=len(match)
    a=r['intact'];s=r['solver'];c=r['persistence_cut'];o=r['selector_only'];m=r['mixed']
    def good_chain(arm):
        return all(x['internal_id']!=0 and x['internal_ordinal']==1 and x['internal_parents']==[int(match[i])] and x['final_ordinal']==255 and x['final_parents']==[x['internal_id'],int(target[i])] and not x['missing'] and {x['final_id'],x['internal_id'],int(match[i]),int(target[i])}.issubset(set(x['ancestry_ids'])) for i,x in enumerate(arm['rows']))
    mixed_internal=np.asarray([x['internal_id'] for x in m['rows']],np.uint64);requesting=np.arange(n)[::2];stopped=np.arange(n)[1::2]
    gates={
      'intact_ordered_chain_exact':good_chain(a),
      'solver_ordered_chain_exact':good_chain(s),
      'branch_provenance_does_not_change_structure':all([x['internal_parents'],x['final_parents']]==[y['internal_parents'],y['final_parents']] for x,y in zip(a['rows'],s['rows'])),
      'same_world_tick':bool(a['tick_unchanged'] and s['tick_unchanged']),
      'latest_next_tick_is_final':np.array_equal(np.asarray(a['latest_ids'],np.uint64),np.asarray([x['final_id'] for x in a['rows']],np.uint64)),
      'persistence_cut_has_no_internal_events':all(x['internal_id']==0 for x in c['rows']),
      'selector_only_does_not_fabricate_target_parent':all(x['internal_id']!=0 and x['internal_parents']==[int(match[i])] and x['final_parents']==[x['internal_id']] for i,x in enumerate(o['rows'])),
      'mixed_only_requesting_rows_materialize':bool(np.all(mixed_internal[requesting]!=0) and np.all(mixed_internal[stopped]==0)),
      'mixed_committed_event_counts_exact':all(m['committed_event_count_per_row'][i]==(2 if i in set(requesting.tolist()) else 1) for i in range(n)),
      'internal_learning_writes_zero':int(a['trace'].get('internal_eligibility_write_steps',-1))==0 and int(a['trace'].get('internal_feedback_plasticity_steps',-1))==0,
    }
    ok=all(gates.values());return {'gates':gates,'supported':bool(ok),'status':'SUPPORTED' if ok else 'NOT_SUPPORTED'}

def _sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
SOURCE_IDENTITY_PATHS=(
'src/se/subject_vm/config.py','src/se/subject_vm/thought_event.py','src/se/subject_vm/runtime.py','src/se/runtime/subject_vm_activation.py','src/se/subject_vm/association.py','src/se/subject_vm/thought_event_causal_ancestry.py','src/se/subject_vm/thought_event_causal_ancestry_v2.py','src/se/subject_vm/__init__.py','src/se/experiments/subject_vm_prediction_intermediate_thought_event.py','tests/test_subject_vm_pred_it0_intermediate_thought_event_persistence.py','tests/test_subject_vm_pred_it0_intermediate_thought_event_experiment.py','studies/d1z_subject_vm_prediction_intermediate_thought_event_pit0_v1/run_development.py','studies/d1z_subject_vm_prediction_intermediate_thought_event_pit0_v1/independent_assessment.py','studies/d1z_subject_vm_prediction_intermediate_thought_event_pit0_v1/LOCAL_RUN_COMMANDS.md','docs/results/PRED_IT0_INTERMEDIATE_THOUGHT_EVENT_OWNER_AUDIT.md','docs/迭代/v0.193_PRED_IT0_微步中间ThoughtEvent持久化归因.md')

def target_payload():
    return {'schema':TARGET_SCHEMA,'stage':STAGE,'evidence_class':'DEVELOPMENT','development_seeds':list(DEVELOPMENT_SEEDS),'diagnostic_seed_families_excluded':list(DIAGNOSTIC_SEED_FAMILIES),'parameters':asdict(Parameters()),'stop_conditions':['Stop if persistence requires a second memory, synthetic ObjectiveEvent, semantic attribution owner, planner/Q/value/world-model/topology owner.','Stop if same-tick ordering cannot preserve old v1/v2 checkpoint and legacy latest-recall semantics.','Stop if selector-only history must be fabricated as a causal parent or MR0 stopped rows acquire internal events.','Do not infer learned attribution/credit, learned microstep use/stop or useful cognition from event persistence.'],'support_conditions':['Intact and solver arms form exact E10->I0 and [I0,E9]->final ordered same-tick causal DAGs with no missing retained ancestry.','Next-tick latest selection returns final ordinal 255 event rather than internal high-domain event.','Persistence-cut executes cognition without internal events; selector-only control excludes non-ingressed E9 from final parents.','Mixed-request arm materializes internal events only for continuing rows; internal learning writes remain zero.','Independent raw-only assessor reproduces all frozen gates.'],'protocol':{'fixture':'existing QE0/MS0 three-memory two-hop route','internal_time':'world tick plus cognition ordinal','internal_identity':'bounded deterministic reserved-domain IDs','parent_semantics':'previous internal plus actual causal ingress only','controls':'solver provenance, persistence cut, selector-only causal control, mixed-request row-selective control'},'interpretation':'same-arena intermediate ThoughtEvent representation/ancestry closure only','claim_boundary':'bounded same-arena ordered intermediate ThoughtEvent persistence for already-qualified microsteps; not learned attribution, credit correctness, useful reasoning, value/planning or topology','formal_evidence':False}

def write_target(*,project:Path,output:Path):
    d=target_payload();d['source_identity']=[{'path':x,'sha256':_sha(project/x)} for x in SOURCE_IDENTITY_PATHS];d['canonical_sha256']=_canonical_sha256(d);_write_json(output,d);return {'status':'WRITTEN','target_sha256':d['canonical_sha256'],'source_count':len(SOURCE_IDENTITY_PATHS)}
def verify_target(*,project:Path,target:Path):
    d=json.loads(target.read_text());canon=d['canonical_sha256'];body={k:v for k,v in d.items() if k!='canonical_sha256'}
    if _canonical_sha256(body)!=canon:raise ValueError('PRED-IT0 canonical SHA mismatch')
    for k,v in target_payload().items():
        if d.get(k)!=v:raise ValueError(f'PRED-IT0 frozen target field changed: {k}')
    ids=d['source_identity'];
    if [x['path'] for x in ids]!=list(SOURCE_IDENTITY_PATHS):raise ValueError('PRED-IT0 source identity path set changed')
    for x in ids:
        if _sha(project/x['path'])!=x['sha256']:raise ValueError(f"PRED-IT0 frozen source changed: {x['path']}")
    return {'status':'VERIFIED','target_sha256':canon,'source_count':len(ids)}
def assemble(*,project:Path,target:Path,raw_root:Path,output:Path):
    v=verify_target(project=project,target=target);rs=[]
    for seed in DEVELOPMENT_SEEDS:
        r=json.loads((raw_root/f'seed_{seed}.json').read_text());dig=r.pop('record_sha256')
        if _canonical_sha256(r)!=dig:raise ValueError(f'PRED-IT0 record SHA mismatch {seed}')
        r['record_sha256']=dig
        if r['target_sha256']!=v['target_sha256']:raise ValueError('PRED-IT0 target mismatch')
        rs.append(r)
    rep={'schema':REPORT_SCHEMA,'stage':STAGE,'target_sha256':v['target_sha256'],'source_count':len(rs),'supported_source_count':sum(x['assessment']['supported'] for x in rs),'all_supported':all(x['assessment']['supported'] for x in rs),'statuses':{str(x['seed']):x['assessment']['status'] for x in rs},'record_sha256':{str(x['seed']):x['record_sha256'] for x in rs},'claim_boundary':target_payload()['claim_boundary']};_write_json(output,rep);return rep
