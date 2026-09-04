from __future__ import annotations
import hashlib,importlib.util,json
from pathlib import Path
from typing import Any
import numpy as np

STUDY=Path(__file__).resolve().parent;PROJECT=STUDY.parents[1]
STUDY_ID='SUBJECT-NN-EVOLVED-STRUCTURE-INPUT-TRACE-CAUSAL-TRANSFER-V1'
TARGET_SCHEMA='se-subject-vm-evolved-structure-input-trace-causal-transfer-target-v1'
RAW_SCHEMA='se-subject-vm-evolved-structure-input-trace-causal-transfer-raw-v1'
ASSESSMENT_SCHEMA='se-subject-vm-evolved-structure-input-trace-causal-transfer-assessment-v1'
SOURCE_SEEDS=tuple(range(424101,424133));SOURCE_COUNT=32;LINEAGES_PER_SOURCE=24
SOURCE_BUDGETS=tuple([53]*12+[52]*20);TOTAL_BIRTHS=sum(SOURCE_BUDGETS);ENDPOINT_COUNT=SOURCE_COUNT*LINEAGES_PER_SOURCE
FOUNDER_ENTITY_BASE=424400001;FOUNDER_SUBJECT_BASE=424500001;DESC_ENTITY_BASE=424600001;DESC_SUBJECT_BASE=424700001
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_evolved_structure_input_trace_causal_transfer_v1')

def _load(name:str,rel:str):
 p=PROJECT/rel;spec=importlib.util.spec_from_file_location(name,p);assert spec and spec.loader;m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
BASE=_load('v0565_base','studies/cognition_subject_vm_input_binding_operation_ecological_source_health_v1/contract.py')
REPLAY=_load('v0571_replay','studies/cognition_subject_vm_evolved_structure_functional_replay_recorder_preflight_v1/preflight.py')

def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def source_index(seed:int)->int:
 if seed not in SOURCE_SEEDS:raise ValueError('seed outside frozen family')
 return seed-SOURCE_SEEDS[0]
def source_budget(seed:int)->int:return SOURCE_BUDGETS[source_index(seed)]
def founder_identity(seed:int,lineage:int)->tuple[int,int]:
 if not 0<=lineage<LINEAGES_PER_SOURCE:raise ValueError('lineage out of range')
 o=source_index(seed)*LINEAGES_PER_SOURCE+lineage;return FOUNDER_ENTITY_BASE+o,FOUNDER_SUBJECT_BASE+o
def source_global_offset(seed:int)->int:return sum(SOURCE_BUDGETS[:source_index(seed)])
def descendant_identity(seed:int,local:int)->tuple[int,int]:
 if not 0<=local<source_budget(seed):raise ValueError('opportunity out of range')
 o=source_global_offset(seed)+local;return DESC_ENTITY_BASE+o,DESC_SUBJECT_BASE+o
def lineage_for_opportunity(i:int)->int:return i%LINEAGES_PER_SOURCE
def generation_for_opportunity(i:int)->int:return i//LINEAGES_PER_SOURCE+1

def founder_runtime(seed:int,lineage:int):
 eid,sid=founder_identity(seed,lineage);return BASE._carrier_runtime(entity_id=eid,subject_id=sid)
def execute_source(seed:int)->tuple[dict[str,Any],bytes,dict[str,np.ndarray]]:
 runtimes=[founder_runtime(seed,l) for l in range(LINEAGES_PER_SOURCE)];records=[]
 for i in range(source_budget(seed)):
  lineage=lineage_for_opportunity(i);eid,sid=descendant_identity(seed,i);rec,runtimes[lineage]=BASE.birth_record(runtimes[lineage],child_entity=eid,child_subject=sid);rec.update({'local_opportunity':i,'lineage':lineage,'generation':generation_for_opportunity(i)});records.append(rec)
 arrays={}
 first=runtimes[0].storage;assert first is not None
 for name in first.structural_array_names():arrays[name]=np.stack([np.asarray(rt.storage.__getattribute__(name)[0]).copy() for rt in runtimes])
 arrays['__owner_entity_id']=np.asarray([rt.storage.owner_entity_id[0] for rt in runtimes],dtype=np.uint64);arrays['__owner_subject_id']=np.asarray([rt.storage.owner_subject_id[0] for rt in runtimes],dtype=np.uint64)
 blob=REPLAY.deterministic_npz_bytes(arrays)
 source={'schema':RAW_SCHEMA,'source_seed':seed,'opportunity_budget':source_budget(seed),'lineages':LINEAGES_PER_SOURCE,'all_opportunities_executed':len(records)==source_budget(seed),'records':records,'records_digest':canonical_sha256(records),'endpoint_generations':[generation_for_opportunity(i) for i in range(source_budget(seed)-LINEAGES_PER_SOURCE,source_budget(seed))] if False else [max(r['generation'] for r in records if r['lineage']==l) for l in range(LINEAGES_PER_SOURCE)],'snapshot_file':f'snapshots/source_{seed}.npz','snapshot_sha256':hashlib.sha256(blob).hexdigest(),'snapshot_bytes':len(blob),'simulation_runs':0,'simulation_step_calls':0}
 return source,blob,arrays

