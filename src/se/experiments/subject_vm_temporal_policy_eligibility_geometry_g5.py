"""SG-11G5 observer-only audit of reversible sampled-policy eligibility geometry.

G4's reversal result is not rerun as a new capability claim here.  G5 first
repairs the observer decomposition around the terminal decision: activation
advances/decays eligibility before the categorical Action is sampled, so a
pre-activation snapshot cannot be subtracted from the post-commit state and
called the terminal mark.

The subject path uses the already-existing dual temporal eligibility basis with
all temporal-mix coefficients fixed to zero.  Therefore fast traces are
recorded but cannot affect learning.  Observer-only analysis can then ask
whether that existing role-neutral basis contains recency separation without
feeding any selected event, terminal flag, outcome identity, or inferred mix
back into the Subject Graph.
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
from ..subject_vm.config import SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    _cue_vector,
    _decide,
    _inputs,
    _policy,
    _reset_episode_transients,
    _run_tick,
)
from .subject_vm_value_action_context_generalization_g4 import (
    BASE_CONFIG,
    SCHEMES,
    _configure_graph,
    _evaluate,
    _g0_parameters,
    _subject_vm_config,
    _train_phase,
)

STUDY_SCHEMA = "se-subject-vm-temporal-policy-eligibility-geometry-g5-study-v1"
TARGET_SCHEMA = "se-subject-vm-temporal-policy-eligibility-geometry-g5-target-v1"
RECORD_SCHEMA = "se-subject-vm-temporal-policy-eligibility-geometry-g5-record-v1"
DEVELOPMENT_SEEDS = (20101, 20102)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    subjects: int = 12
    forward_episodes: int = 24
    hidden_ticks: int = 8
    observer_unit_temporal_mix: float = 1.0
    temporal_mix_clip: float = 4.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G5 seeds must be unique and nonempty")
        if (self.subjects, self.forward_episodes, self.hidden_ticks) != (12, 24, 8):
            raise ValueError("SG-11G5 frozen G4-compatible geometry contract changed")
        if self.observer_unit_temporal_mix != 1.0:
            raise ValueError("SG-11G5 observer unit temporal mix must remain +1")
        if self.temporal_mix_clip != 4.0:
            raise ValueError("SG-11G5 dual-basis clip changed")


def _dual_neutral_config(base: Any, *, seed: int, p: Parameters) -> Any:
    svm = _subject_vm_config(base, _g0_parameters(seed), "intact")
    svm = replace(
        svm,
        eligibility=replace(
            svm.eligibility,
            temporal_basis_schema=SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
            temporal_mix_clip=float(p.temporal_mix_clip),
        ),
    )
    return replace(
        base,
        run=replace(base.run, seed=int(seed)),
        policy=replace(base.policy, temperature=1.0),
        subject_vm=svm,
    )


def _safe_ratio(num: float, den: float) -> float:
    return float(num / den) if den > 1e-12 else float("inf") if num > 1e-12 else 0.0


def _geometry_probe(
    runtime: SubjectVMRuntime,
    cfg: Any,
    *,
    seed: int,
    namespace: str,
    action_a: int,
    action_b: int,
    hidden_ticks: int,
    start_tick: int,
    observer_unit_temporal_mix: float,
) -> dict[str, Any]:
    """Read-only clone probe with correct activation/decision/commit boundaries."""
    probe = runtime.clone()
    storage = probe.storage
    assert storage is not None
    rows = np.flatnonzero(storage.occupied).astype(np.int32)
    entity_ids = storage.owner_entity_id[rows].copy()
    policy = _policy(cfg)
    _reset_episode_transients(probe, rows)
    cues = _cue_vector(seed, int(start_tick) * 100, entity_ids)
    expected = np.where(cues > 0.0, int(action_a), int(action_b)).astype(np.int16)
    tick = int(start_tick)
    serial = 700_000 + int(start_tick)

    decision_rows = 0
    hidden_expected_matches = 0
    hidden_sampled_probability: list[float] = []

    _, root_decision = _run_tick(
        probe, policy, cfg, rows, entity_ids,
        tick=tick, seed=seed, inputs=_inputs(cues, rows.size), serial=serial,
        arm=namespace,
    )
    decision_rows += int(rows.size)
    hidden_expected_matches += int(np.count_nonzero(np.asarray(root_decision.action, dtype=np.int16) == expected))
    hidden_sampled_probability.extend(np.asarray(root_decision.probability, dtype=np.float64).tolist())
    tick += 1; serial += 1

    for _ in range(hidden_ticks):
        _, hidden_decision = _run_tick(
            probe, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(None, rows.size), serial=serial,
            arm=namespace,
        )
        decision_rows += int(rows.size)
        hidden_expected_matches += int(np.count_nonzero(np.asarray(hidden_decision.action, dtype=np.int16) == expected))
        hidden_sampled_probability.extend(np.asarray(hidden_decision.probability, dtype=np.float64).tolist())
        tick += 1; serial += 1

    # This is the snapshot boundary used by the old G4 descriptive probe.  It is
    # intentionally retained only so the magnitude of decay contamination can
    # be measured.  It is not treated as the terminal decision boundary.
    legacy_pre_activation_slow = storage.edge_policy_eligibility_value[rows, :2].astype(np.float64).copy()
    legacy_pre_activation_fast = storage.edge_policy_eligibility_fast_value[rows, :2].astype(np.float64).copy()

    storage.node_state[rows] = np.float32(0.0)
    activation = probe.activate(
        rows=rows,
        input_values=_inputs(None, rows.size),
        tick=tick,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )

    # Correct causal boundary: activation has already advanced prior traces but
    # no terminal categorical Action has yet been committed.
    history_slow = storage.edge_policy_eligibility_value[rows, :2].astype(np.float64).copy()
    history_fast = storage.edge_policy_eligibility_fast_value[rows, :2].astype(np.float64).copy()
    decision = _decide(
        policy, cfg, probe, rows, entity_ids,
        tick=tick, seed=seed, potentials=activation.action_potentials,
    )
    if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
        raise AssertionError("SG-11G5 probe narrowed the ordinary eight-Action surface")
    commit = probe.commit_policy_decision_eligibility(
        rows=rows,
        sampled_actions=np.asarray(decision.action, dtype=np.int16),
        logits=np.asarray(decision.logits, dtype=np.float32),
        action_mask=np.asarray(decision.action_mask, dtype=bool),
        temperature=float(cfg.policy.temperature),
        tick=tick,
    )
    after_slow = storage.edge_policy_eligibility_value[rows, :2].astype(np.float64).copy()
    after_fast = storage.edge_policy_eligibility_fast_value[rows, :2].astype(np.float64).copy()
    terminal_slow = after_slow - history_slow
    terminal_fast = after_fast - history_fast
    legacy_terminal_estimate = after_slow - legacy_pre_activation_slow

    history_abs = np.abs(history_slow)
    terminal_abs = np.abs(terminal_slow)
    legacy_terminal_abs = np.abs(legacy_terminal_estimate)
    fast_history_abs = np.abs(history_fast)
    fast_terminal_abs = np.abs(terminal_fast)
    m = float(observer_unit_temporal_mix)
    unit_history = history_slow + m * history_fast
    unit_terminal = terminal_slow + m * terminal_fast
    unit_history_abs = np.abs(unit_history)
    unit_terminal_abs = np.abs(unit_terminal)

    history_mean = float(np.mean(history_abs, dtype=np.float64))
    terminal_mean = float(np.mean(terminal_abs, dtype=np.float64))
    legacy_terminal_mean = float(np.mean(legacy_terminal_abs, dtype=np.float64))
    unit_history_mean = float(np.mean(unit_history_abs, dtype=np.float64))
    unit_terminal_mean = float(np.mean(unit_terminal_abs, dtype=np.float64))
    fast_history_mean = float(np.mean(fast_history_abs, dtype=np.float64))
    fast_terminal_mean = float(np.mean(fast_terminal_abs, dtype=np.float64))

    terminal_nonzero = terminal_abs > 1e-9
    return {
        "rows": int(rows.size),
        "edge_coordinates": 2,
        "decision_rows_before_terminal": int(decision_rows),
        "hidden_expected_action_match_fraction": float(hidden_expected_matches / max(decision_rows, 1)),
        "hidden_sampled_probability_mean": float(np.mean(hidden_sampled_probability, dtype=np.float64)),
        "terminal_expected_action_match_fraction": float(np.mean(np.asarray(decision.action, dtype=np.int16) == expected)),
        "terminal_sampled_probability_mean": float(np.mean(np.asarray(decision.probability, dtype=np.float64))),
        "commit_score_abs_sum_mean": float(np.mean(np.asarray(commit.score_abs_sum, dtype=np.float64))),
        "commit_mark_abs_sum_mean": float(np.mean(np.asarray(commit.mark_abs_sum, dtype=np.float64))),
        "legacy_pre_activation_history_abs_mean": float(np.mean(np.abs(legacy_pre_activation_slow), dtype=np.float64)),
        "corrected_history_at_decision_abs_mean": history_mean,
        "terminal_slow_increment_abs_mean": terminal_mean,
        "legacy_terminal_estimate_abs_mean": legacy_terminal_mean,
        "preactivation_to_decision_decay_abs_mean": float(np.mean(np.abs(history_slow - legacy_pre_activation_slow), dtype=np.float64)),
        "legacy_history_to_terminal_ratio": _safe_ratio(float(np.mean(np.abs(legacy_pre_activation_slow))), legacy_terminal_mean),
        "corrected_history_to_terminal_ratio": _safe_ratio(history_mean, terminal_mean),
        "corrected_history_dominance_fraction": float(np.mean(history_abs > terminal_abs, dtype=np.float64)),
        "corrected_terminal_sign_overwritten_fraction": float(
            np.count_nonzero(terminal_nonzero & (np.sign(after_slow) != np.sign(terminal_slow)))
            / max(int(np.count_nonzero(terminal_nonzero)), 1)
        ),
        "fast_history_abs_mean": fast_history_mean,
        "terminal_fast_increment_abs_mean": fast_terminal_mean,
        "fast_to_slow_history_abs_ratio": _safe_ratio(fast_history_mean, history_mean),
        "fast_to_slow_terminal_abs_ratio": _safe_ratio(fast_terminal_mean, terminal_mean),
                "observer_unit_temporal_mix": m,
        "unit_dual_history_abs_mean": unit_history_mean,
        "unit_dual_terminal_abs_mean": unit_terminal_mean,
        "unit_dual_history_to_terminal_ratio": _safe_ratio(unit_history_mean, unit_terminal_mean),
        "unit_dual_history_dominance_fraction": float(np.mean(unit_history_abs > unit_terminal_abs, dtype=np.float64)),
        "subject_temporal_mix_is_zero": bool(
            np.all(storage.edge_eligibility_temporal_mix[rows, :2] == 0.0)
            and np.all(storage.node_eligibility_temporal_mix[rows] == 0.0)
        ),
        "observer_only_no_subject_write": True,
        "terminal_flag_or_response_window_consumer": False,
        "outcome_or_feedback_consumer": False,
        "thought_event_or_causal_winner_consumer": False,
    }


def _run_scheme(base: Any, *, seed: int, name: str, pair: tuple[int, int], p: Parameters) -> dict[str, Any]:
    cfg = _dual_neutral_config(base, seed=seed, p=p)
    svm = cfg.subject_vm
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(seed * 100_000 + 1, seed * 100_000 + 1 + p.subjects, dtype=np.uint64)
    subject_ids = np.arange(seed * 1_000_000 + 1, seed * 1_000_000 + 1 + p.subjects, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    action_a, action_b = pair
    _configure_graph(runtime, rows, action_a=action_a, action_b=action_b)
    storage = runtime.storage
    assert storage is not None
    storage.node_eligibility_temporal_mix[rows] = np.float32(0.0)
    storage.edge_eligibility_temporal_mix[rows] = np.float32(0.0)
    storage.validate_internal()

    # Reuse the frozen G4 intact RNG namespace so the formal G4 seed panel is
    # a trajectory-matched observer correction rather than a new stochastic panel.
    namespace = f"g4-{name}-intact"
    pre = _evaluate(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=False,
        hidden_ticks=p.hidden_ticks, start_tick=1,
    )
    phase = _train_phase(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=False,
        hidden_ticks=p.hidden_ticks, episodes=p.forward_episodes,
        start_tick=100, write_cut=False,
    )
    post = _evaluate(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b, reversed_mapping=False,
        hidden_ticks=p.hidden_ticks, start_tick=int(phase["end_tick"]) + 20,
    )
    probe = _geometry_probe(
        runtime, cfg, seed=seed, namespace=namespace,
        action_a=action_a, action_b=action_b,
        hidden_ticks=p.hidden_ticks,
        start_tick=int(phase["end_tick"]) + 120,
        observer_unit_temporal_mix=p.observer_unit_temporal_mix,
    )
    return {
        "scheme": name,
        "actions": [int(action_a), int(action_b)],
        "pre_forward": pre,
        "post_forward": post,
        "forward_gain": float(post["correct_probability_mean"] - pre["correct_probability_mean"]),
        "phase": phase,
        "geometry_probe": probe,
        "dual_basis_enabled_subject_mix_zero": True,
    }


def _run_source(config: str, seed: int, p: Parameters) -> dict[str, Any]:
    p.validate()
    base = load_config(config)
    schemes = {
        name: _run_scheme(base, seed=seed, name=name, pair=pair, p=p)
        for name, pair in SCHEMES.items()
    }
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "schemes": schemes,
        "subject_path_uses_terminal_selector": False,
        "subject_path_uses_latest_selector_for_credit": False,
        "subject_path_uses_outcome_identity_for_credit": False,
        "subject_path_uses_a7_or_causal_resolver": False,
        "subject_path_temporal_mix_fixed_zero": True,
        "observer_counterfactual_writes_back": False,
        "replays_g4_intact_rng_identity": True,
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
    parameters: Parameters = Parameters(),
    max_workers: int = 1,
    target_identity: dict[str, Any] | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= len(parameters.seeds):
        raise ValueError("SG-11G5 max_workers must be within source count")
    config_path = Path(config).resolve()
    out = Path(output).resolve()
    if out.exists():
        if not overwrite:
            raise FileExistsError(out)
        import shutil
        shutil.rmtree(out)
    out.mkdir(parents=True)
    jobs = [(str(config_path), int(seed), parameters) for seed in parameters.seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(
            max_workers=min(int(max_workers), len(jobs)),
            mp_context=mp.get_context("spawn"),
        ) as pool:
            records = list(pool.map(_worker, jobs))
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "target_identity": target_identity,
        "records": records,
        "execution": {"max_workers": int(max_workers)},
    }
    report["study_sha256"] = _canonical_sha256(_scientific_payload(report))
    _write_json(out / "study_report.json", report)
    return report


def _parameters_from_target(target_path: str | Path, config_path: Path) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve()
    target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-11G5 target incompatible")
    if target.get("experiment_source_sha256") != _sha256_file(Path(__file__).resolve()):
        raise ValueError("SG-11G5 experiment source mismatch")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-11G5 config mismatch")
    raw = dict(target.get("parameters", {}))
    raw["seeds"] = tuple(int(x) for x in target.get("formal_seeds", ()))
    parameters = Parameters(**raw)
    parameters.validate()
    if any(seed in DEVELOPMENT_SEEDS for seed in parameters.seeds):
        raise ValueError("SG-11G5 formal target reuses development seed")
    return parameters, {
        "target_file": path.name,
        "target_file_sha256": _sha256_file(path),
        "target_schema": TARGET_SCHEMA,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=BASE_CONFIG)
    parser.add_argument("--target")
    parser.add_argument("--seeds", nargs="+", type=int)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.target and args.seeds:
        raise ValueError("SG-11G5 --target and --seeds are mutually exclusive")
    config_path = Path(args.config).resolve()
    target_identity = None
    if args.target:
        parameters, target_identity = _parameters_from_target(args.target, config_path)
    else:
        parameters = Parameters(seeds=tuple(args.seeds) if args.seeds else DEVELOPMENT_SEEDS)
    report = run(
        config_path,
        args.output,
        parameters=parameters,
        max_workers=args.max_workers,
        target_identity=target_identity,
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"], "records": len(report["records"])}, indent=2))


if __name__ == "__main__":
    main()
