from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
STUDY=Path(__file__).resolve().parent;PROJECT=STUDY.parents[1]
ATTR=PROJECT/'studies/cognition_subject_vm_trace_basis_invariant_transfer_attribution_v1/review.json'
PREF=PROJECT/'studies/cognition_subject_vm_trace_basis_invariant_transfer_assay_preflight_v1/preflight.json'
EST=PROJECT/'studies/cognition_subject_vm_standing_ecological_functional_audit_estimand_review_v1/review.json'
SCHEMA='se-cognition-subject-vm-trace-basis-invariant-transfer-information-value-review-v1'
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review()->dict[str,Any]:
 a=json.loads(ATTR.read_text());p=json.loads(PREF.read_text());e=json.loads(EST.read_text())
 if a['full_24d_posthoc_diagnostic']['source_support_count']!=19 or a['full_24d_posthoc_diagnostic']['endpoint_support_count']!=29:raise RuntimeError('posthoc evidence drift')
 if p['fixture_ranks']!={'zero':0,'same_node':1,'rank2':2,'cross_delay0':1,'cross_delay1':1}:raise RuntimeError('assay preflight drift')
 dedicated={'fresh_source_family_required':True,'standing_births':2304,'ecological_births':1676,'endpoint_replays':768,'question':'repeat neutral structural input→latent-trace rank support with corrected preregistered estimand'}
 next_world={'fresh_source_family_required':True,'question':'does current unified evolvable SubjectVM improve natural external-reference selection/currentness/request formation in ordinary world while exposing basis-invariant transfer as a prospective sidecar','can_include_full_token_transfer_sidecar':True,'subsumes_neutral_substrate_availability_question_in_relevant_context':True}
 body={'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_INFORMATION_VALUE_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'future_fresh_family_selected':False,'current_evidence':{'formal_literal_diagonal_negative_preserved':True,'fresh425_full24_posthoc_source_support':19,'fresh425_full24_posthoc_endpoint_support':29,'basis_invariant_assay_mechanically_qualified':True},'dedicated_corrected_fresh_audit':dedicated,'next_world_diagnostic':next_world,'decision_analysis':{'if_dedicated_positive_next_action':'design/run current-observed entity-targeted movement world diagnostic','if_dedicated_zero_next_action':'still design current-observed world diagnostic with prospective transfer sidecar because neutral cohort variability does not localize natural-use bottleneck','next_action_same_across_dedicated_outcomes':True,'dedicated_fresh_audit_changes_architecture_decision':False,'dedicated_fresh_audit_authorized':False,'fold_basis_invariant_transfer_sidecar_into_next_world_diagnostic':True,'world_diagnostic_design_authorized':True,'world_execution_authorized':False,'selection_qualification':False,'V7_authorized':False,'next_p0':'REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_BASIS_INVARIANT_EVOLVED_TOPOLOGY_WORLD_DIAGNOSTIC_DESIGN_SOURCE_FIRST'},'classification':'DEDICATED_CORRECTED_FRESH_TRANSFER_REPLICATION_NOT_DECISION_RELEVANT_FOLD_BASIS_INVARIANT_SIDECAR_INTO_WORLD_DIAGNOSTIC_DESIGN_NEXT'}
 body['canonical_sha256']=canonical_sha256(body);return body
def main():
 v=build_review();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'classification':v['classification']}))
if __name__=='__main__':main()
