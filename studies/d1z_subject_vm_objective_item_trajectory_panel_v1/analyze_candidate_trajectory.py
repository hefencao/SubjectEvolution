"""Observe neutral graph candidate target trajectories without a selector.

This observer deliberately sits below the narrower target-switch diagnostic.
It keeps every graph-emitted candidate with a non-zero stable target, joins the
proposer through the candidate's explicit ``policy_intent_id``/``intent_id``
to the same-tick ObjectiveEvent, and optionally joins the exact pre-mask
residual by row/action/target/ordinal.  It never reconstructs an identity from
a dense row, owner row, or a missing sidecar.

The output is descriptive only.  A target transition is not called a Goal,
failure recovery, comparison, or X/Y->A->B capability; lifecycle state and
missing residual context remain explicit follow-up fields.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


ANALYSIS_SCHEMA = "se-subject-vm-neutral-candidate-trajectory-observer-v2"
PANEL_SCHEMAS = frozenset(
    {
        "se-subject-vm-objective-item-trajectory-panel-v1",
        "se-subject-vm-world-intent-feedback-target-switch-panel-v1",
    }
)


def _event_index(record: dict[str, Any]) -> tuple[dict[int, dict[str, Any]], set[int]]:
    """Index exact intent/policy-intent provenance; ambiguous keys are removed."""

    index: dict[int, dict[str, Any]] = {}
    ambiguous: set[int] = set()
    for event in record.get("objective_events", ()):  # observer input only
        for raw_key in (event.get("intent_id"), event.get("policy_intent_id")):
            if raw_key is None:
                continue
            key = int(raw_key)
            previous = index.get(key)
            if previous is not None and previous is not event:
                ambiguous.add(key)
            else:
                index[key] = event
    for key in ambiguous:
        index.pop(key, None)
    return index, ambiguous


def _residual_index(
    record: dict[str, Any],
) -> tuple[
    dict[tuple[int, int, int, int], dict[str, Any]],
    set[tuple[int, int, int, int]],
]:
    """Index a unique exact residual sidecar; duplicate keys are not guessed."""

    index: dict[tuple[int, int, int, int], dict[str, Any]] = {}
    ambiguous: set[tuple[int, int, int, int]] = set()
    for residual in record.get("pre_mask_residuals", ()):
        key = (
            int(residual["row"]),
            int(residual["action_id"]),
            int(residual.get("target_entity_id", 0)),
            int(residual["cognition_ordinal"]),
        )
        if key in index:
            ambiguous.add(key)
        else:
            index[key] = residual
    for key in ambiguous:
        index.pop(key, None)
    return index, ambiguous


def _candidate_rows(record: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    rows: list[dict[str, Any]] = []
    accounting = {
        "targeted_candidates_seen": 0,
        "identity_joined": 0,
        "identity_unjoinable": 0,
        "ambiguous_proposer_keys": 0,
        "residual_joined": 0,
        "residual_unavailable": 0,
        "ambiguous_residual_keys": 0,
        "residual_sidecar_absent": 0,
        "residual_key_missing": 0,
        "residual_target_mismatch": 0,
        "residual_key_ambiguous": 0,
    }
    source_records = record.get("tick_records")
    if not isinstance(source_records, list):
        source_records = [record]
    for source in source_records:
        events, ambiguous_events = _event_index(source)
        residuals, ambiguous_residuals = _residual_index(source)
        accounting["ambiguous_proposer_keys"] += len(ambiguous_events)
        accounting["ambiguous_residual_keys"] += len(ambiguous_residuals)
        for candidate in source.get("candidate_emissions", ()):
            target_id = int(candidate.get("target_entity_id", 0))
            if target_id == 0:
                continue
            accounting["targeted_candidates_seen"] += 1
            raw_key = candidate.get("policy_intent_id")
            if raw_key is None:
                raw_key = candidate.get("intent_id")
            event = None if raw_key is None else events.get(int(raw_key))
            if event is None:
                accounting["identity_unjoinable"] += 1
                continue
            proposer_id = int(event.get("entity_id", 0))
            if proposer_id == 0:
                accounting["identity_unjoinable"] += 1
                continue
            accounting["identity_joined"] += 1
            residual_key = (
                int(candidate["row"]),
                int(candidate["action_id"]),
                target_id,
                int(candidate["cognition_ordinal"]),
            )
            residual = residuals.get(residual_key)
            if residual is None:
                accounting["residual_unavailable"] += 1
                if residual_key in ambiguous_residuals:
                    accounting["residual_key_ambiguous"] += 1
                elif not source.get("pre_mask_residuals"):
                    # The runtime/observer emitted a candidate but exported
                    # no residual rows for this source tick.  Keep this
                    # distinct from a malformed or mismatched residual key;
                    # lifecycle clearing can legitimately produce this seam.
                    accounting["residual_sidecar_absent"] += 1
                else:
                    same_row_action_ordinal = [
                        item
                        for item in source.get("pre_mask_residuals", ())
                        if (
                            int(item["row"]),
                            int(item["action_id"]),
                            int(item["cognition_ordinal"]),
                        )
                        == (
                            residual_key[0],
                            residual_key[1],
                            residual_key[3],
                        )
                    ]
                    if same_row_action_ordinal:
                        accounting["residual_target_mismatch"] += 1
                    else:
                        accounting["residual_key_missing"] += 1
            else:
                accounting["residual_joined"] += 1
            rows.append(
                {
                    "tick": int(source.get("tick", record.get("tick", 0))),
                    "row": int(candidate["row"]),
                    "proposer_entity_id": proposer_id,
                    "target_entity_id": target_id,
                    "cognition_ordinal": int(candidate["cognition_ordinal"]),
                    "action_id": int(candidate["action_id"]),
                    "ordinary_route": candidate.get("ordinary_route"),
                    "world_success": candidate.get("world_success"),
                    "target_present_after_step": candidate.get(
                        "target_entity_present_after_step"
                    ),
                    "residual": None
                    if residual is None
                    else float(residual["residual"]),
                    "feasible": None
                    if residual is None
                    else bool(residual["feasible"]),
                    "residual_joined": residual is not None,
                }
            )
    return rows, accounting


def _transitions(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return later different-target transitions, preserving their context."""

    grouped: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[int(row["proposer_entity_id"])].append(row)
    transitions: list[dict[str, Any]] = []
    for proposer_id, proposer_rows in grouped.items():
        ordered = sorted(
            proposer_rows,
            key=lambda value: (
                int(value["tick"]),
                int(value["cognition_ordinal"]),
                int(value["row"]),
            ),
        )
        # Collapse repeated emissions of the same target into one episode.
        # This keeps a long-lived target from inflating the descriptive count
        # and leaves the graph's actual target-change order intact.
        episodes: list[list[dict[str, Any]]] = []
        for item in ordered:
            if not episodes or int(item["target_entity_id"]) != int(
                episodes[-1][0]["target_entity_id"]
            ):
                episodes.append([item])
            else:
                episodes[-1].append(item)
        for earlier_episode, later_episode in zip(episodes, episodes[1:]):
            earlier = earlier_episode[-1]
            later = later_episode[0]
            if int(later["tick"]) <= int(earlier["tick"]):
                continue
            transitions.append(
                {
                    "proposer_entity_id": proposer_id,
                    "earlier": earlier,
                    "later": later,
                    "earlier_negative_residual": any(
                        item["residual"] is not None
                        and float(item["residual"]) < 0.0
                        for item in earlier_episode
                    ),
                    "earlier_ordinary_failure": any(
                        item.get("ordinary_route") is True
                        and item.get("world_success") is False
                        for item in earlier_episode
                    ),
                }
            )
    return transitions


