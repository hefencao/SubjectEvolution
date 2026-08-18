from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from se.experiments import subject_vm_prediction_ordinary_world_wiring_pow0 as exp
from se.experiments.subject_vm_short_paired_study import _write_json


def assess(target: Path, raw_root: Path) -> dict:
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    target_sha = target_doc["canonical_sha256"]
    rows = []
    for seed in target_doc["development_seeds"]:
        record = json.loads((raw_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        record_sha_ok = exp._record_sha(record) == digest
        record["record_sha256"] = digest
        intact = record["intact"]
        cut = record["binding_write_cut"]
        actions = np.asarray(intact["actions"], dtype=np.int16)
        commitments = np.asarray(intact["commitment_action_ids"], dtype=np.int16)
        realized = np.asarray(intact["realized_values"], dtype=np.float32)
        cut_realized = np.asarray(cut["realized_values"], dtype=np.float32)
        learned = np.asarray(intact["learned_binding_edges"], dtype=np.float32)
        cut_learned = np.asarray(cut["learned_binding_edges"], dtype=np.float32)
        counts = np.bincount(actions, minlength=len(exp.Action))
        matching_nonzero = np.zeros(len(exp.Action), dtype=np.int64)
        mismatch = 0
        for index, action in enumerate(actions.tolist()):
            nonzero = np.flatnonzero(np.abs(learned[index]) > 1e-12)
            mismatch += int(np.count_nonzero(nonzero != int(action)))
            if abs(float(learned[index, int(action)])) > 1e-12:
                matching_nonzero[int(action)] += 1
        fact_coverage = [
            bool(np.any(np.any(np.abs(realized[actions == action]) > 1e-12, axis=1)))
            for action in range(len(exp.Action))
        ]
        gates = {
            "record_sha_ok": bool(record_sha_ok),
            "target_sha_ok": record["target_sha256"] == target_sha,
            "all_eight_actions_sampled": bool(np.all(counts > 0)),
            "all_rows_settled": bool(all(intact["settled"])),
            "commitment_matches_final_action": bool(np.array_equal(actions, commitments)),
            "no_pending_commitments": int(intact["pending_commitment_count"]) == 0,
            "all_actions_have_nonzero_objective_fact": bool(all(fact_coverage)),
            "all_actions_update_only_matching_binding_edge": bool(
                mismatch == 0 and np.all(matching_nonzero > 0)
            ),
            "binding_write_cut_exact_zero": bool(np.count_nonzero(cut_learned) == 0),
            "intact_cut_actions_exact": intact["actions"] == cut["actions"],
            "intact_cut_realized_facts_exact": bool(np.array_equal(realized, cut_realized)),
            "intact_cut_world_state_exact": intact["world_state_sha256"] == cut["world_state_sha256"],
        }
        rows.append({"seed": int(seed), "gates": gates, "supported": bool(all(gates.values()))})
    return {
        "schema": "se-subject-vm-pred-ow0-independent-assessment-v1",
        "stage": exp.STAGE,
        "target_sha256": target_sha,
        "source_count": len(rows),
        "supported_source_count": int(sum(r["supported"] for r in rows)),
        "all_gates": bool(all(r["supported"] for r in rows)),
        "rows": rows,
        "claim_boundary": exp.target_payload()["claim_boundary"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = assess(args.target.resolve(), args.raw_root.resolve())
    _write_json(args.output.resolve(), result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
