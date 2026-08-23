"""Recording-only ordered fact-carry panel.

This runner reuses the v0.226 observer and replaces only its study-local
configuration.  The active input schema exposes the existing candidate-result
segment, the recall owner exposes bounded R4 ``K=2`` evidence, and the
ThoughtEvent arena uses a capacity that is sufficient for the frozen
retention horizon.  No graph field is assigned a role or target meaning.

The wrapper additionally records every ordered activation's candidate/residual
batch from the runtime observer trace.  Those rows are evidence sidecars only;
they never re-enter the Subject VM or world owners.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    subject_vm_input_port_width,
)


PROJECT = Path(__file__).resolve().parents[2]
BASE_PATH = PROJECT / "studies" / "d1z_subject_vm_natural_trajectory_observation_v1" / "run_observation.py"
_SPEC = importlib.util.spec_from_file_location("subject_vm_natural_observation_v1", BASE_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load the v0.226 recording-only observer")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)
_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config


PANEL_SCHEMA = "se-subject-vm-ordered-fact-carry-panel-v1"
PANEL_STUDY_ID = "SUBJECT-NN-WORLD-INTENT-ORDERED-FACT-CARRY-PANEL"
PANEL_SEEDS = tuple(range(92001, 92017))
PANEL_TICKS = 256
PANEL_CAPACITY = 64
PANEL_RETENTION_TICKS = 48
PANEL_MULTI_EVIDENCE_K = 2
PANEL_INITIAL_ENTITIES = 24
PANEL_MAX_ENTITIES = 64


def subject_vm_config():
    """Build the panel's opt-in, role-neutral Subject VM configuration."""

    base = _BASE_SUBJECT_VM_CONFIG()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
    )
    recall = replace(
        base.thought_event.recall,
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
        multi_evidence_max_results=PANEL_MULTI_EVIDENCE_K,
    )
    thought_event = replace(
        base.thought_event,
        capacity_per_subject=PANEL_CAPACITY,
        retention_ticks=PANEL_RETENTION_TICKS,
        recall=recall,
    )
    return replace(base, activation=activation, thought_event=thought_event)


def _ordered_feedback_steps(simulation: Any) -> list[dict[str, Any]]:
    trace = simulation.subject_vm.last_cognitive_microstep_trace or {}
    raw_steps = trace.get("candidate_feedback_steps", ())
    steps: list[dict[str, Any]] = []
    for activation_index, raw in enumerate(raw_steps):
        rows = tuple(int(value) for value in raw.get("rows", ()))
        action_ids = tuple(int(value) for value in raw.get("action_ids", ()))
        target_ids = tuple(
            int(value) for value in raw.get("entity_reference_entity_ids", ())
        )
        ordinals = tuple(int(value) for value in raw.get("cognition_ordinals", ()))
        feasible_raw = raw.get("feasible", ())
        residual_raw = raw.get("residuals", ())
        feasible = tuple(bool(value) for value in feasible_raw)
        residuals = tuple(float(value) for value in residual_raw)
        if not (
            len(rows)
            == len(action_ids)
            == len(target_ids)
            == len(ordinals)
            == len(feasible)
            == len(residuals)
        ):
            raise ValueError("ordered candidate feedback row fields are not aligned")
        candidates = [
            {
                "row": rows[index],
                "action_id": action_ids[index],
                "target_entity_id": target_ids[index],
                "cognition_ordinal": ordinals[index],
                "feasible": feasible[index],
                "residual": residuals[index],
            }
            for index in range(len(rows))
        ]
        steps.append(
            {
                "activation_index": int(activation_index),
                "candidate_count": len(candidates),
                "candidates": candidates,
            }
        )
    return steps


_BASE_RECORD_TICK = _BASE.record_tick


def record_tick(simulation: Any) -> dict[str, Any]:
    record = _BASE_RECORD_TICK(simulation)
    steps = _ordered_feedback_steps(simulation)
    record["ordered_candidate_feedback_steps"] = steps
    record["ordered_candidate_feedback_step_count"] = len(steps)
    record["ordered_candidate_feedback_candidate_count"] = int(
        sum(step["candidate_count"] for step in steps)
    )
    return record


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def run_observation(*, output_root: str | Path, seed: int, ticks: int = PANEL_TICKS) -> dict[str, Any]:
    if int(seed) not in PANEL_SEEDS:
        raise ValueError(f"ordered fact-carry panel seed must be one of {PANEL_SEEDS}")
    if int(ticks) != PANEL_TICKS:
        raise ValueError(f"ordered fact-carry panel ticks are frozen at {PANEL_TICKS}")
    original_config = _BASE.subject_vm_config
    original_record_tick = _BASE.record_tick
    _BASE.subject_vm_config = subject_vm_config
    _BASE.record_tick = record_tick
    try:
        report = _BASE.run_observation(
            output_root=output_root, seed=int(seed), ticks=int(ticks)
        )
    finally:
        _BASE.subject_vm_config = original_config
        _BASE.record_tick = original_record_tick

    feedback_steps = [
        step
        for record in report["tick_records"]
        for step in record.get("ordered_candidate_feedback_steps", ())
    ]
    feedback_candidates = [
        candidate
        for step in feedback_steps
        for candidate in step["candidates"]
    ]
    negative_feedback = [
        candidate for candidate in feedback_candidates if candidate["residual"] < 0.0
    ]
    report.update(
        {
            "schema": PANEL_SCHEMA,
            "study_id": PANEL_STUDY_ID,
            "recording_only": True,
            "panel_contract": {
                "seeds": list(PANEL_SEEDS),
                "ticks": PANEL_TICKS,
                "initial_entities": PANEL_INITIAL_ENTITIES,
                "max_entities": PANEL_MAX_ENTITIES,
                "input_port_schema": SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
                "input_port_width": int(
                    subject_vm_input_port_width(subject_vm_config().activation)
                ),
                "recall_schema": SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
                "multi_evidence_max_results": PANEL_MULTI_EVIDENCE_K,
                "thought_event_capacity_per_subject": PANEL_CAPACITY,
                "thought_event_retention_ticks": PANEL_RETENTION_TICKS,
                "thought_event_capacity_rule": (
                    "retention_ticks + 1 final event per world tick, rounded up "
                    "to the frozen bounded panel capacity"
                ),
                "graph_rule": "v0.226 seeded role-neutral Bernoulli expression and uniform bounded ports/edges",
            },
            "ordered_candidate_feedback_step_count": len(feedback_steps),
            "ordered_candidate_feedback_candidate_count": len(feedback_candidates),
            "ordered_candidate_feedback_negative_residual_count": len(negative_feedback),
            "target_switch_is_observer_only": True,
            "goal_or_value_inference_performed": False,
            "observer_target_selection_performed": False,
            "natural_capability_qualification": False,
            "claim_boundary": (
                "recording-only；候选/residual 的 ordered activation 记录只说明中性暴露，"
                "不构成 Goal、comparison、solver、value 或自然 X/Y→A→B 能力资格。"
            ),
        }
    )
    unsigned = dict(report)
    report["panel_report_sha256"] = _canonical_sha256(unsigned)
    output = Path(output_root)
    (output / "observation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--ticks", type=int, default=PANEL_TICKS)
    args = parser.parse_args()
    report = run_observation(
        output_root=args.output_root, seed=int(args.seed), ticks=int(args.ticks)
    )
    print(
        json.dumps(
            {
                "panel_report_sha256": report["panel_report_sha256"],
                "ordered_candidate_feedback_candidate_count": report[
                    "ordered_candidate_feedback_candidate_count"
                ],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
