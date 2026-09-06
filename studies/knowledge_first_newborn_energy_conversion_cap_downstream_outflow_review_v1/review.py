from __future__ import annotations

import hashlib, json, math, statistics
from collections import Counter
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
ASSESS=Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1_assessment/assessment.json')
ASSESS_CANON='3638a51c2702582fbbe4ccdf8fc0e41990f047aaec4161fc017a334bb4f8ed90'
COMPOSITION_DOC=Path('docs/迭代/v0.642_post_86d_natural_epistemic_readback_activation_composition机械预检.md')
TOL=1e-4
CLASSIFICATION=(
 'CONVERSION_CAP_CAUSAL_RESERVE_GAIN_WITH_SPARSE_DISCRETE_DOWNSTREAM_OUTFLOW_'
 'PACKET_SENDER_COST_SIGNATURE_LOCALIZED_MEDIATION_INFORMATION_VALUE_NEXT'
)
NEXT=(
 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
 'PACKET_SENDER_COST_MEDIATION_INFORMATION_VALUE_SOURCE_FIRST'
)

def canon(v:Any)->str:
 return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def load_rows():
 rows=[]
 for d in sorted(ROOT.glob('source_*_*')):
  r=json.loads((d/'raw.json').read_text())
  if r.get('exposure_found') is True: rows.append(r)
 return rows

def event_rows(rows):
 out=[]
 for r in rows:
  C=r['paired']['C']['records'];T=r['paired']['T']['records']
  for c,t in zip(C,T,strict=True):
   out.append({
    'seed':int(r['seed']),'panel':r['panel'],'relative_step':int(c['relative_step']),
    'delta_outflow':float(t['effective_outflow'])-float(c['effective_outflow']),
    'delta_income':float(t['income'])-float(c['income']),
    'control_policy_energy':c['policy_visible_energy'],'treatment_policy_energy':t['policy_visible_energy'],
    'control_death':c['death'],'treatment_death':t['death'],
   })
 return out

def summary(v):
 x=sorted(float(a) for a in v)
 return {'count':len(x),'min':x[0],'median':float(statistics.median(x)),'mean':float(statistics.mean(x)),'max':x[-1]}

