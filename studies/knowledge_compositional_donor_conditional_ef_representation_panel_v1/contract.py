from __future__ import annotations
from dataclasses import replace
import hashlib, json
from pathlib import Path
from typing import Any
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import compose_v11_u0_config

HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[1]
TARGET=HERE/'target.json'; SOURCE_SNAPSHOT=HERE/'source_snapshot.npz'; SOURCE_MANIFEST=HERE/'source_snapshot_manifest.json'; BODY_BASELINE=HERE/'body_baseline.npz'; BODY_MANIFEST=HERE/'body_baseline_manifest.json'; FRESH_AUDIT=HERE/'fresh_identity_audit.json'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_conditional_ef_donor_representation_v1')
SOURCE_COUNT=8; H=128; MAX_WORKERS=16
E_TASK_SEEDS=tuple(range(871310001,871310009)); F_TASK_SEEDS=tuple(range(871320001,871320009))
E_READOUT_PER_SOURCE=3; F_READOUT_PER_SOURCE=18
TRAINING_STEP_BUDGET=SOURCE_COUNT*2*H; READOUT_STEP_BUDGET=SOURCE_COUNT*(E_READOUT_PER_SOURCE+F_READOUT_PER_SOURCE); TOTAL_STEP_BUDGET=TRAINING_STEP_BUDGET+READOUT_STEP_BUDGET
E_LAYOUT={'donor_row':0,'training_rows':[2],'heldout_rows':[3]}; F_LAYOUT={'donor_row':1,'training_rows':[4,5,6,7],'heldout_rows':[8,9,10,11]}; LOCAL_BODY_SUBJECT_BASE=1_000_000_000; INITIAL_ENTITIES=64; MAX_ENTITIES=128
OUTCOMES=('D0R_HELDOUT_READOUT_NOT_EVALUABLE','D0P_PREEXISTING_HELDOUT_COMPETENCE','D0A_EXPERIENCE_NOT_IDENTIFYING','D0B_IDENTIFYING_EXPERIENCE_NO_LEARNING_WRITE','D0C_IDENTIFYING_WRITE_NO_CAUSAL_HELDOUT_COMPETENCE','D1_COMPETENCE_WITHOUT_COMPETENCE_LINKED_CARRIER','D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T')
TARGET_SCHEMA='se-knowledge-conditional-ef-donor-representation-target-v1'; RAW_UNIT_SCHEMA='se-knowledge-conditional-ef-donor-representation-raw-unit-v1'; PANEL_SCHEMA='se-knowledge-conditional-ef-donor-representation-raw-panel-v1'; ASSESSMENT_SCHEMA='se-knowledge-conditional-ef-donor-representation-assessment-v1'

def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:
 h=hashlib.sha256();
 with p.open('rb') as f:
  for c in iter(lambda:f.read(1<<20),b''):h.update(c)
 return h.hexdigest()
def local_entity_id(row:int)->int:return row+1
def local_subject_id(row:int)->int:return LOCAL_BODY_SUBJECT_BASE+2*row
def identity_layout(task:str)->dict[str,Any]:
 l=E_LAYOUT if task=='E' else F_LAYOUT
 return {**l,'donor_entity_id':local_entity_id(l['donor_row']),'donor_subject_id':local_subject_id(l['donor_row']),'training_entity_ids':[local_entity_id(x) for x in l['training_rows']],'training_subject_ids':[local_subject_id(x) for x in l['training_rows']],'heldout_entity_ids':[local_entity_id(x) for x in l['heldout_rows']],'heldout_subject_ids':[local_subject_id(x) for x in l['heldout_rows']]}
def assignment(o:int)->dict[str,int]:
 block,within=divmod(o,4); return {'source_ordinal':o,'E_hidden_X':within,'F_hidden_Y':(within+block)%4,'F_raw_coordinate':(within+2*block+1)%4}
