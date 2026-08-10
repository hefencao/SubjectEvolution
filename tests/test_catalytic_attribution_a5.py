from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a5_interaction_event_substrate import Parameters, _source, verify_target
from se.runtime.subject_object_interaction import SubjectObjectInteractionFailure

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'protocols/targets/catalytic_attribution_a5_interaction_event_substrate_v1.json'


def test_cat_a5_target_is_frozen_and_low_semantic() -> None:
    verified=verify_target(TARGET)
    assert verified['valid'], verified
    payload=json.loads(TARGET.read_text(encoding='utf-8'))
    assert payload['carrier_coordinates'] == ['interaction-presence','realized-material-displacement-magnitude']
    assert payload['relation_id_subject_visible'] is False
    assert payload['event_id_subject_visible'] is False
    assert payload['conditioning_event_identity_carrier'] is False
    assert payload['requester_integrity_damage_carrier'] is False
    assert payload['failure_reason_carrier'] is False
    assert payload['requester_identity_carrier'] is False
    assert payload['canonical_action_identity_carrier'] is False
    assert payload['reward_value_fitness_carrier'] is False
    assert payload['subject_graph_consumer'] is False
    assert payload['policy_consumer'] is False
    assert payload['live_write_authorized'] is False


def test_cat_a5_development_source_preserves_ambiguity_and_relation_join(tmp_path: Path) -> None:
    result=_source(source_index=0,seed=5991,tick_offset=9_905_991,runtime_root=tmp_path,p=Parameters())
    assert result['source_qualified'] is True
    assert all(result['gates'].values())
    assert result['support']['contained'] >= 6
    assert result['support']['exposed'] >= 6
    assert result['support']['no_source'] >= 6
    contained=[r for r in result['records'] if r['arm']=='contained-transfer' and r['failure_reason']==11]
    no_source=[r for r in result['records'] if r['arm']=='exposed-no-source' and r['failure_reason']==int(SubjectObjectInteractionFailure.NO_SOURCE_MATERIAL)]
    assert contained and no_source
    assert all(r['carrier_values']==[[1.0,0.0]] for r in contained+no_source)


def test_cat_a5_formal_result_qualifies_substrate_only() -> None:
    result_path=ROOT/'studies/d1z_catalytic_attribution_a5_interaction_event_substrate_v1/final/catalytic_attribution_a5_interaction_event_substrate_result.json'
    assessment_path=ROOT/'studies/d1z_catalytic_attribution_a5_interaction_event_substrate_v1/final/cat_a5_assessment.json'
    if not result_path.exists() or not assessment_path.exists():
        return
    result=json.loads(result_path.read_text(encoding='utf-8'))
    assessment=json.loads(assessment_path.read_text(encoding='utf-8'))
    assert result['qualified'] is True and result['qualified_sources'] == 8
    assert all(v == 8 for v in result['gate_counts'].values())
    assert assessment['route_decision'] == 'ADVANCE-TO-BOUNDED-INTERACTION-EVENT-RECEPTION-LIFECYCLE'
    assert assessment['subject_vm_reception_qualified'] is False
    assert assessment['credit_magnitude_or_sign_qualified'] is False
    assert assessment['modulation_or_live_write_authorized'] is False
