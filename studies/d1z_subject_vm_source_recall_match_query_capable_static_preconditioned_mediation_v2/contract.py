"""Fresh V2 query-capable static qualification for source-recall mediation."""
from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm.storage import ACTIVATION_PHASE_MASK

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-CAPABLE-STATIC-PRECONDITIONED-MEDIATION-V2"
PREREG_EXPERIMENT_ID="PREREGISTER_FRESH_SOURCE_RECALL_MATCH_QUERY_CAPABLE_STATIC_PRECONDITIONED_MEDIATION_CANDIDATES_V2"
SCREEN_EXPERIMENT_ID="EXECUTE_FRESH_SOURCE_RECALL_MATCH_QUERY_CAPABLE_STATIC_PRECONDITION_SCREEN_V2"
TARGET_SCHEMA="se-subject-vm-source-recall-query-capable-static-preconditioned-candidate-target-v2"
SCREEN_SCHEMA="se-subject-vm-source-recall-query-capable-static-preconditioned-screen-v2"
CLASSIFIER_SCHEMA="static-source-recall-query-capable-causal-writer-future-readback-v2"
INITIAL_ENTITIES=24
PANEL_SEEDS={"P1":tuple(range(163101,163133)),"P2":tuple(range(163133,163165))}
MAX_SELECTED_PER_PANEL=8
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2_screen')

def _load(name:str, rel:str):
    path=PROJECT/rel; spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f'could not load {rel}')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

V1=_load('source_recall_static_precondition_v1_owner','studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/contract.py')

def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def subject_vm_config(): return V1.subject_vm_config()

def active_query_token_ports()->tuple[int,...]:
    cfg=subject_vm_config().thought_event.recall.request_emission
    if not bool(cfg.enabled): raise RuntimeError('V2 requires active graph-token recall request emission')
    ports=tuple(int(x) for x in cfg.query_token_ports)
    if not ports: raise RuntimeError('V2 requires at least one configured recall query coordinate')
    return ports

def _valid_endpoint(storage:Any,row:int,node:int)->bool:
    return 0<=int(node)<int(storage.node_capacity) and bool(storage.node_expressed[int(row),int(node)])

def structurally_driven_nodes(storage:Any,row:int)->np.ndarray:
    """Conservative ordinary graph potential for a node to become nonzero.

    Roots are nonzero bias or existing external input/recall/feedback ingress.
    Potential propagates through valid activation edges. This is structural
    possibility only; no world value, outcome, match, or realized activity is read.
    """
    r=int(row); expressed=np.asarray(storage.node_expressed[r],dtype=bool)
    driven=expressed & (
        (np.asarray(storage.node_bias[r])!=0.0)
        | ((np.asarray(storage.node_input_port[r])>=0)&(np.asarray(storage.node_input_gate[r])!=0.0))
        | ((np.asarray(storage.node_recall_port[r])>=0)&(np.asarray(storage.node_recall_gate[r])!=0.0))
        | ((np.asarray(storage.node_feedback_port[r])>=0)&(np.asarray(storage.node_feedback_gate[r])!=0.0))
    )
    edges=[]
    for edge in np.flatnonzero(np.asarray(storage.edge_expressed[r],dtype=bool)).tolist():
        src=int(storage.edge_source[r,edge]); dst=int(storage.edge_target[r,edge])
        if not _valid_endpoint(storage,r,src) or not _valid_endpoint(storage,r,dst): continue
        if int(storage.edge_phase_mask[r,edge]&ACTIVATION_PHASE_MASK)==0: continue
        if float(storage.edge_bandwidth[r,edge])<=0.0 or float(storage.edge_forward_gate[r,edge])==0.0: continue
        delay=int(storage.edge_delay[r,edge])
        if delay==0 and int(storage.node_activation_phase[r,src])>=int(storage.node_activation_phase[r,dst]): continue
        if delay not in {0,1}: continue
        edges.append((src,dst))
    changed=True
    while changed:
        changed=False
        for src,dst in edges:
            if bool(driven[src]) and not bool(driven[dst]): driven[dst]=True; changed=True
    return driven

