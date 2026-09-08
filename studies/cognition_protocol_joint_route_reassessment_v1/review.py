from __future__ import annotations
import json, math
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
SOURCES={
 'v0918':(Path('studies/cognition_subjectvm_founder_activation_paired_development_panel_v1/result.json'),'3b62b3a5725c7c1090df75c1430c25878bf16751e71021f3977d3091b2d1866d'),
 'v0927':(Path('studies/knowledge_integrated_sender_content_value_identity_causal_panel_v1/result.json'),'93e412949bf148f883aafcfc91fae35be9042dd18eca73182a3950a934001cea'),
 'v0930':(Path('studies/knowledge_integrated_learned_packet_content_mediation_panel_v1/result.json'),'dff5336a6f27bf400c321fbddf48c1b9c74744e2e4936f4d58b56b873d5fb16a'),
 'v0951':(Path('studies/cognition_hereditary_protocol_learning_joint_depth_accumulation_v1/result.json'),'a46b7460fea5c5ec9693d78dc160e8a15a3d95a7faee3f7ddac06cb1daf5e8c6'),
 'v0957':(Path('studies/cognition_integrated_natural_protocol_learned_carrier_supply_panel_v1/result.json'),'ba824b798c1917443a6ad2fe0c0cac55006b56a18456f21b51803c6cfcef4ec8'),
 'v0765':(Path('studies/knowledge_natural_horizontal_token_content_effect_review_v1/review.json'),'1991ab91461ec5eb2ffed094b78a84ac62b8ec7ef25bf0c25aef7d72c8abbaa2'),
 'v0782':(Path('studies/knowledge_natural_horizontal_unassisted_baseline_authority_review_v1/review.json'),'a3fd0a23745941defa9bdacb24ccf3b2067aa09e688c7e21cfcfed35b9a6608a'),
}
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_LEARNED_PACKET_RECEIVER_FUTURE_CONTENT_CAUSAL_USE'

def load(path:Path,sha:str)->dict[str,Any]:
 d=json.loads(path.read_text()); b=dict(d); got=b.pop('canonical_sha256')
 if got!=sha or canonical_sha256(b)!=sha: raise RuntimeError(f'artifact drift: {path}')
 return d

