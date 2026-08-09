"""ENV-D environment-side partial-observation boundary.

This module stops at an encoded, subject-row-aligned sensory batch.  It does
not assign meaning to carrier coordinates and does not inject them into policy
or Subject Graph ports.  A later subject-owned ingress may consume this batch
without changing the world/perception contract frozen here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from ..cfg import EnvironmentConfig
from .objects import EMISSION_CHANNELS, EnvironmentObjectStore

ENVIRONMENT_OBJECT_OBSERVATION_SCHEMA = "partial-object-field-observation-v1"
ENVIRONMENT_TRANSDUCTION_SCHEMA = "configurable-linear-carrier-transduction-v1"
FIELD_FEATURE_WIDTH = 5
OBJECT_FEATURE_WIDTH = EMISSION_CHANNELS + 4
CARRIER_WIDTH = 4


@dataclass(frozen=True)
class EncodedSensoryObservationBatch:
    """Subject-row-aligned, value-free observation produced by ENV-D.

    ``source_object_id`` exists only for observer-side provenance and testing;
    it is not part of ``encoded_object`` and therefore is not subject-visible.
    Local object slots are ordered by physical distance, then object_id only as
    an invisible deterministic tie-break.
    """

    schema: str
    transduction_schema: str
    field_carrier: np.ndarray
    encoded_object: np.ndarray
    relative_position: np.ndarray
    relative_distance: np.ndarray
    object_mask: np.ndarray
    source_object_id: np.ndarray
    effective_radius: np.ndarray

    @property
    def row_count(self) -> int:
        return int(self.field_carrier.shape[0])

    @property
    def capacity(self) -> int:
        return int(self.object_mask.shape[1])


@dataclass
class EnvironmentObservationAccounting:
    batches: int = 0
    subject_rows: int = 0
    candidate_objects: int = 0
    observed_objects: int = 0

    def record(self, batch: EncodedSensoryObservationBatch, candidate_count: int) -> None:
        self.batches += 1
        self.subject_rows += batch.row_count
        self.candidate_objects += int(candidate_count)
        self.observed_objects += int(np.count_nonzero(batch.object_mask))


class EnvironmentObjectObservationSystem:
    """Static sparse-object index plus configurable transduction boundary."""

    def __init__(
        self,
        cfg: EnvironmentConfig,
        store: EnvironmentObjectStore,
        custody_system: Any | None = None,
        *,
        world_width: float,
        world_height: float,
        grid_x: int,
        grid_y: int,
    ) -> None:
        self.cfg = cfg
        self.custody_system = custody_system
        self.enabled = cfg.environment_object_observation_schema == ENVIRONMENT_OBJECT_OBSERVATION_SCHEMA
        self.world_width = float(world_width)
        self.world_height = float(world_height)
        self.grid_x = int(grid_x)
        self.grid_y = int(grid_y)
        self.capacity = int(cfg.environment_object_observation_capacity) if self.enabled else 0
        self.radius = float(cfg.environment_object_observation_radius) if self.enabled else 0.0
        self.field_matrix = np.asarray(cfg.environment_field_transduction_matrix, dtype=np.float32)
        self.object_matrix = np.asarray(cfg.environment_object_transduction_matrix, dtype=np.float32)
        self.accounting = EnvironmentObservationAccounting()
        self._cell_objects: tuple[np.ndarray, ...] = ()
        self.rebuild_index(store)

    def rebuild_index(self, store: EnvironmentObjectStore) -> None:
        if not self.enabled:
            self._cell_objects = tuple(np.empty(0, dtype=np.int32) for _ in range(self.grid_x * self.grid_y))
            return
        cx = np.floor(store.x.astype(np.float64) / self.world_width * self.grid_x).astype(np.int64) % self.grid_x
        cy = np.floor(store.y.astype(np.float64) / self.world_height * self.grid_y).astype(np.int64) % self.grid_y
        cell = (cy * self.grid_x + cx).astype(np.int32)
        buckets: list[list[int]] = [[] for _ in range(self.grid_x * self.grid_y)]
        for index, cell_id in enumerate(cell.tolist()):
            buckets[cell_id].append(index)
        self._cell_objects = tuple(np.asarray(values, dtype=np.int32) for values in buckets)

    def _candidate_indices(self, x: float, y: float, radius: float) -> np.ndarray:
        if radius <= 0.0:
            return np.empty(0, dtype=np.int32)
        cell_w = self.world_width / self.grid_x
        cell_h = self.world_height / self.grid_y
        cx = int(np.floor(x / cell_w)) % self.grid_x
        cy = int(np.floor(y / cell_h)) % self.grid_y
        rx = min(self.grid_x // 2, int(np.ceil(radius / cell_w)))
        ry = min(self.grid_y // 2, int(np.ceil(radius / cell_h)))
        cells = {
            ((cy + dy) % self.grid_y) * self.grid_x + ((cx + dx) % self.grid_x)
            for dy in range(-ry, ry + 1)
            for dx in range(-rx, rx + 1)
        }
        parts = [self._cell_objects[cell] for cell in sorted(cells) if self._cell_objects[cell].size]
        return np.concatenate(parts) if parts else np.empty(0, dtype=np.int32)

    @staticmethod
    def _periodic_delta(delta: np.ndarray, span: float) -> np.ndarray:
        return (delta + 0.5 * span) % span - 0.5 * span

    def observe(
        self,
        store: EnvironmentObjectStore,
        *,
        subject_x: np.ndarray,
        subject_y: np.ndarray,
        sensor_quality: np.ndarray,
        field_features: np.ndarray,
    ) -> EncodedSensoryObservationBatch | None:
        if not self.enabled:
            return None
        sx = np.asarray(subject_x, dtype=np.float32)
        sy = np.asarray(subject_y, dtype=np.float32)
        quality = np.asarray(sensor_quality, dtype=np.float32)
        fields = np.asarray(field_features, dtype=np.float32)
        count = int(sx.size)
        if sy.shape != (count,) or quality.shape != (count,) or fields.shape != (count, FIELD_FEATURE_WIDTH):
            raise ValueError("ENV-D observation inputs have incompatible shapes")
        if np.any(~np.isfinite(fields)) or np.any(~np.isfinite(quality)):
            raise ValueError("ENV-D observation inputs must be finite")
        q = np.clip(quality, 0.1, 2.0)
        effective_radius = (self.radius * q).astype(np.float32)
        field_carrier = (fields @ self.field_matrix.T) * q[:, None]
        field_carrier = np.asarray(field_carrier, dtype=np.float32)

        encoded = np.zeros((count, self.capacity, CARRIER_WIDTH), dtype=np.float32)
        relpos = np.zeros((count, self.capacity, 2), dtype=np.float32)
        distance = np.zeros((count, self.capacity), dtype=np.float32)
        mask = np.zeros((count, self.capacity), dtype=bool)
        source_ids = np.zeros((count, self.capacity), dtype=np.uint64)
        candidate_count = 0
        for row in range(count):
            candidates = self._candidate_indices(float(sx[row]), float(sy[row]), float(effective_radius[row]))
            candidate_count += int(candidates.size)
            if candidates.size == 0:
                continue
            dx = self._periodic_delta(store.x[candidates] - sx[row], self.world_width)
            dy = self._periodic_delta(store.y[candidates] - sy[row], self.world_height)
            dist = np.sqrt(dx.astype(np.float64) ** 2 + dy.astype(np.float64) ** 2)
            within = dist <= float(effective_radius[row]) + 1.0e-7
            candidates = candidates[within]
            if candidates.size == 0:
                continue
            dx = dx[within]
            dy = dy[within]
            dist = dist[within]
            if self.custody_system is not None and self.custody_system.enabled:
                detected = np.asarray([
                    self.custody_system.detected(
                        sensor_quality=float(q[row]), mode=int(store.custody_mode[obj])
                    )
                    for obj in candidates.tolist()
                ], dtype=bool)
                candidates = candidates[detected]
                dx = dx[detected]
                dy = dy[detected]
                dist = dist[detected]
                if candidates.size == 0:
                    continue
            # Physical distance is semantic; object_id is only an invisible tie break.
            order = np.lexsort((store.object_id[candidates], dist))
            take = order[: self.capacity]
            selected = candidates[take]
            n = int(selected.size)
            selected_dist = dist[take].astype(np.float32)
            selected_dx = dx[take].astype(np.float32)
            selected_dy = dy[take].astype(np.float32)
            emission = np.asarray(store.emission_state[selected], dtype=np.float32).copy()
            physical = np.column_stack((
                np.log1p(store.mass[selected]).astype(np.float32),
                np.tanh(store.temperature[selected] / 100.0).astype(np.float32),
                store.integrity[selected],
                store.mobility[selected],
            )).astype(np.float32)
            if self.custody_system is not None and self.custody_system.enabled:
                emission_scale, structure_scale = self.custody_system.exposure_scales(store, selected)
                emission *= emission_scale[:, None]
                physical *= structure_scale[:, None]
            raw = np.column_stack((emission, physical)).astype(np.float32)
            transduced = (raw @ self.object_matrix.T) * q[row]
            attenuation = 1.0 - np.clip(selected_dist / max(float(effective_radius[row]), 1.0e-12), 0.0, 1.0)
            encoded[row, :n] = (transduced * attenuation[:, None]).astype(np.float32)
            relpos[row, :n, 0] = selected_dx / max(float(effective_radius[row]), 1.0e-12)
            relpos[row, :n, 1] = selected_dy / max(float(effective_radius[row]), 1.0e-12)
            distance[row, :n] = selected_dist / max(float(effective_radius[row]), 1.0e-12)
            mask[row, :n] = True
            source_ids[row, :n] = store.object_id[selected]

        batch = EncodedSensoryObservationBatch(
            schema=ENVIRONMENT_OBJECT_OBSERVATION_SCHEMA,
            transduction_schema=str(self.cfg.environment_transduction_schema),
            field_carrier=field_carrier,
            encoded_object=encoded,
            relative_position=relpos,
            relative_distance=distance,
            object_mask=mask,
            source_object_id=source_ids,
            effective_radius=effective_radius,
        )
        self.accounting.record(batch, candidate_count)
        return batch

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": str(self.cfg.environment_object_observation_schema),
            "transduction_schema": str(self.cfg.environment_transduction_schema),
            "radius": float(self.radius),
            "capacity": int(self.capacity),
            "field_feature_width": FIELD_FEATURE_WIDTH,
            "object_feature_width": OBJECT_FEATURE_WIDTH,
            "carrier_width": CARRIER_WIDTH,
            "stable_object_id_subject_visible": False,
            "custody_carrier_id_subject_visible": False,
            "custody_mode_subject_visible": False,
            "custody_exposure_affects_detection_and_carrier": bool(
                self.custody_system is not None and self.custody_system.enabled
            ),
            "slot_order": "distance-then-invisible-object-id-tie-break",
            "subject_specific_quality_gain_and_radius": True,
            "policy_consumer": False,
            "subject_graph_consumer": False,
            "representation_profile_replaceable": True,
            "accounting": {
                "batches": self.accounting.batches,
                "subject_rows": self.accounting.subject_rows,
                "candidate_objects": self.accounting.candidate_objects,
                "observed_objects": self.accounting.observed_objects,
            },
        }


__all__ = [
    "CARRIER_WIDTH",
    "EncodedSensoryObservationBatch",
    "EnvironmentObjectObservationSystem",
    "ENVIRONMENT_OBJECT_OBSERVATION_SCHEMA",
    "ENVIRONMENT_TRANSDUCTION_SCHEMA",
    "FIELD_FEATURE_WIDTH",
    "OBJECT_FEATURE_WIDTH",
]
