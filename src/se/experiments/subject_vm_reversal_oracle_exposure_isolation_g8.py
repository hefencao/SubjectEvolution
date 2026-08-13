"""SG-11G8 oracle exposure isolation after the G6/G7 reversal diagnosis.

This is a strong intervention component test, not an autonomous capability
experiment.  The frozen G4 forward phase is learned normally.  During one
reversal arm only, the terminal world Action is replaced by the known reversed-
correct Action after the ordinary categorical policy has produced its logits.
The existing sampled-policy score for that intervened Action is committed into
the unchanged Subject-Graph eligibility loop, and the ordinary material
consequence is then generated.  Hidden Thought-period Actions, temporal basis,
feedback modulation, learning rate, temperature, and horizon are unchanged.

If the natural arm remains negative while the oracle-exposure arm adapts, the
result localizes a causal sufficiency boundary: effective alternative-Action
exposure can unlock the existing downstream learning loop despite the still-
present hidden-history interference.  It cannot establish that the subject can
create that exposure endogenously.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import json
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action
from ..subject_vm import SubjectVMRuntime
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    Parameters as G0Parameters,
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
)
from .subject_vm_value_action_context_generalization_g4 import (
    SCHEMES,
    _configure_graph,
    _evaluate,
    _expected,
    _train_phase,
)

STUDY_SCHEMA = "se-subject-vm-reversal-oracle-exposure-isolation-g8-study-v1"
TARGET_SCHEMA = "se-subject-vm-reversal-oracle-exposure-isolation-g8-target-v1"
RECORD_SCHEMA = "se-subject-vm-reversal-oracle-exposure-isolation-g8-record-v1"
SHARD_SCHEMA = "se-subject-vm-reversal-oracle-exposure-isolation-g8-source-shard-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (20301, 20302)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    subjects: int = 12
    episodes_per_phase: int = 24
    hidden_ticks: int = 8

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G8 seeds must be unique and nonempty")
        if (self.subjects, self.episodes_per_phase, self.hidden_ticks) != (12, 24, 8):
            raise ValueError("SG-11G8 frozen G4 horizon changed")


def _g0_parameters(seed: int) -> G0Parameters:
    return G0Parameters(seeds=(int(seed),))


def _config(base: Any, seed: int) -> Any:
    svm = _subject_vm_config(base, _g0_parameters(seed), "intact")
    return replace(
        base,
        run=replace(base.run, seed=int(seed)),
        policy=replace(base.policy, temperature=1.0),
        subject_vm=svm,
    )


def _oracle_reversal_phase(
    runtime: SubjectVMRuntime,
    cfg: Any,
    *,
    seed: int,
    namespace: str,
    action_a: int,
    action_b: int,
    hidden_ticks: int,
    episodes: int,
    start_tick: int,
) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    rows = np.flatnonzero(storage.occupied).astype(np.int32)
    entity_ids = storage.owner_entity_id[rows].copy()
    policy = _policy(cfg)
    tick = int(start_tick)
    serial = 1 + int(start_tick) * 10
    ordinary_sample_correct = 0
    total = 0
    forced_action_probability: list[float] = []
    updates = 0
    for episode in range(episodes):
        _reset_episode_transients(runtime, rows)
        cues = _cue_vector(seed, episode + int(start_tick) * 100, entity_ids)
        _run_tick(
            runtime, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(cues, rows.size),
            serial=serial, arm=namespace,
        )
        tick += 1; serial += 1
        for _ in range(hidden_ticks):
            _run_tick(
                runtime, policy, cfg, rows, entity_ids,
                tick=tick, seed=seed, inputs=_inputs(None, rows.size),
                serial=serial, arm=namespace,
            )
            tick += 1; serial += 1

        storage.node_state[rows] = np.float32(0.0)
        activation = runtime.activate(
            rows=rows,
            input_values=_inputs(None, rows.size),
            tick=tick,
            output_width=len(Action),
            contribution_trace_rows=rows,
        )
        decision = _decide(
            policy, cfg, runtime, rows, entity_ids,
            tick=tick, seed=seed, potentials=activation.action_potentials,
        )
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
            raise AssertionError("SG-11G8 narrowed the ordinary eight-Action surface")
        expected = _expected(cues, action_a, action_b, True)
        ordinary = np.asarray(decision.action, dtype=np.int16)
        ordinary_sample_correct += int(np.count_nonzero(ordinary == expected))
        total += int(rows.size)
        probs = _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))
        forced_action_probability.extend(
            probs[np.arange(rows.size), expected].astype(np.float64).tolist()
        )

        # Strong intervention: replace the terminal world Action with the known
        # reversed-correct Action.  This is explicitly an oracle component test.
        # It is never used to claim autonomous selection/attribution/exploration.
        runtime.commit_policy_decision_eligibility(
            rows=rows,
            sampled_actions=expected.astype(np.int16, copy=False),
            logits=np.asarray(decision.logits, dtype=np.float32),
            action_mask=np.asarray(decision.action_mask, dtype=bool),
            temperature=float(cfg.policy.temperature),
            tick=tick,
        )
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=_event_ids(seed, namespace, serial, rows.size),
                actions=expected.astype(np.int16, copy=False),
                probabilities=probs[np.arange(rows.size), expected].astype(np.float32),
                outcome=np.ones(rows.size, dtype=np.float32),
            )
        )
        tick += 1; serial += 1
        feedback_activation, _ = _run_tick(
            runtime, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(None, rows.size),
            serial=serial, arm=namespace,
        )
        tick += 1; serial += 1
        if feedback_activation.feedback_plasticity is not None:
            updates += int(feedback_activation.feedback_plasticity.total_updated_targets)

    return {
        "end_tick": int(tick),
        "episodes": int(episodes),
        "decision_count": int(total),
        "ordinary_terminal_correct_fraction_before_intervention": float(
            ordinary_sample_correct / max(total, 1)
        ),
        "intervened_terminal_correct_fraction": 1.0,
        "forced_action_probability_mean": float(np.mean(forced_action_probability)),
        "forced_action_probability_min": float(np.min(forced_action_probability)),
        "updated_targets": int(updates),
        "oracle_correct_action_enters_subject_path": True,
        "autonomous_capability_claim": False,
    }


def _run_scheme(
    base: Any,
    *,
    seed: int,
    name: str,
    pair: tuple[int, int],
    p: Parameters,
) -> dict[str, Any]:
    cfg = _config(base, seed)
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(
        seed * 100_000 + 1,
        seed * 100_000 + 1 + p.subjects,
        dtype=np.uint64,
    )
    subject_ids = np.arange(
        seed * 1_000_000 + 1,
        seed * 1_000_000 + 1 + p.subjects,
        dtype=np.uint64,
    )
    runtime = SubjectVMRuntime.initialize(
        cfg.subject_vm,
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    action_a, action_b = pair
    _configure_graph(runtime, rows, action_a=action_a, action_b=action_b)
    namespace = f"g4-{name}-intact"

    pre_forward = _evaluate(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=False,
        hidden_ticks=p.hidden_ticks, start_tick=1,
    )
    phase1 = _train_phase(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=False,
        hidden_ticks=p.hidden_ticks, episodes=p.episodes_per_phase,
        start_tick=100, write_cut=False,
    )
    post_forward = _evaluate(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=False,
        hidden_ticks=p.hidden_ticks, start_tick=int(phase1["end_tick"]) + 20,
    )
    pre_reversed = _evaluate(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=True,
        hidden_ticks=p.hidden_ticks, start_tick=int(phase1["end_tick"]) + 100,
    )

    natural = runtime.clone()
    oracle = runtime.clone()
    reversal_start = int(phase1["end_tick"]) + 200
    natural_phase = _train_phase(
        natural, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=True,
        hidden_ticks=p.hidden_ticks, episodes=p.episodes_per_phase,
        start_tick=reversal_start, write_cut=False,
    )
    oracle_phase = _oracle_reversal_phase(
        oracle, cfg, seed=seed, namespace=f"g8-{name}-oracle-exposure",
        action_a=action_a, action_b=action_b,
        hidden_ticks=p.hidden_ticks, episodes=p.episodes_per_phase,
        start_tick=reversal_start,
    )
    natural_post = _evaluate(
        natural, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=True,
        hidden_ticks=p.hidden_ticks, start_tick=int(natural_phase["end_tick"]) + 20,
    )
    oracle_post = _evaluate(
        oracle, cfg, seed=seed, namespace=f"g8-{name}-oracle-exposure",
        action_a=action_a, action_b=action_b, reversed_mapping=True,
        hidden_ticks=p.hidden_ticks, start_tick=int(oracle_phase["end_tick"]) + 20,
    )
    return {
        "scheme": name,
        "actions": [int(action_a), int(action_b)],
        "pre_forward": pre_forward,
        "post_forward": post_forward,
        "forward_gain": float(
            post_forward["correct_probability_mean"] - pre_forward["correct_probability_mean"]
        ),
        "pre_reversed": pre_reversed,
        "natural": {
            "phase": natural_phase,
            "post_reversed": natural_post,
            "reversal_gain": float(
                natural_post["correct_probability_mean"]
                - pre_reversed["correct_probability_mean"]
            ),
        },
        "oracle_exposure": {
            "phase": oracle_phase,
            "post_reversed": oracle_post,
            "reversal_gain": float(
                oracle_post["correct_probability_mean"]
                - pre_reversed["correct_probability_mean"]
            ),
        },
    }


def _run_source(config: str, seed: int, p: Parameters) -> dict[str, Any]:
    p.validate()
    base = load_config(config)
    schemes = {
        name: _run_scheme(base, seed=int(seed), name=name, pair=pair, p=p)
        for name, pair in SCHEMES.items()
    }
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "schemes": schemes,
        "subject_path_uses_oracle_in_intervention_arm": True,
        "oracle_arm_is_component_test_only": True,
        "hidden_history_semantics_changed": False,
        "temperature_changed": False,
        "temporal_mix_changed": False,
        "horizon_changed": False,
        "terminal_or_latest_selector_claimed_autonomous": False,
    }


def _worker(job: tuple[str, int, Parameters]) -> dict[str, Any]:
    return _run_source(job[0], int(job[1]), job[2])


def _scientific_payload(report: dict[str, Any]) -> dict[str, Any]:
    payload = dict(report)
    payload.pop("execution", None)
    payload.pop("study_sha256", None)
    return payload


def run(
    config: str | Path,
    output: str | Path,
    *,
    parameters: Parameters,
    max_workers: int,
    target_identity: dict[str, Any] | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= len(parameters.seeds):
        raise ValueError("SG-11G8 max_workers must be within source count")
    cp = Path(config).resolve(); out = Path(output).resolve()
    if out.exists():
        if not overwrite:
            raise FileExistsError(out)
        import shutil; shutil.rmtree(out)
    out.mkdir(parents=True)
    jobs = [(str(cp), int(seed), parameters) for seed in parameters.seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(
            max_workers=int(max_workers), mp_context=mp.get_context("spawn")
        ) as pool:
            records = list(pool.map(_worker, jobs))
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": cp.name,
        "config_file_sha256": _sha256_file(cp),
        "parameters": asdict(parameters),
        "target_identity": target_identity,
        "records": records,
        "execution": {"max_workers": int(max_workers)},
    }
    report["study_sha256"] = _canonical_sha256(_scientific_payload(report))
    _write_json(out / "study_report.json", report)
    return report


def _parameters_from_target(
    target_path: str | Path, config_path: Path
) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve()
    target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-11G8 target incompatible")
    if target.get("experiment_source_sha256") != _sha256_file(Path(__file__).resolve()):
        raise ValueError("SG-11G8 experiment source mismatch")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-11G8 config mismatch")
    raw = dict(target.get("parameters", {}))
    raw["seeds"] = tuple(int(x) for x in target.get("formal_seeds", ()))
    p = Parameters(**raw); p.validate()
    if any(seed in DEVELOPMENT_SEEDS for seed in p.seeds):
        raise ValueError("SG-11G8 formal target reuses development seed")
    return p, {
        "target_file": path.name,
        "target_file_sha256": _sha256_file(path),
        "target_schema": TARGET_SCHEMA,
    }


def _write_target_source_shard(
    config_path: Path,
    target_path: str | Path,
    seed: int,
    output: str | Path,
    *,
    overwrite: bool,
) -> dict[str, Any]:
    parameters, target_identity = _parameters_from_target(target_path, config_path)
    if int(seed) not in parameters.seeds:
        raise ValueError("SG-11G8 source shard seed is outside preregistered panel")
    out = Path(output).resolve()
    if out.exists():
        if not overwrite:
            raise FileExistsError(out)
        import shutil; shutil.rmtree(out)
    out.mkdir(parents=True)
    record = _run_source(
        str(config_path), int(seed), replace(parameters, seeds=(int(seed),))
    )
    payload = {
        "schema": SHARD_SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "target_identity": target_identity,
        "formal_panel_seeds": [int(x) for x in parameters.seeds],
        "record": record,
    }
    payload["shard_sha256"] = _canonical_sha256(
        {k: v for k, v in payload.items() if k != "shard_sha256"}
    )
    _write_json(out / "source_record.json", payload)
    return payload


def _assemble_target_shards(
    config_path: Path,
    target_path: str | Path,
    shard_paths: list[str],
    output: str | Path,
    *,
    overwrite: bool,
) -> dict[str, Any]:
    parameters, target_identity = _parameters_from_target(target_path, config_path)
    expected = tuple(int(x) for x in parameters.seeds)
    records_by_seed: dict[int, dict[str, Any]] = {}
    shard_hashes: list[str] = []
    for raw in shard_paths:
        path = Path(raw).resolve()
        if path.is_dir():
            path = path / "source_record.json"
        shard = json.loads(path.read_text(encoding="utf-8"))
        if shard.get("schema") != SHARD_SCHEMA:
            raise ValueError("SG-11G8 shard schema mismatch")
        if shard.get("target_identity") != target_identity:
            raise ValueError("SG-11G8 shard target identity mismatch")
        if tuple(int(x) for x in shard.get("formal_panel_seeds", ())) != expected:
            raise ValueError("SG-11G8 shard formal panel mismatch")
        check = _canonical_sha256(
            {k: v for k, v in shard.items() if k != "shard_sha256"}
        )
        if check != shard.get("shard_sha256"):
            raise ValueError("SG-11G8 shard digest mismatch")
        record = dict(shard["record"]); seed = int(record["seed"])
        if seed in records_by_seed:
            raise ValueError("SG-11G8 duplicate source shard")
        records_by_seed[seed] = record
        shard_hashes.append(str(shard["shard_sha256"]))
    if set(records_by_seed) != set(expected):
        raise ValueError(
            f"SG-11G8 shard panel incomplete: expected={sorted(expected)} actual={sorted(records_by_seed)}"
        )
    out = Path(output).resolve()
    if out.exists():
        if not overwrite:
            raise FileExistsError(out)
        import shutil; shutil.rmtree(out)
    out.mkdir(parents=True)
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "target_identity": target_identity,
        "records": [records_by_seed[s] for s in expected],
        "execution": {
            "assembled_source_shards": len(shard_hashes),
            "source_shard_sha256": shard_hashes,
        },
    }
    report["study_sha256"] = _canonical_sha256(_scientific_payload(report))
    _write_json(out / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=BASE_CONFIG)
    parser.add_argument("--target")
    parser.add_argument("--seeds", nargs="+", type=int)
    parser.add_argument("--source-seed", type=int)
    parser.add_argument("--assemble-shards", nargs="+")
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    cp = Path(args.config).resolve()
    if args.source_seed is not None:
        if not args.target or args.seeds or args.assemble_shards:
            raise ValueError("SG-11G8 --source-seed requires only --target")
        shard = _write_target_source_shard(
            cp, args.target, args.source_seed, args.output, overwrite=args.overwrite
        )
        print(json.dumps({"seed": shard["record"]["seed"], "shard_sha256": shard["shard_sha256"]}, indent=2))
        return
    if args.assemble_shards:
        if not args.target or args.seeds:
            raise ValueError("SG-11G8 --assemble-shards requires only --target")
        report = _assemble_target_shards(
            cp, args.target, args.assemble_shards, args.output, overwrite=args.overwrite
        )
        print(json.dumps({"study_sha256": report["study_sha256"], "records": len(report["records"])}, indent=2))
        return
    if args.target and args.seeds:
        raise ValueError("SG-11G8 --target and --seeds are mutually exclusive")
    identity = None
    if args.target:
        parameters, identity = _parameters_from_target(args.target, cp)
    else:
        parameters = Parameters(
            seeds=tuple(args.seeds) if args.seeds else DEVELOPMENT_SEEDS
        )
    report = run(
        cp, args.output, parameters=parameters, max_workers=args.max_workers,
        target_identity=identity, overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"], "records": len(report["records"])}, indent=2))


if __name__ == "__main__":
    main()
