from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('review',HERE/'run_review.py')
M=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(M)

def test_zero_simulation_and_no_fresh_science():
    r=M.build_review(); assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_sources_executed']==r['result_root_writes']==0
    assert r['formal_reassessment_performed'] is False

def test_existing_v3_full_transaction_boundary_preserved():
    e=M.build_review()['existing_v3_estimand_contract']
    assert e['source_count']==32 and e['primary_interprets_full_joint_transaction'] is True
    assert e['primary_does_not_isolate_recombination'] is True and e['landmark_cohort_filters_by_hidden_contrast'] is False

def test_hidden_contrast_never_selects_treatment():
    r=M.build_review(); d=r['identifiability_distinctions']
    assert d['first_hidden_contrast_event']['status']=='REJECT_ORACLE_TREATMENT_SELECTION'
    assert d['observer_only_pre_treatment_contrast_effect_modifier']['qualification_owner'] is False
    assert r['decision']['hidden_contrast_treatment_selection_authorized'] is False

def test_structural_cut_preserves_joint_and_body_owners_by_design():
    c=M.build_review()['subject_vm_structural_neutralization_candidate']
    assert c['status'].endswith('REQUIRES_SEPARATE_MECHANICAL_PREFLIGHT')
    assert c['body_genotype_recombination']=='intact exact joint arm'
    assert c['genetic_parentage_and_ancestry'].startswith('intact exact joint arm')
    assert c['cut_surface'].startswith('SubjectVMStorage.structural_array_names only')
    assert c['hidden_genotype_or_structure_read_for_selection'] is False

def test_future_primary_keeps_all_predeclared_sources():
    e=M.build_review()['candidate_future_three_arm_estimands']
    assert 'exactly 0' in e['all_source_rule']
    assert e['primary_population_candidate'].startswith('mean source-level delta across all preregistered sources')
    assert e['numeric_budget_or_direction_gate_frozen_here'] is False

def test_next_is_mechanical_preflight_not_fresh_preregistration():
    d=M.build_review()['decision']
    assert d['next_component']==M.NEXT
    assert d['subjectvm_structural_neutralization_mechanical_preflight_admitted_next'] is True
    assert d['subjectvm_structural_neutralization_cut_scientifically_admitted'] is False
    assert d['fresh_preregistration_authorized'] is False
    assert d['new_scientific_execution_authorized'] is False
    assert d['selection_qualification'] is False and d['V7_authorized'] is False
