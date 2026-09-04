from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
from typing import Any

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
sys.path.insert(0,str(PROJECT/'src'))
from se.policy import Action
from se.subject_vm.profiles import unified_subject_vm_capability_config

ATTR=PROJECT/'studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_attribution_v1/review.json'
BOOT=PROJECT/'src/se/experiments/subject_vm_feedback_mixing_standing_variation.py'
LIFE=PROJECT/'src/se/subject_vm/lifecycle.py'
OBS=PROJECT/'src/se/runtime/observation.py'
ACT=PROJECT/'src/se/subject_vm/activation.py'
SCHEMA='se-cognition-subject-vm-operation-token-trace-projection-search-geometry-review-v1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_OBSERVER'

def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(v:dict[str,Any])->bool:
 x=v.get('canonical_sha256');return isinstance(x,str) and csha({k:q for k,q in v.items() if k!='canonical_sha256'})==x

def build()->dict[str,Any]:
 a=json.loads(ATTR.read_text())
 if not exact(a):raise RuntimeError('v0.591 attribution canonical drift')
 cfg=unified_subject_vm_capability_config(); ac=cfg.activation; width=int(cfg.trace.token_width); choices=width+1
 entity=tuple(map(int,ac.entity_reference_token_ports)); relation=tuple(map(int,ac.relation_reference_token_ports)); item=tuple(map(int,ac.objective_item_reference_token_ports)); action=tuple(map(int,ac.candidate_action_token_ports)); argument=tuple(map(int,ac.candidate_argument_token_ports)); query=tuple(map(int,cfg.thought_event.recall.request_emission.query_token_ports))
 fam={'entity_reference':entity,'relation_reference':relation,'objective_item_reference':item,'candidate_action':action,'candidate_argument':argument,'recall_query':query}
 assigned=sorted({p for ps in fam.values() for p in ps}); spare=[p for p in range(width) if p not in assigned]
 if len(assigned)!=sum(len(x) for x in fam.values()):raise RuntimeError('consumer token families overlap')
 life=LIFE.read_text(); boot=BOOT.read_text(); obs=OBS.read_text(); act=ACT.read_text()
 if 'trace_width + 1' not in life or 'does not inspect consumer/query semantics' not in life:raise RuntimeError('trace mutation authority drift')
 if 'contribution_trace_rows' not in act or 'enable_subject_vm_activation_contribution_trace' not in obs:raise RuntimeError('activation observation authority drift')
 per=1.0/choices; ext=len(entity)-1
 pair=lambda x,y:2.0*x*y/(choices*choices)
 triple=lambda x,y,z:6.0*x*y*z/(choices**3)
 structural=a['final_snapshot_trace_geometry']; causal=a['external_input_causal_fixed_abi_sidecar']
 body={
  'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_SEARCH_GEOMETRY_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
  'parent_attribution':{'canonical_sha256':a['canonical_sha256'],'file_sha256':fsha(ATTR),'formal_result_preserved':a['formal_result_preserved']},
  'consumer_abi':{'trace_width':width,'mutation_choice_count_including_disabled':choices,'assigned_coordinate_count':len(assigned),'spare_coordinate_count':len(spare),'spare_coordinates':spare,'families':{k:list(v) for k,v in fam.items()},'all_consumer_families_disjoint':True},
  'uniform_trace_mutation_geometry':{'per_active_coordinate_conditional_mass':per,'disabled_conditional_mass':per,'full_coordinate_permutation_symmetry':True,'family_conditional_mass':{k:len(v)/choices for k,v in fam.items()},'external_entity_conditional_mass':ext/choices,'one_coordinate_width_expansion_old_coordinate_retention_ratio':choices/(choices+1),'one_coordinate_width_expansion_dilution_fraction':1.0-choices/(choices+1),'trace_width_is_currently_fixed':True,'spare_coordinates_allow_near_term_consumer_assignment_without_width_growth':len(spare)},
  'independent_projection_composition_geometry':{'two_draw_any_action_plus_external_entity':pair(len(action),ext),'two_draw_specific_action_plus_external_entity':pair(1,ext),'two_draw_any_action_plus_argument':pair(len(action),len(argument)),'three_draw_any_action_plus_external_entity_plus_argument':triple(len(action),ext,len(argument)),'three_draw_specific_action_plus_external_entity_plus_argument':triple(1,ext,len(argument)),'interpretation':'proposal-space reference only; not a phenotype probability or fresh result'},
  'fresh426_frozen_sidecars':{'final_endpoint_count':structural['endpoint_count'],'structural_move_action_endpoints':structural['has_move_action'],'structural_external_entity_endpoints':structural['has_external_entity'],'structural_move_and_external_endpoints':structural['has_move_and_external'],'independent_marginal_expected_move_and_external':structural['independent_marginal_expected_move_and_external'],'observed_to_independent_expected_ratio':structural['observed_to_independent_expected_ratio'],'causal_rank_support_endpoints':causal['rank_support'],'causal_any_action_endpoints':causal['any_action'],'causal_move_action_endpoints':causal['move_action'],'causal_external_entity_endpoints':causal['external_entity'],'causal_action_and_external_endpoints':causal['any_action_and_external'],'candidate_time_structure_persisted':False,'candidate_time_operation_token_magnitudes_persisted':False},
  'standing_entry_geometry':{'role_free_feedback_scaffold_trace_surface_starts_empty':'node_trace_port' in boot and 'np.int16(-1)' in boot,'standing_generations_in_fresh426':3,'max_trace_port_edits_per_lineage_at_standing_boundary':3,'max_active_trace_hosts_from_empty_at_standing_boundary':3,'fresh426_specific_failure_attributed_to_this_bound':False},
  'mechanism_review':{'input_462d_factorization_analogy_directly_transferable':False,'general_trace_width_dilution_gap_supported':False,'family_factorized_trace_sampler_authorized':False,'reason_factorized_sampler_rejected':'Current 24D mutation is already maximally coordinate-permutation symmetric; consumer-family factorization would require family weighting and break the stronger semantic-blind symmetry without evidence of width dilution or structural anti-cooccurrence.','rate_or_generation_tuning_authorized':False,'multi_projection_genotype_authorized':False,'standing_scaffold_repair_authorized':False},
  'existing_observation_authority':{'runtime_contribution_trace_rows_available':True,'simulation_activation_contribution_trace_writer_available':True,'node_value_and_input_edge_contributions_already_recordable':True,'token_projection_contributions_already_serialized':False,'study_local_token_contribution_reconstruction_possible_from_same_tick_node_value_plus_trace_port_gate':True,'shared_runtime_change_required_for_preflight':False},
  'classification':'TRACE_WIDTH_DILUTION_GAP_NOT_SUPPORTED_STRUCTURAL_PAIR_COOCCURRENCE_NOT_DEPLETED_CANDIDATE_TIME_TOKEN_COACTIVATION_NOT_IDENTIFIED_OBSERVER_PREFLIGHT_NEXT',
  'claim_boundary':'Zero-Simulation/source review only. It rejects immediate trace-family factorization, rate/generation tuning and scaffold blame. Fresh426 final structural/causal sidecars are not candidate-time genotype evidence. The next unit may only mechanically qualify a semantic-blind candidate-time token coactivation observer using existing activation contribution surfaces; no fresh execution, Selection or V7.',
  'next_p0':NEXT,
 }
 body['canonical_sha256']=csha(body);return body

def main():
 v=build();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'next_p0':v['next_p0']}))
if __name__=='__main__':main()
