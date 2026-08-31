from __future__ import annotations

import ast
import copy
import importlib.util
import json
from pathlib import Path
import sys

import pytest

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(STUDY))
from contract import (
    ASSIGNMENTS,BLOCKS,BRANCH_SCHEMA,BRANCH_SCHEDULE_SEEDS,CELLS,D,IDENTIFIED_LABEL,
    PANEL_TICKS,SUCCESS_LABEL,aligned_nonzero,assemble_panel,assess_block,assess_branch,
    designated_arm_for_pair,h1_arms,mediation_pair_ordinals_for_arm,mediation_pair_schedule,
    panel_descriptor_sha,selected_panel_descriptors,sign,structure_pairs,target_source_paths,
)


def _funcs(path:Path):
    tree=ast.parse(path.read_text()); return {n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
def _eq(a,b): return ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)

def _intent(entity=1,subject=11,action=0):
    return {'entity_id':entity,'subject_id':subject,'intent_id':7,'final_action':action,'controller_kind':1,'target_index':-1,'target_entity_id':0,'direction_x':0,'direction_y':0,'argument_coordinates':None,'argument_values':None}
def _owner(entity=1,subject=11,accepted=False,energy=10.0):
    return {'entity_id':entity,'subject_id':subject,'lineage_id':5,'generation':1,'pre_energy':energy,'pre_fertility':1.0,'reproduction_requirement':4.0,'reproduction_eligible':True,'reproduction_probability':0.25,'post_energy':energy,'post_fertility':1.0,'accepted_reproduction':accepted}
def _identified(pi,pair,side,learned_accepts=True):
    return {'schema':BRANCH_SCHEMA,'pair_ordinal':pi,'structures':list(pair),'structure_side':side,'side_orientation':1 if side==pair[0] else -1,'raw_status':'BRANCH_COMPLETE_ASSESSMENT_NOT_RUN','anchor_tick':20,'boundary':{'treated_owner_keys':['1:11'],'treated_owner_count':1,'write_rows':[{'owner_key':'1:11','entity_id':1,'subject_id':11,'generation':1,'treatment_structure_index':side,'current_structure_index':side}],'neutral_clone_exact_before_intervention':True,'neutral_intervention_scope_exact':True,'neutral_masked_post_intervention_matches_source':True,'future_learning_enabled_both_branches':True,'owner_generation_requirement':1,'structure_identity_exact':True},'branch_records':[{'record_index':0,'world_tick':21,'learned':{'pre_world_body_sha256':'same','canonical_intents':[_intent(action=1)],'owners':[_owner(accepted=learned_accepts)]},'neutral':{'pre_world_body_sha256':'same','canonical_intents':[_intent(action=2)],'owners':[_owner(accepted=not learned_accepts)]}}]}
def _censor(pi,pair,side):
    return {'schema':BRANCH_SCHEMA,'pair_ordinal':pi,'structures':list(pair),'structure_side':side,'side_orientation':1 if side==pair[0] else -1,'raw_status':'CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY','anchor_tick':None,'branch_records':[]}

