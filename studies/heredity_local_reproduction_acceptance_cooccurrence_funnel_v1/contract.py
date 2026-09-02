from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
STUDY_ID='LOCAL_REPRODUCTION_ACCEPTANCE_COOCCURRENCE_FUNNEL_V1'
TARGET_SCHEMA='subjectevolution-local-reproduction-acceptance-cooccurrence-funnel-target-v1'
SEED_RESULT_SCHEMA='subjectevolution-local-reproduction-acceptance-cooccurrence-funnel-seed-result-v1'
EXECUTION_SCHEMA='subjectevolution-local-reproduction-acceptance-cooccurrence-funnel-execution-v1'
ASSESSMENT_SCHEMA='subjectevolution-local-reproduction-acceptance-cooccurrence-funnel-assessment-v1'
SEEDS=tuple(range(409101,409133))
TICKS=1024
MAXIMUM_TOTAL_WORLD_STEPS=len(SEEDS)*TICKS
EXPECTED_BODY_GENOTYPE_WIDTH=136
EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH=608
PAIRING_DISABLED_SCHEMA='disabled'
PAIRING_ENABLED_SCHEMA='local-reciprocal-accepted-reproduce-hash-greedy-v1'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1')
FRESH_AUDIT_SHA256='d90a36b68458580e40d4a1c46fc991caeeb71c6cb821639663370913446abfc3'
PARENT_REVIEW_CANONICAL_SHA256='0209b1bbf290e102e7faa3eb63575c596427143c30be033d3b5b0d51a96ead3c'
PARENT_REVIEW_FILE_SHA256='acbb52624b30bdec06907475d72fee7e77382ae784d78e562880393f2724ef89'
NEXT_REVIEW='REVIEW_FRESH_LOCAL_REPRODUCTION_ACCEPTANCE_COOCCURRENCE_FUNNEL_RESULT'

STAGE_NO_CONTACT='NO_DESCRIPTIVE_CROSS_LINEAGE_LOCAL_CONTACT_FIXED_PANEL'
STAGE_CONTACT='CROSS_LINEAGE_LOCAL_CONTACT_PRESENT_NO_BOTH_REPRODUCTION_ELIGIBLE_PAIR'
STAGE_ELIGIBLE='CROSS_LINEAGE_BOTH_ELIGIBLE_PAIR_PRESENT_NO_BOTH_FINAL_REPRODUCE_INTENT'
STAGE_INTENT='CROSS_LINEAGE_BOTH_FINAL_REPRODUCE_INTENT_PRESENT_NO_BOTH_VALID_CAPACITY_CANDIDATE'
STAGE_CANDIDATE='CROSS_LINEAGE_BOTH_VALID_CAPACITY_CANDIDATE_PRESENT_NO_BOTH_ACCEPTED_AFTER_CAPACITY'
STAGE_ACCEPTED='CROSS_LINEAGE_BOTH_ACCEPTED_LOCAL_EDGE_PRESENT_NO_CANONICAL_RECIPROCAL_PAIR'
STAGE_CANONICAL='CROSS_LINEAGE_CANONICAL_RECIPROCAL_PAIR_OBSERVED'

