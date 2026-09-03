from __future__ import annotations
import json
from pathlib import Path
REPORT=Path(__file__).with_name('report.json')
def d(): return json.loads(REPORT.read_text())

def test_no_fresh_or_414_reuse() -> None:
    x=d(); assert x['frozen_authority']['414xxx_rerun_resume_replacement'] is False
    e=x['execution_boundary']; assert e['fresh_scientific_runs']==0 and e['fresh_scientific_panel_steps']==0 and e['D_mix_computed'] is False and e['future_seed_family_selected'] is False

def test_expected_replay_config_real_restore_exact() -> None:
    r=d()['replay_config_contract']; assert r['T_equals_C'] and r['T_equals_expected_replay_config'] and r['C_equals_expected_replay_config']; assert r['T_raw_equals_checkpoint_source_config'] is False

def test_negative_controls_fail_closed() -> None:
    r=d()['replay_config_contract']; assert r['wrong_horizon_replay_rejected_by_expected_config'] is True; assert r['model_semantic_drift_rejected_by_expected_config'] is True; assert r['wrong_horizon_actual_ticks'] == r['expected_replay_ticks'] + 1

def test_landmark_boundary_revalidated() -> None:
    r=d()['full_runner_landmark_contract'];
    for k in ('branch_prestate_semantic_exact','control_exact_common_scout_replay','landmark_allocation_exact','newborn_slots_exact','newborn_genotype_exact','parentage_exact','preexisting_entity_rows_exact','two_parent_observer_exact','cross_structural_two_parent_observer_exact','masked_newborn_rows_full_world_semantic_exact'):
        assert r[k] is True
    assert r['control_cut_calls'] > 0 and r['control_cut_rows'] > 0

def test_science_contract_unchanged() -> None:
    s=d()['science_contract_unchanged']; assert s['max_distance_world_units']==4.0; assert s['energy_per_distance']==0.01/0.35; assert s['exposure_window_steps']==1024 and s['followup_steps']==1024; assert s['scientific_parameter_changes'] is False
