"""Read-only eligible-state and reproduction-propensity observer.

The observer runs only inside declared ThoughtEvent studies.  It snapshots the
beginning-of-tick entity state, then consumes the exact policy decision emitted
for that same active-row ordering.  It never changes logits, masks, categorical
sampling, intents, lifecycle resolution or world state.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from ..policy import Action, ParametricPolicy
from ..runtime.reproduction import reproduction_energy_requirement
from ..runtime.sim import Simulation
from .subject_vm_thought_event_t19_lineage_frequency import PHENOTYPES

OBSERVER_SCHEMA = "se-subject-vm-eligible-policy-mediation-observer-v1"

ENERGY_MARGIN_RATIO_EDGES = (0.02, 0.05, 0.10, 0.20, 0.50, 1.00)
FERTILITY_EDGES = (0.55, 0.65, 0.80, 1.00, 1.50, 2.00)
AGE_EDGES = (40.0, 80.0, 160.0, 240.0, 360.0)
LOCAL_RESOURCE_EDGES = (0.05, 0.15, 0.30, 0.60, 1.00)
SCARCITY_EDGES = (0.10, 0.25, 0.50, 0.75, 0.90)

_SUM_KEYS = (
    "beginning_energy",
    "policy_energy",
    "energy_requirement",
    "policy_energy_margin_ratio",
    "beginning_fertility",
    "policy_fertility_feature",
    "age",
    "generation",
    "local_resource",
    "scarcity",
    "resource_store_total",
    "reproduction_probability",
    "reproduction_logit_margin",
)


def _zeros_float() -> dict[str, float]:
    return {name: 0.0 for name in _SUM_KEYS}


def _empty_bucket() -> dict[str, Any]:
    return {
        "eligible_count": 0,
        "beginning_eligible_count": 0,
        "beginning_to_policy_lost_count": 0,
        "beginning_to_policy_gained_count": 0,
        "policy_selected_reproduce_count": 0,
        "final_intent_reproduce_count": 0,
        "reproduction_probability_sum": 0.0,
        "reproduction_probability_squared_sum": 0.0,
        "state_sum": _zeros_float(),
        "state_squared_sum": _zeros_float(),
    }


def _bin(value: float, edges: tuple[float, ...]) -> int:
    return int(np.searchsorted(np.asarray(edges, dtype=np.float64), value, side="right"))


def _cell_bucket() -> dict[str, Any]:
    return {
        "count": 0,
        "reproduction_probability_sum": 0.0,
        "policy_selected_reproduce_count": 0,
        "final_intent_reproduce_count": 0,
    }


def _add_cell(target: dict[tuple[Any, ...], dict[str, Any]], key: tuple[Any, ...], *, probability: float, policy_selected: bool, final_intent: bool) -> None:
    bucket = target.setdefault(key, _cell_bucket())
    bucket["count"] += 1
    bucket["reproduction_probability_sum"] += float(probability)
    bucket["policy_selected_reproduce_count"] += int(policy_selected)
    bucket["final_intent_reproduce_count"] += int(final_intent)


def _softmax_probabilities(logits: np.ndarray, mask: np.ndarray, temperature: float) -> np.ndarray:
    raw = np.asarray(logits, dtype=np.float64)
    valid = np.asarray(mask, dtype=bool)
    if raw.ndim != 2 or valid.shape != raw.shape:
        raise ValueError("eligible policy observer requires aligned logits and mask")
    scaled = np.where(valid, raw / float(temperature), -np.inf)
    maximum = np.max(scaled, axis=1, keepdims=True)
    shifted = scaled - maximum
    exp = np.where(valid, np.exp(shifted), 0.0)
    denominator = np.sum(exp, axis=1, keepdims=True)
    if np.any(denominator <= 0.0):
        raise ValueError("eligible policy observer found a row without legal actions")
    return exp / denominator


@dataclass(frozen=True)
class EligiblePolicyPreStep:
    active_rows: np.ndarray
    entity_ids: np.ndarray
    lineage_ids: np.ndarray
    generation: np.ndarray
    phenotype: tuple[str, ...]
    energy: np.ndarray
    energy_requirement: np.ndarray
    fertility: np.ndarray
    age: np.ndarray
    resource_store_total: np.ndarray
    beginning_eligible_mask: np.ndarray


class EligiblePolicyMediationObserver:
    """Aggregate exact full-policy reproduction propensity over eligible rows."""

    def __init__(self, *, source_profile: dict[str, Any]) -> None:
        self._lineage_to_phenotype = {
            int(key): str(value)
            for key, value in source_profile["founder_lineage_to_phenotype"].items()
        }
        self._by_phenotype = {name: _empty_bucket() for name in PHENOTYPES}
        self._lineage_cells: dict[tuple[Any, ...], dict[str, Any]] = {}
        self._state_cells: dict[tuple[Any, ...], dict[str, Any]] = {}
        self._lineage_state_cells: dict[tuple[Any, ...], dict[str, Any]] = {}
        self._maximum_selected_probability_error = 0.0
        self._maximum_probability_row_sum_error = 0.0
        self._active_alignment_exact = True
        self._beginning_eligibility_matches_policy_mask = True
        self._policy_selected_matches_final_intent = True
        self._finite_probability_payload = True
        self._subject_vm_logit_nonzero_count = 0
        self._knowledge_logit_nonzero_count = 0
        self._observed_ticks = 0

    def before_step(self, sim: Simulation, *, before: dict[int, tuple[str, int, int]]) -> EligiblePolicyPreStep:
        rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
        entity_ids = np.asarray(sim.entities.entity_id[rows], dtype=np.uint64).copy()
        lineage_ids = np.asarray(sim.entities.lineage_id[rows], dtype=np.uint64).copy()
        generation = np.asarray(sim.entities.generation[rows], dtype=np.uint32).copy()
        phenotype: list[str] = []
        for entity_id, lineage_id, row_generation in zip(
            entity_ids.tolist(), lineage_ids.tolist(), generation.tolist(), strict=True
        ):
            info = before.get(int(entity_id))
            if info is None:
                raise ValueError("eligible policy observer pre-step entity missing from snapshot")
            mapped = self._lineage_to_phenotype.get(int(lineage_id))
            if mapped not in self._by_phenotype:
                raise ValueError("eligible policy observer lineage has no registered phenotype")
            if info[0] != mapped or int(info[1]) != int(lineage_id) or int(info[2]) != int(row_generation):
                raise ValueError("eligible policy observer snapshot identity mismatch")
            phenotype.append(mapped)
        genotype = np.asarray(sim.entities.genotype[rows], dtype=np.float32)
        requirement = np.asarray(
            reproduction_energy_requirement(genotype, sim.cfg), dtype=np.float64
        )
        energy = np.asarray(sim.entities.energy[rows], dtype=np.float64).copy()
        fertility = np.asarray(sim.entities.fertility[rows], dtype=np.float64).copy()
        eligible = (energy >= requirement) & (fertility >= 0.5)
        if hasattr(sim.entities, "resource_store"):
            resource_store_total = np.sum(
                np.asarray(sim.entities.resource_store[rows], dtype=np.float64), axis=1
            )
        else:
            resource_store_total = np.zeros(rows.size, dtype=np.float64)
        return EligiblePolicyPreStep(
            active_rows=rows,
            entity_ids=entity_ids,
            lineage_ids=lineage_ids,
            generation=generation,
            phenotype=tuple(phenotype),
            energy=energy,
            energy_requirement=requirement,
            fertility=fertility,
            age=np.asarray(sim.entities.age[rows], dtype=np.float64).copy(),
            resource_store_total=resource_store_total,
            beginning_eligible_mask=eligible,
        )

    def after_step(self, sim: Simulation, pre: EligiblePolicyPreStep) -> None:
        decision = sim.last_policy_decision
        if decision is None or decision.features is None or decision.action_mask is None:
            raise ValueError("eligible policy observer requires full CPU policy diagnostics")
        active = np.asarray(sim.last_active, dtype=np.int32)
        if not np.array_equal(active, pre.active_rows):
            self._active_alignment_exact = False
            raise ValueError("eligible policy observer active-row alignment changed")
        features = np.asarray(decision.features, dtype=np.float64)
        logits = np.asarray(decision.logits, dtype=np.float64)
        mask = np.asarray(decision.action_mask, dtype=bool)
        actions = np.asarray(decision.action, dtype=np.int32)
        selected_probability = np.asarray(decision.probability, dtype=np.float64)
        expected_shape = (pre.active_rows.size, len(Action))
        if logits.shape != expected_shape or mask.shape != expected_shape:
            raise ValueError("eligible policy observer decision shape mismatch")
        if features.shape != (pre.active_rows.size, ParametricPolicy.STRATEGY_FEATURES):
            raise ValueError("eligible policy observer feature shape mismatch")
        probabilities = _softmax_probabilities(logits, mask, sim.cfg.policy.temperature)
        self._finite_probability_payload = self._finite_probability_payload and bool(
            np.all(np.isfinite(probabilities))
        )
        selected_full = probabilities[np.arange(actions.size), actions]
        self._maximum_selected_probability_error = max(
            self._maximum_selected_probability_error,
            float(np.max(np.abs(selected_full - selected_probability), initial=0.0)),
        )
        self._maximum_probability_row_sum_error = max(
            self._maximum_probability_row_sum_error,
            float(np.max(np.abs(np.sum(probabilities, axis=1) - 1.0), initial=0.0)),
        )
        reproduce_mask = mask[:, int(Action.REPRODUCE)]
        if not np.array_equal(reproduce_mask, pre.beginning_eligible_mask):
            self._beginning_eligibility_matches_policy_mask = False

        intent_by_id = {
            int(entity_id): int(action)
            for entity_id, action in zip(
                np.asarray(sim.last_intents.carrier_id, dtype=np.uint64).tolist(),
                np.asarray(sim.last_intents.action, dtype=np.int32).tolist(),
                strict=True,
            )
        }
        final_actions = np.asarray(
            [intent_by_id[int(entity_id)] for entity_id in pre.entity_ids.tolist()],
            dtype=np.int32,
        )
        if not np.array_equal(actions, final_actions):
            self._policy_selected_matches_final_intent = False

        if decision.subject_vm_logits is not None:
            subject_vm_logits = np.asarray(decision.subject_vm_logits, dtype=np.float64)
            self._subject_vm_logit_nonzero_count += int(np.count_nonzero(subject_vm_logits))
        if decision.knowledge_logits is not None:
            knowledge_logits = np.asarray(decision.knowledge_logits, dtype=np.float64)
            self._knowledge_logit_nonzero_count += int(np.count_nonzero(knowledge_logits))

        reproduce_probability = probabilities[:, int(Action.REPRODUCE)]
        clipped = np.clip(reproduce_probability, 1e-300, 1.0 - 1e-15)
        logit_margin = np.log(clipped) - np.log1p(-clipped)
        local_resource = features[:, 5]
        scarcity = features[:, 4]
        policy_energy = features[:, 1] * float(sim.cfg.entities.max_energy)
        policy_fertility = features[:, 3]
        for index in range(pre.active_rows.size):
            phenotype = pre.phenotype[index]
            bucket = self._by_phenotype[phenotype]
            beginning_eligible = bool(pre.beginning_eligible_mask[index])
            policy_eligible = bool(reproduce_mask[index])
            bucket["beginning_eligible_count"] += int(beginning_eligible)
            bucket["beginning_to_policy_lost_count"] += int(beginning_eligible and not policy_eligible)
            bucket["beginning_to_policy_gained_count"] += int(policy_eligible and not beginning_eligible)
            if not policy_eligible:
                continue
            lineage_id = int(pre.lineage_ids[index])
            generation = int(pre.generation[index])
            founder = int(generation == 0)
            requirement = max(float(pre.energy_requirement[index]), 1e-12)
            margin_ratio = max(float(policy_energy[index] - requirement) / requirement, 0.0)
            probability = float(reproduce_probability[index])
            policy_selected = bool(actions[index] == int(Action.REPRODUCE))
            final_intent = bool(final_actions[index] == int(Action.REPRODUCE))
            values = {
                "beginning_energy": float(pre.energy[index]),
                "policy_energy": float(policy_energy[index]),
                "energy_requirement": float(pre.energy_requirement[index]),
                "policy_energy_margin_ratio": margin_ratio,
                "beginning_fertility": float(pre.fertility[index]),
                "policy_fertility_feature": float(policy_fertility[index]),
                "age": float(pre.age[index]),
                "generation": float(generation),
                "local_resource": float(local_resource[index]),
                "scarcity": float(scarcity[index]),
                "resource_store_total": float(pre.resource_store_total[index]),
                "reproduction_probability": probability,
                "reproduction_logit_margin": float(logit_margin[index]),
            }
            bucket = self._by_phenotype[phenotype]
            bucket["eligible_count"] += 1
            bucket["policy_selected_reproduce_count"] += int(policy_selected)
            bucket["final_intent_reproduce_count"] += int(final_intent)
            bucket["reproduction_probability_sum"] += probability
            bucket["reproduction_probability_squared_sum"] += probability * probability
            for name, value in values.items():
                bucket["state_sum"][name] += value
                bucket["state_squared_sum"][name] += value * value

            bins = (
                _bin(margin_ratio, ENERGY_MARGIN_RATIO_EDGES),
                _bin(float(policy_fertility[index]), FERTILITY_EDGES),
                _bin(float(pre.age[index]), AGE_EDGES),
                _bin(float(local_resource[index]), LOCAL_RESOURCE_EDGES),
                _bin(float(scarcity[index]), SCARCITY_EDGES),
            )
            _add_cell(
                self._lineage_cells,
                (phenotype, lineage_id),
                probability=probability,
                policy_selected=policy_selected,
                final_intent=final_intent,
            )
            _add_cell(
                self._state_cells,
                (phenotype, founder, *bins),
                probability=probability,
                policy_selected=policy_selected,
                final_intent=final_intent,
            )
            _add_cell(
                self._lineage_state_cells,
                (phenotype, lineage_id, founder, *bins),
                probability=probability,
                policy_selected=policy_selected,
                final_intent=final_intent,
            )
        self._observed_ticks += 1

    @staticmethod
    def _records(cells: dict[tuple[Any, ...], dict[str, Any]], fields: tuple[str, ...]) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        for key in sorted(cells):
            record = {name: value for name, value in zip(fields, key, strict=True)}
            record.update(cells[key])
            result.append(record)
        return result

    def finalize(self) -> dict[str, Any]:
        return {
            "schema": OBSERVER_SCHEMA,
            "observed_ticks": int(self._observed_ticks),
            "dedicated_reproduction_cooldown_state_available": False,
            "beginning_eligibility_definition": "energy requirement and fertility >= 0.5 before pre-step metabolism",
            "policy_eligibility_definition": "authoritative Action.REPRODUCE mask after pre-step metabolism",
            "full_reproduction_probability_definition": "masked softmax probability for Action.REPRODUCE",
            "state_bins": {
                "energy_margin_ratio_edges": list(ENERGY_MARGIN_RATIO_EDGES),
                "fertility_edges": list(FERTILITY_EDGES),
                "age_edges": list(AGE_EDGES),
                "local_resource_edges": list(LOCAL_RESOURCE_EDGES),
                "scarcity_edges": list(SCARCITY_EDGES),
            },
            "exactness": {
                "active_alignment_exact": bool(self._active_alignment_exact),
                "beginning_eligibility_matches_policy_mask": bool(self._beginning_eligibility_matches_policy_mask),
                "policy_reproduction_mask_is_authoritative": True,
                "policy_selected_matches_final_intent": bool(self._policy_selected_matches_final_intent),
                "finite_probability_payload": bool(self._finite_probability_payload),
                "maximum_selected_probability_error": float(self._maximum_selected_probability_error),
                "maximum_probability_row_sum_error": float(self._maximum_probability_row_sum_error),
                "subject_vm_logit_nonzero_count": int(self._subject_vm_logit_nonzero_count),
                "knowledge_logit_nonzero_count": int(self._knowledge_logit_nonzero_count),
            },
            "by_phenotype": self._by_phenotype,
            "lineage_cells": self._records(
                self._lineage_cells,
                ("phenotype", "lineage_id"),
            ),
            "state_cells": self._records(
                self._state_cells,
                (
                    "phenotype",
                    "founder",
                    "energy_margin_bin",
                    "fertility_bin",
                    "age_bin",
                    "local_resource_bin",
                    "scarcity_bin",
                ),
            ),
            "lineage_state_cells": self._records(
                self._lineage_state_cells,
                (
                    "phenotype",
                    "lineage_id",
                    "founder",
                    "energy_margin_bin",
                    "fertility_bin",
                    "age_bin",
                    "local_resource_bin",
                    "scarcity_bin",
                ),
            ),
        }


__all__ = [
    "AGE_EDGES",
    "ENERGY_MARGIN_RATIO_EDGES",
    "EligiblePolicyMediationObserver",
    "FERTILITY_EDGES",
    "LOCAL_RESOURCE_EDGES",
    "OBSERVER_SCHEMA",
    "SCARCITY_EDGES",
]
