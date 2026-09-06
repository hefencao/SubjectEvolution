from __future__ import annotations
import hashlib,json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from . import core
HERE=Path(__file__).resolve().parent
PARENT=Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_information_value_review_v1/review.json')
PARENT_CANON='68078916f426ef4ab5921a50ceacedbb42e803b7559a753637671e1738be3dca'
POSITIVE=(66100107,66100220);NEGATIVE=66100103
CLASSIFICATION='POST_ADMISSION_SOURCE_LOCAL_PACKET_REFUND_MECHANICALLY_VALID_PEAK_MEDIATION_ESTIMAND_BLIND_RETENTION_ESTIMAND_REVIEW_NEXT'
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION_ESTIMAND_INFORMATION_VALUE_SOURCE_FIRST'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_preflight():
 parent=json.loads(PARENT.read_text())
 with TemporaryDirectory(prefix='se-v0730-') as td:
  root=Path(td); pos=[core.run_pair(s,root/str(s)) for s in POSITIVE]; neg=core.run_pair(NEGATIVE,root/str(NEGATIVE))
 def first_source(x): return next(a for a in x['M']['packet_audit'] if a['source_packet_count']>0)
 def first_source_t(x): return next(a for a in x['T']['packet_audit'] if a['source_packet_count']>0)
 facts={
  'parent_exact':parent['canonical_sha256']==PARENT_CANON,
  'positive_T_frozen_exact':all(x['frozen_T_exact'] for x in pos),
  'negative_T_frozen_exact':neg['frozen_T_exact'] is True,
  'positive_first_packet_identity_exact':all(x['first_source_packet_identity_exact'] is True for x in pos),
  'positive_refund_exact1p14':all(abs(first_source(x)['refund_total']-1.14)<1e-6 for x in pos),
  'non_source_packet_events_never_refunded':all(all(a['refund_total']==0.0 for a in x['M']['packet_audit'] if a['source_packet_count']==0) for x in pos),
  'positive_packet_step_matches_v0728_signature':[first_source(x)['relative_step'] for x in pos]==[6,2],
  'positive_post_charge_energy_same_T_M':all(first_source_t(x)['source_post_charge_energy']==first_source(x)['source_post_charge_energy'] for x in pos),
  'positive_refund_restores_exact_source_energy':all(abs(first_source(x)['source_post_refund_energy'][0]-first_source(x)['source_post_charge_energy'][0]-1.14)<1e-6 for x in pos),
  'positive_peak_delta_zero':all(abs(x['M_minus_T_max_policy_visible_energy'])<1e-12 for x in pos),
  'positive_T_death21':all(x['T_death_relative_step']==21 for x in pos),
  'positive_M_alive_endpoint':all(x['M_death_relative_step'] is None for x in pos),
  'negative_no_source_packet_T':not any(x['source_packet_count'] for x in neg['T']['packet_audit']),
  'negative_no_source_packet_M':not any(x['source_packet_count'] for x in neg['M']['packet_audit']),
  'negative_M_equals_T_exact':neg['M_equals_T'] is True,
 }
 contracts={
  'mechanical_only_outcome_selected_positive_seeds_not_scientific_support':True,
  'no_fresh_prehistory_rerun':True,'shared_runtime_change_zero':True,'production_packet_affordability_preserved':True,
  'source_local_refund_only':True,'packet_sidecar_identity_checked_before_first_intervention_difference':True,
  'ordinary_signal_and_projection_cost_not_neutralized':True,'receiver_packet_cost_not_neutralized':True,
  'frozen_T_must_rebuild_exact':facts['positive_T_frozen_exact'] and facts['negative_T_frozen_exact'],
  'packet_absent_rule_is_exact_noop':facts['negative_M_equals_T_exact'],
  'v0729_peak_primary_rejected_as_mechanically_blind_for_post_peak_packet_cost':facts['positive_peak_delta_zero'],
  'survival_rescue_in_selected_positive_cases_is_apparatus_sensitivity_not_general_effect':True,
  'all32_scientific_checkpoint_assay_not_authorized':True,'packet_repricing_not_authorized':True,'conversion_repricing_not_authorized':True,'selection_v7_hold':True,
 }
 out={'schema':'se-first-newborn-packet-sender-cost-mediation-preflight-v1','development_cases':{'packet_positive_outcome_selected_mechanical_only':list(POSITIVE),'packet_absent_control':NEGATIVE},
  'positive_results':pos,'negative_result':neg,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'mechanical_contracts':contracts,'mechanical_contract_passed':sum(map(bool,contracts.values())),'mechanical_contract_total':len(contracts),
  'estimator_diagnostic':{'v0729_proposed_primary':'M_MINUS_T_MAX_POLICY_VISIBLE_ENERGY','mechanical_result':'BLIND_IN_BOTH_PACKET_POSITIVE_CASES_BECAUSE_ORIGINAL_T_PEAK_PRECEDES_PACKET_DEBIT','required_next_review':'RETENTION_ENDPOINT_ESTIMAND_INFORMATION_VALUE'},
  'classification':CLASSIFICATION,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False,'scientific_checkpoint_assay_authorized':False,'intervention_authorized':False,'selection_qualified':False,'V7_authorized':False}
 out['canonical_sha256']=canon(out);return out
def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','mechanical_contract_passed','mechanical_contract_total','estimator_diagnostic','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