def analyze_report(report: dict[str, Any]) -> dict[str, Any]:
    schema = report.get("schema")
    if schema not in PANEL_SCHEMAS:
        raise ValueError("candidate trajectory observer requires a registered panel schema")
    rows, accounting = _candidate_rows(report)
    transitions = _transitions(rows)
    proposers = {int(row["proposer_entity_id"]) for row in rows}
    target_sets: dict[int, set[int]] = defaultdict(set)
    for row in rows:
        target_sets[int(row["proposer_entity_id"])].add(int(row["target_entity_id"]))
    multi_target_proposers = sum(len(targets) > 1 for targets in target_sets.values())
    return {
        "schema": ANALYSIS_SCHEMA,
        "panel_schema": schema,
        "seed": int(report.get("seed", -1)),
        "recording_only": True,
        "identity_bound_targeted_candidate_count": len(rows),
        "identity_unjoinable_targeted_candidate_count": accounting[
            "identity_unjoinable"
        ],
        "proposer_count": len(proposers),
        "proposers_with_multiple_targets": int(multi_target_proposers),
        "target_transition_count": len(transitions),
        "negative_residual_to_different_target_count": int(
            sum(bool(item["earlier_negative_residual"]) for item in transitions)
        ),
        "ordinary_failure_to_different_target_count": int(
            sum(bool(item["earlier_ordinary_failure"]) for item in transitions)
        ),
        "residual_joined_targeted_candidate_count": accounting["residual_joined"],
        "residual_unavailable_targeted_candidate_count": accounting[
            "residual_unavailable"
        ],
        "ambiguous_proposer_key_count": accounting["ambiguous_proposer_keys"],
        "ambiguous_residual_key_count": accounting["ambiguous_residual_keys"],
        "residual_unavailable_reason_counts": {
            "sidecar_absent": accounting["residual_sidecar_absent"],
            "key_missing": accounting["residual_key_missing"],
            "target_mismatch": accounting["residual_target_mismatch"],
            "key_ambiguous": accounting["residual_key_ambiguous"],
        },
        "transitions": transitions,
        "target_lifecycle_follow_up_required": any(
            item["later"].get("target_present_after_step") is None
            or item["earlier"].get("target_present_after_step") is None
            for item in transitions
        ),
        "goal_or_value_inference_performed": False,
        "observer_target_selection_performed": False,
        "natural_capability_qualification": False,
        "claim_boundary": (
            "recording-only；只描述稳定 proposer 的 graph candidate target 轨迹，"
            "不把 target transition、negative residual 或 ordinary failure 解释为 Goal、"
            "comparison、solver、value 或自然 X/Y→A→B 资格。"
        ),
        "accounting": accounting,
    }


