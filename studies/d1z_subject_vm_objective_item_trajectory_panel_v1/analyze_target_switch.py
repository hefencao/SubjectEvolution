"""Observer-only target-switch analysis for the frozen ObjectiveItem panel.

This module consumes already-written recording-only reports.  It never opens a
simulation, changes a SubjectVM, or chooses a target.  A switch is counted only
when the proposer identity can be joined exactly through the report's
``intent_id``/ObjectiveEvent provenance, an earlier ordinary targeted
candidate failed, and a later candidate from the same stable proposer uses a
different non-zero target.  World success of the later candidate is reported
as a stronger descriptive signal, not as a qualification gate.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Iterable


PANEL_SCHEMA = "se-subject-vm-objective-item-trajectory-panel-v1"
FEEDBACK_PANEL_SCHEMA = "se-subject-vm-world-intent-feedback-target-switch-panel-v1"
PANEL_SCHEMAS = frozenset((PANEL_SCHEMA, FEEDBACK_PANEL_SCHEMA))
ANALYSIS_SCHEMA = "se-subject-vm-neutral-target-switch-observer-v1"


def _event_source_map(record: dict[str, Any]) -> dict[int, int | None]:
    """Return unique intent-id -> stable proposer entity joins.

    Duplicate intent ids are deliberately removed.  A missing or ambiguous
    join is not repaired from a dense world row, because a row can be reused
    after birth/death compaction.
    """

    by_intent: dict[int, int | None] = {}
    for raw_event in record.get("objective_events", ()):
        if not isinstance(raw_event, dict):
            continue
        raw_intent = raw_event.get("intent_id")
        raw_entity = raw_event.get("entity_id")
        if raw_intent is None or raw_entity is None:
            continue
        intent_id = int(raw_intent)
        entity_id = int(raw_entity)
        if intent_id <= 0 or entity_id <= 0:
            continue
        if intent_id in by_intent:
            # Even a duplicate carrying the same entity is ambiguous at the
            # report seam; do not silently treat multiplicity as a unique join.
            by_intent[intent_id] = None
        else:
            by_intent[intent_id] = entity_id
    return by_intent


def _candidate_rows(report: dict[str, Any]) -> tuple[list[dict[str, Any]], int]:
    """Flatten targeted ordinary candidates and count unjoinable rows."""

    rows: list[dict[str, Any]] = []
    unjoinable = 0
    for record in report.get("tick_records", ()):
        tick = int(record.get("tick", 0))
        source_by_intent = _event_source_map(record)
        for ordinal, raw_candidate in enumerate(record.get("candidate_emissions", ())):
            if not isinstance(raw_candidate, dict):
                continue
            if raw_candidate.get("ordinary_route") is not True:
                continue
            target_id = int(raw_candidate.get("target_entity_id", 0) or 0)
            if target_id <= 0:
                continue
            intent_id = raw_candidate.get("intent_id")
            source_entity_id = (
                None
                if intent_id is None
                else source_by_intent.get(int(intent_id))
            )
            if source_entity_id is None:
                unjoinable += 1
                continue
            rows.append(
                {
                    "tick": tick,
                    "record_candidate_ordinal": ordinal,
                    "row": int(raw_candidate.get("row", -1)),
                    "source_entity_id": int(source_entity_id),
                    "target_entity_id": target_id,
                    "world_success": raw_candidate.get("world_success"),
                    "intent_id": int(intent_id),
                    "cognition_ordinal": int(
                        raw_candidate.get("cognition_ordinal", 0)
                    ),
                    "objective_item_parent_id": int(
                        raw_candidate.get("objective_item_parent_id", 0) or 0
                    ),
                }
            )
    rows.sort(
        key=lambda value: (
            int(value["source_entity_id"]),
            int(value["tick"]),
            int(value["record_candidate_ordinal"]),
        )
    )
    return rows, unjoinable


def _find_switches(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Find the first later different target after each failed candidate."""

    grouped: dict[int, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(int(row["source_entity_id"]), []).append(row)

    switches: list[dict[str, Any]] = []
    for source_entity_id, source_rows in grouped.items():
        source_rows.sort(
            key=lambda value: (
                int(value["tick"]),
                int(value["record_candidate_ordinal"]),
            )
        )
        for failure_index, failure in enumerate(source_rows):
            if failure.get("world_success") is not False:
                continue
            failure_tick = int(failure["tick"])
            failure_target = int(failure["target_entity_id"])
            for later in source_rows[failure_index + 1 :]:
                if int(later["tick"]) <= failure_tick:
                    continue
                if int(later["target_entity_id"]) == failure_target:
                    continue
                switches.append(
                    {
                        "source_entity_id": int(source_entity_id),
                        "failure_tick": failure_tick,
                        "failure_target_entity_id": failure_target,
                        "failure_intent_id": int(failure["intent_id"]),
                        "later_tick": int(later["tick"]),
                        "later_target_entity_id": int(later["target_entity_id"]),
                        "later_intent_id": int(later["intent_id"]),
                        "later_world_success": later.get("world_success"),
                        "failure_row": int(failure["row"]),
                        "later_row": int(later["row"]),
                        "later_objective_item_parent_id": int(
                            later["objective_item_parent_id"]
                        ),
                    }
                )
                break
    switches.sort(
        key=lambda value: (
            int(value["source_entity_id"]),
            int(value["failure_tick"]),
            int(value["later_tick"]),
        )
    )
    return switches


def analyze_report(report: dict[str, Any]) -> dict[str, Any]:
    """Analyze one frozen panel report without semantic target labels."""

    panel_schema = report.get("schema")
    if panel_schema not in PANEL_SCHEMAS:
        raise ValueError("target-switch observer requires a registered ObjectiveItem panel schema")
    rows, unjoinable = _candidate_rows(report)
    switches = _find_switches(rows)
    failures = [row for row in rows if row.get("world_success") is False]
    return {
        "schema": ANALYSIS_SCHEMA,
        "panel_schema": panel_schema,
        "seed": int(report.get("seed", -1)),
        "targeted_candidate_count": len(rows),
        "targeted_failure_count": len(failures),
        "source_entity_count": len({int(row["source_entity_id"]) for row in rows}),
        "unjoinable_targeted_candidate_count": int(unjoinable),
        "target_switch_count": len(switches),
        "successful_target_switch_count": sum(
            switch.get("later_world_success") is True for switch in switches
        ),
        "switches": switches,
        "recording_only": True,
        "observer_target_selection_performed": False,
        "natural_capability_qualification": False,
    }


def analyze_paths(paths: Iterable[str | Path]) -> dict[str, Any]:
    """Aggregate reports while preserving per-seed empty/failed outcomes."""

    per_seed: list[dict[str, Any]] = []
    for path_value in paths:
        path = Path(path_value)
        report = json.loads(path.read_text(encoding="utf-8"))
        result = analyze_report(report)
        result["report_path"] = str(path)
        per_seed.append(result)
    per_seed.sort(key=lambda value: int(value["seed"]))
    switches = [
        switch
        for result in per_seed
        for switch in result.get("switches", ())
    ]
    return {
        "schema": ANALYSIS_SCHEMA,
        "panel_schemas": sorted({str(result["panel_schema"]) for result in per_seed}),
        "recording_only": True,
        "seed_count": len(per_seed),
        "seeds_with_target_switch": sum(
            bool(result["target_switch_count"]) for result in per_seed
        ),
        "targeted_candidate_count": sum(
            int(result["targeted_candidate_count"]) for result in per_seed
        ),
        "targeted_failure_count": sum(
            int(result["targeted_failure_count"]) for result in per_seed
        ),
        "unjoinable_targeted_candidate_count": sum(
            int(result["unjoinable_targeted_candidate_count"])
            for result in per_seed
        ),
        "target_switch_count": len(switches),
        "successful_target_switch_count": sum(
            switch.get("later_world_success") is True for switch in switches
        ),
        "per_seed": per_seed,
        "switches": switches,
        "interpretation": (
            "同一稳定 proposer 在 ordinary targeted failure 后自然换到另一个非零 target "
            "仅作 observer 迹象；零切换不等于能力不存在，且不得驱动 graph、capacity、"
            "target port、selector、priority 或 operator 修改。"
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("reports", nargs="+", help="observation_report.json paths")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = analyze_paths(args.reports)
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output is not None:
        args.output.write_text(payload, encoding="utf-8")
    print(payload, end="")


if __name__ == "__main__":
    main()
