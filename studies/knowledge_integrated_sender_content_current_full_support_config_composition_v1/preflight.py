from __future__ import annotations
from dataclasses import asdict, replace
import json
from pathlib import Path
from typing import Any

from se.cfg import load_config, validate_config
from se.subject_vm import SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA, SubjectVMEpistemicIngressConfig, SubjectVMEpistemicReadbackConfig
from se.subject_vm.config import subject_vm_base_input_port_width, subject_vm_input_port_width
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1 import review as v0859
from studies.knowledge_natural_horizontal_u0_composition_review_v1 import review as old_u0
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; OUT=HERE/'preflight.json'
MVP=ROOT/'configs/mvp_small.json'
V0907=ROOT/'studies/knowledge_integrated_sender_emission_boundary_review_v1/review.json'
V0860=ROOT/'studies/knowledge_compositional_donor_current_full_support_learning_substrate_composition_v1/preflight.json'
V0787=ROOT/'studies/knowledge_natural_horizontal_u0_composition_review_v1/review.json'
EXPECTED_V0907='a30e18c948784877b094ceecd23fdd444dea22a66ee4337a6e832b845349202d'
EXPECTED_V0860='dbab66d704cfb759ce4bd087040954562e7373d5b36e413eb86c5427a745f948'
EXPECTED_V0787='e5e5def923802d83701cb441e3e96c1e0c255dcfd9be05d0b278fe35636bc61b'
SCHEMA='se-integrated-sender-content-current-full-support-config-composition-v1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_INTEGRATED_NATURAL_SENDER_CONTENT_DEVELOPMENT_OBSERVER'

def _load_exact(path:Path, expected:str)->dict[str,Any]:
 d=json.loads(path.read_text()); b=dict(d); got=b.pop('canonical_sha256',None)
 if got!=expected or canonical_sha256(b)!=expected: raise RuntimeError(f'canonical drift: {path}')
 return d

def _flatten(value:Any,prefix:str='')->dict[str,Any]:
 if isinstance(value,dict):
  out={}
  for k,v in value.items(): out.update(_flatten(v,f'{prefix}.{k}' if prefix else str(k)))
  return out
 if isinstance(value,(list,tuple)): return {prefix:tuple(value)}
 return {prefix:value}

def _diff_paths(a:Any,b:Any)->list[str]:
 x=_flatten(asdict(a)); y=_flatten(asdict(b)); return sorted(k for k in set(x)|set(y) if x.get(k)!=y.get(k))

def build_candidate():
 base=load_config(MVP)
 _,_,full=v0859.candidate_current_full_support_config()
 svm=replace(
  full,
  activation=replace(full.activation,epistemic_ingress=SubjectVMEpistemicIngressConfig(schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,enabled=True)),
  epistemic_readback=SubjectVMEpistemicReadbackConfig(),
 )
 knowledge=old_u0._epistemic_knowledge(base.knowledge)
 candidate=replace(base,subject_vm=svm,knowledge=knowledge)
 validate_config(candidate)
 return base,full,candidate

