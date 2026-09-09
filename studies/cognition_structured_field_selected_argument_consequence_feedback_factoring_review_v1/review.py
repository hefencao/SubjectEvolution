from __future__ import annotations
import hashlib, inspect, json
from pathlib import Path
from typing import Any

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract
from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import closeout as parent
from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_MODULATION_FACT_WIDTH
from se.subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES, SubjectVMObjectiveEventBatch, SubjectVMTraceStorage
from se.subject_vm.feedback_ingress import commit_latest_objective_feedback
from se.subject_vm.action_candidate import SubjectVMCandidateResidualBatch
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner, SubjectVMEntityRelationWorkingSetView
from se.subject_vm.prediction import project_candidate_predictions
from se.subject_vm.settlement_credit_binding import bind_settlement_to_emission
from se.subject_vm.canonical_decision_ancestry import SubjectVMCanonicalDecisionCausalAncestryBatch
from se.runtime.subject_vm_activation import (
    apply_subject_vm_structured_operation_fields_to_intents,
    commit_subject_vm_policy_decision_eligibility,
)
from se.runtime.subject_vm_trace import capture_subject_vm_objective_snapshot
from se.runtime.simulation_step_support import SimulationStepSupportMixin

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'review.json'
PARENT_SHA='ae42f76326a303f2da34dd8d2826ee687b43c1a0af9148013db9d2acb282f057'
NEXT='DESIGN_GENERIC_SUBJECT_VM_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING'


