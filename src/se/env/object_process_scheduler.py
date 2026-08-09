"""Sparse dependency scheduler for ENV-C object processes.

This module changes execution cost, not ENV-B world semantics.  Material
processes are grouped by their source object/material coordinate.  Groups with
zero source stock sleep until a material delta reaches that coordinate again.
Emission outputs are recomputed only when one of their material dependencies is
dirty (or on the first process tick).
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable

import numpy as np

from ..cfg import EnvironmentObjectProcessConfig
from .objects import EMISSION_CHANNELS, EnvironmentObjectStore, MATERIAL_CHANNELS


EAGER_PROCESS_EXECUTION_SCHEMA = "eager-reference-v1"
SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA = "sparse-dirty-scheduler-v1"


@dataclass
class SparseObjectProcessScheduler:
    process_source_group: np.ndarray
    source_group_row: np.ndarray
    source_group_channel: np.ndarray
    source_group_demand: np.ndarray
    source_group_processes: tuple[tuple[int, ...], ...]
    source_group_index: np.ndarray
    active_source_groups: set[int]
    emission_group_row: np.ndarray
    emission_group_channel: np.ndarray
    emission_group_processes: tuple[tuple[int, ...], ...]
    emission_dependents: dict[tuple[int, int], tuple[int, ...]]
    emission_initialized: bool
    material_process_evaluations: int
    source_group_evaluations: int
    source_group_sleep_transitions: int
    source_group_wake_transitions: int
    emission_group_recomputations: int

    @classmethod
    def from_specs(
        cls,
        specs: tuple[EnvironmentObjectProcessConfig, ...],
        source_index: np.ndarray,
        store: EnvironmentObjectStore,
        *,
        prior_ticks_settled: int = 0,
        reconstruct_eager_counters: bool = False,
    ) -> "SparseObjectProcessScheduler":
        material_by_source: dict[tuple[int, int], list[int]] = {}
        emission_by_output: dict[tuple[int, int], list[int]] = {}
        emission_dependent_sets: dict[tuple[int, int], set[int]] = {}

        for index, spec in enumerate(specs):
            row = int(source_index[index])
            source_key = (row, int(spec.source_material_channel))
            if spec.operator == "emit":
                output_key = (row, int(spec.emission_channel))
                emission_by_output.setdefault(output_key, []).append(index)
            else:
                material_by_source.setdefault(source_key, []).append(index)

        source_keys = tuple(sorted(material_by_source))
        source_group_index = np.full(
            (store.count, MATERIAL_CHANNELS), -1, dtype=np.int32
        )
        source_group_processes: list[tuple[int, ...]] = []
        source_group_demand: list[float] = []
        process_source_group = np.full(len(specs), -1, dtype=np.int32)
        active_source_groups: set[int] = set()
        for group_id, key in enumerate(source_keys):
            source_group_index[key] = np.int32(group_id)
            indices = tuple(material_by_source[key])
            source_group_processes.append(indices)
            source_group_demand.append(
                math.fsum(sorted(float(specs[index].amount_per_tick) for index in indices))
            )
            for index in indices:
                process_source_group[index] = np.int32(group_id)
            if float(store.material_state[key]) > 0.0:
                active_source_groups.add(group_id)

        emission_keys = tuple(sorted(emission_by_output))
        emission_group_processes: list[tuple[int, ...]] = []
        for emission_group_id, output_key in enumerate(emission_keys):
            indices = tuple(emission_by_output[output_key])
            emission_group_processes.append(indices)
            for index in indices:
                source_key = (
                    int(source_index[index]),
                    int(specs[index].source_material_channel),
                )
                emission_dependent_sets.setdefault(source_key, set()).add(
                    emission_group_id
                )

        material_process_count = sum(
            1 for spec in specs if spec.operator != "emit"
        )
        emission_group_count = len(emission_keys)
        prior_ticks = max(0, int(prior_ticks_settled))
        return cls(
            process_source_group=process_source_group,
            source_group_row=np.asarray([key[0] for key in source_keys], dtype=np.int32),
            source_group_channel=np.asarray(
                [key[1] for key in source_keys], dtype=np.int8
            ),
            source_group_demand=np.asarray(source_group_demand, dtype=np.float64),
            source_group_processes=tuple(source_group_processes),
            source_group_index=source_group_index,
            active_source_groups=active_source_groups,
            emission_group_row=np.asarray(
                [key[0] for key in emission_keys], dtype=np.int32
            ),
            emission_group_channel=np.asarray(
                [key[1] for key in emission_keys], dtype=np.int8
            ),
            emission_group_processes=tuple(emission_group_processes),
            emission_dependents={
                key: tuple(sorted(value))
                for key, value in emission_dependent_sets.items()
            },
            emission_initialized=bool(prior_ticks),
            material_process_evaluations=(
                prior_ticks * material_process_count if reconstruct_eager_counters else 0
            ),
            source_group_evaluations=0,
            source_group_sleep_transitions=0,
            source_group_wake_transitions=0,
            emission_group_recomputations=(
                prior_ticks * emission_group_count if reconstruct_eager_counters else 0
            ),
        )

    @property
    def source_group_count(self) -> int:
        return int(self.source_group_row.size)

    @property
    def emission_group_count(self) -> int:
        return int(self.emission_group_row.size)

    def active_group_ids(self) -> tuple[int, ...]:
        return tuple(sorted(self.active_source_groups))

    def update_active_groups(
        self,
        store: EnvironmentObjectStore,
        dirty_coordinates: Iterable[tuple[int, int]],
    ) -> None:
        for row, channel in sorted(set(dirty_coordinates)):
            if row < 0 or row >= self.source_group_index.shape[0]:
                continue
            if channel < 0 or channel >= self.source_group_index.shape[1]:
                continue
            group_id = int(self.source_group_index[row, channel])
            if group_id < 0:
                continue
            was_active = group_id in self.active_source_groups
            is_active = float(store.material_state[row, channel]) > 0.0
            if is_active and not was_active:
                self.active_source_groups.add(group_id)
                self.source_group_wake_transitions += 1
            elif was_active and not is_active:
                self.active_source_groups.remove(group_id)
                self.source_group_sleep_transitions += 1

    def dirty_emission_group_ids(
        self,
        dirty_coordinates: Iterable[tuple[int, int]],
    ) -> tuple[int, ...]:
        if not self.emission_initialized:
            return tuple(range(self.emission_group_count))
        dirty: set[int] = set()
        for key in dirty_coordinates:
            dirty.update(self.emission_dependents.get(tuple(key), ()))
        return tuple(sorted(dirty))

    def recompute_emission_groups(
        self,
        store: EnvironmentObjectStore,
        specs: tuple[EnvironmentObjectProcessConfig, ...],
        source_index: np.ndarray,
        group_ids: Iterable[int],
        *,
        eligible_process_mask: np.ndarray | None = None,
    ) -> None:
        ids = tuple(sorted(set(int(group_id) for group_id in group_ids)))
        for group_id in ids:
            row = int(self.emission_group_row[group_id])
            channel = int(self.emission_group_channel[group_id])
            contributions = [
                float(store.material_state[int(source_index[index]), specs[index].source_material_channel])
                * float(specs[index].emission_gain)
                for index in self.emission_group_processes[group_id]
                if eligible_process_mask is None or bool(eligible_process_mask[index])
            ]
            store.emission_state[row, channel] = np.float32(
                math.fsum(sorted(contributions))
            )
        if ids:
            self.emission_group_recomputations += len(ids)
        self.emission_initialized = True

    def validate(self, store: EnvironmentObjectStore, process_count: int) -> None:
        if self.process_source_group.shape != (process_count,):
            raise AssertionError("object process scheduler process-source-group shape invariant failed")
        if self.source_group_row.shape != (self.source_group_count,):
            raise AssertionError("object process scheduler source-row shape invariant failed")
        if self.source_group_channel.shape != (self.source_group_count,):
            raise AssertionError("object process scheduler source-channel shape invariant failed")
        if self.source_group_demand.shape != (self.source_group_count,):
            raise AssertionError("object process scheduler demand shape invariant failed")
        if self.source_group_index.shape != (store.count, MATERIAL_CHANNELS):
            raise AssertionError("object process scheduler source index shape invariant failed")
        if self.emission_group_row.shape != (self.emission_group_count,):
            raise AssertionError("object process scheduler emission-row shape invariant failed")
        if self.emission_group_channel.shape != (self.emission_group_count,):
            raise AssertionError("object process scheduler emission-channel shape invariant failed")
        if any(
            group_id < 0 or group_id >= self.source_group_count
            for group_id in self.active_source_groups
        ):
            raise AssertionError("object process scheduler active group invariant failed")
        if np.any(~np.isfinite(self.source_group_demand)) or np.any(
            self.source_group_demand <= 0.0
        ):
            raise AssertionError("object process scheduler source demand must be positive and finite")
        for value in (
            self.material_process_evaluations,
            self.source_group_evaluations,
            self.source_group_sleep_transitions,
            self.source_group_wake_transitions,
            self.emission_group_recomputations,
        ):
            if int(value) < 0:
                raise AssertionError("object process scheduler counters must be non-negative")
        if store.emission_state.shape != (store.count, EMISSION_CHANNELS):
            raise AssertionError("object process scheduler emission state shape invariant failed")


__all__ = [
    "EAGER_PROCESS_EXECUTION_SCHEMA",
    "SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA",
    "SparseObjectProcessScheduler",
]