def _arm(block,assignment,cell,support_pair=None,identified=True):
    counts={}
    if support_pair is not None:
        s1,s2=structure_pairs()[support_pair]
        counts={str(s1):2,str(s2):0} if cell=='H1' else {str(s1):1,str(s2):1}
    branches=[]
    if cell=='H1':
        for pi in mediation_pair_ordinals_for_arm(block['id'],assignment):
            pair=structure_pairs()[pi]
            for side in pair:
                if identified and pi==support_pair and side==pair[0]: branches.append(_identified(pi,pair,side,True))
                else: branches.append(_censor(pi,pair,side))
    return {'block_id':block['id'],'panel':block['panel'],'cohort':block['cohort'],'world_seed':block['world_seed'],'assignment_seed':block['assignment_seed'],'replacement_seed':block['replacement_seed'],'assignment':assignment,'cell':cell,'ticks_recorded':PANEL_TICKS,'world_identity_sha256':f"world-{block['id']}",'structure_panel_sha256':f"panel-{block['panel']}",'structure_panel_descriptor_sha256':f"descriptor-{block['panel']}",'initial_static_policy_learning_affordance_all':True,'treatment_structure_index_by_lineage':{'1':0},'reciprocal_assignment_integrity':True,'descendant_parent_births_by_treatment_structure_index':counts,'parent_child_identity_all':True,'newborn_acquired_delta_zero_all':True,'inherit_structure_on_birth':True,'parent_copy_pre_replacement_all':True,'neutral_replacement_count':1 if cell=='H0' else 0,'birth_count':1,'neutral_replacement_parent_identity_different_all':True,'neutral_replacement_source_panel_all':True,'neutral_replacement_static_positive_all':True,'neutral_replacement_nonstructural_unchanged_all':True,'neutral_replacement_before_next_activation_all':True,'policy_decision_eligibility_schema':'sampled-categorical-causal-ancestry-score-v1','feedback_plasticity_eligibility_source_schema':'sampled-policy-decision-v1','E6_binding_or_consumption_enabled':False,'mutation_evolution_enabled':False,'sampled_policy_credit_superiority_claimed':False,'latent_ownership_mechanism_used':False,'correlated_mutation_mechanism_used':False,'observer_lineage_or_structure_feedback':False,'designer_fitness_or_reward':False,'mediation_branches':branches}


def test_fresh_static_panel_supply_and_sha():
    p1,_,n1=selected_panel_descriptors('P1'); p2,_,n2=selected_panel_descriptors('P2')
    assert n1==39 and n2==37 and len(p1)==len(p2)==24
    assert len({x['structural_sha256'] for x in p1})==24 and len({x['structural_sha256'] for x in p2})==24
    assert panel_descriptor_sha('P1')=='fae11f5a07be021ee685b1224ef401080e25068a4875809acfb54eeca3f72398'
    assert panel_descriptor_sha('P2')=='00a2f76069d0989b9139f0985f39302db0a19d3fb0d99cd1b5221954eb756c88'

def test_balanced_schedule_seeds_are_frozen():
    assert BRANCH_SCHEDULE_SEEDS=={('P1','A'):364501,('P1','B'):364502,('P2','A'):364503,('P2','B'):364504}

def test_every_panel_cohort_covers_all_pairs_exactly_once():
    for panel in ('P1','P2'):
        for cohort in ('A','B'):
            sched=mediation_pair_schedule(panel,cohort)
            assert list(sched)==h1_arms(panel,cohort)
            assert all(len(v)==3 for v in sched.values())
            flat=[x for v in sched.values() for x in v]
            assert sorted(flat)==list(range(12)) and len(flat)==len(set(flat))==12

def test_each_pair_has_one_designated_arm_per_cohort():
    for panel in ('P1','P2'):
        for cohort in ('A','B'):
            for pi in range(12):
                arm=designated_arm_for_pair(panel,cohort,pi)
                assert pi in mediation_pair_schedule(panel,cohort)[arm]

def test_each_h1_arm_has_three_pairs_and_six_side_tasks():
    for b in BLOCKS:
        for a in ASSIGNMENTS:
            assert len(mediation_pair_ordinals_for_arm(b['id'],a))==3

def test_primary_contrast_contract():
    assert D(0,0)==0.0 and D(2,0)==1.0 and D(0,2)==-1.0
    assert sign(0)==0 and sign(.1)==1 and sign(-.1)==-1
    assert aligned_nonzero(.2,1) and not aligned_nonzero(-.2,1)

def test_v0345_primary_estimand_functions_are_ast_exact():
    new=_funcs(STUDY/'contract.py'); old=_funcs(PROJECT/'studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/contract.py')
    for name in ('structure_pairs','heredity_on','sign','D','C','I','aligned_nonzero','assignment_indices','reciprocal_ok','replacement_index'):
        assert _eq(new[name],old[name]),name

