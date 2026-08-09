"""Inherited ENV-D object-bearing mediation for already-selected locomotor actions.

SUBJ-OM1 does not create a new action category and does not decide that an
object is good or bad.  It selects a visible encoded-object slot using inherited
weights, then produces a signed bearing strength from the same value-free
features.  Positive and negative values can bend an existing locomotor vector
toward or away from the selected bearing.  Stable object IDs and raw material
state are never inputs.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from ..cfg import SimulationConfig
from ..env.object_observation import EncodedSensoryObservationBatch
from ..policy import Action, ParametricPolicy, PolicyDecision
from ..random_api import RandomContext, Stream, categorical_from_logits

SUBJECT_OBJECT_MOVEMENT_MEDIATION_SCHEMA = "inherited-linear-object-bearing-direction-v1"
_MOVEMENT_ACTIONS = (
    int(Action.MOVE_RESOURCE),
    int(Action.MOVE_SOCIAL),
    int(Action.FLEE),
)


@dataclass(frozen=True)
class SubjectObjectMovementDecision:
    selected_slot: np.ndarray
    slot_probability: np.ndarray
    signed_strength: np.ndarray
    applied: np.ndarray
    direction_x: np.ndarray
    direction_y: np.ndarray


@dataclass
class SubjectObjectMovementMediationSystem:
    schema: str
    batches: int = 0
    subject_rows: int = 0
    visible_movement_rows: int = 0
    applied_rows: int = 0
    positive_rows: int = 0
    negative_rows: int = 0
    absolute_strength_total: float = 0.0

    @classmethod
    def from_config(cls, cfg: SimulationConfig) -> "SubjectObjectMovementMediationSystem":
        return cls(schema=str(cfg.policy.subject_object_movement_mediation_schema))

    @property
    def enabled(self) -> bool:
        return self.schema == SUBJECT_OBJECT_MOVEMENT_MEDIATION_SCHEMA

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "batches": int(self.batches),
            "subject_rows": int(self.subject_rows),
            "visible_movement_rows": int(self.visible_movement_rows),
            "applied_rows": int(self.applied_rows),
            "positive_rows": int(self.positive_rows),
            "negative_rows": int(self.negative_rows),
            "absolute_strength_total": float(self.absolute_strength_total),
        }

    @classmethod
    def restore_state(cls, payload: dict[str, Any]) -> "SubjectObjectMovementMediationSystem":
        return cls(
            schema=str(payload["schema"]),
            batches=int(payload.get("batches", 0)),
            subject_rows=int(payload.get("subject_rows", 0)),
            visible_movement_rows=int(payload.get("visible_movement_rows", 0)),
            applied_rows=int(payload.get("applied_rows", 0)),
            positive_rows=int(payload.get("positive_rows", 0)),
            negative_rows=int(payload.get("negative_rows", 0)),
            absolute_strength_total=float(payload.get("absolute_strength_total", 0.0)),
        )

    def clone(self) -> "SubjectObjectMovementMediationSystem":
        return self.restore_state(self.snapshot_state())

    def record(self, decision: SubjectObjectMovementDecision, visible_movement: np.ndarray) -> None:
        self.batches += 1
        self.subject_rows += int(decision.applied.size)
        self.visible_movement_rows += int(np.count_nonzero(visible_movement))
        applied = np.asarray(decision.applied, dtype=bool)
        strength = np.asarray(decision.signed_strength, dtype=np.float64)
        self.applied_rows += int(np.count_nonzero(applied))
        self.positive_rows += int(np.count_nonzero(applied & (strength > 0.0)))
        self.negative_rows += int(np.count_nonzero(applied & (strength < 0.0)))
        self.absolute_strength_total += float(np.abs(strength[applied]).sum(dtype=np.float64))

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "enabled": self.enabled,
            "owner": "subject-inherited-object-bearing-direction-mediator-v1",
            "environment_observation_consumer": self.enabled,
            "subject_graph_consumer": False,
            "raw_object_material_consumer": False,
            "stable_object_id_subject_visible": False,
            "reward_or_utility_input": False,
            "lineage_group_population_outcome_input": False,
            "action_category_resampled": False,
            "eligible_action_categories": ["move_resource", "move_social", "flee"],
            "slot_selection": "inherited-categorical-over-visible-encoded-object-v1",
            "bearing_strength": "inherited-signed-tanh-v1",
            "positive_or_negative_semantics": "unsigned-by-world; sign is inherited and may bend toward or away",
            "gene_count": int(ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_GENES) if self.enabled else 0,
            "batches": int(self.batches),
            "subject_rows": int(self.subject_rows),
            "visible_movement_rows": int(self.visible_movement_rows),
            "applied_rows": int(self.applied_rows),
            "positive_rows": int(self.positive_rows),
            "negative_rows": int(self.negative_rows),
            "absolute_strength_total": float(self.absolute_strength_total),
            "formal_capability_claim_authorized": False,
        }


def _movement_features(
    *,
    observation: EncodedSensoryObservationBatch,
    energy_fraction: np.ndarray,
    store_fraction: np.ndarray,
) -> np.ndarray:
    n, capacity, _ = observation.encoded_object.shape
    return np.concatenate(
        (
            np.ones((n, capacity, 1), dtype=np.float32),
            np.asarray(observation.encoded_object, dtype=np.float32),
            np.asarray(observation.relative_distance, dtype=np.float32)[..., None],
            np.broadcast_to(np.asarray(energy_fraction, dtype=np.float32)[:, None, None], (n, capacity, 1)),
            np.broadcast_to(np.asarray(store_fraction, dtype=np.float32)[:, None, None], (n, capacity, 1)),
        ),
        axis=2,
    )


def mediate_subject_object_movement(
    *,
    cfg: SimulationConfig,
    system: SubjectObjectMovementMediationSystem,
    active: np.ndarray,
    stable_ids: np.ndarray,
    genotype: np.ndarray,
    energy: np.ndarray,
    resource_store: np.ndarray,
    observation: EncodedSensoryObservationBatch,
    decision: PolicyDecision,
    tick: int,
) -> tuple[PolicyDecision, SubjectObjectMovementDecision]:
    rows = np.asarray(active, dtype=np.int32)
    n = int(rows.size)
    base_x = np.asarray(decision.direction_x, dtype=np.float32)
    base_y = np.asarray(decision.direction_y, dtype=np.float32)
    empty = SubjectObjectMovementDecision(
        selected_slot=np.full(n, -1, dtype=np.int16),
        slot_probability=np.zeros(n, dtype=np.float32),
        signed_strength=np.zeros(n, dtype=np.float32),
        applied=np.zeros(n, dtype=bool),
        direction_x=base_x.copy(),
        direction_y=base_y.copy(),
    )
    if not system.enabled or n == 0:
        return decision, empty
    if observation.row_count != n:
        raise ValueError("SUBJ-OM1 observation rows must align with active subjects")

    start = ParametricPolicy.subject_object_movement_gene_start(cfg)
    stop = start + ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_GENES
    genes = np.asarray(genotype[rows, start:stop], dtype=np.float32)
    if genes.shape != (n, ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_GENES):
        raise ValueError("SUBJ-OM1 gene block does not match configured genome")
    fcount = ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_FEATURES
    slot_weights = genes[:, :fcount]
    signed_weights = genes[:, fcount:]

    energy_fraction = np.clip(
        np.asarray(energy[rows], dtype=np.float32) / max(float(cfg.entities.max_energy), 1e-12),
        0.0,
        1.5,
    )
    store_total = np.asarray(resource_store[rows], dtype=np.float32).sum(axis=1, dtype=np.float32)
    store_fraction = np.tanh(np.maximum(store_total, 0.0)).astype(np.float32)
    features = _movement_features(
        observation=observation,
        energy_fraction=energy_fraction,
        store_fraction=store_fraction,
    )
    if features.shape[2] != fcount:
        raise RuntimeError("SUBJ-OM1 feature layout drift")

    object_mask = np.asarray(observation.object_mask, dtype=bool)
    movable = np.isin(np.asarray(decision.action, dtype=np.int16), _MOVEMENT_ACTIONS)
    visible_movement = movable & object_mask.any(axis=1)
    selected = np.full(n, -1, dtype=np.int16)
    slot_probability = np.zeros(n, dtype=np.float32)
    target_rows = np.flatnonzero(visible_movement)
    ctx = RandomContext(cfg.run.seed, int(tick), phase=161, stream=Stream.SUBJECT_OBJECT_MOVEMENT)
    if target_rows.size:
        logits = np.sum(
            features[target_rows] * slot_weights[target_rows, None, :],
            axis=2,
            dtype=np.float32,
        )
        picked, probability, _ = categorical_from_logits(
            ctx,
            np.asarray(stable_ids[rows[target_rows]], dtype=np.uint64),
            logits,
            temperature=cfg.policy.temperature,
            mask=object_mask[target_rows],
            draw_index=0,
            validate_mask=False,
        )
        selected[target_rows] = np.asarray(picked, dtype=np.int16)
        slot_probability[target_rows] = np.asarray(probability, dtype=np.float32)

    signed_strength = np.zeros(n, dtype=np.float32)
    out_x = base_x.copy()
    out_y = base_y.copy()
    applied = np.zeros(n, dtype=bool)
    valid = np.flatnonzero(selected >= 0)
    if valid.size:
        chosen = features[valid, selected[valid]]
        raw_strength = np.sum(signed_weights[valid] * chosen, axis=1, dtype=np.float32)
        signed_strength[valid] = np.tanh(raw_strength).astype(np.float32)
        bearing = np.asarray(observation.relative_position, dtype=np.float32)[valid, selected[valid]]
        bearing_norm = np.hypot(bearing[:, 0], bearing[:, 1])
        bearing_valid = bearing_norm > 1.0e-6
        strength_abs = np.abs(signed_strength[valid])
        candidate = bearing_valid & (strength_abs > 1.0e-6)
        if np.any(candidate):
            vrows = valid[candidate]
            unit_x = bearing[candidate, 0] / bearing_norm[candidate]
            unit_y = bearing[candidate, 1] / bearing_norm[candidate]
            alpha = signed_strength[vrows]
            blend = np.abs(alpha)
            candidate_x = (1.0 - blend) * base_x[vrows] + alpha * unit_x
            candidate_y = (1.0 - blend) * base_y[vrows] + alpha * unit_y
            norm = np.hypot(candidate_x, candidate_y)
            nondegenerate = norm > 1.0e-6
            if np.any(nondegenerate):
                final_rows = vrows[nondegenerate]
                out_x[final_rows] = (candidate_x[nondegenerate] / norm[nondegenerate]).astype(np.float32)
                out_y[final_rows] = (candidate_y[nondegenerate] / norm[nondegenerate]).astype(np.float32)
                applied[final_rows] = True

    mediated = replace(decision, direction_x=out_x, direction_y=out_y)
    result = SubjectObjectMovementDecision(
        selected_slot=selected,
        slot_probability=slot_probability,
        signed_strength=signed_strength,
        applied=applied,
        direction_x=out_x,
        direction_y=out_y,
    )
    system.record(result, visible_movement)
    return mediated, result


__all__ = [
    "SUBJECT_OBJECT_MOVEMENT_MEDIATION_SCHEMA",
    "SubjectObjectMovementDecision",
    "SubjectObjectMovementMediationSystem",
    "mediate_subject_object_movement",
]
