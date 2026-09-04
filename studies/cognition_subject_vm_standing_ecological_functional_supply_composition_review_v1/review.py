from __future__ import annotations
import hashlib,json,subprocess
from dataclasses import replace
from pathlib import Path
from typing import Any
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config
from se.subject_vm.config import validate_subject_vm_config, subject_vm_input_port_width
from se.subject_vm.lifecycle import SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
V563=PROJECT/'studies/cognition_subject_vm_input_binding_production_profile_preflight_v1/preflight.json'
V460=PROJECT/'studies/d1z_subject_vm_exact_f1v16_production_unified_nglk_matched_standing_entry_supply_v1/result_summary.json'
OLD_COMMIT='a9df8a27'
SCHEMA='se-cognition-subject-vm-standing-ecological-functional-supply-composition-review-v1'

def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def git_show(path:str)->str:return subprocess.check_output(['git','show',f'{OLD_COMMIT}:{path}'],cwd=PROJECT,text=True)

def _candidate(profile:str):
 base=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile=profile)
 cfg=replace(base,topology_evolution=replace(base.topology_evolution,node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,node_input_disable_probability=0.0,node_input_presence_probability=0.65))
 validate_subject_vm_config(cfg); return base,cfg

def build_review()->dict[str,Any]:
 v563=json.loads(V563.read_text()); v460=json.loads(V460.read_text())
 old_life=git_show('src/se/subject_vm/lifecycle.py'); current_life=(PROJECT/'src/se/subject_vm/lifecycle.py').read_text()
 if 'choice = int(_draw(seed, 92) * (input_width + 1)) % (input_width + 1)' not in old_life: raise RuntimeError('historical flat input sampler authority drift')
 trace_marker='choice = int(_draw(seed, 602) * (trace_width + 1)) % (trace_width + 1)'
 if trace_marker not in old_life or trace_marker not in current_life: raise RuntimeError('generic trace sampler continuity drift')
 standing_base,standing=_candidate('standing'); eco_base,eco=_candidate('ecological')
 if subject_vm_input_port_width(standing.activation)!=462 or int(standing.trace.token_width)!=24: raise RuntimeError('current ABI drift')
 if standing_base.topology_evolution.node_input_address_mutation_schema!='legacy-flat-v1' or standing_base.topology_evolution.node_input_presence_probability!=0.0: raise RuntimeError('current production base drift')
 if v563['standing']['aggregate']['owner_hits']!=3059 or v563['standing']['aggregate']['node_input_mutations']!=2320: raise RuntimeError('v563 standing mechanics drift')
 if v563['paired_identity']['ecological_hits_subset_of_standing'] is not True or v563['paired_identity']['topology_mismatches']!=0: raise RuntimeError('v563 paired identity drift')
 if v460['fixed_standing_mutation_births']!=6144 or v460['independent_final_structures']!=2048 or v460['topology_mutation_totals']['node_trace_mutations']!=3012: raise RuntimeError('historical standing supply drift')
 body={
  'schema':SCHEMA,'evidence_class':'SOURCE_ARCHITECTURE_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'future_fresh_family_selected':False,
  'current_candidate':{'input_width':subject_vm_input_port_width(standing.activation),'trace_width':int(standing.trace.token_width),'standing_owner_probability':standing.topology_evolution.mutation_probability,'ecological_owner_probability':eco.topology_evolution.mutation_probability,'input_address_probability':standing.topology_evolution.node_input_probability,'input_presence_probability':standing.topology_evolution.node_input_presence_probability,'trace_probability':standing.topology_evolution.node_trace_probability,'nglk_enabled':standing.node_local_mutation_linkage.enabled,'operations_schema':standing.topology_evolution.node_input_address_mutation_schema,'production_base_schema':standing_base.topology_evolution.node_input_address_mutation_schema,'production_base_presence_probability':standing_base.topology_evolution.node_input_presence_probability,'study_local_overlay_required':True,'overlay_changes_only_schema_and_presence':v563['standing']['config_diff_from_current_production']=={'topology_evolution.node_input_address_mutation_schema':['legacy-flat-v1','schema-factorized-operations-v1'],'topology_evolution.node_input_presence_probability':[0.0,0.65]}},
  'current_operations_mechanics':{'paired_identity_count':v563['mechanical_identity']['count'],'standing_owner_hits':v563['standing']['aggregate']['owner_hits'],'standing_realized_input_mutations':v563['standing']['aggregate']['node_input_mutations'],'standing_presence_mutations':v563['standing']['aggregate']['node_input_presence_mutations'],'standing_address_mutations':v563['standing']['aggregate']['node_input_address_mutations'],'ecological_owner_hits':v563['ecological']['aggregate']['owner_hits'],'ecological_is_standing_subset':v563['paired_identity']['ecological_hits_subset_of_standing'],'paired_topology_mismatches':v563['paired_identity']['topology_mismatches'],'nglk_host_violations_standing':v563['standing']['aggregate']['nglk_host_violations']},
  'historical_production_standing':{'commit':OLD_COMMIT,'input_sampler':'legacy flat categorical width+1','trace_sampler_continuity_with_current':True,'fixed_births':v460['fixed_standing_mutation_births'],'final_structures':v460['independent_final_structures'],'node_input_mutations':v460['topology_mutation_totals']['node_input_mutations'],'node_trace_mutations':v460['topology_mutation_totals']['node_trace_mutations'],'final_query_positive':v460['final_generation_counts']['query_positive'],'final_downstream_positive':v460['final_generation_counts']['downstream_positive'],'final_joint_positive':v460['final_generation_counts']['joint_positive'],'nglk_causal_downstream_evidence_source_doc':'docs/迭代/v0.461_production_f1_nglk_zero_joint_source-first审查.md'},
  'portability':{'standing_owner_incidence_authority_reusable':True,'three_generation_outcome_free_standing_geometry_reusable':True,'generic_trace_sampler_and_trace_supply_evidence_reusable':True,'nglk_host_linkage_evidence_reusable':True,'historical_input_coordinate_prevalence_reusable':False,'reason_historical_input_not_reusable':'historical production standing used legacy flat input mutation; accepted current candidate uses schema-factorized operations with independent presence/address operations','historical_task_specific_query_downstream_counts_used_as_new_gate':False},
  'composition_decision':{'fresh_functional_panel_authorized':False,'mechanical_combined_pipeline_preflight_required':True,'pipeline':'outcome-free standing entry for 3 generations -> ordinary ecological continuation -> all endpoint snapshots -> frozen 8-tick 4x4 functional replay','standing_rate_role':'standing/source-health entry only, never world ecological rate','ecological_rate_role':'ordinary lifecycle continuation','no_task_weighting':True,'no_pool_widening':True,'next_p0':'PREFLIGHT_GENERIC_SUBJECT_VM_STANDING_PLUS_ECOLOGICAL_FUNCTIONAL_SUPPLY_PIPELINE'},
  'classification':'EXISTING_STANDING_AUTHORITY_AND_CURRENT_OPERATIONS_MECHANICS_SUFFICIENT_COMBINED_PIPELINE_PREFLIGHT_NEXT_HISTORICAL_INPUT_COORDINATE_PREVALENCE_NOT_PORTABLE',
  'source_identity':{'v563_sha256':fsha(V563),'v460_sha256':fsha(V460),'current_lifecycle_sha256':fsha(PROJECT/'src/se/subject_vm/lifecycle.py')},
 }
 body['canonical_sha256']=csha(body);return body

def main():
 v=build_review();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'classification':v['classification']}))
if __name__=='__main__':main()