def test_v3_branch_assessor_functions_are_ast_exact():
    new=_funcs(STUDY/'contract.py'); old=_funcs(PROJECT/'studies/d1z_subject_vm_selection_integrated_colocalization_v3/contract.py')
    for name in ('owner_key','_intent_tuple','intent_map','owner_map','differing_intent_owners','_reproduction_state_diff','assess_branch'):
        assert _eq(new[name],old[name]),name

def test_v3_layered_branch_runtime_functions_are_ast_exact():
    new=_funcs(STUDY/'run_probe.py'); old=_funcs(PROJECT/'studies/d1z_subject_vm_selection_integrated_colocalization_v3/run_probe.py')
    for name in ('_feedback_plasticity_accounting_snapshot','_feedback_plasticity_accounting_delta','_capture_activation_prestate','_capture_persistent_writers_from_returned_batch','batch_accounting_coverage_exact','step_with_predeath_write_capture','neutralize_treated_learned_state','intervention_scope_exact','preintent_world_body_projection','_preintent_world_body_sha','_branch_record','_all_written_owners_branchable'):
        assert _eq(new[name],old[name]),name

def test_sampled_policy_subject_config_is_ast_exact_to_v0354_replication():
    new=_funcs(STUDY/'run_probe.py'); old=_funcs(PROJECT/'studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/run_probe.py')
    assert _eq(new['_subject_config'],old['_subject_config'])

def test_branch_censor_is_valid_non_evaluable():
    r=assess_branch(_censor(1,(2,3),2)); assert r['valid'] and not r['evaluable'] and not r['identified']
def test_branch_identifies_structure_oriented_direction():
    assert assess_branch(_identified(1,(2,3),2,True))['witnesses'][0]['structure_oriented_M']==1
    assert assess_branch(_identified(1,(2,3),3,False))['witnesses'][0]['structure_oriented_M']==1

def test_branch_preintent_mismatch_fails_closed():
    x=_identified(1,(2,3),2);x['branch_records'][0]['neutral']['pre_world_body_sha256']='bad';r=assess_branch(x);assert not r['valid'] and r['status']=='INVALID_PREINTENT_WORLD_DIVERGENCE'
def test_branch_clone_mismatch_fails_closed():
    x=_identified(1,(2,3),2);x['boundary']['neutral_clone_exact_before_intervention']=False;r=assess_branch(x);assert not r['valid'] and r['status']=='INVALID_BRANCH_CLONE_IDENTITY'

def test_block_rejects_unexpected_non_designated_branch():
    b=BLOCKS[0]; reports={(a,c):_arm(b,a,c) for a in ASSIGNMENTS for c in CELLS}
    pi=next(x for x in range(12) if x not in mediation_pair_ordinals_for_arm(b['id'],'A'))
    pair=structure_pairs()[pi]; reports[('A','H1')]['mediation_branches'].append(_censor(pi,pair,pair[0]))
    with pytest.raises(ValueError,match='unexpected mediation branch'): assess_block(reports,b['id'])

def test_block_rejects_missing_designated_side():
    b=BLOCKS[0]; reports={(a,c):_arm(b,a,c) for a in ASSIGNMENTS for c in CELLS}
    reports[('A','H1')]['mediation_branches'].pop()
    with pytest.raises(ValueError,match='missing designated mediation sides'): assess_block(reports,b['id'])

def test_primary_counts_survive_all_mediation_censors():
    b=BLOCKS[0]; pi=0; reports={(a,c):_arm(b,a,c,support_pair=pi,identified=False) for a in ASSIGNMENTS for c in CELLS}; out=assess_block(reports,b['id'])
    assert out['integrity_ok'] and out['pair_results'][pi]['C_H1']==1.0 and out['pair_results'][pi]['C_H0']==0.0

