"""Frozen contract for exact F1-v16 production-unified NGLK matched standing-entry supply."""
from __future__ import annotations

from dataclasses import asdict
import hashlib, importlib.util, json
from pathlib import Path
from typing import Any
import numpy as np

from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.storage import SubjectVMStorage
from se.subjects.graph import CandidateSubjectGraph

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-EXACT-F1V16-PRODUCTION-UNIFIED-NGLK-MATCHED-STANDING-ENTRY-SUPPLY-V1"
PREREG_EXPERIMENT_ID="PREREGISTER_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_AUDIT"
EXECUTION_EXPERIMENT_ID="EXECUTE_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_AUDIT"
TARGET_SCHEMA="se-subject-vm-exact-f1v16-production-unified-nglk-matched-standing-entry-target-v1"
RESULT_SCHEMA="se-subject-vm-exact-f1v16-production-unified-nglk-matched-standing-entry-result-v1"
SOURCES=(180101,180105,180109,180113,180117,180121,180125,180129)
PHYSICAL_FOUNDERS_PER_SOURCE=512; DONORS_PER_SOURCE=256; MATES_PER_SOURCE=256; REPLACEMENT_GENERATIONS=3
INDEPENDENT_FINAL_STRUCTURES=len(SOURCES)*DONORS_PER_SOURCE
PHYSICAL_MATCHED_LINEAGES=len(SOURCES)*PHYSICAL_FOUNDERS_PER_SOURCE
FIXED_MUTATION_BIRTHS=INDEPENDENT_FINAL_STRUCTURES*REPLACEMENT_GENERATIONS
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1')

def _load(name:str,rel:str)->Any:
 p=PROJECT/rel; spec=importlib.util.spec_from_file_location(name,p)
 if spec is None or spec.loader is None: raise RuntimeError(rel)
 m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
V2=_load('v0459_classifier','studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py')

