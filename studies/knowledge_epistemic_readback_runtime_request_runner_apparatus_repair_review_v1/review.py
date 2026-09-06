from __future__ import annotations
import ast, hashlib, inspect, json
from pathlib import Path
from typing import Any
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v1 import run_panel as frozen

HERE=Path(__file__).resolve().parent
FAIL=HERE.parent/'knowledge_epistemic_readback_natural_runtime_request_panel_raw_failure_v1'/'closeout.json'
V0654=HERE.parent/'knowledge_epistemic_readback_runtime_request_panel_pipeline_repreflight_v1'/'preflight.py'
CLASSIFICATION='RUNNER_CALLBACK_ABI_DRIFT_AND_INSUFFICIENT_ENTRY_TESTING_REPAIRABLE_WITH_SHARED_HELPER_AND_DEVELOPMENT_RUN_ARM_PREFLIGHT'
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_RUNNER_APPARATUS_REPAIR'

def sha(v:Any)->str:
 return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_review()->dict[str,Any]:
 failure=json.loads(FAIL.read_text())
 run_arm=inspect.getsource(f1._run_arm)
 formal_signature=inspect.signature(f1._formal_cfg)
 frozen_signature=inspect.signature(frozen._composed_cfg)
 formal_sig=str(formal_signature)
 frozen_sig=str(frozen_signature)
 formal_params=tuple(formal_signature.parameters)
 frozen_params=tuple(frozen_signature.parameters)
 pre=V0654.read_text()
 test_text=(HERE.parent/'knowledge_epistemic_readback_natural_runtime_request_panel_v1'/'test_contract.py').read_text()
 facts={
  'v0657_closeout_all_pass':failure['source_fact_passed']==failure['source_fact_total']==14 and failure['closeout_contract_passed']==failure['closeout_contract_total']==11,
  'v0657_failure_pre_simulation':failure['source_facts']['failure_is_signature_mismatch_before_simulation'] is True,
  'f1_run_arm_calls_formal_cfg_with_keyword_p':'_formal_cfg(seed=seed, p=p)' in run_arm,
  'f1_formal_cfg_has_keyword_p':formal_params==('seed','p') and formal_signature.parameters['p'].kind is inspect.Parameter.KEYWORD_ONLY,
  'frozen_runner_wrapper_renamed_p_to_parameters':frozen_params==('seed','parameters') and 'p' not in frozen_params,
  'frozen_runner_wrapper_does_not_accept_kwargs':'**' not in frozen_sig,
  'v0654_development_wrapper_used_p_name':'def _composed_cfg(seed:int,p:f1.Parameters)' in pre,
  'v0656_test_never_calls_f1_run_arm':'_run_arm' not in test_text,
  'v0656_test_only_checks_runner_ast_and_flags':'ast.parse' in test_text and '--run-panel' in test_text,
  'process_pool_not_root_cause':failure['partial_count']==64 and failure['final_count']==0,
  '651_identity_permanently_consumed':failure['fresh_identity_consumed'] is True,
 }
 contracts={
  'do_not_modify_or_retry_frozen_v0656_runner':True,
  'future_runner_must_live_in_new_v2_study':True,
  'future_composed_cfg_signature':'def _composed_cfg(*, seed: int, p: f1.Parameters)',
  'future_runner_and_preflight_must_share_same_callback_helper':True,
  'development_preflight_must_call_exact_f1_run_arm':True,
  'development_preflight_must_cover_single_process_entry':True,
  'development_preflight_must_cover_process_pool_entry':True,
  'development_process_pool_min_sources':2,
  'development_outputs_must_use_temporary_root':True,
  'development_ids_must_not_overlap_future_fresh_family':True,
  'development_preflight_must_verify_no_callback_signature_error':True,
  'development_preflight_must_verify_partial_to_final_semantics':True,
  'development_preflight_must_verify_fixed_horizon_or_exact_followup':True,
  'scientific_source_selection_contract_unchanged':True,
  'scientific_primary_request_event_unchanged':True,
  'request_threshold_unchanged_0_5':True,
  'similarity_threshold_unchanged_0_8':True,
  'ordinary_mutation_unchanged_0_01':True,
  '651xxx_rerun_forbidden':True,
  'new_fresh_family_requires_new_audit_after_preflight':True,
 }
 r={'schema':'se-runtime-request-runner-apparatus-repair-review-v1','source_facts':facts,'source_fact_passed':sum(bool(x) for x in facts.values()),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum((x is True) or isinstance(x,(str,int)) for x in contracts.values()),'review_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
 r['canonical_sha256']=sha(r); return r

def main():
 r=build_review(); (HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__': main()
