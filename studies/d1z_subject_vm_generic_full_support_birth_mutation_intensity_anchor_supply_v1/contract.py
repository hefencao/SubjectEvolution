"""Preregistered paired generic full-support birth-mutation intensity-anchor audit."""
from __future__ import annotations

import hashlib
import importlib.util
import json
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
STUDY_ID="SUBJECT-NN-GENERIC-FULL-SUPPORT-BIRTH-MUTATION-INTENSITY-ANCHOR-SUPPLY-V1"
PREREG_EXPERIMENT_ID="PREREGISTER_GENERIC_FULL_SUPPORT_BIRTH_MUTATION_INTENSITY_ANCHOR_SUPPLY_AUDIT"
EXECUTE_EXPERIMENT_ID="EXECUTE_GENERIC_FULL_SUPPORT_BIRTH_MUTATION_INTENSITY_ANCHOR_SUPPLY_AUDIT"
TARGET_SCHEMA="se-subject-vm-generic-full-support-birth-intensity-anchor-target-v1"
RESULT_SCHEMA="se-subject-vm-generic-full-support-birth-intensity-anchor-result-v1"
PROFILE_SCHEMA="existing-anchor-generic-full-support-composition-v1"
PANEL_SEEDS={"P1":tuple(range(169101,169133)),"P2":tuple(range(169133,169165))}
PARENT_ROWS=24
CHILDREN_PER_PARENT=4
PAIRED_IDENTITIES=sum(len(v) for v in PANEL_SEEDS.values())*PARENT_ROWS*CHILDREN_PER_PARENT
PROFILE_NAMES=("ecological-full-support","standing-full-support")
OWNER_BIRTH_PROBABILITY={"ecological-full-support":0.01,"standing-full-support":0.75}
TOPOLOGY_FIELD_PROBABILITY=0.65
FEEDBACK_FIELD_PROBABILITY=0.65
ELIGIBILITY_FIELD_PROBABILITY=0.50
ELIGIBILITY_DISABLE_PROBABILITY=0.05
GATE_MUTATION_STD=0.25
GATE_MIN=-1.5
GATE_MAX=1.5
CHILD_ENTITY_BASE=169200001
CHILD_SUBJECT_BASE=169300001
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1')


def _load(name:str, rel:str):
    path=PROJECT/rel
    spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'could not load {rel}')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

V2=_load('v0432_query_parent_classifier','studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py')


def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):
            h.update(b)
    return h.hexdigest()


def profile_subject_vm_config(profile:str):
    if profile not in PROFILE_NAMES:
        raise KeyError(profile)
    p=float(OWNER_BIRTH_PROBABILITY[profile])
    base=V2.subject_vm_config()
    node_cap=sum(int(r.node_capacity) for r in base.regions)
    edge_cap=sum(int(r.edge_capacity) for r in base.regions)
    topology=SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=p,
        node_expression_probability=TOPOLOGY_FIELD_PROBABILITY,
        node_operator_probability=TOPOLOGY_FIELD_PROBABILITY,
        node_phase_probability=TOPOLOGY_FIELD_PROBABILITY,
        node_input_probability=TOPOLOGY_FIELD_PROBABILITY,
        node_output_probability=TOPOLOGY_FIELD_PROBABILITY,
        node_modulation_probability=TOPOLOGY_FIELD_PROBABILITY,
        edge_expression_probability=TOPOLOGY_FIELD_PROBABILITY,
        edge_routing_probability=TOPOLOGY_FIELD_PROBABILITY,
        edge_parameter_probability=TOPOLOGY_FIELD_PROBABILITY,
        gate_mutation_std=GATE_MUTATION_STD,gate_min=GATE_MIN,gate_max=GATE_MAX,
        bandwidth_mutation_std=0.25,bandwidth_min=0.25,bandwidth_max=2.0,
        max_activation_phase=3,max_expressed_nodes=node_cap,max_expressed_edges=edge_cap,
        birth_mutation_base_cost_units=2,birth_mutation_per_field_cost_units=1,
    )
    ingress=SubjectVMFeedbackIngressEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
        enabled=True,mutation_probability=p,
        port_mutation_probability=FEEDBACK_FIELD_PROBABILITY,
        gate_mutation_probability=FEEDBACK_FIELD_PROBABILITY,
        gate_mutation_std=GATE_MUTATION_STD,gate_min=GATE_MIN,gate_max=GATE_MAX,
    )
    plasticity=SubjectVMFeedbackPlasticityEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
        enabled=True,mutation_probability=p,
        node_eligibility_probability=ELIGIBILITY_FIELD_PROBABILITY,
        edge_eligibility_probability=ELIGIBILITY_FIELD_PROBABILITY,
        disable_probability=ELIGIBILITY_DISABLE_PROBABILITY,
        gate_mutation_std=GATE_MUTATION_STD,gate_min=GATE_MIN,gate_max=GATE_MAX,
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
    if not 169101<=int(seed)<=169164 or not 0<=int(row)<PARENT_ROWS:
        raise ValueError('parent identity out of frozen range')
    return (int(seed)-169101)*PARENT_ROWS+int(row)


