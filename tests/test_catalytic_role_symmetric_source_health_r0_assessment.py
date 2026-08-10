from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / 'studies/d1z_catalytic_role_symmetric_source_health_r0_v1/final'
RESULT = FINAL / 'catalytic_role_symmetric_source_health_r0_result.json'
ASSESSMENT = FINAL / 'cat_r0_assessment.json'


def test_cat_r0_formal_result_and_assessment_are_frozen_consistently() -> None:
    result = json.loads(RESULT.read_text(encoding='utf-8'))
    assessment = json.loads(ASSESSMENT.read_text(encoding='utf-8'))
    assert result['qualified'] is True
    assert result['qualified_sources'] == 8
    assert result['required_sources'] == 7
    assert set(result['gate_counts'].values()) == {8}
    assert result['role_schedule_fingerprints_unique'] is True
    assert assessment['status'] == result['status'] == 'QUALIFIED-ROLE-SYMMETRIC-SOURCE-HEALTH'
    assert assessment['target_sha256'] == result['target_sha256']
    assert assessment['raw_result_sha256'] == hashlib.sha256(RESULT.read_bytes()).hexdigest()
    assert assessment['gate_counts'] == result['gate_counts']


def test_cat_r0_assessment_keeps_claim_boundary_narrow() -> None:
    assessment = json.loads(ASSESSMENT.read_text(encoding='utf-8'))
    summary = assessment['formal_summary']
    assert summary['final_alive_range'][0] >= 32
    assert summary['births_range'][0] >= 1
    assert summary['founder_both_role_count_range'] == [64, 64]
    assert summary['ordinary_transfer_attempts_range'][0] >= 128
    assert summary['ordinary_custody_attempts_range'][0] >= 128
    assert summary['interaction_contested_losses_range'][0] >= 1
    denied = set(assessment['claims_not_authorized'])
    assert 'feedback-dependent behavior is qualified' in denied
    assert 'chronic feedback selection is authorized' in denied
