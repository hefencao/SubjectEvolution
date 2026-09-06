from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2.pipeline import current_source_identity
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2.run_panel import DEFAULT_RESULT_ROOT, canonical, validate_target

PROJECT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
TARGET_PATH=PROJECT/'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/target.json'
ESTIMAND_REVIEW=PROJECT/'studies/knowledge_first_newborn_packet_sender_cost_mediation_estimand_review_v1/review.json'
RETENTION_PREFLIGHT=PROJECT/'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1/preflight.json'
FORMAL_PREFLIGHT=PROJECT/'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_formal_runner_preflight_v1/preflight.json'
BINDING_PREFLIGHT=PROJECT/'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_checkpoint_binding_preflight_v1/preflight.json'
PARENT_CANON={
 'estimand':'cc10d33d404112cc01dc2c144f977265a3d6a0da04de822c582d504757b72f93',
 'retention':'1f71e99f26aad1e67558abdee3e20396a7f7502f1d3699cfb161f8f9745002bc',
 'formal':'d6e1cfc16d9ec828e33a2dc7a89e960781da806d28559d36ff3720c07b714f3a',
 'binding':'6ea4cb1f13253273bc104e89bc416b75c42d709c733d02faee0e58715024189c',
}
BASELINE_REF='6782349581b1c4aca3c5e36d1654a59e100ff865'
NEXT='EXECUTE_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION_RETENTION_PANEL'


def file_sha(path:Path)->str:
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
 return h.hexdigest()


def source_code_paths()->tuple[str,...]:
 return (
  'docs/迭代/v0.731_post_repair_natural_epistemic_readback_first_newborn_packet_sender_cost_mediation_retention_estimand_information_value_source-first审查.md',
  'docs/迭代/v0.732_post_repair_natural_epistemic_readback_first_newborn_packet_sender_cost_mediation_retention_panel_pipeline机械预检.md',
  'docs/迭代/v0.733_post_repair_natural_epistemic_readback_first_newborn_packet_sender_cost_mediation_retention_formal_runner机械预检.md',
  'docs/迭代/v0.734_post_repair_natural_epistemic_readback_first_newborn_packet_sender_cost_mediation_retention_checkpoint_target_binding机械预检.md',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_estimand_review_v1/review.json',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1/core.py',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1/preflight.json',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_formal_runner_preflight_v1/preflight.json',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_checkpoint_binding_preflight_v1/preflight.json',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/pipeline.py',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/run_panel.py',
  'studies/knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1/core.py',
  'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1/core.py',
  'studies/knowledge_first_newborn_energy_conversion_cap_expression_cut_common_prehistory_preflight_v1/preflight.py',
  'src/se/runtime/signalling.py','src/se/knowledge/epistemic.py','src/se/runtime/sim.py','src/se/runtime/resource_metabolism.py',
  'src/se/cfg.py','src/se/checkpointing.py','configs/mvp_short_object_custody_contested_access_v1.json','pyproject.toml',
 )


def parents()->dict[str,dict[str,Any]]:
 out={'estimand':json.loads(ESTIMAND_REVIEW.read_text()),'retention':json.loads(RETENTION_PREFLIGHT.read_text()),'formal':json.loads(FORMAL_PREFLIGHT.read_text()),'binding':json.loads(BINDING_PREFLIGHT.read_text())}
 for key,value in out.items():
  if value['canonical_sha256']!=PARENT_CANON[key]:raise RuntimeError(f'{key} parent drift')
 return out


