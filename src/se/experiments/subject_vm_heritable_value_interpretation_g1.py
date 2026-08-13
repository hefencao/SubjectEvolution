"""SG-11G1 heritable Subject-Graph value-interpretation substrate.

This is a controlled prerequisite for catalytic value selection, not a value-
selection experiment.  It asks whether the existing unified Subject Graph has a
*heritable* low-semantic feedback interpretation locus that ordinary birth
mutation can vary in both signs, and whether that inherited sign alone changes
the direction of the already-qualified G0 delayed-learning loop.

The subject path contains no attribution selector, A7/resolver, candidate field,
or bespoke write.  The G0 fixed outcome sign remains only an observer-controlled
post-value probe.  Therefore even a positive result does not qualify evolved
value, fitness selection, autonomous attribution, or general reinforcement
learning.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action
from ..subject_vm import (
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMRuntime,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    ACTION_A,
    ACTION_B,
    RESOURCE_DELTA_0_FEEDBACK_PORT,
    _cue_vector,
    _decide,
    _event_ids,
    _inputs,
    _objective_batch,
    _policy,
    _reset_episode_transients,
    _run_tick,
    _softmax,
    _subject_vm_config,
    _configure_graph,
)

STUDY_SCHEMA = "se-subject-vm-heritable-value-interpretation-g1-study-v1"
TARGET_SCHEMA = "se-subject-vm-heritable-value-interpretation-g1-target-v1"
RECORD_SCHEMA = "se-subject-vm-heritable-value-interpretation-g1-record-v1"
DEVELOPMENT_SEEDS = (17201, 17202)
FEEDBACK_NODES = tuple(range(11, 17))


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    parents: int = 36
    training_episodes: int = 20
    hidden_ticks: int = 8
    mutation_gate_std: float = 12.0
    mutation_gate_min: float = -12.0
    mutation_gate_max: float = 12.0
    minimum_mutated_offspring: int = 18
    minimum_each_sign: int = 6

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G1 seeds must be unique and nonempty")
        if (self.parents, self.training_episodes, self.hidden_ticks) != (36, 20, 8):
            raise ValueError("SG-11G1 population/training/horizon contract changed")
        if (self.mutation_gate_std, self.mutation_gate_min, self.mutation_gate_max) != (12.0, -12.0, 12.0):
            raise ValueError("SG-11G1 gate mutation contract changed")
        if (self.minimum_mutated_offspring, self.minimum_each_sign) != (18, 6):
            raise ValueError("SG-11G1 standing-variation support contract changed")


def _cfg(base: Any, p: Parameters) -> Any:
    # Reuse the already-qualified G0 graph-native learning configuration and
    # enable only the generic FB-I2 gate-mutation owner.  No port/topology/
    # eligibility mutation is enabled in this study.
    g0 = _subject_vm_config(base, __import__(
        "se.experiments.subject_vm_unified_graph_delayed_learning_g0",
        fromlist=["Parameters"],
    ).Parameters(), "intact")
    evolution = SubjectVMFeedbackIngressEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0,
        port_mutation_probability=0.0,
        gate_mutation_probability=1.0,
        gate_mutation_std=p.mutation_gate_std,
        gate_min=p.mutation_gate_min,
        gate_max=p.mutation_gate_max,
    )
    return replace(
        g0,
        feedback_ingress=replace(
            g0.feedback_ingress,
            max_ingress_paths=len(FEEDBACK_NODES),
            evolution=evolution,
        ),
    )


def _configure_neutral_value_graph(runtime: SubjectVMRuntime, rows: np.ndarray) -> None:
    # Start from the qualified G0 observation->Thought->Action graph, then replace
    # its single fixed +8 value fixture with six functionally-equivalent,
    # feedback-only nodes whose inherited gates all start at exactly zero.
    from .subject_vm_unified_graph_delayed_learning_g0 import Parameters as G0Parameters

    _configure_graph(runtime, rows, G0Parameters())
    storage = runtime.storage
    assert storage is not None
    storage.node_feedback_gate[rows, :] = np.float32(0.0)
    storage.node_feedback_port[rows, :] = np.int16(-1)
    for node in FEEDBACK_NODES:
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = storage.node_operator_id[rows, 11]
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_input_port[rows, node] = np.int16(-1)
        storage.node_input_gate[rows, node] = np.float32(0.0)
        storage.node_recall_port[rows, node] = np.int16(-1)
        storage.node_recall_gate[rows, node] = np.float32(0.0)
        storage.node_trace_port[rows, node] = np.int16(-1)
        storage.node_trace_gate[rows, node] = np.float32(0.0)
        storage.node_output_port[rows, node] = np.int16(-1)
        storage.node_output_gate[rows, node] = np.float32(0.0)
        storage.node_feedback_port[rows, node] = np.int16(RESOURCE_DELTA_0_FEEDBACK_PORT)
        storage.node_feedback_gate[rows, node] = np.float32(0.0)
    storage.validate_internal()


def _evaluate_rows(
    runtime: SubjectVMRuntime,
    cfg: Any,
    rows: np.ndarray,
    *,
    seed: int,
    start_tick: int,
) -> np.ndarray:
    rows = np.asarray(rows, dtype=np.int32)
    result = np.zeros(rows.size, dtype=np.float64)
    for offset, cue in enumerate((1.0, -1.0)):
        probe = runtime.clone()
        storage = probe.storage
        assert storage is not None
        entity_ids = storage.owner_entity_id[rows].copy()
        policy = _policy(cfg)
        _reset_episode_transients(probe, rows)
        tick = int(start_tick + offset * 32)
        serial = 900_000 + tick
        _run_tick(
            probe, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed,
            inputs=_inputs(np.full(rows.size, cue, dtype=np.float32), rows.size),
            serial=serial, arm="g1-eval",
        )
        serial += 1
        for _ in range(8):
            tick += 1
            _run_tick(
                probe, policy, cfg, rows, entity_ids,
                tick=tick, seed=seed, inputs=_inputs(None, rows.size),
                serial=serial, arm="g1-eval",
            )
            serial += 1
        tick += 1
        storage.node_state[rows] = np.float32(0.0)
        activation = probe.activate(
            rows=rows,
            input_values=_inputs(None, rows.size),
            tick=tick,
            output_width=len(Action),
        )
        decision = _decide(
            policy, cfg, probe, rows, entity_ids,
            tick=tick, seed=seed, potentials=activation.action_potentials,
        )
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
            raise AssertionError("SG-11G1 unexpectedly narrowed the eight-Action policy surface")
        probabilities = _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))
        correct = ACTION_A if cue > 0 else ACTION_B
        result += probabilities[:, correct]
    return result / 2.0


def _train(
    runtime: SubjectVMRuntime,
    cfg: Any,
    rows: np.ndarray,
    *,
    seed: int,
    p: Parameters,
    zero_value_gate: bool,
) -> tuple[np.ndarray, dict[str, int | float]]:
    rows = np.asarray(rows, dtype=np.int32)
    storage = runtime.storage
    assert storage is not None
    if zero_value_gate:
        storage.node_feedback_gate[np.ix_(rows, np.asarray(FEEDBACK_NODES, dtype=np.int32))] = np.float32(0.0)
    entity_ids = storage.owner_entity_id[rows].copy()
    policy = _policy(cfg)
    tick = 100
    serial = 1
    routed = 0
    updated = 0
    cost_units = 0
    cost_energy = 0.0
    for episode in range(p.training_episodes):
        _reset_episode_transients(runtime, rows)
        cues = _cue_vector(seed, episode, entity_ids)
        _run_tick(
            runtime, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(cues, rows.size),
            serial=serial, arm="g1-train",
        )
        tick += 1; serial += 1
        for _ in range(p.hidden_ticks):
            _run_tick(
                runtime, policy, cfg, rows, entity_ids,
                tick=tick, seed=seed, inputs=_inputs(None, rows.size),
                serial=serial, arm="g1-train",
            )
            tick += 1; serial += 1
        storage.node_state[rows] = np.float32(0.0)
        activation = runtime.activate(
            rows=rows,
            input_values=_inputs(None, rows.size),
            tick=tick,
            output_width=len(Action),
        )
        decision = _decide(
            policy, cfg, runtime, rows, entity_ids,
            tick=tick, seed=seed, potentials=activation.action_potentials,
        )
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
            raise AssertionError("SG-11G1 training unexpectedly narrowed the eight-Action policy surface")
        runtime.commit_policy_decision_eligibility(
            rows=rows,
            sampled_actions=np.asarray(decision.action, dtype=np.int16),
            logits=np.asarray(decision.logits, dtype=np.float32),
            action_mask=np.asarray(decision.action_mask, dtype=bool),
            temperature=float(cfg.policy.temperature),
            tick=tick,
        )
        expected = np.where(cues > 0.0, ACTION_A, ACTION_B).astype(np.int16)
        selected = np.asarray(decision.action, dtype=np.int16)
        outcome = np.where(selected == expected, 1.0, -1.0).astype(np.float32)
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=_event_ids(seed, "g1-train", serial, rows.size),
                actions=selected,
                probabilities=np.asarray(decision.probability, dtype=np.float32),
                outcome=outcome,
            )
        )
        tick += 1; serial += 1
        # G1 isolates value interpretation rather than recall-at-feedback.  The
        # delayed Action eligibility remains, while post-decision ThoughtEvents
        # are cleared before the feedback modulation probe.
        if runtime.thought_event_arena is not None:
            runtime.thought_event_arena.clear_rows(rows)
        storage.node_state[rows] = np.float32(0.0)
        feedback_activation, _ = _run_tick(
            runtime, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(None, rows.size),
            serial=serial, arm="g1-feedback",
        )
        batch = feedback_activation.feedback_plasticity
        if batch is not None:
            routed += int(np.count_nonzero(batch.feedback_routed))
            updated += int(batch.total_updated_targets)
            cost_units += int(batch.total_cost_units)
            cost_energy += float(np.sum(batch.energy_cost, dtype=np.float64))
        tick += 1; serial += 1
    return _evaluate_rows(runtime, cfg, rows, seed=seed, start_tick=tick + 100), {
        "feedback_routed_rows": routed,
        "plasticity_updated_targets": updated,
        "plasticity_cost_units": cost_units,
        "plasticity_accounted_energy_cost": cost_energy,
    }


def _run_source(config_path: str, seed: int, p: Parameters) -> dict[str, Any]:
    base = load_config(Path(config_path))
    svm = _cfg(base, p)
    cfg = replace(base, run=replace(base.run, seed=int(seed)), subject_vm=svm)
    n = p.parents
    capacity = n * 2
    parents = np.arange(n, dtype=np.int32)
    children = np.arange(n, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[parents] = np.arange(seed * 100_000 + 1, seed * 100_000 + n + 1, dtype=np.uint64)
    subject_ids[parents] = np.arange(seed * 1_000_000 + 1, seed * 1_000_000 + n + 1, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=capacity,
        active_rows=parents,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_neutral_value_graph(runtime, parents)
    entity_ids[children] = np.arange(seed * 100_000 + 50_001, seed * 100_000 + 50_001 + n, dtype=np.uint64)
    subject_ids[children] = np.arange(seed * 1_000_000 + 50_001, seed * 1_000_000 + 50_001 + n, dtype=np.uint64)
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    storage = runtime.storage
    assert storage is not None
    gates = storage.node_feedback_gate[np.ix_(children, np.asarray(FEEDBACK_NODES, dtype=np.int32))].astype(np.float64)
    effective_gate = gates.sum(axis=1)
    mutated_mask = effective_gate != 0.0
    positive = effective_gate > 0.0
    negative = effective_gate < 0.0
    accounting = asdict(runtime.feedback_ingress_accounting)

    # Parent and offspring structures must be identical outside the generic
    # feedback gate field.  This makes gate sign the only inherited treatment.
    structural_exact = True
    for name in storage.structural_array_names():
        if name == "node_feedback_gate":
            continue
        if not np.array_equal(getattr(storage, name)[children], getattr(storage, name)[parents]):
            structural_exact = False
            break

    # Probe offspring on compact rows without re-running birth mutation.  The
    # compact runtime receives the exact inherited structural arrays only; all
    # dynamic state starts fresh, matching the ordinary newborn contract.
    probe_rows = np.arange(n, dtype=np.int32)
    child_entity_ids = storage.owner_entity_id[children].copy()
    child_subject_ids = storage.owner_subject_id[children].copy()
    compact = SubjectVMRuntime.initialize(
        svm, entity_capacity=n, active_rows=probe_rows,
        entity_ids=child_entity_ids, subject_ids=child_subject_ids,
    )
    compact_storage = compact.storage
    assert compact_storage is not None
    for name in storage.structural_array_names():
        getattr(compact_storage, name)[probe_rows] = getattr(storage, name)[children]
    compact_storage.validate_internal()

    pre = _evaluate_rows(compact, cfg, probe_rows, seed=seed, start_tick=1)
    trained = compact.clone()
    post, accounting_train = _train(trained, cfg, probe_rows, seed=seed, p=p, zero_value_gate=False)
    zero = compact.clone()
    zero_post, zero_accounting = _train(zero, cfg, probe_rows, seed=seed, p=p, zero_value_gate=True)

    def _summary(mask: np.ndarray) -> dict[str, float | int]:
        idx = np.flatnonzero(mask)
        if idx.size == 0:
            return {"count": 0, "gate_mean": 0.0, "pre_mean": 0.0, "post_mean": 0.0, "gain_mean": 0.0}
        gain = post[idx] - pre[idx]
        return {
            "count": int(idx.size),
            "gate_mean": float(np.mean(effective_gate[idx], dtype=np.float64)),
            "pre_mean": float(np.mean(pre[idx], dtype=np.float64)),
            "post_mean": float(np.mean(post[idx], dtype=np.float64)),
            "gain_mean": float(np.mean(gain, dtype=np.float64)),
        }

    zero_gain = zero_post - pre
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "parents": n,
        "offspring": n,
        "feedback_nodes": list(FEEDBACK_NODES),
        "mutated_offspring": int(np.count_nonzero(mutated_mask)),
        "positive_offspring": int(np.count_nonzero(positive)),
        "negative_offspring": int(np.count_nonzero(negative)),
        "zero_offspring": int(np.count_nonzero(~mutated_mask)),
        "positive": _summary(positive),
        "negative": _summary(negative),
        "zero_gate_control_gain_abs_max": float(np.max(np.abs(zero_gain))),
        "effective_gate_values": effective_gate.tolist(),
        "pre_correct_probabilities": pre.tolist(),
        "post_correct_probabilities": post.tolist(),
        "birth_mutation_accounting": accounting,
        "training_accounting": accounting_train,
        "zero_gate_training_accounting": zero_accounting,
        "structure_identical_outside_feedback_gate": bool(structural_exact),
        "birth_mutation_uses_world_state": False,
        "birth_mutation_uses_feedback_or_outcome": False,
        "subject_path_uses_attribution_selector": False,
        "subject_path_uses_a7_or_causal_resolver": False,
        "subject_path_uses_candidate_credit_field": False,
        "all_eight_actions_remain_in_policy_space": True,
        "fixed_outcome_sign_is_post_value_probe_not_evolved_value": True,
        "mean_graph_state_modulation_baseline_retained": True,
    }


def _worker(job: tuple[str, int, Parameters]) -> dict[str, Any]:
    return _run_source(*job)


def run(config: str | Path, output: str | Path, *, parameters: Parameters = Parameters(), max_workers: int = 1, overwrite: bool = False, target_identity: dict[str, Any] | None = None) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= len(parameters.seeds):
        raise ValueError("SG-11G1 max_workers must be within source count")
    config_path = Path(config).resolve()
    output_root = Path(output).resolve()
    if output_root.exists():
        if not overwrite:
            raise FileExistsError(output_root)
        import shutil
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)
    jobs = [(str(config_path), int(seed), parameters) for seed in parameters.seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=int(max_workers), mp_context=mp.get_context("spawn")) as pool:
            records = list(pool.map(_worker, jobs))
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "records": records,
        "scientific_claim_scope": "heritable bidirectional value-interpretation substrate only; not catalytic selection or evolved value qualification",
        "observer_output_enters_subject_path": False,
        "runtime_scientific_mechanism_modified": False,
        "evolved_value_qualified": False,
        "catalytic_selection_qualified": False,
    }
    if target_identity is not None:
        report["preregistered_target"] = dict(target_identity)
    report["study_sha256"] = _canonical_sha256(report)
    report["execution"] = {"max_workers": int(max_workers), "scientific_target_identity_input": False}
    _write_json(output_root / "study_report.json", report)
    return report



def _parameters_from_target(target_path: str | Path, config_path: Path) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve()
    target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-11G1 target schema mismatch")
    source_path = Path(__file__).resolve()
    if target.get("experiment_source_sha256") != _sha256_file(source_path):
        raise ValueError("SG-11G1 experiment source does not match preregistered target")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-11G1 config does not match preregistered target")
    raw = dict(target.get("parameters", {}))
    raw["seeds"] = tuple(int(v) for v in target.get("formal_seeds", ()))
    parameters = Parameters(**raw)
    parameters.validate()
    if any(seed in DEVELOPMENT_SEEDS for seed in parameters.seeds):
        raise ValueError("SG-11G1 formal target reuses development seed")
    return parameters, {
        "target_file": path.name,
        "target_file_sha256": _sha256_file(path),
        "target_schema": TARGET_SCHEMA,
    }

def _formal_seeds(parent_sha: str) -> tuple[int, ...]:
    return tuple(
        int.from_bytes(hashlib.sha256(f"SG11G1|formal|{parent_sha}|{i}".encode()).digest()[:4], "big") & 0x7FFFFFFF
        for i in range(8)
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--seeds", nargs="*", type=int)
    parser.add_argument("--target")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    config_path = Path(args.config).resolve()
    target_identity = None
    if args.target:
        if args.seeds:
            raise ValueError("SG-11G1 --target and --seeds are mutually exclusive")
        p, target_identity = _parameters_from_target(args.target, config_path)
    else:
        p = Parameters(seeds=tuple(args.seeds) if args.seeds else DEVELOPMENT_SEEDS)
    result = run(config_path, args.output, parameters=p, max_workers=max(1, args.max_workers), overwrite=args.overwrite, target_identity=target_identity)
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
