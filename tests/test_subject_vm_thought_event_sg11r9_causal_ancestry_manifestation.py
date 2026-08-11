from dataclasses import asdict
import json
from pathlib import Path

from se.experiments.subject_vm_thought_event_sg11r9_causal_ancestry_manifestation import (
    ARMS,
    CUES,
    DEVELOPMENT_SEEDS,
    DEVELOPMENT_TICK_OFFSETS,
    HIDDEN_DELAYS,
    Parameters,
    SEEDS,
    SOURCE_INDEPENDENCE_FINGERPRINT,
    TICK_OFFSETS,
    _expected_intact_ancestry,
    target_payload,
    verify_target,
)

TARGET = Path("protocols/targets/subject_vm_thought_event_sg11r9_causal_ancestry_manifestation_v1.json")


def test_sg11r9_panel_and_lifecycle_are_frozen():
    p = Parameters(); p.validate()
    assert HIDDEN_DELAYS == (4, 6, 8)
    assert CUES == (-1.0, 1.0)
    assert ARMS == ("intact-chain", "mid-chain-cut", "zero-content-equal-cost", "no-thought-no-cost")
    assert len(SEEDS) == len(set(SEEDS)) == 8
    assert len(TICK_OFFSETS) == len(set(TICK_OFFSETS)) == 8
    assert set(SEEDS).isdisjoint(DEVELOPMENT_SEEDS)
    assert set(TICK_OFFSETS).isdisjoint(DEVELOPMENT_TICK_OFFSETS)
    assert p.thought_retention_ticks == 8
    assert p.reception_retention_ticks == 2
    assert p.effect_history_max_age_ticks == 2


def test_sg11r9_retention_derived_expected_depth_is_frozen():
    assert _expected_intact_ancestry(4) == {"root_reachable": True, "max_resolved_depth": 5, "missing_parent_count": 0}
    assert _expected_intact_ancestry(6) == {"root_reachable": False, "max_resolved_depth": 6, "missing_parent_count": 1}
    assert _expected_intact_ancestry(8) == {"root_reachable": False, "max_resolved_depth": 6, "missing_parent_count": 1}


def test_sg11r9_target_matches_generated_contract():
    payload = json.loads(TARGET.read_text(encoding="utf-8"))
    expected = target_payload()
    assert payload == expected
    verified = verify_target(TARGET)
    assert verified["valid"]
    assert payload["parameters"] == asdict(Parameters())
    assert payload["source_independence_fingerprint"] == SOURCE_INDEPENDENCE_FINGERPRINT


def test_sg11r9_target_forbids_credit_or_oracle_shortcuts():
    payload = target_payload()
    assert payload["thought_content_used_by_ancestry_selector"] is False
    assert payload["consequence_value_used_by_ancestry_selector"] is False
    assert payload["conditioning_event_identity_used_by_ancestry_selector"] is False
    assert payload["reward_value_fitness_input"] is False
    assert payload["credit_sign_or_magnitude_qualified"] is False
    assert payload["subject_graph_write_authorized"] is False
    assert payload["modulation_or_live_write_authorized"] is False


def test_sg11r9_frozen_tick_offset_is_the_absolute_world_tick_origin(tmp_path):
    from se.experiments.subject_vm_thought_event_sg11r9_causal_ancestry_manifestation import _episode
    row = _episode(
        seed=DEVELOPMENT_SEEDS[0],
        tick_offset=DEVELOPMENT_TICK_OFFSETS[0],
        source_index=0,
        hidden_delay=4,
        cue=1.0,
        arm="intact-chain",
        runtime_dir=tmp_path / "tick-origin",
        p=Parameters(),
    )
    assert row["root_tick"] == DEVELOPMENT_TICK_OFFSETS[0]
    assert row["effect_tick"] == DEVELOPMENT_TICK_OFFSETS[0] + 5
    assert row["interaction_tick"] == DEVELOPMENT_TICK_OFFSETS[0] + 6
    assert row["reception_tick"] == DEVELOPMENT_TICK_OFFSETS[0] + 7


def test_sg11r9_absolute_tick_manifestation_effect_is_single_actor_ordinary_oa1(tmp_path):
    from se.experiments.subject_vm_thought_event_sg11r9_causal_ancestry_manifestation import _episode
    row = _episode(
        seed=SEEDS[0],
        tick_offset=TICK_OFFSETS[0],
        source_index=0,
        hidden_delay=4,
        cue=1.0,
        arm="intact-chain",
        runtime_dir=tmp_path / "formal-like-effect",
        p=Parameters(),
    )
    assert row["final_action_name"] == "REST"
    assert row["final_action_event_id"] == row["oa1_source_action_event_id"]
    assert row["a7_selected_candidate_event_id"] == row["final_action_event_id"]


def test_sg11r9_paired_zero_content_controls_share_frozen_rng_clock(tmp_path):
    from se.experiments.subject_vm_thought_event_sg11r9_causal_ancestry_manifestation import _episode
    common = dict(
        seed=DEVELOPMENT_SEEDS[0],
        tick_offset=DEVELOPMENT_TICK_OFFSETS[0],
        source_index=0,
        hidden_delay=4,
        arm="zero-content-equal-cost",
        p=Parameters(),
    )
    neg = _episode(cue=-1.0, runtime_dir=tmp_path / "neg", **common)
    pos = _episode(cue=1.0, runtime_dir=tmp_path / "pos", **common)
    assert neg["root_tick"] == pos["root_tick"] == DEVELOPMENT_TICK_OFFSETS[0]
    assert neg["effect_tick"] == pos["effect_tick"]
    assert neg["final_action"] == pos["final_action"]
