from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2]; STUDY=Path(__file__).resolve().parent
STUDY_ID='HERITABLE_SPATIAL_TRANSPORT_FUNNEL_V1'
TARGET_SCHEMA='subjectevolution-heritable-spatial-transport-funnel-target-v1'
SEED_RESULT_SCHEMA='subjectevolution-heritable-spatial-transport-funnel-seed-result-v1'
EXECUTION_SCHEMA='subjectevolution-heritable-spatial-transport-funnel-execution-v1'
ASSESSMENT_SCHEMA='subjectevolution-heritable-spatial-transport-funnel-assessment-v1'
SEEDS=tuple(range(408101,408133)); TICKS=1024; MAXIMUM_TOTAL_WORLD_STEPS=len(SEEDS)*TICKS
EXPECTED_BODY_GENOTYPE_WIDTH=136; EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH=608
PAIRING_DISABLED_SCHEMA='disabled'; PAIRING_ENABLED_SCHEMA='local-reciprocal-accepted-reproduce-hash-greedy-v1'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_spatial_transport_funnel_v1')
FRESH_AUDIT_SHA256='3c814b10b90400caf7ec2af9820432872c274a6c5e223bfa96433c6987c59bc1'
PARENT_REVIEW_CANONICAL_SHA256='3fa94a0bdafbef2b64e30ae0b50833de17412d8453db9e0754bace5206478e8c'
PARENT_REVIEW_FILE_SHA256='5395e40c3b22700660699f61df0b65d7693734dd2b6930f0a09b7769883d7221'
NO_CROSS_CONTACT='NO_DESCRIPTIVE_CROSS_LINEAGE_RADIUS1_CONTACT_FIXED_PANEL'
CROSS_CONTACT_NO_ACCEPTED='CROSS_LINEAGE_RADIUS1_CONTACT_PRESENT_NO_ACCEPTED_REPRODUCER_EDGE'
CROSS_ACCEPTED_NO_CANONICAL='CROSS_LINEAGE_ACCEPTED_REPRODUCER_EDGE_PRESENT_NO_CANONICAL_PAIR'
CROSS_CANONICAL_NO_SVM='CROSS_LINEAGE_CANONICAL_PAIR_PRESENT_NO_SUBJECTVM_STRUCTURAL_CONTRAST'
CROSS_CANONICAL_WITH_SVM='CROSS_LINEAGE_CANONICAL_PAIR_WITH_SUBJECTVM_STRUCTURAL_CONTRAST_OBSERVED'
NEXT_REVIEW='REVIEW_FRESH_HERITABLE_SPATIAL_TRANSPORT_FUNNEL_RESULT'

def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()

def classify_funnel(*,cross_contact_count:int,cross_accepted_edge_count:int,cross_canonical_pair_count:int,cross_canonical_subject_vm_nonzero_count:int)->dict[str,Any]:
    values=[int(cross_contact_count),int(cross_accepted_edge_count),int(cross_canonical_pair_count),int(cross_canonical_subject_vm_nonzero_count)]
    if any(v<0 for v in values): raise ValueError('funnel counts must be non-negative')
    contact,accepted,canonical,svm=values
    if accepted>contact or canonical>accepted or svm>canonical: raise ValueError('funnel counts violate subset ordering')
    if contact==0: status=NO_CROSS_CONTACT
    elif accepted==0: status=CROSS_CONTACT_NO_ACCEPTED
    elif canonical==0: status=CROSS_ACCEPTED_NO_CANONICAL
    elif svm==0: status=CROSS_CANONICAL_NO_SVM
    else: status=CROSS_CANONICAL_WITH_SVM
    return {'status':status,'descriptive_cross_lineage_radius1_contact_count':contact,'descriptive_cross_lineage_local_accepted_reproducer_edge_count':accepted,'descriptive_cross_lineage_canonical_pair_count':canonical,'cross_lineage_canonical_subject_vm_nonzero_pair_count':svm,'adequacy_threshold':None,'adequacy_claim':False,'fitness_effect_claim':False,'automatic_mechanism_change':False,'selection_qualification':False,'V7_authorized':False,'next_component':NEXT_REVIEW}

def _source_paths()->tuple[str,...]:
    base='studies/heredity_spatial_transport_funnel_v1'
    return (
      'docs/迭代/v0.484_direct_heritable_contrast_supply_result_source-first审查.md',
      'docs/迭代/v0.485_fresh_heritable_spatial_transport_funnel预注册.md',
      'studies/heredity_direct_contrast_supply_result_review_v1/review.json',
      'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
      f'{base}/README.md',f'{base}/LOCAL_RUN_COMMANDS.md',f'{base}/study.json',f'{base}/fresh_seed_audit.json',f'{base}/contract.py',f'{base}/run_audit.py',f'{base}/independent_assessment.py',f'{base}/test_contract.py',
      'configs/mvp_small.json','src/se/cfg.py','src/se/evolution/lifecycle.py','src/se/env/spatial.py','src/se/runtime/birth_runtime.py','src/se/runtime/reproduction_pairing.py','src/se/runtime/sim.py','src/se/runtime/state.py','src/se/subject_vm/storage.py')

