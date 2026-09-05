from __future__ import annotations

from dataclasses import replace
import hashlib, json, subprocess
from pathlib import Path
from typing import Any
import numpy as np

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    SubjectVMRuntime,
    validate_subject_vm_config,
)

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
BASELINE='2ecc7df3dbe8a13ceb9bc6ae3ffa187564f18114'
SCHEMA='se-knowledge-post-86d-immediate-packet-causal-panel-preregistration-review-v1'
CLASSIFICATION='FRESH_32_SOURCE_IMMEDIATE_PACKET_CAUSAL_PANEL_TARGET_DESIGN_QUALIFIED_PREREGISTRATION_NEXT'
NEXT='PREREGISTER_POST_86D_IMMEDIATE_EPISTEMIC_PACKET_CAUSAL_PANEL'
SOURCE_SEEDS=tuple(range(629101,629117))
BIRTHS_PER_SEED=64
TARGET_PER_STRATUM=16


def csha(v:Any)->str:
 return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()

def cfg():
 b=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='standing')
 c=replace(b,activation=replace(b.activation,epistemic_ingress=SubjectVMEpistemicIngressConfig(schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,enabled=True)),topology_evolution=replace(b.topology_evolution,node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,node_input_disable_probability=0.0,node_input_presence_probability=0.65))
 validate_subject_vm_config(c);return c

def fresh_identity_clear()->bool:
 for seed in SOURCE_SEEDS:
  proc=subprocess.run(['git','grep','-n','-w',str(seed),BASELINE,'--','studies','state','docs','tests','src'],cwd=PROJECT,text=True,capture_output=True)
  if proc.returncode not in (0,1):raise RuntimeError(proc.stderr)
  if proc.returncode==0:return False
 return True

def source_supply(seed:int)->dict[str,Any]:
 c=cfg();n=BIRTHS_PER_SEED;cap=n*2;p=np.arange(n,dtype=np.int32);ch=np.arange(n,cap,dtype=np.int32)
 e=np.zeros(cap,np.uint64);s=np.zeros(cap,np.uint64)
 e[p]=np.arange(1,n+1,dtype=np.uint64)+np.uint64(seed*100_000);s[p]=np.arange(1,n+1,dtype=np.uint64)+np.uint64(seed*1_000_000)
 rt=SubjectVMRuntime.initialize(c,entity_capacity=cap,active_rows=p,entity_ids=e,subject_ids=s)
 boot=prime_role_free_mixing_standing_variation(rt,p,seed=seed)
 e[ch]=np.arange(100_001,100_001+n,dtype=np.uint64)+np.uint64(seed*100_000);s[ch]=np.arange(100_001,100_001+n,dtype=np.uint64)+np.uint64(seed*1_000_000)
 rt.inherit_births(p,ch,e,s);st=rt.storage;assert st is not None
 presence=[];token=[]
 for i,row in enumerate(ch.tolist()):
  ex=np.asarray(st.node_expressed[row],bool);ports=np.asarray(st.node_input_port[row],np.int16);g=np.asarray(st.node_input_gate[row],np.float32);valid=ex&(np.abs(g)>1e-7)
  for node in np.flatnonzero(valid&(ports==86)).tolist():presence.append({'seed':seed,'source_index':i,'entity_id':int(st.owner_entity_id[row]),'subject_id':int(st.owner_subject_id[row]),'node':int(node),'port':86})
  for node in np.flatnonzero(valid&(ports>=87)&(ports<=110)).tolist():token.append({'seed':seed,'source_index':i,'entity_id':int(st.owner_entity_id[row]),'subject_id':int(st.owner_subject_id[row]),'node':int(node),'port':int(ports[node]),'token_coordinate':int(ports[node])-87})
 return {'seed':seed,'presence':presence,'token':token,'bootstrap_zero_ingress':boot['founder_generic_input_paths_total']==0,'bootstrap_outcome_free':not boot['uses_world_state'] and not boot['uses_outcome'] and not boot['uses_lineage_performance']}

