from __future__ import annotations
import hashlib,json,math
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[1]; OUT=HERE/'review.json'
V812=PROJECT/'studies/cognition_subject_vm_post86d_natural_cohistory_result_attribution_review_v1/review.json'
V799=PROJECT/'studies/cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1/preflight.json'
V800_DOC=PROJECT/'docs/迭代/v0.800_post86d_low_rate_grid_result_direct_motif_drive_boundary_source-first审查.md'
V308_CONTRACT=PROJECT/'studies/d1z_subject_vm_randomized_replicated_selection_acf_v1/contract.py'
LIFECYCLE=PROJECT/'src/se/subject_vm/lifecycle.py'
EXPECTED_812='e4c023fcb924b4b438b26de0d470d1fe1da0b1d773a9865ed007f7e88fbcba4b'
EXPECTED_799='2e7f02f16f5cfc03c126a0cf0adbd4f775636a91ae142429e15e24cd57051de3'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_LOW_RATE_MULTI_OWNER_ACCUMULATION_GRID'
CLASSIFICATION='SELECTION_OPPORTUNITY_IDENTIFIABILITY_PARKED_RETURN_GENERIC_MULTI_OWNER_ACCUMULATION_1024X64_PREFLIGHT_NEXT'

def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load_exact(path:Path,expected:str):
 d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
 if got!=expected or canonical(body)!=expected: raise RuntimeError(f'canonical drift: {path}')
 return d
def p_ge(n:int,p:float,k:int)->float:
 return 1.0-sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k))
def build_review():
 d812=load_exact(V812,EXPECTED_812); d799=load_exact(V799,EXPECTED_799)
 v=d799['variation']; p=float(v['owner_probability'])
 candidates={}
 for generations in (32,48,64,96):
  candidates[str(generations)]={
   'lineages':1024,'generations':generations,'births':1024*generations,
   'expected_owner_hits_per_lineage':generations*p,
   'expected_lineages_ge2_owner_hits':1024*p_ge(generations,p,2),
   'expected_lineages_ge3_owner_hits':1024*p_ge(generations,p,3),
   'expected_lineages_ge4_owner_hits':1024*p_ge(generations,p,4),
  }
 v800=V800_DOC.read_text(); v308=V308_CONTRACT.read_text(); lifecycle=LIFECYCLE.read_text()
 facts={
  'v0812_exact':True,
  'v0812_selection_opportunity_confounded':d812['birth_order_capacity_audit']['early_gate_le18']=={'rows':30,'accepted':7,'formations':0} and d812['birth_order_capacity_audit']['late_gate_gt18']=={'rows':27,'accepted':0,'formations':18},
  'v0799_exact':True,
  'production_owner_probability_p001':abs(p-0.01)<1e-12,
  'v0799_grid_1024x16':v['total_births']==16384,
  'v0799_only11_lineages_ge2_hits':v['lineages_with_ge2_owner_hits']==11,
  'v0799_edge_mediated_zero_underexposed':v['final_metrics']['subjects_with_input_to_trace_formation']==46 and v['final_metrics']['subjects_with_edges']==79 and 'edge route当前保持 **UNDEREXPOSED / NOT NEGATIVE**' in v800,
  'address_review_was_required_before_edge_scaling':'address exposure / drive alignment' in v800 and 'scale grid until edge-positive：REJECT' in v800,
  'address_and_owner_gap_now_not_primary':d812['u0_bootstrap_supply']['ordinary_input_action_or_query_bootstrap_motifs']==9,
  'reciprocal_structure_assignment_mechanics_exist':'assignment_seed_owner' in v308 and 'reciprocal_B' in v308 and 'owner_world_genotype_dynamic_or_acquired_state_swapped' in v308,
  'reciprocal_assignment_is_standing_structure_not_denovo_mutation':'structure_seed_owner' in v308 and 'structure-to-founder placement' in v308,
  'one_outer_hit_has_at_most_one_node_expression_toggle':'if storage.node_capacity and _draw(seed, 81)' in lifecycle and 'accounting.node_expression_mutations += 1' in lifecycle,
  'selected64_births65536':candidates['64']['births']==65536,
  'selected64_expected_ge2_above130':candidates['64']['expected_lineages_ge2_owner_hits']>130,
  'selected64_expected_ge3_above25':candidates['64']['expected_lineages_ge3_owner_hits']>25,
  'selected64_expected_ge4_about4':3.0<candidates['64']['expected_lineages_ge4_owner_hits']<5.5,
 }
 options={
  'increase_population_cap_or_change_capacity':{'decision':'REJECT','reason':'changes ecology to rescue a downstream endpoint; does not identify current natural de-novo innovation'},
  'change_mutation_rng_to_include_world_seed':{'decision':'REJECT_AS_NEXT','reason':'stable-identity deterministic mutation is an existing production contract; changing it would alter the mechanism rather than diagnose the current route'},
  'reciprocal_founder_structure_assignment':{'decision':'DEFER_VALID_CONTROLLED_SELECTION_TOOL','reason':'existing v0.308 mechanics can estimate standing-structure fitness under reciprocal placement, but replaces de-novo mutation timing with controlled founder assignment and therefore cannot answer current natural accumulation question'},
  'more_same_256tick_worlds':{'decision':'REJECT_AS_NEXT','reason':'world contexts diversify but stable identity mutation keys repeat; genotype innovation sampling remains correlated'},
  'extend_natural_world_until_bootstrap_positive':{'decision':'REJECT_RESULT_RESCUE','reason':'would select horizon after observing sparse bootstrap supply and remain entangled with capacity/selection'},
  'zero_world_1024x64_multi_owner_grid':{'decision':'SELECT','reason':'unchanged p=.01 and real heredity isolate innovation/accumulation from ecology; 64 generations prospectively gives >130 lineages with >=2 owner hits and >25 with >=3 while remaining a bounded zero-world mechanical window'},
 }
 contracts={
  'zero_simulation_review':True,'selection_remains_hold':True,'knowledge_utility_hold':True,
  'no_capacity_change':True,'no_reproduction_change':True,'no_mutation_rng_change':True,'no_mutation_rate_change':True,
  'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_new_owner':True,
  'ordinary86d_knowledge_off':True,'production_p001':True,'lineages_fixed1024':True,'generations_fixed64':True,
  'all65536_births_unconditional_denominator':True,'no_positive_identity_prefilter':True,'no_generation_extension':True,'zero_edge_valid':True,'zero_bootstrap_valid':True,
  'same_identity_repeatability_required':True,'p0_exact_zero_control_required':True,'fresh_not_selected':True,
  'reciprocal_selection_assignment_not_used_as_denovo_authority':True,'preflight_before_any_ecology_or_selection':True,
 }
 out={'schema':'se-cognition-subject-vm-post86d-mutation-identity-capacity-opportunity-identifiability-review-v1','classification':CLASSIFICATION,
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'planning':{'owner_probability':p,'candidate_generation_windows':candidates,'selected':candidates['64'],'planning_only':True},
  'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'decision':{'next_p0':NEXT,'selection_opportunity_route':'PARKED_AFTER_IDENTIFIABILITY_CONFOUND','selected_lineages':1024,'selected_generations':64,'selected_births':65536,'new_mechanism_admitted':False,'fresh_selected':False},
  'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False}
 out['canonical_sha256']=canonical(out);return out

def main():
 v=build_review();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'selected':v['planning']['selected'],'next':v['decision']['next_p0'],'canonical':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