def test_full_synthetic_panel_can_identify_one_pair_per_panel():
    blocks=[]
    for b in BLOCKS:
        pi=0
        reports={(a,c):_arm(b,a,c,support_pair=pi,identified=True) for a in ASSIGNMENTS for c in CELLS}
        blocks.append(assess_block(reports,b['id']))
    panel=assemble_panel(blocks)
    assert panel['status']==SUCCESS_LABEL and panel['selection_qualification'] is True and panel['selection_qualification_scope']=='SAMPLED_POLICY_CONFIGURATION_DEVELOPMENT_GRADE_ONLY' and panel['baseline_promotion'] is False and panel['sampled_policy_credit_superiority_claimed'] is False and panel['identified_pair_count']==2
    assert all(x['supported'] for x in panel['structure_panels'].values())

def test_no_mediation_witness_keeps_valid_panel_but_not_qualified():
    blocks=[]
    for b in BLOCKS:
        reports={(a,c):_arm(b,a,c,support_pair=0,identified=False) for a in ASSIGNMENTS for c in CELLS};blocks.append(assess_block(reports,b['id']))
    panel=assemble_panel(blocks);assert panel['status']=='NOT_QUALIFIED_OR_INCONCLUSIVE' and panel['invalid_block_count']==0 and panel['invalid_branch_count']==0

def test_wrong_mediation_direction_does_not_identify():
    blocks=[]
    for b in BLOCKS:
        reports={(a,c):_arm(b,a,c,support_pair=0,identified=False) for a in ASSIGNMENTS for c in CELLS}
        # only if pair0 is designated here, set S1 witness opposite positive primary direction
        for a in ASSIGNMENTS:
            if 0 in mediation_pair_ordinals_for_arm(b['id'],a):
                pair=structure_pairs()[0]; arr=reports[(a,'H1')]['mediation_branches']; reports[(a,'H1')]['mediation_branches']=[_identified(0,pair,pair[0],False) if x['pair_ordinal']==0 and x['structure_side']==pair[0] else x for x in arr]
        blocks.append(assess_block(reports,b['id']))
    assert assemble_panel(blocks)['selection_qualification'] is False

def test_mechanical_branch_invalidity_fails_panel_closed():
    blocks=[]; damaged=False
    for b in BLOCKS:
        reports={(a,c):_arm(b,a,c,support_pair=0,identified=True) for a in ASSIGNMENTS for c in CELLS}
        if not damaged:
            for a in ASSIGNMENTS:
                for branch in reports[(a,'H1')]['mediation_branches']:
                    if branch.get('raw_status')=='BRANCH_COMPLETE_ASSESSMENT_NOT_RUN':
                        branch['boundary']['neutral_clone_exact_before_intervention']=False
                        damaged=True
                        break
                if damaged:
                    break
        blocks.append(assess_block(reports,b['id']))
    assert damaged is True
    p=assemble_panel(blocks);assert p['status']=='INVALID_FAIL_CLOSED' and p['selection_qualification'] is False and p['invalid_branch_count']>=1

def test_static_positive_h0_integrity_is_required():
    b=BLOCKS[0];reports={(a,c):_arm(b,a,c) for a in ASSIGNMENTS for c in CELLS};reports[('A','H0')]['neutral_replacement_static_positive_all']=False
    assert assess_block(reports,b['id'])['integrity_ok'] is False

def test_runner_worker_contract():
    spec=importlib.util.spec_from_file_location('panel',STUDY/'run_panel.py');assert spec and spec.loader;m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    assert len(m.jobs())==32 and m.resolve_max_workers(16,32)==16 and 1<=m.resolve_max_workers(0,32)<=16
    with pytest.raises(ValueError):m.resolve_max_workers(8,32)

def test_probe_declares_designated_schedule_and_no_old_pair_sample():
    s=(STUDY/'run_probe.py').read_text(); assert 'mediation_pair_ordinals_for_arm' in s and 'MEDIATION_PAIR_SAMPLE_SEEDS' not in s and 'STRUCTURE_PANELS' not in s

