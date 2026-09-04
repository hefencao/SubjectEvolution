from __future__ import annotations
import hashlib,importlib.util,json,sys
from dataclasses import asdict
from pathlib import Path
from typing import Any
import numpy as np
from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.subject_vm import SubjectVMRuntime

STUDY=Path(__file__).resolve().parent;PROJECT=STUDY.parents[1]
PIPE_PATH=PROJECT/'studies/cognition_subject_vm_standing_ecological_functional_supply_pipeline_preflight_v1/preflight.py'
spec=importlib.util.spec_from_file_location('v0577_pipeline',PIPE_PATH); assert spec and spec.loader
PIPE=importlib.util.module_from_spec(spec);sys.modules[spec.name]=PIPE;spec.loader.exec_module(PIPE)
STUDY_ID='SUBJECT-NN-STANDING-ECOLOGICAL-INPUT-TRACE-CAUSAL-TRANSFER-V1'
TARGET_SCHEMA='se-subject-vm-standing-ecological-input-trace-causal-transfer-target-v1'
RAW_SCHEMA='se-subject-vm-standing-ecological-input-trace-causal-transfer-raw-v1'
ASSESSMENT_SCHEMA='se-subject-vm-standing-ecological-input-trace-causal-transfer-assessment-v1'
SOURCE_SEEDS=tuple(range(425101,425133));SOURCE_COUNT=32;LINEAGES=24;STANDING_GENERATIONS=3
SOURCE_BUDGETS=tuple([53]*12+[52]*20);STANDING_BIRTHS=SOURCE_COUNT*LINEAGES*STANDING_GENERATIONS;ECOLOGICAL_BIRTHS=sum(SOURCE_BUDGETS);ENDPOINT_COUNT=SOURCE_COUNT*LINEAGES;TOTAL_BIRTHS=STANDING_BIRTHS+ECOLOGICAL_BIRTHS
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1')

def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def source_index(seed:int)->int:
 if seed not in SOURCE_SEEDS:raise ValueError('source outside frozen family')
 return seed-SOURCE_SEEDS[0]
def founder_identity(seed:int,lineage:int)->tuple[int,int]:
 o=source_index(seed)*LINEAGES+lineage;return 425400001+o,425500001+o
def standing_identity(seed:int,generation:int,lineage:int)->tuple[int,int]:
 if not 1<=generation<=3:raise ValueError('standing generation')
 o=source_index(seed)*LINEAGES*3+(generation-1)*LINEAGES+lineage;return 425600001+o,425700001+o
def ecological_offset(seed:int)->int:return sum(SOURCE_BUDGETS[:source_index(seed)])
def ecological_identity(seed:int,opportunity:int)->tuple[int,int]:
 if not 0<=opportunity<SOURCE_BUDGETS[source_index(seed)]:raise ValueError('ecological opportunity')
 o=ecological_offset(seed)+opportunity;return 425800001+o,425900001+o

def _standing(seed:int):
 cfg=PIPE.cfg('standing');cap=LINEAGES*2;parent=np.arange(LINEAGES,dtype=np.int32);child=np.arange(LINEAGES,cap,dtype=np.int32);e=np.zeros(cap,np.uint64);s=np.zeros(cap,np.uint64)
 for lin in range(LINEAGES):e[lin],s[lin]=founder_identity(seed,lin)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=cap,active_rows=parent,entity_ids=e,subject_ids=s);boot=prime_role_free_mixing_standing_variation(rt,parent,seed=seed);gens=[]
 for g in range(1,4):
  for lin,ch in enumerate(child.tolist()):e[ch],s[ch]=standing_identity(seed,g,lin)
  before=asdict(rt.topology_evolution_accounting);rt.inherit_births(parent,child,e,s);after=asdict(rt.topology_evolution_accounting)
  gens.append({'generation':g,'topology_delta':{k:int(after[k])-int(before[k]) for k in before if isinstance(before[k],int)}})
  st=rt.storage;assert st is not None;oe=st.owner_entity_id.copy();os=st.owner_subject_id.copy();rt.release_deaths(parent,oe,os);e[parent]=0;s[parent]=0;parent,child=child,parent
 return rt,parent,boot,gens

def _to_ecological(src:SubjectVMRuntime,rows:np.ndarray):
 cfg=PIPE.cfg('ecological');st=src.storage;assert st is not None;e=st.owner_entity_id[rows].copy();s=st.owner_subject_id[rows].copy();rt=SubjectVMRuntime.initialize(cfg,entity_capacity=LINEAGES*2,active_rows=np.arange(LINEAGES,dtype=np.int32),entity_ids=np.concatenate([e,np.zeros(LINEAGES,np.uint64)]),subject_ids=np.concatenate([s,np.zeros(LINEAGES,np.uint64)]));out=rt.storage;assert out is not None
 for name in out.structural_array_names():getattr(out,name)[:LINEAGES]=getattr(st,name)[rows]
 out.validate_internal();exact=all(np.array_equal(getattr(out,n)[:LINEAGES],getattr(st,n)[rows]) for n in out.structural_array_names());zero=bool(np.all(out.node_state==0) and np.all(out.node_learned_bias_delta==0) and np.all(out.edge_learned_forward_gate_delta==0));return rt,exact,zero

