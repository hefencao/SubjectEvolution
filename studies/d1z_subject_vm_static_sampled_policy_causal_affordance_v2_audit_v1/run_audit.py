#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

import contract as C


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, default=C.STUDY / "target.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    target = json.loads(args.target.read_text())
    C.verify_target(target)
    historical = C.historical_selected_audit()
    fresh = C.fresh_supply_audit()
    result = {
        "schema": C.AUDIT_SCHEMA,
        "study_id": C.STUDY_ID,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "target_canonical_sha256": C.canonical_sha256(target),
        "historical_selected_audit": historical,
        "fresh_supply": fresh,
        "selection_target_authorized": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "schema": result["schema"],
        "target_canonical_sha256": result["target_canonical_sha256"],
        "V3_v2": {p: historical["V3"][p]["v2_positive"] for p in ("P1", "P2")},
        "V4_v2": {p: historical["V4"][p]["v2_positive"] for p in ("P1", "P2")},
        "fresh_v2": {p: fresh[p]["v2_positive"] for p in ("P1", "P2")},
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
