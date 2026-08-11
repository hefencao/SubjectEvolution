from __future__ import annotations

import inspect
import json
from pathlib import Path

from se.experiments.subject_vm_thought_event_sg11r12_post_write_policy_manifestation import (
    ARMS,
    DEVELOPMENT_SEEDS,
    DEVELOPMENT_TICK_OFFSETS,
    Parameters,
    SEEDS,
    STAGE,
    TICK_OFFSETS,
    _source,
    verify_target,
)
from se.subject_vm.attribution_live_write import prepare_exact_historical_write

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/subject_vm_thought_event_sg11r12_post_write_policy_manifestation_v1.json"


def test_r12_target_freezes_formal_sources_controls_and_panel_action_gate() -> None:
    report = verify_target(TARGET)
    assert report["verified"] and report["stage"] == STAGE and report["source_count"] == 8
    raw = json.loads(TARGET.read_text())
    assert raw["status"] == "PREREGISTERED"
    assert tuple(row["seed"] for row in raw["sources"]) == SEEDS
    assert tuple(row["tick_offset"] for row in raw["sources"]) == TICK_OFFSETS
    assert len(set(SEEDS)) == len(SEEDS) == 8
    assert len(set(TICK_OFFSETS)) == len(TICK_OFFSETS) == 8
    assert set(raw["development_exclusions"]["seeds"]) == set(DEVELOPMENT_SEEDS)
    assert set(raw["development_exclusions"]["tick_offsets"]) == set(DEVELOPMENT_TICK_OFFSETS)
    assert set(raw["arms"]) == set(ARMS)
    assert raw["parameters"]["required_sources"] == 7
    assert raw["formal_panel_action_gate"] == {
        "minimum_paired_action_divergence_pairs": 2,
        "minimum_independent_sources_with_action_divergence": 2,
        "rationale": raw["formal_panel_action_gate"]["rationale"],
    }
    assert raw["development_disclosure"]["mechanism_parameter_changes_after_initial_development"] is False
    assert raw["development_disclosure"]["parameter_search_after_final_mechanism"] is False


def test_r12_write_bridge_and_probe_contract_have_no_value_or_direct_behavior_authority() -> None:
    params = set(inspect.signature(prepare_exact_historical_write).parameters)
    forbidden = {
        "consequence", "signed_consequence", "requester_damage", "failure_reason",
        "conditioning_event_id", "reward", "value", "fitness", "selection", "score",
    }
    assert not (params & forbidden)
    raw = json.loads(TARGET.read_text())
    contract = raw["frozen_probe_contract"]
    assert contract["write_direction_has_value_semantics"] is False
    assert contract["synthetic_target_to_behavior_actuator"] is False
    assert "ordinary ParametricPolicy" in contract["policy_owner"]
    assert "inject extra sampler draws" in contract["content_neutral_probe"]


def test_r12_development_sources_separate_distribution_causality_from_single_draw_luck(tmp_path: Path) -> None:
    p = Parameters(); p.validate()
    rows = [
        _source(
            source_index=i,
            seed=DEVELOPMENT_SEEDS[i],
            tick_offset=DEVELOPMENT_TICK_OFFSETS[i],
            runtime_root=tmp_path / f"runtime-{i}",
            p=p,
        )
        for i in range(2)
    ]
    assert all(row["source_qualified"] for row in rows)
    assert all(all(row["gates"].values()) for row in rows)
    assert rows[0]["manifestation_counts"]["sampled_action_divergence_pairs"] >= 1
    assert rows[1]["manifestation_counts"]["sampled_action_divergence_pairs"] == 0
    for row in rows:
        counts = row["manifestation_counts"]
        assert counts["committed_pairs"] >= 2
        assert counts["logit_manifest_pairs"] == counts["committed_pairs"]
        assert counts["paired_preparation_pairs"] == counts["committed_pairs"]
        assert counts["plasticity_disabled_pairs"] == counts["committed_pairs"]
        assert counts["rollback_restoration_pairs"] == counts["committed_pairs"]
        assert counts["provenance_cut_pairs"] == 4
        for record in row["records"]:
            assert record["probe_recall_cut"] is True
            audit = record["audit"]
            assert audit["ordinary_subject_graph_policy_sampler_used"] is True
            assert not audit["synthetic_target_to_behavior_actuator"]
            assert not audit["probe_direct_action_override"]
            assert not audit["probe_direct_logit_override"]
            assert not audit["probe_recall_content_used"]
            assert not audit["signed_consequence_passed_to_write_bridge"]
            assert not audit["reward_value_fitness_input"]
