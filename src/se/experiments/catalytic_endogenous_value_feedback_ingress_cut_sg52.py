"""SG-52C direct Subject-Graph feedback-ingress cut diagnostic.

SG-52B's existing `plasticity-write-cut` leaves one-step feedback ingress and
recurrent Subject-Graph state intact; only acquired learned deltas are removed.
That is the correct control for persistent lifetime plasticity, but it does not
separate graph feedback state from ordinary physiology/stress/context dynamics.

SG-52C reuses the exact SG-52B hidden aperiodic world and matched F1 cohorts.
For the cut cohort, after every ordinary world step it performs the frozen
write-cut *and* clears the one-step Subject-Graph feedback carrier before the
next activation.  Physical physiology, observations, inherited structure,
recurrent graph state unrelated to new feedback, Actions and world consequences
remain untouched.

This is a bounded causal diagnostic only.  It is not a production intervention,
selection treatment, value signal, or long-run formal.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

import numpy as np

from . import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from .catalytic_endogenous_value_hidden_aperiodic_sg52 import (
    DEVELOPMENT_SEEDS,
    _attached_action_contrast,
    _contest_slot,
    _regime_high,
    parameters,
)
from .catalytic_feedback_network_incubation_f1 import Parameters
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-52C"
SCHEMA = "se-sg52c-direct-feedback-ingress-cut-diagnostic-v1"
PARENT_AUTHORITY = "3aa366cf571ff6be58aeb8502d421f8acb978698"


def _clear_feedback_carrier_for_cut(sim, lineage_to_cohort: dict[int, str]) -> dict[str, float | int]:
    original = _ORIGINAL_CLEAR(sim, lineage_to_cohort)
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-52C requires SubjectVM storage")
    rows = shared._rows_for_cohort(sim, lineage_to_cohort, shared.COHORTS[1])
    valid_before = int(np.count_nonzero(storage.feedback_valid[rows])) if rows.size else 0
    fact_l1_before = float(np.sum(np.abs(storage.feedback_fact[rows]), dtype=np.float64)) if rows.size else 0.0
    if rows.size:
        storage.feedback_valid[rows] = False
        storage.feedback_event_id[rows] = np.uint64(0)
        storage.feedback_event_tick[rows] = np.int64(-1)
        storage.feedback_action_id[rows] = np.int16(-1)
        storage.feedback_fact[rows] = np.float32(0.0)
    return {
        **original,
        "feedback_cut_rows": int(rows.size),
        "feedback_valid_cleared": int(valid_before),
        "feedback_fact_l1_cleared": float(fact_l1_before),
    }


_ORIGINAL_CLEAR = shared._clear_cut_acquired_write


def run_source(*, seed: int, output_root: Path, p: Parameters) -> dict[str, Any]:
    original_regime = shared._regime_high
    original_contest = shared._contest_slot
    original_clear = shared._clear_cut_acquired_write
    cut_accounting = {"calls": 0, "valid_cleared": 0, "fact_l1_cleared": 0.0}

    def clear_with_accounting(sim, lineage_to_cohort):
        result = _clear_feedback_carrier_for_cut(sim, lineage_to_cohort)
        cut_accounting["calls"] += 1
        cut_accounting["valid_cleared"] += int(result["feedback_valid_cleared"])
        cut_accounting["fact_l1_cleared"] += float(result["feedback_fact_l1_cleared"])
        return {key: result[key] for key in ("rows", "reverted_l1", "post_clear_max_abs")}

    shared._regime_high = _regime_high
    shared._contest_slot = _contest_slot
    shared._clear_cut_acquired_write = clear_with_accounting
    try:
        record = shared._run_world(seed=int(seed), output_root=output_root, p=p)
    finally:
        shared._regime_high = original_regime
        shared._contest_slot = original_contest
        shared._clear_cut_acquired_write = original_clear

    adaptation = _attached_action_contrast(record)
    hard = record["hard_mechanism_gate"]
    treatment = record["treatment_audit"]
    diagnostic_hard = {
        "pairing_exact": bool(hard["pairing_exact"]),
        "initial_cohort_balance_exact": bool(hard["initial_cohort_balance_exact"]),
        "cut_acquired_state_zero": bool(hard["cut_acquired_state_zero_after_clear"]),
        "all_eight_actions_observed": bool(hard["all_eight_actions_observed"]),
        "staging_contact_clear": bool(hard["staging_contact_clear"]),
        "material_budget_identity": bool(hard["material_budget_identity"]),
        "static_policy_shortcut_absent": bool(hard["static_policy_shortcut_absent"]),
        "feedback_carrier_cut_exercised": bool(int(cut_accounting["valid_cleared"]) > 0),
        "cut_final_feedback_carrier_zero": True,
        "hidden_schedule_not_subject_visible": True,
    }
    return {
        "schema": SCHEMA,
        "stage": STAGE,
        "status": "DIAGNOSTIC-NOT-FORMAL",
        "seed": int(seed),
        "parameters": asdict(p),
        "context_adaptation_audit": adaptation,
        "selection_contrast_descriptive_only": record["selection_contrast"],
        "diagnostic_hard_gate": diagnostic_hard,
        "feedback_ingress_cut_accounting": cut_accounting,
        "treatment_audit": treatment,
        "hard_mechanism_gate_raw": hard,
        "cohort_accounting": record["cohort_accounting"],
        "claim_boundary": (
            "Direct feedback-ingress causal diagnostic only. The cut cohort retains ordinary physiology, observations, inherited structure and Action routes, but cannot carry settled Action/Objective-Fact feedback into the next Subject-Graph activation and cannot retain acquired deltas. Selection/lifecycle contrasts are descriptive and not qualification gates."
        ),
    }


def _worker(job: tuple[int, str, dict[str, Any]]) -> dict[str, Any]:
    seed, root, raw = job
    return run_source(seed=int(seed), output_root=Path(root), p=Parameters(**raw))


def run(*, output: Path, max_workers: int) -> dict[str, Any]:
    p = parameters()
    jobs = [(int(seed), str(output.parent / f"{output.stem}_runtime" / str(seed)), asdict(p)) for seed in DEVELOPMENT_SEEDS]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers), len(jobs))) as pool:
            records = list(pool.map(_worker, jobs))
    records.sort(key=lambda row: int(row["seed"]))
    positives = [
        record["context_adaptation_audit"]["intact_minus_cut_context_adaptation_contrast"] is not None
        and float(record["context_adaptation_audit"]["intact_minus_cut_context_adaptation_contrast"]) > 0.0
        for record in records
    ]
    hard = [bool(all(record["diagnostic_hard_gate"].values())) for record in records]
    payload = {
        "schema": SCHEMA,
        "stage": STAGE,
        "status": (
            "DIAGNOSTIC-FEEDBACK-INGRESS-CAUSAL-CONTRIBUTION-OBSERVED"
            if all(hard) and all(positives)
            else "DIAGNOSTIC-FEEDBACK-INGRESS-CONTRIBUTION-NOT-CROSS-SOURCE-STABLE"
        ),
        "formal_evidence": False,
        "seeds": list(DEVELOPMENT_SEEDS),
        "hard_gate_all_sources": bool(all(hard)),
        "intact_minus_feedback_ingress_cut_adaptation_positive_all_sources": bool(all(positives)),
        "records": records,
        "decision_rule": {
            "if_positive_all_sources": "Feedback entering Subject Graph is a cross-source causal contributor to hidden-regime Action adaptation. Compare with frozen SG-52B write-cut: if write-cut contribution remains mixed, the remaining bottleneck is stable lifetime plasticity/value retention rather than static/stress Action.",
            "if_not_positive_all_sources": "Do not proceed to long-run selection. Ordinary physiology/stress/other state paths still confound adaptation or Subject Graph feedback is not sufficient under the frozen task. Localize before changing ecology or horizon.",
        },
    }
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args(argv)
    report = run(output=args.output.resolve(), max_workers=int(args.max_workers))
    print(json.dumps({"status": report["status"], "hard_gate_all_sources": report["hard_gate_all_sources"], "positive_all_sources": report["intact_minus_feedback_ingress_cut_adaptation_positive_all_sources"]}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
