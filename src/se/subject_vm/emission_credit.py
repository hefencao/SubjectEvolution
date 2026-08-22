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
    net_node = snapshot_batch.net_node_eligibility[index]
    support = net_node != 0.0
    if bool(np.any(support)):
        storage.node_eligibility_value[row][support] += np.float32(score) * net_node[support]
    net_fast = snapshot_batch.net_node_eligibility_fast[index]
    support_fast = net_fast != 0.0
    if bool(np.any(support_fast)):
        storage.node_eligibility_fast_value[row][support_fast] += (
            np.float32(score) * net_fast[support_fast]
        )


__all__ = [
    "SUBJECT_VM_EMISSION_CREDIT_SCHEMA",
    "SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL",
    "SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED",
    "SubjectVMEmissionCreditSnapshotBatch",
    "apply_emission_credit",
    "build_emission_credit_snapshot",
]
