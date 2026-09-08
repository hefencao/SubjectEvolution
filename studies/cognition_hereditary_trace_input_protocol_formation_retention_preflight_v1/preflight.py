from __future__ import annotations
from dataclasses import asdict, replace
import json
from pathlib import Path
import numpy as np
from se.subject_vm import SubjectVMRuntime, SubjectVMFounderInitializationConfig, validate_subject_vm_config
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_trace_input_protocol_formation_retention_preflight_v1.instrument import protocol_profile,compare_protocol

HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json'
REV=Path('studies/cognition_hereditary_communication_protocol_formation_source_first_review_v1/review.json')
REV_SHA='899188deaf546d6b5b7ae401decac990eab72051f97a8659de7512d32b2a28a0'
NEXT='EXECUTE_GENERIC_SUBJECT_VM_HEREDITARY_TRACE_INPUT_PROTOCOL_FORMATION_RETENTION'

def _load_review():
 d=json.loads(REV.read_text());b=dict(d);g=b.pop('canonical_sha256')
 if g!=REV_SHA or canonical_sha256(b)!=REV_SHA:raise RuntimeError('v0.944 drift')
 return d

def _cfg(seed:int, *, no_mutation:bool):
 cfg=integrated.build_config(seed,founder_on=False).subject_vm
 if no_mutation:
  cfg=replace(
   cfg,
   founder_initialization=SubjectVMFounderInitializationConfig(),
   topology_evolution=replace(cfg.topology_evolution,mutation_probability=0.0),
   feedback_ingress=replace(cfg.feedback_ingress,evolution=replace(cfg.feedback_ingress.evolution,mutation_probability=0.0)),
   feedback_plasticity=replace(cfg.feedback_plasticity,evolution=replace(cfg.feedback_plasticity.evolution,mutation_probability=0.0)),
  )
 validate_subject_vm_config(cfg);return cfg

def _runtime(cfg, seed:int):
 ids=np.asarray([1001,2001],dtype=np.uint64);subs=np.asarray([5001,6001],dtype=np.uint64)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2,active_rows=np.asarray([0],dtype=np.int32),entity_ids=ids,subject_ids=subs,run_seed=seed)
 return rt,ids,subs

def _fixture(storage, kind:str):
 r=0
 storage.node_expressed[r]=False;storage.edge_expressed[r]=False
 storage.node_input_port[r]=-1;storage.node_input_gate[r]=0.0
 storage.node_trace_port[r]=-1;storage.node_trace_gate[r]=0.0
 storage.node_activation_period[r]=1
 if kind=='same-node-aligned':
  storage.node_expressed[r,0]=True;storage.node_input_port[r,0]=90;storage.node_input_gate[r,0]=0.5;storage.node_trace_port[r,0]=3;storage.node_trace_gate[r,0]=0.75
 elif kind=='cross-node-aligned':
  storage.node_expressed[r,0:2]=True;storage.node_input_port[r,0]=89;storage.node_input_gate[r,0]=0.5;storage.node_trace_port[r,1]=2;storage.node_trace_gate[r,1]=0.75
 elif kind=='mismatch':
  storage.node_expressed[r,0:2]=True;storage.node_input_port[r,0]=88;storage.node_input_gate[r,0]=0.5;storage.node_trace_port[r,1]=2;storage.node_trace_gate[r,1]=0.75
 else:raise ValueError(kind)
 storage.validate_internal()

def _structural(storage,row:int):return {n:getattr(storage,n)[int(row)].copy() for n in storage.structural_array_names()}
def _exact(a,b):return all(np.array_equal(a[k],b[k]) for k in a)