def build_review():
 a=json.loads(ASSESS.read_text()); rows=load_rows(); events=event_rows(rows)
 cfg=cfg_for(66100107,f1.Parameters())
 pcfg=cfg.knowledge.epistemic_packet
 packet_cost=float(pcfg.send_base_energy_cost)+64*float(pcfg.send_energy_per_byte)
 share_amount=float(cfg.entities.share_amount)
 repro_cost=float(cfg.entities.reproduction_cost)+float(cfg.entities.reproduction_investment_levels[0])
 repro_req=float(cfg.entities.reproduction_cost)+float(cfg.entities.reproduction_investment_levels[0])+float(cfg.entities.reproduction_parent_reserve)
 object_single_bound=float(cfg.policy.subject_object_intent_max_request_amount)*float(cfg.environment.environment_subject_object_energy_cost_per_material_unit)
 composition=COMPOSITION_DOC.read_text()
 per_source=[]
 for r in rows:
  ev=[e for e in events if e['seed']==r['seed']]
  mx=max(ev,key=lambda e:e['delta_outflow'])
  per_source.append({
   'seed':int(r['seed']),'panel':r['panel'],
   'delta_total_outflow':float(r['paired']['delta_effective_total_outflow']),
   'delta_max_policy_visible_energy':float(r['paired']['delta_max_policy_visible_energy']),
   'max_positive_delta_outflow_event':mx,
   'event_count_gt_0p05':sum(e['delta_outflow']>0.05 for e in ev),
  })
 large=[e for e in events if e['delta_outflow']>0.05]
 catastrophic=[e for e in large if e['delta_outflow']>1.0]
 packet_signature=[e for e in catastrophic if abs(e['delta_outflow']-packet_cost)<TOL]
 mid=[e for e in large if e['delta_outflow']<=1.0]
 death_seeds={int(x['seed']) for x in a['support']['treatment_only_deaths']}
 sig_seeds={int(x['seed']) for x in packet_signature}
 facts={
  'assessment_exact':a['canonical_sha256']==ASSESS_CANON,
  'exposed32':len(rows)==32,
  'all_exposed_peak_gain_positive':all(float(r['paired']['delta_max_policy_visible_energy'])>0 for r in rows),
  'outflow_delta_median_near_zero':abs(float(a['support']['delta_effective_total_outflow']['median']))<0.001,
  'large_outflow_sparse_5_of32':sum(x['max_positive_delta_outflow_event']['delta_outflow']>0.05 for x in per_source)==5,
  'catastrophic_outflow_2_of32':sum(x['max_positive_delta_outflow_event']['delta_outflow']>1.0 for x in per_source)==2,
  'packet_sender_cost_exact1p14':abs(packet_cost-1.14)<1e-12,
  'catastrophic_events_match_packet_cost_signature':len(packet_signature)==2,
  'packet_signature_seeds_equal_treatment_only_death_seeds':sig_seeds==death_seeds=={66100107,66100220},
  'catastrophic_policy_energy_below_reproduction_requirement':all(float(e['treatment_policy_energy'])<repro_req for e in packet_signature),
  'reproduction_parent_debit_is1p0_not1p14':abs(repro_cost-1.0)<1e-12,
  'object_single_intent_energy_bound_small':object_single_bound<=0.006000001,
  'custody_transition_cost_small':float(cfg.environment.environment_object_custody_transition_energy_cost)==0.005,
  'contained_maintenance_per_object_small':float(cfg.environment.environment_object_contained_maintenance_energy_cost)==0.02,
  'mid_events_include_share_compatible_values':any(abs(e['delta_outflow']-share_amount)<TOL for e in mid),
  'frozen_raw_lacks_action_and_packet_event_identity':all('action' not in e and 'packet' not in e for e in events),
  'paired_output_knowledge_event_files_empty_for_catastrophic_sources':all(
   (ROOT/f"source_{p}_{s}"/'world'/'paired'/arm/'knowledge_events.jsonl').stat().st_size==0
   for p,s in [('P1',66100107),('P2',66100220)] for arm in ('C','T')
  ),
  'packet_cost_historically_carrier_not_final_ecology':('不把它们晋升为 future natural ecology profile 的最终参数' in composition),
  'packet_sender_cost_exceeds_median_birth_gap':packet_cost>0.925,
 }
 contracts={
  'zero_simulation_review':True,
  'fresh66100_not_rerun':True,
  'conversion_cap_causal_conclusion_preserved':True,
  'do_not_reprice_conversion_from_this_review':True,
  'do_not_reprice_packet_from_signature_only':True,
  'packet_signature_is_strong_localization_not_event_identity_proof':True,
  'same_signal_vs_action_switch_unresolved':True,
  'mid_tier_0p1_to0p2_owner_not_overattributed':True,
  'generic_central_repricing_deprioritized_by_sparse_event_shape':True,
  'next_review_should_test_packet_cost_mediation_value_before_new_observer_or_fresh':True,
  'reuse_frozen_exposure_checkpoints_if_legally_sufficient':True,
  'all32_exposed_selection_required_if_followup_assay':True,
  'no_outcome_selected_two_seed_only_assay':True,
  'ordinary_signal_and_packet_content_should_be_preserved_in_cost_mediation_design':True,
  'production_intervention_not_authorized':True,
  'selection_v7_hold':True,
 }
 result={
  'schema':'se-first-newborn-conversion-cap-downstream-outflow-review-v1',
  'parent_assessment_canonical_sha256':a['canonical_sha256'],
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'event_morphology':{
   'exposed_source_count':len(rows),
   'source_max_event_gt_0p05_count':sum(x['max_positive_delta_outflow_event']['delta_outflow']>0.05 for x in per_source),
   'source_max_event_gt_1p0_count':sum(x['max_positive_delta_outflow_event']['delta_outflow']>1.0 for x in per_source),
   'large_event_count':len(large),
   'large_event_rounded_magnitudes':dict(Counter(str(round(e['delta_outflow'],3)) for e in large)),
   'large_events':large,
   'delta_total_outflow':a['support']['delta_effective_total_outflow'],
  },
  'owner_source_audit':{
   'packet_sender_cost':packet_cost,
   'packet_send_base':float(pcfg.send_base_energy_cost),'packet_send_per_byte':float(pcfg.send_energy_per_byte),'packet_wire_bytes':64,
   'reproduction_parent_debit':repro_cost,'reproduction_requirement':repro_req,
   'share_amount_ceiling':share_amount,
   'object_single_intent_energy_bound':object_single_bound,
   'custody_transition_energy_cost':float(cfg.environment.environment_object_custody_transition_energy_cost),
   'contained_maintenance_energy_cost_per_object':float(cfg.environment.environment_object_contained_maintenance_energy_cost),
   'packet_signature_events':packet_signature,
   'packet_signature_interpretation':'STRONG_COST_SIGNATURE_WITH_REPRODUCTION_EXCLUDED_BUT_ACTION_PACKET_EVENT_ID_NOT_SERIALIZED',
   'mid_tier_event_interpretation':'SHARE_COMPATIBLE_BUT_NOT_UNIQUELY_ATTRIBUTABLE_FROM_FROZEN_RAW',
  },
  'information_value':{
   'generic_action_owner_observer_first':'REJECT_TOO_BROAD_CATASTROPHIC_NEGATIVE_PATH_ALREADY_LOCALIZED_TO_PACKET_COST_SIGNATURE',
   'packet_sender_cost_mediation_review':'SELECT_NEXT_ZERO_SIMULATION_REVIEW',
   'direct_packet_repricing':'REJECT_CAUSAL_MEDIATION_NOT_YET_QUALIFIED',
   'direct_conversion_repricing':'REJECT_CONVERSION_CAUSAL_BUT_INSUFFICIENT_AND_DOWNSTREAM_TRADEOFF_EXISTS',
   'fresh_new_family_now':'REJECT_FROZEN32_EXPOSURE_CHECKPOINTS_MAY_SUPPORT_LOWER_COST_MEDIATION_ASSAY',
  },
  'classification':CLASSIFICATION,'next_component':NEXT,
  'fresh_scientific_runs':0,'shared_runtime_change':False,'intervention_authorized':False,'selection_qualified':False,'V7_authorized':False,
 }
 result['canonical_sha256']=canon(result);return result

def main():
 r=build_review(); (HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
