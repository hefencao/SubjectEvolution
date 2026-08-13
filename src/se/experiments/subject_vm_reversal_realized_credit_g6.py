"""SG-11G6 trajectory-matched reversal exposure / realized-credit audit.

G6 does not alter the Subject Graph, policy, eligibility, feedback, or world
fixture.  It replays the frozen G4 intact trajectory and observes each reversal
episode at causal boundaries to distinguish three root-cause classes:

* reversed-Action exposure / categorical confidence;
* hidden-thought accumulated policy eligibility versus the terminal decision;
* downstream update clipping / parameter inertia after the combined credit is formed.

All decompositions are observer-only.  No terminal/latest selector, outcome
identity, response-window owner, or counterfactual value is written back.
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
    _g0_parameters,
    _train_phase,
)

STUDY_SCHEMA = "se-subject-vm-reversal-realized-credit-g6-study-v1"
TARGET_SCHEMA = "se-subject-vm-reversal-realized-credit-g6-target-v1"
RECORD_SCHEMA = "se-subject-vm-reversal-realized-credit-g6-record-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (20201, 20202)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    subjects: int = 12
    episodes_per_phase: int = 24
    hidden_ticks: int = 8

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G6 seeds must be unique and nonempty")
        if (self.subjects, self.episodes_per_phase, self.hidden_ticks) != (12, 24, 8):
            raise ValueError("SG-11G6 must preserve the frozen G4 trajectory contract")


def _margin(values: np.ndarray) -> np.ndarray:
    raw = np.asarray(values, dtype=np.float64)
    if raw.ndim != 2 or raw.shape[1] != 2:
        raise ValueError("SG-11G6 margin requires the two G4 learnable edges")
    # G4 edge 0 drives action_a and edge 1 drives action_b.  Under the reversed
    # cue mapping, increasing edge1-edge0 is corrective for both cue signs.
    return raw[:, 1] - raw[:, 0]


def _safe_mean(values: list[float]) -> float:
    return float(np.mean(np.asarray(values, dtype=np.float64))) if values else 0.0


def _safe_fraction(count: int, total: int) -> float:
    return float(count / total) if total else 0.0


def _run_reversal_diagnostic_phase(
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
    serial = 1 + start_tick * 10

    total = 0
    sampled_correct = sampled_old = sampled_other = 0
    correct_probability: list[float] = []
    old_probability: list[float] = []
    sampled_probability: list[float] = []
    history_signal: list[float] = []
    terminal_signal: list[float] = []
    combined_signal: list[float] = []
    actual_update: list[float] = []
    actual_update_correct: list[float] = []
    actual_update_old: list[float] = []
    actual_update_other: list[float] = []
    terminal_positive = combined_positive = actual_positive = 0
    history_opposes_terminal = history_flips_terminal = 0
    terminal_nonzero = 0
    actual_matches_combined = combined_nonzero = 0
    bound_before = 0
    zero_actual_with_signal = 0
    modulation_values: list[float] = []
    l1_values: list[float] = []

    gate_margin_before = _margin(storage.edge_learned_forward_gate_delta[rows, :2]).copy()
    decay = float(cfg.subject_vm.eligibility.decay)
    step = float(cfg.subject_vm.feedback_plasticity.step_scale)
    bound = float(cfg.subject_vm.feedback_plasticity.edge_forward_gate_bound)

    for episode in range(episodes):
        _reset_episode_transients(runtime, rows)
        cues = _cue_vector(seed, episode + start_tick * 100, entity_ids)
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
        # Correct history boundary: activation decay has happened, terminal
        # categorical sample/commit has not.
        history = storage.edge_policy_eligibility_value[rows, :2].astype(np.float64).copy()
        decision = _decide(
            policy, cfg, runtime, rows, entity_ids,
            tick=tick, seed=seed, potentials=activation.action_potentials,
        )
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
            raise AssertionError("SG-11G6 narrowed the ordinary eight-Action surface")
        probs = _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))
        selected = np.asarray(decision.action, dtype=np.int16)
        expected = _expected(cues, action_a, action_b, True)
        old_expected = _expected(cues, action_a, action_b, False)
        idx = np.arange(rows.size)
        correct_probability.extend(probs[idx, expected].tolist())
        old_probability.extend(probs[idx, old_expected].tolist())
        sampled_probability.extend(np.asarray(decision.probability, dtype=np.float64).tolist())

        runtime.commit_policy_decision_eligibility(
            rows=rows,
            sampled_actions=selected,
            logits=np.asarray(decision.logits, dtype=np.float32),
            action_mask=np.asarray(decision.action_mask, dtype=bool),
            temperature=float(cfg.policy.temperature),
            tick=tick,
        )
        after_commit = storage.edge_policy_eligibility_value[rows, :2].astype(np.float64).copy()
        terminal = after_commit - history
        is_correct = selected == expected
        is_old = selected == old_expected
        is_other = ~(is_correct | is_old)
        sampled_correct += int(np.count_nonzero(is_correct))
        sampled_old += int(np.count_nonzero(is_old))
        sampled_other += int(np.count_nonzero(is_other))
        total += int(rows.size)

        outcome = np.where(is_correct, 1.0, -1.0).astype(np.float32)
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=_event_ids(seed, namespace, serial, rows.size),
                actions=selected,
                probabilities=np.asarray(decision.probability, dtype=np.float32),
                outcome=outcome,
            )
        )
        tick += 1; serial += 1

        learned_before = storage.edge_learned_forward_gate_delta[rows, :2].astype(np.float64).copy()
        current_before = storage.edge_forward_gate[rows, :2].astype(np.float64) + learned_before
        bound_before += int(np.count_nonzero(np.any(np.abs(current_before) >= bound - 1e-7, axis=1)))
        activation2, _ = _run_tick(
            runtime, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(None, rows.size),
            serial=serial, arm=namespace,
        )
        tick += 1; serial += 1
        batch = activation2.feedback_plasticity
        if batch is None:
            raise AssertionError("SG-11G6 expected ordinary feedback plasticity")
        mod = np.asarray(batch.modulation, dtype=np.float64)
        modulation_values.extend(mod.tolist())
        l1_values.extend(np.asarray(batch.applied_l1_delta, dtype=np.float64).tolist())

        learned_after = storage.edge_learned_forward_gate_delta[rows, :2].astype(np.float64).copy()
        actual = _margin(learned_after - learned_before)
        # The next feedback activation advances the slow basis by exactly one
        # tick before plasticity snapshots it.  G6's subject mix remains the G4
        # single slow basis, so this is an observer decomposition of the exact
        # pre-clipping linear signal, not a counterfactual write.
        hsig = _margin(history * decay) * mod * step
        tsig = _margin(terminal * decay) * mod * step
        csig = hsig + tsig
        history_signal.extend(hsig.tolist())
        terminal_signal.extend(tsig.tolist())
        combined_signal.extend(csig.tolist())
        actual_update.extend(actual.tolist())
        actual_update_correct.extend(actual[is_correct].tolist())
        actual_update_old.extend(actual[is_old].tolist())
        actual_update_other.extend(actual[is_other].tolist())

        nz_t = np.abs(tsig) > 1e-12
        nz_c = np.abs(csig) > 1e-12
        terminal_nonzero += int(np.count_nonzero(nz_t))
        combined_nonzero += int(np.count_nonzero(nz_c))
        terminal_positive += int(np.count_nonzero(tsig > 0.0))
        combined_positive += int(np.count_nonzero(csig > 0.0))
        actual_positive += int(np.count_nonzero(actual > 0.0))
        history_opposes_terminal += int(np.count_nonzero(nz_t & (hsig * tsig < 0.0)))
        history_flips_terminal += int(np.count_nonzero((tsig > 0.0) & (csig <= 0.0)))
        actual_matches_combined += int(np.count_nonzero(nz_c & (np.sign(actual) == np.sign(csig))))
        zero_actual_with_signal += int(np.count_nonzero(nz_c & (np.abs(actual) <= 1e-12)))

    gate_margin_after = _margin(storage.edge_learned_forward_gate_delta[rows, :2]).copy()
    return {
        "end_tick": int(tick),
        "rows": int(rows.size),
        "episodes": int(episodes),
        "decision_count": int(total),
        "terminal_correct_fraction": _safe_fraction(sampled_correct, total),
        "terminal_old_mapping_fraction": _safe_fraction(sampled_old, total),
        "terminal_other_action_fraction": _safe_fraction(sampled_other, total),
        "reversed_correct_probability_mean": _safe_mean(correct_probability),
        "old_mapping_probability_mean": _safe_mean(old_probability),
        "sampled_probability_mean": _safe_mean(sampled_probability),
        "history_linear_reversal_signal_mean": _safe_mean(history_signal),
        "terminal_linear_reversal_signal_mean": _safe_mean(terminal_signal),
        "combined_linear_reversal_signal_mean": _safe_mean(combined_signal),
        "terminal_linear_reversal_signal_positive_fraction": _safe_fraction(terminal_positive, total),
        "combined_linear_reversal_signal_positive_fraction": _safe_fraction(combined_positive, total),
        "actual_reversal_margin_update_mean": _safe_mean(actual_update),
        "actual_reversal_margin_update_positive_fraction": _safe_fraction(actual_positive, total),
        "actual_update_mean_given_terminal_correct": _safe_mean(actual_update_correct),
        "actual_update_mean_given_old_mapping": _safe_mean(actual_update_old),
        "actual_update_mean_given_other_action": _safe_mean(actual_update_other),
        "history_opposes_terminal_signal_fraction": _safe_fraction(history_opposes_terminal, terminal_nonzero),
        "history_flips_positive_terminal_signal_fraction": _safe_fraction(history_flips_terminal, terminal_nonzero),
        "actual_matches_combined_signal_sign_fraction": _safe_fraction(actual_matches_combined, combined_nonzero),
        "zero_actual_update_with_nonzero_combined_signal_fraction": _safe_fraction(zero_actual_with_signal, combined_nonzero),
        "parameter_bound_row_fraction_before_feedback": _safe_fraction(bound_before, total),
        "feedback_modulation_abs_mean": _safe_mean([abs(x) for x in modulation_values]),
        "applied_l1_delta_mean": _safe_mean(l1_values),
        "gate_reversal_margin_before_mean": float(np.mean(gate_margin_before, dtype=np.float64)),
        "gate_reversal_margin_after_mean": float(np.mean(gate_margin_after, dtype=np.float64)),
        "gate_reversal_margin_change_mean": float(np.mean(gate_margin_after - gate_margin_before, dtype=np.float64)),
        "observer_only": True,
        "subject_path_changed": False,
        "terminal_or_latest_selector_writes_back": False,
        "response_window_credit_owner": False,
        "outcome_identity_credit_owner": False,
    }


def _run_scheme(base: Any, *, seed: int, name: str, pair: tuple[int, int], p: Parameters) -> dict[str, Any]:
    svm = _subject_vm_config(base, _g0_parameters(seed), "intact")
    cfg = replace(base, run=replace(base.run, seed=int(seed)), policy=replace(base.policy, temperature=1.0), subject_vm=svm)
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(seed * 100_000 + 1, seed * 100_000 + 1 + p.subjects, dtype=np.uint64)
    subject_ids = np.arange(seed * 1_000_000 + 1, seed * 1_000_000 + 1 + p.subjects, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(svm, entity_capacity=p.subjects, active_rows=rows, entity_ids=entity_ids, subject_ids=subject_ids)
    action_a, action_b = pair
    _configure_graph(runtime, rows, action_a=action_a, action_b=action_b)
    namespace = f"g4-{name}-intact"

    pre_forward = _evaluate(runtime, cfg, seed=seed, namespace=namespace, action_a=action_a, action_b=action_b, reversed_mapping=False, hidden_ticks=p.hidden_ticks, start_tick=1)
    phase1 = _train_phase(runtime, cfg, seed=seed, namespace=namespace, action_a=action_a, action_b=action_b, reversed_mapping=False, hidden_ticks=p.hidden_ticks, episodes=p.episodes_per_phase, start_tick=100, write_cut=False)
    post_forward = _evaluate(runtime, cfg, seed=seed, namespace=namespace, action_a=action_a, action_b=action_b, reversed_mapping=False, hidden_ticks=p.hidden_ticks, start_tick=int(phase1["end_tick"]) + 20)
    pre_reversed = _evaluate(runtime, cfg, seed=seed, namespace=namespace, action_a=action_a, action_b=action_b, reversed_mapping=True, hidden_ticks=p.hidden_ticks, start_tick=int(phase1["end_tick"]) + 100)
    phase2 = _run_reversal_diagnostic_phase(runtime, cfg, seed=seed, namespace=namespace, action_a=action_a, action_b=action_b, hidden_ticks=p.hidden_ticks, episodes=p.episodes_per_phase, start_tick=int(phase1["end_tick"]) + 200)
    post_reversed = _evaluate(runtime, cfg, seed=seed, namespace=namespace, action_a=action_a, action_b=action_b, reversed_mapping=True, hidden_ticks=p.hidden_ticks, start_tick=int(phase2["end_tick"]) + 20)
    forward_after_reversal = _evaluate(runtime, cfg, seed=seed, namespace=namespace, action_a=action_a, action_b=action_b, reversed_mapping=False, hidden_ticks=p.hidden_ticks, start_tick=int(phase2["end_tick"]) + 100)
    return {
        "scheme": name,
        "actions": [int(action_a), int(action_b)],
        "pre_forward": pre_forward,
        "post_forward": post_forward,
        "forward_gain": float(post_forward["correct_probability_mean"] - pre_forward["correct_probability_mean"]),
        "pre_reversed": pre_reversed,
        "post_reversed": post_reversed,
        "reversal_gain": float(post_reversed["correct_probability_mean"] - pre_reversed["correct_probability_mean"]),
        "forward_after_reversal": forward_after_reversal,
        "phase1": phase1,
        "phase2_diagnostic": phase2,
    }


def _run_source(config: str, seed: int, p: Parameters) -> dict[str, Any]:
    p.validate()
    base = load_config(config)
    schemes = {name: _run_scheme(base, seed=seed, name=name, pair=pair, p=p) for name, pair in SCHEMES.items()}
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "schemes": schemes,
        "replays_g4_intact_rng_identity": True,
        "subject_path_changed": False,
        "observer_writes_back": False,
        "terminal_or_latest_selector": False,
        "outcome_identity_credit": False,
        "response_window_credit_owner": False,
    }


def _worker(job: tuple[str, int, Parameters]) -> dict[str, Any]:
    return _run_source(job[0], int(job[1]), job[2])


def _scientific_payload(report: dict[str, Any]) -> dict[str, Any]:
    payload = dict(report); payload.pop("execution", None); payload.pop("study_sha256", None); return payload


def run(config: str | Path, output: str | Path, *, parameters: Parameters = Parameters(), max_workers: int = 1, target_identity: dict[str, Any] | None = None, overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= len(parameters.seeds):
        raise ValueError("SG-11G6 max_workers must be within source count")
    cp = Path(config).resolve(); out = Path(output).resolve()
    if out.exists():
        if not overwrite: raise FileExistsError(out)
        import shutil; shutil.rmtree(out)
    out.mkdir(parents=True)
    jobs = [(str(cp), int(seed), parameters) for seed in parameters.seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers), len(jobs)), mp_context=mp.get_context("spawn")) as pool:
            records = list(pool.map(_worker, jobs))
    report = {"schema": STUDY_SCHEMA, "project_version": __version__, "config": cp.name, "config_file_sha256": _sha256_file(cp), "parameters": asdict(parameters), "target_identity": target_identity, "records": records, "execution": {"max_workers": int(max_workers)}}
    report["study_sha256"] = _canonical_sha256(_scientific_payload(report)); _write_json(out / "study_report.json", report); return report


def _parameters_from_target(target_path: str | Path, config_path: Path) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve(); target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED": raise ValueError("SG-11G6 target incompatible")
    if target.get("experiment_source_sha256") != _sha256_file(Path(__file__).resolve()): raise ValueError("SG-11G6 experiment source mismatch")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path): raise ValueError("SG-11G6 config mismatch")
    raw = dict(target.get("parameters", {})); raw["seeds"] = tuple(int(x) for x in target.get("formal_seeds", ()))
    p = Parameters(**raw); p.validate()
    if any(seed in DEVELOPMENT_SEEDS for seed in p.seeds): raise ValueError("SG-11G6 formal target reuses development seed")
    return p, {"target_file": path.name, "target_file_sha256": _sha256_file(path), "target_schema": TARGET_SCHEMA}


def _write_target_source_shard(config_path: Path, target_path: str | Path, seed: int, output: str | Path, *, overwrite: bool) -> dict[str, Any]:
    parameters, target_identity = _parameters_from_target(target_path, config_path)
    if int(seed) not in parameters.seeds:
        raise ValueError("SG-11G6 source shard seed is not in the preregistered formal panel")
    out = Path(output).resolve()
    if out.exists():
        if not overwrite:
            raise FileExistsError(out)
        import shutil; shutil.rmtree(out)
    out.mkdir(parents=True)
    record = _run_source(str(config_path), int(seed), replace(parameters, seeds=(int(seed),)))
    payload = {
        "schema": "se-subject-vm-reversal-realized-credit-g6-source-shard-v1",
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "target_identity": target_identity,
        "formal_panel_seeds": [int(x) for x in parameters.seeds],
        "record": record,
    }
    payload["shard_sha256"] = _canonical_sha256({k: v for k, v in payload.items() if k != "shard_sha256"})
    _write_json(out / "source_record.json", payload)
    return payload


def _assemble_target_shards(config_path: Path, target_path: str | Path, shard_paths: list[str], output: str | Path, *, overwrite: bool) -> dict[str, Any]:
    parameters, target_identity = _parameters_from_target(target_path, config_path)
    expected = tuple(int(x) for x in parameters.seeds)
    records_by_seed: dict[int, dict[str, Any]] = {}
    shard_hashes: list[str] = []
    for raw in shard_paths:
        path = Path(raw).resolve()
        if path.is_dir(): path = path / "source_record.json"
        shard = json.loads(path.read_text(encoding="utf-8"))
        if shard.get("schema") != "se-subject-vm-reversal-realized-credit-g6-source-shard-v1":
            raise ValueError("SG-11G6 shard schema mismatch")
        if shard.get("target_identity") != target_identity or tuple(int(x) for x in shard.get("formal_panel_seeds", ())) != expected:
            raise ValueError("SG-11G6 shard target identity/panel mismatch")
        check = _canonical_sha256({k: v for k, v in shard.items() if k != "shard_sha256"})
        if check != shard.get("shard_sha256"):
            raise ValueError("SG-11G6 shard digest mismatch")
        record = dict(shard["record"]); seed = int(record["seed"])
        if seed in records_by_seed: raise ValueError("SG-11G6 duplicate source shard seed")
        records_by_seed[seed] = record; shard_hashes.append(str(shard["shard_sha256"]))
    if set(records_by_seed) != set(expected):
        raise ValueError(f"SG-11G6 shard panel incomplete: expected={sorted(expected)} actual={sorted(records_by_seed)}")
    out = Path(output).resolve()
    if out.exists():
        if not overwrite: raise FileExistsError(out)
        import shutil; shutil.rmtree(out)
    out.mkdir(parents=True)
    report = {
        "schema": STUDY_SCHEMA, "project_version": __version__, "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path), "parameters": asdict(parameters),
        "target_identity": target_identity, "records": [records_by_seed[s] for s in expected],
        "execution": {"assembled_source_shards": len(shard_hashes), "source_shard_sha256": shard_hashes},
    }
    report["study_sha256"] = _canonical_sha256(_scientific_payload(report)); _write_json(out / "study_report.json", report); return report


def main() -> None:
    pa = argparse.ArgumentParser(); pa.add_argument("--config", default=BASE_CONFIG); pa.add_argument("--target"); pa.add_argument("--seeds", nargs="+", type=int); pa.add_argument("--source-seed", type=int); pa.add_argument("--assemble-shards", nargs="+"); pa.add_argument("--output", required=True); pa.add_argument("--max-workers", type=int, default=1); pa.add_argument("--overwrite", action="store_true"); a = pa.parse_args()
    cp = Path(a.config).resolve()
    if a.source_seed is not None:
        if not a.target or a.seeds or a.assemble_shards: raise ValueError("SG-11G6 --source-seed requires only --target")
        shard = _write_target_source_shard(cp, a.target, a.source_seed, a.output, overwrite=a.overwrite)
        print(json.dumps({"seed": int(shard["record"]["seed"]), "shard_sha256": shard["shard_sha256"]}, indent=2)); return
    if a.assemble_shards:
        if not a.target or a.seeds: raise ValueError("SG-11G6 --assemble-shards requires only --target")
        report = _assemble_target_shards(cp, a.target, a.assemble_shards, a.output, overwrite=a.overwrite)
        print(json.dumps({"study_sha256": report["study_sha256"], "records": len(report["records"])}, indent=2)); return
    if a.target and a.seeds: raise ValueError("SG-11G6 --target and --seeds are mutually exclusive")
    ident = None
    if a.target: p, ident = _parameters_from_target(a.target, cp)
    else: p = Parameters(seeds=tuple(a.seeds) if a.seeds else DEVELOPMENT_SEEDS)
    report = run(cp, a.output, parameters=p, max_workers=a.max_workers, target_identity=ident, overwrite=a.overwrite)
    print(json.dumps({"study_sha256": report["study_sha256"], "records": len(report["records"])}, indent=2))


if __name__ == "__main__":
    main()