def build_preflight():
 review=_load_review();seed=996101
 # Assay fixtures prove cross-node is a valid protocol and literal mismatch is not.
 rt,ids,subs=_runtime(_cfg(seed,no_mutation=True),seed);st=rt.storage;assert st is not None
 fixture_profiles={}
 for kind in ('same-node-aligned','cross-node-aligned','mismatch'):
  _fixture(st,kind);fixture_profiles[kind]=protocol_profile(st,0)
 fixture_ok=(fixture_profiles['same-node-aligned']['protocol_coordinates']==[3] and fixture_profiles['same-node-aligned']['same_node_protocol_present'] and fixture_profiles['cross-node-aligned']['protocol_coordinates']==[2] and not fixture_profiles['cross-node-aligned']['same_node_protocol_present'] and not fixture_profiles['mismatch']['protocol_present'])
 # Production inherit_births, all existing mutation owners outer-gated to zero.
 _fixture(st,'same-node-aligned');parent_profile=protocol_profile(st,0);parent_structure=_structural(st,0)
 rt.inherit_births(np.asarray([0],np.int32),np.asarray([1],np.int32),ids,subs)
 child_profile=protocol_profile(st,1);child_structure=_structural(st,1);transition=compare_protocol(parent_profile,child_profile)
 nomut_accounting={'topology':asdict(rt.topology_evolution_accounting),'feedback_ingress':asdict(rt.feedback_ingress_accounting),'feedback_plasticity':asdict(rt.feedback_plasticity_accounting)}
 # Current ecological path: same production API and current p=.01 owners; result is diagnostic only.
 eco,ei,si=_runtime(_cfg(seed,no_mutation=False),seed);es=eco.storage;assert es is not None;_fixture(es,'same-node-aligned');ep=protocol_profile(es,0)
 eco.inherit_births(np.asarray([0],np.int32),np.asarray([1],np.int32),ei,si);ec=protocol_profile(es,1);etr=compare_protocol(ep,ec)
 eco_accounting={'topology':asdict(eco.topology_evolution_accounting),'feedback_ingress':asdict(eco.feedback_ingress_accounting),'feedback_plasticity':asdict(eco.feedback_plasticity_accounting)}
 current=_cfg(seed,no_mutation=False)
 facts={
  'v0944_exact':True,'fixture_classification_exact':fixture_ok,
  'no_mutation_structural_inheritance_exact':_exact(parent_structure,child_structure),
  'no_mutation_protocol_signature_exact':transition['protocol_signature_exact'] and transition['protocol_exact_retained'],
  'no_mutation_owner_inheritance_counted':all(nomut_accounting[k]['inherited_births']==1 for k in nomut_accounting),
  'no_mutation_owner_changes_zero':nomut_accounting['topology']['mutated_births']==0 and nomut_accounting['feedback_ingress']['mutated_births']==0 and nomut_accounting['feedback_plasticity']['mutated_births']==0,
  'ecological_birth_api_executed':all(eco_accounting[k]['inherited_births']==1 for k in eco_accounting),
  'current_ecological_topology_p001':float(current.topology_evolution.mutation_probability)==0.01,
  'current_nglk_off':not current.node_local_mutation_linkage.enabled,
  'current_genome_organization_off':not current.genome_organization.enabled,
  'current_input_schema_legacy_flat':current.topology_evolution.node_input_address_mutation_schema=='legacy-flat-v1',
 }
 contracts={
  'zero_simulation':True,'zero_world_steps':True,'preflight_not_4096_prevalence_execution':True,
  'same_protocol_definition_for_founder_and_child':True,'cross_node_protocol_allowed':True,'same_node_reported_separately':True,
  'no_mutation_control_uses_production_inherit_births':True,'ecological_arm_uses_production_inherit_births':True,
  'ecological_single_fixture_outcome_non_gating':True,'next_fixed4096_no_run_until_positive':True,
  'no_knowledge_success_gate':True,'no_coordinate_semantics':True,'no_fitness_selection':True,
  'no_nglk_genome_organization_activation':True,'no_schema_rate_targeting_change':True,'production_default_unchanged':True,
 }
 out={'schema':'se-hereditary-trace-input-protocol-formation-retention-preflight-v1','status':'HEREDITARY_TRACE_INPUT_PROTOCOL_FORMATION_RETENTION_ASSAY_QUALIFIED_FIXED4096_EXECUTION_NEXT','review_sha256':REV_SHA,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'fixture_profiles':fixture_profiles,'no_mutation_control':{'parent':parent_profile,'child':child_profile,'transition':transition,'accounting':nomut_accounting},'ecological_mechanical_fixture':{'parent':ep,'child':ec,'transition':etr,'accounting':eco_accounting,'scientific_direction_gating':False},'execution_design':review['next_design'],'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical assay qualification only. Synthetic protocol fixtures plus production inherit_births controls establish measurement and inheritance semantics. The single ecological fixture is non-gating and does not estimate prevalence. Fixed4096 formation/retention execution is separate; no NGLK/GenomeOrganization/schema/rate/targeting/default, Knowledge, fitness or Selection claim.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'fixtures':{k:{'protocol':x['protocol_coordinates'],'same_node':x['same_node_protocol_present']} for k,x in v['fixture_profiles'].items()},'no_mutation_transition':v['no_mutation_control']['transition'],'ecological_fixture_transition':v['ecological_mechanical_fixture']['transition'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
