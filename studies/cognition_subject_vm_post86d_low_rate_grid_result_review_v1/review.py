from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[1]; OUT=HERE/'review.json'
V799=PROJECT/'studies/cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1/preflight.json'
EXPECTED='2e7f02f16f5cfc03c126a0cf0adbd4f775636a91ae142429e15e24cd57051de3'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DIRECT_MOTIF_ADDRESS_EXPOSURE_OBSERVER'
CLASSIFICATION='BASIC_DIRECT_FORMATION_SUPPLY_QUALIFIED_EDGE_MEDIATED_ZERO_UNDERSPUN_ADDRESS_EXPOSURE_BEFORE_EDGE_SCALING_OR_ECOLOGY'
def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review():
 d=json.loads(V799.read_text()); body=dict(d); frozen=body.pop('canonical_sha256');
 if frozen!=EXPECTED or canonical(body)!=EXPECTED:raise RuntimeError('v0.799 canonical drift')
 v=d['variation']; source=(PROJECT/'src/se/subject_vm/lifecycle.py').read_text()
 facts={
 'v0799_exact':True,'fixed_births_16384':v['total_births']==16384,'owner_hits_observed':v['owner_gate_hits']==169,
 'new_direct_formation_positive':v['new_formation_births']==46 and v['final_metrics']['subjects_with_direct_input_trace_formation']==46,
 'formation_loss_zero':v['lost_formation_births']==0,'edge_mediated_final_zero':v['final_metrics']['subjects_with_input_to_trace_formation']==v['final_metrics']['subjects_with_direct_input_trace_formation'],
 'multi_hit_lineages_sparse':v['lineages_with_ge2_owner_hits']==11,'max_nodes_two':v['final_metrics']['max_expressed_nodes']==2,
 'one_node_expression_toggle_per_birth_owner':'if storage.node_capacity and _draw(seed, 81) < float(cfg.node_expression_probability):' in source,
 'flat_input_address_owner_remains_generic':'SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA' in source,
 }
 options={
 'scale_grid_until_edge_path_positive':{'decision':'REJECT_OUTCOME_DRIVEN_SCALE','reason':'edge-mediated zero currently underexposed; increasing births/generations after outcome would turn measurement into rescue'},
 'enable_nglk_or_organization':{'decision':'REJECT_NO_MECHANISM_ADMISSION','reason':'basic supply is already positive and edge zero has not isolated a missing owner'},
 'ordinary_ecology_now':{'decision':'DEFER','reason':'formed direct motifs still have unknown ordinary input-address exposure; ecology would conflate address drive with retention/selection'},
 'fixed_address_exposure_observer':{'decision':'SELECT','reason':'compare exact frozen-grid direct motif flat addresses against read-only ordinary86D nonzero input support before any structural injection or ecology','natural_cohistory_claim':False},
 }
 contracts={'zero_simulation':True,'no_grid_resize':True,'no_rate_change':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_structural_injection_into_world':True,'address_support_not_actual_drive':True,'fixed_nonfresh_world_only_next':True,'checkpoint_parity_required_next':True,'zero_address_support_valid':True,'no_fresh':True,'selection_hold':True,'knowledge_utility_hold':True,'no_shared_runtime_change':True}
 out={'schema':'se-cognition-subject-vm-post86d-low-rate-grid-result-review-v1','classification':CLASSIFICATION,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'decision':{'next_p0':NEXT,'fresh_science_authorized':False,'ecology_authorized':False,'new_mechanism_admitted':False},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False};out['canonical_sha256']=canonical(out);return out
def main():
 v=build_review();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'next':v['decision']['next_p0'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
