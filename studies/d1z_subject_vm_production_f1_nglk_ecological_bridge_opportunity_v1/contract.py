"""Frozen contract for production F1 NGLK ecological bridge opportunities."""
from __future__ import annotations
from dataclasses import asdict
import hashlib,importlib.util,json
from pathlib import Path
from typing import Any
import numpy as np

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.storage import SubjectVMStorage

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
STUDY_ID='SUBJECT-NN-PRODUCTION-F1-NGLK-ECOLOGICAL-BRIDGE-OPPORTUNITY-V1'
PREREG_EXPERIMENT_ID='PREREGISTER_PRODUCTION_F1_NGLK_ECOLOGICAL_BRIDGE_OPPORTUNITY_AUDIT'
EXECUTION_EXPERIMENT_ID='EXECUTE_PRODUCTION_F1_NGLK_ECOLOGICAL_BRIDGE_OPPORTUNITY_AUDIT'
TARGET_SCHEMA='se-subject-vm-production-f1-nglk-ecological-bridge-opportunity-target-v1'
RESULT_SCHEMA='se-subject-vm-production-f1-nglk-ecological-bridge-opportunity-result-v1'
STANDING_SOURCES=(180101,180105,180109,180113,180117,180121,180125,180129)
OPPORTUNITY_SOURCES=(181101,181105,181109,181113,181117,181121,181125,181129)
SOURCE_BUDGETS=(4713,4713,4712,4712,4712,4712,4712,4712)
PHYSICAL_LINEAGES_PER_SOURCE=512; DONORS_PER_SOURCE=256; MATES_PER_SOURCE=256
TOTAL_OPPORTUNITIES=sum(SOURCE_BUDGETS)
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_production_f1_nglk_ecological_bridge_opportunity_v1')
OLD_PATH=PROJECT/'studies/d1z_subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/contract.py'
OLD_RAW=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/result.json')
_spec=importlib.util.spec_from_file_location('v0459_owner',OLD_PATH)
if _spec is None or _spec.loader is None: raise RuntimeError('cannot load v0.459 owner')
OLD=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(OLD)

def canonical_sha256(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def ecological_config(): return _subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='ecological')
def classifier(storage:Any,row:int)->dict[str,Any]: return OLD.classifier(storage,int(row))
def _bits(rec:dict[str,Any])->tuple[bool,bool,bool]: return bool(rec['query_production_affordance']),bool(rec['v1_downstream_static_preconditioned_positive']),bool(rec['static_preconditioned_positive_v2'])

def child_identity_arrays(opportunity_source:int,start_ordinal:int,count:int)->tuple[np.ndarray,np.ndarray]:
    if int(opportunity_source) not in OPPORTUNITY_SOURCES and int(opportunity_source)!=5201: raise ValueError(opportunity_source)
    if int(start_ordinal)<1 or int(count)<0: raise ValueError('invalid opportunity identity range')
    base=np.uint64((int(opportunity_source)+1)*1_000_000)
    ordinal=np.arange(int(start_ordinal),int(start_ordinal)+int(count),dtype=np.uint64)
    return base+ordinal,base+np.uint64(500_000)+ordinal

def source_schedule(opportunity_source:int)->dict[str,Any]:
    i=OPPORTUNITY_SOURCES.index(int(opportunity_source)); budget=int(SOURCE_BUDGETS[i]); q,r=divmod(budget,PHYSICAL_LINEAGES_PER_SOURCE)
    return {'standing_source':int(STANDING_SOURCES[i]),'opportunity_source':int(opportunity_source),'budget':budget,'full_rounds':q,'partial_round_size':r,'minimum_lineage_depth':q,'maximum_lineage_depth':q+int(r>0)}

def _formal_digest_map()->dict[int,str]:
    raw=json.loads(OLD_RAW.read_text()); return {int(x['source']):str(x['donor_identity_structure_classifier_digest']) for x in raw['sources']}

