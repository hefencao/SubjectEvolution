from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY))

from contract import (
    EXPOSURE_WINDOW_STEPS, MAXIMUM_TOTAL_WORLD_STEPS, MINIMUM_EFFECTIVE_BIRTH_EXPOSURE_SOURCES,
    NATAL_ENERGY_PER_DISTANCE, NATAL_MAX_DISTANCE, POST_LANDMARK_FOLLOWUP_STEPS,
    REQUIRED_POSITIVE_ALL_SOURCE_COUNT, RESULT_ROOT, SEEDS, classify_primary, verify_target,
)

ROOT = Path(__file__).resolve().parents[2]


def test_fresh_panel_and_budget_are_fixed() -> None:
    assert SEEDS == tuple(range(418101, 418133))
    assert len(SEEDS) == 32
    assert EXPOSURE_WINDOW_STEPS == 1024
    assert POST_LANDMARK_FOLLOWUP_STEPS == 1024
    assert MAXIMUM_TOTAL_WORLD_STEPS == 32 * (1024 + 2 * (1 + 1024)) == 98368
    assert not RESULT_ROOT.exists()


def test_physical_calibration_and_direction_gate_are_frozen() -> None:
    assert NATAL_MAX_DISTANCE == 4.0
    assert NATAL_ENERGY_PER_DISTANCE == pytest.approx(0.01 / 0.35)
    assert MINIMUM_EFFECTIVE_BIRTH_EXPOSURE_SOURCES == 8
    assert REQUIRED_POSITIVE_ALL_SOURCE_COUNT == 24
    qualified = classify_primary([1.0] * 24 + [0.0] * 8, effective_exposure_source_count=32)
    assert qualified['development_grade_positive_local_structural_mixing_effect'] is True
    not_qualified = classify_primary([1.0] * 23 + [0.0] * 9, effective_exposure_source_count=32)
    assert not_qualified['development_grade_positive_local_structural_mixing_effect'] is False
    insufficient = classify_primary([1.0] * 32, effective_exposure_source_count=7)
    assert insufficient['direction_evaluated'] is False


def test_freshness_audit_and_preexec_gate_are_exact() -> None:
    fresh = json.loads((STUDY / 'fresh_seed_audit.json').read_text())
    assert fresh['status'] == 'PASS'
    assert fresh['selected_family'] == '418xxx'
    assert fresh['candidate_seeds'] == list(SEEDS)
    assert fresh['collisions'] == []
    assert fresh['candidate_outcome_data_read_for_selection'] is False
    assert fresh['future_result_root_absent_during_audit'] is True
    pre = json.loads((STUDY / 'preexec_integration.json').read_text())
    assert pre['status'] == 'PASS'
    assert pre['mechanical_seed'] == 17
    assert pre['mechanical_seed_is_panel_seed'] is False
    assert pre['fresh_scientific_panel_steps'] == 0
    assert pre['same_enabled_config_both_branches'] is True
    assert pre['T_equals_expected_replay_config'] is True
    assert pre['C_equals_expected_replay_config'] is True
    assert pre['wrong_horizon_rejected'] is True
    assert pre['model_semantic_drift_rejected'] is True
    assert pre['branch_prestate_semantic_exact'] is True
    assert pre['landmark_allocation_exact'] is True
    assert pre['landmark_genotype_full_exact'] is True
    assert pre['preexisting_entity_rows_exact'] is True
    assert pre['masked_newborn_rows_full_world_semantic_exact'] is True


def test_design_contract_separates_primary_and_secondary_layers() -> None:
    design = json.loads((STUDY / 'design_contract.json').read_text())
    assert design['primary']['name'] == 'D_mix'
    assert design['primary']['formula'] == 'T - C'
    assert design['primary']['all_predeclared_sources'] is True
    assert design['primary']['no_exposure_source_delta'] == 0.0
    assert design['primary']['structural_class_observer_only'] is True
    assert design['support_and_direction']['post_treatment_realized_dispersal_not_censor_or_gate'] is True
    assert design['validity']['no_hidden_structural_genotype_lineage_fitness_selector'] is True
    assert design['validity']['selection_qualification'] is False
    assert design['validity']['V7_authorized'] is False
    assert design['expression_support_secondary']
    assert design['spatial_mechanism_secondary']
    assert design['ecology_secondary']
    assert design['heredity_secondary']


def test_runner_and_assessor_keep_execution_assessment_separate() -> None:
    runner = (STUDY / 'run_panel.py').read_text()
    assessor = (STUDY / 'independent_assessment.py').read_text()
    assert "scientific_assessment_performed': False" in runner
    assert 'automatic_resume_rerun_overwrite' in runner
    assert 'no automatic rerun' in runner
    assert 'classify_primary' not in runner
    assert 'classify_primary' in assessor
    assert 'expected_replay_config' in runner
    assert 'same-enabled expected replay config drift' in runner
    assert 'branch_configs_equal_expected_replay_config' in assessor
    assert "assessment.json" in assessor
    assert "single-use" in assessor


def test_target_is_immutable_and_source_bound_after_freeze() -> None:
    target = STUDY / 'target.json'
    if not target.exists():
        pytest.skip('target freeze occurs only after apparatus prevalidation')
    info = verify_target(target)
    assert info['source_count'] == 32
    data = json.loads(target.read_text())
    assert data['primary_estimand']['name'] == 'D_mix'
    assert data['execution_contract']['maximum_total_world_steps'] == 98368
    assert data['preregistration_execution']['fresh_scientific_runs'] == 0
    assert data['preregistration_execution']['fresh_scientific_step_calls'] == 0
    assert data['selection_qualification'] is False
    assert data['V7_authorized'] is False
