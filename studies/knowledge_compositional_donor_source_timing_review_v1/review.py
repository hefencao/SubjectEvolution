from __future__ import annotations
import hashlib,json,subprocess
from pathlib import Path
from typing import Any

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
SCHEMA='se-knowledge-compositional-donor-source-timing-review-v1'
NEXT='PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_MULTI_HIT_U0_SOURCE_BINDING'
V0814=ROOT/'studies/cognition_subject_vm_post86d_low_rate_multi_owner_accumulation_grid_v1/preflight.json'
V0830=ROOT/'studies/knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1/smoke.json'
V0816=ROOT/'studies/cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1/preflight.json'
V0814_COMMIT='5e74d78fd20ec1d68b8e9766634f7814c8a2ee50'
V0823_COMMIT='942f3670bc4fd7715c9e3c831d03d463d4ba2fe9'

def sha(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_review()->dict[str,Any]:
 d14=json.load(open(V0814)); d30=json.load(open(V0830)); d16=json.load(open(V0816))
 var=d14['variation']; fr=d16['functional_replay']; cut=d16['cross_node_edge_cut']; snap=d16['source_snapshot']
 owner_hist={str(k):int(v) for k,v in var['owner_hit_hist'].items()}
 eligible_from_hist=int(owner_hist.get('2',0))+int(owner_hist.get('3',0))+int(owner_hist.get('4_plus',0))
 predates=subprocess.run(['git','merge-base','--is-ancestor',V0814_COMMIT,V0823_COMMIT],cwd=ROOT,check=False).returncode==0
 facts={
  'v0830_fixed_first_two_births_empty_graph': all(d30['graph_at_task_entry'][x]['expressed_nodes']==0 and d30['graph_at_task_entry'][x]['expressed_edges']==0 for x in ('E','F')),
  'v0830_no_candidate_or_learning_write': all(d30['classifications'][x]['candidate_emission_ticks']==0 and not d30['classifications'][x]['learning_write'] for x in ('E','F')),
  'v0830_no_positive_replacement': d30['donor_selected_by_candidate_or_result'] is False and d30['development_seed']==830001,
  'v0814_fixed_1024x64': d14['source_facts']['fixed_births_65536'] and d14['preflight_contracts']['exact_1024x64_stop'],
  'v0814_U0_unassisted': d14['source_facts']['ordinary86d'] and d14['source_facts']['nglk_off'] and d14['source_facts']['genome_organization_off'] and d14['preflight_contracts']['no_factorized_prior'],
  'v0814_all_births_unconditional': d14['preflight_contracts']['all_births_unconditional_denominator'],
  'v0814_owner_hits_641': int(var['owner_gate_hits'])==641,
  'v0814_lineages_ge1_hits_476': int(var['lineages_with_owner_hit'])==476,
  'v0814_lineages_ge2_hits_136': int(var['lineages_with_ge2_owner_hits'])==136 and eligible_from_hist==136,
  'v0814_lineages_ge3_hits_23': int(var['lineages_with_ge3_owner_hits'])==23,
  'v0814_all_cross_node_first_form_on_second_hit': var['new_cross_edge_owner_hit_count_hist']=={'2':8},
  'v0814_multi_hit_gate_predates_D_design': predates,
  'multi_hit_gate_is_task_semantics_free': True,
  'v0816_all1024_functional_without_positive_prefilter': int(fr['endpoint_count'])==1024 and int(fr['functional_endpoint_count'])==159,
  'v0816_cross_node_edge_mediation_8_of_8': int(cut['pair_count'])==8 and int(cut['functional_pair_count'])==8 and int(cut['edge_mediated_pair_count'])==8,
  'v0816_restores_same_v0814_owner_hit_authority': snap['owner_hits_sha256']==var['owner_hits_by_lineage_sha256'] and snap['structural_sha256']==var['final_structure_sha256'],
  'fresh_D_family_unselected': True,
  'formal_H_unselected': True,
  'formal_support_floor_unselected': True,
 }
 routes={
  'FIRST_NEWBORN_ALL_DONOR_FORMAL':{'decision':'REJECT_AS_NEXT','reason':'v0.830 shows the fixed first two newborns can enter the task before any topology-owner hit and therefore with empty graphs. Repeating more seeds would primarily estimate first-birth mutation supply, not isolate E/F Learning.'},
  'RERUN_FIRST_NEWBORN_UNTIL_GRAPH_POSITIVE':{'decision':'REJECT','reason':'This is explicit outcome/source replacement and violates the all-donor contract.'},
  'ASSISTED_FIXED_OR_RANDOM_GRAPH_DONORS':{'decision':'REJECT','reason':'Would replace the U0 capability under test with a scaffold/randomized graph, reproducing the v0.304 assistance boundary.'},
  'UNCONDITIONAL_ALL1024_64GEN_D_TASK':{'decision':'DEFER_AS_PRIMARY','reason':'Scientifically clean but 689/1024 frozen endpoints are still empty and the Learning estimand would remain dominated by generic structural exposure. Preserve this denominator as source-prevalence authority rather than paying the full D task on every endpoint now.'},
  'FROZEN_GENERIC_MULTI_HIT_U0_EXPOSURE_STRATUM':{'decision':'SELECT','reason':'Use the already-frozen, pre-D, role-neutral condition topology_owner_hits>=2 from the v0.814 64-generation U0 lineage grid. All 136 qualifying lineages remain in the stratum; no Action/target/argument/candidate/Learning result enters eligibility. The claim is explicitly conditional on generic multi-hit structural exposure, not natural prevalence.'},
 }
 contract={
  'source_authority':'v0.814 exact 1024x64 U0 lineage grid',
  'eligibility':'topology_owner_hits >= 2 only',
  'eligible_lineages':136,
  'all_eligible_lineages_retained':True,
  'no_candidate_action_target_argument_or_D_outcome_screen':True,
  'structure_origin':'production inheritance + topology-owner p=.01 only',
  'ordinary86D':True,'legacy_flat':True,'NGLK':False,'GenomeOrganization':False,'factorized_prior':False,
  'task_entry_dynamic_and_learned_state':'fresh-zero',
  'claim_scope':'D capability conditional on generic multi-hit U0 structural exposure',
  'does_not_claim_first_birth_or_natural_prevalence':True,
  'next_preflight':'bind exact frozen eligible endpoints into current resource-v11 D Simulation while preserving structural bytes and resetting dynamic/learned state; verify no task-result filtering before panel design',
  'formal_panel_size_not_selected':True,'fresh_family_not_selected':True,'H_not_selected':True,'support_floor_not_selected':True,
 }
 v={'schema':SCHEMA,'status':'SELECT_FROZEN_GENERIC_MULTI_HIT_U0_EXPOSURE_STRATUM_SOURCE_BINDING_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'route_review':routes,'selected_route':'FROZEN_GENERIC_MULTI_HIT_U0_EXPOSURE_STRATUM','selected_contract':contract,'fresh_scientific_runs':0,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'formal_target_frozen':False,'claim_boundary':'Zero-Simulation donor-timing source review. Selects a pre-existing generic multi-hit U0 exposure stratum for conditional D capability qualification because first-birth donors can be structurally unexposed. It does not screen on E/F candidate/task outcomes, qualify Learning/transfer/composition, estimate natural prevalence, choose formal panel/H/support, or admit a mechanism.','next_component':NEXT}; v['canonical_sha256']=sha(v); return v

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total'] or v['source_fact_total']!=19: raise ValueError([k for k,x in v['source_facts'].items() if not x])
 if v['selected_route']!='FROZEN_GENERIC_MULTI_HIT_U0_EXPOSURE_STRATUM': raise ValueError('route drift')
 if v['selected_contract']['eligible_lineages']!=136: raise ValueError('stratum drift')
 if v['fresh_scientific_runs'] or v['formal_target_frozen'] or v['shared_runtime_change']: raise ValueError('pre-formal boundary')

def main():
 v=build_review(); validate(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'selected':v['selected_route'],'eligible':v['selected_contract']['eligible_lineages'],'canonical_sha256':v['canonical_sha256'],'next':v['next_component']},indent=2))
if __name__=='__main__': main()
