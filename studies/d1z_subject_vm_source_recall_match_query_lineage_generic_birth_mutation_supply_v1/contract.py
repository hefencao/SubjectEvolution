"""Preregistered zero-Simulation query-lineage generic one-birth mutation supply audit."""
from __future__ import annotations
import hashlib, importlib.util, json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any
import numpy as np

from se.subject_vm.config import (
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMFeedbackPlasticityEvolutionConfig,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from se.subject_vm.feedback_ingress import SubjectVMFeedbackIngressAccounting
from se.subject_vm.feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from se.subject_vm.lifecycle import inherit_birth_rows
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.topology_evolution import SubjectVMTopologyEvolutionAccounting

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-LINEAGE-GENERIC-BIRTH-MUTATION-SUPPLY-V1"
PREREG_EXPERIMENT_ID="PREREGISTER_SOURCE_RECALL_MATCH_QUERY_POSITIVE_LINEAGE_GENERIC_COMBINED_BIRTH_MUTATION_SUPPLY_AUDIT"
EXECUTE_EXPERIMENT_ID="EXECUTE_SOURCE_RECALL_MATCH_QUERY_POSITIVE_LINEAGE_GENERIC_COMBINED_BIRTH_MUTATION_SUPPLY_AUDIT"
TARGET_SCHEMA="se-subject-vm-query-lineage-generic-birth-mutation-supply-target-v1"
RESULT_SCHEMA="se-subject-vm-query-lineage-generic-birth-mutation-supply-result-v1"
MUTATION_PROFILE_SCHEMA="maximal-existing-generic-one-birth-operator-v1"
PANEL_SEEDS={"P1":tuple(range(164101,164133)),"P2":tuple(range(164133,164165))}
PARENT_ROWS=24
CHILDREN_PER_PARENT=4
TOTAL_PARENT_STRUCTURES=sum(len(x) for x in PANEL_SEEDS.values())*PARENT_ROWS
TOTAL_CHILD_BIRTHS=TOTAL_PARENT_STRUCTURES*CHILDREN_PER_PARENT
CHILD_ENTITY_BASE=164200001
CHILD_SUBJECT_BASE=164300001
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_source_recall_match_query_lineage_generic_birth_mutation_supply_v1')


def _load(name:str, rel:str):
    path=PROJECT/rel; spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f'could not load {rel}')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

V2=_load('query_lineage_v2_parent_classifier','studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py')


def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()


def combined_subject_vm_config():
    """Rich v0.269 config plus existing maximal generic birth operators.

    This is an operator-reachability profile, not an ecological mutation-rate claim.
    """
    base=V2.subject_vm_config()
    node_cap=sum(int(r.node_capacity) for r in base.regions)
    edge_cap=sum(int(r.edge_capacity) for r in base.regions)
    topology=SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA, enabled=True,
        mutation_probability=1.0,
        node_expression_probability=1.0,
        node_operator_probability=1.0,
        node_phase_probability=1.0,
        node_input_probability=1.0,
        node_output_probability=1.0,
        node_modulation_probability=1.0,
        edge_expression_probability=1.0,
        edge_routing_probability=1.0,
        edge_parameter_probability=1.0,
        gate_mutation_std=0.25, gate_min=-1.5, gate_max=1.5,
        bandwidth_mutation_std=0.25, bandwidth_min=0.25, bandwidth_max=2.0,
        max_activation_phase=3,
        max_expressed_nodes=node_cap, max_expressed_edges=edge_cap,
        birth_mutation_base_cost_units=2, birth_mutation_per_field_cost_units=1,
    )
    ingress=SubjectVMFeedbackIngressEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA, enabled=True,
        mutation_probability=1.0, port_mutation_probability=1.0,
        gate_mutation_probability=1.0, gate_mutation_std=0.25,
        gate_min=-1.5, gate_max=1.5,
    )
    plasticity=SubjectVMFeedbackPlasticityEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA, enabled=True,
        mutation_probability=1.0, node_eligibility_probability=1.0,
        edge_eligibility_probability=1.0, disable_probability=0.0,
        gate_mutation_std=0.5, gate_min=-2.0, gate_max=2.0,
    )
    cfg=replace(
        base,
        topology_evolution=topology,
        feedback_ingress=replace(base.feedback_ingress,evolution=ingress),
        feedback_plasticity=replace(base.feedback_plasticity,evolution=plasticity),
    )
    validate_subject_vm_config(cfg)
    return cfg


def parent_ordinal(seed:int,row:int)->int:
    if not 164101<=int(seed)<=164164 or not 0<=int(row)<PARENT_ROWS: raise ValueError('parent identity out of frozen range')
    return (int(seed)-164101)*PARENT_ROWS+int(row)

