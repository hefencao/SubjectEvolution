from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path

import contract


def _write_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".partial", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, default=contract.STUDY / "target.json")
    args = parser.parse_args()
    contract.verify_target(target=args.target)
    if contract.RESULT_ROOT.exists():
        raise RuntimeError(f"single-use result root already exists: {contract.RESULT_ROOT}")
    p1 = contract.audit_panel("P1")
    p2 = contract.audit_panel("P2")
    if p1["identity_seed_match_violations"] or p2["identity_seed_match_violations"]:
        raise RuntimeError("identity seed equality contract violated; result not written")
    unsigned = {
        "schema": contract.RESULT_SCHEMA,
        "study_id": contract.STUDY_ID,
        "target_identity": json.loads(args.target.read_text())["canonical_sha256"],
        "lineage_count": contract.BASE.LINEAGES,
        "counterfactual_reset_births": contract.BASE.LINEAGES,
        "identity_seed_match_count": p1["identity_seed_match_count"] + p2["identity_seed_match_count"],
        "identity_seed_match_violations": 0,
        "panels": {"P1": p1, "P2": p2},
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "formal_inherited_arm_resampled": False,
        "fresh_random_supply_runs": 0,
        "selection_qualification": False,
        "V7_authorized": False,
        "claim_boundary": "Parent-identity-preserved structural-reset counterfactual on the frozen v0.436 generation2 panel only; identical mutation identity seed required for every lineage.",
    }
    result = {**unsigned, "canonical_sha256": contract.canonical_sha256(unsigned)}
    _write_atomic(contract.RESULT_ROOT / "result.json", result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
