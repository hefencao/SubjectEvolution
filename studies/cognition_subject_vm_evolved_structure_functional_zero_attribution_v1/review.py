from __future__ import annotations
import hashlib, json, math
from collections import Counter
from pathlib import Path
import numpy as np
from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config

STUDY=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_evolved_structure_input_trace_causal_transfer_v1')
RAW=ROOT/'raw.json'; ASSESS=ROOT/'assessment.json'
SCHEMA='se-cognition-subject-vm-evolved-structure-functional-zero-attribution-v1'
EXTERNAL_SLOTS=(1,2,3,4)
TRACE_PORTS=(1,2,3,4)

def csha(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()

def build_review():
 raw=json.loads(RAW.read_text()); assess=json.loads(ASSESS.read_text())
 if assess['classification']!='FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_NOT_OBSERVED_IN_FIXED_REALISTIC_BUDGET': raise RuntimeError('assessment drift')
 cfg=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='ecological')
 desc=subject_vm_input_port_descriptors(cfg.activation)
 ext_ports={int(d.path[1].split('-')[1]):int(d.flat_port) for d in desc if d.path[0]=='entity-reference' and d.path[-1]=='observed-current' and int(d.path[1].split('-')[1]) in EXTERNAL_SLOTS}
 if set(ext_ports)!=set(EXTERNAL_SLOTS): raise RuntimeError(ext_ports)
 endpoint_count=0; ext_ep=trace_ep=both_ep=matching_ep=0; active_inputs=active_traces=0
 final_trace_hist=Counter(); final_nonbootstrap_input=Counter()
 source_ext=set(); source_trace=set(); source_both=set(); source_matching=set()
 baseline_ports={0,1,2,3}
 for src in raw['sources']:
  seed=int(src['source_seed']); npz=np.load(ROOT/src['snapshot_file'])
  inp=np.asarray(npz['node_input_port']); tr=np.asarray(npz['node_trace_port'])
  endpoint_count += inp.shape[0]
  active_inputs += int(np.count_nonzero(inp>=0)); active_traces += int(np.count_nonzero(tr>=0))
  for row in range(inp.shape[0]):
   ip=set(int(x) for x in inp[row].tolist() if int(x)>=0); tp=set(int(x) for x in tr[row].tolist() if int(x)>=0)
   for x in tr[row].tolist():
    if int(x)>=0: final_trace_hist[int(x)]+=1
   for x in inp[row].tolist():
    if int(x)>=0 and int(x) not in baseline_ports: final_nonbootstrap_input[int(x)]+=1
   has_i=any(p in ip for p in ext_ports.values()); has_t=any(p in tp for p in TRACE_PORTS)
   has_m=any(ext_ports[s] in ip and s in tp for s in EXTERNAL_SLOTS)
   ext_ep+=has_i; trace_ep+=has_t; both_ep+=has_i and has_t; matching_ep+=has_m
   if has_i: source_ext.add(seed)
   if has_t: source_trace.add(seed)
   if has_i and has_t: source_both.add(seed)
   if has_m: source_matching.add(seed)
 totals=Counter(); op_trace_births=0; op_trace_sources=set()
 for src in raw['sources']:
  seed=int(src['source_seed'])
  for rec in src['records']:
   for k in ('node_input_mutations','node_input_presence_mutations','node_input_address_mutations','node_input_address_suppressed_by_presence','node_input_address_unbound_noops','node_input_address_same_noops','node_trace_mutations'):
    totals[k]+=int(rec[k])
   totals['operation_gate_hit_births']+=int(bool(rec['input_operation_gate_activity']))
   if rec['input_operation_gate_activity'] and int(rec['node_trace_mutations'])>0:
    op_trace_births+=1; op_trace_sources.add(seed)
 if endpoint_count!=768: raise RuntimeError(endpoint_count)
 if (ext_ep,trace_ep,both_ep,matching_ep)!=(0,0,0,0): raise RuntimeError('endpoint supply attribution drift')
 if active_inputs!=3075 or active_traces!=6: raise RuntimeError((active_inputs,active_traces))
 # No address retarget occurred. With 5 presence toggles and net active-binding count +3 vs 768*4 bootstrap bindings,
 # presence-on/off are algebraically identified as 4/1.
 baseline_input_bindings=768*4
 net_change=active_inputs-baseline_input_bindings
 presence_total=int(totals['node_input_presence_mutations'])
 presence_on=(presence_total+net_change)//2; presence_off=presence_total-presence_on
 if (presence_on,presence_off)!=(4,1) or int(totals['node_input_address_mutations'])!=0: raise RuntimeError('presence direction inference drift')
 p_no_external=(29/30)**presence_on
 p_no_entity_trace=(21/25)**int(totals['node_trace_mutations'])
 body={
  'schema':SCHEMA,'evidence_class':'SOURCE_ARCHITECTURE_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'frozen424_rerun_authorized':False,'assessor_rerun_authorized':False,
  'frozen_identity':{'raw_file_sha256':fsha(RAW),'assessment_file_sha256':fsha(ASSESS),'assessment_canonical_sha256':assess['canonical_sha256']},
  'endpoint_supply':{'endpoint_count':endpoint_count,'external_current_input_endpoints':ext_ep,'entity_reference_trace_endpoints':trace_ep,'both_any_endpoints':both_ep,'matching_slot_supply_endpoints':matching_ep,'external_current_source_support':len(source_ext),'entity_reference_trace_source_support':len(source_trace),'both_source_support':len(source_both),'matching_source_support':len(source_matching),'external_current_flat_ports':ext_ports,'entity_reference_trace_ports':list(TRACE_PORTS),'active_input_bindings_total':active_inputs,'active_trace_bindings_total':active_traces,'final_trace_port_histogram':{str(k):v for k,v in sorted(final_trace_hist.items())},'final_nonbootstrap_input_port_histogram':{str(k):v for k,v in sorted(final_nonbootstrap_input.items())}},
  'birth_supply':{'operation_gate_hit_births':int(totals['operation_gate_hit_births']),'node_input_mutations':int(totals['node_input_mutations']),'presence_mutations':presence_total,'presence_on_inferred':presence_on,'presence_off_inferred':presence_off,'address_mutations':int(totals['node_input_address_mutations']),'trace_mutations':int(totals['node_trace_mutations']),'same_birth_input_operation_plus_trace_births':op_trace_births,'same_birth_input_operation_plus_trace_source_support':len(op_trace_sources)},
  'reference_geometry':{'schema_tree_external_current_mass_per_presence_on':1/30,'probability_no_external_current_given_four_presence_on':p_no_external,'trace_entity_reference_mass_per_trace_mutation':4/25,'probability_no_entity_reference_trace_given_six_trace_mutations':p_no_entity_trace,'probabilities_are_reference_geometry_not_posthoc_pass_thresholds':True},
  'attribution':{'input_endpoint_supply_absent':True,'trace_endpoint_supply_absent':True,'graph_reachability_identifiable':False,'graph_reachability_reason':'required input and trace endpoint coordinates are both absent, so path viability is vacuous on frozen endpoints','generic_owner_activity_present':True,'generic_same_birth_input_trace_coassembly_present':op_trace_births>0,'coordinate_level_supply_is_current_first_explanatory_layer':True},
  'scope_boundary':{'panel_profile':'fixed neutral carrier + ecological topology owner only','standing_variation_entry_included':False,'production_full_evolvability_negative_supported':False,'task_specific_repair_authorized':False,'rate_or_budget_widening_authorized':False,'selection_qualification':False,'V7_authorized':False},
  'decision':{'classification':'ECOLOGICAL_ONLY_FUNCTIONAL_ZERO_ATTRIBUTED_TO_REQUIRED_COORDINATE_SUPPLY_ABSENCE_REACHABILITY_NOT_IDENTIFIABLE','next_p0':'REVIEW_GENERIC_SUBJECT_VM_STANDING_PLUS_ECOLOGICAL_FUNCTIONAL_SUPPLY_COMPOSITION_SOURCE_FIRST','fresh_execution_authorized':False},
 }
 body['canonical_sha256']=csha(body); return body

def main():
 v=build_review(); (STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+'\n'); print(json.dumps({'canonical_sha256':v['canonical_sha256'],'classification':v['decision']['classification']}))
if __name__=='__main__': main()
