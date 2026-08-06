"""Deterministic temporal-contingency task environments.

The task is an opt-in experimental environment component, not a reward model.
A symmetric two-corridor world contains equal multi-resource terminal bundles.
A balanced cue determines which terminal is hazardous.  Reactive episodes show
that cue again at decision time; delayed episodes hide it after the early cue.
Resource totals, hazard totals, terrain, distance and terminal geometry remain
identical across conditions and latent assignments.

A two-cue XOR generator is included as a later complexity dimension.  It is not
used to qualify the primary single-cue panel.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

import numpy as np

TEMPORAL_CONTINGENCY_SCHEMA = "se-temporal-contingency-environment-v1"
CHOICE_LEFT = 0
CHOICE_RIGHT = 1


@dataclass(frozen=True)
class TemporalContingencyConfig:
    schema: str = TEMPORAL_CONTINGENCY_SCHEMA
    grid_size: int = 17
    corridor_half_length: int = 6
    terminal_radius: int = 1
    hidden_ticks: int = 6
    terminal_resource_bundle: tuple[float, float, float, float] = (0.8, 0.6, 0.7, 0.5)
    wrong_terminal_hazard: float = 0.75

    def validate(self) -> None:
        if self.schema != TEMPORAL_CONTINGENCY_SCHEMA:
            raise ValueError("unsupported temporal-contingency schema")
        if self.grid_size != 17 or self.corridor_half_length != 6 or self.terminal_radius != 1:
            raise ValueError("temporal-contingency geometry changed")
        if self.hidden_ticks not in {4, 6, 8}:
            raise ValueError("temporal-contingency hidden ticks must be 4, 6 or 8")
        bundle = np.asarray(self.terminal_resource_bundle, dtype=np.float64)
        if bundle.shape != (4,) or np.any(~np.isfinite(bundle)) or np.any(bundle <= 0.0):
            raise ValueError("temporal-contingency resource bundle must contain four positive values")
        if not np.isfinite(self.wrong_terminal_hazard) or not 0.0 < self.wrong_terminal_hazard <= 1.0:
            raise ValueError("temporal-contingency hazard must lie in (0, 1]")


@dataclass(frozen=True)
class TemporalContingencyEpisode:
    schema: str
    condition: str
    hidden_ticks: int
    cue_a: int
    cue_b: int | None
    correct_choice: int
    cue_observation: tuple[float, float, float]
    decision_observation: tuple[float, float, float]
    start_cell: int
    left_terminal_cell: int
    right_terminal_cell: int
    movement_distance_left: int
    movement_distance_right: int
    terrain: np.ndarray
    resources: np.ndarray
    hazard: np.ndarray

    def manifest(self) -> dict:
        return {
            "schema": self.schema,
            "condition": self.condition,
            "hidden_ticks": self.hidden_ticks,
            "cue_a": self.cue_a,
            "cue_b": self.cue_b,
            "correct_choice": self.correct_choice,
            "cue_observation": list(self.cue_observation),
            "decision_observation": list(self.decision_observation),
            "start_cell": self.start_cell,
            "left_terminal_cell": self.left_terminal_cell,
            "right_terminal_cell": self.right_terminal_cell,
            "movement_distance_left": self.movement_distance_left,
            "movement_distance_right": self.movement_distance_right,
            "terrain_total": float(np.sum(self.terrain, dtype=np.float64)),
            "resource_totals": [float(v) for v in np.sum(self.resources, axis=(0, 1), dtype=np.float64)],
            "hazard_total": float(np.sum(self.hazard, dtype=np.float64)),
        }

    def consequence(self, choice: int) -> dict[str, object]:
        if choice not in {CHOICE_LEFT, CHOICE_RIGHT}:
            raise ValueError("temporal-contingency choice must be left or right")
        cell = self.left_terminal_cell if choice == CHOICE_LEFT else self.right_terminal_cell
        y, x = divmod(cell, self.terrain.shape[1])
        return {
            "choice": int(choice),
            "correct": bool(choice == self.correct_choice),
            "terminal_cell": int(cell),
            "resource_exposure": [float(v) for v in self.resources[y, x].tolist()],
            "hazard_exposure": float(self.hazard[y, x]),
            "integrity_delta": float(-self.hazard[y, x]),
        }


def _terminal_mask(size: int, center_x: int, center_y: int, radius: int) -> np.ndarray:
    y, x = np.mgrid[0:size, 0:size]
    return (np.abs(x - center_x) <= radius) & (np.abs(y - center_y) <= radius)


def build_episode(
    *,
    condition: Literal["reactive-current-visible", "delayed-single-cue", "delayed-two-cue-composition"],
    cue_a: int,
    cue_b: int | None = None,
    config: TemporalContingencyConfig = TemporalContingencyConfig(),
) -> TemporalContingencyEpisode:
    config.validate()
    if cue_a not in {-1, 1}:
        raise ValueError("cue_a must be -1 or +1")
    if condition == "delayed-two-cue-composition":
        if cue_b not in {-1, 1}:
            raise ValueError("two-cue composition requires cue_b")
        correct = CHOICE_RIGHT if cue_a != cue_b else CHOICE_LEFT
    else:
        if cue_b is not None:
            raise ValueError("single-cue conditions do not accept cue_b")
        correct = CHOICE_RIGHT if cue_a > 0 else CHOICE_LEFT

    size = config.grid_size
    center = size // 2
    left_x = center - config.corridor_half_length
    right_x = center + config.corridor_half_length
    terrain = np.zeros((size, size), dtype=np.float32)
    resources = np.zeros((size, size, 4), dtype=np.float32)
    hazard = np.zeros((size, size), dtype=np.float32)
    left_mask = _terminal_mask(size, left_x, center, config.terminal_radius)
    right_mask = _terminal_mask(size, right_x, center, config.terminal_radius)
    bundle = np.asarray(config.terminal_resource_bundle, dtype=np.float32)
    resources[left_mask] = bundle
    resources[right_mask] = bundle
    wrong_mask = right_mask if correct == CHOICE_LEFT else left_mask
    hazard[wrong_mask] = np.float32(config.wrong_terminal_hazard)

    cue_observation = (1.0, 0.0, 0.0) if cue_a < 0 else (0.0, 1.0, 0.0)
    if condition == "reactive-current-visible":
        decision_observation = cue_observation
    else:
        decision_observation = (0.0, 0.0, 0.0)
    return TemporalContingencyEpisode(
        schema=TEMPORAL_CONTINGENCY_SCHEMA,
        condition=condition,
        hidden_ticks=config.hidden_ticks,
        cue_a=cue_a,
        cue_b=cue_b,
        correct_choice=correct,
        cue_observation=cue_observation,
        decision_observation=decision_observation,
        start_cell=center * size + center,
        left_terminal_cell=center * size + left_x,
        right_terminal_cell=center * size + right_x,
        movement_distance_left=config.corridor_half_length,
        movement_distance_right=config.corridor_half_length,
        terrain=terrain,
        resources=resources,
        hazard=hazard,
    )


def paired_single_cue_episodes(hidden_ticks: int) -> tuple[TemporalContingencyEpisode, ...]:
    cfg = TemporalContingencyConfig(hidden_ticks=hidden_ticks)
    return tuple(
        build_episode(condition=condition, cue_a=cue, config=cfg)
        for cue in (-1, 1)
        for condition in ("reactive-current-visible", "delayed-single-cue")
    )


def two_cue_composition_episodes(hidden_ticks: int) -> tuple[TemporalContingencyEpisode, ...]:
    cfg = TemporalContingencyConfig(hidden_ticks=hidden_ticks)
    return tuple(
        build_episode(
            condition="delayed-two-cue-composition",
            cue_a=cue_a,
            cue_b=cue_b,
            config=cfg,
        )
        for cue_a in (-1, 1)
        for cue_b in (-1, 1)
    )


__all__ = [
    "CHOICE_LEFT",
    "CHOICE_RIGHT",
    "TEMPORAL_CONTINGENCY_SCHEMA",
    "TemporalContingencyConfig",
    "TemporalContingencyEpisode",
    "build_episode",
    "paired_single_cue_episodes",
    "two_cue_composition_episodes",
]
