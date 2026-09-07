from __future__ import annotations

import inspect
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import load_config
from se.execution import ActionResolutionSnapshot, DeterministicActionConflictResolver
from se.intents import ActionIntentBatch, empty_resolutions
from se.policy import Action
from se.runtime.subject_vm_activation import _stage_pre_mask_candidate_residuals

from studies.knowledge_compositional_transfer_qualification_design_v1.design import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "mechanical_feasibility.json"
X_CHANNEL = 2  # raw-resource argument coordinate; 1..4 are raw channels.
Y_TARGET_ROLE = 3  # role index 0..3; physical entity row is +1 because row0 is A.
REQUEST = -0.5  # negative means proposer A -> target.


def _cfg():
    cfg = load_config("configs/d3a_resource_metabolism_smoke.json")
    return replace(
        cfg,
        social=replace(
            cfg.social,
            share_schema="energy-and-raw-resource-need-balanced-v1",
        ),
    )


def _snapshot(*, hidden_x: int, hidden_y: int) -> ActionResolutionSnapshot:
    # row0 is A; rows1..4 are the four target roles.  A has exactly the same
    # visible/source stock on every channel.  Targets are full everywhere
    # except one hidden receiver-room cell at (Y, X).
    stores = np.ones((5, 4), dtype=np.float32)
    capacities = np.ones((5, 4), dtype=np.float32)
    stores[0, :] = 2.0
    capacities[0, :] = 4.0
    stores[1 + hidden_y, hidden_x - 1] = 0.0
    return ActionResolutionSnapshot(
        active=np.arange(5, dtype=np.int32),
        cells=np.zeros(5, dtype=np.int32),
        entity_id=np.arange(100, 105, dtype=np.uint64),
        alive=np.ones(5, dtype=bool),
        energy=np.full(5, 2.0, dtype=np.float32),
        fertility=np.ones(5, dtype=np.float32),
        primary_subject_id=np.arange(200, 205, dtype=np.uint64),
        free_slot_count=0,
        resource_store=stores,
        resource_store_capacity=capacities,
    )


def _intents(pairs: list[tuple[int, int]]) -> ActionIntentBatch:
    count = len(pairs)
    return ActionIntentBatch(
        intent_id=np.arange(1, count + 1, dtype=np.uint64),
        carrier_index=np.zeros(count, dtype=np.int32),
        carrier_id=np.full(count, 100, dtype=np.uint64),
        action=np.full(count, int(Action.SHARE), dtype=np.int16),
        target_index=np.asarray([1 + target for target, _ in pairs], dtype=np.int32),
        direction_x=np.zeros(count, dtype=np.float32),
        direction_y=np.zeros(count, dtype=np.float32),
        sampled_probability=np.ones(count, dtype=np.float32),
        submit_tick=1,
        argument_coordinates=np.asarray([[channel] for _, channel in pairs], dtype=np.int16),
        argument_values=np.full((count, 1), REQUEST, dtype=np.float32),
    )


def _raw_progress_by_pair(*, hidden_x: int, hidden_y: int) -> dict[str, float]:
    pairs = [(target, channel) for target in range(4) for channel in range(1, 5)]
    intents = _intents(pairs)
    resolution = DeterministicActionConflictResolver(_cfg())._resolve_shares(
        _snapshot(hidden_x=hidden_x, hidden_y=hidden_y),
        intents,
        empty_resolutions(intents),
    )
    by_row = {
        int(row): float(np.asarray(resolution.resource_amounts[index], dtype=np.float64).sum())
        for index, row in enumerate(resolution.rows.tolist())
    }
    return {
        f"target{target}_resource{channel}": by_row[index]
        for index, (target, channel) in enumerate(pairs)
    }