def canonical_sha256(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def standing_config():
    return _subject_vm_config(Parameters(), plasticity_enabled=True, mutation_profile='standing')

def physical_founder_identities()->tuple[np.ndarray,np.ndarray,np.ndarray,np.ndarray]:
    entity=np.arange(1,PHYSICAL_FOUNDERS_PER_SOURCE+1,dtype=np.uint64)
    lineages=entity.copy(); rows=np.arange(PHYSICAL_FOUNDERS_PER_SOURCE,dtype=np.int32)
    graph=CandidateSubjectGraph(PHYSICAL_FOUNDERS_PER_SOURCE)
    body,_=graph.register_bodies(rows,lineages,tick=0)
    donors=rows[0::2]; mates=rows[1::2]
    return entity,body,donors,mates

def child_identities(source:int,generation:int,count:int=DONORS_PER_SOURCE)->tuple[np.ndarray,np.ndarray]:
    if int(generation) not in (1,2,3): raise ValueError(generation)
    if int(source) not in SOURCES and int(source)!=5201: raise ValueError(source)
    base=np.uint64((int(source)+int(generation))*1_000_000); ordinal=np.arange(1,int(count)+1,dtype=np.uint64)
    return base+ordinal,base+np.uint64(500_000)+ordinal

def structural_hash(storage:Any,row:int)->str:
    h=hashlib.sha256()
    for name in storage.structural_array_names():
        a=np.ascontiguousarray(getattr(storage,name)[int(row)]); h.update(name.encode());h.update(str(a.dtype).encode());h.update(str(a.shape).encode());h.update(a.tobytes())
    return h.hexdigest()

def action_carrier_exact(storage:Any,rows:np.ndarray)->bool:
    for row in np.asarray(rows,dtype=np.int32).tolist():
        exp=np.asarray(storage.node_expressed[row],dtype=bool)
        ports=sorted(int(v) for v in np.asarray(storage.node_output_port[row])[exp].tolist() if int(v)>=0)
        if int(np.count_nonzero(exp))!=8 or ports!=list(range(8)): return False
    return True

def classifier(storage:Any,row:int)->dict[str,Any]: return V2.classifier_record(storage,int(row))

def run_source(source:int)->dict[str,Any]:
    """Exact source mechanics: 256 donors mutate, then final structures copy to 256 mates."""
    cfg=standing_config(); entity,body,donor_slots,mate_slots=physical_founder_identities()
    donor_entity=entity[donor_slots]; donor_subject=body[donor_slots]
    n=DONORS_PER_SOURCE; parent=np.arange(n,dtype=np.int32); child=np.arange(n,2*n,dtype=np.int32)
    eid=np.zeros(2*n,np.uint64);sid=np.zeros(2*n,np.uint64);eid[parent]=donor_entity;sid[parent]=donor_subject
    rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=parent,entity_ids=eid,subject_ids=sid)
    prime_role_free_mixing_standing_variation(rt,parent,seed=int(source))
    if rt.storage is None or not action_carrier_exact(rt.storage,parent): raise RuntimeError('donor bootstrap carrier')
    generations=[];digest_rows=[]
    for g in range(1,4):
        ce,cs=child_identities(int(source),g,n);eid[child]=ce;sid[child]=cs;rt.inherit_births(parent,child,eid,sid);st=rt.storage; assert st is not None
        if not action_carrier_exact(st,child): raise RuntimeError('donor child carrier')
        counts={'query_positive':0,'downstream_positive':0,'joint_positive':0}
        for ordinal,row in enumerate(child.tolist()):
            rec=classifier(st,row);q=bool(rec['query_production_affordance']);d=bool(rec['v1_downstream_static_preconditioned_positive']);j=bool(rec['static_preconditioned_positive_v2'])
            counts['query_positive']+=int(q);counts['downstream_positive']+=int(d);counts['joint_positive']+=int(j)
            digest_rows.append((g,ordinal,int(ce[ordinal]),int(cs[ordinal]),structural_hash(st,row),q,d,j))
        edge=np.count_nonzero(np.asarray(st.edge_expressed[child],bool),axis=1)
        generations.append({'generation':g,**counts,'carrier_exact_count':n,'subjects_with_fewer_than_8_edges':int(np.count_nonzero(edge<8))})
        rt.release_deaths(parent,eid,sid);eid[parent]=0;sid[parent]=0;parent,child=child,parent
    final_storage=rt.storage; assert final_storage is not None
    # Recreate physical founder storage and actual F1-v16 writeback/copy semantics.
    physical=SubjectVMStorage(cfg,PHYSICAL_FOUNDERS_PER_SOURCE)
    allrows=np.arange(PHYSICAL_FOUNDERS_PER_SOURCE,dtype=np.int32); physical.initialize_rows(allrows,entity,body)
    for name in physical.structural_array_names(): getattr(physical,name)[donor_slots]=getattr(final_storage,name)[parent]
    physical.inherit_structure(donor_slots,mate_slots,entity[mate_slots],body[mate_slots]);physical.validate_internal()
    pair_exact=all(np.array_equal(getattr(physical,name)[donor_slots],getattr(physical,name)[mate_slots]) for name in physical.structural_array_names())
    if not pair_exact or not action_carrier_exact(physical,allrows): raise RuntimeError('matched physical copy invariant')
    donor_hashes=[structural_hash(physical,int(r)) for r in donor_slots];mate_hashes=[structural_hash(physical,int(r)) for r in mate_slots]
    return {'source':int(source),'physical_founders':512,'standing_donors':256,'matched_mates':256,'fixed_mutation_births':768,'generation_records':generations,'final_generation':generations[-1],
      'independent_final_structure_count':256,'physical_lineage_count':512,'mate_structure_exact_copy_count':int(sum(a==b for a,b in zip(donor_hashes,mate_hashes,strict=True))),
      'donor_identity_structure_classifier_digest':canonical_sha256(digest_rows),'donor_mate_final_structure_digest':canonical_sha256(list(zip(donor_hashes,mate_hashes,strict=True))),
      'topology_accounting':asdict(rt.topology_evolution_accounting),'feedback_ingress_accounting':asdict(rt.feedback_ingress_accounting),'feedback_plasticity_accounting':asdict(rt.feedback_plasticity_accounting),
      'simulation_runs':0,'simulation_step_calls':0,'fitness_or_selection_parent_choice':False}

