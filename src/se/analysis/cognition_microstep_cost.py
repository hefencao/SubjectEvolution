"""Per-tick cognition cost summaries from cognitive microstep traces.

Ordered-budget schedulers always spend their fixed budget; this module makes
the per-tick activation multiplier observable so performance regressions in
cognition depth surface as data instead of anecdotes.
"""
from __future__ import annotations

from typing import Any, Iterable, Mapping


def summarize_microstep_traces(traces: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    rows = [dict(trace) for trace in traces]
    if not rows:
        raise ValueError("microstep cost summary requires at least one trace")
    walls = [
        float(trace["wall_seconds"])
        for trace in rows
        if trace.get("wall_seconds") is not None
    ]
    return {
        "ticks": len(rows),
        "executed_microsteps_total": sum(
            int(trace.get("executed_microsteps", 0)) for trace in rows
        ),
        "extra_activation_rows_total": sum(
            int(trace.get("extra_activation_row_count", 0)) for trace in rows
        ),
        "emitted_operation_rows_total": sum(
            int(value)
            for trace in rows
            for value in (trace.get("emitted_operation_rows_by_step") or ())
        ),
        "selected_recall_rows_total": sum(
            sum(int(value) for value in (trace.get("selected_rows_by_step") or ()))
            for trace in rows
        ),
        "wall_seconds_mean": (sum(walls) / len(walls)) if walls else None,
        "wall_seconds_max": max(walls) if walls else None,
        "budget_exhausted_ticks": sum(
            1 for trace in rows if bool(trace.get("budget_exhausted"))
        ),
        "stopped_no_request_ticks": sum(
            1 for trace in rows if bool(trace.get("stopped_no_request"))
        ),
    }


def activation_multiplier(summary: Mapping[str, Any]) -> float:
    """Return mean full-graph activations per tick implied by the summary."""

    ticks = int(summary["ticks"])
    if ticks <= 0:
        raise ValueError("activation multiplier requires a positive tick count")
    micro = int(summary["executed_microsteps_total"])
    return 1.0 + (float(micro) / ticks)


__all__ = ["activation_multiplier", "summarize_microstep_traces"]
