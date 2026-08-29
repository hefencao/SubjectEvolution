from __future__ import annotations

import json
from pathlib import Path

import pytest

from contract import (
    COHORTS,
    HISTORICAL_E6_GATE,
    IDENTIFIED_LABEL,
    PANEL_SEEDS,
    PANEL_TICKS,
    assemble_panel,
    assess_pair,
    build_target,
    verify_target,
)
from run_panel import resolve_max_workers

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
OWNER = {"owner_entity_id": 1, "owner_subject_id": 11}
OTHER = {"owner_entity_id": 2, "owner_subject_id": 22}
ZERO = "0" * 64
LEARNED = "1" * 64


def _state(owner: dict, sha: str, *, l1: float) -> dict:
    return {**owner, "row": 0, "learned_state_sha256": sha, "learned_l1": l1, "learned_node_nonzero": int(l1 > 0), "learned_edge_nonzero": 0}


def _action(owner: dict, action: int) -> dict:
    return {**owner, "action": action}


def _world(owner: dict, action: int, *, intent_id: int = 100) -> list[dict]:
    return [{**owner, "action": action, "intent_id": intent_id, "controller_kind": 1,
             "target_index": -1, "target_entity_id": 0, "direction_x": 0, "direction_y": 0,
             "argument_coordinates": None, "argument_values": None, "success": True,
             "failure_reason": 0, "resource_delta": 0.0, "internal_resource_delta": 0.0,
             "energy_cost": 0.0}]


def _record(*, condition: str, pre_sha: str, post_sha: str, action: int,
            updated: int, l1: float, owner_present: bool = True,
            other_action: int | None = None) -> dict:
    pre = [_state(OWNER, pre_sha, l1=0.0 if pre_sha == ZERO else 1.0)] if owner_present else []
    post = [_state(OWNER, post_sha, l1=0.0 if post_sha == ZERO else 1.0)] if owner_present else []
    actions = [_action(OWNER, action)] if owner_present else []
    world = _world(OWNER, action) if owner_present else []
    if other_action is not None:
        actions.append(_action(OTHER, other_action))
        world.extend(_world(OTHER, other_action, intent_id=200))
    actions.sort(key=lambda x: (x["owner_entity_id"], x["owner_subject_id"]))
    world.sort(key=lambda x: (x["owner_entity_id"], x["owner_subject_id"], x["intent_id"]))
    return {"learning_qualification_audit": {
        "condition": condition,
        "pre_owner_states": pre,
        "post_owner_states": post,
        "ordinary_actions": actions,
        "ordinary_world_signature": world,
        "cumulative_updated_targets": updated,
        "cumulative_applied_l1_delta": l1,
    }}


def _arm(seed: int, condition: str, records: list[dict]) -> dict:
    return {
        "seed": seed, "condition": condition, "graph_initializer_sha256": "g" * 64,
        "ticks_recorded": PANEL_TICKS, "tick_records": records,
        "lifecycle_safe_execution": True,
        "thought_event_capacity_per_subject": 64,
        "thought_event_retention_ticks": 48,
    }


def _identified_pair(seed: int) -> tuple[dict, dict]:
    intact = []
    cut = []
    # w=1: action/world remain equal through the write record. The learned state
    # exists before record 2 and the same owner changes canonical Action there.
    for i in range(PANEL_TICKS):
        if i == 0:
            intact.append(_record(condition="intact", pre_sha=ZERO, post_sha=ZERO, action=0, updated=0, l1=0.0))
        elif i == 1:
            intact.append(_record(condition="intact", pre_sha=ZERO, post_sha=LEARNED, action=0, updated=1, l1=1.0))
        else:
            intact.append(_record(condition="intact", pre_sha=LEARNED, post_sha=LEARNED, action=1, updated=1, l1=1.0))
        cut.append(_record(condition="feedback_plasticity_write_cut", pre_sha=ZERO, post_sha=ZERO, action=0, updated=0, l1=0.0))
    return _arm(seed, "intact", intact), _arm(seed, "feedback_plasticity_write_cut", cut)


def _no_write_pair(seed: int) -> tuple[dict, dict]:
    records_i = [_record(condition="intact", pre_sha=ZERO, post_sha=ZERO, action=0, updated=0, l1=0.0) for _ in range(PANEL_TICKS)]
    records_c = [_record(condition="feedback_plasticity_write_cut", pre_sha=ZERO, post_sha=ZERO, action=0, updated=0, l1=0.0) for _ in range(PANEL_TICKS)]
    return _arm(seed, "intact", records_i), _arm(seed, "feedback_plasticity_write_cut", records_c)


def test_frozen_seed_cohorts_are_disjoint_and_complete() -> None:
    assert COHORTS["A"] == tuple(range(95601, 95609))
    assert COHORTS["B"] == tuple(range(95609, 95617))
    assert set(COHORTS["A"]).isdisjoint(COHORTS["B"])
    assert PANEL_SEEDS == tuple(range(95601, 95617))


