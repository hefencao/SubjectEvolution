"""Assess COMM-C8c short role-free ecological exposure qualification."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_communication_c8c_short_ecological_exposure import SEEDS, STUDY_SCHEMA, load_target
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-communication-c8c-short-ecological-exposure-assessment-v1"


def assess(study_report: str | Path, target: str | Path) -> dict[str, Any]:
    study = json.loads(Path(study_report).resolve().read_text(encoding="utf-8"))
    registered = load_target(target)
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported C8c study schema")
    unsigned = dict(study)
    study_sha = str(unsigned.pop("study_sha256", ""))
    if study_sha != _canonical_sha256(unsigned):
        raise ValueError("C8c study checksum mismatch")
    if study.get("target_registry_sha256") != registered["registry_sha256"]:
        raise ValueError("C8c study/target identity mismatch")
    if tuple(int(r["seed"]) for r in study["records"]) != SEEDS:
        raise ValueError("C8c formal seed panel changed")
    gates = registered["qualification_gates"]
    per_seed = []
    for record in study["records"]:
        local = {
            "final_alive_minimum": int(record["final_alive"]) >= int(gates["final_alive_minimum"]),
            "natural_signal_actions_exposed": int(record["natural_signal_actions"]) >= int(gates["natural_signal_actions_minimum_per_seed"]),
            "direct_events_received": int(record["received_direct_events"]) >= int(gates["received_direct_events_minimum_per_seed"]),
            "signal_projection_used": int(record["signal_projection_rows"]) >= int(gates["signal_projection_rows_minimum_per_seed"]),
            "target_projection_used": int(record["target_projection_rows"]) >= int(gates["target_projection_rows_minimum_per_seed"]),
            "births_observed": int(record["births"]) >= int(gates["births_minimum_per_seed"]),
            "signal_birth_inheritance_accounted": int(record["signal_inherited_births"]) == int(record["births"]),
            "target_birth_inheritance_accounted": int(record["target_inherited_births"]) == int(record["births"]),
            "all_final_alive_retain_expressed_bootstrap_node": int(record["final_alive_bootstrap_node_expressed"]) == int(record["final_alive"]),
            "positive_signal_projection_physical_energy": float(record["signal_projection_energy"]) > 0.0,
            "positive_target_projection_physical_energy": float(record["target_projection_energy"]) > 0.0,
            "ecological_transport_noise_frozen": (
                float(record["channel_loss"]) == float(registered["merge_contract"]["channel_loss"])
                and float(record["receiver_noise"]) == float(registered["merge_contract"]["receiver_noise"])
                and float(record["source_noise"]) == float(registered["merge_contract"]["source_noise"])
                and int(record["max_signal_delay"]) == int(registered["merge_contract"]["max_signal_delay"])
            ),
            "role_and_reward_free": (
                not record["sender_receiver_roles_assigned"]
                and not record["signal_action_forced"]
                and not record["communication_reward_or_value_added"]
                and not record["resource_or_lineage_feedback_added"]
            ),
        }
        per_seed.append({"seed": record["seed"], "passed": all(local.values()), "gates": local})
    boundary = bool(
        not study["prototype_seed_15531_used_for_formal_pass_fail"]
        and not study["standing_variation_bootstrap_is_evolved_result"]
        and not study["sender_receiver_roles_assigned"]
        and not study["communication_reward_or_value_added"]
        and not study["resource_or_lineage_feedback_added"]
        and not study["communication_benefit_or_selection_evaluated"]
        and not study["formal_long_selection_run"]
    )
    passed = all(item["passed"] for item in per_seed) and boundary
    result = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": "qualified-c8c-role-free-short-ecological-exposure" if passed else "c8c-role-free-short-ecological-exposure-not-qualified",
        "target_registry_sha256": registered["registry_sha256"],
        "study_sha256": study_sha,
        "seed_count": len(SEEDS),
        "passed_seed_count": sum(int(x["passed"]) for x in per_seed),
        "per_seed": per_seed,
        "authorized_claims": [
            "C8b2 role-free standing variation is exercised by naturally sampled SIGNAL actions in a real birth/death turnover world",
            "direct role-neutral messages are physically received under the frozen ecological transport noise and projection costs",
            "the standing-variation Subject Graph substrate survives ordinary births through the existing inheritance path",
        ] if passed else [],
        "forbidden_claims": [
            "communication is beneficial or selected",
            "communication evolved de novo from an empty Subject Graph",
            "language evolved",
            "sender/receiver roles emerged",
            "C8d long-horizon selection has been run",
        ],
        "c8d_long_role_free_selection_preregistration_authorized": passed,
        "c8d_formal_result_available": False,
        "next_stage": "COMM-C8d preregister role-free long-horizon ecological selection panel for user-local execution" if passed else "repair C8c exposure prerequisite without tuning communication value, resource feedback, or receiver physics",
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, args.target)
    _write_json(Path(args.output), result)
    if args.summary_output:
        Path(args.summary_output).write_text(
            "# COMM-C8c short ecological exposure\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n"
            f"- seeds: `{result['passed_seed_count']}/{result['seed_count']}`\n",
            encoding="utf-8",
        )
    print(json.dumps({"passed": result["passed"], "status": result["status"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