def child_identity(seed:int,row:int,child_ordinal:int)->tuple[int,int,int]:
    if not 0<=int(child_ordinal)<CHILDREN_PER_PARENT:
        raise ValueError('child ordinal out of range')
    index=parent_ordinal(seed,row)*CHILDREN_PER_PARENT+int(child_ordinal)
    return CHILD_ENTITY_BASE+index,CHILD_SUBJECT_BASE+index,index


def structural_hash(storage:Any,row:int)->str:
    return V2.structural_hash(storage,int(row))


def classifier(storage:Any,row:int)->dict[str,Any]:
    return V2.classifier_record(storage,int(row))


def _materialize_parent(source:Any,row:int,profile:str)->SubjectVMStorage:
    out=SubjectVMStorage(profile_subject_vm_config(profile),2)
    pe=int(source.owner_entity_id[int(row)]); ps=int(source.owner_subject_id[int(row)])
    out.initialize_rows(np.asarray([0],np.int32),np.asarray([pe],np.uint64),np.asarray([ps],np.uint64))
    for name in out.structural_array_names():
        getattr(out,name)[0]=getattr(source,name)[int(row)]
    out.validate_internal()
    return out


def mutate_child(source:Any,*,seed:int,row:int,child_ordinal:int,profile:str)->dict[str,Any]:
    st=_materialize_parent(source,row,profile)
    entity_id,subject_id,index=child_identity(seed,row,child_ordinal)
    ta=SubjectVMTopologyEvolutionAccounting(); ia=SubjectVMFeedbackIngressAccounting(); pa=SubjectVMFeedbackPlasticityAccounting()
    inherit_birth_rows(
        st,
        parent_rows=np.asarray([0],np.int32),child_rows=np.asarray([1],np.int32),
        child_entity_ids=np.asarray([entity_id],np.uint64),child_subject_ids=np.asarray([subject_id],np.uint64),
        topology_evolution_accounting=ta,feedback_ingress_accounting=ia,feedback_plasticity_accounting=pa,
    )
    st.validate_internal()
    return {
        'profile':profile,'child_global_index':int(index),'child_entity_id':int(entity_id),'child_subject_id':int(subject_id),
        'child_structural_sha256':structural_hash(st,1),'classifier':classifier(st,1),
        'topology_accounting':asdict(ta),'feedback_ingress_accounting':asdict(ia),'feedback_plasticity_accounting':asdict(pa),
    }


def _owner_mutated(child:dict[str,Any],owner:str)->bool:
    return bool(int(child[f'{owner}_accounting']['mutated_births']))


