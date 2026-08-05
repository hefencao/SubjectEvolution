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
from .subject_vm_eligible_policy_mediation import (
    EligiblePolicyMediationObserver,
    EligiblePolicyPreStep,
    _softmax_probabilities,
)

EXACT_OBSERVER_SCHEMA = "se-subject-vm-exact-registered-policy-state-observer-v1"
EXACT_CELL_SCHEMA = "se-subject-vm-exact-registered-policy-state-cells-v1"


def _array_hash(h: Any, name: str, value: np.ndarray) -> None:
    a = np.ascontiguousarray(value)
    h.update(name.encode()); h.update(b"\0")
    h.update(str(a.dtype).encode()); h.update(b"\0")
    h.update(np.asarray(a.shape, dtype=np.int64).tobytes()); h.update(a.tobytes())


def _state_hash(*, features: np.ndarray, strategy: np.ndarray, mask: np.ndarray,
                knowledge: np.ndarray, subject_vm: np.ndarray, temperature: float) -> str:
    h = hashlib.sha256(b"se-exact-registered-policy-state-v1\0")
    _array_hash(h, "features", np.asarray(features, dtype=np.float32))
    _array_hash(h, "strategy", np.asarray(strategy, dtype=np.float32))
    _array_hash(h, "mask", np.asarray(mask, dtype=np.uint8))
    _array_hash(h, "knowledge", np.asarray(knowledge, dtype=np.float32))
    _array_hash(h, "subject_vm", np.asarray(subject_vm, dtype=np.float32))
    h.update(np.asarray([temperature], dtype=np.float64).tobytes())
    return h.hexdigest()


