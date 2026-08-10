from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a3_relation_association import Parameters, _source, verify_target

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'protocols/targets/catalytic_attribution_a3_relation_association_v1.json'


def test_cat_a3_target_is_frozen_and_nonoracle() -> None:
    verified=verify_target(TARGET)
    assert verified['valid'], verified
    payload=json.loads(TARGET.read_text(encoding='utf-8'))
    assert payload['association_selector_inputs'] == [
        'ordinary-oi1-target-object-relation',
        'current-physical-carrier-subject',
        'bounded-effect-candidate-owner',
    ]
    assert payload['conditioning_event_identity_selector_input'] is False
    assert payload['delayed_consequence_value_selector_input'] is False
    assert payload['objective_provenance_evaluator_only'] is True
    assert payload['live_write_authorized'] is False
    assert payload['credit_assignment_owner_claim_authorized'] is False


def test_cat_a3_development_source_passes_relation_causal_cuts(tmp_path: Path) -> None:
    result=_source(source_index=0,seed=3991,tick_offset=9_300_000,runtime_root=tmp_path,p=Parameters())
    assert result['source_qualified'] is True
    assert all(result['gates'].values())
    competing=[r for r in result['records'] if r['arm']=='competing-live-effects']
    assert competing
    assert all(r['source_a_event_id'] != r['source_b_event_id'] for r in competing)
    assert all(r['live_candidates_before_competing_consequence'] == 2 for r in competing)


def test_cat_a3_formal_result_qualifies_association_only() -> None:
    result=json.loads((ROOT/'studies/d1z_catalytic_attribution_a3_relation_association_v1/final/catalytic_attribution_a3_relation_association_result.json').read_text(encoding='utf-8'))
    assessment=json.loads((ROOT/'studies/d1z_catalytic_attribution_a3_relation_association_v1/final/cat_a3_assessment.json').read_text(encoding='utf-8'))
    assert result['qualified'] is True and result['qualified_sources'] == 8
    assert all(v == 8 for v in result['gate_counts'].values())
    assert assessment['route_decision'] == 'ADVANCE-TO-SUBJECT-AVAILABLE-CONSEQUENCE-FACT-AUDIT'
    assert 'credit magnitude or sign is qualified' in assessment['claims_not_authorized']