def test_identified_pair_requires_write_before_pre_step_read_before_same_owner_action() -> None:
    intact, cut = _identified_pair(95601)
    pair = assess_pair(intact, cut)
    assert pair["status"] == IDENTIFIED_LABEL
    assert pair["first_intact_write_record"] == 1
    assert pair["first_action_divergence_record"] == 2
    assert pair["identified_owner_keys"] == ["1:11"]
    assert pair["q2_evaluable"] is True and pair["identified"] is True


def test_no_write_is_opportunity_censor_not_learning_negative() -> None:
    intact, cut = _no_write_pair(95602)
    pair = assess_pair(intact, cut)
    assert pair["status"] == "NOT_EVALUABLE_NO_WRITE_OPPORTUNITY"
    assert pair["q2_evaluable"] is False


def test_prewrite_action_world_divergence_invalidates_pair() -> None:
    intact, cut = _identified_pair(95603)
    cut["tick_records"][1] = _record(
        condition="feedback_plasticity_write_cut", pre_sha=ZERO, post_sha=ZERO,
        action=2, updated=0, l1=0.0,
    )
    pair = assess_pair(intact, cut)
    assert pair["status"] == "INVALID_PREWRITE_DIVERGENCE"
    assert pair["valid"] is False


def test_owner_reentry_without_persistent_difference_is_q4_negative_not_censor() -> None:
    intact, cut = _identified_pair(95604)
    # Keep the observed write at w but erase the difference before next read.
    for i in range(2, PANEL_TICKS):
        intact["tick_records"][i] = _record(
            condition="intact", pre_sha=ZERO, post_sha=ZERO, action=0, updated=1, l1=1.0
        )
    pair = assess_pair(intact, cut)
    assert pair["status"] == "NOT_IDENTIFIED_NO_PERSISTENT_READ_MEDIATION"
    assert pair["q2_evaluable"] is True


def test_first_postwrite_action_divergence_must_be_written_owner() -> None:
    intact, cut = _identified_pair(95605)
    # Add an unwritten owner in both arms, then make it diverge first at record 2;
    # written owner diverges only later. Q5 must not pass.
    for i in range(PANEL_TICKS):
        a0 = 0 if i < 3 else 1
        intact["tick_records"][i] = _record(
            condition="intact",
            pre_sha=ZERO if i < 2 else LEARNED,
            post_sha=ZERO if i == 0 else LEARNED,
            action=a0,
            updated=0 if i == 0 else 1,
            l1=0.0 if i == 0 else 1.0,
            other_action=1 if i >= 2 else 0,
        )
        cut["tick_records"][i] = _record(
            condition="feedback_plasticity_write_cut", pre_sha=ZERO, post_sha=ZERO,
            action=0, updated=0, l1=0.0, other_action=0,
        )
    pair = assess_pair(intact, cut)
    assert pair["status"] == "NOT_IDENTIFIED_FIRST_ACTION_DIVERGENCE_NOT_WRITTEN_OWNER"
    assert pair["first_action_divergence_owner_keys"] == ["2:22"]


def test_panel_requires_recurrence_in_both_predeclared_cohorts() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        arms = _identified_pair(seed) if seed in {COHORTS["A"][0], COHORTS["B"][0]} else _no_write_pair(seed)
        pairs.append(assess_pair(*arms))
    panel = assemble_panel(pairs)
    assert panel["status"] == "REPEATABLE_ACROSS_FRESH_COHORTS"
    assert panel["repeatable_across_fresh_cohorts"] is True
    assert panel["historical_rate_threshold_applied"] is False
    assert panel["cohorts"]["A"]["identified_pair_count"] == 1
    assert panel["cohorts"]["B"]["identified_pair_count"] == 1


def test_one_cohort_without_evaluable_opportunity_is_inconclusive() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        arms = _identified_pair(seed) if seed == COHORTS["A"][0] else _no_write_pair(seed)
        pairs.append(assess_pair(*arms))
    panel = assemble_panel(pairs)
    assert panel["status"] == "INCONCLUSIVE_OPPORTUNITY"
    assert panel["cohorts"]["B"]["evaluable_pair_count"] == 0


def test_max_workers_semantics_are_execution_only_and_bounded() -> None:
    assert resolve_max_workers(16) == 16
    assert 1 <= resolve_max_workers(0) <= 16
    with pytest.raises(ValueError):
        resolve_max_workers(8)


def test_fresh_seed_audit_is_clean() -> None:
    audit = json.loads((STUDY / "fresh_seed_audit.json").read_text(encoding="utf-8"))
    assert audit["all_candidate_seeds_unused"] is True
    assert audit["collisions"] == []
    assert audit["candidate_seeds"] == list(PANEL_SEEDS)


def test_frozen_target_verifies_and_preserves_historical_e6_fail() -> None:
    target_path = STUDY / "target.json"
    assert target_path.is_file()
    info = verify_target(project=ROOT, target=target_path)
    assert info["seeds"] == list(PANEL_SEEDS)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    assert target["historical_boundary"]["v0287_e6_gate"] == HISTORICAL_E6_GATE
    assert target["panel_contract"]["no_historical_rate_threshold"] is True
    assert target["execution_contract"]["worker_count_scientific_identity"] is False
    assert build_target(project=ROOT) == target
