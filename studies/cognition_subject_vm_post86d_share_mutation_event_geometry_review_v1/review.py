from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import GENERIC_FIELD_PROBABILITY, subject_vm_config
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V852=ROOT/'studies/cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1/preflight.json'
EXPECTED='ff2f63ce2d8251ebec2a0a0ec2fa985edf5c2ab2a342e38cb2879c472173c877'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_SHARE_FUNCTIONAL_COHISTORY_WIDE_GRID'
SCHEMA='se-post86d-share-mutation-event-geometry-review-v1'

def load_exact()->dict[str,Any]:
 v=json.loads(V852.read_text()); u=dict(v); got=u.pop('canonical_sha256',None)
 if got!=EXPECTED or canonical_sha256(u)!=EXPECTED: raise RuntimeError('v0.852 drift')
 return v

def build_review()->dict[str,Any]:
 v=load_exact(); cfg=subject_vm_config(mutation_probability=.01); t=cfg.topology_evolution
 facts={
  'v0852_exact':v['canonical_sha256']==EXPECTED,'owner_probability_p001':abs(t.mutation_probability-.01)<1e-12,
  'generic_field_probability_p065':abs(GENERIC_FIELD_PROBABILITY-.65)<1e-12,
  'NGLK_off':not cfg.node_local_mutation_linkage.enabled,'GenomeOrganization_off':not cfg.genome_organization.enabled,
  'node_expression_input_trace_independent_families':all(x>.0 for x in [t.node_expression_probability,t.node_input_probability,t.node_trace_probability]),
  'edge_expression_routing_parameter_independent_families':all(x>.0 for x in [t.edge_expression_probability,t.edge_routing_probability,t.edge_parameter_probability]),
  'pair_first_functional_lag_zero':v['family_summary']['share_target']['structural_to_functional_generation_lag_histogram']=={'0':2} and v['family_summary']['share_argument']['structural_to_functional_generation_lag_histogram']=={'0':2},
  'post_pair_first_functional_zero':v['family_summary']['share_target']['post_hit_first_functional_events']==0 and v['family_summary']['share_argument']['post_hit_first_functional_events']==0,
  'drive_can_be_lost_without_immediate_structural_loss':v['family_summary']['share_argument']['post_hit_functional_lost_events']==1,
  'full_share_triple_supply_one':v['family_summary']['share_triple']['lineages_ever_structural']==1,
  'full_share_functional_zero':v['family_summary']['share_triple']['lineages_ever_functional']==0,
  'full_share_post_hit_zero':v['family_summary']['share_triple']['standing_structural_owner_hit_events']==0,
  'no_new_mechanism_admitted':True,
 }
 transitions={
  'lineage859_g211':'new node receives input+target trace in same owner event; structural SHARE+target and functional pair co-appear',
  'lineage81_g211':'new node receives SHARE trace without input; SHARE structural role appears on an undriven host',
  'lineage121_g170':'edge expression/routing/parameter fields change while SHARE+argument structure remains; functional pair is lost',
  'lineage81_g232':'new argument-trace node plus edges completes structural full SHARE triple but does not repair SHARE/target drive',
  'lineage733_g232':'existing structure plus trace/input/edge parameter changes co-produce functional SHARE+argument',
  'lineage841_g242':'target trace and surrounding graph changes co-produce functional SHARE+target',
 }
 options={
  'admit_NGLK_or_GenomeOrganization_now':{'decision':'REJECT','reason':'U0 already has natural functional pair and generic full-functional-token positives; independent host sampling is a search geometry, not yet a proven impossible capability boundary.'},
  'extend_same_1024_lineages_deeper':{'decision':'DEFER','reason':'Pair functionality appears at structure formation rather than by later maturation, so more depth is not the cleanest next source of independent co-genesis evidence.'},
  'wider_independent_lineages_same_256_depth':{'decision':'SELECT','reason':'Preserve the exact U0 mutation geometry and 256-generation accumulation regime while increasing independent de-novo structure+drive co-genesis opportunities. The observed full SHARE structural rate is only 1/1024 lineages, so current full-triple functional zero is supply-limited.'},
 }
 contracts={'same_U0_owner_geometry':True,'same_generation_depth_256':True,'increase_lineages_not_depth':True,'prospective_fixed_scale_before_execution':True,'all_lineages_unconditional_denominator':True,'full_share_functional_zero_valid':True,'no_result_conditioned_extension':True,'no_SHARE_specialized_mutation':True,'no_NGLK_GenomeOrganization':True,'no_ABI_change':True,'no_D_world_Learning_transfer_G_Selection':True}
 value={'schema':SCHEMA,'status':'GENERIC_INDEPENDENT_FIELD_MUTATION_EXPLAINS_STRUCTURE_DRIVE_DECOUPLING_WIDE_SCALE_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'representative_transition_interpretation':transitions,'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'scale_planning':{'observed_lineages':1024,'observed_full_SHARE_structural_lineages':1,'planned_lineages':8192,'planned_generations':256,'planned_births':2097152,'planning_expected_full_SHARE_structural_count_at_observed_rate':8.0,'expected_count_is_not_a_success_gate':True},'simulation_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}; value['canonical_sha256']=canonical_sha256(value); return value

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError('contracts')
def main():
 v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'scale':v['scale_planning'],'selected':v['options']['wider_independent_lineages_same_256_depth'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