def analyze_paths(paths: Iterable[str | Path]) -> dict[str, Any]:
    per_seed = [
        analyze_report(json.loads(Path(path).read_text(encoding="utf-8")))
        for path in paths
    ]
    if not per_seed:
        raise ValueError("candidate trajectory observer requires at least one report")
    sums = (
        "identity_bound_targeted_candidate_count",
        "identity_unjoinable_targeted_candidate_count",
        "proposer_count",
        "proposers_with_multiple_targets",
        "target_transition_count",
        "negative_residual_to_different_target_count",
        "ordinary_failure_to_different_target_count",
        "residual_joined_targeted_candidate_count",
        "residual_unavailable_targeted_candidate_count",
        "ambiguous_proposer_key_count",
        "ambiguous_residual_key_count",
    )
    residual_reason_keys = (
        "residual_sidecar_absent",
        "residual_key_missing",
        "residual_target_mismatch",
        "residual_key_ambiguous",
    )
    return {
        "schema": ANALYSIS_SCHEMA,
        "panel_schemas": sorted({str(result["panel_schema"]) for result in per_seed}),
        "recording_only": True,
        "seed_count": len(per_seed),
        **{
            key: int(sum(int(result[key]) for result in per_seed))
            for key in sums
        },
        "residual_unavailable_reason_counts": {
            name.removeprefix("residual_"): int(
                sum(int(result["accounting"][name]) for result in per_seed)
            )
            for name in residual_reason_keys
        },
        "seeds_with_target_transition": sum(
            int(result["target_transition_count"] > 0) for result in per_seed
        ),
        "seeds_with_negative_residual_transition": sum(
            int(result["negative_residual_to_different_target_count"] > 0)
            for result in per_seed
        ),
        "seeds_with_ordinary_failure_transition": sum(
            int(result["ordinary_failure_to_different_target_count"] > 0)
            for result in per_seed
        ),
        "target_lifecycle_follow_up_required": any(
            bool(result["target_lifecycle_follow_up_required"])
            for result in per_seed
        ),
        "per_seed": per_seed,
        "goal_or_value_inference_performed": False,
        "observer_target_selection_performed": False,
        "natural_capability_qualification": False,
        "claim_boundary": (
            "recording-only；stable provenance join 与 transition 计数仅用于暴露架构边界，"
            "不构成 Goal、comparison、solver、value、planning 或自然 X/Y→A→B 能力资格。"
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("reports", nargs="+")
    parser.add_argument("--output")
    args = parser.parse_args()
    result = analyze_paths(args.reports)
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
