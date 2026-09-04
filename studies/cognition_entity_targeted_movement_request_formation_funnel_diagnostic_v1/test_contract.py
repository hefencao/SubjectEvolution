from __future__ import annotations
import json
from pathlib import Path
import pytest
from contract import ALL_STAGE_ORDER, EXPOSURE_WINDOW_STEPS, LOG_ROOT, MAXIMUM_TOTAL_WORLD_STEPS, RESULT_ROOT, SEEDS, source_paths, verify_target
from recorder import ACCOUNTING_FIELDS, STAGES

STUDY = Path(__file__).resolve().parent


def test_fresh_family_and_fixed_budget_contract() -> None:
    assert SEEDS == tuple(range(421101, 421133))
    assert len(SEEDS) == 32 and EXPOSURE_WINDOW_STEPS == 1024 and MAXIMUM_TOTAL_WORLD_STEPS == 32768
    audit = json.loads((STUDY / 'fresh_seed_audit.json').read_text())
    assert audit['status'] == 'PASS' and audit['selected_family'] == '421xxx'
    assert audit['git_independent_selected_family_hits'] == audit['external_bounded_selected_family_hits'] == 0
    assert audit['simulation_step_calls_during_audit'] == 0


def test_upstream_stage_and_accounting_contract() -> None:
    assert tuple(STAGES) == ALL_STAGE_ORDER[1:]
    assert tuple(ACCOUNTING_FIELDS) == (
        'rows_seen','emitted_candidates','silent_rows','ambiguous_action_rows','ambiguous_argument_rows',
        'objective_item_continuation_rows','objective_item_continuation_drops','objective_item_target_conflicts',
    )
    design = json.loads((STUDY / 'design_contract.json').read_text())
    assert design['stage_order'] == list(ALL_STAGE_ORDER)
    assert design['candidate_route_fail_closed_accounting_reported'] is True
    assert design['mechanical_5380001_not_scientific_evidence'] is True


def test_formal_roots_are_distinct_and_prereg_clean_when_absent() -> None:
    assert RESULT_ROOT != LOG_ROOT
    target = STUDY / 'target.json'
    if not target.exists():
        assert not RESULT_ROOT.exists() and not LOG_ROOT.exists()


def test_target_verifies_once_frozen() -> None:
    target = STUDY / 'target.json'
    if not target.exists(): pytest.skip('target not frozen yet')
    info = verify_target(target)
    assert info['target_sha256'] and info['target_file_sha256'] and info['source_identity_count'] == len(source_paths())


def test_source_paths_cover_preflight_and_prereg() -> None:
    paths = set(source_paths())
    assert 'studies/cognition_entity_targeted_movement_request_formation_funnel_recorder_preflight_v1/preflight.json' in paths
    assert 'docs/迭代/v0.539_current-observed_entity_targeted_move_social_request_formation_funnel_diagnostic预注册.md' in paths
    assert 'studies/cognition_entity_targeted_movement_request_formation_funnel_diagnostic_v1/run_panel.py' in paths
