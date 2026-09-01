"""Fresh ecological repeated-birth neutral structural supply contract."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from se.subject_vm.feedback_ingress import SubjectVMFeedbackIngressAccounting
from se.subject_vm.feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from se.subject_vm.lifecycle import inherit_birth_rows
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.topology_evolution import SubjectVMTopologyEvolutionAccounting

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
STUDY_ID="SUBJECT-NN-GENERIC-FULL-SUPPORT-ECOLOGICAL-REPEATED-BIRTH-NEUTRAL-SUPPLY-V1"
PREREG_EXPERIMENT_ID="PREREGISTER_FRESH_GENERIC_FULL_SUPPORT_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_AUDIT"
EXECUTE_EXPERIMENT_ID="EXECUTE_FRESH_GENERIC_FULL_SUPPORT_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_AUDIT"
TARGET_SCHEMA="se-subject-vm-generic-full-support-ecological-repeated-birth-neutral-supply-target-v1"
RESULT_SCHEMA="se-subject-vm-generic-full-support-ecological-repeated-birth-neutral-supply-result-v1"
PANEL_SEEDS={"P1":tuple(range(174101,174133)),"P2":tuple(range(174133,174165))}
FOUNDER_ROWS=24
TRAJECTORIES_PER_FOUNDER=4
REPLACEMENT_GENERATIONS=3
FOUNDER_COUNT=sum(len(x) for x in PANEL_SEEDS.values())*FOUNDER_ROWS
TRAJECTORY_COUNT=FOUNDER_COUNT*TRAJECTORIES_PER_FOUNDER
FIXED_BIRTHS=TRAJECTORY_COUNT*REPLACEMENT_GENERATIONS
DESCENDANT_ENTITY_BASE=174200001
DESCENDANT_SUBJECT_BASE=174300001
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_ecological_repeated_birth_neutral_supply_v1')


def _load(name:str, rel:str):
    path=PROJECT/rel
    spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f'could not load {rel}')
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module

BASE=_load('v0443_generic_profile_owner','studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/contract.py')
V2=BASE.V2


def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def file_sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''): h.update(block)
    return h.hexdigest()


def ecological_subject_vm_config():
    cfg=BASE.profile_subject_vm_config('ecological-full-support')
    if not (
        cfg.topology_evolution.mutation_probability
        == cfg.feedback_ingress.evolution.mutation_probability
        == cfg.feedback_plasticity.evolution.mutation_probability
        == 0.01
    ):
        raise RuntimeError('ecological owner probability drift')
    return cfg


def founder_ordinal(seed:int,row:int)->int:
    if not 174101<=int(seed)<=174164 or not 0<=int(row)<FOUNDER_ROWS:
        raise ValueError('founder identity out of frozen range')
    return (int(seed)-174101)*FOUNDER_ROWS+int(row)


def trajectory_ordinal(seed:int,row:int,branch:int)->int:
    if not 0<=int(branch)<TRAJECTORIES_PER_FOUNDER: raise ValueError('branch out of range')
    return founder_ordinal(seed,row)*TRAJECTORIES_PER_FOUNDER+int(branch)


def descendant_identity(seed:int,row:int,branch:int,generation:int)->tuple[int,int,int]:
    if not 1<=int(generation)<=REPLACEMENT_GENERATIONS: raise ValueError('generation out of range')
    index=trajectory_ordinal(seed,row,branch)*REPLACEMENT_GENERATIONS+(int(generation)-1)
    return DESCENDANT_ENTITY_BASE+index,DESCENDANT_SUBJECT_BASE+index,index


def structural_hash(storage:Any,row:int)->str:
    return V2.structural_hash(storage,int(row))


def classifier(storage:Any,row:int)->dict[str,Any]:
    return V2.classifier_record(storage,int(row))


def axis_summary(record:dict[str,Any])->dict[str,bool]:
    return {
        'query':bool(record['query_production_affordance']),
        'reader':bool(record['match_reader_node_indices']),
        'locus':bool(record['relation_conditionable_node_loci'] or record['relation_conditionable_edge_loci']),
        'fact':bool(record['fact_causal_modulation_potential']),
        'future':bool(record['future_policy_reachable_node_loci'] or record['future_policy_reachable_edge_loci']),
        'downstream':bool(record['v1_downstream_static_preconditioned_positive']),
        'joint':bool(record['static_preconditioned_positive_v2']),
    }


def materialize_parent(source:Any,row:int,*,entity_id:int,subject_id:int)->SubjectVMStorage:
    out=SubjectVMStorage(ecological_subject_vm_config(),2)
    out.initialize_rows(np.asarray([0],np.int32),np.asarray([entity_id],np.uint64),np.asarray([subject_id],np.uint64))
    for name in out.structural_array_names(): getattr(out,name)[0]=getattr(source,name)[int(row)]
    out.validate_internal(); return out


def evolve_with_identity_sequence(source:Any,*,source_row:int,identities:Sequence[tuple[int,int]])->dict[str,Any]:
    if len(identities)!=REPLACEMENT_GENERATIONS: raise ValueError('identity sequence length drift')
    pe=int(source.owner_entity_id[int(source_row)]); ps=int(source.owner_subject_id[int(source_row)])
    st=materialize_parent(source,int(source_row),entity_id=pe,subject_id=ps)
    generations=[]
    parent_row=0; child_row=1
    for generation,(entity_id,subject_id) in enumerate(identities,1):
        ta=SubjectVMTopologyEvolutionAccounting(); ia=SubjectVMFeedbackIngressAccounting(); pa=SubjectVMFeedbackPlasticityAccounting()
        inherit_birth_rows(
            st,parent_rows=np.asarray([parent_row],np.int32),child_rows=np.asarray([child_row],np.int32),
            child_entity_ids=np.asarray([entity_id],np.uint64),child_subject_ids=np.asarray([subject_id],np.uint64),
            topology_evolution_accounting=ta,feedback_ingress_accounting=ia,feedback_plasticity_accounting=pa,
        )
        rec=classifier(st,child_row)
        generations.append({
            'generation':generation,'entity_id':int(entity_id),'subject_id':int(subject_id),
            'structural_sha256':structural_hash(st,child_row),'axes':axis_summary(rec),'classifier':rec,
            'topology_accounting':asdict(ta),'feedback_ingress_accounting':asdict(ia),'feedback_plasticity_accounting':asdict(pa),
        })
        # Copy only structural inheritance into a fresh two-row carrier so each next
        # generation exactly follows the ordinary birth boundary without lifetime state.
        next_st=SubjectVMStorage(ecological_subject_vm_config(),2)
        next_st.initialize_rows(np.asarray([0],np.int32),np.asarray([entity_id],np.uint64),np.asarray([subject_id],np.uint64))
        for name in next_st.structural_array_names(): getattr(next_st,name)[0]=getattr(st,name)[child_row]
        next_st.validate_internal(); st=next_st; parent_row=0; child_row=1
    return {'generations':generations,'all_generations_executed':True}


def evolve_trajectory(source:Any,*,source_row:int,seed:int,row:int,branch:int)->dict[str,Any]:
    identities=[]
    for generation in range(1,REPLACEMENT_GENERATIONS+1):
        eid,sid,_=descendant_identity(seed,row,branch,generation); identities.append((eid,sid))
    return evolve_with_identity_sequence(source,source_row=source_row,identities=identities)


def _mutated(record:dict[str,Any],owner:str)->bool:
    return bool(int(record[f'{owner}_accounting']['mutated_births']))


def audit_panel(panel:str)->dict[str,Any]:
    if panel not in PANEL_SEEDS: raise KeyError(panel)
    founder_counts={'founder_structures':0,'founder_query_positive':0,'founder_downstream_positive':0,'founder_joint_positive':0}
    trajectory_counts={'trajectories':0,'eligible_founder_trajectories':0,'first_joint_generation':{'1':0,'2':0,'3':0,'none':0}}
    generation_counts={str(g):{k:0 for k in (
        'descendants','query_positive','downstream_positive','joint_positive','eligible_founder_trajectory_joint',
        'topology_mutated_births','feedback_ingress_mutated_births','feedback_plasticity_mutated_births','all_three_owner_mutated_births')}
        for g in range(1,REPLACEMENT_GENERATIONS+1)}
    positive_descriptors=[]; digest_rows=[]
    for seed in PANEL_SEEDS[panel]:
        rt=V2.candidate_runtime(int(seed)); src=rt.storage
        if src is None: raise RuntimeError('candidate runtime lacks storage')
        for row in range(FOUNDER_ROWS):
            frec=classifier(src,row); faxes=axis_summary(frec); fhash=structural_hash(src,row)
            founder_counts['founder_structures']+=1; founder_counts['founder_query_positive']+=int(faxes['query']); founder_counts['founder_downstream_positive']+=int(faxes['downstream']); founder_counts['founder_joint_positive']+=int(faxes['joint'])
            eligible=bool(faxes['query'] and not faxes['downstream'])
            for branch in range(TRAJECTORIES_PER_FOUNDER):
                trajectory_counts['trajectories']+=1; trajectory_counts['eligible_founder_trajectories']+=int(eligible)
                evo=evolve_trajectory(src,source_row=row,seed=int(seed),row=int(row),branch=branch)
                first=None
                for grec in evo['generations']:
                    g=str(grec['generation']); axes=grec['axes']; gc=generation_counts[g]
                    gc['descendants']+=1; gc['query_positive']+=int(axes['query']); gc['downstream_positive']+=int(axes['downstream']); gc['joint_positive']+=int(axes['joint']); gc['eligible_founder_trajectory_joint']+=int(eligible and axes['joint'])
                    flags=[_mutated(grec,o) for o in ('topology','feedback_ingress','feedback_plasticity')]
                    for o,v in zip(('topology','feedback_ingress','feedback_plasticity'),flags,strict=True): gc[f'{o}_mutated_births']+=int(v)
                    gc['all_three_owner_mutated_births']+=int(all(flags))
                    if first is None and axes['joint']: first=int(grec['generation'])
                key=str(first) if first is not None else 'none'; trajectory_counts['first_joint_generation'][key]+=1
                if first is not None:
                    gr=evo['generations'][first-1]
                    positive_descriptors.append({'panel':panel,'founder_seed':int(seed),'founder_row':int(row),'branch':int(branch),'founder_structural_sha256':fhash,'founder_axes':faxes,'first_joint_generation':first,'joint_descendant_entity_id':int(gr['entity_id']),'joint_descendant_subject_id':int(gr['subject_id']),'joint_descendant_structural_sha256':gr['structural_sha256'],'generation_axes':[x['axes'] for x in evo['generations']]})
                digest_rows.append((int(seed),int(row),int(branch),fhash,tuple((x['entity_id'],x['subject_id'],x['structural_sha256'],x['axes']['joint']) for x in evo['generations'])))
    return {
        'schema':RESULT_SCHEMA,'panel':panel,'founder_counts':founder_counts,'trajectory_counts':trajectory_counts,'generation_counts':generation_counts,
        'positive_descriptors':positive_descriptors,'identity_structure_digest':canonical_sha256(digest_rows),'all_trajectories_executed':True,
        'fitness_or_selection_parent_choice':False,'world_or_fitness_outcome_used':False,'simulation_runs':0,'simulation_step_calls':0,
    }


def target_source_paths()->tuple[str,...]:
    base='studies/d1z_subject_vm_generic_full_support_ecological_repeated_birth_neutral_supply_v1'
    return (
        'docs/迭代/v0.443_generic_full_support_ecological_repeated_birth_neutral_supply预注册.md',
        f'{base}/README.md',f'{base}/fresh_identity_audit.json',f'{base}/study.json',f'{base}/contract.py',f'{base}/run_static_audit.py',
        'docs/迭代/v0.442_standing_mutation_opportunity_supply_selection_gate_source-first审查.md',
        'studies/d1z_subject_vm_generic_full_support_standing_generation2_parent_identity_preserved_structural_reset_counterfactual_v1/posthoc_selection_gate_source_audit.json',
        'studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/contract.py',
        'studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/result_summary.json',
        'studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py',
        'src/se/experiments/catalytic_feedback_network_incubation_f1.py','src/se/subject_vm/lifecycle.py','src/se/subject_vm/runtime.py','src/se/subject_vm/config.py','src/se/subject_vm/storage.py','pyproject.toml',
    )


def build_target(*,project:Path=PROJECT)->dict[str,Any]:
    audit=json.loads((STUDY/'fresh_identity_audit.json').read_text())
    cfg=ecological_subject_vm_config(); t=cfg.topology_evolution; fi=cfg.feedback_ingress.evolution; fp=cfg.feedback_plasticity.evolution
    unsigned={
        'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_STANDING_GENERIC_MUTATION_OPPORTUNITY_SUPPLY_AND_SELECTION_GATE_AFTER_IDENTITY_PRESERVED_RESET','runtime_baseline_version':'0.269.0','runtime_schema':'se-subject-vm-runtime-v26',
        'question':'Under the exact ordinary ecological full-support SubjectVM mutation profile, does a fresh fixed repeated-birth neutral panel produce any query+downstream joint structural supply before Selection?',
        'fresh_identity_audit':audit,'panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'founder_rows_per_seed':FOUNDER_ROWS,'fresh_founder_count':FOUNDER_COUNT,'trajectories_per_founder':TRAJECTORIES_PER_FOUNDER,'trajectory_count':TRAJECTORY_COUNT,'replacement_generations':REPLACEMENT_GENERATIONS,'total_fixed_births':FIXED_BIRTHS,
        'ecological_profile':{'exact_v0432_profile_reuse':True,'owner_birth_probability':0.01,'topology_field_probability':float(t.node_expression_probability),'feedback_field_probability':float(fi.port_mutation_probability),'node_eligibility_probability':float(fp.node_eligibility_probability),'edge_eligibility_probability':float(fp.edge_eligibility_probability),'eligibility_disable_probability':float(fp.disable_probability),'outcome_or_fitness_read_by_mutation':False},
        'budget_authority':{'trajectory_count':TRAJECTORY_COUNT,'source':'v0.432 pre-outcome fixed 6144 child-identity budget','trajectories_per_founder':TRAJECTORIES_PER_FOUNDER,'branch_source':'v0.432 pre-outcome children_per_parent=4','replacement_generations':REPLACEMENT_GENERATIONS,'horizon_sources':['F1 standing_variation_generations=3 source authority','v0.435 pre-v0.436 three-generation prereg'],'selected_from_v0441_positive_rate':False,'selected_from_fresh_ecological_outcome':False},
        'lineage_contract':{'four_independent_trajectories_per_founder':True,'one_child_per_trajectory_per_generation':True,'next_generation_parent_is_previous_generation_only_child':True,'all_trajectories_execute_all_generations':True,'founder_query_status_used_for_execution':False,'descendant_query_or_joint_status_used_for_execution':False,'fitness_or_selection_parent_choice':False,'world_outcome_used_for_parent_choice':False,'dynamic_or_learned_state_carried_between_static_generations':False},
        'estimands':{'overall_first_joint_generation_counts':['1','2','3','none'],'generation_joint_counts':True,'eligible_founder_trajectory_joint_sidecar':True,'owner_mutation_counts':True,'minimum_positive_required':0,'no_pool_widening':True,'no_horizon_extension':True,'no_near_miss_branching':True,'zero_result_is_not_selection_failure':True},
        'execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'fresh_supply_runs_before_clean_prereg_commit':0,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'run_only_after_clean_prereg_commit':True,'fixed_births':FIXED_BIRTHS},
        'claim_boundary':'Fresh ordinary-ecological structural supply qualification only. A positive can qualify nonzero supply in this frozen neutral budget but not fitness enrichment or Selection; zero does not prove impossible supply and does not authorize widening, rate tuning, source-specific mutation or V7.',
        'trace_retarget_mutation_admitted':False,'source_specific_mutation_admitted':False,'latent_ownership_admitted':False,'selection_qualification':False,'V7_authorized':False,
        'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()],
    }
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}


def verify_target(*,project:Path=PROJECT,target:Path)->dict[str,Any]:
    data=json.loads(target.read_text()); can=data.get('canonical_sha256'); unsigned={k:v for k,v in data.items() if k!='canonical_sha256'}
    if canonical_sha256(unsigned)!=can: raise ValueError('target canonical drift')
    if data['panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}: raise ValueError('panel drift')
    if int(data['trajectory_count'])!=TRAJECTORY_COUNT or int(data['total_fixed_births'])!=FIXED_BIRTHS: raise ValueError('budget drift')
    for item in data['source_identity']:
        q=project/item['path']
        if not q.is_file() or file_sha256(q)!=item['sha256']: raise ValueError(f"source drift: {item['path']}")
    return {'target_sha256':can,'source_count':len(data['source_identity']),'founders':FOUNDER_COUNT,'trajectories':TRAJECTORY_COUNT,'fixed_births':FIXED_BIRTHS}