def test_probe_static_panel_and_h0_capability_floor_are_explicit():
    s=(STUDY/'run_probe.py').read_text();assert 'selected_panel_descriptors' in s and 'neutral_replacement_static_positive_all' in s and 'initial_static_policy_learning_affordance_all' in s

def test_source_paths_unique_and_include_current_authority():
    paths=target_source_paths();assert len(paths)==len(set(paths));assert 'docs/迭代/v0.397_integrated_v5_report_provenance_symbol_closure_zero_sim修复.md' in paths and 'studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/run_probe.py' in paths and 'studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/target.json' in paths and 'studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/target.json' in paths

def test_fresh_audit_is_clean_and_old_identity_reuse_forbidden():
    a=json.loads((STUDY/'fresh_seed_audit.json').read_text())
    assert a['status']=='PASS' and a['selected_family']=='364xxx' and a['all_candidate_seeds_unused'] is True and a['collisions']==[]
    assert len(a['candidate_seeds'])==76 and a['git_independent_selected_family_hits']==0 and a['external_shallow_selected_family_hits']==0
    assert a['historical_323xxx_reuse'] is False and a['historical_344xxx_reuse'] is False and a['historical_350xxx_reuse'] is False and a['historical_355xxx_reuse'] is False and a['historical_360xxx_reuse'] is False and a['historical_362xxx_reuse'] is False
    assert a['world_simulation_runs_during_audit']==0 and [x['family'] for x in a['rejected_families']]==['363xxx']

def test_close_before_rename_finalization():
    # mechanical fake: finalize must call close before rename
    spec=importlib.util.spec_from_file_location('probe',STUDY/'run_probe.py');assert spec and spec.loader;m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    events=[]
    class P:
        def is_dir(self): return True
        def rename(self,other): events.append('rename')
    class F:
        def exists(self): return False
    class Sim: pass
    old=m.close_simulations
    try:
        m.close_simulations=lambda sims:events.append('close')
        m.finalize_arm_directory(partial=P(),final=F(),simulations=(Sim(),))
    finally:m.close_simulations=old
    assert events==['close','rename']

def test_sampled_policy_schema_provenance_is_fail_closed():
    b=BLOCKS[0]
    reports={(a,c):_arm(b,a,c) for a in ASSIGNMENTS for c in CELLS}
    reports[('A','H1')]['policy_decision_eligibility_schema']='wrong-schema'
    assert assess_block(reports,b['id'])['integrity_ok'] is False


def test_target_preview_is_zero_sim_and_sampled_policy_scoped():
    import contract as C
    target=C.build_target(project=PROJECT)
    assert target['mechanical_preflight']=={'preregistration_simulation_runs':0,'synthetic_and_static_tests_passed':42,'parent_repaired_v5_regression_tests_passed':42,'repaired_clone_exact_continuation_regression_tests_passed':4,'runtime_schema':'se-subject-vm-runtime-v26','full_checkpoint_owns_subject_vm_snapshot':True,'candidate_residual_fields_in_semantic_surface':True,'legacy_e5_fields_in_semantic_surface':True,'integrated_E6_binding_consumption_enabled':False,'shared_runtime_change':False,'protocol_exact_to_repaired_v5_science':True,'run_arm_global_symbol_closure_regression':True,'report_provenance_v2_smoke':True,'compact_policy_sidecar_only_observer':True,'full_fd_detached_controller_required':True}
    assert target['credit_source_contract']=={
        'policy_decision_schema':'sampled-categorical-causal-ancestry-score-v1',
        'feedback_plasticity_eligibility_source_schema':'sampled-policy-decision-v1',
        'ordinary_feedback_plasticity_modulation_unchanged':True,
        'E6_binding_consumption_enabled':False,
        'shared_runtime_change':False,
        'new_mechanism':False,
    }
    assert target['frozen_boundaries']['v0384_v2_repeatable_B0_colocalization']=='SUPPORTED'
    assert target['frozen_boundaries']['historical_152xxx_reused'] is False and target['frozen_boundaries']['historical_318xxx_reused'] is False and target['frozen_boundaries']['historical_320xxx_reused'] is False
    assert target['frozen_boundaries']['candidate_residual_clone_parity_repair']=='FULL_VALIDATED_V25' and target['frozen_boundaries']['legacy_e5_clone_parity_repair']=='FULL_VALIDATED_V26'
    assert target['frozen_boundaries']['same_owner_B2_preserved'] is True and target['frozen_boundaries']['sampled_action_replaces_B2'] is False
    assert target['compact_policy_sidecar_contract']['persistent_categorical_trace_writer_enabled'] is False
    assert target['compact_policy_sidecar_contract']['stateless_rng_recomputation'] is True
    assert target['compact_policy_sidecar_contract']['recomputed_action_must_equal_runtime_action'] is True
    assert target['integrated_gate']['selection_qualification_if_supported']=='SAMPLED_POLICY_CONFIGURATION_DEVELOPMENT_GRADE_ONLY_BASELINE_PROMOTION_SEPARATE'
    assert 'generic superiority' in target['claim_boundary']



