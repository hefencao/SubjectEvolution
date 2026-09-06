from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1.contract import TARGET_PATH, verify_target
from studies.knowledge_first_newborn_energy_acquisition_cadence_preregistration_review_v1.review import (
    ACQUISITION_ESTIMANDS, RESERVE_SUPPORT, build_target,
)

HERE = Path(__file__).resolve().parent


def target() -> dict:
    return json.loads(TARGET_PATH.read_text())


def review() -> dict:
    return json.loads((HERE / 'review.json').read_text())


def test_review_facts_and_contracts_complete() -> None:
    result = review()
    assert result['source_fact_passed'] == result['source_fact_total'] == 14
    assert result['review_contract_passed'] == result['review_contract_total'] == 34
    assert result['fresh_scientific_runs'] == 0
    assert result['candidate_fresh_jobs_executed'] == 0
    assert result['shared_runtime_change'] is False


def test_target_rebuild_exact() -> None:
    assert build_target() == target()


def test_target_verifies_and_root_absent() -> None:
    verification = verify_target()
    assert verification['independent_source_count'] == 128
    assert verification['source_identity_count'] == target()['source_identity_count']
    assert verification['result_root_absent'] is True


def test_fixed128_source_contract() -> None:
    value = target()
    assert value['panels']['P1'] == list(range(66000101, 66000165))
    assert value['panels']['P2'] == list(range(66000201, 66000265))
    assert value['source_contract']['total_phase_horizon'] == 192
    assert value['source_contract']['source_selection_outcome_blind'] is True
    assert value['source_contract']['one_f1_arm_per_source'] is True
    assert value['source_contract']['same_source_same_run_join_required'] is True


def test_continuous_primary_and_support_only_classes() -> None:
    value = target()
    estimands = value['estimands']
    assert estimands['primary_authority'] == 'continuous_acquisition_to_reserve_localization'
    assert tuple(estimands['acquisition_continuous']) == ACQUISITION_ESTIMANDS
    assert tuple(estimands['reserve_support']) == RESERVE_SUPPORT
    assert estimands['raw_share_store_delta_exact_zero_target_invariant'] is True
    assert estimands['object_store_signed_delta_retained'] is True
    assert estimands['policy_ready_role'] == 'support_stratum_only'
    assert estimands['policy_ready_minimum_support_floor'] is None
    assert estimands['zero_policy_ready_valid'] is True


def test_dual_authority_and_single_use_boundaries() -> None:
    value = target()
    apparatus = value['runner_apparatus']
    execution = value['execution_contract']
    assert apparatus['one_f1_arm_per_source'] is True
    assert apparatus['reserve_projection_exact_v0701'] is True
    assert apparatus['acquisition_projection_exact_v0712'] is True
    assert apparatus['same_tick_phase_join_exact_development'] is True
    assert execution['single_cli_invocation'] is True
    assert execution['max_workers'] == 16
    assert execution['max_workers_scientific_identity'] is False
    assert execution['automatic_resume_rerun_overwrite'] is False
    assert execution['no_seed_replacement'] is True
    assert execution['no_horizon_extension'] is True
    assert execution['no_adaptive_sample_extension'] is True
    assert execution['planned_world_count'] == 128
    assert execution['planned_phase_step_calls'] == 24576
    assert execution['fresh_execution_before_prereg_commit'] is False


def test_assessment_boundary_has_no_causal_promotion() -> None:
    value = target()['assessment_boundary']
    assert value['raw_execution_scientific_assessment'] is False
    assert value['separate_raw_closeout_required'] is True
    assert value['separate_assessor_required'] is True
    assert value['class_stratified_association_descriptive_only'] is True
    assert value['acquisition_reserve_association_not_causal_intervention'] is True
    assert value['energy_environment_packet_readback_reproduction_central_intervention_authorized'] is False
    assert value['knowledge_utility_qualification'] is False
    assert value['selection_qualification'] is False
    assert value['V7_authorized'] is False
