from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a4_source_consequence_surface import Parameters, _source, verify_target

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'protocols/targets/catalytic_attribution_a4_source_consequence_specificity_v1.json'


def test_cat_a4_target_is_frozen_and_does_not_add_ingress() -> None:
    verified=verify_target(TARGET)
    assert verified['valid'], verified
    payload=json.loads(TARGET.read_text(encoding='utf-8'))
    assert payload['new_consequence_ingress_enabled'] is False
    assert payload['conditioning_event_identity_subject_input'] is False
    assert payload['legacy_partner_energy_relation_keyed'] is False
    assert payload['credit_magnitude_owner_enabled'] is False
    assert payload['modulation_authorized'] is False
    assert payload['live_write_authorized'] is False


def test_cat_a4_development_source_shows_specificity_gap(tmp_path: Path) -> None:
    result=_source(source_index=0,seed=4991,tick_offset=9_500_000,runtime_root=tmp_path,p=Parameters())
    assert result['source_qualified'] is True
    assert all(result['gates'].values())
    support=[r for r in result['records'] if r['failure_reason']==11]
    assert len(support) >= 6
    assert all(r['source_direct_information_surface_equal_excluding_partner_energy'] for r in support)
    assert all(r['source_state_and_feedback_surface_equal'] for r in support)
    assert any(r['unrelated_partner_energy_differs'] for r in result['records'])
    assert all(not r['unrelated_has_oi1_resolution'] for r in result['records'])


def test_cat_a4_formal_result_qualifies_specificity_gap_only() -> None:
    result=json.loads((ROOT/'studies/d1z_catalytic_attribution_a4_source_consequence_specificity_v1/final/catalytic_attribution_a4_source_consequence_specificity_result.json').read_text(encoding='utf-8'))
    assessment=json.loads((ROOT/'studies/d1z_catalytic_attribution_a4_source_consequence_specificity_v1/final/cat_a4_assessment.json').read_text(encoding='utf-8'))
    assert result['qualified'] is True and result['qualified_sources'] == 8
    assert all(v == 8 for v in result['gate_counts'].values())
    assert assessment['route_decision'] == 'ADVANCE-TO-LOW-SEMANTIC-INTERACTION-CONSEQUENCE-EVENT-SUBSTRATE'
    assert 'legacy partner_energy is a causal attribution signal' in assessment['claims_not_authorized']