def audit_panel(panel:str)->dict[str,Any]:
    if panel not in PANEL_SEEDS:
        raise KeyError(panel)
    profile_counts={name:{k:0 for k in (
        'child_births','child_query_positive','child_downstream_positive','child_joint_positive','query_lineage_births','query_lineage_joint','de_novo_joint_children','retained_joint_children','query_loss_children','topology_mutated_births','feedback_ingress_mutated_births','feedback_plasticity_mutated_births')}
        for name in PROFILE_NAMES}
    parent_counts={'parent_structures':0,'parent_query_positive':0,'parent_downstream_positive':0,'parent_joint_positive':0}
    paired={'query_lineage_parent_downstream_negative_births':0,'eco_joint_standing_joint':0,'eco_joint_standing_nonjoint':0,'eco_nonjoint_standing_joint':0,'both_nonjoint':0,'owner_gate_nesting_violations':0}
    descriptors={name:[] for name in PROFILE_NAMES}
    identity_rows=[]
    for seed in PANEL_SEEDS[panel]:
        rt=V2.candidate_runtime(int(seed)); src=rt.storage
        if src is None: raise RuntimeError('candidate runtime lacks storage')
        for row in range(PARENT_ROWS):
            parent=classifier(src,row); pquery=bool(parent['query_production_affordance']); pdown=bool(parent['v1_downstream_static_preconditioned_positive']); pjoint=bool(parent['static_preconditioned_positive_v2']); phash=structural_hash(src,row)
            parent_counts['parent_structures']+=1; parent_counts['parent_query_positive']+=int(pquery); parent_counts['parent_downstream_positive']+=int(pdown); parent_counts['parent_joint_positive']+=int(pjoint)
            for co in range(CHILDREN_PER_PARENT):
                children={name:mutate_child(src,seed=int(seed),row=int(row),child_ordinal=co,profile=name) for name in PROFILE_NAMES}
                for name,child in children.items():
                    c=child['classifier']; cquery=bool(c['query_production_affordance']); cdown=bool(c['v1_downstream_static_preconditioned_positive']); cjoint=bool(c['static_preconditioned_positive_v2']); pc=profile_counts[name]
                    pc['child_births']+=1; pc['child_query_positive']+=int(cquery); pc['child_downstream_positive']+=int(cdown); pc['child_joint_positive']+=int(cjoint)
                    for owner in ('topology','feedback_ingress','feedback_plasticity'):
                        pc[f'{owner}_mutated_births']+=int(_owner_mutated(child,owner))
                    if pquery:
                        pc['query_lineage_births']+=1; pc['query_lineage_joint']+=int(cjoint); pc['query_loss_children']+=int(not cquery)
                        if cjoint:
                            if pdown: pc['retained_joint_children']+=1
                            else:
                                pc['de_novo_joint_children']+=1
                                descriptors[name].append({'panel':panel,'parent_seed':int(seed),'parent_row':int(row),'parent_structural_sha256':phash,'child_ordinal':co,'child_entity_id':child['child_entity_id'],'child_subject_id':child['child_subject_id'],'child_structural_sha256':child['child_structural_sha256'],'child_classifier':c})
                eco=children['ecological-full-support']; stand=children['standing-full-support']
                for owner in ('topology','feedback_ingress','feedback_plasticity'):
                    if _owner_mutated(eco,owner) and not _owner_mutated(stand,owner): paired['owner_gate_nesting_violations']+=1
                if pquery and not pdown:
                    paired['query_lineage_parent_downstream_negative_births']+=1
                    ej=bool(eco['classifier']['static_preconditioned_positive_v2']); sj=bool(stand['classifier']['static_preconditioned_positive_v2'])
                    if ej and sj: paired['eco_joint_standing_joint']+=1
                    elif ej and not sj: paired['eco_joint_standing_nonjoint']+=1
                    elif not ej and sj: paired['eco_nonjoint_standing_joint']+=1
                    else: paired['both_nonjoint']+=1
                identity_rows.append((int(seed),int(row),co,phash,eco['child_entity_id'],eco['child_subject_id'],eco['child_structural_sha256'],stand['child_structural_sha256'],pquery,pdown,eco['classifier']['static_preconditioned_positive_v2'],stand['classifier']['static_preconditioned_positive_v2']))
    return {
        'schema':RESULT_SCHEMA,'panel':panel,'profile_schema':PROFILE_SCHEMA,
        'fixed_parent_structures':len(PANEL_SEEDS[panel])*PARENT_ROWS,'paired_identity_count':len(PANEL_SEEDS[panel])*PARENT_ROWS*CHILDREN_PER_PARENT,
        'fixed_birth_evaluations':len(PANEL_SEEDS[panel])*PARENT_ROWS*CHILDREN_PER_PARENT*len(PROFILE_NAMES),
        'parent_counts':parent_counts,'profile_counts':profile_counts,'paired_counts':paired,'de_novo_descriptors':descriptors,
        'identity_structure_digest':canonical_sha256(identity_rows),'all_identities_executed':True,'parent_query_or_downstream_not_used_for_execution':True,
        'simulation_runs':0,'simulation_step_calls':0,'world_or_fitness_outcome_used':False,'selection_or_reward_used':False,
    }


