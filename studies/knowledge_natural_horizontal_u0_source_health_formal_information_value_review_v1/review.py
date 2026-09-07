from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[1]; OUT=HERE/'review.json'
V785=PROJECT/'studies/knowledge_natural_horizontal_u0_source_health_information_value_review_v1/review.json'
V787=PROJECT/'studies/knowledge_natural_horizontal_u0_source_health_development_world_observer_preflight_v1/preflight.json'
EXPECTED_V785='4524d3e5d8b132e267750961858d91cde99dba98308cd8a2199c0087d124c22a'
EXPECTED_V787='ab8db1055d6c3c5a243925f9ede1ffeda727614c17159764d0c29efc651666cf'
NEXT='PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_SOURCE_HEALTH_FORMAL_PANEL_PIPELINE'
CLASSIFICATION='U0_NATURAL_SOURCE_HEALTH_FRESH_WORLD_PANEL_INFORMATION_POSITIVE_DESCRIPTIVE_NO_GATE_FORMAL_PIPELINE_PREFLIGHT_NEXT'
def verify(d,e,label):
 b=dict(d); f=b.pop('canonical_sha256',None)
 if f!=e or canonical_sha256(b)!=e: raise RuntimeError(label+' canonical drift')
def build_review()->dict[str,Any]:
 v785=json.loads(V785.read_text());v787=json.loads(V787.read_text());verify(v785,EXPECTED_V785,'v785');verify(v787,EXPECTED_V787,'v787')
 dev=v787['development_pair']; stage=v787['development_stage_context']; base=dev['baseline']; observed=dev['observed']
 facts={
  'v785_exact':True,'v787_exact':True,'development_checkpoint_exact_parity':bool(dev['checkpoint_exact_parity']),
  'development_fixed_nonfresh':dev['seed']==7870001 and dev['ticks']==256 and not dev['fresh_scientific_run'],
  'development_44_births':base['total_births']==44,'development_reaches_capacity':base['alive']==64,
  'development_w3_zero':stage['W3']==0,'development_w5_positive':stage['W5']>0,'development_w4_zero':stage['W4']==0,
  'development_w6_w7_positive':stage['W6']>0 and stage['W7']>0,
  'old_birth_mass_scale_only':v785['opportunity_planning']['authority_kind']=='OPPORTUNITY_SCALE_ONLY_NOT_CONFIG_OR_OUTCOME',
  'old_broad_gate_null':v785['source_health_layers']['broad_gate'] is None,
  'independent_unit_world':v785['source_health_layers']['independent_unit']=='COMPLETE_NATURAL_U0_WORLD_TRAJECTORY',
  'current_birth_mass_not_linearly_extrapolated':True,
  'packet_freeze_not_equivalent_nonzero_content':stage['W5']>0 and stage['W4']==0,
  'fresh_panel_can_measure_unknown_current_u0_world_distribution':True,
 }
 design={
  'source_count':32,'ticks_per_source':1000,'initial_entities':24,'max_entities':64,
  'source_count_authority':'stable32 complete-world source shape reused from prior source-health governance; not a minimum-positive power calculation',
  'horizon_authority':'1000-tick ordinary-world observation horizon reused prospectively; actual accepted-birth mass is W0 outcome, not a prereg denominator',
  'current_u0_birth_denominator_predeclared':False,'fresh_identity_selected':False,'target_frozen':False,
  'primary':'FULL_W0_TO_W10_WORLD_LEVEL_SUPPORT_VECTOR_AND_EVENT_COUNTS_NO_PASS_FAIL_GATE',
  'independent_unit':'COMPLETE_NATURAL_U0_WORLD_TRAJECTORY','broad_gate':None,
  'zero_positive_valid':True,'no_run_until_positive':True,'no_window_extension':True,'no_seed_replacement':True,
  'world_support_reporting':'count/32 + Wilson95 interval for each stage; intervals are descriptive, never promotion thresholds',
  'stage_layers':{k:v for k,v in v785['source_health_layers'].items() if k.startswith('W')},
  'required_same_packet_sidecars':{
    'W5_any_packet_freeze':'any accepted packet sidecar frozen',
    'W5F_sender_float_nonzero_freeze':'same frozen packet sender24D float support nonzero',
    'W5Q_quantized_nonzero_freeze':'same frozen packet quantized payload support nonzero',
    'W6Q_delivered_quantized_nonzero':'physically delivered packet with quantized nonzero payload',
    'W7Q_ingress_quantized_nonzero':'admitted ingress packet with quantized nonzero payload',
  },
  'same_packet_join_required':True,
  'event_multiplicity_support_only':True,
 }
 value={
  'new_information':[
   'current U0 accepted-birth opportunity distribution over complete1000-tick worlds',
   'world-level support of generic graph/trace versus epistemic token-address formation',
   'separate natural sender content formation from packet freeze, physical delivery and admission',
   'same-packet structural/float/quantized overlap without A1 search assistance',
  ],
  'already_known_not_retested_as_gate':[
   'generic empty-founder topology reachability','packet/ingress controlled causal mechanics','NGLK-assisted F1 breadth','legacy-flat categorical arithmetic'],
  'why_32x1000_not_power_rescue':'The fixed world count/horizon is chosen before fresh identity and accepts all-zero downstream stages. It measures W0 opportunity rather than assuming frozen422 birth mass transfers to U0.',
  'why_no_extra_opportunity_calibration':'A separate run-until-stable or birth-count calibration would make the eventual horizon depend on observed U0 opportunity. W0 is itself scientifically relevant and should be measured inside the prospective fixed-horizon panel.',
 }
 options={
  'A_stop_after_one_development_zero':'REJECT_SINGLE_NONFRESH_WORLD_HAS_NO_PREVALENCE_AUTHORITY',
  'B_calibrate_horizon_until_expected_W3_positive':'REJECT_OUTCOME_POWER_FEEDBACK',
  'C_enable_NGLK_or_operations_prior':'REJECT_CHANGES_U0_SEARCH_GEOMETRY',
  'D_run_fresh_immediately_without_future_runner_preflight':'REJECT_FORMAL_PROCESS_AND_SAME_PACKET_SIDECARS_NOT_YET_FROZEN',
  'E_preflight_fixed32x1000_descriptive_formal_runner':'SELECT_LOWEST_DEBT_NEXT',
 }
 contracts={
  'zero_simulation_review':True,'fresh_identity_unselected':True,'fresh_execution_zero':True,'no_current_birth_mass_extrapolation':True,
  'no_positive_power_gate':True,'zero_positive_valid':design['zero_positive_valid'],'no_broad_gate':design['broad_gate'] is None,
  'complete_world_independent_unit':True,'same_packet_content_sidecars_required':True,'packet_freeze_not_content_proxy':True,
  'no_nglk':True,'no_operations_prior':True,'no_rate_rescue':True,'no_readback':True,'no_genome_organization':True,
  'formal_runner_preflight_before_fresh':True,'utility_semantics_fitness_selection_v7_hold':True,
 }
 out={'schema':'se-knowledge-natural-horizontal-u0-source-health-formal-information-value-review-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'prospective_design':design,'information_value':value,'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'fresh_identity_selected':False,'target_frozen':False,'shared_runtime_change':False,'new_mechanism_admitted':False,'selection_qualification':False,'V7_authorized':False};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_review();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'design':v['prospective_design'],'selected':v['options']['E_preflight_fixed32x1000_descriptive_formal_runner'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
