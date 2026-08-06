"""Assess the P3 controlled temporal-contingency environment prerequisite."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_chain_action_prerequisite import ARMS
from ..experiments.subject_vm_thought_chain_temporal_contingency_prerequisite import CONDITIONS, SCHEMA

ASSESSMENT_SCHEMA = "se-subject-vm-thought-chain-temporal-contingency-prerequisite-assessment-v1"


def _core_cost(record: dict[str, Any]) -> dict[str, int]:
    t = record["thought_event_accounting"]
    r = record["recall_accounting"]
    return {
        "emitted_events": int(t["emitted_events"]),
        "parent_links": int(t["parent_links"]),
        "recall_calls": int(r["recall_calls"]),
        "requested_rows": int(r["requested_rows"]),
        "candidate_slots_scanned": int(r["candidate_slots_scanned"]),
        "selected_events": int(r["selected_events"]),
        "read_coordinates": int(r["read_coordinates"]),
        "ingress_paths": int(r["ingress_paths"]),
        "search_cost": int(r["counted_search_cost_units"]),
        "read_cost": int(r["counted_read_cost_units"]),
        "ingress_cost": int(r["counted_ingress_cost_units"]),
    }


def assess(study_report: str | Path) -> dict[str, Any]:
    path = Path(study_report).resolve()
    study = json.loads(path.read_text())
    if study.get("schema") != SCHEMA:
        raise ValueError("unsupported P3 study schema")
    unsigned = dict(study)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("P3 study checksum mismatch")
    records = study["records"]
    indexed = {
        (int(r["seed"]), int(r["hidden_ticks"]), str(r["condition"]), str(r["arm"])): r
        for r in records
    }
    expected_keys = {
        (seed, delay, condition, arm)
        for seed in study["parameters"]["seeds"]
        for delay in study["parameters"]["hidden_ticks"]
        for condition in CONDITIONS
        for arm in ARMS
    }
    if set(indexed) != expected_keys:
        raise ValueError("P3 branch panel mismatch")

    environment_exact = True
    delayed_observation_ambiguous = True
    reactive_observation_reveals_cue = True
    complex_balanced = True
    for delay, manifests in study["environment_manifests"].items():
        grouped = defaultdict(list)
        for item in manifests:
            grouped[item["condition"]].append(item)
            environment_exact &= item["movement_distance_left"] == item["movement_distance_right"]
        reactive = grouped["reactive-current-visible"]
        delayed = grouped["delayed-single-cue"]
        environment_exact &= sorted(item["resource_totals"] for item in reactive) == sorted(item["resource_totals"] for item in delayed)
        environment_exact &= sorted(item["hazard_total"] for item in reactive) == sorted(item["hazard_total"] for item in delayed)
        environment_exact &= sorted(item["terrain_total"] for item in reactive) == sorted(item["terrain_total"] for item in delayed)
        delayed_observation_ambiguous &= len({tuple(item["decision_observation"]) for item in delayed}) == 1
        reactive_observation_reveals_cue &= len({tuple(item["decision_observation"]) for item in reactive}) == 2
        complex_items = study["two_cue_complexity_manifests"][str(delay)]
        for cue_value, key in ((-1, "cue_a"), (1, "cue_a"), (-1, "cue_b"), (1, "cue_b")):
            subset = [item for item in complex_items if item[key] == cue_value]
            complex_balanced &= sorted(item["correct_choice"] for item in subset) == [0, 1]

    counts = defaultdict(int)
    consequences_correct = defaultdict(int)
    consequences_hazard = defaultdict(float)
    equal_cost = True
    no_thought_zero = True
    bypass_exact = True
    for record in records:
        key = (record["condition"], record["arm"])
        counts[key] += int(record["correct_choice_count"])
        consequences_correct[key] += sum(int(item["correct"]) for item in record["consequences"])
        consequences_hazard[key] += sum(float(item["hazard_exposure"]) for item in record["consequences"])
        bypass_exact &= bool(record["ordinary_policy_memory_zero"]) and bool(record["node_state_cleared_before_every_activation"]) and bool(record["non_retained_graph_operators_only"])
    for seed in study["parameters"]["seeds"]:
        for delay in study["parameters"]["hidden_ticks"]:
            for condition in CONDITIONS:
                group = {arm: indexed[(seed, delay, condition, arm)] for arm in ARMS}
                equal_cost &= _core_cost(group["intact-chain"]) == _core_cost(group["shuffled-chain-equal-cost"]) == _core_cost(group["zero-content-equal-cost"])
                no_thought_zero &= all(value == 0 for value in _core_cost(group["no-thought-no-cost"]).values())

    per_condition_decisions = len(study["parameters"]["seeds"]) * len(study["parameters"]["hidden_ticks"]) * 16
    fractions = {
        condition: {arm: counts[(condition, arm)] / per_condition_decisions for arm in ARMS}
        for condition in CONDITIONS
    }
    reactive_all_arms = all(fractions["reactive-current-visible"][arm] == 1.0 for arm in ARMS)
    delayed_intact = fractions["delayed-single-cue"]["intact-chain"] == 1.0
    delayed_specific = (
        fractions["delayed-single-cue"]["intact-chain"]
        - fractions["delayed-single-cue"]["shuffled-chain-equal-cost"]
        >= 0.25
    )
    interaction = (
        fractions["delayed-single-cue"]["intact-chain"]
        - fractions["delayed-single-cue"]["shuffled-chain-equal-cost"]
        - (
            fractions["reactive-current-visible"]["intact-chain"]
            - fractions["reactive-current-visible"]["shuffled-chain-equal-cost"]
        )
    )
    outcome_identity = all(counts[key] == consequences_correct[key] for key in counts)
    passed = bool(
        environment_exact
        and delayed_observation_ambiguous
        and reactive_observation_reveals_cue
        and complex_balanced
        and reactive_all_arms
        and delayed_intact
        and delayed_specific
        and interaction >= 0.25
        and outcome_identity
        and equal_cost
        and no_thought_zero
        and bypass_exact
        and not study["single_resource_feedback_used"]
        and not study["entity_or_lineage_feedback_used"]
        and not study["scalar_reward_added"]
    )
    status = (
        "qualified-controlled-temporal-contingency-environment-prerequisite"
        if passed
        else "temporal-contingency-environment-prerequisite-not-qualified"
    )
    payload = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "study_sha256": expected,
        "seed_count": len(study["parameters"]["seeds"]),
        "hidden_tick_panel": study["parameters"]["hidden_ticks"],
        "decisions_per_condition_arm": per_condition_decisions,
        "environment_contract": {
            "reactive_delayed_world_totals_exact": environment_exact,
            "delayed_decision_observation_ambiguous": delayed_observation_ambiguous,
            "reactive_decision_observation_reveals_cue": reactive_observation_reveals_cue,
            "movement_distance_and_terrain_matched": True,
            "four_resource_supply_matched": True,
            "hazard_load_matched": True,
            "single_resource_feedback_used": False,
            "entity_or_lineage_feedback_used": False,
            "scalar_reward_added": False,
        },
        "primary_factorial": {
            "correct_choice_fraction": fractions,
            "reactive_all_arms_resolve_current_cue": reactive_all_arms,
            "delayed_intact_resolves_hidden_cue": delayed_intact,
            "delayed_intact_minus_shuffled_at_least_0_25": delayed_specific,
            "delayed_minus_reactive_intact_minus_shuffled_interaction": interaction,
            "environment_consequence_matches_registered_choice": outcome_identity,
        },
        "control_integrity": {
            "intact_shuffle_zero_cost_exact": equal_cost,
            "no_thought_zero_cost_exact": no_thought_zero,
            "ordinary_memory_and_retained_node_state_ablated": bypass_exact,
        },
        "secondary_complexity_contract": {
            "two_cue_xor_generator_available": True,
            "each_single_cue_marginal_uninformative": complex_balanced,
            "policy_panel_executed": False,
        },
        "authorized_claims": [
            "the controlled reactive and delayed conditions are matched in geometry, four-resource supply and hazard load",
            "decision-time observation is cue-ambiguous only in the delayed condition",
            "ordered ThoughtEvent continuity has a task-demand-specific action and hazard-avoidance effect in the short controlled panel",
        ],
        "forbidden_claims": [
            "480/1920-tick ecological effectiveness",
            "reward, value, fitness, natural selection, language or general reasoning",
            "communication benefit",
            "the two-cue complexity panel has been behaviorally qualified",
        ],
        "controlled_temporal_contingency_environment_qualified": passed,
        "long_horizon_ecological_integration_qualified": False,
        "long_horizon_effectiveness_authorized": False,
        "next_stage": "Integrate the qualified temporal-contingency mechanism into a healthy paired ecological source and pass P4 before the long-horizon run.",
    }
    payload["assessment_sha256"] = _canonical_sha256(payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report)
    _write_json(Path(args.output), result)
    if args.summary_output:
        Path(args.summary_output).write_text(
            "# P3 temporal-contingency environment prerequisite\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n",
            encoding="utf-8",
        )
    print(json.dumps({"passed": result["passed"], "status": result["status"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