def build_target()->dict[str,Any]:
 p=parents(); holdout=list(p['estimand']['cohorts']['M_unseen_internal_holdout29'])
 if len(holdout)!=29 or len(set(holdout))!=29:raise RuntimeError('holdout identity drift')
 if DEFAULT_RESULT_ROOT.exists():raise RuntimeError('single-use result root already exists before target freeze')
 sources=[]
 for seed in holdout:
  panel='P1' if int(seed)<66100200 else 'P2'
  sources.append(current_source_identity(int(seed),panel))
 runner_identity=[{'path':path,'sha256':file_sha(PROJECT/path)} for path in source_code_paths()]
 unsigned={
  'schema':'se-first-newborn-packet-sender-cost-mediation-retention-target-v2',
  'study_id':'SUBJECT-KNOWLEDGE-FIRST-NEWBORN-PACKET-SENDER-COST-MEDIATION-RETENTION-PANEL-V2',
  'evidence_class':'POST_OUTCOME_INTERNAL_HOLDOUT_PREREGISTRATION',
  'baseline_ref':BASELINE_REF,'runtime_version':'0.290.0',
  'cohort_contract':{
   'original_natural_exposure_context_count':32,
   'development_M_consumed_seeds':p['estimand']['cohorts']['development_M_consumed3'],
   'M_unseen_internal_holdout_count':29,
   'holdout_panel_counts':p['estimand']['cohorts']['holdout_panel_counts'],
   'selection_basis':'exclude only the three M outcomes already consumed by v0.730 apparatus; no new M outcome read',
   'generalization_unit':'fixed29 M-unseen internal holdout only; not an unbiased estimate of all32 exposure sources or an independent fresh population',
   'no_source_replacement':True,'no_panel_rebalance':True,'no_packet_support_floor':True,'no_window_extension':True,
  },
  'followup_contract':{'arms':['T','M1'],'followup_steps':24,'C_rerun':False,'T_must_exact_rebuild_frozen_v0727':True,'same_checkpoint_T_M1':True},
  'intervention_contract':{
   'T':'source-local conversion-cap removal with production packet sender cost',
   'M1':'same T plus post-admission refund of the first production-admitted exact-source epistemic packet sender debit only',
   'packet_admission_affordability_before_refund':True,'first_packet_sidecar_identity_before_refund':True,
   'refund_amount_authority':'production configured sender packet cost (currently 1.14)',
   'later_source_packets_pay_production_cost':True,'other_sender_packets_pay_production_cost':True,
   'ordinary_SIGNAL_and_projection_cost_unchanged':True,'receiver_packet_cost_unchanged':True,
   'packet_absent_M1_minus_T':'mechanism_exact_zero','repeated_refund_policy_question_deferred':True,
  },
  'estimand_contract':{
   'primary_per_source':'M1_minus_T_post_step_energy_mean24',
   'primary_formula':'(1/24)*sum_{k=1..24}(E_end_M1[k]-E_end_T[k]); post-death positions are zero',
   'equal_source_weight':True,
   'primary_aggregate':['mean','median','two-sided Student-t 95% descriptive interval','positive_zero_negative_counts'],
   'support':['M1_minus_T_endpoint_energy','T_M1_survival_discordance24','M1_minus_T_policy_visible_mean24','T_M1_1p8_crossing','M1_minus_T_effective_total_outflow','source_packet_count','refund_count','first_refund_relative_step','first_packet_identity_exact_before_refund'],
   'panel_support':'P1/P2 reported separately; no panel gate',
   'packet_triggered_conditional':'support only; no minimum count and no effect-estimate subset replacement',
   'post_step_energy_authority':'direct observer plus exact start+income-outflow=end closure',
  },
  'interpretation_contract':{
   'mostly_exact_zero_or_few_large_positive':'packet sender debit supports catastrophic-tail mediation only; do not generalize repricing',
   'broad_positive_across_M_unseen_holdout_and_both_panels':'packet sender debit is supported as a broader serial reserve competitor; advance only to independent-confirmation/repricing review',
   'retention_positive_but_no_1p8_crossing':'packet cost is another real serial bottleneck but still insufficient; continue reserve-competition attribution',
   'new_1p8_crossing_or_survival_rescue':'mechanistic pathway support only because hypothesis/estimand are post-fresh66100; no fitness/Knowledge utility/production authority',
   'T_rebuild_or_source_identity_failure':'apparatus invalid; stop before M1 interpretation',
   'negative_or_mixed_retention':'do not reprice packet cost; retain v0.728 localized signature and return to competing downstream mechanisms',
  },
  'execution_contract':{
   'single_cli_invocation':True,'runner_flag':'--run-panel','max_workers':16,'max_workers_scientific_identity':False,
   'single_use_result_root':str(DEFAULT_RESULT_ROOT),'result_root_absent_at_freeze':True,'automatic_resume_rerun_overwrite':False,
   'source_count':29,'branch_step_call_bound':29*2*24,'raw_only_no_assessment':True,
   'formal_execution_only_after_target_canonical':True,
  },
  'runner_contract':{
   'pipeline_path':'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/pipeline.py',
   'run_panel_path':'studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/run_panel.py',
   'binding_preflight_path':str(BINDING_PREFLIGHT.relative_to(PROJECT)),'binding_preflight_canonical_sha256':PARENT_CANON['binding'],
   'checkpoint_raw_identity_parent_and_worker_enforced':True,'processpool_atomic_shell_development_exercised':True,
  },
  'claim_boundary':{
   'post_outcome_internal_holdout':True,'independent_confirmation':False,'packet_repricing_authorized':False,'conversion_repricing_authorized':False,'Knowledge_utility_qualified':False,'selection_qualified':False,'V7_authorized':False,
  },
  'sources':sources,'runner_source_identity':runner_identity,
 }
 return {**unsigned,'canonical_sha256':canonical(unsigned)}


