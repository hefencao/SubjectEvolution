"""SG-52B hidden-aperiodic F1 feedback-causal learning development.

SG-52A qualified the *task* as feedback-history identifiable while rejecting
always-contained, always-exposed, frozen-random and preregistered absolute-tick
clock shortcuts.  SG-52B now attaches exactly that hidden schedule owner to the
existing F1 shared-world matched-cohort experiment.

No new Subject Graph node, value head, reward, selector, or learning rule is
introduced.  The `plasticity-write-cut` cohort is the network-internal causal
control: it executes the same ordinary feedback/plasticity computation and pays
the same costs, but acquired node/edge learned deltas are cleared after each
ordinary world step before they can influence the future.  Innate/stress/
recurrent Action tendencies are therefore shared by intact and cut cohorts.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any

from . import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from .catalytic_feedback_network_incubation_f1 import Parameters, _h64
from .catalytic_feedback_network_incubation_f1_context_reversal import (
    _attached_action_contrast,
    _parameters as _f1_parameters,
)
from .catalytic_hidden_aperiodic_feedback_identifiability_sg52 import (
    hidden_schedule,
    FORMAL_SCHEMA as SG52A_FORMAL_SCHEMA,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-52B"
DEVELOPMENT_SCHEMA = "se-sg52b-hidden-aperiodic-f1-feedback-causal-development-v1"
PARENT_AUTHORITY = "6517001210f1ee5f6ac90e5ca2d9ea2c5bc77a69"
DEVELOPMENT_CYCLES = 512
DEVELOPMENT_SEEDS = (52101, 52102)


def _regime_high(seed: int, cycle: int, p: Parameters) -> bool:
    schedule = hidden_schedule(int(seed), int(p.cycles))
    for segment in schedule["segments"]:
        if int(segment["start_episode"]) <= int(cycle) < int(segment["stop_episode_exclusive"]):
            return segment["regime"] == "high"
    raise IndexError("SG-52B cycle outside hidden schedule")


def _contest_slot(seed: int, cycle: int, object_index: int, p: Parameters) -> bool:
    probability = p.high_contest_probability if _regime_high(seed, cycle, p) else p.low_contest_probability
    word = _h64(STAGE, "contest", int(seed), int(cycle), int(object_index))
    return word / float(2**64) < float(probability)


def _context_schedule(seed: int, p: Parameters) -> dict[str, Any]:
    schedule = dict(hidden_schedule(int(seed), int(p.cycles)))
    schedule.update(
        {
            "f1_cycle_consumer": True,
            "subject_visible": False,
            "policy_consumer": False,
            "subject_graph_consumer": False,
            "feedback_consumer": False,
            "random_stream_consumer": False,
            "reward_or_value_semantics": False,
            "context_is_inferred_only_from_ordinary_world_consequences": True,
            "sg52a_formal_schema": SG52A_FORMAL_SCHEMA,
        }
    )
    return schedule


def parameters(*, cycles: int = DEVELOPMENT_CYCLES, population_scale: int = 1, experience_density: int = 2) -> Parameters:
    if int(cycles) != DEVELOPMENT_CYCLES:
        raise ValueError("SG-52B development cycles are frozen at 512")
    p = _f1_parameters(cycles=int(cycles), population_scale=int(population_scale), experience_density=int(experience_density))
    if (float(p.high_contest_probability), float(p.low_contest_probability)) != (0.9, 0.1):
        raise ValueError("SG-52B must preserve SG-52A/F1 contest probabilities")
    return p


def run_source(*, seed: int, output_root: Path, p: Parameters) -> dict[str, Any]:
    original_regime = shared._regime_high
    original_contest = shared._contest_slot
    shared._regime_high = _regime_high
    shared._contest_slot = _contest_slot
    try:
        record = shared._run_world(seed=int(seed), output_root=output_root, p=p)
    finally:
        shared._regime_high = original_regime
        shared._contest_slot = original_contest
    context = _context_schedule(int(seed), p)
    adaptation = _attached_action_contrast(record)
    hard = record["hard_mechanism_gate"]
    context_hard = {
        "balanced_high_low": bool(context["balanced_high_low"]),
        "aperiodic_nonconstant_dwell": bool(context["dwell_lengths_nonconstant"]),
        "hidden_from_subject": bool(
            not context["subject_visible"]
            and not context["policy_consumer"]
            and not context["subject_graph_consumer"]
            and not context["feedback_consumer"]
        ),
        "shared_world_hard_mechanism": bool(all(bool(value) for value in hard.values())),
        "write_cut_is_real": bool(float(record["treatment_audit"]["write_cut_reverted_l1"]) > 0.0),
        "write_cut_final_acquired_zero": bool(float(record["treatment_audit"]["write_cut_final_acquired_l1"]) == 0.0),
        "both_cohorts_pay_plasticity_cost": bool(hard["both_cohorts_pay_plasticity_cost"]),
        "static_inherited_policy_shortcut_absent": bool(hard["static_policy_shortcut_absent"]),
    }
    return {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seed": int(seed),
        "parameters": asdict(p),
        "context_schedule": context,
        "context_hard_gate": context_hard,
        "context_adaptation_audit": adaptation,
        "selection_contrast": record["selection_contrast"],
        "pair_outcomes": record["pair_outcomes"],
        "final_cohorts": record["final_cohorts"],
        "cohort_accounting": record["cohort_accounting"],
        "treatment_audit": record["treatment_audit"],
        "hard_mechanism_gate": hard,
        "requested_backend": record["requested_backend"],
        "execution_backend": record["execution_backend"],
        "role_schedule_fingerprint": record["role_schedule_fingerprint"],
        "claim_boundary": (
            "SG-52B bounded development only. The hidden aperiodic schedule is the already-qualified SG-52A task owner. "
            "Intact/write-cut cohorts share inherited/static/stress/recurrent Action routes and ordinary learning cost; the cut only removes retained acquired deltas. "
            "This can qualify feedback-causal retained-learning mechanism/adaptation readiness, but not long-run endogenous value selection or the final evolved-value ThoughtEvent attribution integration."
        ),
    }


def _worker(job: tuple[int, str, dict[str, Any]]) -> dict[str, Any]:
    seed, root, raw = job
    return run_source(seed=int(seed), output_root=Path(root), p=Parameters(**raw))


def run_development(*, seeds: tuple[int, ...], output: Path, max_workers: int = 1) -> dict[str, Any]:
    if tuple(int(seed) for seed in seeds) != DEVELOPMENT_SEEDS:
        raise ValueError("SG-52B development seed panel changed")
    p = parameters()
    jobs = [(int(seed), str(output.parent / f"{output.stem}_runtime" / str(seed)), asdict(p)) for seed in seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers), len(jobs))) as pool:
            records = list(pool.map(_worker, jobs))
    records.sort(key=lambda row: int(row["seed"]))
    mechanism_pass = [bool(all(record["context_hard_gate"].values())) for record in records]
    adaptation = [record["context_adaptation_audit"]["intact_minus_cut_context_adaptation_contrast"] for record in records]
    adaptation_positive = [value is not None and float(value) > 0.0 for value in adaptation]
    payload = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": (
            "DEVELOPMENT-QUALIFIED-FOR-LONGRUN-PREREG"
            if all(mechanism_pass) and all(adaptation_positive)
            else "DEVELOPMENT-NOT-QUALIFIED-FOR-LONGRUN-PREREG"
        ),
        "formal_evidence": False,
        "seeds": [int(seed) for seed in seeds],
        "parameters": asdict(p),
        "authorization_gate": {
            "all_sources_context_and_shared_world_mechanism_healthy": bool(all(mechanism_pass)),
            "all_sources_intact_minus_write_cut_context_adaptation_positive": bool(all(adaptation_positive)),
            "selection_direction_is_not_a_development_gate": True,
        },
        "records": records,
        "claim_boundary": records[0]["claim_boundary"] if records else "",
    }
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args(argv)
    report = run_development(seeds=DEVELOPMENT_SEEDS, output=args.output.resolve(), max_workers=int(args.max_workers))
    print(json.dumps({"status": report["status"], "authorization_gate": report["authorization_gate"]}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
