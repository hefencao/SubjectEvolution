from __future__ import annotations

import ast
import json
from pathlib import Path

import audit


def test_audit_is_zero_simulation_and_observer_only() -> None:
    tree = ast.parse(Path(audit.__file__).read_text())
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert 'Simulation' not in names
    report = audit.audit()
    assert report['execution_boundary']['simulation_step_calls'] == 0
    assert report['execution_boundary']['formal_source_reruns'] == 0
    assert report['execution_boundary']['hidden_structural_class_observer_only'] is True


def test_local_homophily_and_access_starvation_are_directly_supported() -> None:
    report = audit.audit()
    s = report['summary']
    assert s['exposed_source_count'] == 26
    assert s['global_structural_class_count'] == {'min': 17, 'max': 24}
    assert s['acting_parent_count'] == 54
    assert s['acting_parents_with_different_class_within_pairing_radius'] == 0
    assert s['local_same_class_fraction']['median'] > 0.9
    assert s['random_label_same_class_expectation']['median'] < 0.06
    assert s['local_homophily_ratio_observed_over_random_label']['median'] > 15.0


def test_descendant_clustering_is_not_founder_initializer_clustering() -> None:
    s = audit.audit()['summary']
    assert s['founder_founder_local_edge_count'] == 15
    assert s['founder_founder_same_class_fraction'] == 0.0
    assert s['descendant_descendant_local_edge_count'] == 529
    assert s['descendant_descendant_same_class_fraction'] > 0.96
    assert s['founder_descendant_same_class_fraction'] > 0.93


def test_parent_child_and_reproduction_timescales_overlap_before_dispersion() -> None:
    s = audit.audit()['summary']
    assert s['alive_direct_parent_child_pair_count'] == 961
    assert s['alive_direct_parent_child_structural_identity_count'] == 961
    assert s['alive_direct_parent_child_cell_distance']['median'] == 1.0
    bins = {(x['age_min'], x['age_max']): x for x in s['parent_child_separation_by_age']}
    assert bins[(26, 50)]['within_one_cell_fraction'] == 1.0
    assert bins[(101, 200)]['within_one_cell_fraction'] > 0.6
    assert bins[(501, 2000)]['within_one_cell_fraction'] < 0.2
    assert s['current_reproduction_eligible_descendant_age']['min'] <= 25
    assert s['acting_parents_age_le_200'] >= 30


def test_movement_exists_but_no_parameter_or_selector_rescue_is_admitted() -> None:
    r = audit.audit()
    s = r['summary']
    assert s['movement_action_fraction']['median'] > 0.38
    assert s['movement_actions_are_world_committed_when_selected_under_ordinary_resolver'] is True
    i = r['interpretation']
    assert i['ordinary_movement_owner_absent_supported'] is False
    for key in (
        'fixed_birth_jitter_increase_admitted', 'movement_speed_parameter_rescue_admitted',
        'pairing_radius_or_density_rescue_admitted', 'mutation_increase_admitted',
        'hidden_genotype_or_lineage_mate_selection_admitted', 'active_mate_search_admitted',
    ):
        assert i[key] is False
    assert r['next_component'] == 'REVIEW_ROLE_NEUTRAL_STRUCTURAL_MIXING_OWNER_ADMISSION_SOURCE_FIRST'
    assert r['selection_qualification'] is False and r['V7_authorized'] is False


def test_report_bytes_match_recomputed_report() -> None:
    path = Path(audit.__file__).with_name('report.json')
    expected = audit.audit()
    assert json.loads(path.read_text()) == expected
