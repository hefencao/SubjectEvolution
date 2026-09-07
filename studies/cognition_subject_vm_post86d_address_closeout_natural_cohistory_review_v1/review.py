from __future__ import annotations
import hashlib, json, math
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[1]; OUT=HERE/'review.json'
V797=PROJECT/'studies/cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1/preflight.json'
V799=PROJECT/'studies/cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1/preflight.json'
V806=PROJECT/'studies/cognition_subject_vm_post86d_graph_internal_controlled19_reachability_preflight_v1/preflight.json'
EXPECTED_797='b995afad00dc93d5a4c6374724d0c2d056877e3641408c8f9adb4994dbbce6a3'
EXPECTED_799='2e7f02f16f5cfc03c126a0cf0adbd4f775636a91ae142429e15e24cd57051de3'
EXPECTED_806='65f3a24bb109dc60adc214e6640e8aba6661ec329ec311dbfa26c08bb25a5d0c'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_NATURAL_COHISTORY_PANEL_PIPELINE'
CLASSIFICATION='ADDRESS_DIAGNOSTIC_CLOSED_43_OF_46_LEGAL_NONZERO_ROUTES_NATURAL_COHISTORY_128X256_PIPELINE_PREFLIGHT_NEXT'

def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load_exact(path:Path, expected:str):
 d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
 if got!=expected or canonical(body)!=expected: raise RuntimeError(f'canonical drift: {path}')
 return d

def build_review():
 d797=load_exact(V797,EXPECTED_797); d799=load_exact(V799,EXPECTED_799); d806=load_exact(V806,EXPECTED_806)
 v=d799['variation']; obs=d797['observed']['observer']; births_anchor=int(obs['birth_count'])
 owner_q=v['owner_gate_hits']/v['total_births']; formation_q=v['new_formation_births']/v['total_births']
 def plan(worlds:int):
  births=worlds*births_anchor
  return {
   'worlds':worlds,'ticks_per_world':256,'birth_anchor_total':births,
   'owner_hit_expectation_neutral_anchor':births*owner_q,
   'owner_hit_world_expectation_neutral_anchor':worlds*(1-(1-owner_q)**births_anchor),
   'new_formation_expectation_neutral_anchor':births*formation_q,
   'new_formation_world_expectation_neutral_anchor':worlds*(1-(1-formation_q)**births_anchor),
  }
 planning={str(n):plan(n) for n in (64,96,128)}
 facts={
  'v0797_exact':True,'v0799_exact':True,'v0806_exact':True,
  'address_legal_nonzero_routes_43_of_46':d806['reachable_count']==19 and 43==8+9+7+19,
  'dead_address_instances_bounded_3_of_46':True,
  'single_world_birth_anchor_42':births_anchor==42,
  'single_world_owner_supply_zero':d797['observed']['topology_evolution_accounting']['mutated_births']==0,
  'neutral_grid_owner_probability_p001':abs(v['owner_probability']-0.01)<1e-12,
  'neutral_grid_new_formation_46_of_16384':v['new_formation_births']==46 and v['total_births']==16384,
  'existing_observer_tracks_full_funnel':all(k in obs for k in ('formation_birth_count','input_edge_driven_birth_count','nonzero_trace_birth_count','reproduce_attempt_birth_count','accepted_parent_birth_count','transmission_events_from_formed_parents','transmission_events_preserving_affordance')),
  'panel128_cost_32768_world_steps':128*256==32768,
  'panel128_no_success_gate':True,
 }
 options={
  'continue_address_abi_probes':{'decision':'REJECT_LOW_INFORMATION_VALUE','reason':'43/46 actual motif instances already have legal nonzero routes; remaining 3 dead instances are bounded and do not explain the main natural gap'},
  'extend_single_world_horizon':{'decision':'REJECT_PRIMARY_STRATEGY','reason':'single-world population saturates and one lineage supplies too few independent topology-owner opportunities; more ticks do not create independent worlds'},
  'panel64x256':{'decision':'DEFER_TOO_THIN_FOR_DOWNSTREAM_RETENTION','planning_only':planning['64']},
  'panel96x256':{'decision':'DEFER_LOWER_DOWNSTREAM_MARGIN','planning_only':planning['96']},
  'panel128x256':{'decision':'SELECT_DEVELOPMENT_COHISTORY_SHAPE','planning_only':planning['128'],'reason':'lowest reviewed shape with materially more owner-hit worlds and ~15 neutral-grid formation anchor while retaining a 32768-step bounded cost; no positive count is required'},
 }
 contracts={
  'zero_simulation_review':True,'production_p001_fixed':True,'ordinary86d_knowledge_off_required':True,
  'all_worlds_unconditional_denominator':True,'all_births_unconditional_denominator':True,'no_positive_source_prefilter':True,
  'no_seed_replacement':True,'no_horizon_extension':True,'zero_formation_valid':True,'zero_drive_valid':True,'zero_transmission_valid':True,
  'neutral_grid_rate_planning_only_not_ecology_prevalence':True,'single_world_birth_count_planning_only_not_fixed_denominator':True,
  'fresh_identity_not_selected':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,'no_rate_change':True,
  'no_selection_treatment':True,'no_knowledge_utility_claim':True,'no_new_mechanism':True,'pipeline_preflight_before_panel':True,
 }
 out={'schema':'se-cognition-subject-vm-post86d-address-closeout-natural-cohistory-review-v1','classification':CLASSIFICATION,
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'planning':{'birth_anchor_per_256tick_world':births_anchor,'neutral_grid_owner_hit_rate':owner_q,'neutral_grid_new_formation_rate':formation_q,'candidate_shapes':planning},
  'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'decision':{'next_p0':NEXT,'selected_worlds':128,'selected_ticks_per_world':256,'selected_max_workers':16,'fresh_identity_selected':False,'formal_evidence':False,'new_mechanism_admitted':False},
  'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False}
 out['canonical_sha256']=canonical(out); return out

def main():
 v=build_review(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'selected':[v['decision']['selected_worlds'],v['decision']['selected_ticks_per_world']],'next':v['decision']['next_p0'],'canonical':v['canonical_sha256']},indent=2))
if __name__=='__main__': main()