def child_identity(seed:int,row:int,child_ordinal:int)->tuple[int,int,int]:
    if not 0<=int(child_ordinal)<CHILDREN_PER_PARENT: raise ValueError('child ordinal out of range')
    index=parent_ordinal(seed,row)*CHILDREN_PER_PARENT+int(child_ordinal)
    return CHILD_ENTITY_BASE+index, CHILD_SUBJECT_BASE+index, index


def structural_hash(storage:Any,row:int)->str:
    return V2.structural_hash(storage,int(row))

def parent_classifier(storage:Any,row:int)->dict[str,Any]:
    return V2.classifier_record(storage,int(row))

def child_classifier(storage:Any,row:int)->dict[str,Any]:
    return V2.classifier_record(storage,int(row))


def _materialize_parent(source:Any,row:int)->SubjectVMStorage:
    cfg=combined_subject_vm_config(); out=SubjectVMStorage(cfg,2)
    pe=int(source.owner_entity_id[int(row)]); ps=int(source.owner_subject_id[int(row)])
    out.initialize_rows(np.asarray([0],np.int32),np.asarray([pe],np.uint64),np.asarray([ps],np.uint64))
    for name in out.structural_array_names():
        getattr(out,name)[0]=getattr(source,name)[int(row)]
    out.validate_internal(); return out


def mutate_child(source:Any,*,seed:int,row:int,child_ordinal:int)->dict[str,Any]:
    st=_materialize_parent(source,row)
    parent_trace_port=np.asarray(st.node_trace_port[0]).copy(); parent_trace_gate=np.asarray(st.node_trace_gate[0]).copy()
    entity_id,subject_id,index=child_identity(seed,row,child_ordinal)
    ta=SubjectVMTopologyEvolutionAccounting(); ia=SubjectVMFeedbackIngressAccounting(); pa=SubjectVMFeedbackPlasticityAccounting()
    inherit_birth_rows(
        st,
        parent_rows=np.asarray([0],np.int32), child_rows=np.asarray([1],np.int32),
        child_entity_ids=np.asarray([entity_id],np.uint64), child_subject_ids=np.asarray([subject_id],np.uint64),
        topology_evolution_accounting=ta, feedback_ingress_accounting=ia,
        feedback_plasticity_accounting=pa,
    )
    st.validate_internal(); rec=child_classifier(st,1)
    return {
        'child_ordinal':int(child_ordinal),'child_global_index':int(index),
        'child_entity_id':int(entity_id),'child_subject_id':int(subject_id),
        'child_structural_sha256':structural_hash(st,1),
        'classifier':rec,
        'trace_port_exactly_inherited':bool(np.array_equal(parent_trace_port,np.asarray(st.node_trace_port[1]))),
        'trace_gate_exactly_inherited':bool(np.array_equal(parent_trace_gate,np.asarray(st.node_trace_gate[1]))),
        'topology_accounting':asdict(ta),'feedback_ingress_accounting':asdict(ia),'feedback_plasticity_accounting':asdict(pa),
    }


