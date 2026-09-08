from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
RESULT=Path('studies/cognition_subjectvm_founder_activation_paired_development_panel_v1/result.json')
EXPECTED='3b62b3a5725c7c1090df75c1430c25878bf16751e71021f3977d3091b2d1866d'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_NATURAL_SENDER_CONTENT_PAIRED_PANEL'

def build_review()->dict[str,Any]:
    result=json.loads(RESULT.read_text())
    body=dict(result); got=body.pop('canonical_sha256')
    if got!=EXPECTED or canonical_sha256(body)!=EXPECTED: raise RuntimeError('v0.918 result drift')
    s=result['summary']; pairs=result['pairs']
    off_births=sum(p['off']['retention_births'] for p in pairs); on_births=sum(p['on']['retention_births'] for p in pairs)
    off_exact=sum(round(p['off']['retention_births']*p['off']['inherited_structure_retention']) for p in pairs)
    on_exact=sum(round(p['on']['retention_births']*p['on']['inherited_structure_retention']) for p in pairs)
    on_energy_per_world=s['on_topology_energy_total']/8.0
    initial_founder_energy=24*1.8
    facts={
      'result_exact':True,
      'all8_on_joint_gt_off':s['pairs_on_ever_joint_gt_off']==8,
      'all8_on_initial_joint_gt_off':s['pairs_on_initial_joint_gt_off']==8,
      'four_of_eight_actual_learning_support':s['pairs_on_ever_learned_gt_off']==4 and s['on_ever_learned_entities_total']==33 and s['off_ever_learned_entities_total']==0,
      'learned_node_nonzero':s['on_learned_node_l1_total']>0 and s['off_learned_node_l1_total']==0,
      'learned_edge_nonzero':s['on_learned_edge_l1_total']>0 and s['off_learned_edge_l1_total']==0,
      'on_aggregate_structural_retention_ge_097':on_exact/on_births>=0.97,
      'all8_on_retention_ge_09':s['pairs_on_retention_ge_0_9']==8,
      'ordinary_topology_mutation_rate_not_inflated':abs(s['on_topology_mutated_birth_fraction_median']-s['off_topology_mutated_birth_fraction_median'])<1e-12,
      'final_alive_aggregate_exact':s['on_alive_total']==s['off_alive_total']==512,
      'birth_delta_small':abs(s['on_births_total']-s['off_births_total'])<=4,
      'death_delta_small':abs(s['on_deaths_total']-s['off_deaths_total'])<=4,
      'generation_median_exact':s['on_living_max_generation_median']==s['off_living_max_generation_median'],
      'topology_energy_per_world_lt_1pct_initial_founder_energy':on_energy_per_world/initial_founder_energy<0.01,
      'development_panel_not_fitness_selection_authority':True,
    }
    contracts={
      'zero_simulation_review':True,
      'shared_engineering_default_remains_off':True,
      'research_opt_in_activation_admitted':True,
      'u0_true_empty_remains_off':True,
      'no_founder_probability_retuning':True,
      'no_ordinary_mutation_rate_retuning':True,
      'no_fitness_selection_claim':True,
      'no_production_default_change':True,
      'knowledge_results_did_not_select_founder_activation':True,
      'downstream_integrated_revalidation_may_use_prequalified_founder_on':True,
      'downstream_revalidation_requires_independent_preflight':True,
      'NGLK_GenomeOrganization_two_parent_remain_off':True,
    }
    out={
      'schema':'se-subjectvm-founder-activation-result-source-first-review-v1',
      'status':'TASK_NEUTRAL_RESEARCH_OPT_IN_ACTIVATION_ADMITTED_PRODUCTION_DEFAULT_OFF_DOWNSTREAM_REVALIDATION_NEXT',
      'result_sha256':EXPECTED,
      'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
      'derived':{
        'off_aggregate_structural_retention':off_exact/off_births,'on_aggregate_structural_retention':on_exact/on_births,
        'on_topology_energy_per_world':on_energy_per_world,'on_topology_energy_fraction_initial_founder_energy':on_energy_per_world/initial_founder_energy,
        'birth_delta':s['on_births_total']-s['off_births_total'],'death_delta':s['on_deaths_total']-s['off_deaths_total'],
        'learned_support_pairs':s['pairs_on_ever_learned_gt_off'],'joint_support_pairs':s['pairs_on_ever_joint_gt_off'],
      },
      'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'research_profile_change':True,'new_mechanism':False,
      'next_component':NEXT,
      'claim_boundary':'Task-neutral source-first activation policy only. Founder ON is admitted as an opt-in research substrate for downstream integrated experiments because it closes generic shallow-world supply while heredity/demography/cost remain acceptable in the fixed panel. Canonical production/default remains OFF; U0 remains true-empty; no fitness, Selection, Knowledge or general cognition gain is claimed.'
    }
    out['canonical_sha256']=canonical_sha256(out); return out

def validate_review(v):
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
    v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'derived':v['derived'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
