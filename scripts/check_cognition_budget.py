"""Static cognition ingress/token budget report for one Simulation config JSON.

The R2 working set widens the legacy 16D SubjectVM ingress and spends token
coordinates on structural reference ports. This guard reports that budget
without importing any runtime state: it parses a committed config, reuses the
authoritative width formula, and fails when structural occupancy or the
partner-samples capacity margin crosses its declared bound.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from se.cfg import load_config
from se.subject_vm.config import subject_vm_input_port_width

LEGACY_INPUT_PORT_WIDTH = 16


def build_report(cfg: Any) -> dict[str, Any]:
    subject_vm = cfg.subject_vm
    activation = subject_vm.activation
    enabled = bool(subject_vm.entity_relation_working_set_enabled)
    entity_capacity = int(activation.entity_reference_capacity)
    relation_capacity = int(activation.relation_reference_capacity)
    input_width = int(subject_vm_input_port_width(activation))
    entity_ports = len(tuple(activation.entity_reference_token_ports))
    relation_ports = len(tuple(activation.relation_reference_token_ports))
    structural_ports = entity_ports + relation_ports
    token_width = int(subject_vm.trace.token_width) if subject_vm.trace is not None else 0
    occupancy = (
        (float(structural_ports) / float(token_width)) if token_width > 0 else None
    )
    partner_samples = int(getattr(cfg.policy, "partner_samples", 0))
    capacity_margin = (
        (entity_capacity - (partner_samples + 1)) if enabled else None
    )
    return {
        "working_set_enabled": enabled,
        "entity_reference_capacity": entity_capacity,
        "relation_reference_capacity": relation_capacity,
        "reference_retention_ticks": int(activation.reference_retention_ticks),
        "input_port_width_total": input_width,
        "input_port_width_dynamic_extra": max(input_width - LEGACY_INPUT_PORT_WIDTH, 0),
        "token_width": token_width,
        "structural_reference_ports": structural_ports,
        "structural_port_occupancy": occupancy,
        "policy_partner_samples": partner_samples,
        "partner_samples_capacity_margin": capacity_margin,
    }


def evaluate_breaches(
    report: dict[str, Any], *, max_structural_occupancy: float
) -> list[str]:
    breaches: list[str] = []
    occupancy = report["structural_port_occupancy"]
    if occupancy is not None and occupancy > max_structural_occupancy:
        breaches.append(
            f"structural_port_occupancy {occupancy:.3f} exceeds "
            f"{max_structural_occupancy:.3f}"
        )
    margin = report["partner_samples_capacity_margin"]
    if margin is not None and margin < 0:
        breaches.append(f"partner_samples_capacity_margin {margin} is negative")
    return breaches


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="Simulation config JSON path")
    parser.add_argument(
        "--max-structural-occupancy",
        type=float,
        default=0.75,
        help="Fail when structural reference ports exceed this fraction of token_width",
    )
    args = parser.parse_args(argv)
    try:
        report = build_report(load_config(Path(args.config)))
    except Exception as exc:
        print(json.dumps({"passed": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    report["breaches"] = evaluate_breaches(
        report, max_structural_occupancy=float(args.max_structural_occupancy)
    )
    report["passed"] = not report["breaches"]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