def _payload(records: list[dict[str, Any]]) -> bytes:
    return json.dumps({"schema": EXACT_CELL_SCHEMA, "records": records},
                      ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode()


def write_exact_cells(path: str | Path, records: list[dict[str, Any]]) -> dict[str, Any]:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    payload = _payload(records)
    with target.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            gz.write(payload)
    return {
        "schema": EXACT_CELL_SCHEMA,
        "path": target.name,
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "uncompressed_sha256": hashlib.sha256(payload).hexdigest(),
        "record_count": len(records),
        "compressed_size_bytes": target.stat().st_size,
        "uncompressed_size_bytes": len(payload),
    }


def read_exact_cells(path: str | Path, *, expected_sha256: str | None = None) -> list[dict[str, Any]]:
    source = Path(path); raw = source.read_bytes()
    if expected_sha256 and hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("exact registered-state sidecar checksum mismatch")
    with source.open("rb") as stream:
        with gzip.GzipFile(filename="", mode="rb", fileobj=stream) as gz:
            value = json.loads(gz.read().decode())
    if value.get("schema") != EXACT_CELL_SCHEMA:
        raise ValueError("unsupported exact registered-state sidecar schema")
    return list(value["records"])


@dataclass(frozen=True)
class ExactPreStep:
    base: EligiblePolicyPreStep
    strategy: np.ndarray


class ExactRegisteredStateObserver(EligiblePolicyMediationObserver):
    def __init__(self, *, source_profile: dict[str, Any], export_cells: bool) -> None:
        super().__init__(source_profile=source_profile)
        self.export_cells = export_cells
        self.cells: dict[tuple[str, int, str], dict[str, Any]] = {}
        self.max_logit_error = 0.0
        self.max_probability_error = 0.0
        self.max_probability_span = 0.0
        self.max_cdf_span = 0.0
        self.eligible_count = 0

    def before_step(self, sim: Simulation, *, before: dict[int, tuple[str, int, int]]) -> ExactPreStep:
        base = super().before_step(sim, before=before)
        g = np.asarray(sim.entities.genotype[base.active_rows], dtype=np.float32)
        strategy = np.ascontiguousarray(
            g[:, ParametricPolicy.STRATEGY_START:ParametricPolicy.STRATEGY_STOP]
            .reshape(base.active_rows.size, len(Action), ParametricPolicy.STRATEGY_FEATURES)
        )
        return ExactPreStep(base, strategy)

    def after_step(self, sim: Simulation, pre: ExactPreStep) -> None:
        super().after_step(sim, pre.base)
        d = sim.last_policy_decision
        if d is None or d.features is None or d.action_mask is None:
            raise ValueError("exact observer requires full policy diagnostics")
        features = np.asarray(d.features, dtype=np.float32)
        mask = np.asarray(d.action_mask, dtype=bool)
        logits = np.asarray(d.logits, dtype=np.float64)
        probs = _softmax_probabilities(logits, mask, sim.cfg.policy.temperature)
        knowledge = np.zeros_like(logits, dtype=np.float32) if d.knowledge_logits is None else np.asarray(d.knowledge_logits, dtype=np.float32)
        subject_vm = np.zeros_like(logits, dtype=np.float32) if d.subject_vm_logits is None else np.asarray(d.subject_vm_logits, dtype=np.float32)
        genetic = np.zeros_like(knowledge, dtype=np.float32)
        for i in range(ParametricPolicy.STRATEGY_FEATURES):
            genetic += pre.strategy[:, :, i] * features[:, i, None]
        reconstructed = np.asarray((genetic + knowledge) + subject_vm, dtype=np.float64)
        self.max_logit_error = max(self.max_logit_error, float(np.max(np.abs(reconstructed - logits), initial=0.0)))
        reconstructed_probs = _softmax_probabilities(reconstructed, mask, sim.cfg.policy.temperature)
        self.max_probability_error = max(self.max_probability_error, float(np.max(np.abs(reconstructed_probs - probs), initial=0.0)))
        intent_by_id = {int(i): int(a) for i, a in zip(np.asarray(sim.last_intents.carrier_id).tolist(), np.asarray(sim.last_intents.action).tolist(), strict=True)}
        actions = np.asarray(d.action, dtype=np.int32)
        r = int(Action.REPRODUCE)
        for i in range(pre.base.active_rows.size):
            if not bool(mask[i, r]):
                continue
            phenotype = pre.base.phenotype[i]
            lineage = int(pre.base.lineage_ids[i])
            state = _state_hash(features=features[i], strategy=pre.strategy[i], mask=mask[i],
                                knowledge=knowledge[i], subject_vm=subject_vm[i],
                                temperature=sim.cfg.policy.temperature)
            key = (phenotype, lineage, state)
            vector = probs[i]
            p = float(vector[r]); lower = float(np.sum(vector[:r])); upper = lower + p
            bucket = self.cells.setdefault(key, {
                "phenotype": phenotype, "lineage_id": lineage,
                "registered_state_sha256": state, "count": 0,
                "reproduction_probability_sum": 0.0,
                "reproduction_probability_min": p, "reproduction_probability_max": p,
                "reproduction_cdf_lower_min": lower, "reproduction_cdf_lower_max": lower,
                "reproduction_cdf_upper_min": upper, "reproduction_cdf_upper_max": upper,
                "policy_selected_reproduce_count": 0, "final_intent_reproduce_count": 0,
            })
            bucket["count"] += 1; bucket["reproduction_probability_sum"] += p
            bucket["reproduction_probability_min"] = min(bucket["reproduction_probability_min"], p)
            bucket["reproduction_probability_max"] = max(bucket["reproduction_probability_max"], p)
            bucket["reproduction_cdf_lower_min"] = min(bucket["reproduction_cdf_lower_min"], lower)
            bucket["reproduction_cdf_lower_max"] = max(bucket["reproduction_cdf_lower_max"], lower)
            bucket["reproduction_cdf_upper_min"] = min(bucket["reproduction_cdf_upper_min"], upper)
            bucket["reproduction_cdf_upper_max"] = max(bucket["reproduction_cdf_upper_max"], upper)
            bucket["policy_selected_reproduce_count"] += int(actions[i] == r)
            bucket["final_intent_reproduce_count"] += int(intent_by_id[int(pre.base.entity_ids[i])] == r)
            self.eligible_count += 1
            self.max_probability_span = max(self.max_probability_span, bucket["reproduction_probability_max"] - bucket["reproduction_probability_min"])
            self.max_cdf_span = max(self.max_cdf_span,
                bucket["reproduction_cdf_lower_max"] - bucket["reproduction_cdf_lower_min"],
                bucket["reproduction_cdf_upper_max"] - bucket["reproduction_cdf_upper_min"])

    def finalize(self) -> dict[str, Any]:
        base = super().finalize()
        records = [self.cells[k] for k in sorted(self.cells)]
        payload = _payload(records)
        result = {
            "schema": EXACT_OBSERVER_SCHEMA,
            "base_observer": base,
            "state_definition": {
                "features": "exact policy-time float32 features",
                "strategy": "exact inherited float32 8x16 strategy",
                "action_mask": "exact authoritative mask",
                "knowledge_logits": "exact float32 residual",
                "subject_vm_logits": "exact float32 residual",
                "temperature": "exact float64",
                "entity_id_tick_random_draw_in_state": False,
                "lineage_id_registered_separately": True,
            },
            "exactness": {
                "maximum_reconstructed_logit_error": self.max_logit_error,
                "maximum_reconstructed_probability_error": self.max_probability_error,
                "maximum_within_cell_probability_span": self.max_probability_span,
                "maximum_within_cell_cdf_span": self.max_cdf_span,
                "eligible_exact_count": self.eligible_count,
                "unique_exact_lineage_state_count": len(records),
            },
            "exact_cells_uncompressed_sha256": hashlib.sha256(payload).hexdigest(),
            "exact_cells_exported": self.export_cells,
        }
        if self.export_cells:
            result["exact_cells"] = records
        return result
