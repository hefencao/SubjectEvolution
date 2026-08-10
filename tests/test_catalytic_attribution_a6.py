from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a6_reception_lifecycle import (
    DEVELOPMENT_TICK_OFFSETS,
    Parameters,
    _source,
    verify_target,
)

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'protocols/targets/catalytic_attribution_a6_reception_lifecycle_v1.json'


def test_cat_a6_target_is_frozen_and_credit_neutral() -> None:
    verified=verify_target(TARGET)
    assert verified['valid'], verified
    payload=json.loads(TARGET.read_text(encoding='utf-8'))
    assert payload['reception_tick_rule'] == 'interaction_tick + 1'
    assert payload['subject_visible_carrier_width'] == 2
    assert payload['relation_id_subject_visible'] is False
    assert payload['event_id_subject_visible'] is False
    assert payload['subject_graph_consumer'] is False
    assert payload['policy_consumer'] is False
    assert payload['credit_or_modulation_consumer'] is False
    assert payload['birth_inherits_pending_events'] is False
    assert payload['death_clears_pending_events'] is True
    assert payload['development_tick_offsets_excluded'] == list(DEVELOPMENT_TICK_OFFSETS)


def test_cat_a6_development_source_qualifies_bounded_lifecycle(tmp_path: Path) -> None:
    result=_source(
        source_index=0,
        seed=6991,
        tick_offset=DEVELOPMENT_TICK_OFFSETS[0],
        runtime_root=tmp_path,
        p=Parameters(),
    )
    assert result['source_qualified'] is True
    assert all(result['gates'].values())
    assert result['death_cut']['pending_after_death'] == 0
    assert result['checkpoint_cut']['delivery_payloads_equal'] is True
    assert result['bound_cut']['capacity_evictions'] == 1
    assert result['neutrality_cut']['world_behavior_exact'] is True


def test_cat_a6_formal_result_qualifies_reception_only() -> None:
    result_path=ROOT/'studies/d1z_catalytic_attribution_a6_reception_lifecycle_v1/final/catalytic_attribution_a6_reception_lifecycle_result.json'
    assessment_path=ROOT/'studies/d1z_catalytic_attribution_a6_reception_lifecycle_v1/final/cat_a6_assessment.json'
    if not result_path.exists() or not assessment_path.exists():
        return
    result=json.loads(result_path.read_text(encoding='utf-8'))
    assessment=json.loads(assessment_path.read_text(encoding='utf-8'))
    assert result['qualified'] is True and result['qualified_sources'] == 8
    assert all(v == 8 for v in result['gate_counts'].values())
    assert assessment['route_decision'] == 'ADVANCE-TO-ATTRIBUTION-OWNED-RECEPTION-CANDIDATE-BINDING'
    assert assessment['credit_magnitude_or_sign_qualified'] is False
    assert assessment['subject_graph_ingress_qualified'] is False
    assert assessment['modulation_or_live_write_authorized'] is False
