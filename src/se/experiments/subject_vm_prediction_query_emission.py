"""PRED-QE0: graph-produced latent token emits a later Shared Recall request."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import hashlib, json

import numpy as np

from ..policy import Action
from ..subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMPredictionSettlementBatch,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMThoughtTokenBatch,
    SubjectVMTraceConfig,
    subject_vm_recalled_prediction_error_feedback_start,
    validate_subject_vm_config,
)
from ..subject_vm.thought_event import SubjectVMThoughtEventAccounting, SubjectVMThoughtEventRecallAccounting
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-QE0"
TARGET_SCHEMA = "se-subject-vm-pred-qe0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-qe0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-qe0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "713xx"
DEVELOPMENT_SEEDS = (71401, 71402, 71403, 71404)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    token_width: int = 8
    initial_query_coordinates: tuple[int, ...] = (0, 2, 4, 6)
    emitted_query_coordinates: tuple[int, ...] = (1, 3, 5)
    request_control_coordinate: int = 7
    target_event_tick: int = 9
    matching_event_tick: int = 10
    distractor_event_tick: int = 11
    activation_tick: int = 12
    query_similarity_threshold: float = 0.8
    request_threshold: float = 0.5
    historical_error_value: float = 0.75
    query_edge_gates: tuple[float, ...] = (1.0, 2.0, 3.0)

    def validate(self) -> None:
        if (self.subjects, self.token_width) != (16, 8):
            raise ValueError("PRED-QE0 fixture changed")
        if self.initial_query_coordinates != (0, 2, 4, 6):
            raise ValueError("PRED-QE0 initial query coordinates changed")
        if self.emitted_query_coordinates != (1, 3, 5) or self.request_control_coordinate != 7:
            raise ValueError("PRED-QE0 emitted query geometry changed")
        if self.query_similarity_threshold != 0.8 or self.request_threshold != 0.5:
            raise ValueError("PRED-QE0 thresholds changed")
        if self.historical_error_value != 0.75 or self.query_edge_gates != (1.0, 2.0, 3.0):
            raise ValueError("PRED-QE0 graph transform changed")


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(SubjectVMRegionConfig(name=n, node_capacity=2, edge_capacity=2, update_period=1) for n in SUBJECT_VM_REGION_NAMES)


def _config(p: Parameters, *, emission_enabled: bool = True) -> SubjectVMConfig:
    emission = (
        SubjectVMRecallRequestEmissionConfig(
            schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
            enabled=True,
            request_token_port=p.request_control_coordinate,
            request_threshold=p.request_threshold,
            query_token_ports=p.emitted_query_coordinates,
        )
        if emission_enabled else SubjectVMRecallRequestEmissionConfig()
    )
    cfg = SubjectVMConfig(
        enabled=True, schema=SUBJECT_VM_STAGE3_SCHEMA, node_state_width=2, regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=16.0, output_clip=16.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA, event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=p.token_width, token_clip=16.0, capacity_per_subject=8, retention_ticks=32,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA, enabled=True, capacity_per_subject=4,
            max_parent_count=2, retention_ticks=32,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                enabled=True, content_mode="identity", min_age_ticks=1, max_ingress_paths=4,
                query_similarity_threshold=p.query_similarity_threshold,
                request_emission=emission,
            ),
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA, enabled=True, fact_clip=8.0,
            max_ingress_paths=8,
            recalled_prediction_error_schema=SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
            recalled_prediction_error_clip=8.0,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA, enabled=True, max_active_paths=1,
            prediction_clip=8.0, error_clip=8.0, learning_rate=0.5,
            learned_delta_clip=8.0, write_enabled=False, action_conditioning_enabled=True,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(p: Parameters) -> SubjectVMRuntime:
    rows = np.arange(p.subjects, dtype=np.int32)
    rt = SubjectVMRuntime.initialize(
        _config(p), entity_capacity=p.subjects, active_rows=rows,
        entity_ids=np.arange(91001, 91001 + p.subjects, dtype=np.uint64),
        subject_ids=np.arange(92001, 92001 + p.subjects, dtype=np.uint64),
    )
    s = rt.storage; assert s is not None
    # Node 0 consumes the recalled historical error. It also supplies the positive
    # request-control coordinate. Nodes 1..3 are later-phase zero-delay transforms
    # that supply disjoint latent query coordinates.
    s.node_expressed[rows[:, None], np.arange(4, dtype=np.int32)] = True
    s.node_operator_id[rows[:, None], np.arange(4, dtype=np.int32)] = OP_LINEAR
    s.node_activation_period[rows[:, None], np.arange(4, dtype=np.int32)] = 1
    s.node_activation_phase[rows, 0] = 0
    s.node_activation_phase[rows[:, None], np.asarray([1,2,3], dtype=np.int32)] = 1
    start = subject_vm_recalled_prediction_error_feedback_start(rt.cfg.feedback_ingress)
    s.node_feedback_port[rows, 0] = np.int16(start)
    s.node_feedback_gate[rows, 0] = 1.0
    s.node_trace_port[rows, 0] = np.int16(p.request_control_coordinate)
    s.node_trace_gate[rows, 0] = 1.0
    for i, (node, port, gate) in enumerate(zip((1,2,3), p.emitted_query_coordinates, p.query_edge_gates)):
        s.node_trace_port[rows, node] = np.int16(port)
        s.node_trace_gate[rows, node] = 1.0
        s.edge_expressed[rows, i] = True
        s.edge_source[rows, i] = 0
        s.edge_target[rows, i] = node
        s.edge_forward_gate[rows, i] = np.float32(gate)
        s.edge_delay[rows, i] = 0
        s.edge_bandwidth[rows, i] = 8.0
        s.edge_phase_mask[rows, i] = 1
    s.validate_internal()
    return rt


def _objective(rt: SubjectVMRuntime, *, tick: int, ids: np.ndarray) -> SubjectVMObjectiveEventBatch:
    rows = np.arange(ids.size, dtype=np.int32); s=rt.storage; assert s is not None
    return SubjectVMObjectiveEventBatch(
        tick=tick, rows=rows, event_ids=ids,
        entity_ids=s.owner_entity_id[rows].copy(), subject_ids=s.owner_subject_id[rows].copy(),
        action_ids=np.full(rows.size, int(Action.HARVEST), dtype=np.int16),
        target_subject_ids=np.zeros(rows.size, dtype=np.uint64), success=np.zeros(rows.size, dtype=bool),
        failure_reason=np.ones(rows.size, dtype=np.uint8), sampled_probability=np.full(rows.size, .25, dtype=np.float32),
        objective_delta=np.zeros((rows.size,12),np.float32), resolution_resource_delta=np.zeros((rows.size,4),np.float32),
        resolution_internal_resource_delta=np.zeros((rows.size,4),np.float32), resolution_energy_cost=np.zeros(rows.size,np.float32),
    )


def _append_trace_event(rt: SubjectVMRuntime, *, tick:int, ids:np.ndarray, tokens:np.ndarray, error0:float) -> None:
    rows=np.arange(ids.size,dtype=np.int32); s=rt.storage; tr=rt.trace_storage; ar=rt.thought_event_arena
    assert s is not None and tr is not None and ar is not None
    tok=SubjectVMThoughtTokenBatch(tick=tick,rows=rows,emitted=np.ones(rows.size,bool),tokens=tokens,action_potentials=np.zeros((rows.size,len(Action)),np.float32))
    batch=_objective(rt,tick=tick,ids=ids)
    tr.append(batch,tok,owner_entity_ids=s.owner_entity_id,owner_subject_ids=s.owner_subject_id,accounting=rt.trace_accounting)
    pred=np.zeros((rows.size,21),np.float32); err=np.zeros_like(pred); err[:,0]=np.float32(error0)
    tr.record_prediction_settlement(SubjectVMPredictionSettlementBatch(
        tick=tick,rows=rows,settled=np.ones(rows.size,bool),commitment_serial=ids+100,
        commitment_action_ids=np.full(rows.size,int(Action.HARVEST),np.int16),event_ids=ids,
        prediction_values=pred,realized_values=pred+err,error_values=err,write_applied=np.zeros(rows.size,bool),
        updated_node_count=np.zeros(rows.size,np.uint16),updated_edge_count=np.zeros(rows.size,np.uint16)))
    ar.append(SubjectVMThoughtEventAppendBatch(
        tick=tick,rows=rows,event_ids=ids,entity_ids=s.owner_entity_id[rows].copy(),subject_ids=s.owner_subject_id[rows].copy(),
        emitted=np.ones(rows.size,bool),tokens=tokens,parent_count=np.zeros(rows.size,np.uint8),
        parent_event_ids=np.zeros((rows.size,ar.max_parent_count),np.uint64),parent_weights=np.zeros((rows.size,ar.max_parent_count),np.float32),
        address_keys=np.zeros((rows.size,ar.address_width),np.float32)),owner_entity_ids=s.owner_entity_id,owner_subject_ids=s.owner_subject_id,accounting=SubjectVMThoughtEventAccounting())


def _append_arena_only(rt:SubjectVMRuntime, *, tick:int, ids:np.ndarray, tokens:np.ndarray)->None:
    rows=np.arange(ids.size,dtype=np.int32); s=rt.storage; ar=rt.thought_event_arena; assert s is not None and ar is not None
    ar.append(SubjectVMThoughtEventAppendBatch(
        tick=tick,rows=rows,event_ids=ids,entity_ids=s.owner_entity_id[rows].copy(),subject_ids=s.owner_subject_id[rows].copy(),
        emitted=np.ones(rows.size,bool),tokens=tokens,parent_count=np.zeros(rows.size,np.uint8),
        parent_event_ids=np.zeros((rows.size,ar.max_parent_count),np.uint64),parent_weights=np.zeros((rows.size,ar.max_parent_count),np.float32),
        address_keys=np.zeros((rows.size,ar.address_width),np.float32)),owner_entity_ids=s.owner_entity_id,owner_subject_ids=s.owner_subject_id,accounting=SubjectVMThoughtEventAccounting())


def _fixture(rt:SubjectVMRuntime, seed:int,p:Parameters)->dict[str,Any]:
    rows=np.arange(p.subjects,dtype=np.int32); rng=np.random.default_rng(seed)
    target=np.zeros((p.subjects,p.token_width),np.float32)
    target[:,list(p.emitted_query_coordinates)] = np.asarray(p.query_edge_gates,np.float32) * np.float32(p.historical_error_value)
    matching=np.zeros_like(target); matching[:,list(p.initial_query_coordinates)] = rng.choice([-1.,1.],size=(p.subjects,4))*np.asarray([.5,.75,1.,1.25],np.float32)
    matching[:,list(p.emitted_query_coordinates)] = np.asarray([-.5,.1,-.2],np.float32)
    distractor=matching.copy(); distractor[:,list(p.initial_query_coordinates)] *= -1
    distractor[:,list(p.emitted_query_coordinates)] = np.asarray([.2,-.4,.1],np.float32)
    target_ids=np.asarray([seed*10000+i*3+1 for i in range(p.subjects)],np.uint64)
    match_ids=target_ids+1; dist_ids=target_ids+2
    _append_arena_only(rt,tick=p.target_event_tick,ids=target_ids,tokens=target)
    _append_trace_event(rt,tick=p.matching_event_tick,ids=match_ids,tokens=matching,error0=p.historical_error_value)
    _append_trace_event(rt,tick=p.distractor_event_tick,ids=dist_ids,tokens=distractor,error0=-2.0)
    q=np.zeros_like(target); q[:,list(p.initial_query_coordinates)] = matching[:,list(p.initial_query_coordinates)]
    mask=np.zeros_like(target,bool); mask[:,list(p.initial_query_coordinates)] = True
    return dict(rows=rows,target_ids=target_ids,match_ids=match_ids,dist_ids=dist_ids,target=target,matching=matching,query=q,mask=mask)


def _initial_request(f:dict[str,Any],p:Parameters,*,source:str,requested:bool=True)->SubjectVMThoughtEventRecallRequest:
    return SubjectVMThoughtEventRecallRequest(query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,request_source=source,requested=np.full(p.subjects,requested,bool),query_tokens=f['query'],query_coordinate_mask=f['mask'])


def _arm(base:SubjectVMRuntime, *, source:str, evidence_cut:bool, emission_cut:bool, request_cut:bool, f:dict[str,Any],p:Parameters)->dict[str,Any]:
    rt=base.clone(); tr=rt.trace_storage; assert tr is not None
    if evidence_cut:
        assert tr.prediction_evidence_valid is not None; tr.prediction_evidence_valid[:]=False
    if emission_cut:
        rt.cfg=replace(rt.cfg,thought_event=replace(rt.cfg.thought_event,recall=replace(rt.cfg.thought_event.recall,request_emission=SubjectVMRecallRequestEmissionConfig())))
        assert rt.storage is not None; rt.storage.cfg=rt.cfg
    result=rt.activate(rows=f['rows'],input_values=np.zeros((p.subjects,16),np.float32),tick=p.activation_tick,output_width=len(Action),thought_event_recall_request=_initial_request(f,p,source=source,requested=not request_cut))
    sel=rt.last_thought_event_recall_selection; assert sel is not None
    emitted=result.emitted_recall_request
    observer_ids=np.zeros(p.subjects,np.uint64); observer_sim=np.zeros(p.subjects,np.float32)
    if emitted is not None:
        obs=rt.thought_event_arena.select_latent_token_query_prior(f['rows'],tick=p.activation_tick,request=emitted,accounting=SubjectVMThoughtEventRecallAccounting())  # type: ignore[union-attr]
        observer_ids=obs.event_ids.copy(); observer_sim=np.asarray(obs.similarities,np.float32)
    tokens=np.zeros((p.subjects,p.token_width),np.float32) if result.thought_tokens is None else result.thought_tokens.tokens.copy()
    return {
      'request_source':source,'initial_event_ids':sel.event_ids.astype(int).tolist(),'initial_similarities':np.asarray(sel.similarities,np.float32).astype(float).tolist(),
      'runtime_selected_events':int(rt.thought_event_recall_accounting.selected_events),
      'graph_tokens':tokens.astype(float).tolist(),'emitted_present':emitted is not None,
      'emitted_requested':([] if emitted is None else emitted.requested.astype(bool).tolist()),
      'emitted_query_tokens':([] if emitted is None else emitted.query_tokens.astype(float).tolist()),
      'emitted_query_mask':([] if emitted is None else emitted.query_coordinate_mask.astype(bool).tolist()),
      'observer_next_event_ids':observer_ids.astype(int).tolist(),'observer_next_similarities':observer_sim.astype(float).tolist(),
    }


def assess_record(r:dict[str,Any])->dict[str,Any]:
    p=r['parameters']; n=int(p['subjects']); match=np.asarray(r['expected_matching_event_ids'],np.uint64); target=np.asarray(r['expected_target_event_ids'],np.uint64)
    expected_token=np.asarray(r['expected_graph_token'],float); a=r['intact']; s=r['solver']; e=r['evidence_cut']; c=r['emission_cut']; q=r['request_cut']
    def arr(x,k,d=float): return np.asarray(x[k],dtype=d)
    gates={
      'intact_initial_selects_matching':np.array_equal(arr(a,'initial_event_ids',np.uint64),match),
      'solver_initial_selects_matching':np.array_equal(arr(s,'initial_event_ids',np.uint64),match),
      'branch_initial_selection_exact':np.array_equal(arr(a,'initial_event_ids',np.uint64),arr(s,'initial_event_ids',np.uint64)) and np.array_equal(arr(a,'initial_similarities'),arr(s,'initial_similarities')),
      'one_activation_graph_token_exact':np.allclose(arr(a,'graph_tokens'),expected_token,rtol=0,atol=1e-7),
      'emitted_request_present_all_rows':bool(a['emitted_present']) and all(a['emitted_requested']),
      'emitted_query_exact':np.allclose(arr(a,'emitted_query_tokens'),expected_token,rtol=0,atol=1e-7),
      'branch_emitted_request_exact':a['emitted_requested']==s['emitted_requested'] and a['emitted_query_mask']==s['emitted_query_mask'] and np.allclose(arr(a,'emitted_query_tokens'),arr(s,'emitted_query_tokens'),rtol=0,atol=0),
      'emission_does_not_consume_request':int(a['runtime_selected_events'])==n,
      'observer_next_request_selects_target':np.array_equal(arr(a,'observer_next_event_ids',np.uint64),target),
      'evidence_cut_preserves_initial_selection':np.array_equal(arr(e,'initial_event_ids',np.uint64),match),
      'evidence_cut_suppresses_request':bool(e['emitted_present']) and not any(e['emitted_requested']) and np.allclose(arr(e,'graph_tokens'),0),
      'emission_cut_preserves_graph_but_no_request':np.allclose(arr(c,'graph_tokens'),expected_token,rtol=0,atol=1e-7) and not bool(c['emitted_present']),
      'request_cut_zero_initial_and_emission':np.all(arr(q,'initial_event_ids',np.uint64)==0) and (not any(q['emitted_requested']) if q['emitted_present'] else True),
      'control_query_coordinates_disjoint':int(p['request_control_coordinate']) not in set(p['emitted_query_coordinates']),
    }
    ok=bool(all(gates.values())); return {'gates':gates,'supported':ok,'status':'SUPPORTED' if ok else 'NOT_SUPPORTED'}


def run_record(*,project:Path,seed:int,target_sha256:str,output_root:Path)->dict[str,Any]:
    del project,output_root; p=Parameters(); p.validate(); base=_runtime(p); f=_fixture(base,seed,p)
    expected=np.zeros((p.subjects,p.token_width),np.float32); expected[:,p.request_control_coordinate]=p.historical_error_value
    expected[:,list(p.emitted_query_coordinates)] = np.float32(p.historical_error_value)*np.asarray(p.query_edge_gates,np.float32)
    rec={'schema':RECORD_SCHEMA,'stage':STAGE,'target_sha256':target_sha256,'seed':int(seed),'parameters':{**asdict(p),'initial_query_coordinates':list(p.initial_query_coordinates),'emitted_query_coordinates':list(p.emitted_query_coordinates),'query_edge_gates':list(p.query_edge_gates)},'expected_target_event_ids':f['target_ids'].astype(int).tolist(),'expected_matching_event_ids':f['match_ids'].astype(int).tolist(),'expected_graph_token':expected.astype(float).tolist(),'intact':_arm(base,source='neutral-predictor',evidence_cut=False,emission_cut=False,request_cut=False,f=f,p=p),'solver':_arm(base,source='general-solver',evidence_cut=False,emission_cut=False,request_cut=False,f=f,p=p),'evidence_cut':_arm(base,source='general-solver-evidence-cut',evidence_cut=True,emission_cut=False,request_cut=False,f=f,p=p),'emission_cut':_arm(base,source='general-solver-emission-cut',evidence_cut=False,emission_cut=True,request_cut=False,f=f,p=p),'request_cut':_arm(base,source='general-solver-request-cut',evidence_cut=False,emission_cut=False,request_cut=True,f=f,p=p)}
    rec['assessment']=assess_record(rec); rec['record_sha256']=_canonical_sha256({k:v for k,v in rec.items() if k!='record_sha256'}); return rec


def _sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
SOURCE_IDENTITY_PATHS=(
 'src/se/subject_vm/config.py','src/se/subject_vm/recall_request.py','src/se/subject_vm/activation.py','src/se/subject_vm/runtime.py','src/se/subject_vm/thought_event.py','src/se/subject_vm/association.py','src/se/subject_vm/__init__.py','src/se/experiments/subject_vm_prediction_query_emission.py','tests/test_subject_vm_pred_qe0_graph_token_query_emission.py','tests/test_subject_vm_pred_qe0_graph_token_query_emission_experiment.py','studies/d1z_subject_vm_prediction_query_emission_pqe0_v1/run_development.py','studies/d1z_subject_vm_prediction_query_emission_pqe0_v1/independent_assessment.py','studies/d1z_subject_vm_prediction_query_emission_pqe0_v1/LOCAL_RUN_COMMANDS.md','docs/results/PRED_QE0_GRAPH_TOKEN_RECALL_REQUEST_OWNER_AUDIT.md','docs/迭代/v0.193_PRED_QE0_graph_token召回查询发射.md')


def target_payload()->dict[str,Any]:
    p=Parameters(); p.validate(); return {'schema':TARGET_SCHEMA,'stage':STAGE,'evidence_class':'DEVELOPMENT','development_seeds':list(DEVELOPMENT_SEEDS),'diagnostic_seed_family_excluded':DIAGNOSTIC_SEED_FAMILY,'parameters':{**asdict(p),'initial_query_coordinates':list(p.initial_query_coordinates),'emitted_query_coordinates':list(p.emitted_query_coordinates),'query_edge_gates':list(p.query_edge_gates)},'stop_conditions':['Stop if request emission requires branch-local memory/query network, semantic goal/failure ontology, Q/value/planner/rollout, topology or cognitive microsteps.','Stop if emission itself performs memory selection or a second graph activation.','Stop if request_source provenance, masked coordinates or request-control coordinate changes Shared Recall query semantics.','Stop if default-off emission changes legacy CTX0/RBW0/LRQ0/Stage-3B-2 behavior or config/checkpoint compatibility.','Do not infer autonomous query learning, recursive reasoning, long-horizon planning/value or whole-policy optimization.'],'support_conditions':['All 16 rows per fresh seed select the frozen matching historical failure event and transform its historical error into the frozen graph-produced request-control/query token in one activation.','Neutral-predictor and general-solver provenance produce exact initial selection and emitted request under identical query/arena.','Emission creates a normal LRQ0 request without increasing current runtime memory-selection accounting; observer-only application of the emitted request selects the frozen target memory.','Evidence-cut preserves initial selection but suppresses failure-driven request; emission-cut preserves graph transformation but emits no request; request-cut removes initial selection/emission.','Independent raw-only assessor reproduces every gate.'],'protocol':{'initial_selection':'LRQ0 partial latent query selects one matching historical failure event over target/distractor memories','transformation':'FEI0 historical error coordinate enters phase-0 graph node; zero-delay phase-later edges produce request-control and disjoint latent query token coordinates','emission':'activation-end adapter emits an ephemeral LRQ0 request only; it does not select memory or execute another activation','observer_only':'separate read-only selector application checks emitted request addressability and is not counted as current cognition','controls':'predictor/solver provenance, evidence-cut, emission-cut, request-cut'},'claim_boundary':'bounded one-activation graph-produced Shared Recall request emission after historical failure-evidence ingress; not request consumption, cognitive microsteps, autonomous query learning, value or planning','formal_evidence':False}


def write_target(*,project:Path,output:Path):
    d=target_payload(); d['source_identity']=[{'path':p,'sha256':_sha(project/p)} for p in SOURCE_IDENTITY_PATHS]; d['canonical_sha256']=_canonical_sha256(d); _write_json(output,d); return {'status':'WRITTEN','target_sha256':d['canonical_sha256'],'source_count':len(SOURCE_IDENTITY_PATHS)}

def verify_target(*,project:Path,target:Path):
    d=json.loads(target.read_text()); canon=d.get('canonical_sha256',''); body={k:v for k,v in d.items() if k!='canonical_sha256'}
    if _canonical_sha256(body)!=canon: raise ValueError('PRED-QE0 canonical SHA mismatch')
    for k,v in target_payload().items():
        if d.get(k)!=v: raise ValueError(f'PRED-QE0 frozen target field changed: {k}')
    ids=d.get('source_identity',[])
    if [x.get('path') for x in ids]!=list(SOURCE_IDENTITY_PATHS): raise ValueError('PRED-QE0 source identity path set changed')
    for x in ids:
        if _sha(project/x['path'])!=x['sha256']: raise ValueError(f"PRED-QE0 frozen source changed: {x['path']}")
    return {'status':'VERIFIED','target_sha256':canon,'source_count':len(ids)}

def assemble(*,project:Path,target:Path,raw_root:Path,output:Path):
    v=verify_target(project=project,target=target); recs=[]
    for seed in DEVELOPMENT_SEEDS:
        r=json.loads((raw_root/f'seed_{seed}.json').read_text()); dig=r.pop('record_sha256')
        if _canonical_sha256(r)!=dig: raise ValueError(f'PRED-QE0 record SHA mismatch {seed}')
        r['record_sha256']=dig
        if r['target_sha256']!=v['target_sha256']: raise ValueError('PRED-QE0 target mismatch')
        recs.append(r)
    rep={'schema':REPORT_SCHEMA,'stage':STAGE,'target_sha256':v['target_sha256'],'source_count':len(recs),'supported_source_count':sum(bool(r['assessment']['supported']) for r in recs),'all_supported':all(bool(r['assessment']['supported']) for r in recs),'statuses':{str(r['seed']):r['assessment']['status'] for r in recs},'record_sha256':{str(r['seed']):r['record_sha256'] for r in recs},'claim_boundary':target_payload()['claim_boundary']}; _write_json(output,rep); return rep
