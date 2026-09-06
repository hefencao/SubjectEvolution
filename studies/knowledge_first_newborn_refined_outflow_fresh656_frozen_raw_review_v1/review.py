from __future__ import annotations
import hashlib,json,statistics
from pathlib import Path
from typing import Any

HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_flow_panel_v1')
EXEC_SHA='1bf93f44d45d6b0ecd3d8c43c80c5a1a35ac4702c52b6f5a6b769425be584513'
CLOSEOUT=Path('studies/knowledge_first_newborn_energy_flow_panel_v1_raw_closeout/closeout.json')
CLOSEOUT_SHA='d1e832f97d9339b1644de3997b58fbcee978fd1cc74ed80c2b3cbf7eef943f7e'
REFINED=Path('studies/knowledge_first_newborn_energy_outflow_owner_ledger_refinement_preflight_v1/preflight.json')
REFINED_SHA='85ba46cdaf86cb45989cc40fe3aeb3ac7e163887c6d003ef55879b2d33a15ded'
CLASSIFICATION='FRESH656_LIFETIME_TOTAL_OUTFLOW_EXACTLY_REUSABLE_OWNER_AND_TEMPORAL_AUTHORITY_NOT_RECONSTRUCTIBLE_NEW_TIME_PROFILE_APPARATUS_NEXT'
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_RESERVE_TIME_PROFILE_OBSERVER'

def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_review()->dict[str,Any]:
 execution=json.loads((ROOT/'execution.json').read_text());closeout=json.loads(CLOSEOUT.read_text());refined=json.loads(REFINED.read_text())
 paths=sorted(ROOT.glob('source_*/raw.json'));rows=[json.loads(p.read_text()) for p in paths]
 formula=[float(r['birth_energy'])+float(r['realized_harvested_energy'])+float(r['shared_energy_received'])-float(r['terminal_energy']) for r in rows]
 stored=[float(r['tracked_income_retention_residual']) for r in rows]
 income=[float(r['tracked_positive_energy_income']) for r in rows];gap=[float(r['reproduction_energy_requirement'])-float(r['birth_energy']) for r in rows]
 all_keys=set(rows[0]) if rows else set();same_keys=all(set(r)==all_keys for r in rows)
 forbidden_owner_keys={'packet_receive_effective','object_interaction_effective','custody_transition_effective','contained_maintenance_effective','central_effective','signal_effective','physiology_effective','association_effective'}
 temporal_markers={'records','energy_series','tick_records','policy_energy_series','income_by_tick','outflow_by_tick','peak_phase','income_phase','owner_by_tick'}
 facts={
  'fresh656_execution_identity_exact':execution['canonical_sha256']==EXEC_SHA,
  'fresh656_closeout_identity_exact':closeout['canonical_sha256']==CLOSEOUT_SHA,
  'fresh656_permanently_consumed':closeout['fresh_family_consumed'] is True,
  'refined_development_apparatus_identity_exact':refined['canonical_sha256']==REFINED_SHA,
  'refined_development_contracts22of22':refined['mechanical_contract_passed']==refined['mechanical_contract_total']==22,
  'raw_source_files64':len(paths)==64,
  'all_source_schema_equal':same_keys,
  'all_source_present':all(r['source_available'] for r in rows),
  'all_exact192':all(int(r['phase_step_calls'])==192 for r in rows),
  'lifetime_total_outflow_formula_exact_all64':max(abs(a-b) for a,b in zip(formula,stored))==0.0,
  'owner_fields_absent_all64':forbidden_owner_keys.isdisjoint(all_keys),
  'temporal_fields_absent_all64':temporal_markers.isdisjoint(all_keys),
  'packet_receive_count_absent':'packet_receive_count' not in all_keys and 'epistemic_packet_receive_count' not in all_keys,
  'object_event_counts_absent':'object_interaction_count' not in all_keys and 'custody_transition_count' not in all_keys and 'contained_maintenance_ticks' not in all_keys,
  'action_counts_are_aggregate_only':all(isinstance(r['action_counts'],dict) for r in rows),
  'peak_phase_absent':'peak_phase' not in all_keys,
  'income_timing_absent':'income_by_tick' not in all_keys and 'income_phase' not in all_keys,
  'owner_timing_absent':'outflow_by_tick' not in all_keys and 'owner_by_tick' not in all_keys,
 }
 sorted_out=sorted(formula);sorted_income=sorted(income)
 cumulative_gap=[i+1e-12>=g for i,g in zip(income,gap)]
 reusable={
  'exact_lifetime_effective_outflow_authority':'birth_energy + realized_harvested_energy + shared_energy_received - terminal_energy',
  'outflow_min':min(formula),'outflow_median':statistics.median(formula),'outflow_max':max(formula),'outflow_mean':statistics.mean(formula),
  'tracked_income_median':statistics.median(income),'tracked_income_max':max(income),
  'cumulative_income_reaches_birth_to_requirement_gap_count':sum(cumulative_gap),
  'those18_also_have_lifetime_outflow_at_least_gap_count':sum(ok and out+1e-12>=g for ok,out,g in zip(cumulative_gap,formula,gap)),
  'max_policy_energy_max':max(float(r['max_policy_energy']) for r in rows),
  'death_energy_depleted_count':sum(int(r['death_cause'])==1 for r in rows if r['death_cause'] is not None),
 }
 missing={
  'cannot_reconstruct':['accepted packet receive count/debit','subject-object interaction debit','custody transition debit','contained maintenance debit','central/signal/physiology/association effective owner totals','owner prevalence'],
  'cannot_reconstruct_temporal':['per-tick policy energy trajectory','phase of each positive income','phase/order of owner debits','post-income transient energy','which debit prevents next policy reserve crossing'],
  'why':'Raw source files store aggregate lifetime summaries only. v0.699 makes owner boundaries observable prospectively but cannot retroactively manufacture events or ordering that fresh656 did not persist.',
 }
 contracts={
  'zero_simulation_review':True,'fresh656_never_rerun':True,'reuse_exact_lifetime_total_outflow':True,'do_not_reclassify_aggregate_action_counts_as_owner_events':True,
  'do_not_infer_packet_count_from_0p64_arithmetic':True,'do_not_transfer_development_owner_prevalence':True,'temporal_reserve_question_requires_new_measurement':True,'new_measurement_must_reuse_refined_owner_ledger':True,
  'new_measurement_should_not_repeat_existing_lifetime_flow_estimands':True,'no_parameter_tuning':True,'no_shared_runtime_change_in_review':True,
 }
 r={'schema':'se-first-newborn-refined-outflow-fresh656-frozen-raw-review-v1','source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'reusable_authority':reusable,'irrecoverable_from_fresh656_raw':missing,'review_contracts':contracts,'review_contract_passed':sum(bool(v) for v in contracts.values()),'review_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'fresh_scientific_runs':0,'simulation_step_calls':0,'shared_runtime_change':False};r['canonical_sha256']=canon(r);return r

def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','reusable_authority','irrecoverable_from_fresh656_raw','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