def test_v6_science_and_assessor_functions_are_ast_exact_to_repaired_v5():
    newc=_funcs(STUDY/'contract.py'); oldc=_funcs(PROJECT/'studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/contract.py')
    for name in ('structure_pairs','h1_arms','mediation_pair_schedule','mediation_pair_ordinals_for_arm','designated_arm_for_pair','block_by_id','heredity_on','sign','D','C','I','aligned_nonzero','assignment_indices','reciprocal_ok','replacement_index','owner_key','_intent_tuple','intent_map','owner_map','differing_intent_owners','_reproduction_state_diff','assess_branch','assess_block','assemble_panel'):
        assert _eq(newc[name],oldc[name]),name
    newr=_funcs(STUDY/'run_probe.py'); oldr=_funcs(PROJECT/'studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/run_probe.py')
    for name in ('_close_sim','close_simulations','finalize_arm_directory','_subject_config','_sha','_sha_pickle','_full_semantic_sha','_host_copy','preintent_world_body_projection','_preintent_world_body_sha','_masked_full_sha','_world_identity','_snapshot','_hash_row','_learned','_row_nonstructural_hash','_entity_row_hash','assignment_indices','reciprocal_ok','replacement_index','_apply_structure','_inc','_owner_key','_find_owner_row','_feedback_plasticity_accounting_snapshot','_feedback_plasticity_accounting_delta','_capture_activation_prestate','_capture_persistent_writers_from_returned_batch','batch_accounting_coverage_exact','step_with_predeath_write_capture','_all_written_owners_branchable','neutralize_treated_learned_state','intervention_scope_exact','_softmax','_pre_owner_snapshot','_accepted_parent_keys','_canonical_intents','_branch_record','_side_specs'):
        assert _eq(newr[name],oldr[name]),name
    newp=_funcs(STUDY/'run_panel.py'); oldp=_funcs(PROJECT/'studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/run_panel.py')
    for name in ('jobs','resolve_max_workers','run_panel'):
        assert _eq(newp[name],oldp[name]),name
    newa=_funcs(STUDY/'independent_assessment.py'); olda=_funcs(PROJECT/'studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/independent_assessment.py')
    for name in ('_canonical_map','_validate_branch_sidecar','_validate_report_sidecars','assess'):
        assert _eq(newa[name],olda[name]),name


def test_compact_sidecar_does_not_enable_persistent_categorical_writer():
    text=(STUDY/'run_probe.py').read_text()
    assert 'enable_categorical_sampling_trace' not in text
    assert 'categorical_from_logits_with_trace' in text
    assert 'INVALID_OBSERVER_RECOMPUTED_ACTION_MISMATCH' in text


