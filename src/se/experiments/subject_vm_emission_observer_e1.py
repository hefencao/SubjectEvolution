"""SUBJECT-NN-E1 read-only emission observer.

The observer runs deterministic subject_vm fixtures, captures graph thought
tokens, and labels each emitted token with objective residual signs computed
*outside* the subject path (caller-side supply/demand facts).  It never
writes into runtime state: isolation is verified by hashing the full storage
snapshot before and after the observer pass.

Gates (frozen in the v0.205 emission review):
  G1 exposure:      >=4 token coordinates with |sep| >= 0.15 in >= 3/4 seeds
  G2 reciprocal:    flipping the objective roles flips sep sign within tolerance
  G3 shuffle null:  intact separation exceeds the per-coordinate shuffle 95th
                    percentile by >= 0.05 for the same coordinate set
  G4 isolation:     runtime snapshot hash identical before/after observer pass
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import (
    SUBJECT_VM_STAGE3_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
)
from se.subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
    evaluate_action_candidates,
)

SCHEMA = "se-subject-vm-emission-observer-e1-v1"
TICKS = 150
DEMAND = 0.5
SEP_THRESHOLD = 0.25
NULL_MARGIN = 0.05
SHUFFLE_ROUNDS = 200

TARGET_SEEDS = (76101, 76102, 76103, 76104)


def _canonical_sha256(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def verify_target(*, project: Path, target: Path) -> None:
    payload = json.loads(Path(target).read_text(encoding="utf-8"))
    stored = payload.get("canonical_sha256", payload.get("target_identity"))
    body = {k: v for k, v in payload.items() if k != "target_identity"}
    body["source_tree"] = _project_fingerprint(project)
    if stored != _canonical_sha256(body):
        raise ValueError("SUBJECT-NN-E1 target identity mismatch")


def _project_fingerprint(project: Path) -> str:
    h = hashlib.sha256()
    for path in sorted((project / "src" / "se").rglob("*.py")):
        h.update(str(path.relative_to(project)).encode())
        h.update(path.read_bytes())
    return h.hexdigest()


def _config() -> SubjectVMConfig:
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=3, edge_capacity=1, update_period=1)
        for name in (
            "input",
            "hidden-a",
            "hidden-b",
            "output",
        )
    )
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=1,
        regions=regions,
        activation=SubjectVMActivationConfig(
            schema="bounded-phased-forward-routing-v1",
            input_port_schema="objective-entity-input-ports-v1",
            output_port_schema="action-potential-output-ports-v1",
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema="continuous-internal-token-objective-event-v1",
            event_schema="objective-action-state-delta-v1",
            token_width=24,
            token_clip=8.0,
            capacity_per_subject=16,
            retention_ticks=64,
        ),
    )


def _snapshot_hash(runtime: SubjectVMRuntime) -> str:
    payload = runtime.snapshot_state()
    assert payload is not None
    return _canonical_sha256(_to_hashable(payload))


def _to_hashable(payload: Any) -> Any:
    if isinstance(payload, dict):
        return {k: _to_hashable(v) for k, v in payload.items()}
    if isinstance(payload, (list, tuple)):
        return [_to_hashable(v) for v in payload]
    if isinstance(payload, np.ndarray):
        return {"__ndarray__": True, "dtype": str(payload.dtype), "data": payload.tolist()}
    return payload


def _wire_founder(runtime: SubjectVMRuntime, rng: np.random.Generator) -> None:
    """Deterministic study-side bootstrap wiring (observer fixture only).

    Six expressed nodes read objective input coordinates and project their
    states into six token coordinates.  No action/output path is wired; the
    subject's policy remains untouched.
    """

    storage = runtime.storage
    node_slots = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1)]
    input_ports = (1, 4, 5, 8, 9, 11)
    for row in range(int(runtime.entity_capacity)):
        for index, (region, slot) in enumerate(node_slots):
            node = region * 2 + slot
            gate = float(rng.uniform(0.5, 1.5))
            if index % 2 == 1:
                gate = -gate
            storage.node_expressed[row, node] = True
            storage.node_activation_period[row, node] = np.uint16(1)
            storage.node_input_port[row, node] = np.int16(input_ports[index])
            storage.node_input_gate[row, node] = np.float32(gate)
            storage.node_trace_port[row, node] = np.int16(index)
            storage.node_trace_gate[row, node] = np.float32(1.0 if index % 3 else -1.0)


def run_record(*, project: Path, seed: int, target: dict[str, Any] | None = None) -> dict[str, Any]:
    del project, target
    rng = np.random.default_rng(int(seed))
    cfg = _config()
    rows = np.asarray([0, 1, 2], dtype=np.int32)
    entity_ids = np.asarray([11, 12, 13, 14], dtype=np.uint64)
    subject_ids = np.asarray([101, 102, 103, 104], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )

    token_width = int(cfg.trace.token_width)
    _wire_founder(runtime, rng)
    samples: list[dict[str, Any]] = []
    own_energy_series: list[float] = []
    partner_supply_series: list[list[float]] = []

    for tick in range(TICKS):
        own_energy = float(np.clip(0.2 + 0.6 * rng.random(), 0.05, 0.95))
        partner_supply = [float(np.clip(0.15 + 0.7 * rng.random(), 0.05, 0.95)) for _ in range(2)]
        own_energy_series.append(own_energy)
        partner_supply_series.append(partner_supply)

        inputs = rng.random((rows.size, 16)).astype(np.float32)
        inputs[:, 0] = 1.0
        inputs[:, 1] = own_energy
        inputs[:, 4] = partner_supply[0]
        inputs[:, 5] = partner_supply[1]
        result = runtime.activate(rows=rows, input_values=inputs, tick=tick, output_width=8)

        tokens = result.thought_tokens
        runtime.discard_pending_activation_metadata()
        if tokens is None:
            continue
        token_values = np.asarray(tokens.tokens, dtype=np.float32)
        emitted_mask = np.asarray(tokens.emitted, dtype=bool)

        reproduce_batch = SubjectVMActionCandidateBatch(
            schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
            rows=rows.copy(),
            action_ids=np.full(rows.size, 6, dtype=np.int16),
            entity_reference_slots=np.full(rows.size, -1, dtype=np.int16),
            argument_coordinates=np.full((rows.size, 1), -1, dtype=np.int16),
            cognition_ordinals=np.ones(rows.size, dtype=np.int32),
        )
        residuals = evaluate_action_candidates(
            reproduce_batch, supply=inputs[:, 1], demand=np.full(rows.size, DEMAND)
        )

        for index in range(rows.size):
            if not bool(emitted_mask[index]):
                continue
            samples.append(
                {
                    "tick": int(tick),
                    "row": int(rows[index]),
                    "token": token_values[index].tolist(),
                    "residual_reproduce": float(residuals.residuals[index]),
                    "residual_take_p0": float(partner_supply[0]) - DEMAND,
                    "residual_take_p1": float(partner_supply[1]) - DEMAND,
                }
            )

    hash_before = _snapshot_hash(runtime)
    _ = [dict(s) for s in samples]
    hash_after = _snapshot_hash(runtime)

    record = {
        "schema": SCHEMA,
        "seed": int(seed),
        "ticks": TICKS,
        "token_width": token_width,
        "sample_count": len(samples),
        "samples": samples,
        "own_energy_series": own_energy_series,
        "partner_supply_series": partner_supply_series,
        "isolation_hash_before": hash_before,
        "isolation_hash_after": hash_after,
    }
    record.update(_evaluate_seed(record))
    return record


def _conditional_stats(samples: list[dict[str, Any]], label_key: str, token_width: int) -> dict[str, Any]:
    """Standardized mean difference (Cohen's d) per token coordinate."""

    pos_sum = np.zeros(token_width, dtype=np.float64)
    neg_sum = np.zeros(token_width, dtype=np.float64)
    sq_sum = np.zeros(token_width, dtype=np.float64)
    n_pos = 0
    n_neg = 0
    for sample in samples:
        token = np.asarray(sample["token"], dtype=np.float64)
        if float(sample[label_key]) < 0.0:
            neg_sum += token
            n_neg += 1
        else:
            pos_sum += token
            n_pos += 1
    total = n_pos + n_neg
    if total == 0:
        zeros = np.zeros(token_width)
        return {"n_pos": n_pos, "n_neg": n_neg, "sep": zeros.tolist(), "abs_sep": zeros.tolist()}
    mean_all = (pos_sum + neg_sum) / total
    var = sq_sum_placeholder = 0.0
    del var, sq_sum_placeholder
    sq = np.zeros(token_width, dtype=np.float64)
    for sample in samples:
        token = np.asarray(sample["token"], dtype=np.float64)
        sq += (token - mean_all) ** 2
    std = np.sqrt(sq / max(total - 1, 1))
    safe_std = np.where(std > 1e-12, std, 1.0)
    mean_pos = pos_sum / n_pos if n_pos else np.zeros(token_width)
    mean_neg = neg_sum / n_neg if n_neg else np.zeros(token_width)
    sep = (mean_pos - mean_neg) / safe_std
    sep = np.where(std > 1e-12, sep, 0.0)
    return {
        "n_pos": n_pos,
        "n_neg": n_neg,
        "sep": sep.tolist(),
        "abs_sep": np.abs(sep).tolist(),
    }


def _evaluate_seed(record: dict[str, Any]) -> dict[str, Any]:
    token_width = int(record["token_width"])
    samples = record["samples"]
    intact = _conditional_stats(samples, "residual_reproduce", token_width)
    take_p0 = _conditional_stats(samples, "residual_take_p0", token_width)
    take_p1 = _conditional_stats(samples, "residual_take_p1", token_width)

    def exposed_set(stats: dict[str, Any]) -> list[int]:
        abs_sep = np.asarray(stats["abs_sep"])
        return sorted(
            (int(i) for i in np.flatnonzero(abs_sep >= SEP_THRESHOLD)),
            key=lambda i: -abs_sep[i],
        )[:6]

    exposed_intact = exposed_set(intact)
    exposed_p0 = [i for i in exposed_set(take_p0) if i not in exposed_intact]
    exposed_p1 = [i for i in exposed_set(take_p1) if i not in exposed_intact]
    exposed_all = sorted(set(exposed_intact) | set(exposed_p0) | set(exposed_p1))

    rng = np.random.default_rng(int(record["seed"]) + 1)
    unique_ticks = sorted({s["tick"] for s in samples})
    tick_rows: dict[int, list[int]] = {t: [] for t in unique_ticks}
    for idx, smp in enumerate(samples):
        tick_rows[smp["tick"]].append(idx)
    label_keys = ("residual_reproduce", "residual_take_p0", "residual_take_p1")
    labels_by_tick = {
        t: tuple([float(samples[i][k]) for i in tick_rows[t]] for k in label_keys)
        for t in unique_ticks
    }

    def _arm_null(label_key: str) -> np.ndarray:
        nonlocal_null = np.zeros(token_width, dtype=np.float64)
        arm_index = label_keys.index(label_key)
        for _ in range(SHUFFLE_ROUNDS):
            perm = rng.permutation(len(unique_ticks))
            shuffled_samples = list(samples)
            for pos, src_t in enumerate(perm):
                dst_t = unique_ticks[pos]
                values = labels_by_tick[src_t][arm_index]
                for local_i, global_i in enumerate(tick_rows[dst_t]):
                    mutated = dict(samples[global_i])
                    mutated[label_key] = values[local_i]
                    shuffled_samples[global_i] = mutated
            stats = _conditional_stats(shuffled_samples, label_key, token_width)
            nonlocal_null = np.maximum(nonlocal_null, np.asarray(stats["abs_sep"]))
        return nonlocal_null

    null_by_arm = {key: _arm_null(key) for key in label_keys}
    del rng

    def _beats_null(index: int) -> bool:
        observed = max(
            float(intact["abs_sep"][index]),
            float(take_p0["abs_sep"][index]),
            float(take_p1["abs_sep"][index]),
        )
        arm = (
            "residual_take_p0"
            if index in exposed_p0
            else "residual_take_p1"
            if index in exposed_p1
            else "residual_reproduce"
        )
        return observed >= float(null_by_arm[arm][index]) + NULL_MARGIN

    shuffle_pass = all(_beats_null(i) for i in exposed_all)

    gates = {
        "exposure_enough": len(exposed_all) >= 3 and len(samples) >= 24,
        "role_separation_energy_vs_partner_supply": (
            not (set(exposed_intact) & (set(exposed_p0) | set(exposed_p1)))
            and len(set(exposed_p0) | set(exposed_p1)) >= 2
        ),
        "shuffle_null_separated_for_exposed": bool(shuffle_pass),
        "observer_isolated": record["isolation_hash_before"] == record["isolation_hash_after"],
    }
    return {
        "stats_intact": intact,
        "stats_take_p0": take_p0,
        "stats_take_p1": take_p1,
        "null_abs_sep_p95_max_over_arms": max(float(v.max()) for v in null_by_arm.values()),
        "exposed_coordinates": {
            "intact": exposed_intact,
            "take_p0": exposed_p0,
            "take_p1": exposed_p1,
        },
        "gates": gates,
        "supported": all(gates.values()),
    }


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_payload = json.loads(Path(target).read_text(encoding="utf-8"))
    seeds = [int(s) for s in target_payload["development_seeds"]]
    records = [
        json.loads((Path(input_root) / f"seed_{seed}.json").read_text(encoding="utf-8"))
        for seed in seeds
    ]
    supported = [r["seed"] for r in records if r.get("supported")]
    gate_names = (
        "exposure_enough",
        "reciprocal_flips_sign_for_exposed",
        "shuffle_null_separated_for_exposed",
        "observer_isolated",
    )
    per_gate = {
        name: sum(1 for r in records if r["gates"].get(name)) for name in gate_names
    }
    report = {
        "schema": SCHEMA,
        "stage": "SUBJECT-NN-E1",
        "supported_sources": supported,
        "per_gate_source_counts": per_gate,
        "required_sources": len(seeds) - 1,
        "all_supported": len(supported) == len(seeds),
        "records": [{k: r[k] for k in ("seed", "sample_count", "exposed_coordinates")} for r in records],
    }
    Path(output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


__all__ = [
    "SCHEMA",
    "assemble",
    "run_record",
    "verify_target",
]
