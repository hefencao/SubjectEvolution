from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def _canonical_sha256(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--input-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    target = json.loads(Path(args.target).read_text(encoding="utf-8")); p = target["parameters"]; raw = Path(args.input_root)
    assessed = []
    for seed in target["development_seeds"]:
        record = json.loads((raw / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _canonical_sha256(record) != digest:
            raise ValueError(f"record SHA mismatch {seed}")
        arms = record["arms"]
        def mae(name: str) -> float:
            return sum(abs(float(x["target"]) - float(x["prediction"])) for x in arms[name]["probes"]) / len(arms[name]["probes"])
        transfer = mae("transfer"); scratch = mae("scratch"); bind_cut = mae("binding-write-cut"); rep_cut = mae("shared-representation-cut"); source_copy = mae("source-binding-copy")
        source_expected = [0.75, 0.25, 0.5, -0.5]
        source_error = max(abs(float(a) - b) for a, b in zip(record["source"]["weights"], source_expected, strict=True))
        audits = [record["source"]["state_audit"], *[arms[name]["state_audit"] for name in target["arms"]]]
        exact = {
            "all_action_potentials_zero": int(record["source"]["action_nonzero_total"]) == 0 and all(int(arms[name]["action_nonzero_total"]) == 0 for name in target["arms"]),
            "node_learned_delta_zero_all_arms": all(all(float(v) == 0.0 for v in audit["node_learned_bias_delta"]) for audit in audits),
            "nondeclared_edge_delta_zero_all_arms": all(all(float(v) == 0.0 for v in audit["edge_learned_forward_gate_delta"][4:]) for audit in audits),
            "no_pending_commitment_after_calibration": all(not bool(arms[name]["state_audit"]["pending_commitment_valid"]) for name in target["arms"]),
            "prediction_readout_terminal_neutral": all(
                int(arms[name]["state_audit"]["prediction_readout_output_port"]) == -1
                and float(arms[name]["state_audit"]["prediction_readout_modulation_gate"]) == 0.0
                and int(arms[name]["state_audit"]["prediction_readout_trace_port"]) == -1
                and int(arms[name]["state_audit"]["prediction_readout_signal_port"]) == -1
                and int(arms[name]["state_audit"]["prediction_readout_target_port"]) == -1
                for name in target["arms"]
            ),
            "transfer_source_binding_reset": arms["transfer"]["initial_weights"][2:] == [0.0, 0.0],
            "transfer_shared_unchanged": arms["transfer"]["final_weights"][:2] == record["source"]["weights"][:2],
            "scratch_shared_remains_zero": arms["scratch"]["final_weights"][:2] == [0.0, 0.0],
            "binding_cut_binding_zero": arms["binding-write-cut"]["final_weights"][2:] == [0.0, 0.0],
            "heldout_target_direct_samples_zero": all(tuple(row["context"]) == tuple(target["calibration_context"]) for name in target["arms"] for row in arms[name]["calibration"]),
            "identical_calibration_actions": all([row["action"] for row in arms[name]["calibration"]] == record["calibration_actions"] for name in target["arms"]),
            "identical_calibration_outcomes": all([row["outcome"] for row in arms[name]["calibration"]] == [row["outcome"] for row in arms["transfer"]["calibration"]] for name in target["arms"]),
        }
        gates = {
            "source_weights": source_error <= float(p["source_weight_abs_error_max"]),
            "transfer_mae": transfer <= float(p["transfer_probe_mae_max"]),
            "transfer_max_error": max(abs(float(x["target"]) - float(x["prediction"])) for x in arms["transfer"]["probes"]) <= float(p["transfer_probe_max_abs_error"]),
            "transfer_advantage": scratch - transfer >= float(p["transfer_advantage_over_scratch_min"]),
            "binding_cut": bind_cut >= float(p["binding_cut_mae_min"]),
            "source_copy_wrong": source_copy >= float(p["source_copy_mae_min"]),
            "representation_cut_removes_advantage": abs(rep_cut - scratch) <= float(p["representation_cut_scratch_mae_gap_max"]),
            "exact_zero_controls": all(bool(v) for v in exact.values()),
        }
        assessed.append({"seed": seed, "source_weight_error": source_error, "transfer_mae": transfer, "scratch_mae": scratch, "advantage": scratch-transfer, "binding_cut_mae": bind_cut, "representation_cut_mae": rep_cut, "source_copy_mae": source_copy, "gates": gates, "supported": all(gates.values())})
    report = {"schema": "se-subject-vm-bind-g0-independent-assessment-v1", "target_sha256": target["canonical_sha256"], "record_count": len(assessed), "supported_seeds": sum(x["supported"] for x in assessed), "all_gates": all(x["supported"] for x in assessed), "failed_seeds": [x["seed"] for x in assessed if not x["supported"]], "assessed": assessed}
    report["assessment_sha256"] = _canonical_sha256(report)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "OK", "supported_seeds": report["supported_seeds"], "all_gates": report["all_gates"], "assessment_sha256": report["assessment_sha256"]}))


if __name__ == "__main__":
    main()
