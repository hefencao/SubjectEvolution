from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
import pytest

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import (
    EXPOSURE_WINDOW_STEPS, LOG_ROOT, MAXIMUM_TOTAL_WORLD_STEPS,
    MINIMUM_EFFECTIVE_STEERING_EXPOSURE_SOURCES, OBSERVER_CHECKPOINTS,
    POST_LANDMARK_FOLLOWUP_STEPS, PRIMARY_CONTACT_FOLLOWUP_STEPS, PRIMARY_ENDPOINT,
    REQUIRED_POSITIVE_ALL_SOURCE_COUNT, RESULT_ROOT, SEEDS, classify_primary,
    file_sha256, verify_target,
)


def test_frozen_science_constants_and_fresh_family():
    assert SEEDS == tuple(range(419101, 419133))
    assert EXPOSURE_WINDOW_STEPS == POST_LANDMARK_FOLLOWUP_STEPS == 1024
    assert PRIMARY_CONTACT_FOLLOWUP_STEPS == 256
    assert OBSERVER_CHECKPOINTS == (64,128,256,512,1024)
    assert MINIMUM_EFFECTIVE_STEERING_EXPOSURE_SOURCES == 8
    assert REQUIRED_POSITIVE_ALL_SOURCE_COUNT == 24
    assert MAXIMUM_TOTAL_WORLD_STEPS == 98_368
    assert PRIMARY_ENDPOINT == 'landmark_target_pair_one_cell_contact_fraction_followup_1_256'


def test_fresh_audit_and_future_roots_remain_prereg_clean():
    audit = json.loads((STUDY/'fresh_seed_audit.json').read_text())
    assert audit['selected_family'] == '419xxx' and audit['candidate_seeds'] == list(SEEDS)
    assert audit['git_independent_selected_family_hits'] == audit['external_bounded_selected_family_hits'] == 0
    assert audit['candidate_outcome_data_read_for_selection'] is False
    assert audit['simulation_step_calls_during_audit'] == 0
    assert not RESULT_ROOT.exists() and not LOG_ROOT.exists()


def test_primary_gate_is_all_source_and_secondary_cannot_rescue():
    positive = [0.1]*24 + [0.0]*8
    got = classify_primary(positive, effective_exposure_source_count=8)
    assert got['direction_evaluated'] is True and got['development_grade_positive_contact_persistence_effect'] is True
    insufficient = classify_primary([0.1]*32, effective_exposure_source_count=7)
    assert insufficient['direction_evaluated'] is False and insufficient['development_grade_positive_contact_persistence_effect'] is False
    failed = classify_primary([0.1]*23 + [0.0]*9, effective_exposure_source_count=32)
    assert failed['development_grade_positive_contact_persistence_effect'] is False
    design = json.loads((STUDY/'design_contract.json').read_text())
    assert design['secondary_cannot_rescue_primary'] is True
    assert design['anchor_reads_structural_genotype_lineage_fitness_mate_correctness'] is False


def test_full_runner_preexec_is_frozen_and_no_panel_seed_is_used():
    report = json.loads((STUDY/'preexec_integration.json').read_text())
    assert report['status'] == 'PASS'
    assert report['mechanical_seed'] not in SEEDS
    assert report['fresh_scientific_panel_steps'] == 0 and report['future_panel_seed_read'] is False
    assert report['source_T_C_anchor_audit_exact'] is True
    assert report['control_exact_common_scout_replay'] is True
    assert report['wrong_horizon_rejected'] is True and report['model_semantic_drift_rejected'] is True
    assert report['treatment_direction'] == [1.0,0.0] and report['control_direction'] == [0.0,1.0]


def test_runner_and_assessor_have_fail_closed_single_use_contracts():
    runner = (STUDY/'run_panel.py').read_text()
    assessor = (STUDY/'independent_assessment.py').read_text()
    assert 'no automatic rerun' in runner and 'expected replay config drift' in runner
    assert 'landmark natural candidate/action/target/current-detection audit drift' in runner and 'all_source_zero_rule_applied' in runner
    assert 'independent assessment is single-use' in assessor
    assert 'secondary_can_rescue_primary' in assessor
    assert 'Selection/V7 remain unqualified' in assessor


def test_target_is_immutable_and_source_bound_after_freeze():
    target = STUDY/'target.json'
    if not target.exists(): pytest.skip('target freeze occurs after prefreeze apparatus validation')
    info = verify_target(target)
    assert info['source_identity_count'] >= 30
    before = file_sha256(target)
    proc = subprocess.run([sys.executable, str(STUDY/'contract.py'), 'write-target', '--target', str(target)], cwd=PROJECT, capture_output=True, text=True)
    assert proc.returncode != 0 and file_sha256(target) == before
