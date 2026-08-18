"""PRED-PFE0: historical prediction-failure evidence on existing trace identity."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib, json
import numpy as np

from ..intents import FailureReason
from ..policy import Action
from ..subject_vm import (
    OP_LINEAR, SUBJECT_VM_ACTIVATION_SCHEMA, SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA, SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA, SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SUBJECT_VM_REGION_NAMES, SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA, SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig, SubjectVMConfig, SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig, SubjectVMPredictionSettlementBatch,
    SubjectVMRegionConfig, SubjectVMRuntime, SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig, SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest, SubjectVMThoughtTokenBatch, SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from ..subject_vm.thought_event import SubjectVMThoughtEventAccounting
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE="PRED-PFE0"; TARGET_SCHEMA="se-subject-vm-pred-pfe0-target-v1"; RECORD_SCHEMA="se-subject-vm-pred-pfe0-record-v1"; REPORT_SCHEMA="se-subject-vm-pred-pfe0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY="709xx"; DEVELOPMENT_SEEDS=(71001,71002,71003,71004)

@dataclass(frozen=True)
class Parameters:
    subjects:int=16; token_width:int=8; query_coordinates:tuple[int,...]=(1,3,5,7); recall_coordinates:tuple[int,...]=(0,2,4,6)
    activation_tick:int=12; matching_event_tick:int=10; distractor_event_tick:int=11; query_similarity_threshold:float=0.8
    def validate(self):
        if (self.subjects,self.token_width)!=(16,8): raise ValueError("PRED-PFE0 fixture changed")
        if self.query_coordinates!=(1,3,5,7) or self.recall_coordinates!=(0,2,4,6): raise ValueError("PRED-PFE0 coordinate fixture changed")
        if self.query_similarity_threshold!=0.8: raise ValueError("PRED-PFE0 threshold changed")

def _regions(): return tuple(SubjectVMRegionConfig(name=n,node_capacity=2,edge_capacity=2,update_period=1) for n in SUBJECT_VM_REGION_NAMES)

def _config(p:Parameters)->SubjectVMConfig:
    cfg=SubjectVMConfig(enabled=True,schema=SUBJECT_VM_STAGE3_SCHEMA,node_state_width=3,regions=_regions(),
      activation=SubjectVMActivationConfig(schema=SUBJECT_VM_ACTIVATION_SCHEMA,input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,activation_clip=64.,output_clip=64.),
      trace=SubjectVMTraceConfig(schema=SUBJECT_VM_TRACE_SCHEMA,event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,token_width=p.token_width,token_clip=64.,capacity_per_subject=8,retention_ticks=32),
      thought_event=SubjectVMThoughtEventConfig(schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,enabled=True,capacity_per_subject=4,max_parent_count=2,retention_ticks=32,
        recall=SubjectVMThoughtEventRecallConfig(schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,enabled=True,content_mode="identity",min_age_ticks=1,max_ingress_paths=4,query_similarity_threshold=p.query_similarity_threshold)),
      prediction=SubjectVMPredictionConfig(schema=SUBJECT_VM_PREDICTION_SCHEMA,enabled=True,max_active_paths=1,prediction_clip=8.,error_clip=8.,learning_rate=.5,learned_delta_clip=8.,write_enabled=False,action_conditioning_enabled=True))
    validate_subject_vm_config(cfg); return cfg

def _runtime(p:Parameters)->SubjectVMRuntime:
    rows=np.arange(p.subjects,dtype=np.int32); rt=SubjectVMRuntime.initialize(_config(p),entity_capacity=p.subjects,active_rows=rows,entity_ids=np.arange(51001,51001+p.subjects,dtype=np.uint64),subject_ids=np.arange(61001,61001+p.subjects,dtype=np.uint64))
    s=rt.storage; assert s is not None
    nodes=np.arange(4,dtype=np.int32); s.node_expressed[rows[:,None],nodes]=True; s.node_operator_id[rows[:,None],nodes]=OP_LINEAR; s.node_activation_period[rows[:,None],nodes]=1; s.node_recall_port[rows[:,None],nodes]=np.asarray(p.recall_coordinates,dtype=np.int16); s.node_recall_gate[rows[:,None],nodes]=1.; s.validate_internal(); return rt

def _raw_batch(rt, *, tick:int, event_ids:np.ndarray, realized:np.ndarray, success:np.ndarray, failure:np.ndarray)->SubjectVMObjectiveEventBatch:
    rows=np.arange(realized.shape[0],dtype=np.int32); st=rt.storage; assert st is not None
    return SubjectVMObjectiveEventBatch(tick=tick,rows=rows,event_ids=event_ids,entity_ids=st.owner_entity_id[rows].copy(),subject_ids=st.owner_subject_id[rows].copy(),action_ids=np.full(rows.size,int(Action.HARVEST),dtype=np.int16),target_subject_ids=np.zeros(rows.size,dtype=np.uint64),success=success,failure_reason=failure,sampled_probability=np.full(rows.size,.25,dtype=np.float32),objective_delta=realized[:,:12].astype(np.float32),resolution_resource_delta=realized[:,12:16].astype(np.float32),resolution_internal_resource_delta=realized[:,16:20].astype(np.float32),resolution_energy_cost=realized[:,20].astype(np.float32))

def _append_fixture(rt:SubjectVMRuntime, seed:int,p:Parameters)->dict[str,Any]:
    rows=np.arange(p.subjects,dtype=np.int32); rng=np.random.default_rng(seed); st=rt.storage; tr=rt.trace_storage; ar=rt.thought_event_arena; assert st is not None and tr is not None and ar is not None
    matching=np.zeros((p.subjects,p.token_width),np.float32); matching[:,list(p.query_coordinates)]=rng.choice([-1.,1.],size=(p.subjects,4))*np.asarray([.6,.8,1.,1.2]); matching[:,list(p.recall_coordinates)]=rng.choice([-1.,1.],size=(p.subjects,4))*np.asarray([.25,.5,.75,1.])
    distractor=matching.copy(); distractor[:,list(p.query_coordinates)]*=-1
    match_ids=np.asarray([seed*10000+i*2+1 for i in range(p.subjects)],dtype=np.uint64); dist_ids=match_ids+1
    pred=rng.uniform(-1.5,1.5,size=(p.subjects,21)).astype(np.float32); err=np.zeros_like(pred)
    for i in range(p.subjects): err[i,i%21]=np.float32(.5 if i%2==0 else -.5); err[i,(i+7)%21]=np.float32(.25 if i%3 else -.25)
    realized=(pred+err).astype(np.float32)
    failure=np.asarray([0 if i%4==0 else (i%3)+1 for i in range(p.subjects)],dtype=np.uint8); success=failure==0
    dist_pred=(-pred).astype(np.float32); dist_err=(-err*2).astype(np.float32); dist_realized=(dist_pred+dist_err).astype(np.float32); dist_failure=np.asarray([int(FailureReason.DISABLED_BY_INTERVENTION)]*p.subjects,dtype=np.uint8); dist_success=np.zeros(p.subjects,dtype=bool)
    for tick,ids,tokens,pp,ee,rr,ss,ff,serial_base in ((p.matching_event_tick,match_ids,matching,pred,err,realized,success,failure,1000),(p.distractor_event_tick,dist_ids,distractor,dist_pred,dist_err,dist_realized,dist_success,dist_failure,2000)):
        batch=_raw_batch(rt,tick=tick,event_ids=ids,realized=rr,success=ss,failure=ff); tok=SubjectVMThoughtTokenBatch(tick=tick,rows=rows,emitted=np.ones(p.subjects,bool),tokens=tokens,action_potentials=np.zeros((p.subjects,len(Action)),np.float32))
        tr.append(batch,tok,owner_entity_ids=st.owner_entity_id,owner_subject_ids=st.owner_subject_id,accounting=rt.trace_accounting)
        tr.record_prediction_settlement(SubjectVMPredictionSettlementBatch(tick=tick,rows=rows,settled=np.ones(p.subjects,bool),commitment_serial=np.arange(serial_base,serial_base+p.subjects,dtype=np.uint64),commitment_action_ids=np.full(p.subjects,int(Action.HARVEST),dtype=np.int16),event_ids=ids,prediction_values=pp,realized_values=rr,error_values=ee,write_applied=np.zeros(p.subjects,bool),updated_node_count=np.zeros(p.subjects,np.uint16),updated_edge_count=np.zeros(p.subjects,np.uint16)))
        ar.append(SubjectVMThoughtEventAppendBatch(tick=tick,rows=rows,event_ids=ids,entity_ids=st.owner_entity_id[rows].copy(),subject_ids=st.owner_subject_id[rows].copy(),emitted=np.ones(p.subjects,bool),tokens=tokens,parent_count=np.zeros(p.subjects,np.uint8),parent_event_ids=np.zeros((p.subjects,ar.max_parent_count),np.uint64),parent_weights=np.zeros((p.subjects,ar.max_parent_count),np.float32),address_keys=np.zeros((p.subjects,ar.address_width),np.float32)),owner_entity_ids=st.owner_entity_id,owner_subject_ids=st.owner_subject_id,accounting=SubjectVMThoughtEventAccounting())
    q=np.zeros_like(matching); q[:,list(p.query_coordinates)]=matching[:,list(p.query_coordinates)]; mask=np.zeros_like(matching,bool); mask[:,list(p.query_coordinates)]=True
    return dict(rows=rows,matching=matching,match_ids=match_ids,distractor_ids=dist_ids,query=q,mask=mask,expected_prediction=pred,expected_realized=realized,expected_error=err,expected_success=success,expected_failure=failure)

def _arm(base, *, source:str, cut:bool, fixture:dict[str,Any],p:Parameters)->dict[str,Any]:
    rt=base.clone(); tr=rt.trace_storage; assert tr is not None
    if cut:
        assert tr.prediction_evidence_valid is not None; tr.prediction_evidence_valid[:]=False
        assert tr.prediction_commitment_serial is not None; tr.prediction_commitment_serial[:]=0
        assert tr.prediction_commitment_action_id is not None; tr.prediction_commitment_action_id[:]=-1
        assert tr.prediction_values is not None; tr.prediction_values[:]=0
        assert tr.prediction_error_values is not None; tr.prediction_error_values[:]=0
    req=SubjectVMThoughtEventRecallRequest(query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,request_source=source,requested=np.ones(p.subjects,bool),query_tokens=fixture['query'],query_coordinate_mask=fixture['mask'])
    rt.activate(rows=fixture['rows'],input_values=np.zeros((p.subjects,16),np.float32),tick=p.activation_tick,output_width=len(Action),thought_event_recall_request=req)
    sel=rt.last_thought_event_recall_selection; assert sel is not None; ev=rt.read_recalled_prediction_evidence()
    nz=np.count_nonzero(np.abs(ev.error_values)>1e-7,axis=0).astype(int).tolist(); hist={str(k):int(np.count_nonzero(ev.failure_reason==k)) for k in range(5)}
    return dict(request_source=source,event_ids=sel.event_ids.astype(int).tolist(),event_ticks=sel.event_ticks.astype(int).tolist(),similarities=np.asarray(sel.similarities,np.float32).astype(float).tolist(),available=ev.available.astype(bool).tolist(),commitment_serial=ev.commitment_serial.astype(int).tolist(),commitment_action_ids=ev.commitment_action_ids.astype(int).tolist(),prediction_values=ev.prediction_values.astype(float).tolist(),realized_values=ev.realized_values.astype(float).tolist(),error_values=ev.error_values.astype(float).tolist(),success=ev.success.astype(bool).tolist(),failure_reason=ev.failure_reason.astype(int).tolist(),error_nonzero_coordinate_counts=nz,failure_reason_histogram=hist)

def assess_record(r:dict[str,Any])->dict[str,Any]:
    exp=np.asarray(r['expected_event_ids'],np.uint64); ep=np.asarray(r['expected_prediction'],float); er=np.asarray(r['expected_realized'],float); ee=np.asarray(r['expected_error'],float); es=np.asarray(r['expected_success'],bool); ef=np.asarray(r['expected_failure_reason'],np.uint8)
    a=r['predictor']; b=r['solver']; c=r['evidence_cut'];
    def arr(x,k,d=float): return np.asarray(x[k],dtype=d)
    expected_nz=np.count_nonzero(np.abs(ee)>1e-7,axis=0); expected_hist={str(k):int(np.count_nonzero(ef==k)) for k in range(5)}
    gates={
      'predictor_selects_expected_event':np.array_equal(arr(a,'event_ids',np.uint64),exp),
      'solver_selects_expected_event':np.array_equal(arr(b,'event_ids',np.uint64),exp),
      'branch_selection_exact':np.array_equal(arr(a,'event_ids',np.uint64),arr(b,'event_ids',np.uint64)) and np.array_equal(arr(a,'similarities'),arr(b,'similarities')),
      'branch_evidence_exact':all(np.array_equal(arr(a,k),arr(b,k)) for k in ('prediction_values','realized_values','error_values','failure_reason')),
      'historical_prediction_exact':np.allclose(arr(a,'prediction_values'),ep,rtol=0,atol=1e-7),
      'historical_realized_exact':np.allclose(arr(a,'realized_values'),er,rtol=0,atol=1e-7),
      'historical_error_exact':np.allclose(arr(a,'error_values'),ee,rtol=0,atol=1e-7),
      'historical_physical_outcome_exact':np.array_equal(arr(a,'success',bool),es) and np.array_equal(arr(a,'failure_reason',np.uint8),ef),
      'failure_distribution_exact':a['error_nonzero_coordinate_counts']==expected_nz.astype(int).tolist() and a['failure_reason_histogram']==expected_hist,
      'evidence_cut_selection_exact':np.array_equal(arr(c,'event_ids',np.uint64),exp),
      'evidence_cut_prediction_unavailable':not any(c['available']) and np.allclose(arr(c,'prediction_values'),0) and np.allclose(arr(c,'error_values'),0),
      'evidence_cut_physical_trace_preserved':np.allclose(arr(c,'realized_values'),er,rtol=0,atol=1e-7) and np.array_equal(arr(c,'failure_reason',np.uint8),ef),
    }
    ok=bool(all(gates.values())); return {'gates':gates,'supported':ok,'status':'SUPPORTED' if ok else 'NOT_SUPPORTED'}

def run_record(*,project:Path,seed:int,target_sha256:str,output_root:Path)->dict[str,Any]:
    del project,output_root; p=Parameters(); p.validate(); base=_runtime(p); f=_append_fixture(base,seed,p)
    rec={'schema':RECORD_SCHEMA,'stage':STAGE,'target_sha256':target_sha256,'seed':int(seed),'parameters':{**asdict(p),'query_coordinates':list(p.query_coordinates),'recall_coordinates':list(p.recall_coordinates)},'expected_event_ids':f['match_ids'].astype(int).tolist(),'expected_prediction':f['expected_prediction'].astype(float).tolist(),'expected_realized':f['expected_realized'].astype(float).tolist(),'expected_error':f['expected_error'].astype(float).tolist(),'expected_success':f['expected_success'].astype(bool).tolist(),'expected_failure_reason':f['expected_failure'].astype(int).tolist(),'predictor':_arm(base,source='neutral-predictor',cut=False,fixture=f,p=p),'solver':_arm(base,source='general-solver',cut=False,fixture=f,p=p),'evidence_cut':_arm(base,source='general-solver-evidence-cut',cut=True,fixture=f,p=p)}
    rec['assessment']=assess_record(rec); rec['record_sha256']=_canonical_sha256({k:v for k,v in rec.items() if k!='record_sha256'}); return rec

def _sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
SOURCE_IDENTITY_PATHS=(
 'src/se/subject_vm/trace.py','src/se/subject_vm/runtime.py','src/se/subject_vm/__init__.py','src/se/experiments/subject_vm_prediction_failure_evidence.py','tests/test_subject_vm_pred_pfe0_prediction_evidence.py','tests/test_subject_vm_pred_pfe0_prediction_failure_evidence_experiment.py','studies/d1z_subject_vm_prediction_failure_evidence_ppfe0_v1/run_development.py','studies/d1z_subject_vm_prediction_failure_evidence_ppfe0_v1/independent_assessment.py','studies/d1z_subject_vm_prediction_failure_evidence_ppfe0_v1/LOCAL_RUN_COMMANDS.md','docs/results/PRED_PFE0_HISTORICAL_PREDICTION_EVIDENCE_OWNER_AUDIT.md','docs/迭代/v0.193_深度预测共享召回与latent思维状态对齐.md','docs/迭代/v0.193_PRED_PFE0_历史预测失败证据回挂.md')

def target_payload()->dict[str,Any]:
 p=Parameters(); p.validate(); return {'schema':TARGET_SCHEMA,'stage':STAGE,'evidence_class':'DEVELOPMENT','development_seeds':list(DEVELOPMENT_SEEDS),'diagnostic_seed_family_excluded':DIAGNOSTIC_SEED_FAMILY,'parameters':{**asdict(p),'query_coordinates':list(p.query_coordinates),'recall_coordinates':list(p.recall_coordinates)},'stop_conditions':['Stop if qualification requires a prediction-specific memory owner, semantic failure ontology, Goal/Q/value/planner/rollout or branch-specific recall selector.','Stop if prediction evidence cannot be joined by the already-selected Shared ThoughtEvent event identity or if branch request_source changes selected evidence.','Stop if evidence-cut changes Shared Recall selection or existing physical trace facts; the cut may remove only prediction settlement sidecar history.','Do not infer learned query generation, recursive deep reasoning, long-horizon prediction or utility from historical error/failure evidence availability.'],'support_conditions':['All 16 rows per fresh seed select the frozen older matching historical event for predictor and solver with branch-exact selection.','For the selected event, historical exact prediction, reconstructed realized Objective-Fact, clipped prediction error, physical success/failure reason and aggregate failure distributions match the frozen fixture.','Predictor and solver with identical query/arena retrieve byte-equivalent prediction-failure evidence despite different request_source provenance.','Evidence-cut preserves the same selected event and existing realized/failure trace facts while prediction/error sidecar is unavailable/zero; independent raw-only assessor reproduces all gates.'],'protocol':{'selection':'reuse PRED-LRQ0 partial latent-token Shared Recall; one older matching event and one newer query-opposed distractor','event_join':'ThoughtEvent and trace share the same existing event_id; no prediction-memory owner','sidecar':'trace stores settlement commitment identity + exact predicted 21D + clipped error 21D only; realized facts reconstruct from existing trace raw physical fields; success/failure_reason already exist','controls':'predictor vs solver request_source provenance; evidence-cut removes only prediction settlement sidecar after identical fixture preparation'},'claim_boundary':'bounded historical prediction-failure evidence join on an already-selected Shared ThoughtEvent/trace event identity; not automatic query generation, recursive solver, value or long-horizon qualification','formal_evidence':False}

def write_target(*,project:Path,output:Path):
 d=target_payload(); d['source_identity']=[{'path':p,'sha256':_sha(project/p)} for p in SOURCE_IDENTITY_PATHS]; d['canonical_sha256']=_canonical_sha256(d); _write_json(output,d); return {'status':'WRITTEN','target_sha256':d['canonical_sha256'],'source_count':len(SOURCE_IDENTITY_PATHS)}
def verify_target(*,project:Path,target:Path):
 d=json.loads(target.read_text()); canon=d.get('canonical_sha256',''); body={k:v for k,v in d.items() if k!='canonical_sha256'}
 if _canonical_sha256(body)!=canon: raise ValueError('PRED-PFE0 canonical SHA mismatch')
 for k,v in target_payload().items():
  if d.get(k)!=v: raise ValueError(f'PRED-PFE0 frozen target field changed: {k}')
 ids=d.get('source_identity',[])
 if [x.get('path') for x in ids]!=list(SOURCE_IDENTITY_PATHS): raise ValueError('PRED-PFE0 source identity path set changed')
 for x in ids:
  if _sha(project/x['path'])!=x['sha256']: raise ValueError(f"PRED-PFE0 frozen source changed: {x['path']}")
 return {'status':'VERIFIED','target_sha256':canon,'source_count':len(ids)}
def assemble(*,project:Path,target:Path,raw_root:Path,output:Path):
 v=verify_target(project=project,target=target); recs=[]
 for seed in DEVELOPMENT_SEEDS:
  r=json.loads((raw_root/f'seed_{seed}.json').read_text()); dig=r.pop('record_sha256');
  if _canonical_sha256(r)!=dig: raise ValueError(f'PRED-PFE0 record SHA mismatch {seed}')
  r['record_sha256']=dig
  if r['target_sha256']!=v['target_sha256']: raise ValueError('PRED-PFE0 target mismatch')
  recs.append(r)
 rep={'schema':REPORT_SCHEMA,'stage':STAGE,'target_sha256':v['target_sha256'],'source_count':len(recs),'supported_source_count':sum(bool(r['assessment']['supported']) for r in recs),'all_supported':all(bool(r['assessment']['supported']) for r in recs),'statuses':{str(r['seed']):r['assessment']['status'] for r in recs},'record_sha256':{str(r['seed']):r['record_sha256'] for r in recs},'claim_boundary':target_payload()['claim_boundary']}; _write_json(output,rep); return rep
