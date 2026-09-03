from __future__ import annotations
import json
from pathlib import Path

REPORT = Path(__file__).with_name('review.json')


def _d(): return json.loads(REPORT.read_text())


def test_review_is_zero_science_and_414_consumed() -> None:
    d=_d(); e=d['execution_boundary']; f=d['frozen_failure_identity']
    assert e['simulation_runs']==0 and e['simulation_step_calls']==0 and e['formal_source_reruns']==0
    assert e['scientific_assessment_performed'] is False and e['D_mix_values_read'] is False
    assert f['414xxx_consumed_no_rerun'] is True and f['failure_seed']==414114


def test_expected_replay_exact_rule_is_only_admitted_comparator() -> None:
    d=_d(); c=d['candidate_comparison_review']
    assert c['exact_expected_replay_config']['admitted'] is True
    assert c['raw_branch_equals_original_source_config']['admitted'] is False
    assert c['unconditional_mask_run_ticks']['admitted'] is False
    assert c['restore_without_declared_until_tick']['admitted'] is False


def test_negative_controls_fail_closed() -> None:
    f=_d()['mechanical_facts']
    assert f['raw_replay_equals_source_config'] is False
    assert f['exact_expected_replay_match_passes_declared_horizon'] is True
    assert f['exact_expected_replay_match_rejects_wrong_horizon'] is True
    assert f['exact_expected_replay_match_rejects_model_semantic_drift'] is True
    assert f['unconditional_ticks_mask_would_accept_wrong_horizon'] is True


def test_science_contract_is_not_retuned() -> None:
    s=_d()['science_contract_unchanged']
    assert s['max_distance_world_units']==4.0
    assert s['energy_per_distance']==0.028571428571428574
    assert s['exposure_window_steps']==1024 and s['followup_steps']==1024
    assert s['required_positive_all_source_count']==24 and s['positive_median_required'] is True
    assert s['seed_family_reuse'] is False and s['Selection_authorized'] is False and s['V7_authorized'] is False
