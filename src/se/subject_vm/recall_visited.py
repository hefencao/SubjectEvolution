"""Bounded visited-set for one R4 multi-evidence cognition chain."""
from __future__ import annotations

from collections import OrderedDict


class SubjectVMRecallVisitedSet:
    """Ordered set of already-returned event ids with explicit overflow."""

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("visited-set capacity must be positive")
        self.capacity = int(capacity)
        self._ids: "OrderedDict[int, None]" = OrderedDict()
        self.evicted_count = 0

    def add(self, event_id: int) -> bool:
        """Add one id; returns False when it was already present."""

        eid = int(event_id)
        if eid in self._ids:
            return False
        self._ids[eid] = None
        while len(self._ids) > self.capacity:
            self._ids.popitem(last=False)
            self.evicted_count += 1
        return True

    def as_tuple(self) -> tuple[int, ...]:
        return tuple(self._ids.keys())

    def __contains__(self, event_id: int) -> bool:
        return int(event_id) in self._ids

    def __len__(self) -> int:
        return len(self._ids)


__all__ = ["SubjectVMRecallVisitedSet"]
