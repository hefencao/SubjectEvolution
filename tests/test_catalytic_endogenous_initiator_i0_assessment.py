from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / 'studies/d1z_catalytic_endogenous_initiator_i0_v1/final'


def test_cat_i0_formal_result_and_assessment_are_frozen_and_qualified() -> None:
    result_path = FINAL / 'catalytic_endogenous_initiator_i0_result.json'
    result = json.loads(result_path.read_text())
    assessment = json.loads((FINAL / 'cat_i0_assessment.json').read_text())
    assert hashlib.sha256(result_path.read_bytes()).hexdigest() == assessment['result_sha256']
    assert result['qualified'] is True
    assert result['qualified_sources'] == 8
    assert all(value == 8 for value in result['gate_counts'].values())
    assert assessment['status'] == 'QUALIFIED-ENDOGENOUS-REQUESTER-OWNER'
    assert assessment['parallel_execution_audit']['scientific_payload_equal_after_removing_execution_metadata'] is True
    assert 'ordinary role-symmetric ecology is healthy' in assessment['claims_not_authorized']
