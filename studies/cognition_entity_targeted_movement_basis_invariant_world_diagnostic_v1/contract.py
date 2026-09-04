from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any

PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
STUDY_ID='COGNITION_ENTITY_TARGETED_MOVEMENT_BASIS_INVARIANT_WORLD_DIAGNOSTIC_V1'
TARGET_SCHEMA='se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-target-v1'
SEED_RESULT_SCHEMA='se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-seed-result-v1'
EXECUTION_SCHEMA='se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-execution-v1'
ASSESSMENT_SCHEMA='se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-assessment-v1'
SEEDS=tuple(range(426101,426133));SOURCE_COUNT=32;WORLD_STEPS=1024;MAX_WORLD_STEPS=32768;SAMPLE_LIMIT=24;MAX_ENDPOINTS=768
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1')
LOG_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1_logs')
BREADTH_METRICS={'move_social_candidate':'move_social_candidate','external_reference_supply':'move_social_external_reference_any','graph_external_selection':'move_social_single_external_selection','same_record_external_selection_present':'move_social_single_external_selected_present','direct_external_bound':'move_social_direct_external_bound','external_bound_all_routes':'move_social_external_bound'}
CURRENTNESS_METRICS={'external_bound_current_prebind':'move_social_external_bound_current','external_bound_retained_prebind':'move_social_external_bound_retained_only','external_requested':'movement_requested_external','external_current_observed':'movement_current_observed_external','external_valid':'movement_valid_external'}
BREADTH_RULE='Among sources with any MOVE_SOCIAL candidate, compare source support for same-record external working-set reference supply vs graph exact-one external-slot selection. Lower support is the scarcer breadth dimension; equal support is a tie.'
BREADTH_SCOPE='Supply-vs-selection primary compares the direct entity-reference-port factors only; ObjectiveItem continuation and other external binding routes are reported separately and cannot redefine or rescue the breadth classification.'
SOURCE_PATHS=(
 'docs/迭代/v0.587_current-observed_entity_targeted_move_social_basis_invariant_world_diagnostic_preregistration_source-first审查.md',
 'docs/迭代/v0.588_current-observed_entity_targeted_move_social_basis_invariant_world_diagnostic预注册.md',
 'studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_pipeline_preflight_v1/preflight.json',
 'studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/recorder.py',
 'src/se/runtime/entity_targeted_movement.py','src/se/intents.py','src/se/runtime/sim.py','src/se/subject_vm/profiles.py','src/se/subject_vm/lifecycle.py','src/se/subject_vm/activation.py','src/se/experiments/subject_vm_feedback_mixing_standing_variation.py',
 'studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/fresh_identity_audit.json','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/repaired_bearing_cut.py','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/pipeline.py','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/contract.py','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/run_panel.py','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/independent_assessment.py','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/test_contract.py','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/README.md','studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/LOCAL_RUN_COMMANDS.md')
def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def unsigned_target()->dict[str,Any]:
 audit=json.loads((STUDY/'fresh_identity_audit.json').read_text())
 return {'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'seeds':list(SEEDS),'source_count':SOURCE_COUNT,'world_steps_per_source':WORLD_STEPS,'maximum_total_world_steps':MAX_WORLD_STEPS,'standing_generations':3,'standing_owner_probability':0.75,'ecological_owner_probability':0.01,'input_width':462,'trace_width':24,'topology_physical_cost_enabled':True,'recording_only':True,'arm_count':1,'breadth_metrics':BREADTH_METRICS,'breadth_factor_rule':BREADTH_RULE,'breadth_tie_rule':'explicit tie; no arbitrary winner','breadth_factor_scope':BREADTH_SCOPE,'currentness_metrics':CURRENTNESS_METRICS,'reference_age_bucket_count':24,'basis_invariant_sidecar':{'sample_limit_per_source':SAMPLE_LIMIT,'maximum_panel_endpoints':MAX_ENDPOINTS,'sampling':'sha256(source_seed|stable_entity_id) first24 final-alive; all if fewer','carrier_shape':[4,192],'horizon_ticks':8,'full_trace_width':24,'support':'rank>=1','pass_fail_threshold':None,'cannot_redefine_primary':True},'standing_identity':{'entity_range':audit['standing_entity_id_range'],'subject_range':audit['standing_subject_id_range'],'mapping':'source_index*72+(generation-1)*24+row'},'fresh_identity_audit_file_sha256':fsha(STUDY/'fresh_identity_audit.json'),'result_root':str(RESULT_ROOT),'log_root':str(LOG_ROOT),'run_until_positive':False,'source_replacement':False,'window_extension':False,'parameter_changes':False,'raw_computes_basis_rank':False,'raw_scientific_assessment_performed':False,'contact_effect_requalification':False,'selection_qualification':False,'V7_authorized':False,'source_identity':[{'path':p,'sha256':fsha(PROJECT/p)} for p in SOURCE_PATHS]}
def write_target(path:Path)->dict[str,Any]:
 if path.exists():raise FileExistsError('target immutable')
 u=unsigned_target();t={**u,'canonical_sha256':csha(u)};path.write_text(json.dumps(t,ensure_ascii=False,indent=2)+'\n');return t
def verify_target(path:Path)->dict[str,Any]:
 d=json.loads(path.read_text());digest=d.get('canonical_sha256');u={k:v for k,v in d.items() if k!='canonical_sha256'}
 if d.get('schema')!=TARGET_SCHEMA or csha(u)!=digest:raise ValueError('target canonical drift')
 if d['seeds']!=list(SEEDS) or d['source_count']!=32 or d['world_steps_per_source']!=1024 or d['maximum_total_world_steps']!=32768:raise ValueError('target budget drift')
 if d['basis_invariant_sidecar']['carrier_shape']!=[4,192] or d['raw_computes_basis_rank'] is not False:raise ValueError('target sidecar/raw drift')
 if d['result_root']!=str(RESULT_ROOT) or d['log_root']!=str(LOG_ROOT):raise ValueError('target root drift')
 for row in d['source_identity']:
  if fsha(PROJECT/row['path'])!=row['sha256']:raise ValueError(f"source identity drift: {row['path']}")
 return {'target_sha256':digest,'target_file_sha256':fsha(path),'source_identity_count':len(d['source_identity'])}
