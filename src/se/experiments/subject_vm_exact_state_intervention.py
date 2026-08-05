from __future__ import annotations

from dataclasses import dataclass
import gzip
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action, ParametricPolicy
from ..runtime.sim import Simulation
from .subject_vm_eligible_policy_mediation import _softmax_probabilities
from .subject_vm_exact_registered_state import _state_hash

INTERVENTION_PAYLOAD_SCHEMA = "se-subject-vm-exact-policy-state-intervention-payload-v1"
TARGET_OBSERVER_SCHEMA = "se-subject-vm-targeted-exact-policy-state-observer-v1"


def _payload_bytes(records: list[dict[str, Any]]) -> bytes:
    return json.dumps(
        {"schema": INTERVENTION_PAYLOAD_SCHEMA, "records": records},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()


def write_intervention_payloads(
    path: str | Path,
    records: list[dict[str, Any]],
) -> dict[str, Any]:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = _payload_bytes(records)
    with target.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as stream:
            stream.write(payload)
    return {
        "schema": INTERVENTION_PAYLOAD_SCHEMA,
        "path": target.name,
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "uncompressed_sha256": hashlib.sha256(payload).hexdigest(),
        "record_count": len(records),
        "compressed_size_bytes": target.stat().st_size,
        "uncompressed_size_bytes": len(payload),
    }


def read_intervention_payloads(
    path: str | Path,
    *,
    expected_sha256: str | None = None,
) -> list[dict[str, Any]]:
    source = Path(path)
    raw = source.read_bytes()
    if expected_sha256 is not None and hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("intervention payload checksum mismatch")
    with source.open("rb") as handle:
        with gzip.GzipFile(filename="", mode="rb", fileobj=handle) as stream:
            value = json.loads(stream.read().decode())
    if value.get("schema") != INTERVENTION_PAYLOAD_SCHEMA:
        raise ValueError("unsupported intervention payload schema")
    return list(value["records"])


def _as_float32(value: Any) -> np.ndarray:
    return np.asarray(value, dtype=np.float32)


def _as_bool(value: Any) -> np.ndarray:
    return np.asarray(value, dtype=bool)


def policy_probabilities_from_payload(payload: dict[str, Any]) -> np.ndarray:
    features = _as_float32(payload["features"])
    strategy = _as_float32(payload["strategy"])
    mask = _as_bool(payload["action_mask"])
    knowledge = _as_float32(payload["knowledge_logits"])
    subject_vm = _as_float32(payload["subject_vm_logits"])
    genetic = np.sum(strategy * features[None, :], axis=1, dtype=np.float32)
    logits = np.asarray((genetic + knowledge) + subject_vm, dtype=np.float64)[None, :]
    return _softmax_probabilities(
        logits,
        mask[None, :],
        float(payload["temperature"]),
    )[0]


def reproduce_probability_from_payload(payload: dict[str, Any]) -> float:
    return float(policy_probabilities_from_payload(payload)[int(Action.REPRODUCE)])


def payload_state_sha256(payload: dict[str, Any]) -> str:
    return _state_hash(
        features=_as_float32(payload["features"]),
        strategy=_as_float32(payload["strategy"]),
        mask=_as_bool(payload["action_mask"]),
        knowledge=_as_float32(payload["knowledge_logits"]),
        subject_vm=_as_float32(payload["subject_vm_logits"]),
        temperature=float(payload["temperature"]),
    )


def intervene(
    base: dict[str, Any],
    *,
    features: dict[str, Any] | None = None,
    strategy: dict[str, Any] | None = None,
    action_mask: dict[str, Any] | None = None,
    residuals: dict[str, Any] | None = None,
    temperature: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "features": list((features or base)["features"]),
        "strategy": [list(row) for row in (strategy or base)["strategy"]],
        "action_mask": list((action_mask or base)["action_mask"]),
        "knowledge_logits": list((residuals or base)["knowledge_logits"]),
        "subject_vm_logits": list((residuals or base)["subject_vm_logits"]),
        "temperature": float((temperature or base)["temperature"]),
    }


@dataclass(frozen=True)
class InterventionSelection:
    family_id: str
    phenotype: str
    lineage_id: int
    allowed_state_sha256: frozenset[str]
    target_count: int


@dataclass(frozen=True)
class TargetPreStep:
    active_rows: np.ndarray
    entity_ids: np.ndarray
    target_indices: np.ndarray
    target_phenotypes: tuple[str, ...]
    target_lineages: np.ndarray
    target_strategy: np.ndarray


class ExactStateInterventionObserver:
    """Capture first pre-registered T25 states reached on selected lineages."""

    def __init__(
        self,
        *,
        source_profile: dict[str, Any],
        selections: list[InterventionSelection],
    ) -> None:
        self._lineage_to_phenotype = {
            int(key): str(value)
            for key, value in source_profile["founder_lineage_to_phenotype"].items()
        }
        self._selections: dict[tuple[str, int], InterventionSelection] = {}
        for selection in selections:
            key = (selection.phenotype, int(selection.lineage_id))
            if key in self._selections:
                raise ValueError("duplicate intervention selection lineage")
            if selection.target_count <= 0:
                raise ValueError("intervention selection target_count must be positive")
            self._selections[key] = selection
        self._target_lineages = {key[1] for key in self._selections}
        self._selected_hashes: dict[str, set[str]] = {
            item.family_id: set() for item in selections
        }
        self._captured: dict[str, dict[str, Any]] = {}
        self._observed_ticks = 0
        self._active_alignment_exact = True
        self._policy_selected_matches_final_intent = True
        self._finite_probability_payload = True
        self._maximum_selected_probability_error = 0.0
        self._maximum_probability_row_sum_error = 0.0
        self._maximum_reconstructed_logit_error = 0.0
        self._maximum_reconstructed_probability_error = 0.0
        self._maximum_payload_probability_error = 0.0
        self._maximum_payload_state_hash_error = 0
        self._subject_vm_logit_nonzero_count = 0
        self._knowledge_logit_nonzero_count = 0

    @property
    def all_targets_reached(self) -> bool:
        return all(
            len(self._selected_hashes[item.family_id]) >= item.target_count
            for item in self._selections.values()
        )

    def before_step(
        self,
        sim: Simulation,
        *,
        before: dict[int, tuple[str, int, int]],
    ) -> TargetPreStep:
        rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
        entity_ids = np.asarray(sim.entities.entity_id[rows], dtype=np.uint64).copy()
        lineage_ids = np.asarray(sim.entities.lineage_id[rows], dtype=np.uint64).copy()
        target_indices = np.asarray(
            [
                index
                for index, lineage in enumerate(lineage_ids.tolist())
                if int(lineage) in self._target_lineages
            ],
            dtype=np.int32,
        )
        phenotypes: list[str] = []
        for index in target_indices.tolist():
            entity_id = int(entity_ids[index])
            lineage_id = int(lineage_ids[index])
            info = before.get(entity_id)
            mapped = self._lineage_to_phenotype.get(lineage_id)
            if info is None or mapped is None or info[0] != mapped:
                raise ValueError("T26 target identity mismatch")
            phenotypes.append(mapped)
        genotype = np.asarray(sim.entities.genotype[rows[target_indices]], dtype=np.float32)
        strategy = np.ascontiguousarray(
            genotype[:, ParametricPolicy.STRATEGY_START:ParametricPolicy.STRATEGY_STOP]
            .reshape(
                target_indices.size,
                len(Action),
                ParametricPolicy.STRATEGY_FEATURES,
            )
        )
        return TargetPreStep(
            active_rows=rows,
            entity_ids=entity_ids,
            target_indices=target_indices,
            target_phenotypes=tuple(phenotypes),
            target_lineages=lineage_ids[target_indices].copy(),
            target_strategy=strategy,
        )

    def after_step(self, sim: Simulation, pre: TargetPreStep) -> None:
        decision = sim.last_policy_decision
        if decision is None or decision.features is None or decision.action_mask is None:
            raise ValueError("T26 observer requires full policy diagnostics")
        active = np.asarray(sim.last_active, dtype=np.int32)
        if not np.array_equal(active, pre.active_rows):
            self._active_alignment_exact = False
            raise ValueError("T26 active-row alignment changed")
        features = np.asarray(decision.features, dtype=np.float32)
        mask = np.asarray(decision.action_mask, dtype=bool)
        logits = np.asarray(decision.logits, dtype=np.float64)
        probabilities = _softmax_probabilities(logits, mask, sim.cfg.policy.temperature)
        actions = np.asarray(decision.action, dtype=np.int32)
        selected_probability = np.asarray(decision.probability, dtype=np.float64)
        selected_full = probabilities[np.arange(actions.size), actions]
        self._maximum_selected_probability_error = max(
            self._maximum_selected_probability_error,
            float(np.max(np.abs(selected_full - selected_probability), initial=0.0)),
        )
        self._maximum_probability_row_sum_error = max(
            self._maximum_probability_row_sum_error,
            float(np.max(np.abs(np.sum(probabilities, axis=1) - 1.0), initial=0.0)),
        )
        self._finite_probability_payload = self._finite_probability_payload and bool(
            np.all(np.isfinite(probabilities))
        )
        knowledge = (
            np.zeros_like(logits, dtype=np.float32)
            if decision.knowledge_logits is None
            else np.asarray(decision.knowledge_logits, dtype=np.float32)
        )
        subject_vm = (
            np.zeros_like(logits, dtype=np.float32)
            if decision.subject_vm_logits is None
            else np.asarray(decision.subject_vm_logits, dtype=np.float32)
        )
        self._knowledge_logit_nonzero_count += int(np.count_nonzero(knowledge))
        self._subject_vm_logit_nonzero_count += int(np.count_nonzero(subject_vm))
        intent_by_id = {
            int(entity_id): int(action)
            for entity_id, action in zip(
                np.asarray(sim.last_intents.carrier_id, dtype=np.uint64).tolist(),
                np.asarray(sim.last_intents.action, dtype=np.int32).tolist(),
                strict=True,
            )
        }
        reproduce = int(Action.REPRODUCE)
        for local_index, active_index in enumerate(pre.target_indices.tolist()):
            if not bool(mask[active_index, reproduce]):
                continue
            phenotype = pre.target_phenotypes[local_index]
            lineage_id = int(pre.target_lineages[local_index])
            selection = self._selections.get((phenotype, lineage_id))
            if selection is None:
                continue
            selected = self._selected_hashes[selection.family_id]
            if len(selected) >= selection.target_count:
                continue
            strategy = pre.target_strategy[local_index]
            state_sha256 = _state_hash(
                features=features[active_index],
                strategy=strategy,
                mask=mask[active_index],
                knowledge=knowledge[active_index],
                subject_vm=subject_vm[active_index],
                temperature=sim.cfg.policy.temperature,
            )
            if state_sha256 not in selection.allowed_state_sha256 or state_sha256 in selected:
                continue
            genetic = np.sum(
                strategy * features[active_index][None, :], axis=1, dtype=np.float32
            )
            reconstructed_logits = np.asarray(
                (genetic + knowledge[active_index]) + subject_vm[active_index],
                dtype=np.float64,
            )
            self._maximum_reconstructed_logit_error = max(
                self._maximum_reconstructed_logit_error,
                float(np.max(np.abs(reconstructed_logits - logits[active_index]), initial=0.0)),
            )
            reconstructed_probabilities = _softmax_probabilities(
                reconstructed_logits[None, :],
                mask[active_index][None, :],
                sim.cfg.policy.temperature,
            )[0]
            self._maximum_reconstructed_probability_error = max(
                self._maximum_reconstructed_probability_error,
                float(np.max(np.abs(reconstructed_probabilities - probabilities[active_index]), initial=0.0)),
            )
            rank = len(selected) + 1
            target_id = f"{selection.family_id}:rank-{rank}"
            entity_id = int(pre.entity_ids[active_index])
            if int(actions[active_index]) != intent_by_id[entity_id]:
                self._policy_selected_matches_final_intent = False
            payload = {
                "target_id": target_id,
                "family_id": selection.family_id,
                "rank": rank,
                "phenotype": phenotype,
                "lineage_id": lineage_id,
                "registered_state_sha256": state_sha256,
                "features": features[active_index].astype(float).tolist(),
                "strategy": strategy.astype(float).tolist(),
                "action_mask": mask[active_index].astype(bool).tolist(),
                "knowledge_logits": knowledge[active_index].astype(float).tolist(),
                "subject_vm_logits": subject_vm[active_index].astype(float).tolist(),
                "temperature": float(sim.cfg.policy.temperature),
                "reproduction_probability": float(probabilities[active_index, reproduce]),
            }
            self._maximum_payload_state_hash_error = max(
                self._maximum_payload_state_hash_error,
                int(payload_state_sha256(payload) != state_sha256),
            )
            self._maximum_payload_probability_error = max(
                self._maximum_payload_probability_error,
                abs(
                    reproduce_probability_from_payload(payload)
                    - payload["reproduction_probability"]
                ),
            )
            selected.add(state_sha256)
            self._captured[target_id] = payload
        self._observed_ticks += 1

    def finalize(self) -> dict[str, Any]:
        records = [self._captured[key] for key in sorted(self._captured)]
        families = {
            item.family_id: {
                "phenotype": item.phenotype,
                "lineage_id": int(item.lineage_id),
                "allowed_state_count": len(item.allowed_state_sha256),
                "target_count": int(item.target_count),
                "captured_count": len(self._selected_hashes[item.family_id]),
                "all_targets_reached": (
                    len(self._selected_hashes[item.family_id]) >= item.target_count
                ),
            }
            for item in sorted(self._selections.values(), key=lambda value: value.family_id)
        }
        return {
            "schema": TARGET_OBSERVER_SCHEMA,
            "observed_ticks": int(self._observed_ticks),
            "selection_rule": (
                "first unique eligible exact states encountered in deterministic replay "
                "that belong to the frozen T25 allowed set"
            ),
            "state_definition": {
                "features": "exact policy-time float32 features",
                "strategy": "exact inherited float32 8x16 strategy",
                "action_mask": "exact authoritative mask",
                "knowledge_logits": "exact float32 residual",
                "subject_vm_logits": "exact float32 residual",
                "temperature": "exact float64",
            },
            "exactness": {
                "active_alignment_exact": bool(self._active_alignment_exact),
                "policy_selected_matches_final_intent": bool(
                    self._policy_selected_matches_final_intent
                ),
                "finite_probability_payload": bool(self._finite_probability_payload),
                "maximum_selected_probability_error": float(
                    self._maximum_selected_probability_error
                ),
                "maximum_probability_row_sum_error": float(
                    self._maximum_probability_row_sum_error
                ),
                "maximum_reconstructed_logit_error": float(
                    self._maximum_reconstructed_logit_error
                ),
                "maximum_reconstructed_probability_error": float(
                    self._maximum_reconstructed_probability_error
                ),
                "knowledge_logit_nonzero_count": int(
                    self._knowledge_logit_nonzero_count
                ),
                "subject_vm_logit_nonzero_count": int(
                    self._subject_vm_logit_nonzero_count
                ),
            },
            "intervention_targets": {
                "families": families,
                "registered_family_count": len(families),
                "captured_target_count": len(records),
                "all_targets_reached": all(
                    value["all_targets_reached"] for value in families.values()
                ),
                "maximum_payload_probability_error": float(
                    self._maximum_payload_probability_error
                ),
                "maximum_payload_state_hash_error": int(
                    self._maximum_payload_state_hash_error
                ),
            },
            "intervention_payloads": records,
        }


__all__ = [
    "ExactStateInterventionObserver",
    "INTERVENTION_PAYLOAD_SCHEMA",
    "InterventionSelection",
    "TARGET_OBSERVER_SCHEMA",
    "intervene",
    "payload_state_sha256",
    "policy_probabilities_from_payload",
    "read_intervention_payloads",
    "reproduce_probability_from_payload",
    "write_intervention_payloads",
]
