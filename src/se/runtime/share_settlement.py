"""Capacity arbitration and commit for energy/raw-resource SHARE intents."""
from __future__ import annotations

import numpy as np

from ..cfg import SimulationConfig
from ..execution import ShareResolution
from ..intents import ActionResolutionBatch, FailureReason
from se.env.niches import RESOURCE_CHANNELS
from se.subjects.social import SocialSystem, build_share_relation_update_plan
from .resource_metabolism import resource_store_capacity_and_room
from .state import EntityState


def finalize_share_capacity(
    *,
    cfg: SimulationConfig,
    entities: EntityState,
    physiology_gene_start: int,
    neutralize_store_allocation: bool,
    tick: int,
    share: ShareResolution,
    resolutions: ActionResolutionBatch,
) -> ShareResolution:
    """Re-arbitrate receiver capacity after same-tick harvest settlement."""
    if share.rows.size == 0:
        return share
    if share.argument_coordinates is not None and np.any(
        np.asarray(share.argument_coordinates, dtype=np.int16) >= 0
    ):
        return _finalize_mixed_parameterized_capacity(
            cfg=cfg,
            entities=entities,
            physiology_gene_start=physiology_gene_start,
            neutralize_store_allocation=neutralize_store_allocation,
            tick=tick,
            share=share,
            resolutions=resolutions,
        )
    proposed_energy = np.asarray(share.amounts, dtype=np.float32)
    proposed_raw = np.asarray(share.resource_amounts, dtype=np.float32)
    safe_targets = np.where(share.valid_target, share.target_indices, 0)

    total_by_target = np.bincount(
        safe_targets,
        weights=np.where(share.valid_target, proposed_energy, 0.0),
        minlength=entities.alive.size,
    ).astype(np.float32)
    energy_capacity = np.maximum(cfg.entities.max_energy - entities.energy, 0.0).astype(
        np.float32
    )
    energy_scale = np.ones(entities.alive.size, dtype=np.float32)
    occupied = total_by_target > 0.0
    energy_scale[occupied] = np.minimum(
        1.0, energy_capacity[occupied] / total_by_target[occupied]
    )
    actual_energy = proposed_energy * energy_scale[safe_targets]

    actual_raw = np.zeros_like(proposed_raw)
    if np.any(proposed_raw > 0.0):
        active = np.flatnonzero(entities.alive).astype(np.int32)
        capacity_active, _ = resource_store_capacity_and_room(
            entities,
            active,
            cfg,
            genotype=entities.genotype[active],
            gene_start=physiology_gene_start,
            neutralize_store_allocation=neutralize_store_allocation,
        )
        capacity = np.zeros_like(entities.resource_store, dtype=np.float64)
        capacity[active] = capacity_active
        stores = np.asarray(entities.resource_store, dtype=np.float64)
        reserve = float(cfg.social.resource_share_reserve_fraction) * capacity[
            share.owner_indices
        ]
        owner_available = np.maximum(stores[share.owner_indices] - reserve, 0.0)
        target_room = np.maximum(capacity[safe_targets] - stores[safe_targets], 0.0)
        bounded = np.minimum(
            proposed_raw.astype(np.float64), np.minimum(owner_available, target_room)
        )
        pair_totals = np.zeros(
            (entities.alive.size, RESOURCE_CHANNELS), dtype=np.float64
        )
        for channel in range(RESOURCE_CHANNELS):
            np.add.at(
                pair_totals[:, channel],
                safe_targets,
                np.where(share.valid_target, bounded[:, channel], 0.0),
            )
        pair_scale = np.ones_like(pair_totals)
        used = pair_totals > 0.0
        room_all = np.maximum(capacity - stores, 0.0)
        pair_scale[used] = np.minimum(1.0, room_all[used] / pair_totals[used])
        actual_raw = (bounded * pair_scale[safe_targets]).astype(np.float32)

    success = share.valid_target & (
        (actual_energy > 1.0e-8) | np.any(actual_raw > 1.0e-8, axis=1)
    )
    resolutions.success[share.rows] = success
    proposed_any = (proposed_energy > 1.0e-8) | np.any(proposed_raw > 1.0e-8, axis=1)
    capacity_failed = share.valid_target & proposed_any & ~success
    resolutions.failure_reason[share.rows[capacity_failed]] = (
        FailureReason.INSUFFICIENT_CAPACITY
    )
    resolutions.resource_delta[share.rows, 0] = -actual_energy
    resolutions.internal_resource_delta[share.rows] = -actual_raw
    relation_updates = build_share_relation_update_plan(
        cfg,
        share.rows,
        share.owner_indices,
        share.target_indices,
        success,
        share.valid_target,
        tick,
    )
    return ShareResolution(
        rows=share.rows,
        owner_indices=share.owner_indices,
        target_indices=share.target_indices,
        amounts=actual_energy.astype(np.float32, copy=False),
        resource_amounts=actual_raw.astype(np.float32, copy=False),
        success=success,
        valid_target=share.valid_target,
        relation_updates=relation_updates,
    )


