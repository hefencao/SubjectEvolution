"""SG-11A bounded episode substrate for delayed ThoughtEvent attribution studies.

This module records objective episode structure only. It does not assign causal
credit, value an outcome, mutate graph parameters, or authorize learning claims.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

ATTRIBUTION_EPISODE_SCHEMA = "se-subject-vm-attribution-episode-ledger-sg11a-v1"
ATTRIBUTION_CONTROL_MODES = (
    "intact",
    "early-locus-eligibility-cut",
    "late-locus-eligibility-cut",
    "historical-parent-shuffle",
    "zero-content-no-recall",
    "plasticity-disabled",
)


@dataclass(frozen=True)
class SubjectVMAttributionEpisodeRecord:
    row: int
    episode_id: int
    consequence_tick: int
    early_event_id: int
    late_event_id: int
    early_eligible: bool
    late_eligible: bool
    objective_consequence: np.ndarray
    control_mode: str
    plasticity_enabled: bool


class SubjectVMAttributionEpisodeLedger:
    """Fixed-capacity objective episode ledger with no credit authority."""

    def __init__(self, *, entity_capacity: int, capacity_per_subject: int, consequence_width: int) -> None:
        if entity_capacity <= 0 or capacity_per_subject <= 0 or consequence_width <= 0:
            raise ValueError("SG-11A ledger dimensions must be positive")
        self.entity_capacity = int(entity_capacity)
        self.capacity = int(capacity_per_subject)
        self.consequence_width = int(consequence_width)
        e, c, w = self.entity_capacity, self.capacity, self.consequence_width
        self.write_cursor = np.zeros(e, dtype=np.uint16)
        self.entry_valid = np.zeros((e, c), dtype=bool)
        self.episode_id = np.zeros((e, c), dtype=np.uint64)
        self.consequence_tick = np.full((e, c), -1, dtype=np.int64)
        self.early_event_id = np.zeros((e, c), dtype=np.uint64)
        self.late_event_id = np.zeros((e, c), dtype=np.uint64)
        self.early_eligible = np.zeros((e, c), dtype=bool)
        self.late_eligible = np.zeros((e, c), dtype=bool)
        self.objective_consequence = np.zeros((e, c, w), dtype=np.float32)
        self.control_code = np.zeros((e, c), dtype=np.uint8)
        self.plasticity_enabled = np.zeros((e, c), dtype=bool)
        self.total_registered = 0

    @staticmethod
    def _mode_code(mode: str) -> int:
        if mode not in ATTRIBUTION_CONTROL_MODES:
            raise ValueError("unsupported SG-11A control mode")
        return ATTRIBUTION_CONTROL_MODES.index(mode)

    @staticmethod
    def _apply_control(*, early_event_id: int, late_event_id: int, mode: str) -> tuple[int, int, bool, bool, bool]:
        early = True
        late = True
        plasticity = mode != "plasticity-disabled"
        if mode == "early-locus-eligibility-cut":
            early = False
        elif mode == "late-locus-eligibility-cut":
            late = False
        elif mode == "historical-parent-shuffle":
            early_event_id, late_event_id = late_event_id, early_event_id
        elif mode == "zero-content-no-recall":
            early = False
            late = False
        return int(early_event_id), int(late_event_id), early, late, plasticity

    def register(
        self,
        *,
        row: int,
        episode_id: int,
        consequence_tick: int,
        early_event_id: int,
        late_event_id: int,
        objective_consequence: np.ndarray,
        control_mode: str = "intact",
    ) -> SubjectVMAttributionEpisodeRecord:
        row = int(row)
        if not 0 <= row < self.entity_capacity:
            raise ValueError("SG-11A row is outside ledger capacity")
        if episode_id <= 0 or early_event_id <= 0 or late_event_id <= 0:
            raise ValueError("SG-11A identities must be positive")
        if early_event_id == late_event_id:
            raise ValueError("SG-11A early and late ThoughtEvent identities must differ")
        consequence = np.asarray(objective_consequence, dtype=np.float32)
        if consequence.shape != (self.consequence_width,) or np.any(~np.isfinite(consequence)):
            raise ValueError("SG-11A objective consequence shape/value is invalid")
        mode_code = self._mode_code(control_mode)
        early_id, late_id, early_ok, late_ok, plasticity = self._apply_control(
            early_event_id=early_event_id, late_event_id=late_event_id, mode=control_mode
        )
        slot = int(self.write_cursor[row]) % self.capacity
        self.entry_valid[row, slot] = True
        self.episode_id[row, slot] = np.uint64(episode_id)
        self.consequence_tick[row, slot] = np.int64(consequence_tick)
        self.early_event_id[row, slot] = np.uint64(early_id)
        self.late_event_id[row, slot] = np.uint64(late_id)
        self.early_eligible[row, slot] = bool(early_ok)
        self.late_eligible[row, slot] = bool(late_ok)
        self.objective_consequence[row, slot] = consequence
        self.control_code[row, slot] = np.uint8(mode_code)
        self.plasticity_enabled[row, slot] = bool(plasticity)
        self.write_cursor[row] = np.uint16((slot + 1) % self.capacity)
        self.total_registered += 1
        return SubjectVMAttributionEpisodeRecord(
            row=row, episode_id=int(episode_id), consequence_tick=int(consequence_tick),
            early_event_id=early_id, late_event_id=late_id,
            early_eligible=early_ok, late_eligible=late_ok,
            objective_consequence=consequence.copy(), control_mode=control_mode,
            plasticity_enabled=plasticity,
        )

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": ATTRIBUTION_EPISODE_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "capacity_per_subject": self.capacity,
            "consequence_width": self.consequence_width,
            "total_registered": int(self.total_registered),
            "arrays": {
                name: getattr(self, name).copy()
                for name in (
                    "write_cursor", "entry_valid", "episode_id", "consequence_tick",
                    "early_event_id", "late_event_id", "early_eligible", "late_eligible",
                    "objective_consequence", "control_code", "plasticity_enabled",
                )
            },
        }

    @classmethod
    def from_snapshot(cls, payload: dict[str, Any]) -> "SubjectVMAttributionEpisodeLedger":
        if payload.get("schema") != ATTRIBUTION_EPISODE_SCHEMA:
            raise ValueError("unsupported SG-11A attribution ledger schema")
        result = cls(
            entity_capacity=int(payload["entity_capacity"]),
            capacity_per_subject=int(payload["capacity_per_subject"]),
            consequence_width=int(payload["consequence_width"]),
        )
        arrays = payload.get("arrays")
        if not isinstance(arrays, dict):
            raise ValueError("SG-11A attribution ledger arrays are missing")
        for name in result.snapshot_state()["arrays"]:
            expected = getattr(result, name)
            restored = np.asarray(arrays[name], dtype=expected.dtype)
            if restored.shape != expected.shape:
                raise ValueError(f"SG-11A attribution ledger shape mismatch for {name}")
            setattr(result, name, restored.copy())
        result.total_registered = int(payload.get("total_registered", 0))
        return result

    def clone(self) -> "SubjectVMAttributionEpisodeLedger":
        return type(self).from_snapshot(self.snapshot_state())

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": ATTRIBUTION_EPISODE_SCHEMA,
            "registered_episodes": int(self.total_registered),
            "credit_assignment_enabled": False,
            "live_write_enabled": False,
            "objective_consequence_is_scalar_reward": False,
            "controls": list(ATTRIBUTION_CONTROL_MODES),
        }


__all__ = [
    "ATTRIBUTION_CONTROL_MODES",
    "ATTRIBUTION_EPISODE_SCHEMA",
    "SubjectVMAttributionEpisodeLedger",
    "SubjectVMAttributionEpisodeRecord",
]
