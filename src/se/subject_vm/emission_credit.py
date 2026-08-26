"""Emission-local credit carrier (SUBJECT-NN-E3).

At candidate-emission time the runtime can capture a step-local eligibility
snapshot keyed by (tick, cognition_ordinal, row) together with the structural
token ports that produced the emission.  Write-back applies an objective
score to exactly one captured carrier via its net eligibility deltas;
nothing here defines learning policy, reward or usefulness.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import (
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
)

SUBJECT_VM_EMISSION_CREDIT_SCHEMA = "se-subject-vm-emission-credit-carrier-v2"

# The carrier arrays are either already row-selected (``positional``) or are
# full-capacity arrays addressed by ``rows`` (``indexed``).  This must be an
# explicit call-site contract: inferring the convention from the first
# dimension is ambiguous whenever the selected subset happens to have the
# same size as the full carrier array.
SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL = "positional"
SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED = "indexed"
_ROW_CONVENTIONS = frozenset(
    {
        SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL,
        SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    }
)


@dataclass(frozen=True)
class SubjectVMEmissionCreditSnapshotBatch:
    """One captured emission step; exact binding target for delayed evidence."""

    schema: str
    row_convention: str
    tick: int
    rows: np.ndarray
    cognition_ordinals: np.ndarray
    net_node_eligibility: np.ndarray
    net_node_eligibility_fast: np.ndarray
    net_edge_eligibility_gate: np.ndarray
    structural_token_ports: np.ndarray

    @property
    def size(self) -> int:
        return int(np.asarray(self.rows).size)

    def normalized(self) -> "SubjectVMEmissionCreditSnapshotBatch":
        rows = np.asarray(self.rows, dtype=np.int32)
        count = rows.size
        if self.schema != SUBJECT_VM_EMISSION_CREDIT_SCHEMA:
            raise ValueError("unsupported subject_vm emission credit schema")
        if self.row_convention not in _ROW_CONVENTIONS:
            raise ValueError("unsupported emission credit row convention")
        if (
            rows.ndim != 1
            or np.unique(rows).size != count
            or np.any(rows < 0)
        ):
            raise ValueError("emission credit snapshot rows must be unique and non-negative")
        ordinals = np.asarray(self.cognition_ordinals, dtype=np.int32)
        if ordinals.shape != (count,) or np.any(ordinals <= 0):
            raise ValueError("emission credit cognition ordinals must align and be positive")
        net_node = np.asarray(self.net_node_eligibility, dtype=np.float32)
        net_fast = np.asarray(self.net_node_eligibility_fast, dtype=np.float32)
        net_edge = np.asarray(self.net_edge_eligibility_gate, dtype=np.float32)
        ports = np.asarray(self.structural_token_ports, dtype=np.int16)
        if net_node.ndim != 2 or net_node.shape[0] != count:
            raise ValueError("emission credit node nets must be (rows, nodes)")
        if net_fast.shape != net_node.shape or np.any(~np.isfinite(net_node)) or np.any(~np.isfinite(net_fast)):
            raise ValueError("emission credit node nets must align and be finite")
        if net_edge.shape[0] != count or np.any(~np.isfinite(net_edge)):
            raise ValueError("emission credit edge nets must align with rows")
        if ports.shape[0] != count or np.any(ports < -1):
            raise ValueError("emission credit structural ports must align")
        return SubjectVMEmissionCreditSnapshotBatch(
            schema=self.schema,
            row_convention=self.row_convention,
            tick=int(self.tick),
            rows=rows.copy(),
            cognition_ordinals=ordinals.copy(),
            net_node_eligibility=net_node.copy(),
            net_node_eligibility_fast=net_fast.copy(),
            net_edge_eligibility_gate=net_edge.copy(),
            structural_token_ports=ports.copy(),
        )

    def key(self, index: int) -> tuple[int, int, int]:
        return (
            int(self.tick),
            int(self.cognition_ordinals[index]),
            int(self.rows[index]),
        )

    def snapshot_state(self) -> dict[str, object]:
        """Return an immutable structural snapshot for lifecycle checkpoints."""

        normalized = self.normalized()
        return {
            "schema": normalized.schema,
            "row_convention": normalized.row_convention,
            "tick": int(normalized.tick),
            "rows": normalized.rows.copy(),
            "cognition_ordinals": normalized.cognition_ordinals.copy(),
            "net_node_eligibility": normalized.net_node_eligibility.copy(),
            "net_node_eligibility_fast": normalized.net_node_eligibility_fast.copy(),
            "net_edge_eligibility_gate": normalized.net_edge_eligibility_gate.copy(),
            "structural_token_ports": normalized.structural_token_ports.copy(),
        }

    @classmethod
    def from_snapshot(
        cls, payload: dict[str, object]
    ) -> "SubjectVMEmissionCreditSnapshotBatch":
        if not isinstance(payload, dict):
            raise ValueError("emission credit snapshot checkpoint must be an object")
        return cls(
            schema=str(payload.get("schema", "")),
            row_convention=str(payload.get("row_convention", "")),
            tick=int(payload.get("tick", -1)),
            rows=np.asarray(payload.get("rows"), dtype=np.int32),
            cognition_ordinals=np.asarray(
                payload.get("cognition_ordinals"), dtype=np.int32
            ),
            net_node_eligibility=np.asarray(
                payload.get("net_node_eligibility"), dtype=np.float32
            ),
            net_node_eligibility_fast=np.asarray(
                payload.get("net_node_eligibility_fast"), dtype=np.float32
            ),
            net_edge_eligibility_gate=np.asarray(
                payload.get("net_edge_eligibility_gate"), dtype=np.float32
            ),
            structural_token_ports=np.asarray(
                payload.get("structural_token_ports"), dtype=np.int16
            ),
        ).normalized()


@dataclass(frozen=True)
class SubjectVMEmissionCreditCarrierBatch:
    """Bounded E6 lifecycle envelope for an explicitly matched subset.

    The underlying snapshot remains activation-aligned so the existing E5
    execution ABI does not need a dense-row guess.  ``matched_indices`` is the
    only support mask: rows outside it are structurally present but cannot
    reach E5 plasticity.  Source event and owner identities are sidecars only.
    """

    schema: str
    serial: int
    staged_tick: int
    snapshots: SubjectVMEmissionCreditSnapshotBatch
    matched_indices: np.ndarray
    source_event_ids: np.ndarray
    owner_entity_ids: np.ndarray
    owner_subject_ids: np.ndarray

    @property
    def matched_size(self) -> int:
        return int(np.asarray(self.matched_indices).size)

    def normalized(self) -> "SubjectVMEmissionCreditCarrierBatch":
        snapshots = self.snapshots.normalized()
        indices = np.asarray(self.matched_indices, dtype=np.int32)
        source_event_ids = np.asarray(self.source_event_ids, dtype=np.uint64)
        owner_entity_ids = np.asarray(self.owner_entity_ids, dtype=np.uint64)
        owner_subject_ids = np.asarray(self.owner_subject_ids, dtype=np.uint64)
        if self.schema != SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA:
            raise ValueError("unsupported emission credit lifecycle schema")
        if int(self.serial) <= 0:
            raise ValueError("emission credit lifecycle serial must be positive")
        if int(self.staged_tick) < int(snapshots.tick):
            raise ValueError("emission credit lifecycle staged tick precedes snapshot")
        if (
            indices.ndim != 1
            or indices.size == 0
            or np.unique(indices).size != indices.size
            or np.any(indices < 0)
            or np.any(indices >= snapshots.size)
        ):
            raise ValueError("emission credit lifecycle matched indices are invalid")
        if (
            source_event_ids.shape != (indices.size,)
            or np.any(source_event_ids == 0)
            or np.unique(source_event_ids).size != source_event_ids.size
        ):
            raise ValueError("emission credit lifecycle source events are invalid")
        if (
            owner_entity_ids.shape != (snapshots.size,)
            or owner_subject_ids.shape != (snapshots.size,)
            or np.any(owner_entity_ids == 0)
            or np.any(owner_subject_ids == 0)
        ):
            raise ValueError("emission credit lifecycle owner identities are invalid")
        return SubjectVMEmissionCreditCarrierBatch(
            schema=self.schema,
            serial=int(self.serial),
            staged_tick=int(self.staged_tick),
            snapshots=snapshots,
            matched_indices=indices.copy(),
            source_event_ids=source_event_ids.copy(),
            owner_entity_ids=owner_entity_ids.copy(),
            owner_subject_ids=owner_subject_ids.copy(),
        )

    def support_mask(self) -> np.ndarray:
        normalized = self.normalized()
        mask = np.zeros(normalized.snapshots.size, dtype=np.float32)
        mask[normalized.matched_indices] = np.float32(1.0)
        return mask

    def snapshot_state(self) -> dict[str, object]:
        normalized = self.normalized()
        return {
            "schema": normalized.schema,
            "serial": int(normalized.serial),
            "staged_tick": int(normalized.staged_tick),
            "snapshots": normalized.snapshots.snapshot_state(),
            "matched_indices": normalized.matched_indices.copy(),
            "source_event_ids": normalized.source_event_ids.copy(),
            "owner_entity_ids": normalized.owner_entity_ids.copy(),
            "owner_subject_ids": normalized.owner_subject_ids.copy(),
        }

    @classmethod
    def from_snapshot(
        cls, payload: dict[str, object]
    ) -> "SubjectVMEmissionCreditCarrierBatch":
        if not isinstance(payload, dict):
            raise ValueError("emission credit lifecycle checkpoint must be an object")
        snapshots = payload.get("snapshots")
        if not isinstance(snapshots, dict):
            raise ValueError("emission credit lifecycle snapshot is missing snapshots")
        return cls(
            schema=str(payload.get("schema", "")),
            serial=int(payload.get("serial", 0)),
            staged_tick=int(payload.get("staged_tick", -1)),
            snapshots=SubjectVMEmissionCreditSnapshotBatch.from_snapshot(snapshots),
            matched_indices=np.asarray(
                payload.get("matched_indices"), dtype=np.int32
            ),
            source_event_ids=np.asarray(
                payload.get("source_event_ids"), dtype=np.uint64
            ),
            owner_entity_ids=np.asarray(
                payload.get("owner_entity_ids"), dtype=np.uint64
            ),
            owner_subject_ids=np.asarray(
                payload.get("owner_subject_ids"), dtype=np.uint64
            ),
        ).normalized()


def build_emission_credit_snapshot(
    *,
    tick: int,
    rows: np.ndarray,
    cognition_ordinals: np.ndarray,
    before_node_eligibility: np.ndarray,
    after_node_eligibility: np.ndarray,
    before_node_eligibility_fast: np.ndarray,
    after_node_eligibility_fast: np.ndarray,
    before_edge_eligibility_gate: np.ndarray,
    after_edge_eligibility_gate: np.ndarray,
    structural_token_ports_rows: list[list[int]],
    row_convention: str,
) -> SubjectVMEmissionCreditSnapshotBatch:
    """Build one normalized snapshot from explicit before/after carrier copies.

    ``row_convention=\"positional\"`` means every carrier array is already
    selected in the same order as ``rows``.  ``row_convention=\"indexed\"``
    means every carrier array covers the full row capacity and is indexed by
    ``rows``.  The caller must choose one; the builder never guesses from
    array shape.
    """

    rows_arr = np.asarray(rows, dtype=np.int32)
    count = int(rows_arr.size)
    if row_convention not in _ROW_CONVENTIONS:
        raise ValueError("unsupported emission credit row convention")
    if rows_arr.ndim != 1 or np.unique(rows_arr).size != count or np.any(rows_arr < 0):
        raise ValueError("emission credit snapshot rows must be unique and non-negative")

    def _net(after: np.ndarray, before: np.ndarray) -> np.ndarray:
        after_arr = np.asarray(after, dtype=np.float32)
        before_arr = np.asarray(before, dtype=np.float32)
        if after_arr.shape != before_arr.shape:
            raise ValueError("emission credit snapshot before/after shapes differ")
        if np.any(~np.isfinite(after_arr)) or np.any(~np.isfinite(before_arr)):
            raise ValueError("emission credit snapshot carriers must be finite")
        if after_arr.ndim == 0:
            raise ValueError("emission credit snapshot carriers must have row dimension")
        if row_convention == SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL:
            if after_arr.shape[0] != count:
                raise ValueError(
                    "positional emission credit carriers must align with selected rows"
                )
            return (after_arr - before_arr).astype(np.float32)
        # Indexed convention: full carrier arrays indexed by stable row ids.
        if count and int(rows_arr.max()) >= after_arr.shape[0]:
            raise ValueError("emission credit snapshot rows exceed carrier rows")
        return (after_arr[rows_arr] - before_arr[rows_arr]).astype(np.float32)

    net_node = _net(after_node_eligibility, before_node_eligibility)
    net_fast = _net(after_node_eligibility_fast, before_node_eligibility_fast)
    net_edge = _net(after_edge_eligibility_gate, before_edge_eligibility_gate)
    if len(structural_token_ports_rows) != count:
        raise ValueError("emission credit structural ports must align with rows")
    width = max((len(p) for p in structural_token_ports_rows), default=1)
    ports = np.full((count, max(width, 1)), -1, dtype=np.int16)
    for i, row_ports in enumerate(structural_token_ports_rows):
        ports[i, : len(row_ports)] = row_ports
    return SubjectVMEmissionCreditSnapshotBatch(
        schema=SUBJECT_VM_EMISSION_CREDIT_SCHEMA,
        row_convention=row_convention,
        tick=int(tick),
        rows=rows_arr.copy(),
        cognition_ordinals=np.asarray(cognition_ordinals, dtype=np.int32).copy(),
        net_node_eligibility=net_node,
        net_node_eligibility_fast=net_fast,
        net_edge_eligibility_gate=net_edge,
        structural_token_ports=ports,
    ).normalized()


def apply_emission_credit(
    storage,
    *,
    snapshot_batch: SubjectVMEmissionCreditSnapshotBatch,
    batch_index: int,
    score: float,
) -> None:
    """Apply one objective score to exactly one captured emission carrier.

    The carrier distribution is the captured net eligibility delta itself:
    carriers with zero net delta receive exact zero regardless of score.
    """

    if not -1.0 <= float(score) <= 1.0:
        raise ValueError("emission credit score must be within [-1, 1]")
    index = int(batch_index)
    if not 0 <= index < snapshot_batch.size:
        raise ValueError("emission credit batch_index out of range")
    row = int(snapshot_batch.rows[index])
    clip = float(storage.cfg.eligibility.clip)
    net_node = snapshot_batch.net_node_eligibility[index]
    support = net_node != 0.0
    if bool(np.any(support)):
        values = storage.node_eligibility_value[row][support]
        storage.node_eligibility_value[row][support] = np.clip(
            values + np.float32(score) * net_node[support], -clip, clip
        ).astype(np.float32)
    net_fast = snapshot_batch.net_node_eligibility_fast[index]
    support_fast = net_fast != 0.0
    if bool(np.any(support_fast)):
        fast_values = storage.node_eligibility_fast_value[row][support_fast]
        storage.node_eligibility_fast_value[row][support_fast] = np.clip(
            fast_values + np.float32(score) * net_fast[support_fast], -clip, clip
        ).astype(np.float32)


__all__ = [
    "SUBJECT_VM_EMISSION_CREDIT_SCHEMA",
    "SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA",
    "SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA",
    "SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL",
    "SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED",
    "SubjectVMEmissionCreditSnapshotBatch",
    "SubjectVMEmissionCreditCarrierBatch",
    "apply_emission_credit",
    "build_emission_credit_snapshot",
]