def _finalize_parameterized_capacity(
    *,
    cfg: SimulationConfig,
    entities: EntityState,
    physiology_gene_start: int,
    neutralize_store_allocation: bool,
    tick: int,
    share: ShareResolution,
    resolutions: ActionResolutionBatch,
) -> ShareResolution:
    """Finalize one parameterized subset using current source/receiver facts."""

    rows = np.asarray(share.rows, dtype=np.int32)
    if share.source_indices is None or share.receiver_indices is None:
        raise ValueError("parameterized share capacity requires physical transfer indices")
    if share.argument_coordinates is None or share.requested_amounts is None:
        raise ValueError("parameterized share capacity requires argument sidecars")
    source = np.asarray(share.source_indices, dtype=np.int32)
    receiver = np.asarray(share.receiver_indices, dtype=np.int32)
    coordinates = np.asarray(share.argument_coordinates, dtype=np.int16)
    requested = np.asarray(share.requested_amounts, dtype=np.float64)
    valid = np.asarray(share.valid_target, dtype=bool)
    count = int(rows.size)
    arrays = (source, receiver, coordinates, requested, valid)
    if any(value.shape != (count,) for value in arrays):
        raise ValueError("parameterized share capacity sidecars must align with rows")
    in_bounds = (
        (source >= 0)
        & (source < entities.alive.size)
        & (receiver >= 0)
        & (receiver < entities.alive.size)
    )
    safe_source = np.where(in_bounds, source, 0).astype(np.int32)
    safe_receiver = np.where(in_bounds, receiver, 0).astype(np.int32)
    valid &= (
        in_bounds
        & entities.alive[safe_source]
        & entities.alive[safe_receiver]
        & (safe_source != safe_receiver)
    )
    actual_energy = np.zeros(count, dtype=np.float64)
    actual_raw = np.zeros((count, RESOURCE_CHANNELS), dtype=np.float64)
    invalid = (~valid) | (coordinates < 0) | (coordinates > RESOURCE_CHANNELS) | (
        ~np.isfinite(requested) | (requested <= 1.0e-8)
    )
    energy_rows = np.flatnonzero(~invalid & (coordinates == 0)).astype(np.int32)
    if energy_rows.size:
        available = np.maximum(entities.energy[safe_source[energy_rows]] - 0.5, 0.0)
        room = np.maximum(
            cfg.entities.max_energy - entities.energy[safe_receiver[energy_rows]], 0.0
        )
        proposed = np.minimum(requested[energy_rows], available)
        source_total = np.bincount(
            safe_source[energy_rows], weights=proposed, minlength=entities.alive.size
        )
        receiver_total = np.bincount(
            safe_receiver[energy_rows], weights=proposed, minlength=entities.alive.size
        )
        source_capacity = np.zeros(entities.alive.size, dtype=np.float64)
        receiver_capacity = np.zeros(entities.alive.size, dtype=np.float64)
        np.maximum.at(source_capacity, safe_source[energy_rows], available)
        np.maximum.at(receiver_capacity, safe_receiver[energy_rows], room)
        source_scale = np.ones(entities.alive.size, dtype=np.float64)
        receiver_scale = np.ones(entities.alive.size, dtype=np.float64)
        used = source_total > 0.0
        source_scale[used] = np.minimum(1.0, source_capacity[used] / source_total[used])
        used = receiver_total > 0.0
        receiver_scale[used] = np.minimum(1.0, receiver_capacity[used] / receiver_total[used])
        actual_energy[energy_rows] = (
            proposed
            * source_scale[safe_source[energy_rows]]
            * receiver_scale[safe_receiver[energy_rows]]
        )

    raw_rows = np.flatnonzero(
        ~invalid & (coordinates >= 1) & (coordinates <= RESOURCE_CHANNELS)
    ).astype(np.int32)
    if raw_rows.size:
        if cfg.social.share_schema != "energy-and-raw-resource-need-balanced-v1":
            invalid[raw_rows] = True
        elif entities.resource_store is None:
            invalid[raw_rows] = True
        else:
            stores = np.asarray(entities.resource_store, dtype=np.float64)
            active = np.flatnonzero(entities.alive).astype(np.int32)
            capacity_active, _ = resource_store_capacity_and_room(
                entities,
                active,
                cfg,
                genotype=entities.genotype[active],
                gene_start=physiology_gene_start,
                neutralize_store_allocation=neutralize_store_allocation,
            )
            capacities = np.zeros_like(stores, dtype=np.float64)
            capacities[active] = capacity_active
            for channel in range(1, RESOURCE_CHANNELS + 1):
                selected = raw_rows[coordinates[raw_rows] == channel]
                if selected.size == 0:
                    continue
                channel_index = channel - 1
                reserve = float(cfg.social.resource_share_reserve_fraction) * capacities[
                    safe_source[selected], channel_index
                ]
                available = np.maximum(
                    stores[safe_source[selected], channel_index] - reserve, 0.0
                )
                room = np.maximum(
                    capacities[safe_receiver[selected], channel_index]
                    - stores[safe_receiver[selected], channel_index],
                    0.0,
                )
                proposed = np.minimum(requested[selected], available)
                source_total = np.bincount(
                    safe_source[selected], weights=proposed, minlength=entities.alive.size
                )
                receiver_total = np.bincount(
                    safe_receiver[selected], weights=proposed, minlength=entities.alive.size
                )
                source_capacity = np.zeros(entities.alive.size, dtype=np.float64)
                receiver_capacity = np.zeros(entities.alive.size, dtype=np.float64)
                np.maximum.at(source_capacity, safe_source[selected], available)
                np.maximum.at(receiver_capacity, safe_receiver[selected], room)
                source_scale = np.ones(entities.alive.size, dtype=np.float64)
                receiver_scale = np.ones(entities.alive.size, dtype=np.float64)
                used = source_total > 0.0
                source_scale[used] = np.minimum(1.0, source_capacity[used] / source_total[used])
                used = receiver_total > 0.0
                receiver_scale[used] = np.minimum(1.0, receiver_capacity[used] / receiver_total[used])
                actual_raw[selected, channel_index] = (
                    proposed
                    * source_scale[safe_source[selected]]
                    * receiver_scale[safe_receiver[selected]]
                )

    success = valid & ~invalid & ((actual_energy > 1.0e-8) | np.any(actual_raw > 1.0e-8, axis=1))
    resolutions.success[rows] = success
    resolutions.failure_reason[rows[~valid]] = FailureReason.INVALID_TARGET
    resolutions.failure_reason[rows[invalid & valid]] = FailureReason.INVALID_ARGUMENT
    capacity_failed = valid & ~invalid & ~success
    resolutions.failure_reason[rows[capacity_failed]] = FailureReason.INSUFFICIENT_CAPACITY
    proposer_sign = np.where(source == share.owner_indices, -1.0, 1.0).astype(np.float32)
    resolutions.resource_delta[rows, 0] = proposer_sign * actual_energy.astype(np.float32)
    resolutions.internal_resource_delta[rows] = proposer_sign[:, None] * actual_raw.astype(np.float32)
    relation_updates = build_share_relation_update_plan(
        cfg,
        rows,
        np.asarray(share.owner_indices, dtype=np.int32),
        np.asarray(share.target_indices, dtype=np.int32),
        success,
        valid,
        tick,
    )
    return ShareResolution(
        rows=rows.copy(),
        owner_indices=np.asarray(share.owner_indices, dtype=np.int32).copy(),
        target_indices=np.asarray(share.target_indices, dtype=np.int32).copy(),
        amounts=actual_energy.astype(np.float32),
        resource_amounts=actual_raw.astype(np.float32),
        success=success,
        valid_target=valid,
        relation_updates=relation_updates,
        source_indices=source.copy(),
        receiver_indices=receiver.copy(),
        argument_coordinates=coordinates.copy(),
        requested_amounts=requested.astype(np.float32),
    )