def replay_physical_standing(source:int)->tuple[SubjectVMStorage,str]:
    """Rebuild consumed v0.460 standing source and exact-copy donors to mates."""
    source=int(source)
    if source not in STANDING_SOURCES: raise ValueError(source)
    cfg=OLD.standing_config(); entity,body,donor_slots,mate_slots=OLD.physical_founder_identities(); n=DONORS_PER_SOURCE
    parent=np.arange(n,dtype=np.int32); child=np.arange(n,2*n,dtype=np.int32)
    eid=np.zeros(2*n,np.uint64);sid=np.zeros(2*n,np.uint64);eid[parent]=entity[donor_slots];sid[parent]=body[donor_slots]
    rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2*n,active_rows=parent,entity_ids=eid,subject_ids=sid)
    OLD.prime_role_free_mixing_standing_variation(rt,parent,seed=source); digest=[]
    for g in range(1,4):
        ce,cs=OLD.child_identities(source,g,n);eid[child]=ce;sid[child]=cs;rt.inherit_births(parent,child,eid,sid);st=rt.storage; assert st is not None
        for ordinal,row in enumerate(child.tolist()):
            rec=classifier(st,row);q,d,j=_bits(rec);digest.append((g,ordinal,int(ce[ordinal]),int(cs[ordinal]),OLD.structural_hash(st,row),q,d,j))
        rt.release_deaths(parent,eid,sid);eid[parent]=0;sid[parent]=0;parent,child=child,parent
    got=canonical_sha256(digest); want=_formal_digest_map()[source]
    if got!=want: raise RuntimeError(f'consumed standing replay drift {source}')
    final=rt.storage; assert final is not None
    physical=SubjectVMStorage(cfg,PHYSICAL_LINEAGES_PER_SOURCE); allrows=np.arange(PHYSICAL_LINEAGES_PER_SOURCE,dtype=np.int32)
    physical.initialize_rows(allrows,entity,body)
    for name in physical.structural_array_names(): getattr(physical,name)[donor_slots]=getattr(final,name)[parent]
    physical.inherit_structure(donor_slots,mate_slots,entity[mate_slots],body[mate_slots]); physical.validate_internal()
    if not all(np.array_equal(getattr(physical,nm)[donor_slots],getattr(physical,nm)[mate_slots]) for nm in physical.structural_array_names()): raise RuntimeError('standing donor/mate copy drift')
    return physical,got

