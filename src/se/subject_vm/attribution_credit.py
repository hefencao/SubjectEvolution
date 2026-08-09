"""SG-11B audit-only historical credit selection over SG-11A episodes.

The selector is deliberately panel-based.  A single delayed consequence does
not identify which historical ThoughtEvent locus was causal.  SG-11B therefore
compares repeated matched episodes and asks which eligible historical locus has
the stronger scale-normalized association with the objective consequence.

No consequence coordinate is interpreted as reward or valence.  Association
sign is ignored, ties are rejected, and this module has no live-write authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable

import numpy as np

from .attribution_episode import SubjectVMAttributionEpisodeRecord

HISTORICAL_CREDIT_SCHEMA = "se-subject-vm-historical-credit-selector-sg11b-v1"
CREDIT_LOCUS_NONE = "none"
CREDIT_LOCUS_EARLY = "early"
CREDIT_LOCUS_LATE = "late"


@dataclass(frozen=True)
class SubjectVMHistoricalCreditSelection:
    requested: bool
    selected: bool
    selected_locus: str
    selected_event_ids: tuple[int, ...]
    early_score: float
    late_score: float
    early_sample_count: int
    late_sample_count: int
    reason: str
    control_mode: str
    plasticity_enabled: bool
    live_write_authorized: bool = False


def _normalized_cross_association(features: np.ndarray, consequences: np.ndarray) -> float:
    """Return a sign-symmetric, scale-normalized panel association in [0, 1]."""
    x = np.asarray(features, dtype=np.float64)
    y = np.asarray(consequences, dtype=np.float64)
    if x.ndim != 2 or y.ndim != 2 or x.shape[0] != y.shape[0]:
        raise ValueError("SG-11B feature/consequence panels must be aligned matrices")
    if x.shape[0] < 2 or x.shape[1] < 1 or y.shape[1] < 1:
        return 0.0
    if np.any(~np.isfinite(x)) or np.any(~np.isfinite(y)):
        raise ValueError("SG-11B panels must be finite")
    xc = x - np.mean(x, axis=0, keepdims=True)
    yc = y - np.mean(y, axis=0, keepdims=True)
    xnorm = float(np.linalg.norm(xc))
    ynorm = float(np.linalg.norm(yc))
    if xnorm <= 1e-12 or ynorm <= 1e-12:
        return 0.0
    cross = xc.T @ yc
    score = float(np.linalg.norm(cross) / (xnorm * ynorm))
    return float(np.clip(score, 0.0, 1.0))


def _locus_panel(
    records: tuple[SubjectVMAttributionEpisodeRecord, ...],
    *,
    locus: str,
    token_lookup: Callable[[int], np.ndarray],
    excluded_token_ports: frozenset[int],
) -> tuple[np.ndarray, np.ndarray, tuple[int, ...]]:
    token_rows: list[np.ndarray] = []
    consequence_rows: list[np.ndarray] = []
    event_ids: list[int] = []
    for record in records:
        eligible = record.early_eligible if locus == CREDIT_LOCUS_EARLY else record.late_eligible
        if not eligible:
            continue
        event_id = record.early_event_id if locus == CREDIT_LOCUS_EARLY else record.late_event_id
        token = np.asarray(token_lookup(int(event_id)), dtype=np.float64).copy()
        if token.ndim != 1 or np.any(~np.isfinite(token)):
            raise ValueError("SG-11B ThoughtEvent token must be a finite vector")
        for port in excluded_token_ports:
            if not 0 <= port < token.size:
                raise ValueError("SG-11B excluded token port is outside token width")
            token[port] = 0.0
        consequence = np.asarray(record.objective_consequence, dtype=np.float64)
        if consequence.ndim != 1 or np.any(~np.isfinite(consequence)):
            raise ValueError("SG-11B objective consequence must be a finite vector")
        token_rows.append(token)
        consequence_rows.append(consequence)
        event_ids.append(int(event_id))
    if not token_rows:
        return np.zeros((0, 0), dtype=np.float64), np.zeros((0, 0), dtype=np.float64), ()
    return np.stack(token_rows), np.stack(consequence_rows), tuple(event_ids)


def select_historical_credit_locus(
    records: Iterable[SubjectVMAttributionEpisodeRecord],
    *,
    token_lookup: Callable[[int], np.ndarray],
    min_score: float = 0.25,
    min_margin: float = 0.10,
    min_samples: int = 4,
    excluded_token_ports: Iterable[int] = (),
) -> SubjectVMHistoricalCreditSelection:
    """Select an early/late historical locus without writing any live state.

    Eligibility and historical-ID perturbations are already frozen into SG-11A
    records.  SG-11B only reads those records plus their referenced immutable
    ThoughtEvent tokens.  A locus must clear both an absolute score threshold
    and a margin over the competing locus.  Otherwise selection is rejected as
    insufficient/ambiguous rather than resolved by positional tie-break.
    """
    panel = tuple(records)
    if not panel:
        return SubjectVMHistoricalCreditSelection(
            requested=False, selected=False, selected_locus=CREDIT_LOCUS_NONE,
            selected_event_ids=(), early_score=0.0, late_score=0.0,
            early_sample_count=0, late_sample_count=0, reason="no-episodes",
            control_mode="none", plasticity_enabled=False,
        )
    if not 0.0 <= float(min_score) <= 1.0 or not 0.0 <= float(min_margin) <= 1.0:
        raise ValueError("SG-11B score thresholds must be in [0, 1]")
    if int(min_samples) < 2:
        raise ValueError("SG-11B min_samples must be at least 2")
    modes = {record.control_mode for record in panel}
    if len(modes) != 1:
        raise ValueError("SG-11B selector panel must use one frozen control mode")
    widths = {int(np.asarray(record.objective_consequence).size) for record in panel}
    if len(widths) != 1:
        raise ValueError("SG-11B consequence widths must match within a panel")
    excluded = frozenset(int(value) for value in excluded_token_ports)

    early_x, early_y, early_ids = _locus_panel(
        panel, locus=CREDIT_LOCUS_EARLY, token_lookup=token_lookup,
        excluded_token_ports=excluded,
    )
    late_x, late_y, late_ids = _locus_panel(
        panel, locus=CREDIT_LOCUS_LATE, token_lookup=token_lookup,
        excluded_token_ports=excluded,
    )
    early_n = int(early_x.shape[0])
    late_n = int(late_x.shape[0])
    early_score = (
        _normalized_cross_association(early_x, early_y)
        if early_n >= int(min_samples) else 0.0
    )
    late_score = (
        _normalized_cross_association(late_x, late_y)
        if late_n >= int(min_samples) else 0.0
    )

    candidates: list[tuple[str, float, tuple[int, ...]]] = []
    if early_n >= int(min_samples) and early_score >= float(min_score):
        candidates.append((CREDIT_LOCUS_EARLY, early_score, early_ids))
    if late_n >= int(min_samples) and late_score >= float(min_score):
        candidates.append((CREDIT_LOCUS_LATE, late_score, late_ids))
    plasticity = bool(all(record.plasticity_enabled for record in panel))

    if not candidates:
        return SubjectVMHistoricalCreditSelection(
            requested=True, selected=False, selected_locus=CREDIT_LOCUS_NONE,
            selected_event_ids=(), early_score=early_score, late_score=late_score,
            early_sample_count=early_n, late_sample_count=late_n,
            reason="no-qualified-locus", control_mode=next(iter(modes)),
            plasticity_enabled=plasticity,
        )
    candidates.sort(key=lambda item: item[1], reverse=True)
    best_locus, best_score, best_ids = candidates[0]
    competing_score = late_score if best_locus == CREDIT_LOCUS_EARLY else early_score
    if len(candidates) > 1 and (best_score - competing_score) < float(min_margin):
        return SubjectVMHistoricalCreditSelection(
            requested=True, selected=False, selected_locus=CREDIT_LOCUS_NONE,
            selected_event_ids=(), early_score=early_score, late_score=late_score,
            early_sample_count=early_n, late_sample_count=late_n,
            reason="ambiguous-margin", control_mode=next(iter(modes)),
            plasticity_enabled=plasticity,
        )
    return SubjectVMHistoricalCreditSelection(
        requested=True, selected=True, selected_locus=best_locus,
        selected_event_ids=best_ids, early_score=early_score, late_score=late_score,
        early_sample_count=early_n, late_sample_count=late_n,
        reason="selected", control_mode=next(iter(modes)),
        plasticity_enabled=plasticity, live_write_authorized=False,
    )


def audit_payload() -> dict[str, object]:
    return {
        "schema": HISTORICAL_CREDIT_SCHEMA,
        "panel_based": True,
        "single_episode_causal_identification": False,
        "objective_consequence_is_scalar_reward": False,
        "association_sign_is_value_semantics": False,
        "positional_tie_break": False,
        "live_write_authorized": False,
    }


__all__ = [
    "CREDIT_LOCUS_EARLY",
    "CREDIT_LOCUS_LATE",
    "CREDIT_LOCUS_NONE",
    "HISTORICAL_CREDIT_SCHEMA",
    "SubjectVMHistoricalCreditSelection",
    "audit_payload",
    "select_historical_credit_locus",
]