def canonical(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def source(obj)->str:
    return inspect.getsource(obj)

def build()->dict[str,Any]:
    p=parent.build()
    cfg=contract.subject_vm_task_config()
    event_fields=set(SubjectVMObjectiveEventBatch.__dataclass_fields__)
    latest=source(commit_latest_objective_feedback)
    trace_init=source(SubjectVMTraceStorage.__init__)
    trace_append=source(SubjectVMTraceStorage.append)
    residual=source(SubjectVMCandidateResidualBatch.feedback_values)
    item_feedback=source(SubjectVMEntityRelationWorkingSetOwner.record_objective_item_feedback)
    item_features=source(SubjectVMEntityRelationWorkingSetView.neural_objective_item_values)
    item_stage=source(SimulationStepSupportMixin._stage_subject_vm_world_candidate_residuals)
    prediction=source(project_candidate_predictions)
    emission=source(bind_settlement_to_emission)
    structured=source(apply_subject_vm_structured_operation_fields_to_intents)
    policy=source(commit_subject_vm_policy_decision_eligibility)
    snapshot=source(capture_subject_vm_objective_snapshot)
    ancestry_fields=set(SubjectVMCanonicalDecisionCausalAncestryBatch.__dataclass_fields__)
    v299=(ROOT/'docs/迭代/v0.299_canonical_decision_causal_ancestry_carrier准入审查.md').read_text()
    v301=(ROOT/'docs/迭代/v0.301_delayed_evidence_consumer必要性source-first审查.md').read_text()
    v970=(ROOT/'docs/迭代/v0.970_structured_operation_field_readout工程实现.md').read_text()

    facts={
      'parent_v0987_exact':p['canonical_sha256']==PARENT_SHA,
      'zero_simulation_world_steps':True,
      'shared_runtime_change_false':True,
      'objective_event_has_canonical_event_id':'event_ids' in event_fields,
      'objective_event_has_final_argument_coordinates':'argument_coordinates' in event_fields,
      'objective_event_has_final_argument_values':'argument_values' in event_fields,
      'objective_event_has_internal_resource_delta':'resolution_internal_resource_delta' in event_fields,
      'objective_event_has_success_failure':{'success','failure_reason'} <= event_fields,
      'objective_snapshot_copies_final_intent_arguments':'intents.argument_coordinates' in snapshot and 'intents.argument_values' in snapshot,
      'structured_share_replaces_final_argument':'coordinates[share, 0]' in structured and 'batch.argument_coordinates' in structured,
      'structured_share_clears_legacy_candidate_route':'candidate_route=cleared_optional' in structured,
      'latest_feedback_drops_argument_identity':'argument_coordinates' not in latest and 'argument_values' not in latest,
      'latest_feedback_drops_success_failure':'batch.success' not in latest and 'batch.failure_reason' not in latest,
      'latest_feedback_keeps_flat_objective_facts':'objective_fact_vector' in latest and 'storage.feedback_fact' in latest,
      'base_feedback_fact_width21':SUBJECT_VM_MODULATION_FACT_WIDTH==21 and SUBJECT_VM_FEEDBACK_ACTION_WIDTH==8,
      'trace_does_not_allocate_argument_history':'self.argument_coordinates' not in trace_init and 'self.argument_values' not in trace_init,
      'trace_does_not_append_argument_history':'batch.argument_coordinates' not in trace_append and 'batch.argument_values' not in trace_append,
      'candidate_residual_only_pre_mask_four_facts':all(x in residual for x in ('present','feasible','residual','identity_bound')) and 'argument' not in residual,
      'objective_item_can_present_candidate_argument_context':'objective_item_argument_coordinates' in item_features and 'objective_item_argument_values' in item_features,
      'objective_item_world_feedback_only_success':'success_values' in item_feedback and 'resolution_internal_resource_delta' not in item_feedback,
      'objective_item_feedback_only_candidate_route':'candidate_route' in item_stage and 'parent_id == 0' in item_stage,
      'prediction_is_action_conditioned_flat21d':'SUBJECT_VM_MODULATION_FACT_WIDTH' in prediction and 'argument_coordinates' not in prediction,
      'legacy_emission_binding_uses_candidate_argument':'candidates.argument_coordinates' in emission,
      'legacy_emission_binding_not_structured_final_intent':'ActionIntent' not in emission and 'SubjectVMObjectiveEventBatch' not in emission,
      'canonical_ancestry_has_event_and_policy_marks':{'event_ids','node_marks','node_fast_marks','edge_marks','edge_fast_marks'} <= ancestry_fields,
      'canonical_ancestry_has_no_consequence':not ({'success','objective_delta','argument_coordinates'} & ancestry_fields),
      'v299_provenance_only_admission':'delayed evidence consumer authorization：`false`' in v299,
      'v301_old_event_consumer_stays_unadmitted':'C2：按 event ID join carrier，再复用 graph-owned modulation 与 existing learned writer' in v301 and 'HYPOTHESIS ONLY / NOT ADMITTED' in v301,
      'v970_policy_eligibility_adds_action_reference_enum':'Action → REFERENCE → ENUM' in v970 and '三部分都 additive 进入同一 policy eligibility' in v970,
      'v970_scalar_delayed_credit_still_off':'SCALAR只保留当前projection derivative provenance' in v970,
      'current_v4_canonical_ancestry_disabled':not cfg.canonical_decision_ancestry_carrier_enabled,
      'current_v4_feedback_plasticity_existing_writer':cfg.feedback_plasticity.enabled and cfg.feedback_plasticity.eligibility_source_schema=='sampled-policy-decision-v1',
    }
    if not all(facts.values()):
        raise RuntimeError([k for k,v in facts.items() if not v])

    owner_matrix={
      'ObjectiveEvent_transient':{'selected_argument_identity':True,'settled_world_consequence':True,'exact_final_event_id':True,'graph_learning_carrier':False,'gap':'relation is lost before ordinary feedback ingress'},
      'latest_objective_feedback':{'selected_argument_identity':False,'settled_world_consequence':True,'exact_final_event_id':True,'graph_learning_carrier':True,'gap':'flat facts require literal consequence-coordinate reader'},
      'trace_prediction_evidence':{'selected_argument_identity':False,'settled_world_consequence':True,'exact_final_event_id':True,'graph_learning_carrier':False,'gap':'trace does not persist argument provenance'},
      'candidate_residual':{'selected_argument_identity':True,'settled_world_consequence':False,'exact_final_event_id':False,'graph_learning_carrier':True,'gap':'pre-mask hypothetical candidate, not final structured settlement'},
      'objective_item_context':{'selected_argument_identity':True,'settled_world_consequence':'success_bit_only','exact_final_event_id':'candidate_parent_only','graph_learning_carrier':True,'gap':'structured final SHARE clears legacy candidate route; no realized delta'},
      'prediction':{'selected_argument_identity':False,'settled_world_consequence':'predicted_flat21d','exact_final_event_id':'settlement_sidecar','graph_learning_carrier':True,'gap':'Action-conditioned, not final argument-conditioned'},
      'legacy_emission_credit':{'selected_argument_identity':True,'settled_world_consequence':'legacy settlement sign','exact_final_event_id':False,'graph_learning_carrier':'local eligibility','gap':'candidate/local carrier and old objective_delta[0] semantics; not structured final decision'},
      'canonical_decision_ancestry':{'selected_argument_identity':'implicit in REFERENCE/ENUM policy marks','settled_world_consequence':False,'exact_final_event_id':True,'graph_learning_carrier':'provenance-only','gap':'default-off; no consequence consumer by admitted contract'},
    }
    routes={
      'KEEP_FLAT_FACTS_AND_SELECT_HIDDEN_COMPATIBLE_SOURCE':{'decision':'REJECT','reason':'E hidden coordinate is the responsibility to learn; hidden-conditioned feedback-port source selection would recreate answer-bearing literal vocabulary.'},
      'ENABLE_LEGACY_EMISSION_CREDIT_BINDING':{'decision':'REJECT','reason':'It binds hypothetical candidates and local eligibility, while structured final fields clear that candidate route; its settled scalar is not selected structured-argument consequence.'},
      'REOPEN_EVENT_KEYED_DELAYED_ACTION_CONSUMER':{'decision':'REJECT_CURRENTLY','reason':'v0.987 shows parameter-frame information loss, not historical event-identity ambiguity. v0.301 event-consumer admission trigger remains unmet.'},
      'PROMOTE_OBJECTIVE_ITEM_SUCCESS_TO_TEACHER':{'decision':'REJECT','reason':'ObjectiveItem feedback is candidate-parent scoped and only a success bit; promoting it to structured body decisions would broaden owner/lifecycle semantics and risk turning success into direct teacher authority.'},
      'DIRECT_OBJECTIVE_DELTA_TIMES_POLICY_ANCESTRY':{'decision':'REJECT','reason':'Would bypass graph-owned interpretation and reproduce v0.301 rejected direct terminal scalar authority.'},
      'SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING':{'decision':'SELECT_DESIGN_REVIEW','reason':'ObjectiveEvent already co-locates final argument provenance and ordinary settled facts before feedback flattening. A stateless, action-owned physical projection can preserve this local frame into ordinary feedback, while graph-owned modulation and the existing sampled-policy learned-delta writer remain the only interpretation/write owners.'},
    }
    contracts={
      'mechanism_kind':'route/projection, not owner or learner',
      'input_authority':'ordinary final ActionIntent/ObjectiveEvent argument provenance + already-settled physical resolution only',
      'no_hidden_or_task_semantics':True,
      'no_correct_choice_or_reward':True,
      'graph_owned_modulation_retained':True,
      'existing_learned_delta_writer_retained':True,
      'canonical_ancestry_consumer_not_admitted_by_this_review':True,
      'scalar_specific_learning_not_admitted':True,
      'default_disabled_required':True,
      'next_design_must_compare':'append generic selected-argument settled-fact ingress vs action-owned aligned settlement sidecar; quantify storage/runtime cost and backward ABI before implementation',
    }
    unsigned={
      'schema':'se-cognition-structured-field-selected-argument-consequence-feedback-factoring-review-v1',
      'status':'SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING_DESIGN_REVIEW_NEXT',
      'facts':facts,'owner_matrix':owner_matrix,'route_review':routes,'selected_route':'SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING',
      'contracts':contracts,'next':NEXT,
      'claim_boundary':'Zero-Simulation source/ABI review only. It does not admit implementation, event-keyed delayed consumer, direct reward/value, scalar learner, fresh v5, transfer, G, fitness or Selection.'
    }
    return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
    v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{sum(v['facts'].values())}/{len(v['facts'])}",'selected':v['selected_route'],'next':v['next'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
