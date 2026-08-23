from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

from se.experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("pred_oa0_independent_contract", HERE / "contract.py")
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load PRED-OA0 contract")
contract = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = contract
SPEC.loader.exec_module(contract)


def _independent_assess(record: dict) -> dict:
    """Recompute frozen gates from raw fields without calling assess_record()."""
    p = contract.Parameters()
    gates: dict[str, bool] = {}
    for recoding in contract.RECODINGS:
        by_arm = record["recodings"][recoding]
        objective = by_arm["objective-assessment"]
        manual = by_arm["manual-reference"]
        shuffled = by_arm["shuffled-objective"]
        cut = by_arm["settlement-cut"]
        gates[f"{recoding}|objective_learns_prediction"] = bool(
            float(objective["mean_absolute_error"]) <= p.intact_mae_ceiling
            and float(objective["desired_route_margin"]) >= p.route_margin_floor
        )
        gates[f"{recoding}|objective_matches_manual_reference"] = bool(
            np.allclose(
                objective["learned_edge_delta"],
                manual["learned_edge_delta"],
                rtol=0.0,
                atol=p.equality_tolerance,
            )
            and np.allclose(
                [row["prediction"] for row in objective["evaluation"]],
                [row["prediction"] for row in manual["evaluation"]],
                rtol=0.0,
                atol=p.equality_tolerance,
            )
        )
        gates[f"{recoding}|shuffled_identity_not_equivalent"] = bool(
            float(shuffled["mean_absolute_error"]) >= p.shuffled_mae_floor
            and bool(shuffled["evidence_contract"]["shuffled_score_multiset_preserved"])
        )
        gates[f"{recoding}|settlement_cut_not_equivalent"] = bool(
            float(cut["mean_absolute_error"]) >= p.cut_mae_floor
            and not any(float(value) != 0.0 for value in cut["learned_edge_delta"])
        )
        gates[f"{recoding}|objective_evidence_contract"] = bool(
            all(bool(value) for value in objective["evidence_contract"].values())
        )
        gates[f"{recoding}|action_neutral_native_write_cut"] = bool(
            all(
                float(by_arm[arm]["action_abs_max"]) == 0.0
                and not bool(by_arm[arm]["native_prediction_write_enabled"])
                for arm in contract.ARMS
            )
        )
    basis_a = np.asarray(
        record["recodings"]["basis-a"]["objective-assessment"]["learned_edge_delta"],
        dtype=np.float64,
    )
    basis_b = np.asarray(
        record["recodings"]["basis-b"]["objective-assessment"]["learned_edge_delta"],
        dtype=np.float64,
    )
    gates["reciprocal_basis_route_swaps"] = bool(
        basis_a[0] > basis_a[1] and basis_b[1] > basis_b[0]
    )
    supported = bool(all(gates.values()))
    return {"gates": gates, "supported": supported, "status": "SUPPORTED" if supported else "NOT_SUPPORTED"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--target", required=True)
    parser.add_argument("--raw-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    project = Path(args.project).resolve()
    target = Path(args.target)
    target = target if target.is_absolute() else project / target
    raw_root = Path(args.raw_root)
    output = Path(args.output)
    verified = contract.verify_target(project=project, target=target)
    statuses: dict[str, str] = {}
    digests: dict[str, str] = {}
    gates: dict[str, dict[str, bool]] = {}
    for seed in contract.DEVELOPMENT_SEEDS:
        path = raw_root / f"seed_{seed}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("schema") != contract.DEVELOPMENT_RECORD_SCHEMA:
            raise ValueError(f"PRED-OA0 development record schema mismatch: {seed}")
        if record.get("target_sha256") != verified["target_sha256"]:
            raise ValueError(f"PRED-OA0 target mismatch: {seed}")
        digest = record.pop("record_sha256", None)
        if not isinstance(digest, str) or _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-OA0 raw record digest mismatch: {seed}")
        record["record_sha256"] = digest
        result = _independent_assess(record)
        statuses[str(seed)] = str(result["status"])
        digests[str(seed)] = digest
        gates[str(seed)] = result["gates"]
    document = {
        "schema": "se-subject-vm-pred-oa0-independent-assessment-v1",
        "stage": contract.STAGE,
        "target_sha256": verified["target_sha256"],
        "source_count": len(contract.DEVELOPMENT_SEEDS),
        "supported_source_count": sum(value == "SUPPORTED" for value in statuses.values()),
        "all_gates": all(value == "SUPPORTED" for value in statuses.values()),
        "statuses": statuses,
        "record_sha256": digests,
        "independent_gates": gates,
    }
    _write_json(output, document)
    print(json.dumps(document, ensure_ascii=False))


if __name__ == "__main__":
    main()
