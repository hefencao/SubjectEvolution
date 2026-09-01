from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('v0443_contract_test_owner',HERE/'contract.py'); assert SPEC and SPEC.loader
C=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(C)

def test_frozen_budget_panels_and_identity_mapping():
    assert C.PANEL_SEEDS['P1']==tuple(range(174101,174133)) and C.PANEL_SEEDS['P2']==tuple(range(174133,174165))
    assert C.FOUNDER_ROWS==24 and C.FOUNDER_COUNT==1536 and C.TRAJECTORIES_PER_FOUNDER==4 and C.TRAJECTORY_COUNT==6144
    assert C.REPLACEMENT_GENERATIONS==3 and C.FIXED_BIRTHS==18432
    assert C.descendant_identity(174101,0,0,1)==(174200001,174300001,0)
    assert C.descendant_identity(174164,23,3,3)==(174218432,174318432,18431)

def test_ecological_profile_is_exact_existing_001_full_support_profile():
    cfg=C.ecological_subject_vm_config(); assert cfg==C.BASE.profile_subject_vm_config('ecological-full-support')
    assert cfg.topology_evolution.mutation_probability==cfg.feedback_ingress.evolution.mutation_probability==cfg.feedback_plasticity.evolution.mutation_probability==0.01
    assert cfg.topology_evolution.node_expression_probability==0.65 and cfg.feedback_ingress.evolution.port_mutation_probability==0.65
    assert (cfg.feedback_plasticity.evolution.node_eligibility_probability,cfg.feedback_plasticity.evolution.edge_eligibility_probability,cfg.feedback_plasticity.evolution.disable_probability)==(0.5,0.5,0.05)

def test_historical_three_generation_mechanics_are_deterministic_without_174_identity_use():
    rt=C.V2.candidate_runtime(146124); src=rt.storage; assert src is not None
    ids=[(169200001,169300001),(169200002,169300002),(169200003,169300003)]
    a=C.evolve_with_identity_sequence(src,source_row=0,identities=ids); b=C.evolve_with_identity_sequence(src,source_row=0,identities=ids)
    assert a['all_generations_executed'] is b['all_generations_executed'] is True
    assert [x['structural_sha256'] for x in a['generations']]==[x['structural_sha256'] for x in b['generations']]
    assert len(a['generations'])==3

def test_target_build_is_fresh_supply_free_and_single_use_result_is_compatible():
    original=C.V2.candidate_runtime
    try:
        C.V2.candidate_runtime=lambda *a,**k: (_ for _ in ()).throw(AssertionError('target build read fresh 174xxx structure supply'))
        target=C.build_target()
    finally:C.V2.candidate_runtime=original
    assert target['fresh_founder_count']==1536 and target['trajectory_count']==6144 and target['total_fixed_births']==18432
    assert target['budget_authority']['selected_from_v0441_positive_rate'] is target['budget_authority']['selected_from_fresh_ecological_outcome'] is False
    assert target['lineage_contract']['all_trajectories_execute_all_generations'] is True
    assert target['lineage_contract']['fitness_or_selection_parent_choice'] is False
    assert target['execution_contract']['fresh_supply_runs_before_clean_prereg_commit']==0
    assert target['selection_qualification'] is target['V7_authorized'] is False
    if C.RESULT_ROOT.exists():
        result=C.RESULT_ROOT/'result.json'; assert result.is_file()
