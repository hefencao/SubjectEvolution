from __future__ import annotations

import json
from pathlib import Path

from se.env.temporal_contingency import (
    CHOICE_LEFT,
    CHOICE_RIGHT,
    build_episode,
    paired_single_cue_episodes,
    two_cue_composition_episodes,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]


def _load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_temporal_environment_matches_world_totals_and_hides_delayed_cue() -> None:
    episodes = paired_single_cue_episodes(6)
    assert len(episodes) == 4
    manifests = [episode.manifest() for episode in episodes]
    assert len({tuple(item["resource_totals"]) for item in manifests}) == 1
    assert len({item["hazard_total"] for item in manifests}) == 1
    assert len({item["terrain_total"] for item in manifests}) == 1
    assert all(item["movement_distance_left"] == item["movement_distance_right"] for item in manifests)
    delayed = [item for item in manifests if item["condition"] == "delayed-single-cue"]
    reactive = [item for item in manifests if item["condition"] == "reactive-current-visible"]
    assert len({tuple(item["decision_observation"]) for item in delayed}) == 1
    assert len({tuple(item["decision_observation"]) for item in reactive}) == 2
    for episode in episodes:
        correct = episode.consequence(episode.correct_choice)
        wrong = episode.consequence(CHOICE_RIGHT if episode.correct_choice == CHOICE_LEFT else CHOICE_LEFT)
        assert correct["correct"] is True
        assert wrong["correct"] is False
        assert correct["resource_exposure"] == wrong["resource_exposure"]
        assert correct["hazard_exposure"] == 0.0
        assert wrong["hazard_exposure"] > 0.0


def test_two_cue_generator_has_uninformative_single_cue_marginals() -> None:
    episodes = two_cue_composition_episodes(6)
    assert len(episodes) == 4
    for cue_name in ("cue_a", "cue_b"):
        for value in (-1, 1):
            choices = sorted(
                episode.correct_choice
                for episode in episodes
                if getattr(episode, cue_name) == value
            )
            assert choices == [CHOICE_LEFT, CHOICE_RIGHT]


def test_p3_formal_fixture_qualifies_controlled_primary_panel() -> None:
    value = _load("tests/fixtures/subject_vm_thought_chain_temporal_contingency_prerequisite_v1.json")
    assert value["passed"] is True
    assert value["status"] == (
        "qualified-controlled-temporal-contingency-environment-prerequisite"
    )
    environment = value["environment_contract"]
    assert environment["reactive_delayed_world_totals_exact"] is True
    assert environment["delayed_decision_observation_ambiguous"] is True
    assert environment["reactive_decision_observation_reveals_cue"] is True
    assert environment["single_resource_feedback_used"] is False
    assert environment["entity_or_lineage_feedback_used"] is False
    assert environment["scalar_reward_added"] is False
    factorial = value["primary_factorial"]
    assert all(v == 1.0 for v in factorial["correct_choice_fraction"]["reactive-current-visible"].values())
    assert factorial["correct_choice_fraction"]["delayed-single-cue"]["intact-chain"] == 1.0
    assert factorial["delayed_minus_reactive_intact_minus_shuffled_interaction"] == 0.6944444444444444
    assert value["long_horizon_ecological_integration_qualified"] is False
    assert value["long_horizon_effectiveness_authorized"] is False


def test_p3_decision_is_canonical_and_keeps_long_horizon_blocked() -> None:
    decision = _load(
        "protocols/decisions/subject_vm_thought_chain_temporal_contingency_prerequisite_v1.json"
    )
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["controlled_temporal_contingency_environment_qualified"] is True
    assert decision["long_horizon_ecological_integration_qualified"] is False
    assert decision["two_cue_policy_panel_qualified"] is False
    assert decision["long_horizon_effectiveness_authorized"] is False

def test_thought_chain_governance_lives_in_research_contract_not_agents() -> None:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    contract = (ROOT / "docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md").read_text(encoding="utf-8")
    assert "统一 Subject Graph 能力实验合同" in contract
    assert "统一图上的 communication interface" in contract
    assert "P1 content→policy" not in agents
    assert "P2 multi-step delayed chain→action" not in agents
    # Frozen P1/P2/P3 evidence lives in dedicated result ledgers.
    assert (ROOT / "docs/results/THOUGHT_CHAIN_ACTION_PREREQUISITE.md").is_file()
    assert (ROOT / "docs/results/THOUGHT_CHAIN_DELAYED_ACTION_PREREQUISITE.md").is_file()
    assert (ROOT / "docs/results/THOUGHT_CHAIN_TEMPORAL_CONTINGENCY_PREREQUISITE.md").is_file()