def audit_panel(panel:str)->dict[str,Any]:
    if panel not in PANEL_SEEDS: raise KeyError(panel)
    counts={k:0 for k in (
        'parent_structures','parent_query_positive','parent_downstream_positive','parent_joint_positive',
        'child_births','child_query_positive','child_downstream_positive','child_joint_positive',
        'query_lineage_child_births','query_lineage_child_joint','de_novo_joint_children','retained_joint_children',
        'query_lineage_child_query_lost','trace_port_inheritance_failures','trace_gate_inheritance_failures',
        'topology_mutated_births','feedback_ingress_mutated_births','feedback_plasticity_mutated_births',
    )}
    denovo=[]; lineage_joint=[]; identity_rows=[]; denovo_parents=set()
    for seed in PANEL_SEEDS[panel]:
        rt=V2.candidate_runtime(int(seed)); src=rt.storage
        if src is None: raise RuntimeError('candidate runtime lacks storage')
        for row in range(PARENT_ROWS):
            parent=parent_classifier(src,row); pquery=bool(parent['query_production_affordance']); pdown=bool(parent['v1_downstream_static_preconditioned_positive']); pjoint=bool(parent['static_preconditioned_positive_v2'])
            counts['parent_structures']+=1; counts['parent_query_positive']+=int(pquery); counts['parent_downstream_positive']+=int(pdown); counts['parent_joint_positive']+=int(pjoint)
            parent_hash=structural_hash(src,row)
            for co in range(CHILDREN_PER_PARENT):
                child=mutate_child(src,seed=int(seed),row=int(row),child_ordinal=co); c=child['classifier']; cquery=bool(c['query_production_affordance']); cdown=bool(c['v1_downstream_static_preconditioned_positive']); cjoint=bool(c['static_preconditioned_positive_v2'])
                counts['child_births']+=1; counts['child_query_positive']+=int(cquery); counts['child_downstream_positive']+=int(cdown); counts['child_joint_positive']+=int(cjoint)
                counts['trace_port_inheritance_failures']+=int(not child['trace_port_exactly_inherited']); counts['trace_gate_inheritance_failures']+=int(not child['trace_gate_exactly_inherited'])
                counts['topology_mutated_births']+=int(child['topology_accounting']['mutated_births']); counts['feedback_ingress_mutated_births']+=int(child['feedback_ingress_accounting']['mutated_births']); counts['feedback_plasticity_mutated_births']+=int(child['feedback_plasticity_accounting']['mutated_births'])
                if pquery:
                    counts['query_lineage_child_births']+=1; counts['query_lineage_child_joint']+=int(cjoint); counts['query_lineage_child_query_lost']+=int(not cquery)
                    if cjoint:
                        desc={'panel':panel,'parent_seed':int(seed),'parent_row':int(row),'parent_structural_sha256':parent_hash,'parent_downstream_positive':pdown,'child_ordinal':co,'child_entity_id':child['child_entity_id'],'child_subject_id':child['child_subject_id'],'child_structural_sha256':child['child_structural_sha256'],'child_classifier':c}
                        lineage_joint.append(desc)
                        if not pdown:
                            counts['de_novo_joint_children']+=1; denovo.append(desc); denovo_parents.add((int(seed),int(row),parent_hash))
                        else: counts['retained_joint_children']+=1
                identity_rows.append((int(seed),int(row),co,child['child_entity_id'],child['child_subject_id'],parent_hash,child['child_structural_sha256'],pquery,pdown,cquery,cdown,cjoint))
    digest=canonical_sha256(identity_rows)
    return {
        'panel':panel,'schema':RESULT_SCHEMA,'mutation_profile_schema':MUTATION_PROFILE_SCHEMA,
        'fixed_parent_seed_count':len(PANEL_SEEDS[panel]),'fixed_parent_structures':len(PANEL_SEEDS[panel])*PARENT_ROWS,
        'fixed_child_births':len(PANEL_SEEDS[panel])*PARENT_ROWS*CHILDREN_PER_PARENT,
        'counts':counts,'de_novo_joint_parent_count':len(denovo_parents),
        'de_novo_joint_descriptors':denovo,'query_lineage_joint_descriptors':lineage_joint,
        'all_child_identity_and_structure_digest':digest,
        'parent_inclusion_uses_query_only':True,'parent_downstream_used_for_inclusion':False,
        'world_or_fitness_outcome_used':False,'selection_or_reward_used':False,
    }


def target_source_paths()->tuple[str,...]:
    base='studies/d1z_subject_vm_source_recall_match_query_lineage_generic_birth_mutation_supply_v1'
    return (
        'docs/迭代/v0.428_source_recall_match_query_lineage_generic_birth_mutation_supply预注册.md',
        f'{base}/README.md',f'{base}/fresh_identity_audit.json',f'{base}/study.json',f'{base}/contract.py',f'{base}/run_static_audit.py',f'{base}/test_contract.py',
        'docs/迭代/v0.427_SubjectVM_birth_mutation_stream_namespace_isolation工程.md',
        'studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py',
        'studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/contract.py',
        'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
        'src/se/subject_vm/lifecycle.py','src/se/subject_vm/storage.py','src/se/subject_vm/config.py',
        'src/se/subject_vm/feedback_ingress.py','src/se/subject_vm/feedback_plasticity.py','src/se/subject_vm/topology_evolution.py',
        'tests/test_subject_vm_topology_evolution_sg06a.py','tests/test_subject_vm_feedback_ingress_fbi2.py','tests/test_subject_vm_feedback_plasticity.py','tests/test_subject_vm_birth_mutation_stream_namespace.py',
        'pyproject.toml',
    )