def test_compact_sidecar_layer_order_is_diagnostic_only():
    spec=importlib.util.spec_from_file_location('probe_v3',STUDY/'run_probe.py'); assert spec and spec.loader
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    base={'observer_valid':True,'invalid_reason':None,'owners':{'1:11':{'genetic_logits':[0.0,0.0],'subject_vm_logits':[0.0,0.0],'combined_logits':[0.0,0.0],'action_mask':[True,True],'probabilities':[.5,.5],'cumulative_probabilities':[.5,1.0],'random_key_uint64':7,'uniform_draw':.25,'sampled_action':0}}}
    other=copy.deepcopy(base); other['owners']['1:11']['subject_vm_logits']=[0.1,0.0]; other['owners']['1:11']['combined_logits']=[0.1,0.0]
    diff=m._earliest_policy_difference(other,base)
    assert diff=={'invalid_reason':None,'layer':'subject_vm_logits','owner_keys':['1:11']}


def _sidecar_branch(*, recomputed_matches=True):
    x=_identified(1,(2,3),2,True)
    learned_intent=x['branch_records'][0]['learned']['canonical_intents'][0]
    neutral_intent=x['branch_records'][0]['neutral']['canonical_intents'][0]
    def snap(intent,action,recomputed):
        return {'entity_id':1,'subject_id':11,'world_row':0,'genetic_logits':[0.0]*8,'subject_vm_logits':[0.0]*8,'combined_logits':[0.0]*8,'action_mask':[True]*8,'probabilities':[.125]*8,'cumulative_probabilities':[.125,.25,.375,.5,.625,.75,.875,1.0],'random_key_uint64':7,'uniform_draw':.1,'draw_index':0,'sampled_action':action,'recomputed_action':recomputed,'canonical_intent':intent}
    x['policy_sidecar']={'schema':'se-subject-vm-integrated-compact-policy-sidecar-v1','observer_valid':True,'invalid_reason':None,'earliest_policy_difference':{'record_index':0,'layer':'subject_vm_logits','owner_keys':['1:11'],'treated_owner_overlap':['1:11']},'B2_candidate_policy_snapshot':{'record_index':0,'raw_first_divergent_owner_keys':['1:11'],'learned':{'1:11':snap(learned_intent,1,1 if recomputed_matches else 2)},'neutral':{'1:11':snap(neutral_intent,2,2)}}}
    return x


def test_independent_sidecar_validator_accepts_exact_raw_alignment():
    spec=importlib.util.spec_from_file_location('assessor_v3',STUDY/'independent_assessment.py'); assert spec and spec.loader
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    assert m._validate_branch_sidecar(_sidecar_branch())==(True,None)


def test_independent_sidecar_validator_fails_recomputed_action_mismatch():
    spec=importlib.util.spec_from_file_location('assessor_v3_bad',STUDY/'independent_assessment.py'); assert spec and spec.loader
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    ok,reason=m._validate_branch_sidecar(_sidecar_branch(recomputed_matches=False))
    assert ok is False and reason=='INVALID_OBSERVER_RECOMPUTED_ACTION_MISMATCH'


def test_detached_formal_runbook_preserves_science_command_and_async_sentinels():
    text=(STUDY/'LOCAL_RUN_COMMANDS.md').read_text()
    assert 'setsid -f bash -lc' in text
    assert '/tmp/subjectevolution_v0399_integrated_selection_v6_controller.pid' in text and '/tmp/subjectevolution_v0399_integrated_selection_v6_controller.rc' in text
    assert '--max-workers 16' in text
    assert 'subject_vm_sampled_policy_selection_integrated_v6' in text
    assert 'do not attach a session observer' in text
    assert '32 final arms / 0 partial' in text