def run_source(standing_source:int,opportunity_source:int,budget:int)->dict[str,Any]:
    """Execute one fixed outcome-blind ecological opportunity source."""
    sched=source_schedule(int(opportunity_source))
    if int(standing_source)!=sched['standing_source'] or int(budget)!=sched['budget']: raise ValueError('source schedule drift')
    physical,digest=replay_physical_standing(int(standing_source)); eco=ecological_config()
    if tuple(physical.structural_array_names())!=tuple(SubjectVMStorage(eco,1).structural_array_names()): raise RuntimeError('standing/ecological structural ABI drift')
    entity,body,_donors,_mates=OLD.physical_founder_identities(); cap=PHYSICAL_LINEAGES_PER_SOURCE*2
    eid=np.zeros(cap,np.uint64);sid=np.zeros(cap,np.uint64);current=np.arange(PHYSICAL_LINEAGES_PER_SOURCE,dtype=np.int32);spare=np.arange(PHYSICAL_LINEAGES_PER_SOURCE,cap,dtype=np.int32)
    eid[current]=entity;sid[current]=body
    rt=SubjectVMRuntime.initialize(eco,entity_capacity=cap,active_rows=current,entity_ids=eid,subject_ids=sid); st=rt.storage; assert st is not None
    for name in st.structural_array_names(): getattr(st,name)[current]=getattr(physical,name)[np.arange(PHYSICAL_LINEAGES_PER_SOURCE,dtype=np.int32)]
    st.validate_internal()
    initial={'query':0,'downstream':0,'joint':0}
    for row in current.tolist():
        q,d,j=_bits(classifier(st,row));initial['query']+=int(q);initial['downstream']+=int(d);initial['joint']+=int(j)
    transitions={}; births={'query':0,'downstream':0,'joint':0,'de_novo_joint':0}; first_joint=None; joint_lineages=set(); offset=0
    while offset<int(budget):
        m=min(PHYSICAL_LINEAGES_PER_SOURCE,int(budget)-offset); idx=np.arange(m,dtype=np.int32); parents=current[idx].copy(); children=spare[idx].copy()
        pe=[]
        for row in parents.tolist(): pe.append(_bits(classifier(st,row)))
        ce,cs=child_identity_arrays(int(opportunity_source),offset+1,m);eid[children]=ce;sid[children]=cs
        rt.inherit_births(parents,children,eid,sid); st=rt.storage; assert st is not None
        for local,row in enumerate(children.tolist()):
            cb=_bits(classifier(st,row));pb=pe[local]; key=f"q{int(pb[0])}d{int(pb[1])}j{int(pb[2])}->q{int(cb[0])}d{int(cb[1])}j{int(cb[2])}";transitions[key]=transitions.get(key,0)+1
            births['query']+=int(cb[0]);births['downstream']+=int(cb[1]);births['joint']+=int(cb[2]); births['de_novo_joint']+=int(cb[2] and not pb[2])
            if cb[2]:
                joint_lineages.add(int(idx[local]));
                if first_joint is None: first_joint={'opportunity_ordinal':offset+local+1,'lineage_index':int(idx[local]),'child_entity_id':int(ce[local]),'child_subject_id':int(cs[local]),'parent_qdj':[bool(x) for x in pb]}
        rt.release_deaths(parents,eid,sid);eid[parents]=0;sid[parents]=0;current[idx]=children;spare[idx]=parents;offset+=m
    final={'query':0,'downstream':0,'joint':0}
    for row in current.tolist():
        q,d,j=_bits(classifier(st,row));final['query']+=int(q);final['downstream']+=int(d);final['joint']+=int(j)
    return {'standing_source':int(standing_source),'opportunity_source':int(opportunity_source),'standing_formal_digest':digest,'budget':int(budget),'schedule':sched,'initial_physical_lineages':initial,'birth_counts':births,'joint_lineage_count':len(joint_lineages),'first_joint':first_joint,'transition_counts':dict(sorted(transitions.items())),'final_physical_lineages':final,
      'topology_accounting':asdict(rt.topology_evolution_accounting),'feedback_ingress_accounting':asdict(rt.feedback_ingress_accounting),'feedback_plasticity_accounting':asdict(rt.feedback_plasticity_accounting),'node_local_linkage_accounting':asdict(rt.node_local_mutation_linkage_accounting),
      'simulation_runs':0,'simulation_step_calls':0,'fitness_or_selection_parent_choice':False}

def target_source_paths()->tuple[str,...]:
    b='studies/d1z_subject_vm_production_f1_nglk_ecological_bridge_opportunity_v1'
    return ('docs/迭代/v0.463_production_f1_nglk_ecological_bridge_opportunity预注册.md','docs/迭代/v0.462_production_f1_generic_trace_allele_fact_bundle_identifiability_source-first审查.md',f'{b}/README.md',f'{b}/study.json',f'{b}/fresh_identity_audit.json',f'{b}/historical_opportunity_authority.json',f'{b}/contract.py',f'{b}/run_static_audit.py',f'{b}/test_contract.py',
      'studies/d1z_subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/contract.py','protocols/targets/subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1.json','src/se/experiments/catalytic_feedback_network_incubation_f1.py','src/se/subject_vm/profiles.py','src/se/subject_vm/lifecycle.py','src/se/subject_vm/runtime.py','src/se/subject_vm/storage.py','pyproject.toml')