def execute_source(seed:int):
 srt,srows,boot,gens=_standing(seed);rt,boundary_exact,boundary_zero=_to_ecological(srt,srows);current=np.arange(LINEAGES,dtype=np.int32);alternate=np.arange(LINEAGES,LINEAGES*2,dtype=np.int32);records=[];budget=SOURCE_BUDGETS[source_index(seed)]
 for i in range(budget):
  lin=i%LINEAGES;pr=int(current[lin]);ch=int(alternate[lin]);st=rt.storage;assert st is not None;e=st.owner_entity_id.copy();s=st.owner_subject_id.copy();e[ch],s[ch]=ecological_identity(seed,i);before=asdict(rt.topology_evolution_accounting);rt.inherit_births(np.asarray([pr],np.int32),np.asarray([ch],np.int32),e,s);after=asdict(rt.topology_evolution_accounting);delta={k:int(after[k])-int(before[k]) for k in before if isinstance(before[k],int)};records.append({'opportunity':i,'lineage':lin,'generation':i//LINEAGES+1,'topology_delta':delta});oe=st.owner_entity_id.copy();os=st.owner_subject_id.copy();rt.release_deaths(np.asarray([pr],np.int32),oe,os);current[lin],alternate[lin]=ch,pr
 arrays=PIPE.snapshot(rt,current);blob=PIPE.npz_bytes(arrays);rec={'schema':'se-full-profile-source-raw-v1','source_seed':seed,'standing_births':LINEAGES*3,'ecological_births':budget,'standing_bootstrap_schema':boot['schema'],'standing_generation_records':gens,'standing_to_ecological_structural_boundary_exact':boundary_exact,'ecological_boundary_dynamic_zero':boundary_zero,'ecological_records':records,'endpoint_count':LINEAGES,'snapshot_file':f'snapshots/source_{seed}.npz','snapshot_sha256':hashlib.sha256(blob).hexdigest(),'snapshot_bytes':len(blob),'simulation_runs':0,'simulation_step_calls':0};rec['records_digest']=canonical_sha256({'standing':gens,'ecological':records});return rec,blob

def target_source_paths():return (
 'docs/迭代/v0.579_generic_subject_vm_standing_ecological_input_to_trace_causal_transfer预注册.md',
 'studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1/README.md','studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1/LOCAL_RUN_COMMANDS.md','studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1/fresh_identity_audit.json','studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1/contract.py','studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1/run_panel.py','studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1/assessor.py','studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1/test_contract.py',
 'docs/迭代/v0.578_generic_subject_vm_standing_ecological_functional_audit_estimand_source-first审查.md','studies/cognition_subject_vm_standing_ecological_functional_audit_estimand_review_v1/review.json','docs/迭代/v0.577_generic_subject_vm_standing_ecological_functional_supply_pipeline机械预检.md','studies/cognition_subject_vm_standing_ecological_functional_supply_pipeline_preflight_v1/preflight.py','studies/cognition_subject_vm_standing_ecological_functional_supply_pipeline_preflight_v1/preflight.json','src/se/experiments/subject_vm_feedback_mixing_standing_variation.py','src/se/experiments/catalytic_feedback_network_incubation_f1.py','src/se/subject_vm/lifecycle.py','src/se/subject_vm/input_address_mutation.py','src/se/subject_vm/activation.py','src/se/subject_vm/storage.py','pyproject.toml')
def build_target():
 audit=json.loads((STUDY/'fresh_identity_audit.json').read_text());paths=target_source_paths();ids={p:file_sha256(PROJECT/p) for p in paths}
 unsigned={'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_GENERIC_SUBJECT_VM_STANDING_ECOLOGICAL_FUNCTIONAL_AUDIT_ESTIMAND_PREREGISTRATION_SOURCE_FIRST','fresh_identity_audit':audit,'source_seeds':list(SOURCE_SEEDS),'source_count':SOURCE_COUNT,'lineages_per_source':LINEAGES,'standing_generations':3,'standing_births_total':STANDING_BIRTHS,'ecological_source_budgets':list(SOURCE_BUDGETS),'ecological_births_total':ECOLOGICAL_BIRTHS,'total_mutation_births':TOTAL_BIRTHS,'endpoint_count':ENDPOINT_COUNT,'identity_ranges':{'founder_entity':[425400001,425400768],'founder_subject':[425500001,425500768],'standing_entity':[425600001,425602304],'standing_subject':[425700001,425702304],'ecological_entity':[425800001,425801676],'ecological_subject':[425900001,425901676]},'profile':{'standing_owner_probability':0.75,'standing_role':'outcome-free entry only','ecological_owner_probability':0.01,'ecological_role':'ordinary continuation only','address_probability':0.65,'presence_probability':0.65,'trace_probability':0.65,'input_schema':'schema-factorized-operations-v1','nglk_enabled':True},'raw_contract':{'single_use':True,'functional_matrix_in_raw':False,'all_births_execute':True,'all_endpoint_snapshots':True,'run_until_positive':False},'assessment_contract':{'single_use':True,'horizon_ticks':8,'matrix_shape':[4,4],'primary':'source support for >=1 endpoint with exact-nonzero diagonal causal influence','minimum_positive_required':0,'structural_supply_sidecars':True,'off_diagonal_reported':True},'claim_boundary':'Zero-Simulation full standing+ecological neutral structural functional potential only; not natural use, fitness, Selection or V7.','source_identity':ids,'source_identity_count':len(ids)};return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(target:Path):
 d=json.loads(target.read_text());b=build_target();
 if d!=b:raise RuntimeError('target/source identity drift')
 if d['source_seeds']!=list(SOURCE_SEEDS) or d['total_mutation_births']!=TOTAL_BIRTHS:raise RuntimeError('target budget drift')
 return {'canonical_sha256':d['canonical_sha256'],'source_identity_count':len(d['source_identity']),'standing_births':STANDING_BIRTHS,'ecological_births':ECOLOGICAL_BIRTHS,'endpoint_count':ENDPOINT_COUNT}