def _finalize_mixed_parameterized_capacity(
    *,
    cfg: SimulationConfig,
    entities: EntityState,
    physiology_gene_start: int,
    neutralize_store_allocation: bool,
    tick: int,
    share: ShareResolution,
    resolutions: ActionResolutionBatch,
) -> ShareResolution:
    """Finalize legacy and parameterized rows without dropping either route."""

    coords = np.asarray(share.argument_coordinates, dtype=np.int16)
    # Argument sidecars are row-oriented.  Resolver output normally stores
    # one selected coordinate per row; accept a wider sidecar defensively by
    # reducing across its argument width rather than flattening rows.
    parameterized = (
        np.any(coords >= 0, axis=1) if coords.ndim > 1 else coords >= 0
    )
    legacy = ~parameterized
    results: list[ShareResolution] = []
    if np.any(legacy):
        legacy_indices = np.flatnonzero(legacy).astype(np.int32)
        legacy_view = ShareResolution(
            rows=share.rows[legacy_indices],
            owner_indices=share.owner_indices[legacy_indices],
            target_indices=share.target_indices[legacy_indices],
            amounts=share.amounts[legacy_indices],
            resource_amounts=share.resource_amounts[legacy_indices],
            success=share.success[legacy_indices],
            valid_target=share.valid_target[legacy_indices],
            relation_updates=share.relation_updates,
        )
        results.append(
            finalize_share_capacity(
                cfg=cfg,
                entities=entities,
                physiology_gene_start=physiology_gene_start,
                neutralize_store_allocation=neutralize_store_allocation,
                tick=tick,
                share=legacy_view,
                resolutions=resolutions,
            )
        )
    if np.any(parameterized):
        parameter_indices = np.flatnonzero(parameterized).astype(np.int32)
        parameter_view = ShareResolution(
            rows=share.rows[parameter_indices],
            owner_indices=share.owner_indices[parameter_indices],
            target_indices=share.target_indices[parameter_indices],
            amounts=share.amounts[parameter_indices],
            resource_amounts=share.resource_amounts[parameter_indices],
            success=share.success[parameter_indices],
            valid_target=share.valid_target[parameter_indices],
            relation_updates=share.relation_updates,
            source_indices=share.source_indices[parameter_indices],
            receiver_indices=share.receiver_indices[parameter_indices],
            argument_coordinates=share.argument_coordinates[parameter_indices],
            requested_amounts=share.requested_amounts[parameter_indices],
        )
        results.append(
            _finalize_parameterized_capacity(
                cfg=cfg,
                entities=entities,
                physiology_gene_start=physiology_gene_start,
                neutralize_store_allocation=neutralize_store_allocation,
                tick=tick,
                share=parameter_view,
                resolutions=resolutions,
            )
        )
    order = np.argsort(np.asarray(share.rows, dtype=np.int32))
    row_to_result: dict[int, tuple[ShareResolution, int]] = {}
    for result in results:
        for index, row in enumerate(result.rows.tolist()):
            row_to_result[int(row)] = (result, index)
    rows = np.asarray(share.rows, dtype=np.int32)[order]
    owners = np.asarray(share.owner_indices, dtype=np.int32)[order]
    targets = np.asarray(share.target_indices, dtype=np.int32)[order]
    amounts = np.zeros(rows.size, dtype=np.float32)
    resource_amounts = np.zeros((rows.size, RESOURCE_CHANNELS), dtype=np.float32)
    success = np.asarray(resolutions.success[rows], dtype=bool)
    valid = np.asarray(share.valid_target, dtype=bool)[order]
    source = np.asarray(share.source_indices, dtype=np.int32)[order]
    receiver = np.asarray(share.receiver_indices, dtype=np.int32)[order]
    arguments = np.asarray(share.argument_coordinates, dtype=np.int16)[order]
    requested = np.asarray(share.requested_amounts, dtype=np.float32)[order]
    for index, row in enumerate(rows.tolist()):
        result, source_index = row_to_result[int(row)]
        amounts[index] = result.amounts[source_index]
        resource_amounts[index] = result.resource_amounts[source_index]
        if result.source_indices is not None:
            source[index] = result.source_indices[source_index]
            receiver[index] = result.receiver_indices[source_index]
    relation_updates = build_share_relation_update_plan(
        cfg, rows, owners, targets, success, valid, tick
    )
    return ShareResolution(
        rows=rows,
        owner_indices=owners,
        target_indices=targets,
        amounts=amounts,
        resource_amounts=resource_amounts,
        success=success,
        valid_target=valid,
        relation_updates=relation_updates,
        source_indices=source,
        receiver_indices=receiver,
        argument_coordinates=arguments,
        requested_amounts=requested,
    )