def target_source_paths()->tuple[str,...]:
    b='studies/d1z_subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1'
    return (
      'docs/迭代/v0.459_exact_f1v16_production_unified_nglk_matched_standing_entry_supply预注册.md',
      'docs/迭代/v0.458_production_f1_unified_subject_vm_profile工程实现.md',
      f'{b}/README.md',f'{b}/fresh_identity_audit.json',f'{b}/study.json',f'{b}/contract.py',f'{b}/run_static_audit.py',f'{b}/test_contract.py',
      'src/se/subject_vm/profiles.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py',
      'src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py',
      'src/se/experiments/subject_vm_feedback_mixing_standing_variation.py',
      'studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py',
      'src/se/subject_vm/config.py','src/se/subject_vm/lifecycle.py','src/se/subject_vm/storage.py','src/se/subjects/graph.py','pyproject.toml')

def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/'fresh_identity_audit.json').read_text());cfg=standing_config();top=cfg.topology_evolution;ing=cfg.feedback_ingress.evolution;pla=cfg.feedback_plasticity.evolution
    unsigned={'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'ENGINEER_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION','runtime_version':'0.272.0',
      'sources':list(SOURCES),'source_count':8,'physical_founders_per_source':512,'standing_donors_per_source':256,'matched_mates_per_source':256,'replacement_generations':3,
      'independent_final_structures':INDEPENDENT_FINAL_STRUCTURES,'physical_matched_lineages':PHYSICAL_MATCHED_LINEAGES,'fixed_standing_mutation_births':FIXED_MUTATION_BIRTHS,'fresh_identity_audit':audit,
      'budget_authority':{'source':'actual F1-v16 matched founder mechanics; inherited unchanged from v0.452 and not selected from any fresh outcome','selected_from_historical_positive_rate':False,'selected_from_fresh_outcome':False},
      'entry_mechanics':{'ordered_pairing':'donors=ordered[0::2], mates=ordered[1::2]','standing_generated_on_donors_only':True,'final_structure_exact_copy_donor_to_mate':True,'mates_count_as_independent_structural_repeats':False},
      'production_profile_owner':{'module':'se.experiments.catalytic_feedback_network_incubation_f1','builder':'_subject_vm_config','mutation_profile':'standing','NGLK_enabled':bool(cfg.node_local_mutation_linkage.enabled)},
      'standing_profile':{'topology_owner_probability':top.mutation_probability,'node_input_probability':top.node_input_probability,'node_modulation_probability':top.node_modulation_probability,'node_trace_probability':top.node_trace_probability,'node_output_probability':top.node_output_probability,'node_expression_probability':top.node_expression_probability,'edge_expression_probability':top.edge_expression_probability,'edge_routing_probability':top.edge_routing_probability,'edge_parameter_probability':top.edge_parameter_probability,'feedback_ingress_owner_probability':ing.mutation_probability,'plasticity_owner_probability':pla.mutation_probability,'node_eligibility_probability':pla.node_eligibility_probability,'edge_eligibility_probability':pla.edge_eligibility_probability},
      'classifier':{'schema':V2.CLASSIFIER_SCHEMA,'query_ports':list(V2.active_query_token_ports()),'primary_estimand':'generation-3 joint count/prevalence across 2048 independent donor structures; matched mates are copy sidecar only','generation_1_2_process_sidecar_only':True},
      'execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'fitness_or_selection_parent_choice':False,'all_sources_all_donors_all_three_generations':True,'run_until_positive':False,'pool_widening':False,'generation4':False,'formal_result_root':str(RESULT_ROOT),'formal_result_root_must_be_absent_before_execution':True},
      'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()]}
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
