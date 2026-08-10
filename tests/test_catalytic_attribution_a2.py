from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a2_effect_eligibility import Parameters, _source, verify_target

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'protocols/targets/catalytic_attribution_a2_effect_eligibility_v1.json'


def test_cat_a2_target_is_frozen_and_claim_bounded() -> None:
    verified=verify_target(TARGET)
    assert verified['valid'], verified
    payload=json.loads(TARGET.read_text(encoding='utf-8'))
    assert payload['delayed_consequence_or_objective_provenance_owner_input'] is False
    assert payload['subject_graph_input'] is False
    assert payload['modulation_authorized'] is False
    assert payload['live_write_authorized'] is False
    assert payload['credit_assignment_owner_claim_authorized'] is False


def test_cat_a2_development_source_passes_noop_staging_expiry_and_competing_cuts(tmp_path: Path) -> None:
    result=_source(source_index=0,seed=2991,tick_offset=9_100_000,runtime_root=tmp_path,p=Parameters())
    assert result['source_qualified'] is True
    assert all(result['gates'].values())
    assert {row['recoding'] for row in result['records']} == {'rest-contained','signal-contained'}


def test_cat_a2_formal_result_qualifies_candidate_only() -> None:
    result=json.loads((ROOT/'studies/d1z_catalytic_attribution_a2_effect_eligibility_v1/final/catalytic_attribution_a2_result.json').read_text(encoding='utf-8'))
    assessment=json.loads((ROOT/'studies/d1z_catalytic_attribution_a2_effect_eligibility_v1/final/cat_a2_assessment.json').read_text(encoding='utf-8'))
    assert result['qualified'] is True and result['qualified_sources'] == 8
    assert all(v == 8 for v in result['gate_counts'].values())
    assert assessment['route_decision'] == 'ADVANCE-TO-NONORACLE-DELAYED-ASSOCIATION-CUTS'
    assert 'delayed causal credit owner is qualified' in assessment['claims_not_authorized']