def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/'fresh_identity_audit.json').read_text()); authority=json.loads((STUDY/'historical_opportunity_authority.json').read_text()); eco=ecological_config();top=eco.topology_evolution;ing=eco.feedback_ingress.evolution;pla=eco.feedback_plasticity.evolution
    pairs=[source_schedule(s) for s in OPPORTUNITY_SOURCES]
    unsigned={'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_PRODUCTION_F1_GENERIC_TRACE_ALLELE_FACT_BUNDLE_IDENTIFIABILITY','runtime_version':'0.272.0','fresh_identity_audit':audit,
      'opportunity_authority':{'schema':authority['schema'],'sg47_target_sha256':authority['sg47_target_sha256'],'aggregate_identity_world_births':authority['aggregate_identity_world_births'],'historical_per_source_heterogeneity_reused':False,'current_source_budgets':authority['current_source_budgets'],'current_result_used_to_choose_budget':False},
      'standing_sources':list(STANDING_SOURCES),'opportunity_sources':list(OPPORTUNITY_SOURCES),'paired_sources':pairs,'source_count':8,'physical_lineages_per_source':512,'independent_standing_structures_per_source':256,'matched_structure_copies_per_source':256,'total_fixed_ecological_birth_opportunities':TOTAL_OPPORTUNITIES,'lineage_schedule':'stable physical rows 0..511 round-robin; child becomes same-lineage parent; final partial round stable prefix','minimum_lineage_opportunity_depth':9,'maximum_lineage_opportunity_depth':10,
      'ecological_profile':{'production_owner':'se.experiments.catalytic_feedback_network_incubation_f1._subject_vm_config','mutation_profile':'ecological','topology_owner_probability':top.mutation_probability,'node_trace_probability':top.node_trace_probability,'node_input_probability':top.node_input_probability,'node_modulation_probability':top.node_modulation_probability,'feedback_ingress_owner_probability':ing.mutation_probability,'plasticity_owner_probability':pla.mutation_probability,'node_eligibility_probability':pla.node_eligibility_probability,'edge_eligibility_probability':pla.edge_eligibility_probability,'NGLK_enabled':eco.node_local_mutation_linkage.enabled,'trace_width':eco.trace.token_width,'query_token_ports':list(eco.thought_event.recall.request_emission.query_token_ports)},
      'classifier':{'schema':OLD.V2.CLASSIFIER_SCHEMA,'primary_estimand':'de-novo query+downstream joint count across all 37698 fixed ecological births, with source distribution and first-joint sidecar','parent_child_transition_required':True,'final_4096_physical_lineages_sidecar':True,'world_or_fitness_outcome_used':False},
      'prefreeze':{'contract_tests_passed':5,'historical_identity_runner_preflight_source':5201,'historical_identity_runner_preflight_births':1024,'fresh_181xxx_supply_reads':0,'formal_result_root_absent':not RESULT_ROOT.exists()},
      'execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'fitness_or_selection_parent_choice':False,'all_fixed_opportunities_required':True,'outcome_conditioned_parent_selection':False,'pool_widening':False,'budget_extension':False,'rate_tuning':False,'run_until_positive':False,'query_targeted_mutation':False,'recombination':False,'latent_ownership':False,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists()},
      'claim_boundary':'Any nonzero joint only qualifies ordinary production ecological bridge-supply availability in this fixed opportunity audit. It does not qualify fitness, Selection, V7, recombination or ownership. Zero returns to parameter-sufficiency/general hereditary-organization review rather than another supply round.',
      'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()]}
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}

def verify_target(*,project:Path=PROJECT,target:Path)->dict[str,Any]:
    p=json.loads(target.read_text());can=p['canonical_sha256'];unsigned={k:v for k,v in p.items() if k!='canonical_sha256'}
    if canonical_sha256(unsigned)!=can: raise ValueError('target canonical drift')
    if p['total_fixed_ecological_birth_opportunities']!=TOTAL_OPPORTUNITIES: raise ValueError('budget drift')
    for item in p['source_identity']:
        q=project/item['path']
        if not q.is_file() or file_sha256(q)!=item['sha256']: raise ValueError(f"source drift: {item['path']}")
    return {'target_sha256':can,'source_count':len(p['source_identity'])}
