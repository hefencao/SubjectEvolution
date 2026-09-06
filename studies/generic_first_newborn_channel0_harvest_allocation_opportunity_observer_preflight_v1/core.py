from __future__ import annotations

import contextlib
from pathlib import Path
from typing import Any, Iterator

import numpy as np

from se.execution import DeterministicActionConflictResolver
from se.env.niches import AFFINITY_SCALE, harvest_request_rates
from se.policy import Action
from se.random_api import RandomContext, Stream, uniform01
from studies.knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1.core import load_source
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_observer_preflight_v1.core import run_observed_T

TOL = 3e-6


def _as_list(value: Any) -> list[float]:
    return [float(x) for x in np.asarray(value, dtype=np.float64).tolist()]


def _preference_probability(preference_q: np.ndarray, multipliers: np.ndarray) -> np.ndarray:
    preference = np.asarray(preference_q, dtype=np.float64)
    multiplier_q = np.rint(np.asarray(multipliers, dtype=np.float64) * AFFINITY_SCALE)
    weights = preference * multiplier_q
    total = float(np.sum(weights, dtype=np.float64))
    if total <= 0.0:
        raise RuntimeError("harvest preference produced zero probability budget")
    return weights / total


def _resources_for_cells(harvest_allocator: Any, cells: np.ndarray) -> np.ndarray:
    owner = getattr(harvest_allocator, "__self__", None)
    resources = getattr(owner, "resources", None)
    if resources is None:
        raise RuntimeError("mechanical preflight requires CPU environment harvest allocator")
    raw = np.asarray(resources, dtype=np.float32)
    if raw.ndim != 3 or raw.shape[0] != 4:
        raise RuntimeError("environment resources must be shaped [4, y, x]")
    flat = raw.reshape(4, -1)
    return flat[:, np.asarray(cells, dtype=np.int64)].T.copy()