def query_production_record(storage:Any,row:int)->dict[str,Any]:
    r=int(row); ports=set(active_query_token_ports()); expressed=np.asarray(storage.node_expressed[r],dtype=bool)
    trace_ports=np.asarray(storage.node_trace_port[r]); trace_gates=np.asarray(storage.node_trace_gate[r]); driven=structurally_driven_nodes(storage,r)
    writers=np.flatnonzero(expressed & (trace_gates!=0.0) & np.asarray([int(x) in ports for x in trace_ports],dtype=bool)).astype(np.int32)
    driven_writers=np.asarray([int(x) for x in writers.tolist() if bool(driven[int(x)])],dtype=np.int32)
    return {
        'configured_query_token_ports':sorted(ports),
        'query_writer_node_indices':[int(x) for x in writers.tolist()],
        'structurally_driven_query_writer_node_indices':[int(x) for x in driven_writers.tolist()],
        'query_coordinate_writer_present':bool(writers.size),
        'query_production_affordance':bool(driven_writers.size),
    }

def classifier_record(storage:Any,row:int)->dict[str,Any]:
    v1=V1.classifier_record(storage,int(row)); q=query_production_record(storage,int(row))
    positive=bool(v1['static_preconditioned_positive'] and q['query_production_affordance'])
    return {**v1,**q,'schema':CLASSIFIER_SCHEMA,'v1_downstream_static_preconditioned_positive':bool(v1['static_preconditioned_positive']),'static_preconditioned_positive_v2':positive,'query_ports_derived_from_active_config':True,'world_or_fitness_outcome_used':False,'birth_mutation_enabled':False}

def candidate_runtime(seed:int): return V1.candidate_runtime(int(seed))
def structural_hash(storage:Any,row:int)->str: return V1.structural_hash(storage,int(row))

def select_descriptors(items:list[dict[str,Any]])->list[dict[str,Any]]:
    ordered=sorted((dict(x) for x in items),key=lambda x:(int(x['candidate_seed']),int(x['source_row']),str(x['structural_sha256'])))
    out=[]; seen=set()
    for item in ordered:
        h=str(item['structural_sha256'])
        if h in seen: continue
        seen.add(h); out.append(item)
        if len(out)>=MAX_SELECTED_PER_PANEL: break
    return out

def screen_panel(panel:str)->dict[str,Any]:
    if panel not in PANEL_SEEDS: raise KeyError(panel)
    positives=[]; v1pos=qwriters=qaff=0
    for seed in PANEL_SEEDS[panel]:
        rt=candidate_runtime(seed); st=rt.storage
        if st is None: raise RuntimeError('candidate runtime lacks storage')
        for row in range(INITIAL_ENTITIES):
            rec=classifier_record(st,row)
            v1pos+=int(rec['v1_downstream_static_preconditioned_positive']); qwriters+=int(rec['query_coordinate_writer_present']); qaff+=int(rec['query_production_affordance'])
            if rec['static_preconditioned_positive_v2']:
                positives.append({'panel':panel,'candidate_seed':int(seed),'source_row':int(row),'structural_sha256':structural_hash(st,row),'classifier':rec})
    selected=select_descriptors(positives)
    return {'seed_count':len(PANEL_SEEDS[panel]),'structure_count':len(PANEL_SEEDS[panel])*INITIAL_ENTITIES,'v1_downstream_positive_count':v1pos,'query_writer_row_count':qwriters,'query_production_affordance_row_count':qaff,'v2_positive_count':len(positives),'v2_unique_structure_count':len({x['structural_sha256'] for x in positives}),'selected_count':len(selected),'positive_descriptors':positives,'selected_descriptors':selected}

def target_source_paths()->tuple[str,...]:
    base='studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2'
    return (
      'docs/迭代/v0.424_source_recall_match_query_capable_static_preconditioned_mediation_v2候选预注册.md',
      f'{base}/README.md',f'{base}/fresh_seed_audit.json',f'{base}/contract.py',f'{base}/run_static_screen.py',f'{base}/test_contract.py',
      'docs/迭代/v0.423_source_recall_match_treated_owner_relation_exposure_source-first审查.md',
      'studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/contract.py',
      'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
      'studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py',
      'src/se/subject_vm/association.py','src/se/subject_vm/activation.py','src/se/subject_vm/runtime.py','src/se/subject_vm/storage.py','src/se/subject_vm/feedback_plasticity.py',
    )