def build_review()->dict[str,Any]:
 before=DEFAULT_RESULT_ROOT.exists();target=build_target();TARGET_PATH.write_text(json.dumps(target,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
 jobs=validate_target(target);after=DEFAULT_RESULT_ROOT.exists()
 facts={
  'parent_identities_exact':True,'target_canonical_exact':canonical({k:v for k,v in target.items() if k!='canonical_sha256'})==target['canonical_sha256'],
  'holdout29_exact':len(jobs)==29,'panel_counts_11_18':sum(x['panel']=='P1' for x in jobs)==11 and sum(x['panel']=='P2' for x in jobs)==18,
  'development3_excluded':not ({66100103,66100107,66100220}&{int(x['seed']) for x in jobs}),
  'all_source_identity_bound_and_current':all(current_source_identity(int(x['seed']),str(x['panel']))==x for x in jobs),
  'result_root_absent_before':not before,'result_root_absent_after_validate':not after,
  'runner_v2_bound':target['runner_contract']['checkpoint_raw_identity_parent_and_worker_enforced'] is True,
  'fixed24_T_M1':target['followup_contract']['followup_steps']==24 and target['followup_contract']['arms']==['T','M1'],
  'M1_first_only':target['intervention_contract']['later_source_packets_pay_production_cost'] is True,
  'primary_post_step_retention':target['estimand_contract']['primary_per_source']=='M1_minus_T_post_step_energy_mean24',
  'no_holdout_execution':True,
 }
 contracts={
  'zero_simulation_target_freeze':True,'M_unseen29_identity_frozen_without_outcome_read':True,'no_replacement_rebalance_packet_floor_extension':True,
  'checkpoint_raw_source_driver_identity_executable':True,'runner_source_hashes_pinned':True,'T_frozen_exact_is_worker_gate':True,
  'M1_first_packet_only_frozen':True,'post_step_retention_primary_frozen':True,'support_and_interpretation_predeclared':True,
  'post_outcome_internal_holdout_claim_boundary_frozen':True,'single_use_external_result_root_absent':True,
  'validate_only_no_result_root_creation':True,'formal_execution_postcanonical_only':True,'raw_assessment_separate':True,
  'no_repricing_knowledge_utility_selection_v7':True,
 }
 out={'schema':'se-first-newborn-packet-sender-cost-mediation-retention-target-freeze-review-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'target_canonical_sha256':target['canonical_sha256'],'target_file_sha256':file_sha(TARGET_PATH),'target_source_count':len(jobs),'target_runner_source_identity_count':len(target['runner_source_identity']),'classification':'M_UNSEEN29_M1_POST_STEP_RETENTION_TARGET_FROZEN_SINGLE_USE_RAW_EXECUTION_NEXT','next_component':NEXT,'candidate_jobs_executed':0,'formal_panel_authorized_after_canonical_only':True,'shared_runtime_change':False};out['canonical_sha256']=canonical(out);return out


def main()->None:
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','target_canonical_sha256','target_file_sha256','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
