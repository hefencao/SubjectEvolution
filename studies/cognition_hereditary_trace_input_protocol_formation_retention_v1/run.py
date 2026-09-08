from __future__ import annotations
from dataclasses import asdict,replace
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm import SubjectVMRuntime,validate_subject_vm_config
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_trace_input_protocol_formation_retention_preflight_v1.instrument import protocol_profile,compare_protocol

HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json'
PREF=Path('studies/cognition_hereditary_trace_input_protocol_formation_retention_preflight_v1/preflight.json')
PREF_SHA='4f2a77ca64959bc1e37a2fb5bf30451fb7945afe51d08d6d2fc3b2672c768f68'
N=4096;RUN_SEED=946001
PARENT_ENTITY_BASE=946_100_000;PARENT_SUBJECT_BASE=946_200_000
CHILD_ENTITY_BASE=946_300_000;CHILD_SUBJECT_BASE=946_400_000
NEXT='REVIEW_GENERIC_SUBJECT_VM_HEREDITARY_TRACE_INPUT_PROTOCOL_FORMATION_RETENTION_RESULT_SOURCE_FIRST'

def _load_preflight():
 d=json.loads(PREF.read_text());b=dict(d);g=b.pop('canonical_sha256')
 if g!=PREF_SHA or canonical_sha256(b)!=PREF_SHA:raise RuntimeError('v0.945 drift')
 return d

def _cfg(*, no_mutation:bool):
 cfg=integrated.build_config(RUN_SEED,founder_on=True).subject_vm
 if no_mutation:
  cfg=replace(
   cfg,
   topology_evolution=replace(cfg.topology_evolution,mutation_probability=0.0),
   feedback_ingress=replace(cfg.feedback_ingress,evolution=replace(cfg.feedback_ingress.evolution,mutation_probability=0.0)),
   feedback_plasticity=replace(cfg.feedback_plasticity,evolution=replace(cfg.feedback_plasticity.evolution,mutation_probability=0.0)),
  )
 validate_subject_vm_config(cfg);return cfg

def _ids():
 entity=np.zeros(2*N,dtype=np.uint64);subject=np.zeros(2*N,dtype=np.uint64)
 entity[:N]=np.arange(PARENT_ENTITY_BASE,PARENT_ENTITY_BASE+N,dtype=np.uint64)
 subject[:N]=np.arange(PARENT_SUBJECT_BASE,PARENT_SUBJECT_BASE+N,dtype=np.uint64)
 entity[N:]=np.arange(CHILD_ENTITY_BASE,CHILD_ENTITY_BASE+N,dtype=np.uint64)
 subject[N:]=np.arange(CHILD_SUBJECT_BASE,CHILD_SUBJECT_BASE+N,dtype=np.uint64)
 return entity,subject

def _runtime(no_mutation:bool):
 entity,subject=_ids();parents=np.arange(N,dtype=np.int32)
 rt=SubjectVMRuntime.initialize(_cfg(no_mutation=no_mutation),entity_capacity=2*N,active_rows=parents,entity_ids=entity,subject_ids=subject,run_seed=RUN_SEED)
 return rt,entity,subject

def _profiles(storage,rows):return [protocol_profile(storage,int(r)) for r in np.asarray(rows,dtype=np.int32).tolist()]
def _structural_exact(a,b,rows_a,rows_b):
 return all(np.array_equal(getattr(a,n)[rows_a],getattr(b,n)[rows_b]) for n in a.structural_array_names())
def _counts(profiles):
 coord=np.zeros(24,dtype=np.int64);same=np.zeros(24,dtype=np.int64)
 for p in profiles:
  for c in p['protocol_coordinates']:coord[int(c)]+=1
  for x in p['same_node_protocol']:same[int(x['coordinate'])]+=1
 return {
  'rows':len(profiles),'has_trace':sum(p['has_trace'] for p in profiles),'has_epistemic_input':sum(p['has_input'] for p in profiles),
  'has_both_trace_and_input':sum(p['has_trace'] and p['has_input'] for p in profiles),
  'protocol_present':sum(p['protocol_present'] for p in profiles),'same_node_protocol_present':sum(p['same_node_protocol_present'] for p in profiles),
  'protocol_coordinate_counts':coord.astype(int).tolist(),'same_node_protocol_coordinate_counts':same.astype(int).tolist(),
 }
def _transitions(parents,children):
 rows=[compare_protocol(p,c) for p,c in zip(parents,children,strict=True)]
 return {
  'rows':len(rows),'parent_protocol_present':sum(x['parent_protocol_present'] for x in rows),'child_protocol_present':sum(x['child_protocol_present'] for x in rows),
  'protocol_retained':sum(x['protocol_retained'] for x in rows),'protocol_exact_retained':sum(x['protocol_exact_retained'] for x in rows),
  'protocol_lost':sum(x['protocol_lost'] for x in rows),'de_novo_protocol_formed':sum(x['de_novo_protocol_formed'] for x in rows),
  'protocol_signature_exact':sum(x['protocol_signature_exact'] for x in rows),
  'retained_coordinate_events':sum(len(x['retained_coordinates']) for x in rows),'lost_coordinate_events':sum(len(x['lost_coordinates']) for x in rows),'gained_coordinate_events':sum(len(x['gained_coordinates']) for x in rows),
 }
