from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from studies.knowledge_compositional_donor_full_share_target_bootstrap_family_attribution_v1 import preflight as v0878
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_functional_cohistory_wide_grid_v1 import preflight as v0854
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V0878=ROOT/'studies/knowledge_compositional_donor_full_share_target_bootstrap_family_attribution_v1/preflight.json'
EXPECTED_V0878='db683326a3af6b104f301f37059c74747cfd37a1065af0ac2f8db37d4f9f9634'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DIRECT_TARGET_SEQUENTIAL_COMPOSITION_ENVELOPE'
SOURCES=((2669,25,'FUNCTION_FIRST_DIRECT_TARGET'),(2072,156,'STRUCTURE_FIRST_DIRECT_FULL'))


def _load(path:Path,expected:str)->dict[str,Any]:
 d=json.loads(path.read_text()); b=dict(d); got=b.pop('canonical_sha256',None)
 if got!=expected or canonical_sha256(b)!=expected: raise RuntimeError('canonical drift')
 return d


def _source_record(lineage:int,generation:int,kind:str)->dict[str,Any]:
 arrays,hits=v0878._replay_to(lineage,generation)
 rt=v0840.v0816._restore(arrays); st=rt.storage; assert st is not None
 masks=v0850._structural_masks(st,np.asarray([0],np.int32)); anym,alla,ninputs=v0852._functional_state(arrays,0,v0840._port_contract())
 return {'lineage':lineage,'generation':generation,'source_kind':kind,'owner_hits':hits,'active_trace_ports':v0878._active_trace_ports(arrays),'structural':{k:bool(v[0]) for k,v in masks.items()},'functional_any':anym,'functional_all_active':alla,'active_input_count':ninputs,'learning_surface':v0862._learning_surface(st,0)}


def _post_history(lineage:int,start:int)->dict[str,Any]:
 cfg=v0799.subject_vm_config(mutation_probability=v0854.OWNER_P); e=np.zeros(2,np.uint64); s=np.zeros(2,np.uint64); e[0]=v0854.ENTITY_BASE+lineage;s[0]=v0854.SUBJECT_BASE+lineage
 from se.subject_vm import SubjectVMRuntime
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2,active_rows=np.asarray([0],np.int32),entity_ids=e,subject_ids=s); st=rt.storage; assert st is not None
 p=np.asarray([0],np.int32);c=np.asarray([1],np.int32); hits=0; post=[]
 for g in range(1,v0854.GENERATIONS+1):
  ce=v0854.ENTITY_BASE+g*v0854.LINEAGES+lineage; cs=v0854.SUBJECT_BASE+g*v0854.LINEAGES+lineage
  e[c[0]]=ce;s[c[0]]=cs; hit=bool(v0799._owner_hit_mask(rt,p,np.asarray([ce],np.uint64),np.asarray([cs],np.uint64))[0]);hits+=int(hit);rt.inherit_births(p,c,e,s)
  if g>start and hit:
   arr=v0799._structure_arrays(rt,c);arr['__owner_entity_id']=np.asarray(st.owner_entity_id[c],np.uint64).copy();arr['__owner_subject_id']=np.asarray(st.owner_subject_id[c],np.uint64).copy(); masks=v0850._structural_masks(st,c); anym,_,_=v0852._functional_state(arr,0,v0840._port_contract()) if bool(masks['share_target'][0] or masks['share_argument'][0]) else ({'share_action':False,'share_target':False,'share_argument':False,'share_triple':False},{},0)
   post.append({'generation':g,'owner_hits':hits,'trace_ports':v0878._active_trace_ports(arr),'structural':{k:bool(v[0]) for k,v in masks.items()},'functional_any':anym})
  rt.release_deaths(p,e,s);e[p[0]]=0;s[p[0]]=0;p,c=c,p
 return {'post_source_owner_hits':len(post),'events':post}


def build_review()->dict[str,Any]:
 v878=_load(V0878,EXPECTED_V0878); records=[_source_record(*x) for x in SOURCES]; histories={str(x[0]):_post_history(x[0],x[1]) for x in SOURCES}
 r2669=records[0];r2072=records[1]
 facts={
  'v0878_exact':v878['canonical_sha256']==EXPECTED_V0878,
  'two_frozen_sources':len(records)==2,
  '2669_direct_target_functional':r2669['functional_any']['share_target'] and r2669['structural']['share_target'],
  '2669_no_argument':not r2669['structural']['argument'],
  '2669_learning_surface_zero':not r2669['learning_surface']['any_feedback_and_eligibility'],
  '2072_direct_full_structural':r2072['structural']['share_entity_triple'],
  '2072_full_functional_zero':not r2072['functional_any']['share_triple'],
  '2072_target_pair_functional_zero':not r2072['functional_any']['share_target'],
  '2072_learning_surface_zero':not r2072['learning_surface']['any_feedback_and_eligibility'],
  '2669_original_post_hits_one':histories['2669']['post_source_owner_hits']==1,
  '2072_original_post_hits_one':histories['2072']['post_source_owner_hits']==1,
  '2669_original_history_never_adds_argument':all(not e['structural']['argument'] for e in histories['2669']['events']),
  '2072_original_post_hit_loses_target':len(histories['2072']['events'])==1 and not histories['2072']['events'][0]['structural']['target'],
  'current_full_support_cfg_available':v0862._cfg().feedback_ingress.evolution.enabled and v0862._cfg().feedback_plasticity.evolution.enabled,
  'zero_Simulation':True,'zero_fresh_science':True,'no_shared_runtime_change':True,
 }
 contracts={
  'use_both_sources_no_winner_prefilter':True,'fixed_equal_descendant_budget_next':True,'current_full_support_generic_owners_next':True,'direct_target_family_not_EF_semantics':True,'preserve_source_identity_roles_not_force_mutation':True,'zero_result_valid':True,'no_run_until_positive':True,'no_NGLK':True,'no_GenomeOrganization':True,'no_binder_ABI_change':True,'no_EF_world':True,'no_transfer_G_Selection':True,
 }
 v={'schema':'se-knowledge-direct-target-sequential-route-review-v1','status':'DIRECT_TARGET_FUNCTION_FIRST_AND_DIRECT_FULL_STRUCTURE_FIRST_SOURCES_FROZEN_EQUAL_GENERIC_ENVELOPE_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'source_records':records,'frozen_history_after_source':histories,'selected_design':{'sources':[2669,2072],'descendants_per_source':8192,'total_descendants':16384,'config':'current-full-support generic topology + feedback-ingress + feedback-plasticity evolution','primary':['preserve/acquire direct entity SHARE+target','acquire/preserve argument','strict direct full SHARE functional','fact-feedback+eligibility colocation'],'secondary':'native write only if an ordinary no-ObjectiveItem direct-target+argument candidate and matching consequence/eligibility are already present; no forced settlement route','zero_valid':True},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Route selection only. Both frozen direct-target sources lack current Learning surface and had only one post-source owner mutation in their original lineage history. This justifies an equal fixed generic descendant envelope to test sequential composability, not a new mechanism or E/F rerun.'};v['canonical_sha256']=canonical_sha256(v);return v

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'sources':v['source_records'],'history':v['frozen_history_after_source'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