def canonical_sha256(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()

def classify_cross_lineage_funnel(*, contact:int, both_eligible:int, both_intent:int, both_candidate:int, both_accepted:int, canonical:int)->dict[str,Any]:
    values=[int(contact),int(both_eligible),int(both_intent),int(both_candidate),int(both_accepted),int(canonical)]
    if any(v<0 for v in values): raise ValueError('funnel counts must be non-negative')
    if canonical>both_accepted or both_accepted>both_candidate or both_candidate>both_intent or both_intent>both_eligible or both_eligible>contact:
        raise ValueError('funnel counts must be nested')
    if contact==0: status=STAGE_NO_CONTACT
    elif both_eligible==0: status=STAGE_CONTACT
    elif both_intent==0: status=STAGE_ELIGIBLE
    elif both_candidate==0: status=STAGE_INTENT
    elif both_accepted==0: status=STAGE_CANDIDATE
    elif canonical==0: status=STAGE_ACCEPTED
    else: status=STAGE_CANONICAL
    return {'status':status,'descriptive_cross_lineage_local_contact_pair_count':contact,
            'descriptive_cross_lineage_both_eligible_pair_count':both_eligible,
            'descriptive_cross_lineage_both_final_reproduce_intent_pair_count':both_intent,
            'descriptive_cross_lineage_both_valid_capacity_candidate_pair_count':both_candidate,
            'descriptive_cross_lineage_both_accepted_local_edge_count':both_accepted,
            'descriptive_cross_lineage_canonical_pair_count':canonical,
            'adequacy_threshold':None,'adequacy_claim':False,'fitness_effect_claim':False,
            'automatic_mechanism_change':False,'selection_qualification':False,'V7_authorized':False,'next_component':NEXT_REVIEW}

def source_paths()->tuple[str,...]:
    base='studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1'
    return (
      'docs/迭代/v0.486_spatial_transport_funnel_result_capacity_cooccurrence_source-first审查.md',
      'docs/迭代/v0.487_fresh_local_reproduction_acceptance_cooccurrence_funnel预注册.md',
      'studies/heredity_transport_funnel_result_review_v1/review.json',
      'studies/heredity_spatial_transport_funnel_v1/result_summary.json',
      'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
      f'{base}/README.md',f'{base}/LOCAL_RUN_COMMANDS.md',f'{base}/study.json',f'{base}/fresh_seed_audit.json',
      f'{base}/contract.py',f'{base}/run_audit.py',f'{base}/independent_assessment.py',f'{base}/test_contract.py',
      'configs/mvp_small.json','src/se/cfg.py','src/se/policy.py','src/se/intents.py','src/se/execution.py','src/se/random_api.py','src/se/evolution/lifecycle.py',
      'src/se/runtime/reproduction.py','src/se/runtime/reproduction_pairing.py','src/se/runtime/birth_runtime.py','src/se/runtime/sim.py','src/se/subject_vm/storage.py',
    )

def _fresh()->dict[str,Any]:
    p=STUDY/'fresh_seed_audit.json'
    if file_sha256(p)!=FRESH_AUDIT_SHA256: raise ValueError('fresh audit identity drift')
    d=json.loads(p.read_text())
    if d.get('candidate_seeds')!=list(SEEDS) or d.get('all_candidate_seeds_unused') is not True or d.get('collisions')!=[]: raise ValueError('fresh audit panel drift')
    if d.get('historical_science_used_for_seed_selection') is not False or d.get('simulation_runs_during_audit')!=0: raise ValueError('fresh audit read science or executed world')
    return d

def _parent()->None:
    p=PROJECT/'studies/heredity_transport_funnel_result_review_v1/review.json'
    if file_sha256(p)!=PARENT_REVIEW_FILE_SHA256: raise ValueError('parent review file drift')
    d=json.loads(p.read_text())
    if d.get('review_canonical_sha256')!=PARENT_REVIEW_CANONICAL_SHA256: raise ValueError('parent review canonical drift')

def build_target(project:Path=PROJECT)->dict[str,Any]:
    audit=_fresh(); _parent()
    unsigned={
      'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION',
      'parent_experiment_id':'REVIEW_FRESH_HERITABLE_SPATIAL_TRANSPORT_FUNNEL_RESULT','runtime_version':'0.276.0',
      'fresh_source_panel':{'selected_family':'409xxx','seeds':list(SEEDS),'source_count':len(SEEDS),'fresh_seed_audit_file_sha256':FRESH_AUDIT_SHA256,
                            'outcome_independent':True,'source_replacement':False,'adaptive_extension':False,'run_until_k':False},
      'baseline_context':{'config':'configs/mvp_small.json','world_override':{'initial_entities':24,'max_entities':64},'grid':[64,64],'periodic':True,
                          'thought_event_capacity_per_subject':64,'thought_event_retention_ticks':48,
                          'runtime_reproduction_genetic_exchange_schema':PAIRING_DISABLED_SCHEMA,
                          'reproduction_capacity_arbitration':'stateless-random-v1','population_cap_retuning':False,'reproduction_retuning':False,
                          'movement_or_birth_placement_retuning':False,'density_or_geometry_retuning':False},
      'observer_contract':{
        'resolve_wrapper':'study-local wrapper calls original DeterministicActionConflictResolver.resolve and returns exact original ActionResolutionPlan',
        'capacity_order_wrapper':'study-local wrapper calls original order_reproduction_candidates and records exact candidate input/output order',
        'local_contact_source':'resolver ActionResolutionSnapshot active/cells/stable identities',
        'prospective_pairing_schema':PAIRING_ENABLED_SCHEMA,'production_pairing_transform':'src/se/runtime/reproduction_pairing.py::apply_reproduction_genetic_exchange',
        'prospective_pairing_returned_to_runtime':False,'runtime_genetic_parentage_writes':0,'runtime_changes':0,'ecology_changes':0,
        'lineage_affects_any_decision':False,'lineage_role':'DESCRIPTIVE_SIDECAR_ONLY',
      },
      'measurement_contract':{
        'all_local_pair_stages':['LOCAL_CONTACT','BOTH_REPRODUCTION_ELIGIBLE','BOTH_FINAL_REPRODUCE_INTENT','BOTH_VALID_CAPACITY_CANDIDATE','BOTH_ACCEPTED_AFTER_CAPACITY','CANONICAL_RECIPROCAL_PAIR'],
        'per_tick_fields':['active_count','free_slot_count','final_reproduce_intent_count','valid_capacity_candidate_count','accepted_birth_request_count','capacity_binding','capacity_rejected_candidate_count','all_local_pair_stage_counts','descriptive_same_cross_lineage_stage_counts'],
        'both_final_intent_pair_detail':['stable_entity_subject_ids','eligibility_flags','candidate_flags','production_capacity_ranks','candidate_count','free_slot_count','accepted_flags','body_direct_contrast','subject_vm_full_structural_direct_contrast','same_legacy_lineage_descriptive'],
        'expected_body_genotype_width':EXPECTED_BODY_GENOTYPE_WIDTH,'expected_subject_vm_structural_width':EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH,
        'learned_dynamic_state_excluded_from_subject_vm_contrast':True,
      },
      'classification_contract':{'descriptive_cross_lineage_farthest_stage':[STAGE_NO_CONTACT,STAGE_CONTACT,STAGE_ELIGIBLE,STAGE_INTENT,STAGE_CANDIDATE,STAGE_ACCEPTED,STAGE_CANONICAL],
                                 'posthoc_adequacy_threshold':False,'nonzero_does_not_mean_adequate':True,'all_statuses_route_to':NEXT_REVIEW,
                                 'automatic_mechanism_change':False,'fitness_effect_test':False,'selection_qualification':False,'V7_authorized':False},
      'panel_contract':{'ticks_per_source':TICKS,'maximum_total_world_steps':MAXIMUM_TOTAL_WORLD_STEPS,'one_world_per_source':True,'branch_worlds':0,'dense_auxiliary':False,
                        'source_replacement':False,'adaptive_extension':False,'run_until_k':False,'posthoc_adequacy_threshold':False},
      'execution_contract':{'result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'single_use_result_root':True,
                            'single_use_seed_final_dirs':True,'partial_prefix':'_partial_seed_','final_prefix':'seed_','source_process_isolation':True,
                            'max_workers_allowed':[0,16],'worker_count_scientific_identity':False,'runner_scientific_assessment':False,
                            'independent_raw_only_assessment':True,'automatic_resume_rerun_overwrite':False},
      'preregistration_execution_audit':{'simulation_runs':0,'simulation_step_calls':0,'fresh_worlds_executed':0,'future_result_root_created':False},
      'claim_boundary':'Fresh fixed-budget observer-only local reproduction acceptance co-occurrence funnel preregistration. It does not execute 409xxx, change population/reproduction/capacity/pairing/movement/ecology, define adequacy, test fitness, authorize pair-aware capacity/queue/one-child/search/mutation/dispersal/ownership changes, or qualify Selection/V7.',
      'source_identity':[{'path':rel,'sha256':file_sha256(project/rel)} for rel in source_paths()],
    }
    if not unsigned['execution_contract']['result_root_absent_at_freeze']: raise FileExistsError('future result root already exists')
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}

