"""Assess C4b causal communication factorial."""
from __future__ import annotations

import argparse
from pathlib import Path
import json
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_communication_causal_c4 import CONDITIONS
from ..experiments.subject_vm_communication_causal_c4b import ARMS, SCHEMA, SEEDS
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-communication-causal-c4b-assessment-v1"


def assess(study_report: str | Path) -> dict[str, Any]:
    path = Path(study_report).resolve()
    study = json.loads(path.read_text())
    if study.get("schema") != SCHEMA:
        raise ValueError("unsupported C4b study schema")
    unsigned = dict(study)
    recorded = unsigned.pop("study_sha256")
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("C4b study checksum mismatch")
    p = study["parameters"]
    pairs = int(p["pairs"])
    threshold = float(p["receiver_threshold"])
    by = {(int(r["seed"]), r["condition"], r["arm"]): r for r in study["records"]}
    expected = {(s, c, a) for s in SEEDS for c in CONDITIONS for a in ARMS}
    if set(by) != expected:
        raise ValueError("C4b record panel mismatch")

    fractions: dict[str, dict[str, float]] = {}
    for condition in CONDITIONS:
        fractions[condition] = {}
        for arm in ARMS:
            correct = sum(by[(s, condition, arm)]["correct_count"] for s in SEEDS)
            fractions[condition][arm] = correct / (len(SEEDS) * pairs)

    reactive_all = all(fractions["receiver-current-visible"][arm] >= 0.99 for arm in ARMS)
    asymmetric_intact = fractions["sender-only-asymmetric"]["intact-communication"] >= 0.99
    control_arm = "balanced-opposite-content-equal-cost"
    gap = fractions["sender-only-asymmetric"]["intact-communication"] - fractions["sender-only-asymmetric"][control_arm]
    interaction = gap - (
        fractions["receiver-current-visible"]["intact-communication"]
        - fractions["receiver-current-visible"][control_arm]
    )
    control_caps = {
        arm: fractions["sender-only-asymmetric"][arm]
        for arm in ARMS
        if arm != "intact-communication"
    }
    controls_below = all(value <= 0.75 for value in control_caps.values())

    cost_exact = True
    path_exact = True
    cuts_exact = True
    manipulation_exact = True
    per_seed = []
    for seed in SEEDS:
        content = by[(seed, "sender-only-asymmetric", "intact-communication")]
        opposite = by[(seed, "sender-only-asymmetric", control_arm)]
        zero = by[(seed, "sender-only-asymmetric", "zero-content-equal-cost")]
        transport = by[(seed, "sender-only-asymmetric", "transport-cut-equal-sender-cost")]
        receiver = by[(seed, "sender-only-asymmetric", "receiver-cut-equal-sender-transport")]
        no_direct = by[(seed, "sender-only-asymmetric", "no-direct-communication-no-projection-cost")]
        communication_controls = (content, opposite, zero, transport, receiver)
        projection_costs = [int(x["projection_cost_units"]) for x in communication_controls]
        projection_energies = [float(x["projection_energy"]) for x in communication_controls]
        seed_cost = bool(
            len(set(projection_costs)) == 1
            and projection_costs[0] == pairs * int(p["active_path_cost_units"])
            and np.allclose(projection_energies, projection_energies[0])
            and no_direct["projection_cost_units"] == 0
            and no_direct["projection_energy"] == 0.0
        )
        seed_path = bool(
            content["direct_message_count"] == pairs
            and content["pending_count_before_transport_cut"] == pairs
            and content["receiver_event_count"] == pairs
            and len(content["receiver_event_carriers"]) == pairs
        )
        seed_cuts = bool(
            transport["pending_count_before_transport_cut"] == pairs
            and transport["receiver_event_count"] == 0
            and receiver["receiver_event_count"] == pairs
            and np.allclose(receiver["decision_signals"], 0.0)
            and no_direct["direct_message_count"] == 0
            and no_direct["receiver_event_count"] == 0
        )
        own = np.asarray(opposite["own_cues"], dtype=np.float64)
        roots = np.asarray(opposite["root_content_values"], dtype=np.float64)
        donors = np.asarray(opposite["control_donor_pair_indices"], dtype=np.int64)
        seed_manipulation = bool(
            opposite["balanced_opposite_content_control"]
            and sorted(own.tolist()) == sorted(roots.tolist())
            and np.array_equal(np.sort(donors), np.arange(pairs))
            and np.allclose(roots, own[donors])
            and np.all((roots > threshold) != (own > threshold))
            and all(mode == "identity" for mode in opposite["recall_content_modes"])
        )
        cost_exact &= seed_cost
        path_exact &= seed_path
        cuts_exact &= seed_cuts
        manipulation_exact &= seed_manipulation
        per_seed.append({
            "seed": seed,
            "cost_exact": seed_cost,
            "intact_transport_exact": seed_path,
            "cuts_exact": seed_cuts,
            "balanced_opposite_manipulation_exact": seed_manipulation,
        })

    contract = bool(
        not study["predecessor_c4_v1_used_for_pass_fail"]
        and study["balanced_opposite_control_preserves_global_content_multiset"]
        and study["fixed_protocol_is_scientific_instrument_not_evolved_language"]
        and study["carrier_coordinates_semantically_unowned"]
        and not study["communication_ecological_outcome_run"]
        and not study["structured_ingress_enabled"]
        and not study["language_claim_authorized"]
        and not study["outcome_driven_threshold_or_carrier_tuning_used"]
        and not study["runtime_recall_control_mode_added"]
    )
    passed = bool(
        reactive_all
        and asymmetric_intact
        and gap >= 0.25
        and interaction >= 0.25
        and controls_below
        and cost_exact
        and path_exact
        and cuts_exact
        and manipulation_exact
        and contract
    )
    result = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": (
            "qualified-c4b-causal-thought-to-signal-to-receiver-action-communication"
            if passed
            else "c4b-causal-communication-factorial-not-qualified"
        ),
        "study_sha256": recorded,
        "seed_count": len(SEEDS),
        "pairs_per_seed": pairs,
        "correct_choice_fraction": fractions,
        "factorial": {
            "reactive_all_arms_at_least_0_99": reactive_all,
            "asymmetric_intact_at_least_0_99": asymmetric_intact,
            "asymmetric_intact_minus_balanced_opposite": gap,
            "asymmetric_minus_reactive_intact_minus_balanced_opposite_interaction": interaction,
            "all_asymmetric_controls_at_most_0_75": controls_below,
        },
        "causal_controls": {
            "balanced_opposite_content_multiset_and_inversion_exact": manipulation_exact,
            "sender_projection_cost_equal_across_equal_cost_controls": cost_exact,
            "intact_physical_transport_exact": path_exact,
            "transport_receiver_and_no_direct_cuts_exact": cuts_exact,
        },
        "per_seed": per_seed,
        "authorized_claims": ([
            "under a fixed scientific-instrument protocol, sender-only ThoughtEvent content causally changes receiver real policy action through C3 projection, physical direct SignalEvent transport, C1 receiver ingress and the existing receiver Subject Graph/policy path",
            "the causal effect is content-specific because a balanced opposite-content intervention preserves the complete binary content multiset and sender-side cost while breaking every sender's own-cue mapping",
            "the effect is task-demand specific because receiver-current-visible decisions remain correct while communication is causally silenced at decision",
        ] if passed else []),
        "forbidden_claims": [
            "the fixed carrier amplitude protocol is an evolved language",
            "communication has ecological or fitness benefit",
            "natural selection favors communication",
            "structured sensory ingress or ST-0 is implemented",
            "object reference, syntax or compositional language is qualified",
            "the study-only opposite-content intervention is a natural communication process",
        ],
        "controlled_communication_mechanism_qualified": passed,
        "ecological_communication_factorial_authorized": passed,
        "language_claim_authorized": False,
        "next_stage": (
            "C5 preregister an ecological communication off/on factorial using asymmetric observability; keep the fixed C4b protocol only as a causal instrument and run larger/longer panels locally if required."
            if passed
            else
            "Do not run ecological communication experiments; freeze the failed C4b boundary without threshold, carrier, cost or support tuning."
        ),
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    return result


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--study-report", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--summary-output")
    a = p.parse_args()
    r = assess(a.study_report)
    _write_json(Path(a.output), r)
    if a.summary_output:
        Path(a.summary_output).write_text(
            "# COMM-C4b causal communication factorial\n\n"
            f"- status: `{r['status']}`\n"
            f"- passed: `{str(r['passed']).lower()}`\n"
            f"- asymmetric intact-opposite gap: `{r['factorial']['asymmetric_intact_minus_balanced_opposite']}`\n",
            encoding="utf-8",
        )
    print(json.dumps({
        "passed": r["passed"],
        "status": r["status"],
        "assessment_sha256": r["assessment_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
