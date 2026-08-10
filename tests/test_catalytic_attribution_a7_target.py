from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a7_reception_binding import (
    DEVELOPMENT_SEEDS,
    DEVELOPMENT_TICK_OFFSETS,
    verify_target,
)

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'protocols/targets/catalytic_attribution_a7_reception_binding_v1.json'


def test_cat_a7_target_is_frozen_before_formal_and_credit_neutral() -> None:
    verified=verify_target(TARGET)
    assert verified['valid'], verified
    payload=json.loads(TARGET.read_text(encoding='utf-8'))
    assert payload['development_seeds_excluded'] == list(DEVELOPMENT_SEEDS)
    assert payload['development_tick_offsets_excluded'] == list(DEVELOPMENT_TICK_OFFSETS)
    assert payload['ordinary_runtime_same_tick_order'] == 'OI1-settlement-before-OA1-effect'
    assert payload['binding_time_rule'] == 'effect_tick < interaction_tick <= superseded_tick_if_any'
    assert payload['conditioning_event_identity_selector_input'] is False
    assert payload['requester_damage_selector_input'] is False
    assert payload['failure_reason_selector_input'] is False
    assert payload['subject_graph_consumer'] is False
    assert payload['credit_magnitude_or_sign_qualified'] is False
    assert payload['modulation_or_live_write_authorized'] is False


def test_cat_a7_formal_result_qualifies_binding_only() -> None:
    result_path=ROOT/'studies/d1z_catalytic_attribution_a7_reception_binding_v1/final/catalytic_attribution_a7_reception_binding_result.json'
    assessment_path=ROOT/'studies/d1z_catalytic_attribution_a7_reception_binding_v1/final/cat_a7_assessment.json'
    if not result_path.exists() or not assessment_path.exists():
        return
    result=json.loads(result_path.read_text(encoding='utf-8'))
    assessment=json.loads(assessment_path.read_text(encoding='utf-8'))
    assert result['qualified'] is True and result['qualified_sources'] == 8
    assert all(value == 8 for value in result['gate_counts'].values())
    assert result['event_fingerprints_unique'] is True
    assert assessment['historical_effect_binding_qualified'] is True
    assert assessment['credit_content_qualified'] is False
    assert assessment['credit_magnitude_or_sign_qualified'] is False
    assert assessment['subject_graph_ingress_qualified'] is False
    assert assessment['modulation_or_live_write_authorized'] is False
