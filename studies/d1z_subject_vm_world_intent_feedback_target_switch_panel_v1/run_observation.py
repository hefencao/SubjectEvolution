"""Recording-only paired panel with the v0.237 neutral feedback schema.

The existing ObjectiveItem trajectory panel remains the no-feedback control.
This wrapper changes only the already-admitted ObjectiveItem input schema from
the four pre-mask facts (width 74) to the schema-gated neutral
``present/success/age`` feedback extension (width 86).  It reuses the same
seeds, graph rule, world owners and observer; no target, Goal, selector or
operator is introduced.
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
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    subject_vm_input_port_width,
)


PROJECT = Path(__file__).resolve().parents[2]
BASE_PATH = (
    PROJECT
    / "studies"
    / "d1z_subject_vm_objective_item_trajectory_panel_v1"
    / "run_observation.py"
)
_SPEC = importlib.util.spec_from_file_location(
    "subject_vm_objective_item_feedback_control", BASE_PATH
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load the ObjectiveItem recording-only panel")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)
_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config


PANEL_SCHEMA = "se-subject-vm-world-intent-feedback-target-switch-panel-v1"
PANEL_STUDY_ID = "SUBJECT-NN-WORLD-INTENT-FEEDBACK-TARGET-SWITCH"
PANEL_SEEDS = _BASE.PANEL_SEEDS
PANEL_TICKS = _BASE.PANEL_TICKS
PANEL_OBJECTIVE_ITEM_CAPACITY = _BASE.PANEL_OBJECTIVE_ITEM_CAPACITY
PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS = _BASE.PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS
PANEL_CAPACITY = _BASE.PANEL_CAPACITY
PANEL_RETENTION_TICKS = _BASE.PANEL_RETENTION_TICKS
PANEL_MULTI_EVIDENCE_K = _BASE.PANEL_MULTI_EVIDENCE_K


def subject_vm_config():
    base = _BASE_SUBJECT_VM_CONFIG()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    )
    return replace(base, activation=activation)


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def run_observation(
    *, output_root: str | Path, seed: int, ticks: int = PANEL_TICKS
) -> dict[str, Any]:
    if int(seed) not in PANEL_SEEDS:
        raise ValueError(f"feedback target-switch seed must be one of {PANEL_SEEDS}")
    if int(ticks) != PANEL_TICKS:
        raise ValueError(f"feedback target-switch ticks are frozen at {PANEL_TICKS}")

    original_config = _BASE.subject_vm_config
    _BASE.subject_vm_config = subject_vm_config
    try:
        report = _BASE.run_observation(
            output_root=output_root, seed=int(seed), ticks=int(ticks)
        )
    finally:
        _BASE.subject_vm_config = original_config

    report.update(
        {
            "schema": PANEL_SCHEMA,
            "study_id": PANEL_STUDY_ID,
            "recording_only": True,
            "panel_contract": {
                "seeds": list(PANEL_SEEDS),
                "ticks": PANEL_TICKS,
                "initial_entities": 24,
                "max_entities": 64,
                "input_port_schema": SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
                "input_port_width": int(subject_vm_input_port_width(subject_vm_config().activation)),
                "objective_item_capacity": PANEL_OBJECTIVE_ITEM_CAPACITY,
                "objective_item_reference_token_ports": list(
                    PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS
                ),
                "recall_schema": "bounded-multi-evidence-token-block-prior-thought-event-recall-v1",
                "multi_evidence_max_results": PANEL_MULTI_EVIDENCE_K,
                "thought_event_capacity_per_subject": PANEL_CAPACITY,
                "thought_event_retention_ticks": PANEL_RETENTION_TICKS,
                "graph_rule": "v0.226 seeded role-neutral Bernoulli expression and uniform bounded ports/edges",
                "paired_control_schema": "se-subject-vm-objective-item-trajectory-panel-v1",
                "paired_control_input_port_width": 74,
            },
            "neutral_feedback_context_enabled": True,
            "target_switch_is_observer_only": True,
            "goal_or_value_inference_performed": False,
            "observer_target_selection_performed": False,
            "natural_capability_qualification": False,
            "claim_boundary": (
                "recording-only；只比较已有 ObjectiveItem 的中性 feedback context 是否改变暴露，"
                "不构成 Goal、comparison、solver、value 或自然 X/Y→A→B 能力资格。"
            ),
        }
    )
    report.pop("panel_report_sha256", None)
    report["panel_report_sha256"] = _canonical_sha256(report)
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
                "input_port_width": report["panel_contract"]["input_port_width"],
                "candidate_parent_provenance_count": report.get(
                    "candidate_parent_provenance_count", 0
                ),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
