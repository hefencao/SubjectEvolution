from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
STUDY_ID='COGNITION_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC_V1'
TARGET_SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-diagnostic-target-v1'
SEED_RESULT_SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-diagnostic-seed-result-v1'
EXECUTION_SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-diagnostic-execution-v1'
ASSESSMENT_SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-diagnostic-assessment-v1'
SEEDS=tuple(range(428101,428133));SOURCE_COUNT=32;WORLD_STEPS=256;MAX_WORLD_STEPS=8192
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1')
LOG_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1_logs')
FAMILIES=('entity','relation','item','action','argument','query')
FAMILY_STAGES=('structural','executed','nonzero','positive','exact_one')
ACTION_STAGES=('all_sources','structural','executed','nonzero','positive','exact_one','candidate_emitted')
SOURCE_PATHS=(
 'docs/迭代/v0.596_generic_subject_vm_operation_token_candidate_time_coactivation_fresh_diagnostic_information_value_source-first审查.md',
 'docs/迭代/v0.597_generic_subject_vm_operation_token_candidate_time_coactivation_diagnostic预注册.md',
 'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_observer_preflight_v1/preflight.py',
 'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_recorder_preflight_v1/preflight.py',
 'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_recorder_preflight_v1/preflight.json',
 'studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/pipeline.py',
 'src/se/runtime/sim.py','src/se/subject_vm/runtime.py','src/se/subject_vm/activation.py','src/se/subject_vm/action_candidate.py','src/se/subject_vm/profiles.py','src/se/subject_vm/lifecycle.py',
 'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/fresh_identity_audit.json','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/pipeline.py','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/recorder.py','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/contract.py','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/run_panel.py','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/independent_assessment.py','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/test_contract.py','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/README.md','studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/LOCAL_RUN_COMMANDS.md')
def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def unsigned_target()->dict[str,Any]:
 a=json.loads((STUDY/'fresh_identity_audit.json').read_text())
 return {'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'seeds':list(SEEDS),'source_count':SOURCE_COUNT,'world_steps_per_source':WORLD_STEPS,'maximum_total_world_steps':MAX_WORLD_STEPS,'standing_generations':3,'standing_owner_probability':0.75,'ecological_owner_probability':0.01,'input_width':462,'trace_width':24,'ordinary_world_no_bearing_intervention':True,'topology_physical_cost_enabled':True,'recording_only':True,'arm_count':1,'families':list(FAMILIES),'family_stages':list(FAMILY_STAGES),'action_primary_chain':list(ACTION_STAGES),'family_loss_rule':'per family largest adjacent source-support drop across structural→executed→nonzero→positive→exact_one; earliest tie','action_loss_rule':'largest adjacent source-support drop across all_sources→structural→executed→nonzero→positive→exact_one→candidate_emitted; earliest tie','coexpression_pairs':['action_entity','action_argument','action_relation','action_item'],'coexpression_rule':'compare sources with both families positive anywhere against sources with same-activation positive coexpression; no pooling across partner families','no_pass_fail_threshold':True,'zero_is_complete_result':True,'row_totals_secondary_to_source_support':True,'standing_identity':{'entity_range':a['standing_entity_id_range'],'subject_range':a['standing_subject_id_range'],'mapping':'source_index*72+(generation-1)*24+row'},'fresh_identity_audit_file_sha256':fsha(STUDY/'fresh_identity_audit.json'),'result_root':str(RESULT_ROOT),'log_root':str(LOG_ROOT),'run_until_positive':False,'source_replacement':False,'window_extension':False,'parameter_changes':False,'raw_classifies_stage_loss':False,'raw_persists_full_node_tape':False,'raw_persists_stable_ids':False,'scientific_assessment_separate':True,'selection_qualification':False,'V7_authorized':False,'source_identity':[{'path':p,'sha256':fsha(PROJECT/p)} for p in SOURCE_PATHS]}
def write_target(path:Path)->dict[str,Any]:
 if path.exists():raise FileExistsError('target immutable')
 u=unsigned_target();t={**u,'canonical_sha256':csha(u)};path.write_text(json.dumps(t,ensure_ascii=False,indent=2)+'\n');return t
def verify_target(path:Path)->dict[str,Any]:
 d=json.loads(path.read_text());u={k:v for k,v in d.items() if k!='canonical_sha256'}
 if d.get('schema')!=TARGET_SCHEMA or csha(u)!=d.get('canonical_sha256'):raise ValueError('target canonical drift')
 if d['seeds']!=list(SEEDS) or d['source_count']!=32 or d['world_steps_per_source']!=256 or d['maximum_total_world_steps']!=8192:raise ValueError('target budget drift')
 if not d['ordinary_world_no_bearing_intervention'] or d['raw_classifies_stage_loss'] or d['raw_persists_full_node_tape']:raise ValueError('target observation boundary drift')
 if d['result_root']!=str(RESULT_ROOT) or d['log_root']!=str(LOG_ROOT):raise ValueError('target root drift')
 for row in d['source_identity']:
  if fsha(PROJECT/row['path'])!=row['sha256']:raise ValueError(f"source identity drift: {row['path']}")
 return {'target_sha256':d['canonical_sha256'],'target_file_sha256':fsha(path),'source_identity_count':len(d['source_identity'])}
