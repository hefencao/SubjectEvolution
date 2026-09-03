from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load():
    spec = importlib.util.spec_from_file_location('structural_null_audit', HERE / 'audit.py')
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_zero_step_audit_contract_and_complete_exposed_panel():
    a = _load()
    report = a.audit()
    assert report['execution_boundary']['simulation_runs'] == 0
    assert report['execution_boundary']['simulation_step_calls'] == 0
    assert report['execution_boundary']['source_reruns'] == 0
    assert report['summary']['exposed_source_count'] == 26
    assert len(report['sources']) == 26
    assert report['surface']['structural_array_count'] == 38
    assert report['surface']['structural_elements_per_entity'] == 608
    assert report['surface']['treatment_start_cells_rebuilt_from_checkpoint_current_xy_with_spatialindex_formula'] is True
    assert report['surface']['last_cells_cache_used_for_treatment_start_geometry'] is False


def test_null_attribution_separates_global_diversity_from_local_access():
    a = _load()
    report = a.audit()
    s = report['summary']
    assert s['sources_with_more_than_one_global_structural_class'] == 26
    assert 17 <= s['global_structural_class_count_min'] <= s['global_structural_class_count_max'] <= 24
    assert s['sources_with_acting_parent_structural_contrast'] == 1
    assert s['sources_with_acting_parent_structural_homogeneity'] == 25
    assert s['sources_with_any_acting_parent_different_class_alive_physical_neighbor'] == 0
    assert s['acting_parents_with_different_class_alive_physical_neighbor'] == 0
    assert report['interpretation']['global_structural_diversity_absent'] is False
    assert report['interpretation']['treatment_start_local_structural_access_starved'] is True


def test_multi_event_pair_and_later_cut_byte_effectiveness_remain_unrecoverable():
    a = _load()
    report = a.audit()
    source = next(x for x in report['sources'] if x['seed'] == 413119)
    assert source['acting_parent_count'] == 4
    assert source['acting_parent_structural_class_count'] == 2
    assert source['actual_joint_pair_mapping_recoverable_without_replay'] is False
    assert report['recoverability_boundary']['multi_event_source_413119_actual_pair_mapping_recoverable_without_replay'] is False
    assert report['recoverability_boundary']['later_followup_cut_byte_effectiveness_recoverable_from_frozen_artifacts'] is False
    assert report['recoverability_boundary']['formal_rerun_or_replay_authorized'] is False


def test_body_variation_exists_more_often_than_structural_cohort_contrast():
    a = _load()
    report = a.audit()
    s = report['summary']
    assert s['body_simple_two_parent_pair_count'] == 25
    assert s['body_simple_two_parent_pairs_with_nonzero_difference'] == 23
    assert s['body_simple_two_parent_pair_differing_loci_min'] == 0
    assert s['body_simple_two_parent_pair_differing_loci_max'] == 7


def test_audit_source_has_no_simulation_execution_surface():
    text = (HERE / 'audit.py').read_text()
    assert 'from se.runtime.sim import Simulation' not in text
    assert 'Simulation(' not in text
    assert '.step(' not in text
    assert 'read_checkpoint_bundle' in text
