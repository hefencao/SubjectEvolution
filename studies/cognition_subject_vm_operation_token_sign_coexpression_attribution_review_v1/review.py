from __future__ import annotations
import hashlib,json,sys
from collections import Counter
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
RESULT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1')
sys.path.insert(0,str(PROJECT))
from studies.cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1.pipeline import subject_vm_profile
SCHEMA='se-cognition-subject-vm-operation-token-sign-coexpression-attribution-review-v1'
FAMILIES=('entity','relation','item','action','argument','query')
def c(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def build()->dict[str,Any]:
 raw=json.loads((RESULT/'raw.json').read_text());ass=json.loads((RESULT/'assessment.json').read_text())
 if raw['canonical_sha256']!='1449c35f49d6875e291d44a43d2a336b8f62818dcd5a8a8b9a6d642cf2db5d9a':raise RuntimeError('raw drift')
 if ass['canonical_sha256']!='aa1d575247649bc5d9e8392d3251449980cddc65db5d863afb5c926632d6977a':raise RuntimeError('assessment drift')
 family={};cancel_sources={};neg_sources={};zero_sources={}
 for name in FAMILIES:
  t=Counter();cs=ns=zs=0
  for src in raw['sources']:
   m=src['aggregate']['families'][name];t.update({k:int(v) for k,v in m.items()})
   cs+=int(int(m.get('cancellation',0))>0);ns+=int(int(m.get('nonzero',0))>int(m.get('positive',0)));zs+=int(int(m.get('executed',0))>int(m.get('nonzero',0)))
  family[name]={**dict(t),'negative_only_rows':int(t['nonzero']-t['positive']),'executed_zero_rows':int(t['executed']-t['nonzero']),'cancellation_source_support':cs,'negative_only_row_source_support':ns,'executed_zero_row_source_support':zs,'structural_equals_executed':t['structural']==t['executed']}
 co=Counter();standing=Counter();world=Counter()
 for src in raw['sources']:
  co.update({k:int(v) for k,v in src['aggregate']['coexpression'].items()})
  for g in src['standing']['generations']:standing.update({k:int(v) for k,v in g['topology_delta'].items() if isinstance(v,int)})
  world.update({k:int(v) for k,v in src['world_topology_accounting'].items() if isinstance(v,int)})
 st=subject_vm_profile('standing').topology_evolution;ec=subject_vm_profile('ecological').topology_evolution
 cfg={'standing_owner_probability':float(st.mutation_probability),'ecological_owner_probability':float(ec.mutation_probability),'node_bias_probability':float(st.node_bias_probability),'node_retention_probability':float(st.node_retention_probability),'node_period_probability':float(st.node_period_probability),'gate_min':float(st.gate_min),'gate_max':float(st.gate_max),'gate_mutation_std':float(st.gate_mutation_std),'trace_gate_signed':float(st.gate_min)<0<float(st.gate_max),'input_gate_signed':float(st.gate_min)<0<float(st.gate_max),'edge_gate_signed':float(st.gate_min)<0<float(st.gate_max)}
 body={'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_FROZEN_ATTRIBUTION','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'fresh428_raw_rerun':False,'fresh428_assessor_rerun':False,
 'formal':{'classification':ass['classification'],'assessment_canonical_sha256':ass['canonical_sha256'],'assessment_file_sha256':fsha(RESULT/'assessment.json'),'action_chain':ass['primary_action_chain'],'coexpression_source_support':ass['coexpression_diagnostics']},
 'row_attribution':{'family':family,'coexpression_row_totals':dict(co),'all_families_structural_equal_executed':all(family[x]['structural_equals_executed'] for x in FAMILIES),'all_family_same_port_cancellation_zero':all(int(family[x]['cancellation'])==0 for x in FAMILIES)},
 'mutation_context':{'standing':{k:int(standing[k]) for k in ('mutated_births','node_input_mutations','node_input_presence_mutations','node_input_address_mutations','node_trace_mutations','node_operator_mutations','node_phase_mutations','edge_routing_mutations','edge_parameter_mutations')},'ecological':{k:int(world[k]) for k in ('mutated_births','node_input_mutations','node_input_presence_mutations','node_input_address_mutations','node_trace_mutations','node_operator_mutations','node_phase_mutations','edge_routing_mutations','edge_parameter_mutations')},'config':cfg},
 'identifiability':{'token_product':'node_value * node_trace_gate','negative_product_owner_identified':False,'zero_product_after_executed_trace_host_means_node_value_zero_when_same_port_cancellation_absent':True,'trace_gate_sign_persisted_in_raw':False,'node_value_sign_persisted_in_raw':False,'input_edge_component_signs_persisted_in_raw':False,'candidate_time_genotype_persisted':False,'standing_or_specific_mutation_cause_identified':False},
 'decision':{'trace_width_factorization_supported':False,'rate_or_generation_change_supported':False,'candidate_consumer_repair_supported':False,'binder_repair_supported':False,'bounded_sign_decomposition_observer_preflight_next':True,'fresh_execution_authorized':False,'selection_qualification':False,'V7_authorized':False,'next_p0':'PREFLIGHT_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_SIGN_DECOMPOSITION_OBSERVER'},
 'classification':'PRODUCT_SIGN_AND_SAME_ACTIVATION_COMPOSITION_GAP_CONFIRMED_EXECUTION_AND_CANCELLATION_NOT_DOMINANT_COMPONENT_SIGN_OWNER_NOT_IDENTIFIABLE_SIGN_DECOMPOSITION_OBSERVER_PREFLIGHT_NEXT',
 'claim_boundary':'Frozen428 bounded raw/source attribution only. Confirms product-sign and same-activation composition gaps while excluding host-execution and same-port cancellation as dominant explanations. It cannot identify trace-gate versus node-dynamics/input/edge sign owners because component signs and candidate-time genotype were not persisted. No mechanism/rate/generation change, fresh execution, Selection or V7.'}
 body['canonical_sha256']=c(body);return body
if __name__=='__main__':
 v=build();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'action_negative_rows':v['row_attribution']['family']['action']['negative_only_rows'],'action_entity_rows':v['row_attribution']['coexpression_row_totals']['action_entity']}))
