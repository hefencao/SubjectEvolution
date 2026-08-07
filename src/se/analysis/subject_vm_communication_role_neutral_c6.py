"""Assessment for COMM-C6 role-neutral direct-only runtime prerequisite."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_communication_role_neutral_c6 import (
    C6B_TARGET_SCHEMA,
    CONTEXTS,
    STUDY_SCHEMA,
    _load_target,
)
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-communication-role-neutral-c6-assessment-v1"
ENERGY_TOL = 3.0e-7


def assess(study_report: str | Path, target: str | Path) -> dict[str, Any]:
    study = json.loads(Path(study_report).resolve().read_text(encoding="utf-8"))
    registered = _load_target(target)
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported C6 study schema")
    unsigned = dict(study)
    study_sha = str(unsigned.pop("study_sha256", ""))
    if study_sha != _canonical_sha256(unsigned):
        raise ValueError("C6 study checksum mismatch")
    if study.get("target_registry_sha256") != registered["registry_sha256"]:
        raise ValueError("C6 study/target identity mismatch")
    seeds = tuple(int(v) for v in registered["seed_panel"])
    if tuple(int(v) for v in study["parameters"]["seeds"]) != seeds:
        raise ValueError("C6 study seed panel changed")

    per_seed = []
    for record in study["records"]:
        seed = int(record["seed"])
        if seed not in seeds:
            raise ValueError("unexpected C6 seed")
        context_gates = {}
        payloads = []
        for context in CONTEXTS:
            item = record["contexts"][context]
            expected = np.asarray(item["expected_carriers"], dtype=np.float32)
            projection = np.asarray(item["projection_carriers"], dtype=np.float32)
            pending = np.asarray(item["pending_payloads"], dtype=np.float32)
            subject = np.asarray(item["receiver_subject_vm_signals"], dtype=np.float32)
            policy = np.asarray(item["receiver_policy_signals"], dtype=np.float32)
            legacy = np.asarray(item["receiver_legacy_messages"], dtype=np.float32)
            base = np.asarray(item["base_signal_cost"], dtype=np.float64)
            projection_energy = np.asarray(item["projection_physical_energy"], dtype=np.float64)
            debit = np.asarray(item["actual_energy_debit"], dtype=np.float64)
            gates = {
                "public_semantic_plan_absent": int(item["public_plan_batch_count"]) == 0,
                "all_direct_messages_emitted": int(item["direct_message_count"]) == int(study["parameters"]["pairs"]),
                "projection_exact": bool(np.array_equal(projection, expected)),
                "pending_carrier_exact": bool(np.array_equal(pending, expected)),
                "subject_vm_ingress_exact": bool(np.array_equal(subject, expected)),
                "legacy_policy_direct_isolation": bool(np.array_equal(policy, np.zeros_like(policy))),
                "legacy_classification_not_reused_by_subject_vm": bool(
                    float(item["classification_error"]) == 1.0
                    and not np.array_equal(legacy, expected)
                    and np.array_equal(subject, expected)
                ),
                "physical_energy_reconstructed": bool(np.allclose(debit, base + projection_energy, atol=ENERGY_TOL)),
            }
            context_gates[context] = gates
            payloads.append(pending)
        semantic_context_invariant = bool(np.array_equal(payloads[0], payloads[1]))
        target_audit = record["target_selection_audit"]
        target_blocker_exact = bool(
            target_audit["schema"] == "fixed-first-sampled-partner-v1"
            and target_audit["selected_is_first_sampled_partner"]
            and not target_audit["target_selection_subject_owned"]
        )
        gates_flat = [value for gates in context_gates.values() for value in gates.values()]
        passed = bool(all(gates_flat) and semantic_context_invariant and target_blocker_exact)
        per_seed.append({
            "seed": seed,
            "passed": passed,
            "contexts": context_gates,
            "semantic_context_invariant": semantic_context_invariant,
            "target_selection_blocker_exact": target_blocker_exact,
        })

    passed_seed_count = sum(int(item["passed"]) for item in per_seed)
    boundary = bool(
        not study["subject_vm_input_port_schema_changed"]
        and not study["structured_sensory_ingress_enabled"]
        and not study["c5r_formal_observations_consumed"]
        and not study["target_selection_changed"]
        and not study["target_selection_subject_owned"]
        and not study["evolved_communication_claim_authorized"]
        and not study["language_claim_authorized"]
        and not study["gpu_subject_vm_action_path_qualified"]
    )
    passed = passed_seed_count == len(seeds) and boundary
    result = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": (
            (
                "qualified-c6b-role-neutral-direct-runtime-target-selection-blocked"
                if registered["schema"] == C6B_TARGET_SCHEMA
                else "qualified-c6-role-neutral-direct-runtime-target-selection-blocked"
            )
            if passed
            else "c6-role-neutral-direct-runtime-not-qualified"
        ),
        "target_registry_sha256": registered["registry_sha256"],
        "study_sha256": study_sha,
        "seed_count": len(seeds),
        "passed_seed_count": passed_seed_count,
        "runtime_ownership_contract": {
            "signal_action_ordinary_policy_path_retained": True,
            "public_designer_semantic_signal_side_effect_removed_in_opt_in_mode": all(
                item["contexts"][context]["public_semantic_plan_absent"]
                for item in per_seed for context in CONTEXTS
            ),
            "subject_graph_direct_carrier_context_invariant": all(item["semantic_context_invariant"] for item in per_seed),
            "direct_carrier_hidden_from_legacy_semantic_policy_summary": all(
                item["contexts"][context]["legacy_policy_direct_isolation"]
                for item in per_seed for context in CONTEXTS
            ),
            "direct_carrier_available_on_existing_subject_vm_signal_ports": all(
                item["contexts"][context]["subject_vm_ingress_exact"]
                for item in per_seed for context in CONTEXTS
            ),
            "subject_vm_port_schema_changed": False,
            "target_selection_schema": "fixed-first-sampled-partner-v1",
            "target_selection_subject_owned": False,
        },
        "backend_boundary": {
            "cpu_subject_vm_action_path_qualified": passed,
            "numpy_device_ingress_parity_tested": True,
            "gpu_subject_vm_action_path_qualified": False,
            "reason": "The existing GPU policy prepare path does not own Subject-VM action-potential integration; C6 does not expand that unrelated backend boundary.",
        },
        "c5r_boundary": {
            "c5r_result_required_to_qualify_this_runtime_prerequisite": False,
            "c5r_formal_observations_consumed": False,
            "c5r_result_required_before_evolved_communication_claim": True,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "an opt-in role-neutral direct-only SIGNAL path can suppress the designer-authored public resource/danger/social broadcast while retaining ordinary SIGNAL base cost and Subject-Graph projection cost",
            "direct role-neutral carriers can bypass the legacy semantic policy summary and legacy classification rotation while reusing the existing Subject-VM signal-0/1/2 ports",
            "the remaining receiver-target selection dependency is explicitly isolated behind the fixed-first-sampled-partner-v1 runtime seam",
        ],
        "forbidden_claims": [
            "receiver target selection is subject-owned, learned or evolved",
            "communication behavior or language has evolved",
            "C5R has replicated the ecological bridge",
            "communication improves fitness or is naturally selected",
            "structured sensory ingress or ST-0 is implemented",
            "the GPU Subject-VM action path is qualified by C6",
        ],
        "evolved_communication_experiment_authorized": False,
        "c5r_still_required": True,
        "next_stage": (
            "Build a separately versioned subject-owned receiver-target selector while keeping C5R frozen and user-local; do not run an evolved-communication ecological experiment until both C5R and target-selection qualification are complete."
            if passed
            else "Repair the C6 runtime ownership/isolation gate without adding semantic carrier labels, ST-0, resource tuning or a communication reward."
        ),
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
            "# COMM-C6 role-neutral direct runtime prerequisite\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n"
            f"- seeds: `{result['passed_seed_count']}/{result['seed_count']}`\n"
            "- target selection: `fixed-first-sampled-partner-v1` (not subject-owned)\n",
            encoding="utf-8",
        )
    print(json.dumps({
        "passed": result["passed"],
        "status": result["status"],
        "assessment_sha256": result["assessment_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