def target_source_paths()->tuple[str,...]:
    base='studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1'
    return (
        'docs/迭代/v0.432_generic_full_support_birth_mutation_intensity_anchor_supply预注册.md',
        f'{base}/README.md',f'{base}/fresh_identity_audit.json',f'{base}/study.json',f'{base}/contract.py',f'{base}/run_static_audit.py',f'{base}/test_contract.py',
        'docs/迭代/v0.431_existing_generic_birth_mutation_profiles_full_support_source-first审查.md',
        'studies/d1z_subject_vm_source_recall_match_query_lineage_generic_birth_mutation_supply_v1/existing_profile_support_matrix.json',
        'studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py',
        'src/se/subject_vm/lifecycle.py','src/se/subject_vm/config.py','src/se/subject_vm/storage.py',
        'src/se/experiments/subject_vm_topology_evolution_sg06a_source_health.py','src/se/experiments/subject_vm_feedback_relation_reachability.py','src/se/experiments/subject_vm_endogenous_context_value_formation_sg35.py','src/se/experiments/subject_vm_heritable_attribution_capacity_variation_sg46.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py',
        'tests/test_subject_vm_birth_mutation_stream_namespace.py','pyproject.toml',
    )


def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/'fresh_identity_audit.json').read_text())
    profiles={}
    for name in PROFILE_NAMES:
        cfg=profile_subject_vm_config(name); t=cfg.topology_evolution; fi=cfg.feedback_ingress.evolution; fp=cfg.feedback_plasticity.evolution
        profiles[name]={
            'owner_birth_probability':OWNER_BIRTH_PROBABILITY[name],
            'topology':{'node_expression_probability':t.node_expression_probability,'node_operator_probability':t.node_operator_probability,'node_phase_probability':t.node_phase_probability,'node_input_probability':t.node_input_probability,'node_output_probability':t.node_output_probability,'node_modulation_probability':t.node_modulation_probability,'edge_expression_probability':t.edge_expression_probability,'edge_routing_probability':t.edge_routing_probability,'edge_parameter_probability':t.edge_parameter_probability},
            'feedback_ingress':{'port_mutation_probability':fi.port_mutation_probability,'gate_mutation_probability':fi.gate_mutation_probability},
            'feedback_plasticity':{'node_eligibility_probability':fp.node_eligibility_probability,'edge_eligibility_probability':fp.edge_eligibility_probability,'disable_probability':fp.disable_probability,'namespace':'FPLA'},
            'gate_scale':{'std':GATE_MUTATION_STD,'min':GATE_MIN,'max':GATE_MAX},
        }
    unsigned={
        'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_EXISTING_GENERIC_BIRTH_MUTATION_PROFILES_FOR_FULL_SUPPORT_AFTER_OPERATOR_ATTRIBUTION','runtime_baseline_version':'0.269.0','runtime_schema':'se-subject-vm-runtime-v26',
        'question':'At fixed existing project intensity anchors, does a newly composed but fully generic mutation profile provide de-novo query+downstream structural supply from fresh query-positive lineages without source-specific mutation?',
        'fresh_identity_audit':audit,'parent_panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'parent_rows_per_seed':PARENT_ROWS,'children_per_parent':CHILDREN_PER_PARENT,'paired_identity_count':PAIRED_IDENTITIES,'profile_count':len(PROFILE_NAMES),'total_fixed_birth_evaluations':PAIRED_IDENTITIES*len(PROFILE_NAMES),
        'profile_schema':PROFILE_SCHEMA,'profiles':profiles,
        'profile_authority':{'owner_birth_probability':{'ecological':{'value':0.01,'source':'src/se/experiments/catalytic_feedback_network_incubation_f1.py'},'standing':{'value':0.75,'sources':['src/se/experiments/subject_vm_topology_evolution_sg06a_source_health.py','src/se/experiments/subject_vm_feedback_relation_reachability.py','src/se/experiments/subject_vm_heritable_attribution_capacity_variation_sg46.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py']}},'topology_ingress_modulation_field_probability':{'value':0.65,'sources':['src/se/experiments/subject_vm_topology_evolution_sg06a_source_health.py','src/se/experiments/subject_vm_feedback_relation_reachability.py','src/se/experiments/subject_vm_endogenous_context_value_formation_sg35.py']},'eligibility_probability':{'value':0.5,'sources':['src/se/experiments/subject_vm_heritable_attribution_capacity_variation_sg46.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py']},'eligibility_disable_probability':{'value':0.05,'sources':['src/se/experiments/subject_vm_heritable_attribution_capacity_variation_sg46.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py']},'new_probability_selected_from_current_outcome':False},
        'paired_contract':{'same_parent_and_child_identity_across_profiles':True,'same_identity_derived_random_keys':True,'ecological_owner_gate_subset_of_standing_expected':True,'phenotype_or_joint_monotonicity_required':False,'all_identities_execute_in_both_profiles':True},
        'estimands':{'primary_by_profile':'parent query+ AND parent downstream- -> child query+downstream+','paired_transition_sidecar':['eco+standing+','eco+standing-','eco-standing+','eco-standing-'],'owner_gate_nesting_violations_expected':0,'minimum_positive_required':0,'no_pool_widening':True,'no_result_conditioned_child_extension':True},
        'execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'run_only_after_clean_prereg_commit':True,'paired_identity_count':PAIRED_IDENTITIES,'fixed_birth_evaluations':PAIRED_IDENTITIES*len(PROFILE_NAMES)},
        'claim_boundary':'New generic profile-composition qualification only. Positive supply does not estimate natural reproduction frequency, fitness enrichment, Selection or V7. Zero supply does not authorize result-conditioned widening or source-specific mutation.',
        'trace_projection_mutation_admitted':False,'source_recall_specific_mutation_admitted':False,'correlated_motif_mutation_admitted':False,'latent_ownership_admitted':False,'selection_qualification':False,'V7_authorized':False,
        'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()],
    }
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}


def verify_target(*,project:Path=PROJECT,target:Path)->dict[str,Any]:
    data=json.loads(target.read_text()); can=data.get('canonical_sha256'); unsigned={k:v for k,v in data.items() if k!='canonical_sha256'}
    if canonical_sha256(unsigned)!=can: raise ValueError('target canonical drift')
    if data['parent_panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}: raise ValueError('parent panel drift')
    if int(data['paired_identity_count'])!=PAIRED_IDENTITIES or int(data['total_fixed_birth_evaluations'])!=PAIRED_IDENTITIES*2: raise ValueError('paired budget drift')
    for item in data['source_identity']:
        p=project/item['path']
        if not p.is_file() or file_sha256(p)!=item['sha256']: raise ValueError(f"source drift: {item['path']}")
    return {'target_sha256':can,'source_count':len(data['source_identity']),'paired_identity_count':PAIRED_IDENTITIES,'fixed_birth_evaluations':PAIRED_IDENTITIES*2}