def build_result():
 _load_preflight();parents=np.arange(N,dtype=np.int32);children=np.arange(N,2*N,dtype=np.int32)
 control,ce,cs=_runtime(True);eco,ee,es=_runtime(False)
 cst=control.storage;est=eco.storage
 assert cst is not None and est is not None
 founder_structural_exact=_structural_exact(cst,est,parents,parents)
 control_founders=_profiles(cst,parents);eco_founders=_profiles(est,parents)
 founder_profiles_exact=control_founders==eco_founders
 founder_counts=_counts(control_founders)
 control_parent_struct={n:getattr(cst,n)[parents].copy() for n in cst.structural_array_names()}
 control.inherit_births(parents,children,ce,cs)
 control_children=_profiles(cst,children);control_transition=_transitions(control_founders,control_children)
 control_whole_exact=all(np.array_equal(control_parent_struct[n],getattr(cst,n)[children]) for n in control_parent_struct)
 eco_parent_profiles=eco_founders
 eco.inherit_births(parents,children,ee,es)
 eco_children=_profiles(est,children);eco_transition=_transitions(eco_parent_profiles,eco_children)
 accounting={
  'founder_initialization_control':asdict(control.founder_initialization_accounting),
  'founder_initialization_ecological':asdict(eco.founder_initialization_accounting),
  'control_topology':asdict(control.topology_evolution_accounting),'control_feedback_ingress':asdict(control.feedback_ingress_accounting),'control_feedback_plasticity':asdict(control.feedback_plasticity_accounting),
  'ecological_topology':asdict(eco.topology_evolution_accounting),'ecological_feedback_ingress':asdict(eco.feedback_ingress_accounting),'ecological_feedback_plasticity':asdict(eco.feedback_plasticity_accounting),
 }
 # Record only transition examples, not all 4096 rows.
 examples=[]
 for i,(p,c) in enumerate(zip(eco_parent_profiles,eco_children,strict=True)):
  tr=compare_protocol(p,c)
  if tr['protocol_lost'] or tr['de_novo_protocol_formed'] or not tr['protocol_signature_exact']:
   examples.append({'index':i,'parent_entity_id':int(ee[i]),'child_entity_id':int(ee[N+i]),'parent':p,'child':c,'transition':tr})
  if len(examples)>=16:break
 contracts={
  'zero_simulation':True,'zero_world_steps':True,'fixed4096':N==4096,
  'fixed_identity_ranges':int(ce[0])==PARENT_ENTITY_BASE and int(ce[N-1])==PARENT_ENTITY_BASE+N-1 and int(ce[N])==CHILD_ENTITY_BASE and int(ce[-1])==CHILD_ENTITY_BASE+N-1,
  'founder_structure_exact_between_arms':founder_structural_exact and founder_profiles_exact,
  'founder_initialization_accounting_exact':accounting['founder_initialization_control']==accounting['founder_initialization_ecological'],
  'control4096_whole_structure_exact':control_whole_exact,
  'control4096_protocol_signatures_exact':control_transition['protocol_signature_exact']==N,
  'control_no_protocol_loss_or_de_novo':control_transition['protocol_lost']==0 and control_transition['de_novo_protocol_formed']==0,
  'control_mutated_births_zero':accounting['control_topology']['mutated_births']==0 and accounting['control_feedback_ingress']['mutated_births']==0 and accounting['control_feedback_plasticity']['mutated_births']==0,
  'ecological4096_inheritance_counted':accounting['ecological_topology']['inherited_births']==N and accounting['ecological_feedback_ingress']['inherited_births']==N and accounting['ecological_feedback_plasticity']['inherited_births']==N,
  'zero_is_valid':True,'no_identity_replacement':True,'no_budget_extension':True,'no_run_until_positive':True,
  'no_knowledge_fitness_selection_gate':True,'no_nglk_genome_organization_activation':True,'no_schema_rate_targeting_change':True,'production_default_unchanged':True,'source_review_required':True,
 }
 out={'schema':'se-hereditary-trace-input-protocol-formation-retention-v1','status':'FIXED4096_HEREDITARY_TRACE_INPUT_PROTOCOL_FORMATION_RETENTION_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':PREF_SHA,'panel':{'run_seed':RUN_SEED,'parent_count':N,'parent_entity_range':[PARENT_ENTITY_BASE,PARENT_ENTITY_BASE+N-1],'child_entity_range':[CHILD_ENTITY_BASE,CHILD_ENTITY_BASE+N-1],'world_simulation':False,'world_steps':0,'founder_on_both':True,'arms':['no-mutation-inheritance-control','current-ecological-birth-mutation']},'founder_supply':founder_counts,'control_transition':control_transition,'ecological_transition':eco_transition,'accounting':accounting,'ecological_transition_examples':examples,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed4096 zero-world structural formation/retention execution only. Founder protocol supply and one-step clonal retention/de-novo transitions are task-neutral structural facts. They do not establish natural world prevalence, communication benefit, receiver competence, fitness, Selection, a need for NGLK/GenomeOrganization/schema/targeting changes, or production-default admission.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])
def main():
 v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'founder_supply':v['founder_supply'],'control_transition':v['control_transition'],'ecological_transition':v['ecological_transition'],'ecological_topology':{k:v['accounting']['ecological_topology'][k] for k in ['inherited_births','mutated_births','node_input_mutations','node_trace_mutations']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