def _load_fresh_audit()->dict[str,Any]:
    p=STUDY/'fresh_seed_audit.json'
    if file_sha256(p)!=FRESH_AUDIT_SHA256: raise ValueError('fresh seed audit identity drift')
    d=json.loads(p.read_text())
    if d.get('status')!='PASS' or d.get('candidate_seeds')!=list(SEEDS) or d.get('selected_family')!='408xxx': raise ValueError('fresh seed audit panel drift')
    if d.get('historical_science_used_for_seed_selection') is not False: raise ValueError('fresh seed selection read scientific outcomes')
    if int(d.get('simulation_runs_during_audit',-1))!=0 or int(d.get('simulation_step_calls_during_audit',-1))!=0: raise ValueError('freshness audit executed Simulation')
    return d

def _verify_parent_review(project:Path)->None:
    p=project/'studies/heredity_direct_contrast_supply_result_review_v1/review.json'
    if file_sha256(p)!=PARENT_REVIEW_FILE_SHA256: raise ValueError('parent review file drift')
    d=json.loads(p.read_text())
    if d.get('review_canonical_sha256')!=PARENT_REVIEW_CANONICAL_SHA256: raise ValueError('parent review canonical drift')

def build_target(project:Path=PROJECT)->dict[str,Any]:
    audit=_load_fresh_audit(); _verify_parent_review(project)
    unsigned={
      'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_FRESH_LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_RESULT','runtime_version':'0.276.0',
      'fresh_source_panel':{'selected_family':'408xxx','seeds':list(SEEDS),'source_count':len(SEEDS),'fresh_seed_audit_file_sha256':FRESH_AUDIT_SHA256,'outcome_independent':True,'source_replacement':False,'adaptive_extension':False,'run_until_k':False},
      'baseline_context':{'config':'configs/mvp_small.json','world_override':{'initial_entities':24,'max_entities':64},'world_size':[256.0,256.0],'grid':[64,64],'periodic':True,'subject_vm_source':'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py::subject_vm_config/randomize_graph_structure','thought_event_capacity_per_subject':64,'thought_event_retention_ticks':48,'runtime_reproduction_genetic_exchange_schema':PAIRING_DISABLED_SCHEMA,'movement_retuning':False,'birth_placement_retuning':False,'environment_or_density_retuning':False,'pairing_radius_retuning':False},
      'observer_contract':{'tick_start_snapshot_owner':'src/se/runtime/sim.py resolver ActionResolutionSnapshot','accepted_birth_owner':'ordinary BirthRequestPlan before genetic-exchange transform','prospective_pairing_schema':PAIRING_ENABLED_SCHEMA,'production_pairing_transform':'src/se/runtime/reproduction_pairing.py::apply_reproduction_genetic_exchange','returns_original_birth_request_plan':True,'preexisting_position_write_owner':'ordinary MOVE world commit only','newborn_position_write_owner':'EntityState.commit_births parent-local placement','runtime_genetic_parentage_writes':0,'runtime_changes':0,'ecology_changes':0,'lineage_reads_affect_decision':False,'genotype_or_subject_vm_reads_affect_pair_selection':False,'fitness_goal_probe_reads':False,'all_fixed_ticks_recorded':True},
      'measurement_contract':{
        'successful_ordinary_move_displacement':'periodic Euclidean pre/post x,y displacement of each tick-start living row; nonzero means realized existing-entity position change under pinned runtime source',
        'successful_ordinary_move_cell_transition':'SpatialIndex cell id differs pre/post on the same tick-start living row',
        'parent_child_birth_displacement':'periodic Euclidean child-parent x,y distance from committed last_birth_allocation rows after world commit',
        'parent_child_birth_cell_offset':'periodic Chebyshev cell distance between physical parent and child after birth commit',
        'radius1_living_contact':'all unordered tick-start living pairs with periodic Chebyshev cell distance <=1',
        'local_accepted_reproducer_edge':'all unordered ordinary accepted reproduction-parent pairs with periodic Chebyshev cell distance <=1 before hash-greedy matching',
        'canonical_pair':'prospective production hash-greedy reciprocal pair, counted once despite two sparse birth overrides',
        'body_metric':'count_nonzero(parent_a_genotype != parent_b_genotype) on canonical pairs only','expected_body_genotype_width':EXPECTED_BODY_GENOTYPE_WIDTH,
        'subject_vm_metric':'sum count_nonzero across SubjectVMStorage.structural_array_names() canonical parent rows','expected_subject_vm_structural_width':EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH,'learned_delta_dynamic_state_excluded':True,
        'legacy_lineage_role':'DESCRIPTIVE_SIDECAR_ONLY','movement_to_contact_temporal_rule':'world-commit movement/birth displacement can affect later tick snapshots; no same-tick causal attribution is asserted'},
      'panel_contract':{'ticks_per_source':TICKS,'maximum_total_world_steps':MAXIMUM_TOTAL_WORLD_STEPS,'one_world_per_source':True,'branch_worlds':0,'dense_auxiliary':False,'source_replacement':False,'adaptive_extension':False,'run_until_k':False,'posthoc_adequacy_threshold':False},
      'classification_contract':{'no_cross_contact':NO_CROSS_CONTACT,'cross_contact_no_accepted_edge':CROSS_CONTACT_NO_ACCEPTED,'cross_accepted_edge_no_canonical_pair':CROSS_ACCEPTED_NO_CANONICAL,'cross_canonical_pair_no_subject_vm_contrast':CROSS_CANONICAL_NO_SVM,'cross_canonical_pair_with_subject_vm_contrast':CROSS_CANONICAL_WITH_SVM,'all_statuses_route_to':NEXT_REVIEW,'adequacy_threshold':None,'automatic_mechanism_change':False,'fitness_effect_test':False,'selection_qualification':False,'V7_authorized':False},
      'execution_contract':{'result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'single_use_result_root':True,'single_use_seed_final_dirs':True,'partial_prefix':'_partial_seed_','final_prefix':'seed_','source_process_isolation':True,'max_workers_allowed':[0,16],'worker_count_scientific_identity':False,'runner_scientific_assessment':False,'independent_raw_only_assessment':True,'automatic_resume_rerun_overwrite':False},
      'preregistration_execution_audit':{'simulation_runs':0,'simulation_step_calls':0,'fresh_worlds_executed':0,'future_result_root_created':False},
      'claim_boundary':'Fresh fixed-budget unchanged-baseline observer-only heritable spatial transport funnel preregistration. It does not execute 408xxx, alter movement/birth/ecology/pairing, define adequacy, test fitness, authorize mutation/dispersal/donor/search/preference/ownership changes, or qualify Selection/V7.',
      'source_identity':[{'path':rel,'sha256':file_sha256(project/rel)} for rel in _source_paths()]}
    if not unsigned['execution_contract']['result_root_absent_at_freeze']: raise FileExistsError('future result root already exists before preregistration freeze')
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}

