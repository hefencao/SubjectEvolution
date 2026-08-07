"""Assess COMM-C7 role-neutral Subject-Graph receiver target ownership."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_communication_target_c7 import SEEDS, STUDY_SCHEMA, _load_target
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-communication-target-c7-assessment-v1"
ENERGY_TOL = 3.0e-7


def assess(study_report: str | Path, target: str | Path) -> dict[str, Any]:
    study = json.loads(Path(study_report).resolve().read_text(encoding="utf-8"))
    registered = _load_target(target)
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported C7 study schema")
    unsigned = dict(study)
    study_sha = str(unsigned.pop("study_sha256", ""))
    if study_sha != _canonical_sha256(unsigned):
        raise ValueError("C7 study checksum mismatch")
    if study.get("target_registry_sha256") != registered["registry_sha256"]:
        raise ValueError("C7 study/target identity mismatch")
    if tuple(int(v) for v in study["parameters"]["seeds"]) != SEEDS:
        raise ValueError("C7 study seed panel changed")

    per_seed = []
    for item, inheritance in zip(study["records"], study["inheritance_records"], strict=True):
        desired = np.asarray(item["desired_slots"], dtype=np.int32)
        selected_slots = np.asarray(item["selected_slots"], dtype=np.int32)
        selected_targets = np.asarray(item["selected_targets"], dtype=np.int32)
        expected_targets = np.asarray(item["expected_targets"], dtype=np.int32)
        fixed = np.asarray(item["fixed_first_targets"], dtype=np.int32)
        pending_ids = np.asarray(item["pending_receiver_ids"], dtype=np.uint64)
        expected_ids = np.asarray(item["expected_receiver_ids"], dtype=np.uint64)
        replacement_slots = np.asarray(item["replacement_selected_slots"], dtype=np.int32)
        base = np.asarray(item["base_signal_cost"], dtype=np.float64)
        carrier = np.asarray(item["carrier_projection_energy"], dtype=np.float64)
        target_energy = np.asarray(item["target_projection_energy"], dtype=np.float64)
        debit = np.asarray(item["actual_energy_debit"], dtype=np.float64)
        gates = {
            "slot_selection_exact": bool(np.array_equal(selected_slots, desired)),
            "runtime_target_exact": bool(np.array_equal(selected_targets, expected_targets)),
            "receiver_transport_uses_subject_selected_target": bool(np.array_equal(pending_ids, expected_ids)),
            "not_fixed_first_when_projection_requests_other_slot": bool(
                np.any(desired != 0) and np.any(selected_targets != fixed)
            ),
            "candidate_identity_replacement_preserves_slot_choice": bool(np.array_equal(replacement_slots, desired)),
            "public_semantic_plan_absent": int(item["public_plan_batch_count"]) == 0,
            "all_direct_messages_emitted": int(item["direct_message_count"]) == len(desired),
            "target_projection_one_active_path": bool(np.all(np.asarray(item["target_projection_active_paths"]) == 1)),
            "target_projection_cost_exact": bool(np.all(np.asarray(item["target_projection_cost_units"]) == 1)),
            "physical_energy_reconstructed": bool(np.allclose(debit, base + carrier + target_energy, atol=ENERGY_TOL)),
        }
        inheritance_ok = bool(
            inheritance["ports_in_bounds_or_disabled"]
            and inheritance["gates_in_bounds"]
            and int(inheritance["accounting"]["inherited_births"]) == len(desired)
            and int(inheritance["accounting"]["mutated_births"]) > 0
            and int(inheritance["accounting"]["port_mutations"]) > 0
        )
        per_seed.append({
            "seed": int(item["seed"]),
            "passed": bool(all(gates.values()) and inheritance_ok),
            "gates": gates,
            "inheritance_mutation_qualified": inheritance_ok,
            "port_changed_count": int(inheritance["port_changed_count"]),
        })

    boundary = bool(
        not study["candidate_discovery_changed"]
        and not study["partner_sample_count_changed"]
        and not study["carrier_projection_changed"]
        and not study["subject_vm_input_port_schema_changed"]
        and not study["structured_sensory_ingress_enabled"]
        and not study["semantic_target_roles_added"]
        and not study["c5r_observations_used_for_c7_pass_fail"]
        and not study["evolved_communication_claim_authorized"]
    )
    passed_seed_count = sum(int(x["passed"]) for x in per_seed)
    passed = bool(passed_seed_count == len(SEEDS) and boundary)
    result = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": "qualified-c7-subject-owned-role-neutral-receiver-target-selection" if passed else "communication-c7-target-selection-not-qualified",
        "target_registry_sha256": registered["registry_sha256"],
        "study_sha256": study_sha,
        "seed_count": len(SEEDS),
        "passed_seed_count": passed_seed_count,
        "per_seed": per_seed,
        "ownership_contract": {
            "candidate_discovery_owner": "existing sampled partner mechanism; unchanged",
            "candidate_slot_score_owner": "heritable Subject Graph target projection",
            "receiver_target_selection_subject_owned": passed,
            "carrier_projection_independent_from_target_projection": True,
            "semantic_target_roles_added": False,
            "physical_target_projection_cost_qualified": passed,
        },
        "c5r_boundary": {
            "independent_fixed_instrument_ecological_replication_qualified": True,
            "c5r_observations_used_for_c7_pass_fail": False,
        },
        "backend_boundary": {
            "cpu_subject_vm_action_path_qualified": passed,
            "gpu_subject_vm_action_path_qualified": False,
        },
        "authorized_claims": [
            "Subject Graph state can independently select among already-sampled role-neutral partner slots and control the physical direct-message receiver",
            "the target projection structure is heritable and boundedly mutable and pays an explicit content-independent physical cost",
            "candidate identity replacement does not change the graph-selected slot, so the projection is not an entity-ID lookup",
        ],
        "forbidden_claims": [
            "partner candidate discovery itself is subject-owned",
            "communication behavior has been ecologically selected or evolved",
            "language has evolved",
            "communication improves general fitness or is naturally selected",
            "ST-0 or structured sensory ingress is implemented",
            "the GPU Subject-VM action path is qualified by C7",
        ],
        "evolved_communication_ecological_experiment_authorized": passed,
        "next_stage": (
            "Preregister an evolved-signaling ecological experiment that removes study-assigned sender/receiver roles and measures whether SIGNAL emission, role-neutral carrier content and subject-owned receiver targeting persist under ordinary birth/death selection; do not introduce a communication reward or semantic labels."
            if passed
            else "Repair the C7 addressing prerequisite without changing candidate discovery, carrier semantics, C5R evidence or ecological resources."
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
            "# COMM-C7 subject-owned receiver target selection\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n"
            f"- seeds: `{result['passed_seed_count']}/{result['seed_count']}`\n",
            encoding="utf-8",
        )
    print(json.dumps({"passed": result["passed"], "status": result["status"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
