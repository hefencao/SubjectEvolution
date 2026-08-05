from pathlib import Path
import json

from se.experiments.subject_vm_exact_state_intervention import (
    intervene,
    payload_state_sha256,
    reproduce_probability_from_payload,
)
from se.experiments.subject_vm_thought_event_t26_exclusive_state_intervention import (
    ThoughtEventT26Parameters,
    load_target_registry,
)


def _payload() -> dict:
    return {
        'features': [1.0] + [0.0] * 15,
        'strategy': [[0.0] * 16 for _ in range(8)],
        'action_mask': [True] * 8,
        'knowledge_logits': [0.0] * 8,
        'subject_vm_logits': [0.0] * 8,
        'temperature': 1.0,
    }


def test_t26_freezes_panels_scale_horizon_targets_and_worker_cap() -> None:
    p = ThoughtEventT26Parameters()
    p.validate()
    assert p.seeds == (13801,13802,13803,13901,13902,13903)
    assert p.maximum_replay_ticks == 480
    assert p.energy_per_cost_unit == 0.0000078125
    assert p.pair_count_per_seed_group == 8
    assert p.max_workers == 6


def test_t26_registry_is_t25_derived_and_outcome_blind() -> None:
    value = load_target_registry(
        'protocols/targets/subject_vm_thought_event_t26_exclusive_state_targets_v2.json'
    )
    assert value['source_project_version'] == '0.188.0'
    assert value['source_study_sha256'] == 'a13b2302d3354c91c1e3f122c293e29ca897b0f476409676894ec4c46a6fc6a1'
    assert value['target_selection_uses_intervention_outcomes'] is False
    assert value['exact_matching_relaxed'] is False
    assert len(value['groups']) == 12
    assert value['pair_count_per_seed_group'] == 8
    assert all(len(item['physical_anchor_allowed_state_sha256']) >= 8 for item in value['groups'])


def test_t26_policy_payload_reconstruction_and_intervention_are_deterministic() -> None:
    base = _payload()
    base['strategy'][6][0] = 1.0
    assert payload_state_sha256(base) == payload_state_sha256(base)
    original = reproduce_probability_from_payload(base)
    donor = _payload()
    donor['features'][0] = 0.5
    changed = reproduce_probability_from_payload(intervene(base, features=donor))
    assert original != changed
    assert base['features'][0] == 1.0


def test_t26_definition_forbids_world_and_matching_changes() -> None:
    auth = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t26_exclusive_state_intervention_v1/study.json'
    ).read_text())['authorization']
    assert auth['read_only_policy_function_recomputation'] is True
    assert auth['world_state_or_action_changed'] is False
    assert auth['target_selection_uses_intervention_outcomes'] is False
    assert auth['exact_matching_relaxed'] is False
    assert auth['nearest_neighbor_or_imputation'] is False
    assert auth['natural_selection_claim'] is False


def test_t26_formal_fixture_freezes_strategy_dominant_boundary() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t26_exclusive_state_intervention.json'
    ).read_text())
    assert fixture['project_version'] == '0.189.0'
    assert fixture['passed'] is True
    assert fixture['status'] == 'qualified-exclusive-state-policy-function-intervention-strategy-dominant'
    assert fixture['cross_panel_intervention_result']['pair_count'] == 96
    assert fixture['cross_panel_intervention_result']['same_lineage_state_response_nonzero_group_count'] == 12
    assert fixture['cross_panel_intervention_result']['cross_lineage_strategy_response_nonzero_group_count'] == 12
    assert fixture['cross_panel_intervention_result']['dominant_intervention_family_counts'] == {'cross_lineage_strategy': 12}
    assert fixture['intervention_contract']['world_state_or_action_changed'] is False
    assert fixture['next_stage'].startswith('T27 ')
