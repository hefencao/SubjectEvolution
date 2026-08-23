"""Recording-only ObjectiveItem continuation exposure panel.

The panel reuses the existing ordered fact-carry observer and all ordinary
world/candidate/settlement owners.  Its only study-local configuration change
is selecting the already-admitted ObjectiveItem input ABI and four bounded,
role-neutral item-reference token ports.  No semantic operator, selector,
Goal, priority or solver is introduced.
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
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
    subject_vm_input_port_width,
)


PROJECT = Path(__file__).resolve().parents[2]
BASE_PATH = (
    PROJECT
    / "studies"
    / "d1z_subject_vm_ordered_fact_carry_panel_v1"
    / "run_observation.py"
)
_SPEC = importlib.util.spec_from_file_location(
    "subject_vm_ordered_fact_carry_panel_v1", BASE_PATH
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load the ordered fact-carry observer")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)

_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config
_BASE_RECORD_TICK = _BASE.record_tick

PANEL_SCHEMA = "se-subject-vm-objective-item-trajectory-panel-v1"
PANEL_STUDY_ID = "SUBJECT-NN-WORLD-INTENT-OBJECTIVE-ITEM-EXPOSURE"
PANEL_SEEDS = tuple(range(92001, 92017))
PANEL_TICKS = 256
PANEL_CAPACITY = 64
PANEL_RETENTION_TICKS = 48
PANEL_MULTI_EVIDENCE_K = 2
PANEL_OBJECTIVE_ITEM_CAPACITY = 4
PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS = (6, 7, 19, 21)


def subject_vm_config():
    """Enable only the existing generic ObjectiveItem input owner."""

    base = _BASE_SUBJECT_VM_CONFIG()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=PANEL_OBJECTIVE_ITEM_CAPACITY,
        objective_item_reference_token_ports=PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS,
    )
    return replace(base, activation=activation)


def record_tick(simulation: Any) -> dict[str, Any]:
    """Reuse the neutral observer and add owner accounting as a sidecar."""

    record = _BASE_RECORD_TICK(simulation)
    owner = simulation.subject_vm.entity_relation_working_set_owner
    record["objective_item_owner_diagnostics"] = (
        None if owner is None else owner.diagnostics()
    )
    return record


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def run_observation(
    *, output_root: str | Path, seed: int, ticks: int = PANEL_TICKS
) -> dict[str, Any]:
    if int(seed) not in PANEL_SEEDS:
        raise ValueError(f"ObjectiveItem panel seed must be one of {PANEL_SEEDS}")
    if int(ticks) != PANEL_TICKS:
        raise ValueError(f"ObjectiveItem panel ticks are frozen at {PANEL_TICKS}")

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

    # The parent runner's report is deliberately reused for all ordinary
    # counters.  Replace only its study identity and contract metadata; no
    # counter is interpreted as a capability gate.
    report["schema"] = PANEL_SCHEMA
    report["study_id"] = PANEL_STUDY_ID
    report["recording_only"] = True
    report["panel_contract"] = {
        "seeds": list(PANEL_SEEDS),
        "ticks": PANEL_TICKS,
        "initial_entities": 24,
        "max_entities": 64,
        "input_port_schema": SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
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
    }
    report["objective_item_parent_continuation_observer_only"] = True
    report["goal_or_value_inference_performed"] = False
    report["observer_target_selection_performed"] = False
    report["natural_capability_qualification"] = False
    report["claim_boundary"] = (
        "recording-only；ObjectiveItem identity/parent 计数只说明已有 owner 的中性结构暴露，"
        "不构成 Goal、comparison、solver、value 或自然 X/Y→A→B 能力资格。"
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
                "candidate_parent_provenance_count": report.get(
                    "candidate_parent_provenance_count", 0
                ),
                "residual_parent_provenance_count": report.get(
                    "residual_parent_provenance_count", 0
                ),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
