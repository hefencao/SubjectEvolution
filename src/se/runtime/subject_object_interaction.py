"""Low-semantic Subject/Object interaction ownership seam (ENV-E2).

ENV-E2 deliberately does not add policy actions.  An external/controller owner may
submit explicit contact / transfer / deposit intents to this runtime seam.  Material
moved into ``EntityState.resource_store`` is the carried state; the existing load
burden therefore remains authoritative for carrying cost during later movement.

The resolver is synchronous over one immutable pre-settlement snapshot.  Competing
requests are proportionally scaled by source stock, subject store room, and subject
energy budgets so intent/list ordering is not world semantics.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any

import numpy as np

from ..cfg import SimulationConfig
from .load_burden import resource_load_enabled


SUBJECT_OBJECT_INTERACTION_SCHEMA = "conservative-contact-transfer-deposit-v1"


class SubjectObjectInteractionKind(IntEnum):
    CONTACT = 0
    TRANSFER = 1  # object material -> subject resource_store
    DEPOSIT = 2   # subject resource_store -> object material


class SubjectObjectInteractionFailure(IntEnum):
    NONE = 0
    INVALID_SUBJECT = 1
    INVALID_OBJECT = 2
    OUT_OF_CONTACT_RANGE = 3
    INVALID_MATERIAL_CHANNEL = 4
    INVALID_AMOUNT = 5
    NO_SOURCE_MATERIAL = 6
    NO_STORE_ROOM = 7
    INSUFFICIENT_ENERGY = 8
    DISABLED = 9
    OBJECT_NOT_DETECTED = 10
    CONTESTED_ACCESS_LOST = 11
    PHYSICALLY_INACCESSIBLE = 12


@dataclass(frozen=True)
class SubjectObjectInteractionIntentBatch:
    intent_id: np.ndarray
    subject_index: np.ndarray
    subject_id: np.ndarray
    object_id: np.ndarray
    kind: np.ndarray
    material_channel: np.ndarray
    requested_amount: np.ndarray
    submit_tick: int

    @property
    def size(self) -> int:
        return int(self.intent_id.size)


@dataclass(frozen=True)
class SubjectObjectInteractionResolutionBatch:
    intent_id: np.ndarray
    success: np.ndarray
    failure_reason: np.ndarray
    settled_amount: np.ndarray
    subject_store_delta: np.ndarray
    object_material_delta: np.ndarray
    energy_cost: np.ndarray
    requester_integrity_damage: np.ndarray
    conditioning_custody_event_id: np.ndarray
    conditioning_custody_event_tick: np.ndarray
    conditioning_actor_entity_id: np.ndarray
    conditioning_actor_subject_id: np.ndarray
    conditioning_carrier_entity_id: np.ndarray
    settle_tick: int


@dataclass
class SubjectObjectInteractionSystem:
    schema: str
    contact_radius: float
    energy_cost_per_material_unit: float
    carry_movement_burden_enabled: bool
    settlements: int
    contact_attempts: int
    contact_successes: int
    transfer_attempts: int
    transfer_successes: int
    deposit_attempts: int
    deposit_successes: int
    material_object_to_subject: np.ndarray
    material_subject_to_object: np.ndarray
    energy_cost_total: float
    conservation_roundoff_total: float
    explicit_staging_settlements: int
    endogenous_subject_settlements: int
    rejected_by_reason: np.ndarray

    @classmethod
    def from_config(cls, cfg: SimulationConfig) -> "SubjectObjectInteractionSystem":
        return cls(
            schema=str(cfg.environment.environment_subject_object_interaction_schema),
            contact_radius=float(cfg.environment.environment_subject_object_contact_radius),
            energy_cost_per_material_unit=float(
                cfg.environment.environment_subject_object_energy_cost_per_material_unit
            ),
            carry_movement_burden_enabled=bool(resource_load_enabled(cfg)),
            settlements=0,
            contact_attempts=0,
            contact_successes=0,
            transfer_attempts=0,
            transfer_successes=0,
            deposit_attempts=0,
            deposit_successes=0,
            material_object_to_subject=np.zeros(4, dtype=np.float64),
            material_subject_to_object=np.zeros(4, dtype=np.float64),
            energy_cost_total=0.0,
            conservation_roundoff_total=0.0,
            explicit_staging_settlements=0,
            endogenous_subject_settlements=0,
            rejected_by_reason=np.zeros(len(SubjectObjectInteractionFailure), dtype=np.int64),
        )

    @property
    def enabled(self) -> bool:
        return self.schema == SUBJECT_OBJECT_INTERACTION_SCHEMA

    def clone(self) -> "SubjectObjectInteractionSystem":
        return SubjectObjectInteractionSystem.restore_state(self.snapshot_state())

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "contact_radius": float(self.contact_radius),
            "energy_cost_per_material_unit": float(self.energy_cost_per_material_unit),
            "carry_movement_burden_enabled": bool(self.carry_movement_burden_enabled),
            "settlements": int(self.settlements),
            "contact_attempts": int(self.contact_attempts),
            "contact_successes": int(self.contact_successes),
            "transfer_attempts": int(self.transfer_attempts),
            "transfer_successes": int(self.transfer_successes),
            "deposit_attempts": int(self.deposit_attempts),
            "deposit_successes": int(self.deposit_successes),
            "material_object_to_subject": self.material_object_to_subject.copy(),
            "material_subject_to_object": self.material_subject_to_object.copy(),
            "energy_cost_total": float(self.energy_cost_total),
            "conservation_roundoff_total": float(self.conservation_roundoff_total),
            "explicit_staging_settlements": int(self.explicit_staging_settlements),
            "endogenous_subject_settlements": int(self.endogenous_subject_settlements),
            "rejected_by_reason": self.rejected_by_reason.copy(),
        }

    @classmethod
    def restore_state(cls, payload: dict[str, Any]) -> "SubjectObjectInteractionSystem":
        return cls(
            schema=str(payload["schema"]),
            contact_radius=float(payload["contact_radius"]),
            energy_cost_per_material_unit=float(payload["energy_cost_per_material_unit"]),
            carry_movement_burden_enabled=bool(payload.get("carry_movement_burden_enabled", False)),
            settlements=int(payload.get("settlements", 0)),
            contact_attempts=int(payload.get("contact_attempts", 0)),
            contact_successes=int(payload.get("contact_successes", 0)),
            transfer_attempts=int(payload.get("transfer_attempts", 0)),
            transfer_successes=int(payload.get("transfer_successes", 0)),
            deposit_attempts=int(payload.get("deposit_attempts", 0)),
            deposit_successes=int(payload.get("deposit_successes", 0)),
            material_object_to_subject=np.asarray(
                payload.get("material_object_to_subject", np.zeros(4)), dtype=np.float64
            ).copy(),
            material_subject_to_object=np.asarray(
                payload.get("material_subject_to_object", np.zeros(4)), dtype=np.float64
            ).copy(),
            energy_cost_total=float(payload.get("energy_cost_total", 0.0)),
            conservation_roundoff_total=float(payload.get("conservation_roundoff_total", 0.0)),
            explicit_staging_settlements=int(payload.get("explicit_staging_settlements", 0)),
            endogenous_subject_settlements=int(payload.get("endogenous_subject_settlements", 0)),
            rejected_by_reason=_restore_failure_counts(payload.get("rejected_by_reason")),
        )

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "enabled": self.enabled,
            "ownership": "runtime-explicit-intent-resolution-v1",
            "policy_consumer": False,
            "subject_graph_consumer": False,
            "environment_observation_required_for_submission": False,
            "contact_radius": float(self.contact_radius),
            "energy_cost_per_material_unit": float(self.energy_cost_per_material_unit),
            "carry_state_owner": "EntityState.resource_store",  # legacy audit alias: material carry only
            "material_carry_state_owner": "EntityState.resource_store",
            "identity_preserving_object_custody_owner": "EnvironmentObjectStore.carrier_entity_id+custody_mode",
            "social_ownership_world_truth": False,
            "carry_movement_burden_owner_if_enabled": "runtime.load_burden",
            "carry_movement_burden_enabled": bool(self.carry_movement_burden_enabled),
            "settlement": "synchronous-prestate-multiconstraint-scaling-v1",
            "settlements": int(self.settlements),
            "contact_attempts": int(self.contact_attempts),
            "contact_successes": int(self.contact_successes),
            "transfer_attempts": int(self.transfer_attempts),
            "transfer_successes": int(self.transfer_successes),
            "deposit_attempts": int(self.deposit_attempts),
            "deposit_successes": int(self.deposit_successes),
            "material_object_to_subject": self.material_object_to_subject.tolist(),
            "material_subject_to_object": self.material_subject_to_object.tolist(),
            "energy_cost_total": float(self.energy_cost_total),
            "conservation_roundoff_total": float(self.conservation_roundoff_total),
            "explicit_staging_settlements": int(self.explicit_staging_settlements),
            "endogenous_subject_settlements": int(self.endogenous_subject_settlements),
            "rejected_by_reason": {
                reason.name.lower(): int(self.rejected_by_reason[int(reason)])
                for reason in SubjectObjectInteractionFailure
            },
            "population_feedback": False,
            "alive_target_feedback": False,
            "lineage_feedback": False,
            "group_feedback": False,
            "outcome_feedback": False,
            "formal_environment_plurality_audit_authorized": False,
        }



def _restore_failure_counts(value: Any) -> np.ndarray:
    result = np.zeros(len(SubjectObjectInteractionFailure), dtype=np.int64)
    if value is None:
        return result
    source = np.asarray(value, dtype=np.int64).reshape(-1)
    result[: min(result.size, source.size)] = source[: min(result.size, source.size)]
    return result

def build_subject_object_interaction_intents(
    *,
    entity_ids: np.ndarray,
    subject_indices: np.ndarray,
    object_ids: np.ndarray,
    kinds: np.ndarray,
    material_channels: np.ndarray,
    requested_amounts: np.ndarray,
    tick: int,
) -> SubjectObjectInteractionIntentBatch:
    rows = np.asarray(subject_indices, dtype=np.int32)
    objects = np.asarray(object_ids, dtype=np.uint64)
    kind = np.asarray(kinds, dtype=np.int16)
    channel = np.asarray(material_channels, dtype=np.int16)
    amount = np.asarray(requested_amounts, dtype=np.float32)
    size = int(rows.size)
    for name, value in (
        ("object_ids", objects),
        ("kinds", kind),
        ("material_channels", channel),
        ("requested_amounts", amount),
    ):
        if value.shape != (size,):
            raise ValueError(f"{name} must align with subject_indices")
    stable = np.zeros(size, dtype=np.uint64)
    valid_rows = (rows >= 0) & (rows < entity_ids.size)
    stable[valid_rows] = np.asarray(entity_ids[rows[valid_rows]], dtype=np.uint64)
    tick_bits = np.uint64((int(tick) << 32) & 0xFFFFFFFFFFFFFFFF)
    ordinal = np.arange(size, dtype=np.uint64) + np.uint64(1)
    return SubjectObjectInteractionIntentBatch(
        intent_id=stable ^ objects ^ tick_bits ^ ordinal,
        subject_index=rows.copy(),
        subject_id=stable,
        object_id=objects.copy(),
        kind=kind.copy(),
        material_channel=channel.copy(),
        requested_amount=amount.copy(),
        submit_tick=int(tick),
    )


def _periodic_axis_delta(a: np.ndarray, b: np.ndarray, extent: float, periodic: bool) -> np.ndarray:
    delta = np.abs(np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64))
    if periodic:
        delta = np.minimum(delta, float(extent) - delta)
    return delta


def _group_scale(keys: list[tuple[int, int]], amounts: np.ndarray, capacities: dict[tuple[int, int], float]) -> np.ndarray:
    requested: dict[tuple[int, int], float] = {}
    for key, amount in zip(keys, amounts.tolist(), strict=True):
        requested[key] = requested.get(key, 0.0) + float(amount)
    scales = np.ones(amounts.size, dtype=np.float64)
    for i, key in enumerate(keys):
        demand = requested[key]
        capacity = max(float(capacities.get(key, 0.0)), 0.0)
        if demand > 0.0:
            scales[i] = min(1.0, capacity / demand)
    return scales


def settle_subject_object_interactions(
    *,
    cfg: SimulationConfig,
    system: SubjectObjectInteractionSystem,
    entities: Any,
    object_store: Any,
    intents: SubjectObjectInteractionIntentBatch,
    subject_store_room: np.ndarray,
    tick: int,
    origin: str = "explicit-staging",
    custody_system: Any | None = None,
) -> SubjectObjectInteractionResolutionBatch:
    n = intents.size
    success = np.zeros(n, dtype=bool)
    reason = np.full(n, int(SubjectObjectInteractionFailure.NONE), dtype=np.uint8)
    settled = np.zeros(n, dtype=np.float64)
    subject_delta = np.zeros((n, 4), dtype=np.float64)
    object_delta = np.zeros((n, 4), dtype=np.float64)
    energy_cost = np.zeros(n, dtype=np.float64)
    requester_integrity_damage = np.zeros(n, dtype=np.float64)
    conditioning_event_id = np.zeros(n, dtype=np.uint64)
    conditioning_event_tick = np.full(n, -1, dtype=np.int64)
    conditioning_actor_entity_id = np.zeros(n, dtype=np.uint64)
    conditioning_actor_subject_id = np.zeros(n, dtype=np.uint64)
    conditioning_carrier_entity_id = np.zeros(n, dtype=np.uint64)
    if not system.enabled:
        reason.fill(int(SubjectObjectInteractionFailure.DISABLED))
        return SubjectObjectInteractionResolutionBatch(
            intents.intent_id.copy(), success, reason, settled.astype(np.float32),
            subject_delta.astype(np.float32), object_delta.astype(np.float32),
            energy_cost.astype(np.float32), requester_integrity_damage.astype(np.float32),
            conditioning_event_id.copy(), conditioning_event_tick.copy(),
            conditioning_actor_entity_id.copy(), conditioning_actor_subject_id.copy(),
            conditioning_carrier_entity_id.copy(), int(tick)
        )
    if int(intents.submit_tick) > int(tick):
        raise ValueError("subject-object interaction intents cannot be submitted from the future")

    rows = np.asarray(intents.subject_index, dtype=np.int32)
    subject_valid = (rows >= 0) & (rows < entities.alive.size)
    subject_valid &= np.where(subject_valid, entities.alive[np.clip(rows, 0, entities.alive.size - 1)], False)
    subject_valid &= np.where(
        subject_valid,
        entities.entity_id[np.clip(rows, 0, entities.entity_id.size - 1)] == intents.subject_id,
        False,
    )
    reason[~subject_valid] = int(SubjectObjectInteractionFailure.INVALID_SUBJECT)

    object_pos = np.searchsorted(object_store.object_id, intents.object_id)
    object_valid = (object_pos >= 0) & (object_pos < object_store.count)
    object_valid &= np.where(
        object_valid,
        object_store.object_id[np.clip(object_pos, 0, max(object_store.count - 1, 0))] == intents.object_id if object_store.count else False,
        False,
    )
    reason[subject_valid & ~object_valid] = int(SubjectObjectInteractionFailure.INVALID_OBJECT)

    structurally_valid = subject_valid & object_valid
    clipped_rows = np.clip(rows, 0, max(entities.alive.size - 1, 0))
    clipped_objects = np.clip(object_pos, 0, max(object_store.count - 1, 0))
    dx = _periodic_axis_delta(
        entities.x[clipped_rows], object_store.x[clipped_objects], cfg.world.width, cfg.world.periodic
    ) if n and object_store.count else np.full(n, np.inf)
    dy = _periodic_axis_delta(
        entities.y[clipped_rows], object_store.y[clipped_objects], cfg.world.height, cfg.world.periodic
    ) if n and object_store.count else np.full(n, np.inf)
    in_contact = np.hypot(dx, dy) <= float(system.contact_radius) + 1e-12
    reason[structurally_valid & ~in_contact] = int(SubjectObjectInteractionFailure.OUT_OF_CONTACT_RANGE)

    custody_access = structurally_valid & in_contact
    if custody_system is not None and custody_system.enabled and object_store.count:
        carrier_ids = np.asarray(object_store.carrier_entity_id[clipped_objects], dtype=np.uint64)
        modes = np.asarray(object_store.custody_mode[clipped_objects], dtype=np.uint8)
        id_to_row = {int(eid): i for i, eid in enumerate(np.asarray(entities.entity_id).tolist()) if int(eid) > 0}
        for i in np.flatnonzero(custody_access & (carrier_ids != 0)).tolist():
            if int(carrier_ids[i]) == int(intents.subject_id[i]):
                continue
            conditioning_carrier_entity_id[i] = np.uint64(carrier_ids[i])
            object_i = int(clipped_objects[i])
            conditioning_event_id[i] = np.uint64(object_store.custody_source_event_id[object_i])
            conditioning_event_tick[i] = np.int64(object_store.custody_source_event_tick[object_i])
            conditioning_actor_entity_id[i] = np.uint64(
                object_store.custody_source_actor_entity_id[object_i]
            )
            conditioning_actor_subject_id[i] = np.uint64(
                object_store.custody_source_actor_subject_id[object_i]
            )
            carrier_row = id_to_row.get(int(carrier_ids[i]))
            if carrier_row is None:
                reason[i] = int(SubjectObjectInteractionFailure.PHYSICALLY_INACCESSIBLE)
                custody_access[i] = False
                continue
            if not custody_system.contested_enabled:
                if int(modes[i]) == 2:
                    reason[i] = int(SubjectObjectInteractionFailure.PHYSICALLY_INACCESSIBLE)
                    custody_access[i] = False
                continue
            result = custody_system.contested_access(
                cfg=cfg, entities=entities, actor_row=int(clipped_rows[i]), carrier_row=int(carrier_row),
                object_id=int(intents.object_id[i]), mode=int(modes[i]), tick=int(tick),
            )
            if not result.detected:
                reason[i] = int(SubjectObjectInteractionFailure.OBJECT_NOT_DETECTED)
                custody_access[i] = False
            elif not result.allowed:
                reason[i] = int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)
                requester_integrity_damage[i] = custody_system.settle_contested_failure_consequence(
                    entities=entities, actor_row=int(clipped_rows[i])
                )
                custody_access[i] = False

    kinds = np.asarray(intents.kind, dtype=np.int16)
    contacts = kinds == int(SubjectObjectInteractionKind.CONTACT)
    transfers = kinds == int(SubjectObjectInteractionKind.TRANSFER)
    deposits = kinds == int(SubjectObjectInteractionKind.DEPOSIT)
    known_kind = contacts | transfers | deposits
    reason[custody_access & ~known_kind] = int(SubjectObjectInteractionFailure.INVALID_AMOUNT)
    channels = np.asarray(intents.material_channel, dtype=np.int16)
    channel_valid = (channels >= 0) & (channels < 4)
    material_kind = transfers | deposits
    reason[custody_access & material_kind & ~channel_valid] = int(
        SubjectObjectInteractionFailure.INVALID_MATERIAL_CHANNEL
    )
    amounts = np.asarray(intents.requested_amount, dtype=np.float64)
    amount_valid = np.isfinite(amounts) & (amounts > 0.0)
    reason[custody_access & material_kind & channel_valid & ~amount_valid] = int(
        SubjectObjectInteractionFailure.INVALID_AMOUNT
    )

    contact_ok = custody_access & contacts
    success[contact_ok] = True
    material_ok = custody_access & material_kind & channel_valid & amount_valid
    idx = np.flatnonzero(material_ok)
    if idx.size:
        request = amounts[idx]
        local_scale = np.ones(idx.size, dtype=np.float64)
        transfer_local = transfers[idx]
        deposit_local = deposits[idx]
        # Object source stock for transfer requests.
        if np.any(transfer_local):
            tidx = np.flatnonzero(transfer_local)
            keys = [(int(clipped_objects[idx[j]]), int(channels[idx[j]])) for j in tidx]
            caps = {key: float(object_store.material_state[key]) for key in set(keys)}
            local_scale[tidx] = np.minimum(local_scale[tidx], _group_scale(keys, request[tidx], caps))
            # Subject store destination room is also shared among competing requests.
            room_keys = [(int(clipped_rows[idx[j]]), int(channels[idx[j]])) for j in tidx]
            room_caps = {
                key: float(subject_store_room[key]) for key in set(room_keys)
            }
            local_scale[tidx] = np.minimum(
                local_scale[tidx], _group_scale(room_keys, request[tidx], room_caps)
            )
        # Subject source stock for deposit requests.
        if np.any(deposit_local):
            didx = np.flatnonzero(deposit_local)
            keys = [(int(clipped_rows[idx[j]]), int(channels[idx[j]])) for j in didx]
            caps = {key: float(entities.resource_store[key]) for key in set(keys)}
            local_scale[didx] = np.minimum(local_scale[didx], _group_scale(keys, request[didx], caps))

        allowed = request * local_scale
        # Physical interaction energy is a per-unit debit.  Multiple intents by one
        # subject share the same pre-settlement budget proportionally.
        energy_per = float(system.energy_cost_per_material_unit)
        if energy_per > 0.0:
            energy_scale = np.ones(idx.size, dtype=np.float64)
            by_subject: dict[int, list[int]] = {}
            for j, global_i in enumerate(idx.tolist()):
                by_subject.setdefault(int(clipped_rows[global_i]), []).append(j)
            for subject, js in by_subject.items():
                required = float(np.sum(allowed[js], dtype=np.float64) * energy_per)
                available = max(float(entities.energy[subject]), 0.0)
                if required > 0.0:
                    scale = min(1.0, available / required)
                    energy_scale[js] = scale
            allowed *= energy_scale

        settled[idx] = allowed
        for local_j, global_i in enumerate(idx.tolist()):
            amount = float(allowed[local_j])
            row = int(clipped_rows[global_i])
            obj = int(clipped_objects[global_i])
            ch = int(channels[global_i])
            if amount <= 1e-12:
                if transfers[global_i]:
                    if float(object_store.material_state[obj, ch]) <= 1e-12:
                        reason[global_i] = int(SubjectObjectInteractionFailure.NO_SOURCE_MATERIAL)
                    elif float(subject_store_room[row, ch]) <= 1e-12:
                        reason[global_i] = int(SubjectObjectInteractionFailure.NO_STORE_ROOM)
                    else:
                        reason[global_i] = int(SubjectObjectInteractionFailure.INSUFFICIENT_ENERGY)
                else:
                    if float(entities.resource_store[row, ch]) <= 1e-12:
                        reason[global_i] = int(SubjectObjectInteractionFailure.NO_SOURCE_MATERIAL)
                    else:
                        reason[global_i] = int(SubjectObjectInteractionFailure.INSUFFICIENT_ENERGY)
                continue
            success[global_i] = True
            if transfers[global_i]:
                object_delta[global_i, ch] -= amount
                subject_delta[global_i, ch] += amount
            else:
                object_delta[global_i, ch] += amount
                subject_delta[global_i, ch] -= amount
            energy_cost[global_i] = amount * energy_per

    before_total = float(object_store.material_state.sum(dtype=np.float64)) + float(
        entities.resource_store.sum(dtype=np.float64)
    )
    if n:
        # Apply per-object deltas synchronously.
        for obj in np.unique(clipped_objects[success & material_kind]):
            rows_for_obj = success & material_kind & (clipped_objects == obj)
            object_store.material_state[int(obj)] = (
                np.asarray(object_store.material_state[int(obj)], dtype=np.float64)
                + object_delta[rows_for_obj].sum(axis=0, dtype=np.float64)
            ).astype(np.float32)
        for row in np.unique(clipped_rows[success & material_kind]):
            rows_for_subject = success & material_kind & (clipped_rows == row)
            entities.resource_store[int(row)] = (
                np.asarray(entities.resource_store[int(row)], dtype=np.float64)
                + subject_delta[rows_for_subject].sum(axis=0, dtype=np.float64)
            ).astype(np.float32)
            entities.energy[int(row)] = np.float32(
                max(float(entities.energy[int(row)]) - float(energy_cost[rows_for_subject].sum()), 0.0)
            )
    if np.any(object_store.material_state < -1e-6) or np.any(entities.resource_store < -1e-6):
        raise RuntimeError("ENV-E2 settlement produced negative material")
    object_store.material_state[:] = np.maximum(object_store.material_state, 0.0)
    entities.resource_store[:] = np.maximum(entities.resource_store, 0.0)
    after_total = float(object_store.material_state.sum(dtype=np.float64)) + float(
        entities.resource_store.sum(dtype=np.float64)
    )
    requested_net = float(object_delta.sum(dtype=np.float64) + subject_delta.sum(dtype=np.float64))
    roundoff = (after_total - before_total) - requested_net

    system.settlements += 1
    if origin == "explicit-staging":
        system.explicit_staging_settlements += 1
    elif origin == "subject-intent-owner":
        system.endogenous_subject_settlements += 1
    else:
        raise ValueError(f"unknown subject-object interaction origin: {origin}")
    system.contact_attempts += int(np.count_nonzero(contacts))
    system.contact_successes += int(np.count_nonzero(success & contacts))
    system.transfer_attempts += int(np.count_nonzero(transfers))
    system.transfer_successes += int(np.count_nonzero(success & transfers))
    system.deposit_attempts += int(np.count_nonzero(deposits))
    system.deposit_successes += int(np.count_nonzero(success & deposits))
    for ch in range(4):
        system.material_object_to_subject[ch] += float(
            np.sum(settled[success & transfers & (channels == ch)], dtype=np.float64)
        )
        system.material_subject_to_object[ch] += float(
            np.sum(settled[success & deposits & (channels == ch)], dtype=np.float64)
        )
    system.energy_cost_total += float(np.sum(energy_cost, dtype=np.float64))
    system.conservation_roundoff_total += float(roundoff)
    for failure in SubjectObjectInteractionFailure:
        if failure is SubjectObjectInteractionFailure.NONE:
            continue
        system.rejected_by_reason[int(failure)] += int(np.count_nonzero(reason == int(failure)))

    return SubjectObjectInteractionResolutionBatch(
        intent_id=intents.intent_id.copy(),
        success=success,
        failure_reason=reason,
        settled_amount=settled.astype(np.float32),
        subject_store_delta=subject_delta.astype(np.float32),
        object_material_delta=object_delta.astype(np.float32),
        energy_cost=energy_cost.astype(np.float32),
        requester_integrity_damage=requester_integrity_damage.astype(np.float32),
        conditioning_custody_event_id=conditioning_event_id.copy(),
        conditioning_custody_event_tick=conditioning_event_tick.copy(),
        conditioning_actor_entity_id=conditioning_actor_entity_id.copy(),
        conditioning_actor_subject_id=conditioning_actor_subject_id.copy(),
        conditioning_carrier_entity_id=conditioning_carrier_entity_id.copy(),
        settle_tick=int(tick),
    )


__all__ = [
    "SUBJECT_OBJECT_INTERACTION_SCHEMA",
    "SubjectObjectInteractionFailure",
    "SubjectObjectInteractionIntentBatch",
    "SubjectObjectInteractionKind",
    "SubjectObjectInteractionResolutionBatch",
    "SubjectObjectInteractionSystem",
    "build_subject_object_interaction_intents",
    "settle_subject_object_interactions",
]