def test_v2_classifier_is_strict_structural_refinement_and_no_gain_selector():
    import contract as C
    p1=C.STATIC.candidate_supply(tuple(range(364101,364125)))
    p2=C.STATIC.candidate_supply(tuple(range(364125,364149)))
    assert (p1['v1_positive'],p1['v2_positive'])==(52,39)
    assert (p2['v1_positive'],p2['v2_positive'])==(59,37)
    assert C.STATIC_AFFORDANCE_SCHEMA=='static-sampled-policy-causal-learning-affordance-v2'
    target=C.build_target(project=PROJECT)
    assert target['structure_supply_contract']['classifier']==C.STATIC_AFFORDANCE_SCHEMA
    assert target['structure_supply_contract']['dynamic_gain_threshold'] is None
    assert target['structure_supply_contract']['world_or_fitness_outcome_used'] is False
    paths=[x['path'] for x in target['source_identity']]
    assert 'docs/迭代/v0.393_fresh360_compact_write_locus_policy_gain结果与transfer_path下一步.md' in paths

def test_probe_uses_active_v2_floor_for_initial_and_h0_replacement_integrity():
    text=(STUDY/'run_probe.py').read_text()
    assert 'static_affordance_v2_record' in text
    assert 'static_sampled_policy_causal_learning_affordance' in text
    assert 'static_affordance_record(storage' not in text

def test_repaired_clone_semantic_surface_is_current_v26_and_integrated_e6_off():
    import importlib.util as _iu
    from se.subject_vm.runtime import RUNTIME_SCHEMA
    assert RUNTIME_SCHEMA == "se-subject-vm-runtime-v26"
    checkpoint=(PROJECT/'src/se/runtime/checkpointing.py').read_text()
    runtime=(PROJECT/'src/se/subject_vm/runtime.py').read_text()
    assert '"subject_vm": self.subject_vm.snapshot_state()' in checkpoint
    for field in ("candidate_residual_pending","candidate_residual_last_staged","legacy_emission_carrier_pending","emission_credit_scheduling_accounting","emission_carrier_accounting"):
        assert field in runtime
    spec=_iu.spec_from_file_location('v6_probe_preflight',STUDY/'run_probe.py'); assert spec and spec.loader
    m=_iu.module_from_spec(spec); spec.loader.exec_module(m)
    cfg=m._subject_config()
    assert cfg.feedback_plasticity.emission_credit_binding_enabled is False
    assert cfg.feedback_plasticity.emission_carrier_consumption_enabled is False


def test_repaired_clone_exact_continuation_regression_slice_is_green_zero_sim():
    import subprocess
    tests=[
        'tests/test_subject_vm_action_candidate_r3.py::test_candidate_residual_clone_preserves_pending_and_last_staged_without_aliasing',
        'tests/test_subject_vm_action_candidate_r3.py::test_candidate_residual_checkpoint_restore_preserves_pending_until_one_shot_consumption',
        'tests/test_subject_vm_e5_consumption_gate.py::test_legacy_emission_carrier_clone_preserves_pending_and_cumulative_accounting',
        'tests/test_subject_vm_e5_consumption_gate.py::test_legacy_emission_carrier_checkpoint_restore_preserves_one_shot_support',
    ]
    result=subprocess.run([sys.executable,'-m','pytest','-q',*tests],cwd=PROJECT,text=True,capture_output=True,check=False)
    assert result.returncode==0, result.stdout+'\n'+result.stderr
    assert '4 passed' in result.stdout

def test_run_arm_global_symbol_closure_zero_sim():
    import builtins
    import dis
    import importlib.util as _iu
    spec=_iu.spec_from_file_location('v6_probe_global_closure',STUDY/'run_probe.py'); assert spec and spec.loader
    m=_iu.module_from_spec(spec); spec.loader.exec_module(m)
    loaded={ins.argval for ins in dis.get_instructions(m.run_arm) if ins.opname=='LOAD_GLOBAL'}
    missing=sorted(name for name in loaded if name not in vars(m) and not hasattr(builtins,name))
    assert missing==[]


def test_report_provenance_v2_schema_zero_sim():
    import importlib.util as _iu
    spec=_iu.spec_from_file_location('v6_probe_report_provenance',STUDY/'run_probe.py'); assert spec and spec.loader
    m=_iu.module_from_spec(spec); spec.loader.exec_module(m)
    assert m._report_provenance()=={'static_affordance_schema':'static-sampled-policy-causal-learning-affordance-v2'}