def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/'fresh_seed_audit.json').read_text())
    cfg=subject_vm_config(); req=cfg.thought_event.recall.request_emission
    unsigned={
      'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_SOURCE_RECALL_MATCH_TREATED_OWNER_RELATION_EXPOSURE_AFTER_CONDITIONAL_MEDIATION_PANEL','runtime_baseline_version':'0.268.0',
      'question':'Within the same fixed fresh role-neutral founder budget, which structures retain the existing downstream match-reader→eligible-writer→future-readback substrate and also have ordinary graph production affordance for the currently configured Shared Recall query coordinates?',
      'fresh_seed_audit':audit,'candidate_panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'structures_per_seed':INITIAL_ENTITIES,'structures_per_panel':len(PANEL_SEEDS['P1'])*INITIAL_ENTITIES,'total_fixed_structures':sum(len(v) for v in PANEL_SEEDS.values())*INITIAL_ENTITIES,
      'classifier':{'schema':CLASSIFIER_SCHEMA,'v1_downstream_classifier_reused':True,'v1_source_path':'studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/contract.py','request_emission_schema':str(req.schema),'query_token_ports':[int(x) for x in req.query_token_ports],'query_ports_derived_from_active_config':True,'query_writer_requirement':'expressed node with node_trace_port in active query_token_ports and nonzero node_trace_gate','query_writer_drive_requirement':'writer is structurally reachable from nonzero bias or ordinary input/recall/feedback ingress through valid existing d0/d1 activation edges','realized_query_value_or_world_timing_used':False,'correct_action_goal_value_fitness_used':False,'world_or_fitness_outcome_used':False,'birth_mutation_enabled':False},
      'selection_rule':{'order':['candidate_seed','source_row','structural_sha256'],'deduplicate_structural_sha256':True,'max_selected_per_panel':MAX_SELECTED_PER_PANEL,'minimum_selected_per_panel':0,'no_pool_widening':True,'zero_or_under_cap_retained':True,'static_positive_is_positive_fitness_trait':False,'budget_origin':'same pre-supply 32+32 ×24 founder budget used before v0.420 outcome; not enlarged from observed sparse rate'},
      'later_dynamic_observer_requirements':['treated-owner retained ObjectiveItem count','treated-owner source-bearing ObjectiveItem count and source event ids','treated-owner recall requested and selected event ids','source-event set intersection selected-recall set','exact match coordinates and reader due','designated eligibility/write/strict-later readback'],
      'execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'candidate_screen_only':True,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'screen_only_after_clean_prereg_commit':True,'screen_rerun_or_pool_extension':False},
      'reuse_146xxx_forbidden':True,'population_prevalence_claim':False,'selection_qualification':False,'V7_authorized':False,'correlated_motif_mutation_admitted':False,'latent_ownership_admitted':False,'source_recall_specific_learner_admitted':False,
      'claim_boundary':'Fresh zero-Simulation V2 qualification only. Query-production is a generic active-ABI executability prerequisite, not a semantic source-recall wiring, target event, value, fitness or Selection label.',
      'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()],
    }
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}

def verify_target(*,project:Path=PROJECT,target:Path)->dict[str,Any]:
    p=json.loads(target.read_text()); can=p.get('canonical_sha256'); unsigned={k:v for k,v in p.items() if k!='canonical_sha256'}
    if canonical_sha256(unsigned)!=can: raise ValueError('V2 target canonical drift')
    if p['candidate_panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}: raise ValueError('V2 seed drift')
    for item in p['source_identity']:
        q=project/item['path']
        if not q.is_file() or file_sha256(q)!=item['sha256']: raise ValueError(f"V2 source drift: {item['path']}")
    return {'target_sha256':can,'source_count':len(p['source_identity'])}
