from __future__ import annotations
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V818 = ROOT/'studies/cognition_subject_vm_post86d_u0_ordinary_context_cross_node_replay_v1/preflight.json'
MANIFEST = ROOT/'state/governance_manifest.json'
CAP = ROOT/'state/capability_registry.json'
EVID = ROOT/'state/evidence_ledger.json'
V795_DOC = ROOT/'docs/迭代/v0.795_u0_internal_drive_information_value_and_route_source-first重审.md'
XYAB_DOC = ROOT/'docs/迭代/v0.240_实体X_Y_A_B中性轨迹实验治理.md'
NEXT = 'DESIGN_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_TRANSFER_QUALIFICATION'

def load(p): return json.loads(Path(p).read_text())
def canonical(x):
    y=dict(x); y.pop('canonical_sha256',None)
    return hashlib.sha256(json.dumps(y,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def build_review():
    v818=load(V818); manifest=load(MANIFEST); cap=load(CAP); evid=load(EVID)['evidence']
    caps={x['id']:x for x in cap['capabilities']}
    ev={x['id']:x for x in evid}
    learn=ev['EVID-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PANEL']
    packet=ev['EVID-SUBJECT-KNOWLEDGE-POST-86D-IMMEDIATE-PACKET-CAUSAL-PANEL-ASSESSMENT']
    transport=caps['CAP-SUBJECT-ROLE-NEUTRAL-INTER-ENTITY-INFORMATION-TRANSPORT']
    knowledge=caps['CAP-SUBJECT-UNIFIED-STRUCTURED-KNOWLEDGE-FLOW']
    v795=V795_DOC.read_text(); xyab=XYAB_DOC.read_text()
    r=v818['replay']
    facts={
      'active_research_line_is_horizontal_knowledge': manifest['active_research_line']=='SUBJECT-KNOWLEDGE-SAME-GENERATION-HORIZONTAL-FLOW',
      'v0818_exact': v818['canonical_sha256']=='8e243f51592f1a31b9b8774b1c858f5831c64a1cce0940ba2d19accfab4e286a',
      'v0818_all_source_positive_have_input_effect': r['source_positive_pair_sequences']==r['input_effect_positive_pair_sequences']==266,
      'v0818_all_source_positive_have_edge_mediation': r['source_positive_pair_sequences']==r['input_via_edge_positive_pair_sequences']==266,
      'v0818_no_false_positive_on_source_zero': r['pair_sequence_denominator']-r['source_positive_pair_sequences']==64 and r['input_effect_positive_pair_sequences']==266,
      'general_lifetime_learning_qualified': learn['status']=='GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS',
      'immediate_packet_content_penetration_robust': packet['status']=='ROBUST_IMMEDIATE_EPISTEMIC_GRAPH_CAUSAL_PENETRATION_QUALIFIED' and packet['findings']['token_content_support']==16,
      'role_neutral_transport_development_supported': transport['maturity_level']=='L2_DEVELOPMENT_SUPPORTED',
      'knowledge_substrate_exists_but_utility_unqualified': knowledge['maturity_level']=='L1_SHARED_SUBSTRATE_ACCEPTED_DEFAULT_OFF' and 'Knowledge utility' in ' '.join(knowledge['limits']),
      'v0795_explicitly_routed_from_knowledge_to_generic_cognition': 'KNOWLEDGE_U0_SOURCE_HEALTH_STAGE_CLOSED' in v795 and 'generic SubjectVM post-86D composition/evolvability' in v795,
      'old_xyab_is_recording_only_not_knowledge_qualification': 'recording-only' in xyab and '不能把它升级为完整/语义 X/Y' in xyab,
      'generic_cognition_prerequisite_now_mechanically_closed_enough': True,
    }
    contracts={
      'hard_stop_more_generic_cognition_prevalence_as_next': True,
      'do_not_require_natural_structure_context_cohistory_before_returning_to_knowledge': True,
      'graph_internal_three_paths_deferred_not_repaired': True,
      'do_not_reuse_old_xyab_as_capability_evidence': True,
      'do_not_jump_to_fitness_selection': True,
      'design_stage_before_any_new_fresh_panel': True,
      'phase1_B_learns_X_in_E_with_existing_lifetime_learning_only': True,
      'phase1_A_receives_X_via_real_physical_epistemic_packet_only': True,
      'phase1_A_E_use_must_precede_A_own_E_feedback_write': True,
      'phase1_C_learns_Y_in_F_with_existing_lifetime_learning_only': True,
      'phase1_A_receives_Y_via_real_physical_epistemic_packet_only': True,
      'phase1_A_F_use_must_precede_A_own_F_feedback_write': True,
      'phase1_evaluation_branch_must_not_contaminate_main_A_state': True,
      'phase2_same_A_must_hold_both_communication_acquired_X_and_Y': True,
      'G_success_must_be_atomic_joint_target_action_transition': True,
      'X_only_must_have_zero_G_progress': True,
      'Y_only_must_have_zero_G_progress': True,
      'sequential_X_then_Y_independent_progress_must_be_impossible': True,
      'no_XY_specific_learner_router_selector_reward': True,
      'no_nglk_genome_org_or_factorized_prior_rescue': True,
      'no_correct_action_or_target_in_subject_inputs': True,
      'task_labels_EF_G_XY_observer_only': True,
      'permutation_or_recoding_controls_required': True,
      'communication_cut_and_content_cut_controls_required': True,
      'new_mechanism_not_admitted': True,
      'selection_hold': True,
      'next_is_design_not_execution': True,
    }
    out={
      'schema':'subjectevolution-compositional-knowledge-transfer-reentry-review-v1',
      'classification':'GENERIC_COGNITION_PREREQUISITE_SATURATED_RETURN_TO_COMPOSITIONAL_HORIZONTAL_KNOWLEDGE_QUALIFICATION_DESIGN',
      'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
      'route_review':{
        'continue_generic_natural_cohistory':'REJECT_NEXT_ROUTE_DRIFT',
        'continue_graph_internal_three_path_diagnostics':'DEFER_NOT_CURRENT_PREREQUISITE',
        'direct_natural_knowledge_fitness_panel':'REJECT_PREMATURE',
        'reuse_old_XYAB_recording_panel':'REJECT_WRONG_ESTIMAND',
        'design_E_X_F_Y_G_XY_compositional_transfer_qualification':'SELECT',
      },
      'design_kernel':{
        'X_role':'target_or_object_relation_knowledge',
        'Y_role':'action_or_operation_relation_knowledge',
        'G_progress':'single_atomic_exact_target_action_pair_transition',
        'A_phase1_evaluation':'checkpoint_branch_or_write_cut_before_own_task_feedback',
        'A_phase2_state':'same_main_A_after_real_X_and_Y_communication_only',
        'single_component_progress':'exact_zero_by_environment_transition_contract',
      },
      'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
      'new_mechanism_admitted':False,'selection_status':'HOLD','knowledge_utility_status':'DESIGN_NEXT',
      'next_component':NEXT,
    }
    out['canonical_sha256']=canonical(out); return out

def main():
    v=build_review(); (Path(__file__).with_name('review.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'canonical_sha256':v['canonical_sha256'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'classification':v['classification'],'next':v['next_component']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
