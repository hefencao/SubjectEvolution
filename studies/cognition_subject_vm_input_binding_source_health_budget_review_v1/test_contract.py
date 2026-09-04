from __future__ import annotations
import importlib.util, sys
from pathlib import Path

PATH=Path(__file__).with_name('review.py')
spec=importlib.util.spec_from_file_location('source_health_budget_review', PATH)
assert spec and spec.loader
mod=importlib.util.module_from_spec(spec); sys.modules[spec.name]=mod; spec.loader.exec_module(mod)
R=mod.build_review()

def test_zero_simulation_and_no_fresh_identity():
    assert R['simulation_runs']==0 and R['simulation_step_calls']==0 and R['fresh_scientific_runs']==0
    assert R['fresh_identity_family_selected'] is False

def test_budget_is_exact_frozen_world_mass_not_inverse_positive():
    a=R['authorities']; d=R['decision']
    assert a['accepted_birth_opportunities_through_tick1000']==1676
    assert sum(a['source_balanced_opportunities'])==1676
    assert d['inverse_positive_budget_expansion_authorized'] is False

def test_schema_tree_external_current_mass_is_exact_one_in_30():
    g=R['schema_tree_geometry']
    assert abs(g['external_current_total_mass']-1/30)<1e-15
    assert all(abs(v-1/120)<1e-15 for v in g['external_current_leaf_probabilities'].values())

def test_generic_operation_supply_is_informative_primary():
    x=R['identifiability']['generic_input_operation_gate']
    assert x['primary_source_health_eligible'] is True
    assert 14.0 < x['expected_events_total'] < 15.0
    assert 11.0 < x['expected_source_support'] < 13.0

def test_task_adjacent_motifs_are_non_gating_and_prestate_exclusive():
    i=R['identifiability']
    assert i['prestate_paths_are_mutually_exclusive'] is True
    assert i['prestate_specific_ceilings_must_not_be_summed'] is True
    assert i['external_current_acquisition_absent_prestate_optimistic_ceiling']['expected_events_total'] < 0.4
    assert i['direct_external_current_matching_trace_absent_prestate_ceiling']['expected_events_total'] < 0.01
    assert R['decision']['rare_motif_primary_gate_authorized'] is False

def test_next_edge_is_prereg_only():
    d=R['decision']
    assert d['generic_operation_source_health_preregistration_authorized'] is True
    assert d['fresh_identity_family_selected'] is False
    assert d['next_p0'].startswith('PREREGISTER_')
    assert d['selection_qualification'] is False and d['V7_authorized'] is False
