"""Frozen contract for 2x2 Selection joint-mediation qualification."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any

STUDY_ID="SUBJECT-NN-SELECTION-JOINT-MEDIATION-2X2-QUALIFICATION"
TARGET_SCHEMA="se-subject-vm-selection-joint-mediation-2x2-target-v1"
ARM_SCHEMA="se-subject-vm-selection-joint-mediation-2x2-arm-v1"
PANEL_SCHEMA="se-subject-vm-selection-joint-mediation-2x2-panel-v1"
STRUCTURE_PANELS={"P1":97401,"P2":97402}
BLOCKS=(
 {"id":"P1A1","panel":"P1","cohort":"A","world_seed":97501,"assignment_seed":97601,"replacement_seed":97701},
 {"id":"P1A2","panel":"P1","cohort":"A","world_seed":97502,"assignment_seed":97602,"replacement_seed":97702},
 {"id":"P1B1","panel":"P1","cohort":"B","world_seed":97503,"assignment_seed":97603,"replacement_seed":97703},
 {"id":"P1B2","panel":"P1","cohort":"B","world_seed":97504,"assignment_seed":97604,"replacement_seed":97704},
 {"id":"P2A1","panel":"P2","cohort":"A","world_seed":97505,"assignment_seed":97605,"replacement_seed":97705},
 {"id":"P2A2","panel":"P2","cohort":"A","world_seed":97506,"assignment_seed":97606,"replacement_seed":97706},
 {"id":"P2B1","panel":"P2","cohort":"B","world_seed":97507,"assignment_seed":97607,"replacement_seed":97707},
 {"id":"P2B2","panel":"P2","cohort":"B","world_seed":97508,"assignment_seed":97608,"replacement_seed":97708},
)
ASSIGNMENTS=("A","B")
CELLS=("L1H1","L0H1","L1H0","L0H0")
PANEL_TICKS=256;INITIAL_ENTITIES=24;MAX_ENTITIES=64
THOUGHT_EVENT_CAPACITY=64;THOUGHT_EVENT_RETENTION_TICKS=48
RESULT_SUBDIR="subject_vm_selection_joint_mediation_2x2_v1"
IDENTIFIED_LABEL="RANDOMIZED_SELECTION_JOINT_LEARNING_STRUCTURE_HEREDITY_INTERACTION_IDENTIFIED"
EPS=1e-12

def learning_on(cell:str)->bool:
 if cell not in CELLS:raise ValueError(cell)
 return cell[1]=='1'
def heredity_on(cell:str)->bool:
 if cell not in CELLS:raise ValueError(cell)
 return cell[3]=='1'
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def file_sha256(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def target_source_paths()->tuple[str,...]:
 base="studies/d1z_subject_vm_selection_joint_mediation_2x2_v1"
 return (
  "docs/迭代/v0.311_Selection_joint_mediation_owner_source-first审查.md",
  "docs/迭代/v0.312_Selection_joint_mediation_2x2资格预注册.md",
  f"{base}/README.md",f"{base}/LOCAL_RUN_COMMANDS.md",f"{base}/contract.py",f"{base}/run_probe.py",f"{base}/run_panel.py",f"{base}/independent_assessment.py",f"{base}/study.json",f"{base}/fresh_seed_audit.json",f"{base}/test_contract.py",
  "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
  "configs/mvp_small.json","src/se/cfg.py","src/se/policy.py","src/se/execution.py","src/se/runtime/reproduction.py","src/se/runtime/state.py","src/se/runtime/sim.py","src/se/subject_vm/storage.py","src/se/subject_vm/lifecycle.py","src/se/subject_vm/activation.py","src/se/subject_vm/feedback_plasticity.py",
 )
def _base_target(project:Path)->dict[str,Any]:
 return {
  "schema":TARGET_SCHEMA,"study_id":STUDY_ID,"evidence_class":"PREREGISTRATION_TARGET","parent_experiment_id":"SUBJECT-NN-SELECTION-JOINT-MEDIATION-OWNER-REVIEW",
  "question":"Does a randomized natural SubjectVM structure fitness effect contain a repeatable lifetime-Learning contribution that specifically depends on exact parent-to-child structure identity heredity?",
  "structure_panels":STRUCTURE_PANELS,"blocks":[dict(x) for x in BLOCKS],
  "panel":{"ticks_per_arm":PANEL_TICKS,"initial_entities":INITIAL_ENTITIES,"max_entities":MAX_ENTITIES,"assignments":list(ASSIGNMENTS),"cells":list(CELLS),"arm_count":len(BLOCKS)*len(ASSIGNMENTS)*len(CELLS),"budget_basis":"2 structure panels x 4 independent world blocks x 2 reciprocal assignments x complete 4-cell Learning-by-identity-heredity factorial = 64 arms; adds only the structurally missing double-control cell to the prior fixed block design, independent of v0.310 outcomes"},
  "lifecycle_preflight":{"thought_event_capacity_per_subject":THOUGHT_EVENT_CAPACITY,"thought_event_retention_ticks":THOUGHT_EVENT_RETENTION_TICKS,"basis":"reuse established cross-generation lifecycle-safe contract"},
  "randomization_contract":{"structure_seed_owner":"natural graph structure only","world_seed_owner":"world initial state and ordinary run randomness","assignment_seed_owner":"founder structure-to-lineage placement only","replacement_seed_owner":"newborn H-off donor rank only","all_seed_owners_decoupled":True,"reciprocal_B":"swap holders within frozen structure-index pairs after assignment-A permutation","founder_owner_world_genotype_dynamic_or_acquired_state_swapped":False},
  "heredity_off_contract":{"runtime_inherit_structure_on_birth":True,"timing":"after birth commit and before newborn next SubjectVM activation","surface":"SubjectVMStorage.structural_array_names only","donor_family":"same frozen natural structure panel","donor_rule":"stable child entity ID plus block replacement seed selects among 23 structure indices excluding parent current structure index","parent_exact_identity_preserved":False,"general_natural_neural_function_preserved":True,"nonstructural_subjectvm_and_entity_state_byte_exact":True,"outcome_fitness_lineage_success_read":False},
  "fitness_contract":{"primary_endpoint":"generation>=1 parent accepted reproduction by randomized founder treatment structure lineage","zero_denominator_contrast":0.0,"D":"(W(S1)-W(S2))/(W(S1)+W(S2))","C":"(D_A+D_B)/2","I":"(D_A-D_B)/2 placement/context interaction sidecar","C11":"Learning on / identity heredity on","C01":"Learning off / identity heredity on","C10":"Learning on / identity heredity off neutral replacement","C00":"Learning off / identity heredity off neutral replacement","DeltaL_H":"C11-C01","DeltaL_noH":"C10-C00","DeltaH_L":"C11-C10","J":"(C11-C01)-(C10-C00)","all_predeclared_blocks_in_primary_estimand":True,"realized_learning_or_reproduction_opportunity_is_primary_censor":False,"world_block_independent_unit":True,"within_world_pairs_clustered":True},
  "qualification_contract":{"intact_acf_recurrence":"cohort A/B C11 nonzero and same sign","learning_contribution":"cohort A/B DeltaL_H nonzero and aligned with each cohort C11","identity_heredity_contribution":"cohort A/B DeltaH_L nonzero and aligned with each cohort C11","joint_interaction":"cohort A/B J nonzero and aligned with each cohort C11","temporal_mediation":"each cohort has >=1 L1H1 block with learned state strictly before descendant-parent reproduction for a pair treatment lineage","effect_floor":"ZERO_ONLY_NO_HISTORICAL_MAGNITUDE_THRESHOLD","panel_support":"at least one identified pair per independent structure panel","overall":"both P1 and P2 supported","identified_label":IDENTIFIED_LABEL,"identified_rate":"DESCRIPTIVE_ONLY"},
  "execution_contract":{"arm_process_isolation":True,"max_workers_allowed":[0,16],"max_workers_zero_semantics":"auto bounded by 16 and job count","worker_count_scientific_identity":False,"first_child_failure_fail_closed":True,"partial_resume_or_rerun":False,"runner_assesses_science":False,"independent_raw_only_assessment":True,"result_subdir":RESULT_SUBDIR},
  "historical_boundary":{"v0310":"frozen 4-of-24 primary ACF component and zero full identified; no raw reassessment or threshold fitting","old_blank_graph_H_cut":"diagnostic only, not used by this target","selection_before_this_target":"HOLD","catalytic":"HOLD"},
  "source_identity":[{"path":p,"sha256":file_sha256(project/p)} for p in target_source_paths()],
  "claim_boundary":"Selection joint mediation qualification only; no designer reward/value, acquired learned-state heredity, de-novo enrichment or catalytic qualification.",
 }
def build_target(project:Path)->dict[str,Any]:
 v=_base_target(project);v['canonical_sha256']=canonical_sha256(v);return v
def verify_target(*,project:Path,target:Path)->dict[str,Any]:
 p=json.loads(target.read_text())
 if p.get('schema')!=TARGET_SCHEMA or p.get('study_id')!=STUDY_ID:raise ValueError('target schema/study mismatch')
 e=build_target(project)
 if p!=e:raise ValueError('target differs from frozen source identity')
 return {'target_sha256':p['canonical_sha256'],'blocks':[x['id'] for x in BLOCKS],'arm_count':p['panel']['arm_count']}
def block_by_id(block_id:str)->dict[str,Any]:
 for b in BLOCKS:
  if b['id']==block_id:return dict(b)
 raise ValueError(block_id)
def structure_pairs()->list[tuple[int,int]]:return [(i,i+1) for i in range(0,INITIAL_ENTITIES,2)]
def sign(x:float)->int:return 1 if x>EPS else -1 if x<-EPS else 0
def D(a:int,b:int)->float:
 total=int(a)+int(b);return 0.0 if total<=0 else float((int(a)-int(b))/total)
def C(da:float,db:float)->float:return float((da+db)/2.0)
def I(da:float,db:float)->float:return float((da-db)/2.0)
def aligned_nonzero(effect:float,reference:float)->bool:return sign(effect)!=0 and sign(effect)==sign(reference)

def assess_block(reports:dict[tuple[str,str],dict[str,Any]],block_id:str)->dict[str,Any]:
 b=block_by_id(block_id);missing=[(a,c) for a in ASSIGNMENTS for c in CELLS if (a,c) not in reports]
 if missing:raise ValueError(f'missing arms {missing}')
 first=reports[("A","L1H1")]
 same_world=all(r.get('world_identity_sha256')==first.get('world_identity_sha256') and int(r.get('world_seed',-1))==b['world_seed'] for r in reports.values())
 same_panel=all(r.get('structure_panel_sha256')==first.get('structure_panel_sha256') and int(r.get('structure_seed',-1))==STRUCTURE_PANELS[b['panel']] for r in reports.values())
 assignment_ok=all(reports[(a,c)].get('treatment_structure_index_by_lineage')==reports[(a,'L1H1')].get('treatment_structure_index_by_lineage') for a in ASSIGNMENTS for c in CELLS) and all(bool(reports[(a,c)].get('reciprocal_assignment_integrity',False)) for a in ASSIGNMENTS for c in CELLS)
 common=all(int(r.get('ticks_recorded',-1))==PANEL_TICKS and bool(r.get('parent_child_identity_all',False)) and bool(r.get('newborn_acquired_delta_zero_all',False)) and bool(r.get('inherit_structure_on_birth',False)) and not bool(r.get('observer_lineage_or_structure_feedback',True)) and not bool(r.get('designer_fitness_or_reward',True)) for r in reports.values())
 l0_zero=all(int(reports[(a,c)].get('cumulative_updated_targets',-1))==0 and abs(float(reports[(a,c)].get('cumulative_applied_l1_delta',1)))<=EPS for a in ASSIGNMENTS for c in CELLS if not learning_on(c))
 h1_exact=all(bool(reports[(a,c)].get('parent_copy_pre_replacement_all',False)) and int(reports[(a,c)].get('neutral_replacement_count',-1))==0 for a in ASSIGNMENTS for c in CELLS if heredity_on(c))
 h0_neutral=all(bool(reports[(a,c)].get('parent_copy_pre_replacement_all',False)) and int(reports[(a,c)].get('neutral_replacement_count',-1))==int(reports[(a,c)].get('birth_count',-2)) and bool(reports[(a,c)].get('neutral_replacement_parent_identity_different_all',False)) and bool(reports[(a,c)].get('neutral_replacement_source_panel_all',False)) and bool(reports[(a,c)].get('neutral_replacement_nonstructural_unchanged_all',False)) and bool(reports[(a,c)].get('neutral_replacement_before_next_activation_all',False)) for a in ASSIGNMENTS for c in CELLS if not heredity_on(c))
 integrity=bool(same_world and same_panel and assignment_ok and common and l0_zero and h1_exact and h0_neutral)
 pairs=[]
 for s1,s2 in structure_pairs():
  row={'structures':[s1,s2]}
  for cell in CELLS:
   ds=[]
   for a in ASSIGNMENTS:
    counts=reports[(a,cell)].get('descendant_parent_births_by_treatment_structure_index',{});ds.append(D(counts.get(str(s1),0),counts.get(str(s2),0)))
   row[f'D_{cell}']=ds;row[f'C_{cell}']=C(*ds);row[f'I_{cell}']=I(*ds)
  temporal=[]
  for a in ASSIGNMENTS:
   r=reports[(a,'L1H1')];lt=r.get('first_nonzero_learned_state_tick_by_treatment_structure_index',{});bt=r.get('first_descendant_parent_birth_tick_by_treatment_structure_index',{})
   temporal.append(any(lt.get(str(s)) is not None and bt.get(str(s)) is not None and int(lt[str(s)])<int(bt[str(s)]) for s in (s1,s2)))
  row['temporal_L1H1_support']=temporal;pairs.append(row)
 return {'block_id':block_id,'panel':b['panel'],'cohort':b['cohort'],'world_seed':b['world_seed'],'assignment_seed':b['assignment_seed'],'replacement_seed':b['replacement_seed'],'integrity_ok':integrity,'same_world':same_world,'same_structure_panel':same_panel,'assignment_ok':assignment_ok,'learning_off_zero_write':l0_zero,'H1_exact_copy_valid':h1_exact,'H0_neutral_replacement_valid':h0_neutral,'pair_results':pairs}

def assemble_panel(block_results:list[dict[str,Any]])->dict[str,Any]:
 by={x['block_id']:x for x in block_results}
 if set(by)!={x['id'] for x in BLOCKS}:raise ValueError('block set mismatch')
 panels={};identified_total=0;overall=True
 for panel in STRUCTURE_PANELS:
  blocks=[by[x['id']] for x in BLOCKS if x['panel']==panel];integ=all(x['integrity_ok'] for x in blocks);pair_out=[]
  for pi,(s1,s2) in enumerate(structure_pairs()):
   cohorts={}
   for cohort in ('A','B'):
    bs=[x for x in blocks if x['cohort']==cohort]
    means={cell:float(sum(x['pair_results'][pi][f'C_{cell}'] for x in bs)/len(bs)) for cell in CELLS}
    c11=means['L1H1'];c01=means['L0H1'];c10=means['L1H0'];c00=means['L0H0']
    dl_h=c11-c01;dl_noh=c10-c00;dh_l=c11-c10;j=dl_h-dl_noh
    temporal=any(any(x['pair_results'][pi]['temporal_L1H1_support']) for x in bs)
    cohorts[cohort]={'means':means,'DeltaL_H':dl_h,'DeltaL_noH':dl_noh,'DeltaH_L':dh_l,'J':j,'temporal_L1H1_support':temporal}
   ca,cb=cohorts['A']['means']['L1H1'],cohorts['B']['means']['L1H1']
   primary=sign(ca)!=0 and sign(ca)==sign(cb)
   ldep=all(aligned_nonzero(cohorts[h]['DeltaL_H'],cohorts[h]['means']['L1H1']) for h in ('A','B'))
   hdep=all(aligned_nonzero(cohorts[h]['DeltaH_L'],cohorts[h]['means']['L1H1']) for h in ('A','B'))
   joint=all(aligned_nonzero(cohorts[h]['J'],cohorts[h]['means']['L1H1']) for h in ('A','B'))
   temporal=all(cohorts[h]['temporal_L1H1_support'] for h in ('A','B'))
   identified=bool(integ and primary and ldep and hdep and joint and temporal);identified_total+=int(identified)
   pair_out.append({'structures':[s1,s2],'cohorts':cohorts,'primary_C11_recurrence':primary,'Learning_contribution_under_H':ldep,'identity_heredity_contribution_under_L':hdep,'joint_interaction_supported':joint,'temporal_mediation_supported':temporal,'identified':identified,'status':IDENTIFIED_LABEL if identified else 'NOT_IDENTIFIED'})
  supported=integ and any(x['identified'] for x in pair_out);overall &= supported
  panels[panel]={'integrity_ok':integ,'supported':supported,'identified_pair_count':sum(x['identified'] for x in pair_out),'pairs':pair_out}
 status='REPEATABLE_ACROSS_FRESH_STRUCTURE_PANELS' if overall else 'NOT_QUALIFIED_OR_INCONCLUSIVE'
 r={'schema':PANEL_SCHEMA,'study_id':STUDY_ID,'status':status,'repeatable_across_fresh_structure_panels':overall,'structure_panels':panels,'identified_pair_count':identified_total,'invalid_block_count':sum(not x['integrity_ok'] for x in block_results),'world_block_independent_unit':True,'within_world_pairs_clustered':True,'all_predeclared_blocks_used':True,'historical_effect_threshold_applied':False,'selection_feedback_to_subject':False,'catalytic_qualification':False}
 r['panel_report_sha256']=canonical_sha256(r);return r
