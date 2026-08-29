"""Frozen contract for randomized replicated structure average-causal-fitness Selection qualification."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any

STUDY_ID="SUBJECT-NN-RANDOMIZED-REPLICATED-SELECTION-ACF-QUALIFICATION"
TARGET_SCHEMA="se-subject-vm-randomized-replicated-selection-acf-target-v1"
ARM_SCHEMA="se-subject-vm-randomized-replicated-selection-acf-arm-v1"
PANEL_SCHEMA="se-subject-vm-randomized-replicated-selection-acf-panel-v1"
STRUCTURE_PANELS={"P1":97101,"P2":97102}
BLOCKS=(
 {"id":"P1A1","panel":"P1","cohort":"A","world_seed":97201,"assignment_seed":97301},
 {"id":"P1A2","panel":"P1","cohort":"A","world_seed":97202,"assignment_seed":97302},
 {"id":"P1B1","panel":"P1","cohort":"B","world_seed":97203,"assignment_seed":97303},
 {"id":"P1B2","panel":"P1","cohort":"B","world_seed":97204,"assignment_seed":97304},
 {"id":"P2A1","panel":"P2","cohort":"A","world_seed":97205,"assignment_seed":97305},
 {"id":"P2A2","panel":"P2","cohort":"A","world_seed":97206,"assignment_seed":97306},
 {"id":"P2B1","panel":"P2","cohort":"B","world_seed":97207,"assignment_seed":97307},
 {"id":"P2B2","panel":"P2","cohort":"B","world_seed":97208,"assignment_seed":97308},
)
ASSIGNMENTS=("A","B")
MECHANISMS=("intact","feedback_plasticity_write_cut","structural_inheritance_cut")
PANEL_TICKS=256; INITIAL_ENTITIES=24; MAX_ENTITIES=64
THOUGHT_EVENT_CAPACITY=64; THOUGHT_EVENT_RETENTION_TICKS=48
RESULT_SUBDIR="subject_vm_randomized_replicated_selection_acf_v1"
IDENTIFIED_LABEL="RANDOMIZED_HERITABLE_LEARNING_STRUCTURE_SELECTION_ACF_IDENTIFIED"
EPS=1e-12

def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def file_sha256(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()

def target_source_paths()->tuple[str,...]:
 base="studies/d1z_subject_vm_randomized_replicated_selection_acf_v1"
 return (
  "docs/迭代/v0.308_Selection_estimand随机化context可识别性source-first审查.md",
  "docs/迭代/v0.309_randomized_replicated_Selection_ACF资格预注册.md",
  f"{base}/README.md",f"{base}/LOCAL_RUN_COMMANDS.md",f"{base}/contract.py",f"{base}/run_probe.py",f"{base}/run_panel.py",f"{base}/independent_assessment.py",f"{base}/study.json",f"{base}/fresh_seed_audit.json",f"{base}/test_contract.py",
  "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
  "configs/mvp_small.json","src/se/cfg.py","src/se/policy.py","src/se/execution.py","src/se/runtime/reproduction.py","src/se/runtime/state.py","src/se/runtime/sim.py","src/se/subject_vm/storage.py","src/se/subject_vm/lifecycle.py","src/se/subject_vm/activation.py","src/se/subject_vm/feedback_plasticity.py",
 )

def _base_target(project:Path)->dict[str,Any]:
 return {
  "schema":TARGET_SCHEMA,"study_id":STUDY_ID,"evidence_class":"PREREGISTRATION_TARGET","parent_experiment_id":"SUBJECT-NN-SELECTION-ESTIMAND-IDENTIFIABILITY-REVIEW",
  "question":"Do exact natural heritable SubjectVM structures show repeatable randomized reciprocal-assignment average causal fitness effects across independent world contexts, with Learning and structural-heredity dependence?",
  "structure_panels":STRUCTURE_PANELS,
  "blocks":[dict(x) for x in BLOCKS],
  "panel":{"ticks_per_arm":PANEL_TICKS,"initial_entities":INITIAL_ENTITIES,"max_entities":MAX_ENTITIES,"assignments":list(ASSIGNMENTS),"mechanisms":list(MECHANISMS),"arm_count":len(BLOCKS)*len(ASSIGNMENTS)*len(MECHANISMS),"budget_basis":"reuse fixed 48-arm execution budget as 2 structure panels x 4 independent world blocks x 2 reciprocal assignments x 3 mechanisms; independent of v0.307 outcomes"},
  "lifecycle_preflight":{"thought_event_capacity_per_subject":THOUGHT_EVENT_CAPACITY,"thought_event_retention_ticks":THOUGHT_EVENT_RETENTION_TICKS,"basis":"reuse established cross-generation lifecycle-safe contract"},
  "randomization_contract":{"structure_seed_owner":"natural graph structure only","world_seed_owner":"world initial state and ordinary run randomness","assignment_seed_owner":"study-local structure-to-founder placement only","seeds_decoupled":True,"reciprocal_B":"swap holders within frozen structure-index pairs after assignment-A permutation","owner_world_genotype_dynamic_or_acquired_state_swapped":False},
  "fitness_contract":{"primary_endpoint":"descendant_parent_births","zero_denominator_contrast":0.0,"D":"(W(S1)-W(S2))/(W(S1)+W(S2))","C":"(D_A+D_B)/2","I":"(D_A-D_B)/2 placement/context interaction sidecar","all_predeclared_blocks_in_primary_estimand":True,"realized_learning_or_reproduction_opportunity_is_primary_censor":False,"world_block_independent_unit":True,"within_world_pairs_clustered":True,"observer_fields_feed_back":False,"designer_fitness_scalar":False},
  "qualification_contract":{"pair_primary_recurrence":"cohort-A and cohort-B intact mean C both nonzero and same sign","effect_floor":"ZERO_ONLY_NO_HISTORICAL_MAGNITUDE_THRESHOLD","learning_dependence":"in each cohort learning-cut mean C changes sign or strictly reduces abs versus intact","heredity_dependence":"in each cohort inheritance-cut mean C changes sign or strictly reduces abs versus intact","temporal_mediation":"each cohort has >=1 intact block with learned state strictly before descendant-parent reproduction for a pair holder","panel_support":"at least one identified pair per structure panel","overall":"both independent structure panels supported","identified_label":IDENTIFIED_LABEL,"identified_rate":"DESCRIPTIVE_ONLY"},
  "execution_contract":{"arm_process_isolation":True,"max_workers_allowed":[0,16],"max_workers_zero_semantics":"auto bounded by 16 and job count","worker_count_scientific_identity":False,"first_child_failure_fail_closed":True,"partial_resume_or_rerun":False,"runner_assesses_science":False,"independent_raw_only_assessment":True,"result_subdir":RESULT_SUBDIR},
  "historical_boundary":{"v0307":"frozen placement-invariant S4 negative; no raw reassessment","selection_before_this_target":"HOLD","catalytic":"HOLD"},
  "source_identity":[{"path":p,"sha256":file_sha256(project/p)} for p in target_source_paths()],
  "claim_boundary":"Development Selection ACF only; no designer reward/value, no acquired learned-state heredity, no de-novo enrichment or catalytic qualification.",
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
def structure_pairs()->list[tuple[int,int]]:return [(i,i+1) for i in range(0,24,2)]
def sign(x:float)->int:return 1 if x>EPS else -1 if x<-EPS else 0
def D(a:int,b:int)->float:
 total=int(a)+int(b);return 0.0 if total<=0 else float((int(a)-int(b))/total)
def C(da:float,db:float)->float:return float((da+db)/2.0)
def I(da:float,db:float)->float:return float((da-db)/2.0)
def dependent(intact:float,cut:float)->bool:return sign(cut)!=sign(intact) or abs(cut)+EPS<abs(intact)

def assess_block(reports:dict[tuple[str,str],dict[str,Any]],block_id:str)->dict[str,Any]:
 b=block_by_id(block_id); missing=[(a,m) for a in ASSIGNMENTS for m in MECHANISMS if (a,m) not in reports]
 if missing:raise ValueError(f'missing arms {missing}')
 first=reports[("A","intact")]
 same_world=all(r.get('world_identity_sha256')==first.get('world_identity_sha256') and int(r.get('world_seed',-1))==b['world_seed'] for r in reports.values())
 same_panel=all(r.get('structure_panel_sha256')==first.get('structure_panel_sha256') and int(r.get('structure_seed',-1))==STRUCTURE_PANELS[b['panel']] for r in reports.values())
 assignment_ok=all(reports[(a,m)].get('structure_index_by_lineage')==reports[(a,'intact')].get('structure_index_by_lineage') for a in ASSIGNMENTS for m in MECHANISMS) and bool(first.get('reciprocal_assignment_integrity',False)) and bool(reports[("B","intact")].get('reciprocal_assignment_integrity',False))
 common=all(int(r.get('ticks_recorded',-1))==PANEL_TICKS and bool(r.get('parent_child_identity_all',False)) and bool(r.get('newborn_acquired_delta_zero_all',False)) and not bool(r.get('observer_lineage_or_structure_feedback',True)) and not bool(r.get('designer_fitness_or_reward',True)) for r in reports.values())
 learning_zero=all(int(reports[(a,'feedback_plasticity_write_cut')].get('cumulative_updated_targets',-1))==0 and abs(float(reports[(a,'feedback_plasticity_write_cut')].get('cumulative_applied_l1_delta',1)))<=EPS for a in ASSIGNMENTS)
 inheritance_ok=all(bool(reports[(a,m)].get('inherit_structure_on_birth',False)) and bool(reports[(a,m)].get('structural_parent_copy_all',False)) for a in ASSIGNMENTS for m in ('intact','feedback_plasticity_write_cut'))
 inheritance_cut=all(not bool(reports[(a,'structural_inheritance_cut')].get('inherit_structure_on_birth',True)) and (int(reports[(a,'structural_inheritance_cut')].get('birth_count',0))==0 or int(reports[(a,'structural_inheritance_cut')].get('structural_cut_changed_count',0))>0) for a in ASSIGNMENTS)
 integrity=bool(same_world and same_panel and assignment_ok and common and learning_zero and inheritance_ok and inheritance_cut)
 pairs=[]
 for s1,s2 in structure_pairs():
  row={'structures':[s1,s2]}
  for m in MECHANISMS:
   ds=[]
   for a in ASSIGNMENTS:
    r=reports[(a,m)]; counts=r.get('descendant_parent_births_by_structure_index',{}); ds.append(D(counts.get(str(s1),0),counts.get(str(s2),0)))
   row[f'D_{m}']=ds;row[f'C_{m}']=C(*ds);row[f'I_{m}']=I(*ds)
  temporal=[]
  for a in ASSIGNMENTS:
   r=reports[(a,'intact')]; lt=r.get('first_nonzero_learned_state_tick_by_structure_index',{}); bt=r.get('first_descendant_parent_birth_tick_by_structure_index',{})
   vals=[]
   for s in (s1,s2):
    l=lt.get(str(s));q=bt.get(str(s));vals.append(l is not None and q is not None and int(l)<int(q))
   temporal.append(any(vals))
  row['temporal_support']=temporal; pairs.append(row)
 return {'block_id':block_id,'panel':b['panel'],'cohort':b['cohort'],'world_seed':b['world_seed'],'assignment_seed':b['assignment_seed'],'integrity_ok':integrity,'same_world':same_world,'same_structure_panel':same_panel,'assignment_ok':assignment_ok,'learning_cut_zero_write':learning_zero,'inheritance_intact':inheritance_ok,'inheritance_cut_valid':inheritance_cut,'pair_results':pairs}

def assemble_panel(block_results:list[dict[str,Any]])->dict[str,Any]:
 by={x['block_id']:x for x in block_results}
 if set(by)!={x['id'] for x in BLOCKS}:raise ValueError('block set mismatch')
 panel_out={}; identified_total=0; overall=True
 for panel in STRUCTURE_PANELS:
  blocks=[by[x['id']] for x in BLOCKS if x['panel']==panel]; integ=all(x['integrity_ok'] for x in blocks); pair_out=[]
  for pi,(s1,s2) in enumerate(structure_pairs()):
   co={}
   for cohort in ('A','B'):
    bs=[x for x in blocks if x['cohort']==cohort]
    means={m:float(sum(x['pair_results'][pi][f'C_{m}'] for x in bs)/len(bs)) for m in MECHANISMS}
    temporal=any(any(x['pair_results'][pi]['temporal_support']) for x in bs)
    co[cohort]={'means':means,'temporal_support':temporal}
   ia=co['A']['means']['intact'];ib=co['B']['means']['intact']; primary=sign(ia)!=0 and sign(ia)==sign(ib)
   ldep=all(dependent(co[h]['means']['intact'],co[h]['means']['feedback_plasticity_write_cut']) for h in ('A','B'))
   hdep=all(dependent(co[h]['means']['intact'],co[h]['means']['structural_inheritance_cut']) for h in ('A','B'))
   temporal=all(co[h]['temporal_support'] for h in ('A','B'))
   identified=bool(integ and primary and ldep and hdep and temporal);identified_total+=int(identified)
   pair_out.append({'structures':[s1,s2],'cohorts':co,'primary_acf_recurrence':primary,'learning_dependent':ldep,'heredity_dependent':hdep,'temporal_mediation_supported':temporal,'identified':identified,'status':IDENTIFIED_LABEL if identified else 'NOT_IDENTIFIED'})
  supported=integ and any(x['identified'] for x in pair_out);overall &= supported
  panel_out[panel]={'integrity_ok':integ,'supported':supported,'identified_pair_count':sum(x['identified'] for x in pair_out),'pairs':pair_out}
 status='REPEATABLE_ACROSS_FRESH_STRUCTURE_PANELS' if overall else 'NOT_QUALIFIED_OR_INCONCLUSIVE'
 r={'schema':PANEL_SCHEMA,'study_id':STUDY_ID,'status':status,'repeatable_across_fresh_structure_panels':overall,'structure_panels':panel_out,'identified_pair_count':identified_total,'invalid_block_count':sum(not x['integrity_ok'] for x in block_results),'world_block_independent_unit':True,'within_world_pairs_clustered':True,'all_predeclared_blocks_used':True,'historical_effect_threshold_applied':False,'selection_feedback_to_subject':False,'catalytic_qualification':False}
 r['panel_report_sha256']=canonical_sha256(r);return r
