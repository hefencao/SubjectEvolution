"""Assess P2 multi-step delayed ThoughtEvent-chain action mediation."""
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
from ..experiments.subject_vm_thought_chain_delayed_action_prerequisite import SCHEMA

ASSESSMENT_SCHEMA = "se-subject-vm-thought-chain-delayed-action-prerequisite-assessment-v1"


def _accounting_core(record: dict[str, Any]) -> dict[str, int]:
    thought = record["thought_event_accounting"]
    recall = record["recall_accounting"]
    return {
        "emitted_events": int(thought["emitted_events"]),
        "parent_links": int(thought["parent_links"]),
        "recall_calls": int(recall["recall_calls"]),
        "requested_rows": int(recall["requested_rows"]),
        "candidate_slots_scanned": int(recall["candidate_slots_scanned"]),
        "selected_events": int(recall["selected_events"]),
        "read_coordinates": int(recall["read_coordinates"]),
        "ingress_paths": int(recall["ingress_paths"]),
        "search_cost": int(recall["counted_search_cost_units"]),
        "read_cost": int(recall["counted_read_cost_units"]),
        "ingress_cost": int(recall["counted_ingress_cost_units"]),
    }


def assess(study_report: str | Path) -> dict[str, Any]:
    path = Path(study_report).resolve()
    study = json.loads(path.read_text())
    if study.get("schema") != SCHEMA:
        raise ValueError("unsupported P2 study schema")
    unsigned = dict(study)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("P2 study checksum mismatch")
    records = study["records"]
    indexed = {(int(r["seed"]), int(r["hidden_ticks"]), str(r["arm"])): r for r in records}
    expected_keys = {
        (seed, delay, arm)
        for seed in study["parameters"]["seeds"]
        for delay in study["parameters"]["hidden_ticks"]
        for arm in ARMS
    }
    if set(indexed) != expected_keys:
        raise ValueError("P2 branch panel mismatch")

    by_delay: dict[int, dict[str, Any]] = {}
    total_consistent = defaultdict(int)
    intact_shuffle_zero_cost_exact = True
    neutral_controls_exact = True
    intact_latest_parent_exact = True
    intact_full_lineage_exact = True
    shuffled_full_lineage_exact = True
    zero_full_lineage_exact = True
    cut_break_exact = True
    no_thought_zero_exact = True
    bypass_ablations_exact = True

    for delay in study["parameters"]["hidden_ticks"]:
        delay = int(delay)
        delay_records = [r for r in records if int(r["hidden_ticks"]) == delay]
        arm_records = {arm: [r for r in delay_records if r["arm"] == arm] for arm in ARMS}
        for arm, values in arm_records.items():
            total_consistent[arm] += sum(int(v["cue_consistent_action_count"]) for v in values)
        for seed in study["parameters"]["seeds"]:
            group = {arm: indexed[(int(seed), delay, arm)] for arm in ARMS}
            cores = {arm: _accounting_core(value) for arm, value in group.items()}
            intact_shuffle_zero_cost_exact &= (
                cores["intact-chain"] == cores["shuffled-chain-equal-cost"] == cores["zero-content-equal-cost"]
            )
            neutral_controls_exact &= (
                group["cut-chain"]["policy_logits"]
                == group["zero-content-equal-cost"]["policy_logits"]
                == group["no-thought-no-cost"]["policy_logits"]
            )
            no_thought_zero_exact &= all(value == 0 for value in cores["no-thought-no-cost"].values())
            bypass_ablations_exact &= all(
                bool(group[arm]["current_input_zero_every_activation"])
                and bool(group[arm]["policy_memory_zero"])
                and bool(group[arm]["node_state_cleared_before_every_activation"])
                and bool(group[arm]["non_retained_operators_only"])
                for arm in ARMS
            )
            for arm, target in (
                ("intact-chain", "intact"),
                ("shuffled-chain-equal-cost", "shuffle"),
                ("zero-content-equal-cost", "zero"),
            ):
                value = group[arm]
                generations = value["generation_records"]
                full = True
                previous_ids = value["root_event_ids"]
                for generation in generations:
                    full &= generation["parent_count"] == [1] * len(previous_ids)
                    full &= generation["parent_event_ids"] == previous_ids
                    previous_ids = generation["event_ids"]
                full &= value["final_latest_events"]["parent_count"] == [1] * len(previous_ids)
                full &= value["final_latest_events"]["parent_event_ids"] == previous_ids
                full &= value["final_recalled_event_ids"] == generations[-1]["event_ids"]
                if target == "intact": intact_full_lineage_exact &= full
                elif target == "shuffle": shuffled_full_lineage_exact &= full
                else: zero_full_lineage_exact &= full
            intact_latest_parent_exact &= group["intact-chain"]["final_recalled_event_ids"] == group["intact-chain"]["generation_records"][-1]["event_ids"]
            cut = group["cut-chain"]
            cut_generation = cut["generation_records"][int(cut["cut_tick"]) - 1]
            cut_break_exact &= cut_generation["parent_count"] == [0] * len(cut_generation["parent_count"])

        n = len(arm_records["intact-chain"]) * 16
        by_delay[delay] = {
            "decision_count_per_arm": n,
            "cue_consistent_action_count": {
                arm: sum(int(v["cue_consistent_action_count"]) for v in arm_records[arm])
                for arm in ARMS
            },
            "cue_consistent_fraction": {
                arm: sum(int(v["cue_consistent_action_count"]) for v in arm_records[arm]) / n
                for arm in ARMS
            },
        }

    total_decisions = len(study["parameters"]["seeds"]) * len(study["parameters"]["hidden_ticks"]) * 16
    intact_fraction = total_consistent["intact-chain"] / total_decisions
    shuffled_fraction = total_consistent["shuffled-chain-equal-cost"] / total_decisions
    zero_fraction = total_consistent["zero-content-equal-cost"] / total_decisions
    action_mediation = (
        intact_fraction == 1.0
        and intact_fraction - shuffled_fraction >= 0.25
        and intact_fraction - zero_fraction >= 0.25
    )
    passed = bool(
        action_mediation
        and intact_shuffle_zero_cost_exact
        and neutral_controls_exact
        and intact_latest_parent_exact
        and intact_full_lineage_exact
        and shuffled_full_lineage_exact
        and zero_full_lineage_exact
        and cut_break_exact
        and no_thought_zero_exact
        and bypass_ablations_exact
    )
    status = (
        "qualified-multi-step-delayed-thought-chain-to-policy-action-prerequisite"
        if passed
        else "thought-chain-multi-step-delayed-action-prerequisite-not-qualified"
    )
    payload = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "study_sha256": expected,
        "seed_count": len(study["parameters"]["seeds"]),
        "hidden_tick_panel": study["parameters"]["hidden_ticks"],
        "subject_decisions_per_arm": total_decisions,
        "by_delay": by_delay,
        "action_mediation": {
            "intact_cue_consistent_actions": total_consistent["intact-chain"],
            "shuffled_cue_consistent_actions": total_consistent["shuffled-chain-equal-cost"],
            "zero_cue_consistent_actions": total_consistent["zero-content-equal-cost"],
            "intact_fraction": intact_fraction,
            "shuffled_fraction": shuffled_fraction,
            "zero_fraction": zero_fraction,
            "multi_step_delayed_action_qualified": action_mediation,
        },
        "continuity_contract": {
            "intact_latest_parent_exact": intact_latest_parent_exact,
            "intact_full_lineage_exact": intact_full_lineage_exact,
            "shuffled_full_lineage_exact": shuffled_full_lineage_exact,
            "zero_full_lineage_exact": zero_full_lineage_exact,
            "cut_break_exact": cut_break_exact,
        },
        "control_integrity": {
            "intact_shuffle_zero_cost_exact": intact_shuffle_zero_cost_exact,
            "cut_zero_no_thought_policy_distribution_exact": neutral_controls_exact,
            "no_thought_zero_cost_exact": no_thought_zero_exact,
            "ordinary_memory_and_node_state_bypass_ablated": bypass_ablations_exact,
        },
        "authorized_claims": [
            "ordered latest-parent ThoughtEvent content can survive 4, 6 and 8 hidden zero-input ticks and mediate the final real categorical policy",
            "cross-subject shuffled and zero-content controls preserve recall accounting while removing own ordered content",
            "the effect does not require ordinary policy memory or retained graph node state in this controlled prerequisite",
        ],
        "forbidden_claims": [
            "long-horizon ecological thought-chain effectiveness",
            "reward, value, fitness, language, semantics or general reasoning",
            "temporal-contingency environment qualification",
            "communication benefit",
        ],
        "temporal_contingency_environment_qualified": False,
        "long_horizon_effectiveness_authorized": False,
        "next_stage": "Build and qualify P3 temporal-contingency environment before any 480/1920-tick effectiveness run.",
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
            "# P2 multi-step delayed thought-chain action prerequisite\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n",
            encoding="utf-8",
        )
    print(json.dumps({"passed": result["passed"], "status": result["status"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