def _component_cuts() -> dict[str, float]:
    cfg = _cfg()
    snapshot = _snapshot(hidden_x=X_CHANNEL, hidden_y=Y_TARGET_ROLE)

    # Correct intact pair.
    intact = _intents([(Y_TARGET_ROLE, X_CHANNEL)])
    intact_result = DeterministicActionConflictResolver(cfg)._resolve_shares(
        snapshot, intact, empty_resolutions(intact)
    )

    # X only: keep the raw-resource argument, remove target identity.
    x_only = replace(_intents([(Y_TARGET_ROLE, X_CHANNEL)]), target_index=np.asarray([-1], dtype=np.int32))
    x_only_result = DeterministicActionConflictResolver(cfg)._resolve_shares(
        snapshot, x_only, empty_resolutions(x_only)
    )

    # Y only: keep target identity but remove the parameterized raw argument.
    y_only = replace(
        _intents([(Y_TARGET_ROLE, X_CHANNEL)]),
        argument_coordinates=np.asarray([[-1]], dtype=np.int16),
        argument_values=np.asarray([[0.0]], dtype=np.float32),
    )
    y_only_result = DeterministicActionConflictResolver(cfg)._resolve_shares(
        snapshot, y_only, empty_resolutions(y_only)
    )

    neither = replace(y_only, target_index=np.asarray([-1], dtype=np.int32))
    neither_result = DeterministicActionConflictResolver(cfg)._resolve_shares(
        snapshot, neither, empty_resolutions(neither)
    )

    def raw(result) -> float:
        return float(np.asarray(result.resource_amounts, dtype=np.float64).sum())

    return {
        "INTACT": raw(intact_result),
        "CUT_Y_TARGET_KEEP_X_ARGUMENT": raw(x_only_result),
        "CUT_X_ARGUMENT_KEEP_Y_TARGET": raw(y_only_result),
        "CUT_BOTH": raw(neither_result),
    }


def build_feasibility() -> dict[str, Any]:
    matrix = _raw_progress_by_pair(hidden_x=X_CHANNEL, hidden_y=Y_TARGET_ROLE)
    positive = [name for name, value in matrix.items() if value > 1.0e-8]
    cuts = _component_cuts()
    residual_source = inspect.getsource(_stage_pre_mask_candidate_residuals)
    facts = {
        "all16_target_resource_pairs_evaluated": len(matrix) == 16,
        "exactly_one_pair_has_positive_raw_progress": len(positive) == 1,
        "positive_pair_is_hidden_YX": positive == [f"target{Y_TARGET_ROLE}_resource{X_CHANNEL}"],
        "intact_pair_positive": cuts["INTACT"] > 1.0e-8,
        "X_only_component_cut_zero": cuts["CUT_Y_TARGET_KEEP_X_ARGUMENT"] == 0.0,
        "Y_only_component_cut_zero": cuts["CUT_X_ARGUMENT_KEEP_Y_TARGET"] == 0.0,
        "neither_component_cut_zero": cuts["CUT_BOTH"] == 0.0,
        "candidate_residual_source_does_not_read_target_room": "target_room" not in residual_source,
        "candidate_residual_source_does_not_call_store_capacity": "resource_store_capacity_and_room" not in residual_source,
        "no_simulation_constructed": True,
    }
    out: dict[str, Any] = {
        "schema": "se-knowledge-compositional-transfer-g-share-mechanical-feasibility-v1",
        "status": "MAINLINE_DESIGN_SOURCE_FEASIBILITY_ONLY",
        "hidden_X_resource_coordinate": X_CHANNEL,
        "hidden_Y_target_role": Y_TARGET_ROLE,
        "proposer_stock": "equal positive stock in all four raw channels",
        "receiver_room": "one positive hidden Y×X cell; other15 cells zero",
        "raw_progress_by_pair": matrix,
        "component_cuts": cuts,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "claim_boundary": (
            "No-Simulation mechanical feasibility only. It proves existing parameterized SHARE can implement the atomic "
            "G conjunction without a new resolver and that the current pre-mask candidate residual source does not read "
            "target room. It does not prove full pre-action observational aliasing, learning, transfer, retention, or composition."
        ),
        "simulation_runs": 0,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_feasibility()
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise AssertionError("mechanical feasibility facts did not all pass")
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "positive_pairs": [k for k, v in value["raw_progress_by_pair"].items() if v > 1e-8],
        "component_cuts": value["component_cuts"],
        "canonical": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
