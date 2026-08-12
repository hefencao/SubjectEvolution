"""F1-v17 balanced latent-context reversal substrate.

This study is the preregistration-development bridge required by the formal
F1-v16 negative.  It deliberately freezes the F1-v14 sampled-policy causal
ancestry credit substrate and the per-event custody/contest/material physics.
Only the *world context schedule* changes.

The previous F1 regime schedule sampled a fresh hidden high/low block every
8 cycles.  That schedule gave lifetime plasticity very little time to amortize
an acquired policy before the latent context changed, and it also did not
force balanced context exposure.  v17 therefore uses result-independent,
source-specific paired epochs: every adjacent pair of 64-cycle epochs contains
exactly one high-contest and one low-contest epoch, with pair orientation drawn
from the source hash.  The current context is never subject-visible; it must be
inferred from ordinary objective consequences.

No reward, value, A7/K3 authority, response-specific credit slot, historical
selector, Action narrowing, or new credit mechanism is introduced.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from typing import Any

from ..policy import Action
from .catalytic_feedback_network_incubation_f1 import Parameters, _h64
from . import catalytic_feedback_network_incubation_f1_within_world_selection as _shared_world
from .subject_vm_short_paired_study import _write_json

STAGE = "FB-F1CR"
DEVELOPMENT_SCHEMA = "se-catalytic-feedback-network-incubation-f1-context-reversal-v17"
CONTEXT_SCHEMA = "balanced-latent-paired-epoch-reversal-v1"
PARENT_AUTHORITY = "2b32f602fd3e22a17eadc4e38582a68d642e5d25"
CONTEXT_EPOCH_CYCLES = 64
DEVELOPMENT_CYCLES = 256


def _derive_seed(index: int) -> int:
    return int.from_bytes(
        hashlib.sha256(
            f"{PARENT_AUTHORITY}|{STAGE}|development-source|{int(index)}".encode("ascii")
        ).digest()[:4],
        "big",
    ) & 0x7FFFFFFF


DEVELOPMENT_SEEDS = tuple(_derive_seed(index) for index in range(3))


def _pair_first_high(seed: int, pair_index: int) -> bool:
    return bool(_h64(STAGE, "context-pair", int(seed), int(pair_index)) & 1)


def _regime_high(seed: int, cycle: int, p: Parameters) -> bool:
    if CONTEXT_EPOCH_CYCLES <= 0:
        raise RuntimeError("F1-v17 context epoch must be positive")
    epoch = int(cycle) // CONTEXT_EPOCH_CYCLES
    pair = epoch // 2
    first_high = _pair_first_high(seed, pair)
    return first_high if (epoch % 2 == 0) else (not first_high)


def _contest_slot(seed: int, cycle: int, object_index: int, p: Parameters) -> bool:
    probability = p.high_contest_probability if _regime_high(seed, cycle, p) else p.low_contest_probability
    word = _h64(STAGE, "contest", int(seed), int(cycle), int(object_index))
    return word / float(2**64) < probability


def _context_schedule(seed: int, cycles: int) -> dict[str, Any]:
    if cycles <= 0 or cycles % (2 * CONTEXT_EPOCH_CYCLES) != 0:
        raise ValueError("F1-v17 cycles must contain complete paired context epochs")
    epochs = cycles // CONTEXT_EPOCH_CYCLES
    states = [bool(_regime_high(seed, epoch * CONTEXT_EPOCH_CYCLES, Parameters())) for epoch in range(epochs)]
    within_pair_reversals = sum(states[index] != states[index + 1] for index in range(0, epochs, 2))
    total_switches = sum(states[index] != states[index - 1] for index in range(1, epochs))
    words = [f"{index}:{int(value)}" for index, value in enumerate(states)]
    return {
        "schema": CONTEXT_SCHEMA,
        "epoch_cycles": CONTEXT_EPOCH_CYCLES,
        "epoch_world_ticks": CONTEXT_EPOCH_CYCLES * 3,
        "epochs": epochs,
        "high_epochs": int(sum(states)),
        "low_epochs": int(epochs - sum(states)),
        "within_pair_reversals": int(within_pair_reversals),
        "total_switches": int(total_switches),
        "states": ["high" if value else "low" for value in states],
        "fingerprint": hashlib.sha256("\n".join(words).encode("ascii")).hexdigest(),
        "balanced_high_low": sum(states) * 2 == epochs,
        "every_epoch_pair_reverses": within_pair_reversals == epochs // 2,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "feedback_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
        "context_is_inferred_only_from_ordinary_world_consequences": True,
        "credit_substrate_unchanged_from_f1_v14": True,
        "per_event_world_physics_unchanged_from_f1_v14": True,
    }


def _attached_action_contrast(record: dict[str, Any]) -> dict[str, Any]:
    accounting = record["cohort_accounting"]
    result: dict[str, Any] = {}
    for cohort in ("intact", "write-cut"):
        bucket = accounting[cohort]
        high = bucket["response_action_counts_high"]
        low = bucket["response_action_counts_low"]
        high_attached = int(high[int(Action.REST)] + high[int(Action.SIGNAL)])
        low_attached = int(low[int(Action.REST)] + low[int(Action.SIGNAL)])
        high_contained = (
            float(high[int(Action.REST)] / high_attached) if high_attached else None
        )
        low_contained = (
            float(low[int(Action.REST)] / low_attached) if low_attached else None
        )
        result[cohort] = {
            "high_attached_actions": high_attached,
            "low_attached_actions": low_attached,
            "high_contained_share_given_attached": high_contained,
            "low_contained_share_given_attached": low_contained,
            "high_minus_low_contained_share": (
                None if high_contained is None or low_contained is None else high_contained - low_contained
            ),
        }
    intact = result["intact"]["high_minus_low_contained_share"]
    cut = result["write-cut"]["high_minus_low_contained_share"]
    result["intact_minus_cut_context_adaptation_contrast"] = (
        None if intact is None or cut is None else float(intact - cut)
    )
    return result


def _parameters(*, cycles: int, population_scale: int, experience_density: int) -> Parameters:
    if population_scale not in (1, 2, 4, 8):
        raise ValueError("F1-v17 population_scale must be 1, 2, 4 or 8")
    if experience_density not in (1, 2):
        raise ValueError("F1-v17 experience_density must be 1 or 2")
    if cycles % (2 * CONTEXT_EPOCH_CYCLES) != 0:
        raise ValueError("F1-v17 cycles must be a multiple of 128")
    p = replace(
        Parameters(),
        cycles=int(cycles),
        founders=64 * int(population_scale),
        max_entities=192 * int(population_scale),
        objects_per_cycle=16 * int(population_scale) * int(experience_density),
        material_per_channel_per_object=0.025 / int(experience_density),
        experience_density_multiplier=int(experience_density),
    )
    p.validate()
    return p


def _run_source(
    seed: int,
    output_root: Path,
    p: Parameters,
    *,
    progress_path: Path | None = None,
    progress_identity: dict[str, Any] | None = None,
    checkpoint_interval_cycles: int | None = None,
) -> dict[str, Any]:
    # F1-v16 is a frozen execution source whose target binds its exact bytes.
    # Inject the new study-only context schedule only inside this worker process
    # and restore the original module globals even if execution fails.
    original_regime_high = _shared_world._regime_high
    original_contest_slot = _shared_world._contest_slot
    _shared_world._regime_high = _regime_high
    _shared_world._contest_slot = _contest_slot
    try:
        record = _shared_world._run_world(
            seed=int(seed),
            output_root=output_root,
            p=p,
            progress_path=progress_path,
            progress_identity=progress_identity,
            checkpoint_interval_cycles=checkpoint_interval_cycles,
        )
    finally:
        _shared_world._regime_high = original_regime_high
        _shared_world._contest_slot = original_contest_slot
    context = _context_schedule(int(seed), int(p.cycles))
    hard = record["hard_mechanism_gate"]
    context_gate = {
        "balanced_high_low": bool(context["balanced_high_low"]),
        "every_epoch_pair_reverses": bool(context["every_epoch_pair_reverses"]),
        "context_hidden_from_subject": bool(
            not context["subject_visible"]
            and not context["policy_consumer"]
            and not context["subject_graph_consumer"]
            and not context["feedback_consumer"]
        ),
        "shared_world_mechanism_intact": bool(all(bool(value) for value in hard.values())),
    }
    return {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seed": int(seed),
        "parameters": asdict(p),
        "context_schedule": context,
        "context_hard_gate": context_gate,
        "selection_contrast": record["selection_contrast"],
        "pair_outcomes": record["pair_outcomes"],
        "final_cohorts": record["final_cohorts"],
        "cohort_accounting": record["cohort_accounting"],
        "treatment_audit": record["treatment_audit"],
        "hard_mechanism_gate": hard,
        "context_adaptation_audit": _attached_action_contrast(record),
        "requested_backend": record["requested_backend"],
        "execution_backend": record["execution_backend"],
        "role_schedule_fingerprint": record["role_schedule_fingerprint"],
        "claim_boundary": (
            "F1-v17 development only. This freezes the F1-v14 credit substrate and changes only the "
            "result-independent hidden context schedule to balanced 64-cycle paired reversals. It can "
            "test mechanism viability and whether acquired lifetime plasticity begins to show regime-"
            "conditioned behavior/selection under the new context requirement. It cannot qualify RL, "
            "ThoughtEvent attribution, propagated knowledge, scalar value, or formal selection advantage."
        ),
    }


def _worker(job: tuple[int, str, dict[str, Any]]) -> dict[str, Any]:
    seed, output_root, raw = job
    p = Parameters(**raw)
    return _run_source(seed=int(seed), output_root=Path(output_root), p=p)


def run_development(
    *,
    seeds: tuple[int, ...],
    output: Path,
    cycles: int = DEVELOPMENT_CYCLES,
    population_scale: int = 1,
    experience_density: int = 2,
    max_workers: int = 1,
) -> dict[str, Any]:
    if max_workers < 1:
        raise ValueError("F1-v17 max_workers must be positive")
    if any(int(seed) <= 0 for seed in seeds):
        raise ValueError("F1-v17 development seeds must be positive")
    p = _parameters(
        cycles=int(cycles),
        population_scale=int(population_scale),
        experience_density=int(experience_density),
    )
    runtime_root = output.parent / f"{output.stem}_runtime"
    jobs = [(int(seed), str(runtime_root), asdict(p)) for seed in seeds]
    if max_workers == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers), len(jobs))) as pool:
            records = list(pool.map(_worker, jobs))
    records.sort(key=lambda row: int(row["seed"]))
    payload = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seeds": [int(seed) for seed in seeds],
        "parameters": asdict(p),
        "context_contract": {
            "schema": CONTEXT_SCHEMA,
            "epoch_cycles": CONTEXT_EPOCH_CYCLES,
            "formal_1024_cycle_epochs": 16,
            "formal_1024_cycle_high_epochs": 8,
            "formal_1024_cycle_low_epochs": 8,
            "minimum_formal_within_pair_reversals": 8,
            "context_subject_visible": False,
            "per_event_world_physics_unchanged_from_f1_v14": True,
            "credit_substrate_unchanged_from_f1_v14": True,
            "static_action_frequency_shortcut_control": (
                "balanced epochs make the context-effective REST/SIGNAL frequency 50/50; a context-blind "
                "frequency-matched policy cannot know which epoch receives which transition"
            ),
        },
        "records": records,
        "claim_boundary": records[0]["claim_boundary"] if records else "",
    }
    _write_json(output, payload)
    return payload


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="F1-v17 balanced latent-context reversal development")
    sub = parser.add_subparsers(dest="command", required=True)
    development = sub.add_parser("development")
    development.add_argument("--output", type=Path, required=True)
    development.add_argument("--cycles", type=int, default=DEVELOPMENT_CYCLES)
    development.add_argument("--population-scale", type=int, choices=(1, 2, 4, 8), default=1)
    development.add_argument("--experience-density", type=int, choices=(1, 2), default=2)
    development.add_argument("--seeds", nargs="*", type=int, default=list(DEVELOPMENT_SEEDS))
    development.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args(argv)
    if args.command == "development":
        run_development(
            seeds=tuple(args.seeds),
            output=args.output.resolve(),
            cycles=int(args.cycles),
            population_scale=int(args.population_scale),
            experience_density=int(args.experience_density),
            max_workers=int(args.max_workers),
        )


if __name__ == "__main__":
    main()
