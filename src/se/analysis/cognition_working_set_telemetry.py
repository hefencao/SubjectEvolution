"""Aggregated telemetry for the entity/relation working-set owner.

The runtime owner records per-event accounting; fail-closed ambiguity must
not hide behind raw counters, so this module turns snapshots of that
accounting into review-ready fractions.
"""
from __future__ import annotations

from typing import Any, Mapping

_ACCOUNTING_FIELDS = (
    "refresh_calls",
    "refreshed_rows",
    "observed_references",
    "inserted_references",
    "evicted_references",
    "expired_references",
    "dead_or_remapped_references",
    "relation_writes",
    "relation_evictions",
    "relation_drops",
    "resolved_entity_operations",
    "ambiguous_entity_operations",
    "resolved_relation_operations",
    "ambiguous_relation_operations",
)


def _reference_summary(resolved: int, ambiguous: int) -> dict[str, Any]:
    total = int(resolved) + int(ambiguous)
    return {
        "reference_total": total,
        "resolved": int(resolved),
        "ambiguous": int(ambiguous),
        "ambiguous_fraction": (float(ambiguous) / total) if total else 0.0,
    }


def summarize_working_set_accounting(accounting: Mapping[str, Any]) -> dict[str, Any]:
    missing = [field for field in _ACCOUNTING_FIELDS if field not in accounting]
    if missing:
        raise ValueError(f"working-set accounting missing fields: {missing}")
    summary: dict[str, Any] = {field: int(accounting[field]) for field in _ACCOUNTING_FIELDS}
    summary["entity_reference"] = _reference_summary(
        accounting["resolved_entity_operations"],
        accounting["ambiguous_entity_operations"],
    )
    summary["relation_reference"] = _reference_summary(
        accounting["resolved_relation_operations"],
        accounting["ambiguous_relation_operations"],
    )
    return summary


def working_set_telemetry_from_snapshot(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    payload = snapshot.get("accounting") if isinstance(snapshot, Mapping) else None
    if payload is None:
        raise ValueError("working-set snapshot does not carry accounting telemetry")
    return summarize_working_set_accounting(payload)


def ambiguity_within_budget(
    summary: Mapping[str, Any],
    *,
    max_ambiguous_fraction: float = 0.05,
) -> bool:
    return (
        float(summary["entity_reference"]["ambiguous_fraction"]) <= max_ambiguous_fraction
        and float(summary["relation_reference"]["ambiguous_fraction"]) <= max_ambiguous_fraction
    )


__all__ = [
    "ambiguity_within_budget",
    "summarize_working_set_accounting",
    "working_set_telemetry_from_snapshot",
]