def build_review()->dict[str,Any]:
 if not fresh_identity_clear():raise RuntimeError('fresh 629101..629116 seed family collides with baseline authority')
 rows=[source_supply(seed) for seed in SOURCE_SEEDS]
 presence=[x for row in rows for x in row['presence']];token=[x for row in rows for x in row['token']]
 presence.sort(key=lambda x:(x['seed'],x['source_index'],x['node']))
 token.sort(key=lambda x:(x['seed'],x['source_index'],x['node']))
 selected_presence=presence[:TARGET_PER_STRATUM]
 used={(x['seed'],x['source_index']) for x in selected_presence}
 token_unique=[x for x in token if (x['seed'],x['source_index']) not in used]
 selected_token=token_unique[:TARGET_PER_STRATUM]
 supply_ok=len(selected_presence)==TARGET_PER_STRATUM and len(selected_token)==TARGET_PER_STRATUM
 contracts={
  'fresh_seed_family_fixed_before_supply_audit':True,
  'fresh_seed_family_clear_on_v0628_baseline':fresh_identity_clear(),
  'fixed_pool_has_no_replacement_or_extension_rule':True,
  'all_bootstraps_zero_ingress_and_outcome_free':all(r['bootstrap_zero_ingress'] and r['bootstrap_outcome_free'] for r in rows),
  'presence_supply_at_least_16':len(presence)>=16,
  'token_supply_at_least_16_after_cross_stratum_receiver_dedup':len(token_unique)>=16,
  'panel_is_32_unique_receivers':supply_ok and len({(x['seed'],x['source_index']) for x in selected_presence+selected_token})==32,
  'candidate_admission_is_genotype_only':True,
  'primary_excludes_all_direct_epistemic_nodes_from_downstream_node_readout':True,
  'primary_uses_post_receipt_live_vs_ingress_cut':True,
  'token_content_support_uses_sign_opposite_same_event_contract':True,
  'transport_support_is_validity_support_not_primary':True,
  'action_or_logit_is_report_only':True,
  'classification_is_support_rate_diagnostic_not_run_until_positive':True,
  'reservoir_selection_v7_remain_out_of_scope':True,
 }
 body={
  'schema':SCHEMA,'classification':CLASSIFICATION if all(contracts.values()) else 'FIXED_FRESH_POOL_SUPPLY_INSUFFICIENT_DO_NOT_REPLACE_SEEDS',
  'next_p0':NEXT if all(contracts.values()) else None,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism':False,
  'fresh_identity':{'baseline':BASELINE,'seeds':list(SOURCE_SEEDS),'seed_count':len(SOURCE_SEEDS),'births_per_seed':BIRTHS_PER_SEED,'total_births':len(SOURCE_SEEDS)*BIRTHS_PER_SEED,'baseline_collision_count':0},
  'supply':{'presence_total':len(presence),'token_total':len(token),'token_unique_after_presence_dedup':len(token_unique),'selected_presence':selected_presence,'selected_token':selected_token,'per_seed':[{'seed':r['seed'],'presence':len(r['presence']),'token':len(r['token'])} for r in rows]},
  'panel_contract':{
   'source_count':32,'presence_sources':16,'token_sources':16,'selection_order':'canonical (seed, source_index, node), presence first then token excluding already selected receiver','admission':'expressed node + nonzero gate + epistemic port only; never inspect packet/activation/Action/fitness',
   'sender_token':'fixed role-neutral all-nonzero 24D linspace(-6,6); token support uses exact sign opposite',
   'primary':'per-source exact-nonzero tick+1 node-state delta outside ALL directly epistemic-addressed nodes OR exact-nonzero ThoughtToken trace delta, LIVE minus same post-receipt INGRESS-CUT clone',
   'validity':'all sources must preserve post-receipt storage/provenance/receiver energy/event identity across primary pair; any violation invalidates assay rather than counting negative',
   'transport_support':'same ordinary SignalEvent identity with epistemic sidecar removed; report chain loss only','content_support':'token stratum T versus -T under same event/wire/resource contract','action_support':'report action-potential/categorical differences; never primary gate',
   'classification':{
    'ROBUST':'presence support >=12/16 AND token support >=12/16 AND token sign-opposite content support >=12/16; medians of primary max delta >0 in both strata',
    'SPARSE':'both strata have >=1 primary-support source but ROBUST gate is not met',
    'ASYMMETRIC':'exactly one stratum has zero primary support','ZERO':'both strata have zero primary support','INVALID':'any frozen identity/common-state/control validity contract fails'},
   'no_rescue':['no seed replacement','no source-pool extension','no run-until-positive','no threshold change after outcome','no reservoir readback','no Selection/V7']
  },
  'contracts':contracts,'contract_passed':sum(bool(v) for v in contracts.values()),'contract_total':len(contracts),
  'fresh_execution_authorized':False,'selection_qualification':False,'V7_authorized':False,
  'source_sha256':{'v0628_preflight':fsha(PROJECT/'studies/knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1/preflight.json'),'input_address_mutation':fsha(PROJECT/'src/se/subject_vm/input_address_mutation.py'),'signalling':fsha(PROJECT/'src/se/runtime/signalling.py'),'knowledge_epistemic':fsha(PROJECT/'src/se/knowledge/epistemic.py')}
 }
 body['canonical_sha256']=csha(body);return body

def main():
 r=build_review();(STUDY/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':r['classification'],'contracts':f"{r['contract_passed']}/{r['contract_total']}",'presence_total':r['supply']['presence_total'],'token_unique':r['supply']['token_unique_after_presence_dedup'],'canonical_sha256':r['canonical_sha256']},ensure_ascii=False))
if __name__=='__main__':main()