def verify_target(target:Path, project:Path=PROJECT)->dict[str,Any]:
    d=json.loads(target.read_text()); c=d.get('canonical_sha256')
    if d.get('schema')!=TARGET_SCHEMA or d.get('study_id')!=STUDY_ID: raise ValueError('target schema/study drift')
    if canonical_sha256({k:v for k,v in d.items() if k!='canonical_sha256'})!=c: raise ValueError('target canonical drift')
    if d['fresh_source_panel']['seeds']!=list(SEEDS) or d['panel_contract']['maximum_total_world_steps']!=MAXIMUM_TOTAL_WORLD_STEPS: raise ValueError('target panel drift')
    if d['classification_contract']['posthoc_adequacy_threshold'] is not False: raise ValueError('posthoc adequacy forbidden')
    for item in d['source_identity']:
        p=project/item['path']
        if not p.is_file() or file_sha256(p)!=item['sha256']: raise ValueError(f"target source identity mismatch: {item['path']}")
    return {'target_sha256':c,'source_count':len(SEEDS),'source_identity_count':len(d['source_identity']),'ticks_per_source':TICKS,'maximum_total_world_steps':MAXIMUM_TOTAL_WORLD_STEPS,'result_root':d['execution_contract']['result_root']}

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    w=sub.add_parser('write-target'); w.add_argument('--output',type=Path,required=True)
    v=sub.add_parser('verify-target'); v.add_argument('--target',type=Path,required=True)
    a=ap.parse_args()
    if a.cmd=='write-target':
        if a.output.exists(): raise FileExistsError('target exists; immutable write refused')
        d=build_target(); a.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'target_sha256':d['canonical_sha256'],'target_file_sha256':file_sha256(a.output),'source_identity_count':len(d['source_identity']),'result_root_absent_at_freeze':d['execution_contract']['result_root_absent_at_freeze']}))
    else: print(json.dumps(verify_target(a.target)))