def readout_keys(o:int,task:str)->list[str]:
 seed=E_TASK_SEEDS[o] if task=='E' else F_TASK_SEEDS[o]; p=f'{seed}:{task}:source{o:03d}'
 if task=='E': return [f'{p}:pre',f'{p}:post:intact',f'{p}:post:cut']
 y=assignment(o)['F_hidden_Y']; zs=[i for i in range(4) if i!=y]; return [f'{p}:pre:z{z}:o{k}' for z in zs for k in (0,1)]+[f'{p}:post:z{z}:o{k}:{arm}' for z in zs for k in (0,1) for arm in ('intact','cut')]
def task_units()->list[dict[str,Any]]:
 m=json.loads(SOURCE_MANIFEST.read_text()); out=[]
 for o,d in enumerate(m['source_descriptors']):
  for task,seeds in (('E',E_TASK_SEEDS),('F',F_TASK_SEEDS)):
   out.append({'source_ordinal':o,'source_descriptor':d,'task':task,'task_seed':seeds[o],'body_baseline_ordinal':o,'identity_namespace':f'task-seed:{seeds[o]}','identity_layout':identity_layout(task),'hidden_assignment':assignment(o),'readout_keys':readout_keys(o,task)})
 return out
def task_config(seed:int):
 base=compose_v11_u0_config(); return replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=seed,ticks=H+64,metrics_period=H+65,checkpoint_period=H+65),subject_vm=v0862._cfg())
def source_paths()->tuple[str,...]:
 b='studies/knowledge_compositional_donor_conditional_ef_representation_panel_v1'
 return (f'{b}/contract.py',f'{b}/run_panel.py',f'{b}/assessor.py',f'{b}/preexec.py',f'{b}/freeze_assets.py',f'{b}/source_snapshot.npz',f'{b}/source_snapshot_manifest.json',f'{b}/body_baseline.npz',f'{b}/body_baseline_manifest.json',f'{b}/fresh_identity_audit.json','studies/knowledge_compositional_donor_conditional_ef_panel_prereg_review_v1/review.json','studies/knowledge_compositional_donor_conditional_ef_panel_prereg_review_v1/fresh_identity_audit.json','studies/knowledge_compositional_donor_conditional_ef_representation_apparatus_v1/preflight.json','studies/knowledge_compositional_donor_multi_hit_u0_formal_v1/run_panel.py','studies/knowledge_compositional_donor_source_health_apparatus_preflight_v1/preflight.py','studies/knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1/smoke.py','studies/knowledge_compositional_donor_full_share_learning_colocation_envelope_v1/preflight.py','studies/knowledge_compositional_donor_source_health_world_training_runner_preflight_v1/preflight.py','src/se/runtime/sim.py','src/se/subject_vm/runtime.py','src/se/subject_vm/activation.py','src/se/subject_vm/storage.py','src/se/subject_vm/feedback_plasticity.py','src/se/policy.py')