def verify_target(target:Path,project:Path=PROJECT)->dict[str,Any]:
    d=json.loads(target.read_text())
    if d.get('schema')!=TARGET_SCHEMA or d.get('study_id')!=STUDY_ID: raise ValueError('target schema/study mismatch')
    canonical=d.get('canonical_sha256')
    if canonical_sha256({k:v for k,v in d.items() if k!='canonical_sha256'})!=canonical: raise ValueError('target canonical checksum mismatch')
    if d['fresh_source_panel']['seeds']!=list(SEEDS) or d['panel_contract']['ticks_per_source']!=TICKS or d['panel_contract']['maximum_total_world_steps']!=MAXIMUM_TOTAL_WORLD_STEPS: raise ValueError('target panel drift')
    if d['classification_contract']['adequacy_threshold'] is not None or d['panel_contract']['posthoc_adequacy_threshold'] is not False: raise ValueError('target adequacy drift')
    for item in d['source_identity']:
        p=project/item['path']
        if not p.is_file() or file_sha256(p)!=item['sha256']: raise ValueError(f"target source identity mismatch: {item['path']}")
    return {'target_sha256':canonical,'source_count':len(SEEDS),'source_identity_count':len(d['source_identity']),'ticks_per_source':TICKS,'maximum_total_world_steps':MAXIMUM_TOTAL_WORLD_STEPS,'result_root':d['execution_contract']['result_root']}

def main()->None:
    import argparse
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='command',required=True)
    w=sub.add_parser('write-target'); w.add_argument('--project',type=Path,default=PROJECT); w.add_argument('--output',type=Path,required=True)
    v=sub.add_parser('verify-target'); v.add_argument('--project',type=Path,default=PROJECT); v.add_argument('--target',type=Path,required=True)
    a=ap.parse_args()
    if a.command=='write-target':
        out=a.output.resolve()
        if out.exists(): raise FileExistsError('target already exists; immutable preregistration refuses overwrite')
        d=build_target(a.project.resolve()); out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'target_sha256':d['canonical_sha256'],'target_file_sha256':file_sha256(out),'source_identity_count':len(d['source_identity']),'result_root_absent_at_freeze':d['execution_contract']['result_root_absent_at_freeze']},ensure_ascii=False)); return
    print(json.dumps(verify_target(a.target.resolve(),a.project.resolve()),ensure_ascii=False))
if __name__=='__main__': main()