@contextlib.contextmanager
def passive_resolver_observer(source_entity_id: int) -> Iterator[list[dict[str, Any]]]:
    """Observe one frozen source's HARVEST arbitration without changing the resolver.

    The wrapper calls the exact production resolver first.  It then derives only
    read-only diagnostics from the immutable snapshot, immutable intents, the
    returned plan, the bound CPU environment allocator, and the same keyed RNG
    namespace already used by the resolver.
    """

    original_resolve = DeterministicActionConflictResolver.resolve
    records: list[dict[str, Any]] = []

    def resolve_wrapper(self, snapshot, intents, harvest_allocator):
        local_before = None
        plan = original_resolve(self, snapshot, intents, harvest_allocator)
        harvest_rows = np.asarray(plan.harvest_rows, dtype=np.int32)
        if harvest_rows.size == 0:
            return plan

        source_rows = harvest_rows[
            np.asarray(intents.carrier_id[harvest_rows], dtype=np.uint64)
            == np.uint64(source_entity_id)
        ]
        if source_rows.size == 0:
            return plan
        if source_rows.size != 1:
            raise RuntimeError("source duplicated in harvest plan")

        # The production allocator is non-mutating. Reading the bound world's
        # pre-commit resource field after resolution is therefore equivalent to
        # reading it immediately before resolution.
        local_before = _resources_for_cells(harvest_allocator, plan.harvest_cells)

        intent_row = int(source_rows[0])
        plan_positions = np.flatnonzero(harvest_rows == intent_row)
        if plan_positions.size != 1:
            raise RuntimeError("source harvest plan position is not unique")
        p = int(plan_positions[0])
        carrier_index = int(np.asarray(intents.carrier_index, dtype=np.int32)[intent_row])
        cell = int(np.asarray(plan.harvest_cells, dtype=np.int64)[p])
        same_cell_count = int(np.count_nonzero(np.asarray(plan.harvest_cells, dtype=np.int64) == cell))
        if same_cell_count <= 0:
            raise RuntimeError("same-cell harvester count must be positive")

        if snapshot.harvest_preference_q is None or snapshot.resource_affinity_q is None:
            raise RuntimeError("selective harvest diagnostics require preference and affinity snapshots")
        if snapshot.raw_harvest_storage_room is None:
            raise RuntimeError("storage-room diagnostics require raw room snapshot")

        preference_q = np.asarray(snapshot.harvest_preference_q[carrier_index], dtype=np.int64).copy()
        affinity_q = np.asarray(snapshot.resource_affinity_q[carrier_index], dtype=np.int64).copy()
        room = np.asarray(snapshot.raw_harvest_storage_room[carrier_index], dtype=np.float64).copy()
        multipliers = np.asarray(self.cfg.environment.harvest_channel_multipliers, dtype=np.float64)
        probabilities = _preference_probability(preference_q, multipliers)

        draw = float(
            np.asarray(
                uniform01(
                    RandomContext(
                        int(self.cfg.run.seed),
                        int(intents.submit_tick),
                        phase=42,
                        stream=Stream.HARVEST_CHANNEL,
                    ),
                    np.asarray([source_entity_id], dtype=np.uint64),
                    draw_index=0,
                ),
                dtype=np.float64,
            )[0]
        )
        replay_unconstrained = harvest_request_rates(
            preference_q[None, :],
            self.cfg,
            rows=1,
            channel_draws=np.asarray([draw], dtype=np.float64),
        )[0]
        unconstrained = np.asarray(plan.unconstrained_requested[p], dtype=np.float64).copy()
        requested = np.asarray(plan.requested[p], dtype=np.float64).copy()
        rejected = np.asarray(plan.storage_rejected[p], dtype=np.float64).copy()
        gathered = np.asarray(plan.gathered[p], dtype=np.float64).copy()
        if float(np.max(np.abs(replay_unconstrained.astype(np.float64) - unconstrained))) > TOL:
            raise RuntimeError("reconstructed keyed channel draw does not reproduce request")

        positive = np.flatnonzero(unconstrained > 1e-8)
        selected_channel = None if positive.size == 0 else int(positive[0])
        if positive.size > 1:
            raise RuntimeError("exclusive harvest produced multiple selected channels")
        selected_from_probability_draw = int(
            np.sum(
                draw
                >= np.cumsum(probabilities, dtype=np.float64)
            )
        )
        selected_from_probability_draw = min(selected_from_probability_draw, 3)
        if selected_channel != selected_from_probability_draw:
            raise RuntimeError("probability/draw reconstruction disagrees with selected channel")

        local = np.asarray(local_before[p], dtype=np.float64)
        fair_share0 = float(local[0] / same_cell_count)
        total_budget = float(self.cfg.entities.harvest_rate) * sum(
            float(x) for x in self.cfg.environment.harvest_channel_multipliers
        )
        counterfactual_request0 = float(min(total_budget, max(float(room[0]), 0.0)))
        opportunity0 = float(min(counterfactual_request0, max(fair_share0, 0.0)))
        success = bool(np.asarray(plan.resolutions.success, dtype=bool)[intent_row])
        failure_reason = int(np.asarray(plan.resolutions.failure_reason, dtype=np.int16)[intent_row])
        action = int(np.asarray(intents.action, dtype=np.int16)[intent_row])
        if action != int(Action.HARVEST):
            raise RuntimeError("source plan row is not HARVEST")

        records.append(
            {
                "submit_tick": int(intents.submit_tick),
                "source_entity_id": int(source_entity_id),
                "cell": cell,
                "same_cell_harvester_count": same_cell_count,
                "local_resources": _as_list(local),
                "effective_harvest_preference_q": [int(x) for x in preference_q.tolist()],
                "resource_affinity_q": [int(x) for x in affinity_q.tolist()],
                "raw_harvest_storage_room": _as_list(room),
                "preference_probability": _as_list(probabilities),
                "keyed_channel_draw": draw,
                "selected_channel": selected_channel,
                "selected_channel_from_probability_draw": selected_from_probability_draw,
                "unconstrained_requested": _as_list(unconstrained),
                "requested_after_storage_room": _as_list(requested),
                "storage_rejected": _as_list(rejected),
                "gathered": _as_list(gathered),
                "resolution_success": success,
                "resolution_failure_reason": failure_reason,
                "channel0_preference_probability": float(probabilities[0]),
                "channel0_local_fair_share": fair_share0,
                "channel0_counterfactual_admitted_request": counterfactual_request0,
                "channel0_immediate_opportunity": opportunity0,
                "selected_channel0": selected_channel == 0,
                "channel0_opportunity_positive_but_selected_other": bool(
                    opportunity0 > 1e-8 and selected_channel not in (None, 0)
                ),
                "keyed_draw_reconstructs_unconstrained_request": True,
            }
        )
        return plan

    DeterministicActionConflictResolver.resolve = resolve_wrapper
    try:
        yield records
    finally:
        DeterministicActionConflictResolver.resolve = original_resolve


def run_mechanical_case(seed: int, output_root: Path) -> dict[str, Any]:
    _, raw = load_source(seed)
    source = int(raw["source"]["source_entity_id"])
    with passive_resolver_observer(source) as harvest_records:
        observed = run_observed_T(seed, output_root)
    if not observed["T_frozen_exact"]:
        raise RuntimeError("mechanical observer changed frozen T")
    if not harvest_records:
        raise RuntimeError("mechanical case did not expose a source HARVEST event")
    return {
        "seed": int(seed),
        "source_entity_id": source,
        "T_frozen_exact": True,
        "branch_record_count": len(observed["records"]),
        "harvest_record_count": len(harvest_records),
        "harvest_records": harvest_records,
        "max_whole_tick_store_error": float(observed["max_whole_tick_store_error"]),
        "max_realized_vs_converted0_error": float(observed["max_realized_vs_converted0_error"]),
    }