def build_review()->dict[str,Any]:
 d={k:load(*v) for k,v in SOURCES.items()}; g={int(x['generation']):x for x in d['v0951']['generations']}
 v957=d['v0957']; v918=d['v0918']['summary']; v930=d['v0930']; v765=d['v0765']; v782=d['v0782']
 founders=32*24; p_protocol=7/4096; p_ready=751/4096; p_joint_ref=p_protocol*p_ready
 p0_founder_independence=(1-p_joint_ref)**founders
 learned_l1_exact=all(
  p['live']['learned_node_l1']==p['substitute']['learned_node_l1'] and p['live']['learned_edge_l1']==p['substitute']['learned_edge_l1']
  for p in v930['pairs'])
 demography_exact=all(p['live']['births']==p['substitute']['births'] and p['live']['deaths']==p['substitute']['deaths'] for p in v930['pairs'])
 facts={
  'generic_founder_on_initial_joint_nonzero':v918['on_initial_joint_total']==30,
  'generic_founder_on_ever_joint_nonzero':v918['on_ever_joint_entities_total']==92,
  'generic_founder_on_ever_learned_nonzero':v918['on_ever_learned_entities_total']==33,
  'generic_founder_on_shallow_generation_median3':v918['on_living_max_generation_median']==3.0,
  'v0951_joint_zero_g1_to_g5':all(g[i]['counts']['protocol_fact_learning_joint']==0 for i in range(1,6)),
  'v0951_joint_first_positive_g6':g[6]['counts']['protocol_fact_learning_joint']==1,
  'v0951_joint_retained_g7_g8':g[7]['counts']['protocol_fact_learning_joint']==1 and g[8]['counts']['protocol_fact_learning_joint']==1,
  'v0957_real_world_depth_only2_to4':min(v957['summary']['living_max_generation_values'])==2 and max(v957['summary']['living_max_generation_values'])==4,
  'v0957_founder_population768':founders==768,
  'v0957_births1574':v957['summary']['births_total']==1574,
  'v0957_protocol_supply_one':v957['summary']['stage_unique_entities_summed_across_worlds']['ACTIVE_PROTOCOL']==1,
  'founder_zero_joint_planning_reference_not_surprising':p0_founder_independence>0.75,
  'v0930_learned_changed_packets12':v930['summary']['learned_changed_packets_live']==12,
  'v0930_changed_delivered6':v930['summary']['learned_changed_packets_with_receiver_first_response']==6,
  'v0930_first_response_divergence_zero':v930['summary']['receiver_first_response']['common_response_divergent']==0,
  'v0930_final_learned_l1_exact':learned_l1_exact,
  'v0930_demography_exact':demography_exact,
  'historical_representation_neutral_content_estimand_exists':v765['selected_estimand']=='NATURAL_TOKEN_CONTENT_ONLY_CAUSAL_PENETRATION',
  'historical_a1_result_not_general_u0_authority':v782['classification'].startswith('FRESH77000_FORMAL_ZERO_RETAINED_AS_A1_ASSISTED_CONDITIONAL'),
 }
 contracts={
  'zero_simulation':True,'existing_frozen_evidence_only':True,'no_v0957_horizon_extension':True,'no_more_births_for_protocol_positive':True,
  'protocol_motif_not_promoted_to_semantic_authority':True,'protocol_motif_retained_as_diagnostic_control':True,
  'no_coordinate_equality_requirement_for_next_primary':True,'no_nglk_genome_two_parent_rescue':True,'no_rate_or_founder_tuning':True,
  'no_new_cognition_owner':True,'v0930_fixed8_only_next':True,'v0930_same256_horizon_only_next':True,
  'v0930_payload_substitution_reused_not_redesigned':True,'strict_later_receiver_state_is_missing_endpoint':True,
  'first_response_null_preserved':True,'right_censor_not_negative':True,'conditional_founder_on_scope_only':True,'production_default_unchanged':True,
 }
 out={
  'schema':'se-protocol-joint-route-reassessment-v1',
  'status':'DIRECT_PROTOCOL_JOINT_DIAGNOSTIC_SUFFICIENT_NOT_KNOWLEDGE_NECESSARY_RECEIVER_FUTURE_CONTENT_CAUSAL_USE_PREFLIGHT_NEXT',
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'scale_context':{
   'v0951_g1_to_g5_joint_counts':[g[i]['counts']['protocol_fact_learning_joint'] for i in range(1,6)],
   'v0951_g6_to_g8_joint_counts':[g[i]['counts']['protocol_fact_learning_joint'] for i in range(6,9)],
   'v0957_living_max_generation_histogram':{str(i):v957['summary']['living_max_generation_values'].count(i) for i in (2,3,4)},
   'v0957_founders':founders,'v0957_births':v957['summary']['births_total'],
   'planning_only_g0_protocol_rate':p_protocol,'planning_only_g0_fact_ready_rate':p_ready,
   'planning_only_independence_joint_rate':p_joint_ref,'planning_only_zero_joint_probability_768_founders':p0_founder_independence,
  },
  'route_reassessment':{
   'protocol_joint_role':'DIAGNOSTIC_SUFFICIENT_MOTIF_NOT_NECESSARY_KNOWLEDGE_ARCHITECTURE_GATE',
   'ecological_depth_hard_bottleneck':'NOT_ESTABLISHED',
   'reason':[
    'Generic founder-ON development already forms broad task-neutral Learning-ready joints and actual Learning at shallow median generation3.',
    'The exact direct input/trace protocol is itself a sparse diagnostic motif; its missing Learning-ready overlap in 768 founders is unsurprising under the pre-existing planning reference.',
    'v0.927/v0.930 already provide natural learned-causal packet bytes and six physically delivered changed packets without requiring that direct protocol motif.',
    'The remaining high-value question is whether those learned-causal bytes alter the same receiver at any strict-later SubjectGraph/Learning state, not whether a literal coordinate-equality protocol appears.'
   ],
  },
  'next_design':{
   'component':NEXT,'seeds':list(range(916101,916109)),'ticks':256,
   'source_denominator':'the frozen six v0.930 learned-changed packets with receiver first response',
   'arms':['learning-intact-live','learning-intact-cut-payload-substituted'],
   'intervention':'reuse v0.930 exact learned-write-cut payload_q lookup substitution; preserve packet presence, delivery, provenance, local Learning, world and RNG contracts',
   'primary':'for each fixed changed-delivered packet, earliest exact nonzero strict-later divergence in the same stable receiver SubjectVM internal state across LIVE vs substituted payload arms',
   'strict_later':'activation after the already-compared first receiver graph response; first-response zero remains frozen support, not reclassified',
   'secondary':['receiver learned parameter divergence','pending ThoughtToken divergence','action-potential divergence','later packet/action/world divergence after first internal effect'],
   'censoring':'receiver death/remap/no later activation before tick256 is right-censored, never effect-negative and never horizon-extension authority',
   'coordinate_semantics':False,'direct_input_trace_protocol_required':False,'simulation_runs_authorized_in_this_review':0,
  },
  'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'new_mechanism':False,
  'next_component':NEXT,
  'claim_boundary':'Route reassessment only. It demotes the rare literal direct protocol joint from mandatory Knowledge gate to a diagnostic sufficient motif. It does not prove receiver future use, utility, fitness, Selection, U0 production authority or ecological-depth causality. The selected next measurement remains conditional on the already-qualified founder-ON research substrate and fixed v0.930 worlds.',
 }
 out['canonical_sha256']=canonical_sha256(out); return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review(); validate(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'scale':v['scale_context'],'route':v['route_reassessment'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