def commit_shares(
    *,
    entities: EntityState,
    social: SocialSystem,
    social_connections_enabled: bool,
    share: ShareResolution,
) -> tuple[float, np.ndarray]:
    """Apply one capacity-resolved energy/raw share plan."""
    if share.rows.size == 0:
        if social_connections_enabled:
            social.settle_interest_feedback(int(share.relation_updates.tick))
        return 0.0, np.zeros(RESOURCE_CHANNELS, dtype=np.float64)
    owners = np.asarray(share.owner_indices, dtype=np.int32)
    targets = np.asarray(share.target_indices, dtype=np.int32)
    if owners.shape != share.rows.shape or targets.shape != share.rows.shape:
        raise ValueError("share owner/target indices must align with rows")
    if share.source_indices is None and share.receiver_indices is None:
        source = owners
        receiver = targets
    elif share.source_indices is not None and share.receiver_indices is not None:
        source = np.asarray(share.source_indices, dtype=np.int32)
        receiver = np.asarray(share.receiver_indices, dtype=np.int32)
        if source.shape != share.rows.shape or receiver.shape != share.rows.shape:
            raise ValueError("share physical transfer indices must align with rows")
    else:
        raise ValueError("share physical transfer indices must be supplied together")
    in_bounds = (
        (source >= 0)
        & (source < entities.alive.size)
        & (receiver >= 0)
        & (receiver < entities.alive.size)
    )
    safe_source = np.where(in_bounds, source, 0).astype(np.int32)
    safe_receiver = np.where(in_bounds, receiver, 0).astype(np.int32)
    physical_valid = (
        np.asarray(share.success, dtype=bool)
        & np.asarray(share.valid_target, dtype=bool)
        & in_bounds
        & entities.alive[safe_source]
        & entities.alive[safe_receiver]
        & (safe_source != safe_receiver)
    )
    committed_energy = physical_valid & (np.asarray(share.amounts, dtype=np.float32) > 1.0e-8)
    if np.any(committed_energy):
        source_rows = safe_source[committed_energy]
        receiver_rows = safe_receiver[committed_energy]
        amounts = share.amounts[committed_energy]
        np.add.at(entities.energy, source_rows, -amounts)
        np.add.at(entities.energy, receiver_rows, amounts)
        np.add.at(entities.shared_energy_received_total, receiver_rows, amounts)

    committed_raw = (
        physical_valid[:, None]
        & (share.resource_amounts > 1.0e-8)
    )
    raw_totals = np.zeros(RESOURCE_CHANNELS, dtype=np.float64)
    if np.any(committed_raw):
        for channel in range(RESOURCE_CHANNELS):
            selected = committed_raw[:, channel]
            if not np.any(selected):
                continue
            source_rows = safe_source[selected]
            receiver_rows = safe_receiver[selected]
            amounts = share.resource_amounts[selected, channel]
            np.add.at(entities.resource_store[:, channel], source_rows, -amounts)
            np.add.at(entities.resource_store[:, channel], receiver_rows, amounts)
            raw_totals[channel] = float(np.asarray(amounts, dtype=np.float64).sum())
        entities.resource_store[:] = np.maximum(entities.resource_store, 0.0)
    if social_connections_enabled:
        social.apply_relation_updates(share.relation_updates)
        social.record_material_interest_feedback(
            safe_source,
            safe_receiver,
            share.amounts,
            share.resource_amounts,
            physical_valid,
            int(share.relation_updates.tick),
        )
        social.settle_interest_feedback(int(share.relation_updates.tick))
    energy_total = float(
        np.asarray(share.amounts[committed_energy], dtype=np.float64).sum()
    )
    return energy_total, raw_totals


__all__ = ["commit_shares", "finalize_share_capacity"]