def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/'fresh_identity_audit.json').read_text())
    cfg=combined_subject_vm_config(); top=cfg.topology_evolution; fi=cfg.feedback_ingress.evolution; fp=cfg.feedback_plasticity.evolution
    unsigned={
        'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'ENGINEER_SUBJECT_VM_BIRTH_MUTATION_STREAM_NAMESPACE_ISOLATION','runtime_baseline_version':'0.269.0','runtime_schema':'se-subject-vm-runtime-v26',
        'question':'From a fresh fixed neutral parent pool, can the existing namespace-clean generic topology + feedback-ingress + feedback-plasticity one-birth operators generate query-capable reader→eligible-writer→future-readback joint structure from query-positive lineages, without trace-port or source-specific mutation?',
        'fresh_identity_audit':audit,'parent_panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'parent_rows_per_seed':PARENT_ROWS,'children_per_parent':CHILDREN_PER_PARENT,'total_parent_structures':TOTAL_PARENT_STRUCTURES,'total_fixed_child_births':TOTAL_CHILD_BIRTHS,
        'child_identity_contract':{'entity_base':CHILD_ENTITY_BASE,'subject_base':CHILD_SUBJECT_BASE,'mapping':'global_parent_ordinal*4 + child_ordinal','all_children_executed_independent_of_parent_query_status':True},
        'parent_stratification':{'query_predicate_schema':V2.CLASSIFIER_SCHEMA,'query_ports_from_active_config':list(V2.active_query_token_ports()),'primary_lineage_condition':'parent query_production_affordance only','parent_downstream_or_joint_used_for_inclusion':False,'prior_163xxx_reused':False},
        'mutation_profile':{'schema':MUTATION_PROFILE_SCHEMA,'purpose':'operator reachability / one-birth supply, not ecological incidence','topology':{'mutation_probability':top.mutation_probability,'node_expression_probability':top.node_expression_probability,'node_operator_probability':top.node_operator_probability,'node_phase_probability':top.node_phase_probability,'node_input_probability':top.node_input_probability,'node_output_probability':top.node_output_probability,'node_modulation_probability':top.node_modulation_probability,'edge_expression_probability':top.edge_expression_probability,'edge_routing_probability':top.edge_routing_probability,'edge_parameter_probability':top.edge_parameter_probability,'max_expressed_nodes':top.max_expressed_nodes,'max_expressed_edges':top.max_expressed_edges},'feedback_ingress':{'mutation_probability':fi.mutation_probability,'port_mutation_probability':fi.port_mutation_probability,'gate_mutation_probability':fi.gate_mutation_probability},'feedback_plasticity':{'mutation_probability':fp.mutation_probability,'node_eligibility_probability':fp.node_eligibility_probability,'edge_eligibility_probability':fp.edge_eligibility_probability,'disable_probability':fp.disable_probability,'namespace':'FPLA'},'trace_port_mutation_enabled':False,'recall_structure_mutation_enabled':False,'parameter_provenance':['tests/test_subject_vm_topology_evolution_sg06a.py','tests/test_subject_vm_feedback_ingress_fbi2.py','tests/test_subject_vm_feedback_plasticity.py','tests/test_subject_vm_birth_mutation_stream_namespace.py']},
        'estimands':{'primary_de_novo':'parent query+ AND parent downstream- -> child query+downstream+','retained_joint_sidecar':'parent query+ AND parent downstream+ -> child joint+','query_loss_sidecar':'parent query+ -> child query-','all_parent_and_child_downstream_status_read_only_after_fixed_execution':True,'minimum_positive_required':0,'no_pool_widening':True,'no_result_conditioned_child_extension':True},
        'execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'run_only_after_clean_prereg_commit':True,'fixed_child_births':TOTAL_CHILD_BIRTHS,'runner_does_not_select_or_optimize':True},
        'claim_boundary':'Zero-Simulation maximal-generic one-birth operator supply only. Positive de-novo joint shows current generic mutation operators can produce the composition from query-positive lineages; it does not estimate ecological mutation incidence, fitness enrichment or Selection. Zero does not by itself admit trace-port/source-specific motif/latent ownership; it triggers source review of operator coverage.',
        'selection_qualification':False,'V7_authorized':False,'correlated_motif_mutation_admitted':False,'latent_ownership_admitted':False,'trace_projection_mutation_admitted':False,
        'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()],
    }
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}


def verify_target(*,project:Path=PROJECT,target:Path)->dict[str,Any]:
    data=json.loads(target.read_text()); can=data.get('canonical_sha256'); unsigned={k:v for k,v in data.items() if k!='canonical_sha256'}
    if canonical_sha256(unsigned)!=can: raise ValueError('target canonical drift')
    if data['parent_panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}: raise ValueError('parent panel drift')
    if int(data['total_fixed_child_births'])!=TOTAL_CHILD_BIRTHS: raise ValueError('child budget drift')
    for item in data['source_identity']:
        p=project/item['path']
        if not p.is_file() or file_sha256(p)!=item['sha256']: raise ValueError(f"source drift: {item['path']}")
    return {'target_sha256':can,'source_count':len(data['source_identity']),'fixed_child_births':TOTAL_CHILD_BIRTHS}