def target_source_paths()->tuple[str,...]:
 b='studies/cognition_subject_vm_evolved_structure_input_trace_causal_transfer_v1'
 return ('docs/迭代/v0.572_generic_subject_vm_evolved_structure_input_to_trace_causal_transfer预注册.md',f'{b}/README.md',f'{b}/LOCAL_RUN_COMMANDS.md',f'{b}/fresh_identity_audit.json',f'{b}/contract.py',f'{b}/run_panel.py',f'{b}/assessor.py',f'{b}/test_contract.py','docs/迭代/v0.570_generic_subject_vm_evolved_structure_causal_transfer_audit_design_source-first审查.md','docs/迭代/v0.571_generic_subject_vm_evolved_structure_functional_replay_recorder机械预检.md','studies/cognition_subject_vm_evolved_structure_causal_transfer_audit_design_v1/review.json','studies/cognition_subject_vm_evolved_structure_functional_replay_recorder_preflight_v1/preflight.json','studies/cognition_subject_vm_input_binding_operation_ecological_source_health_v1/contract.py','src/se/subject_vm/activation.py','src/se/subject_vm/storage.py','src/se/subject_vm/lifecycle.py','src/se/subject_vm/input_address_mutation.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py','pyproject.toml')
def build_target(*,project:Path=PROJECT)->dict[str,Any]:
 audit=json.loads((STUDY/'fresh_identity_audit.json').read_text());unsigned={'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'PREFLIGHT_GENERIC_SUBJECT_VM_EVOLVED_STRUCTURE_FUNCTIONAL_REPLAY_RECORDER','question':'At the realistic 1676-birth neutral ecological opportunity mass, do endpoint SubjectVM structures exhibit any functional external observed-current→matching entity-reference trace causal transfer under the frozen path-agnostic replay assay?','fresh_identity_audit':audit,'source_seeds':list(SOURCE_SEEDS),'source_count':SOURCE_COUNT,'lineages_per_source':LINEAGES_PER_SOURCE,'source_budgets':list(SOURCE_BUDGETS),'total_fixed_births':TOTAL_BIRTHS,'endpoint_count':ENDPOINT_COUNT,'lineage_contract':{'same_as_v0565_realistic_source_health_geometry':True,'child_replaces_parent_within_lineage':True,'only_structural_state_carried_between_births':True,'all_opportunities_execute':True,'world_fitness_or_selection_used':False,'run_until_positive':False},'raw_contract':{'persist_birth_accounting_records':True,'persist_all_endpoint_structural_snapshots':True,'snapshot_format':'deterministic-compressed-npz-v1','snapshot_files_per_source':1,'structural_arrays':38,'dynamic_or_learned_state_persisted':False,'functional_replay_performed_in_raw':False},'assessment_contract':{'independent_assessor_only':True,'restore_dynamic_state':'fresh-zero','learning_writes':False,'external_input_slots':[1,2,3,4],'matching_trace_ports':[1,2,3,4],'input_intervention':'binary tick0 impulse 0→1','replay_ticks':list(range(8)),'matrix_shape':[4,4],'matrix_entry':'max abs treatment-control trace delta over 8 ticks','diagonal_is_matching_transfer':True,'off_diagonal_reported':True,'primary':'source support for >=1 endpoint with >=1 exact-nonzero diagonal entry','minimum_positive_required':0,'classification':{'0':'FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_NOT_OBSERVED_IN_FIXED_REALISTIC_BUDGET','1..32':'FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_OBSERVED_IN_FIXED_REALISTIC_BUDGET'},'zero_closes_without_widening':True},'claim_boundary':'Fresh neutral evolved-structure functional potential only from zero dynamic state. It does not establish natural usage, MOVE_SOCIAL/contact/fitness benefit, Selection or V7.','execution_contract':{'simulation_runs':0,'simulation_step_calls':0,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'raw_and_assessment_separate':True,'fixed_births':TOTAL_BIRTHS},'selection_qualification':False,'V7_authorized':False,'source_identity':[{'path':p,'sha256':file_sha256(project/p)} for p in target_source_paths()]};return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(*,target:Path,project:Path=PROJECT)->dict[str,Any]:
 d=json.loads(target.read_text());c=d['canonical_sha256'];u={k:v for k,v in d.items() if k!='canonical_sha256'}
 if canonical_sha256(u)!=c:raise ValueError('target canonical drift')
 if d['source_seeds']!=list(SOURCE_SEEDS) or d['source_budgets']!=list(SOURCE_BUDGETS) or d['total_fixed_births']!=TOTAL_BIRTHS or d['endpoint_count']!=ENDPOINT_COUNT:raise ValueError('target geometry drift')
 for item in d['source_identity']:
  p=project/item['path'];
  if not p.is_file() or file_sha256(p)!=item['sha256']:raise ValueError(f"source drift: {item['path']}")
 return {'canonical_sha256':c,'source_identity_count':len(d['source_identity']),'source_count':SOURCE_COUNT,'fixed_births':TOTAL_BIRTHS,'endpoint_count':ENDPOINT_COUNT}
