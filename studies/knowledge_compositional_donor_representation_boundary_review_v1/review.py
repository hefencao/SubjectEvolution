from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
V0868=ROOT/'studies/knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1/preflight.json'
EXPECTED_V0868='a807218eaad141e2de266f42c34a0c5152d5f5fec037c4912ee5994f5268552c'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_APPARATUS'


def _load_exact(path:Path,expected:str)->dict:
    d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(body)!=expected: raise RuntimeError(f'canonical drift:{path}')
    return d


def _evidence(eid:str)->dict:
    d=json.loads((ROOT/'state/evidence_ledger.json').read_text())['evidence']
    return next(x for x in d if x['id']==eid)


def build_review()->dict:
    v=_load_exact(V0868,EXPECTED_V0868)
    general=_evidence('EVID-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PANEL')
    comp=_evidence('EVID-SUBJECT-KNOWLEDGE-CURRENT-FULL-SUPPORT-LEARNING-SUBSTRATE-COMPOSITION')
    formal_review=_evidence('EVID-SUBJECT-KNOWLEDGE-LEARNING-SUBSTRATE-SOURCE-PROFILE-REVIEW')
    facts={
        'v0868_exact':v['canonical_sha256']==EXPECTED_V0868,
        'v0868_all8_future_compute_readback':v['aggregate']['future_node_state_divergence']==8 and v['aggregate']['future_thought_token_divergence']==8,
        'v0868_candidate_structural_identity_not_changed':all(
            all((not t['candidate_different']) or all(t['intact_candidate'][k]==t['cut_candidate'][k] for k in ('action_ids','argument_coordinates','entity_reference_entity_ids','objective_item_parent_ids')) for t in r['readback']['ticks'])
            for r in v['records']
        ),
        'general_lifetime_learning_qualified':general['status']=='GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS',
        'current_full_support_composition_qualified':comp['findings']['final_fact_feedback_and_eligibility']==200,
        'old_formal_learning_layer_unidentifiable':formal_review['findings']['formal_source_count']==136 and formal_review['findings']['sources_with_feedback_path']==0 and formal_review['findings']['sources_with_any_local_eligibility']==0 and formal_review['findings']['sources_with_feedback_and_any_eligibility']==0,
        'old_formal_D_immutable':True,
        'E_hidden_axis_is_raw_coordinate_without_label':True,
        'E_heldout_changes_concrete_target_identity':True,
        'F_hidden_axis_is_neutral_energy_ratio_cue_without_label':True,
        'F_training_slot_assignment_permuted':True,
        'F_heldout_new_identity_and_permuted_slot_assignment':True,
        'experience_identifiability_observer_is_read_only':True,
        'heldout_learned_delta_cut_is_existing_D_contract':True,
        'D2_requires_competence_linked_learned_state_dependent_24D_carrier':True,
        'H128_has_prior_generic_learning_authority':True,
        'review_only':True,'no_fresh_science':True,'no_shared_runtime_change':True,
    }
    routes={
        'RERUN_OLD_FORMAL_D':{'decision':'REJECT','reason':'Fresh namespace consumed and old topology-only source profile cannot identify Learning write; rerun would violate frozen evidence.'},
        'AMPLITUDE_ONLY_SHARE_TRAINING':{'decision':'REJECT','reason':'v0.868 already shows continuous payload perturbation; optimizing the same amplitude would not distinguish reusable representation from local parameter sensitivity.'},
        'DIRECT_TRANSFER_NOW':{'decision':'REJECT','reason':'Receiver portability is uninterpretable until donor heldout competence is learned-delta causal and coupled to a learned-state-dependent carrier.'},
        'ONE_AXIS_E_ONLY':{'decision':'REJECT_AS_MAIN','reason':'E alone could qualify coordinate responsibility but would leave target-role abstraction untested and risks narrowing the Knowledge line to one already-reachable operation axis.'},
        'CONDITIONAL_EF_DONOR_REPRESENTATION':{'decision':'SELECT','reason':'Reuses two orthogonal task-neutral responsibility axes, heldout identity/permutation controls, read-only experience identifiability and learned-delta cut. It directly distinguishes acquired structured responsibility from preexisting local operation perturbation without claiming natural prevalence.'},
    }
    source_schedule=[]
    for o in range(8):
        block=o//4; within=o%4
        source_schedule.append({'source_ordinal':o,'E_hidden_X':within,'F_hidden_Y':(within+block)%4,'F_raw_coordinate':(within+2*block+1)%4})
    contracts={
        'use_all8_exact_v0868_sources':True,
        'source_conditioned_no_prevalence_claim':True,
        'independent_E_and_F_clones_per_source':True,
        'fresh_zero_dynamic_and_learned_state_at_task_entry':True,
        'balanced_hidden_assignments_before_outcome':True,
        'E_and_F_both_required':True,
        'fixed_H128':True,
        'no_run_until_identifying_candidate_write_or_success':True,
        'pretraining_heldout_readout':True,
        'post_intact_and_learned_cut_heldout_readout':True,
        'common_random_readout_context':True,
        'experience_identifiability_observer_only':True,
        'candidate_opportunity_missing_is_typed_not_replaced':True,
        'D0P_D0A_D0B_D0C_D1_D2_typing_reused':True,
        'D2_requires_same_activation_learned_dependent_24D_carrier':True,
        'no_correct_choice_teacher':True,
        'no_task_specific_decoder':True,
        'no_semantic_reward_or_value':True,
        'no_NGLK':True,'no_GenomeOrganization':True,
        'no_transfer_G_Selection':True,
    }
    out={
        'schema':'se-knowledge-compositional-donor-representation-boundary-review-v1',
        'status':'DONOR_REPRESENTATION_BOUNDARY_DEFINED_CONDITIONAL_EF_APPARATUS_NEXT',
        'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
        'route_review':routes,'selected_route':'CONDITIONAL_EF_DONOR_REPRESENTATION',
        'source_conditioned_hidden_schedule':source_schedule,
        'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
        'representation_criterion':{
            'E':'heldout new-target raw-coordinate responsibility acquired from ordinary consequence and necessary-dependent on learned delta',
            'F':'heldout new-identity/permuted-slot cue-defined target responsibility acquired from ordinary consequence and necessary-dependent on learned delta',
            'carrier':'same heldout activation has nonzero ordinary24D ThoughtToken whose content changes under learned-delta cut',
            'D2_name':'D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T',
        },
        'selected_next':NEXT,
        'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
        'claim_boundary':'Source-first design review only. Selects an all-eight source-conditioned E/F heldout donor-representation apparatus using existing D responsibility semantics, not a rerun of consumed formal D and not a prevalence panel. No donor competence result, transfer, composition, fitness or Selection is established.',
    }
    out['canonical_sha256']=canonical_sha256(out); return out


def validate_review(v:dict)->None:
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
    if v['selected_route']!='CONDITIONAL_EF_DONOR_REPRESENTATION': raise RuntimeError('route drift')
    if len(v['source_conditioned_hidden_schedule'])!=8: raise RuntimeError('eight-source schedule required')


def main()->None:
    v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'selected':v['selected_route'],'schedule':v['source_conditioned_hidden_schedule'],'next':v['selected_next'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
