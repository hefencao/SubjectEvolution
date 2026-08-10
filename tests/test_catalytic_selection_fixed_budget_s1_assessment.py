import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / 'studies/d1z_catalytic_selection_fixed_budget_s1_v1/final/catalytic_selection_fixed_budget_s1_result.json'
ASSESSMENT = ROOT / 'studies/d1z_catalytic_selection_fixed_budget_s1_v1/final/cat_s1_assessment.json'


def test_cat_s1_formal_result_is_frozen_qualified_and_matches_assessment() -> None:
    result = json.loads(RESULT.read_text(encoding='utf-8'))
    assessment = json.loads(ASSESSMENT.read_text(encoding='utf-8'))
    digest = hashlib.sha256(RESULT.read_bytes()).hexdigest()
    assert result['status'] == 'QUALIFIED-CONTROLLED-CATALYTIC-LIFECYCLE-GRADIENT'
    assert result['qualified'] is True
    assert result['qualified_sources'] == 8
    assert result['required_sources'] == 7
    assert set(result['gate_counts'].values()) == {8}
    assert all(result['contest_draw_fingerprints_unique_by_policy'].values())
    assert assessment['raw_result_sha256'] == digest
    assert assessment['qualified'] is True
    assert assessment['qualified_sources'] == 8


def test_cat_s1_formal_result_preserves_fixed_budget_and_pressure_control() -> None:
    result = json.loads(RESULT.read_text(encoding='utf-8'))
    for source in result['sources']:
        for arm in source['arms'].values():
            assert arm['selection_snapshot']['opportunity_events'] == 32 * 120
        exposed = source['arms']['always-exposed']['persistence_snapshot']
        assert exposed['pressure_alive'] == 32
        assert exposed['focal_alive'] <= 24
        assert exposed['births'] <= exposed['focal_deaths']