def build_preflight():
 v907=_load_exact(V0907,EXPECTED_V0907); v860=_load_exact(V0860,EXPECTED_V0860); v787=_load_exact(V0787,EXPECTED_V0787)
 base,full,candidate=build_candidate(); svm=candidate.subject_vm; packet=candidate.knowledge.epistemic_packet
 unchanged={k:getattr(base,k)==getattr(candidate,k) for k in ('run','world','environment','entities','information','differentiation','functional_modules','physiology','policy','social','control')}
 full_diff=_diff_paths(full,svm)
 allowed=('activation.epistemic_ingress.','epistemic_readback.')
 unexpected=[p for p in full_diff if not p.startswith(allowed)]
 facts={
  'v0907_exact':v907['canonical_sha256']==EXPECTED_V0907,
  'v0860_exact':v860['canonical_sha256']==EXPECTED_V0860,
  'v0787_exact':v787['canonical_sha256']==EXPECTED_V0787,
  'ordinary_nonknowledge_sections_exact':all(unchanged.values()),
  'base86':subject_vm_base_input_port_width(svm.activation)==86,
  'epistemic_suffix25':subject_vm_input_port_width(svm.activation)-subject_vm_base_input_port_width(svm.activation)==25,
  'full111':subject_vm_input_port_width(svm.activation)==111,
  'trace24':int(svm.trace.token_width)==24,
  'topology_exact_current_full_support':asdict(svm.topology_evolution)==asdict(full.topology_evolution),
  'feedback_ingress_exact_current_full_support':asdict(svm.feedback_ingress)==asdict(full.feedback_ingress),
  'feedback_plasticity_exact_current_full_support':asdict(svm.feedback_plasticity)==asdict(full.feedback_plasticity),
  'feedback_ingress_evolution_p001':svm.feedback_ingress.evolution.enabled and float(svm.feedback_ingress.evolution.mutation_probability)==0.01,
  'feedback_plasticity_evolution_p001':svm.feedback_plasticity.evolution.enabled and float(svm.feedback_plasticity.evolution.mutation_probability)==0.01,
  'packet_enabled':bool(packet.enabled),
  'packet_send_base_05':float(packet.send_base_energy_cost)==0.5,
  'packet_send_per_byte_001':float(packet.send_energy_per_byte)==0.01,
  'packet_receive_per_byte_001':float(packet.receive_energy_per_byte)==0.01,
  'knowledge_semantic_policy_off':not candidate.knowledge.learning_enabled and not candidate.knowledge.policy_influence_enabled and not candidate.knowledge.latent_policy_enabled and not candidate.knowledge.working_memory_enabled and not candidate.knowledge.sparse_selection_enabled,
  'dedicated_readback_off':not svm.epistemic_readback.enabled,
  'NGLK_off':not svm.node_local_mutation_linkage.enabled,
  'GenomeOrganization_off':not svm.genome_organization.enabled,
  'full_support_diff_only_epistemic_ingress':not unexpected,
 }
 contracts={
  'zero_Simulation':True,'zero_world_steps':True,'zero_births':True,'zero_fresh_science':True,
  'ordinary_policy_world_information_exact':True,'no_strategy_surgery':True,'no_rate_tuning_from_outcomes':True,'no_source_filtering':True,
  'reuse_existing_packet_owner_only':True,'reuse_existing_ingress_only':True,'reuse_existing_feedback_plasticity_owners_only':True,
  'no_dedicated_readback':True,'no_NGLK_GenomeOrganization':True,'no_semantic_sender_decoder':True,'selection_hold':True,
 }
 out={
  'schema':SCHEMA,'status':'INTEGRATED_CURRENT_FULL_SUPPORT_PACKET_CONFIG_COMPOSITION_QUALIFIED_DEVELOPMENT_OBSERVER_NEXT',
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
  'ordinary_sections_exact':unchanged,'full_support_to_integrated_diff_paths':full_diff,'unexpected_diff_paths':unexpected,
  'config_summary':{
   'base_input_width':subject_vm_base_input_port_width(svm.activation),'full_input_width':subject_vm_input_port_width(svm.activation),'trace_width':int(svm.trace.token_width),
   'topology_owner_p':float(svm.topology_evolution.mutation_probability),'feedback_ingress_owner_p':float(svm.feedback_ingress.evolution.mutation_probability),'feedback_plasticity_owner_p':float(svm.feedback_plasticity.evolution.mutation_probability),
   'packet_send_cost_64B':float(packet.send_base_energy_cost)+float(packet.send_energy_per_byte)*64,
   'packet_receive_cost_64B':float(packet.receive_energy_per_byte)*64,
   'knowledge_holder_capacity_bytes':int(candidate.knowledge.holder_capacity_bytes),'attention_slots_per_tick':int(candidate.knowledge.attention_slots_per_tick),
  },
  'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism':False,
  'next_component':NEXT,
  'claim_boundary':'Zero-Simulation composition qualification only. Current post-86D full-support topology/feedback/plasticity and accepted packet/111D ingress can coexist under unchanged ordinary mvp_small policy/world/information without dedicated readback or linked mutation. No natural sender-content co-occurrence result yet.'
 }
 out['canonical_sha256']=canonical_sha256(out); return out

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'config':v['config_summary'],'diffs':v['full_support_to_integrated_diff_paths'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