def build_target()->dict[str,Any]:
 sm=json.loads(SOURCE_MANIFEST.read_text()); bm=json.loads(BODY_MANIFEST.read_text()); fa=json.loads(FRESH_AUDIT.read_text()); units=task_units(); sched=[assignment(i) for i in range(SOURCE_COUNT)]
 unsigned={'schema':TARGET_SCHEMA,'evidence_class':'SOURCE_CONDITIONED_PREREGISTRATION','question':'Given eight exact current-full-support sources, can ordinary E/F identifying experience create learned-delta-causal heldout responsibility and a competence-linked ordinary 24D carrier?','source':{'count':SOURCE_COUNT,'source_conditioned':True,'natural_prevalence_claim':False,'descriptors':sm['source_descriptors'],'snapshot_file_sha256':sm['snapshot_file_sha256'],'snapshot_canonical_sha256':sm['canonical_sha256'],'acquired_state_included':False},'fresh_identity_audit':fa,'body_baseline':{'file_sha256':bm['body_file_sha256'],'canonical_sha256':bm['canonical_sha256'],'paired_rows':list(range(8)),'E_F_same_body_per_source':True,'identity_fields_excluded':bm['excluded_identity_fields']},'task_contract':{'units':16,'E_task_seeds':list(E_TASK_SEEDS),'F_task_seeds':list(F_TASK_SEEDS),'E_layout':identity_layout('E'),'F_layout':identity_layout('F'),'task_units_sha256':canonical_sha256(units),'hidden_schedule':sched,'H':H,'ordinary_parameterized_SHARE_only':True,'ordinary_feedback_plasticity_only':True,'no_forced_action_candidate_or_working_set':True,'no_correct_choice_teacher':True},'readout':{'E_steps_per_source':3,'F_steps_per_source':18,'readout_keys_sha256':canonical_sha256([u['readout_keys'] for u in units]),'post_intact_cut_common_random_context':True,'paired_observation_surface_exact_required':True,'max_world_actions_per_clone':1,'readout_feedback_writes':False},'typed_outcomes_in_precedence_order':list(OUTCOMES),'primary_estimand':{'E':'full 8-source seven-way typed histogram','F':'full 8-source seven-way typed histogram','D0R_retained':True,'numeric_support_floor':None,'conditional_counts_descriptive_only':True},'budget':{'training_step_calls':TRAINING_STEP_BUDGET,'readout_step_calls':READOUT_STEP_BUDGET,'total_logical_task_step_calls':TOTAL_STEP_BUDGET,'max_workers':MAX_WORKERS},'execution_contract':{'single_use_external_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'root_creation_consumes_namespace':True,'resume_forbidden':True,'retry_forbidden':True,'seed_replacement_forbidden':True,'source_replacement_forbidden':True,'horizon_extension_forbidden':True,'raw_runner_no_D_classification':True,'independent_assessor_required':True,'run_only_after_clean_prereg_commit':True},'mechanism_boundary':{'resource_v11':True,'ordinary86D':True,'current_full_support':True,'NGLK':False,'GenomeOrganization':False,'legacy_Knowledge_assistance':False,'operation_ABI_change':False,'transfer_G_fitness_Selection':False},'source_identity':[{'path':p,'sha256':file_sha256(PROJECT/p)} for p in source_paths()],'claim_boundary':'Source-conditioned donor representation panel only. Positive D2 would establish learned-delta-causal heldout responsibility plus a learned-dependent ordinary carrier in these exact eight sources; it would not establish natural prevalence, receiver-portable semantics, transfer, G, fitness, Selection or V7.'}
 unsigned['runner_sha256']=next(x['sha256'] for x in unsigned['source_identity'] if x['path'].endswith('/run_panel.py') and 'conditional_ef' in x['path']); unsigned['assessor_sha256']=next(x['sha256'] for x in unsigned['source_identity'] if x['path'].endswith('/assessor.py')); return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(require_result_root_absent:bool=True)->dict[str,Any]:
 d=json.loads(TARGET.read_text()); u={k:v for k,v in d.items() if k!='canonical_sha256'}
 if canonical_sha256(u)!=d.get('canonical_sha256'):raise ValueError('target canonical drift')
 if d['source']['count']!=8 or d['budget']['total_logical_task_step_calls']!=2216:raise ValueError('target budget/denominator drift')
 if d['typed_outcomes_in_precedence_order']!=list(OUTCOMES):raise ValueError('D taxonomy drift')
 for x in d['source_identity']:
  if not (PROJECT/x['path']).is_file() or file_sha256(PROJECT/x['path'])!=x['sha256']:raise ValueError(f"source drift:{x['path']}")
 if require_result_root_absent and RESULT_ROOT.exists():raise ValueError('single-use result root already consumed')
 return {'canonical_sha256':d['canonical_sha256'],'source_count':8,'task_units':16,'total_step_budget':2216,'result_root_absent':not RESULT_ROOT.exists()}
