from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
D=PROJECT/'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_design_review_v1/review.json';P=PROJECT/'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_recorder_preflight_v1/preflight.json';A=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/assessment.json')
SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-fresh-information-value-review-v1';NEXT='PREREGISTER_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC'
def c(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def f(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(v):return c({k:q for k,q in v.items() if k!='canonical_sha256'})==v.get('canonical_sha256')
def build():
 d=json.loads(D.read_text());p=json.loads(P.read_text());a=json.loads(A.read_text())
 if not exact(d) or not exact(p):raise RuntimeError('authority drift')
 b=d['candidate_budget'];move=int(a['breadth_factor_source_support']['move_social_candidate']);generic=sum(int(x['rank_support_count'])>0 for x in a['basis_invariant_sidecar']['sources'])
 alternatives=[
  {'sources':8,'steps':256,'world_steps':2048,'decision':'reject','reason':'Cuts source heterogeneity by75%; useful only as development smoke, not enough for source-balanced mechanism classification.'},
  {'sources':16,'steps':256,'world_steps':4096,'decision':'reject','reason':'Halves source heterogeneity to save only4096 steps; fresh426 shows strong between-source concentration, so this risks conflating structural-source sparsity with stage loss.'},
  {'sources':32,'steps':128,'world_steps':4096,'decision':'reject','reason':'Latest frozen426 external-reference first hit was116, leaving only12 ticks margin and making the fixed window too sensitive to small timing drift.'},
  {'sources':32,'steps':256,'world_steps':8192,'decision':'admit','reason':'Preserves source heterogeneity and leaves140 ticks beyond the latest relevant frozen426 first hit while costing25% of the prior world-step budget.'},
  {'sources':32,'steps':1024,'world_steps':32768,'decision':'reject','reason':'Lifetime-currentness horizon is unnecessary for a same-activation token-stage diagnostic and quadruples cost without changing the target estimand.'},]
 body={'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_INFORMATION_VALUE_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'future_fresh_family_selected':False,
 'authorities':{'design_canonical_sha256':d['canonical_sha256'],'design_file_sha256':f(D),'recorder_preflight_canonical_sha256':p['canonical_sha256'],'recorder_preflight_file_sha256':f(P)},
 'information_value':{'dedicated_fresh_diagnostic_authorized':True,'same_next_action_across_results':False,'result_to_next_action':{'structural_projection_loss':'generic standing-entry / hereditary structural-diversity review','execution_loss':'phase/operator/edge coactivation review','sign_or_cancellation_loss':'generic gate/sign dynamics review','exact_one_loss':'consumer ambiguity/sparsity review','coexpression_loss':'cross-field dynamic composition review','candidate_consumer_then_binding_loss':'existing binder/currentness chain'},'formal_capability_qualification':False,'exploratory_mechanism_diagnostic':True},
 'budget_alternatives':alternatives,'selected_budget':{'source_count':32,'world_steps_per_source':256,'maximum_world_steps':8192,'relative_world_step_budget_vs_fresh426':0.25,'standing_generations':3,'standing_owner_probability':0.75,'ecological_owner_probability':0.01,'no_window_extension':True,'no_source_replacement':True,'no_run_until_positive':True,'no_pass_fail_threshold':True},
 'frozen426_context':{'move_social_source_support':move,'basis_invariant_transfer_source_support':generic,'latest_move_candidate_first_hit':int(a['first_hit_tick_summaries']['move_social_candidate']['max']),'latest_external_reference_first_hit':int(a['first_hit_tick_summaries']['move_social_external_reference_any']['max']),'used_for_horizon_bounding_not_success_threshold':True,'fresh426_not_causal_control':True},
 'execution_governance':{'fresh_family_selected_here':False,'raw_and_assessment_separate':True,'runner_single_use':True,'raw_persists_per_source_bounded_aggregates_only':True,'raw_does_not_classify_stage_loss':True,'independent_assessor_source_support_primary':True,'assessment_has_no_pass_fail_gate':True,'raw_closeout_validation':'governance + PARAMETER metadata only','assessment_closeout_validation':'governance + PARAMETER metadata only'},
 'classification':'FRESH_32X256_GENERIC_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC_INFORMATION_VALUE_POSITIVE_PREREGISTRATION_NEXT','claim_boundary':'Zero-Simulation information-value review. It authorizes prospective preregistration of a fresh exploratory diagnostic, not a mechanism or capability qualification. No seed family is selected here; no trace sampler/rate/generation change, Selection or V7.','next_p0':NEXT};body['canonical_sha256']=c(body);return body
if __name__=='__main__':
 v=build();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'budget':v['selected_budget']['maximum_world_steps']}))
