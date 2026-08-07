"""Formal assessment for C3 role-neutral Subject Graph signal projection."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_communication_sender_c3 import (
    CONDITIONS,
    SCHEMA,
    SEEDS,
    SAFE_ENERGY_PER_COST_UNIT,
)
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-communication-sender-c3-assessment-v1"
ENERGY_TOL = 3.0e-7


def _public_equal(left: list[dict[str, Any]], right: list[dict[str, Any]]) -> bool:
    if len(left) != len(right):
        return False
    for a, b in zip(left, right, strict=True):
        if a["channel"] != b["channel"] or a["emitter"] != b["emitter"] or a["cell_ids"] != b["cell_ids"]:
            return False
        if not np.array_equal(np.asarray(a["strengths"], dtype=np.float32), np.asarray(b["strengths"], dtype=np.float32)):
            return False
    return True


def assess(study_report: str | Path) -> dict[str, Any]:
    path = Path(study_report).resolve()
    study = json.loads(path.read_text(encoding="utf-8"))
    if study.get("schema") != SCHEMA:
        raise ValueError("unsupported C3 study schema")
    unsigned = dict(study)
    recorded = unsigned.pop("study_sha256")
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("C3 study checksum mismatch")
    p = study["parameters"]
    pairs = int(p["pairs"])
    expected_content = float(p["thought_value"])
    expected_cost_units = int(p["active_path_cost_units"])
    expected_energy = expected_cost_units * float(p["energy_per_cost_unit"])

    per_seed = []
    for seed_record in study["records"]:
        seed = int(seed_record["seed"])
        if seed not in SEEDS:
            raise ValueError("unexpected C3 seed")
        content = seed_record["conditions"]["thought-content-projection"]
        zero = seed_record["conditions"]["zero-content-equal-cost"]
        disabled = seed_record["conditions"]["projection-disabled-legacy"]
        root_recall_exact = content["root_event_ids"] == content["recalled_event_ids"]
        node_content_exact = np.allclose(np.asarray(content["node_state"]), expected_content)
        ports = np.asarray(content["signal_ports"], dtype=np.int32)
        projected = np.asarray(content["projection"]["carriers"], dtype=np.float64)
        expected_carriers = np.zeros((pairs, 3), dtype=np.float64)
        expected_carriers[np.arange(pairs), ports] = expected_content
        projection_exact = bool(np.allclose(projected, expected_carriers))
        pending_exact = bool(np.allclose(np.asarray(content["pending_direct"]["payloads"]), expected_carriers))
        receiver = content["receiver_events"]
        receiver_exact = bool(
            int(receiver["size"]) == pairs
            and np.allclose(np.asarray(receiver["carrier_values"]), expected_carriers)
            and receiver["source_ids"] == content["pending_direct"]["source_ids"]
            and receiver["receiver_ids"] == content["pending_direct"]["receiver_ids"]
            and all(int(tick) == 0 for tick in receiver["emit_ticks"])
            and all(int(tick) == 0 for tick in receiver["scheduled_receive_ticks"])
            and int(receiver["receive_tick"]) == 2
        )
        content_cost = np.asarray(content["projection"]["cost_units"], dtype=np.int64)
        zero_cost = np.asarray(zero["projection"]["cost_units"], dtype=np.int64)
        content_energy = np.asarray(content["projection"]["physical_energy"], dtype=np.float64)
        zero_energy = np.asarray(zero["projection"]["physical_energy"], dtype=np.float64)
        equal_cost = bool(
            np.array_equal(content_cost, zero_cost)
            and np.all(content_cost == expected_cost_units)
            and np.array_equal(content_energy, zero_energy)
            and np.allclose(content_energy, expected_energy)
        )
        zero_content_exact = bool(
            np.allclose(np.asarray(zero["node_state"]), 0.0)
            and np.allclose(np.asarray(zero["projection"]["carriers"]), 0.0)
            and np.allclose(np.asarray(zero["pending_direct"]["payloads"]), 0.0)
        )
        disabled_zero_projection = bool(
            disabled["projection"] is None
            and int(disabled["signal_projection_accounting"]["projection_calls"]) == 0
            and float(disabled["signal_projection_accounting"]["physical_energy"]) == 0.0
        )
        public_unchanged = _public_equal(content["public_plan"], zero["public_plan"]) and _public_equal(content["public_plan"], disabled["public_plan"])
        energy_before = np.asarray(content["energy_before"], dtype=np.float64)
        energy_after = np.asarray(content["energy_after"], dtype=np.float64)
        actual_extra = energy_before - energy_after - float(content["base_signal_cost_per_sender"])
        energy_reconstructed = bool(np.allclose(actual_extra, expected_energy, atol=ENERGY_TOL))
        inheritance = seed_record["inheritance_probe"]
        inheritance_exact = inheritance["parent_ports"] == inheritance["child_ports"]
        child_gates = np.asarray(inheritance["child_gates"], dtype=np.float64)
        parent_gates = np.asarray(inheritance["parent_gates"], dtype=np.float64)
        bounded_mutation = bool(
            np.all(child_gates >= -2.0)
            and np.all(child_gates <= 2.0)
            and not np.array_equal(child_gates, parent_gates)
            and int(inheritance["accounting"]["inherited_births"]) == 3
            and int(inheritance["accounting"]["mutated_births"]) == 3
            and int(inheritance["accounting"]["port_mutations"]) == 0
            and int(inheritance["accounting"]["gate_mutations"]) == 3
        )
        gates = {
            "root_recall_exact": root_recall_exact,
            "node_content_exact": node_content_exact,
            "projection_exact": projection_exact,
            "pending_transport_payload_exact": pending_exact,
            "receiver_neutral_carrier_exact": receiver_exact,
            "zero_content_equal_cost": equal_cost,
            "zero_content_projection_exact": zero_content_exact,
            "disabled_projection_zero_extra_cost": disabled_zero_projection,
            "public_signal_plan_unchanged": public_unchanged,
            "physical_energy_reconstructed": energy_reconstructed,
            "projection_structure_inherited": inheritance_exact,
            "projection_gate_mutation_bounded": bounded_mutation,
        }
        per_seed.append({"seed": seed, "passed": all(gates.values()), "gates": gates})

    seed_passed = sum(int(item["passed"]) for item in per_seed)
    study_contract = bool(
        study["carrier_coordinates_semantically_unowned"]
        and not study["public_environment_signal_field_changed"]
        and not study["subject_vm_input_port_schema_changed"]
        and not study["structured_ingress_enabled"]
        and not study["communication_factorial_run"]
        and not study["language_or_value_claim_authorized"]
    )
    passed = seed_passed == len(SEEDS) and study_contract
    result = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": (
            "qualified-c3-role-neutral-subject-graph-signal-projection-and-physical-cost"
            if passed
            else "c3-role-neutral-subject-graph-signal-projection-not-qualified"
        ),
        "study_sha256": recorded,
        "seed_count": len(SEEDS),
        "passed_seed_count": seed_passed,
        "pairs_per_seed": pairs,
        "physical_cost_contract": {
            "active_path_cost_units": expected_cost_units,
            "energy_per_cost_unit": float(p["energy_per_cost_unit"]),
            "cost_content_independent": all(item["gates"]["zero_content_equal_cost"] for item in per_seed),
            "energy_reconstruction_exact": all(item["gates"]["physical_energy_reconstructed"] for item in per_seed),
        },
        "transport_contract": {
            "thought_event_recall_to_node_state_exact": all(item["gates"]["root_recall_exact"] and item["gates"]["node_content_exact"] for item in per_seed),
            "node_state_to_carrier_exact": all(item["gates"]["projection_exact"] for item in per_seed),
            "physical_pending_payload_exact": all(item["gates"]["pending_transport_payload_exact"] for item in per_seed),
            "c1_neutral_receiver_carrier_exact": all(item["gates"]["receiver_neutral_carrier_exact"] for item in per_seed),
            "public_signal_field_unchanged": all(item["gates"]["public_signal_plan_unchanged"] for item in per_seed),
        },
        "evolution_contract": {
            "structure_inherited": all(item["gates"]["projection_structure_inherited"] for item in per_seed),
            "bounded_gate_mutation": all(item["gates"]["projection_gate_mutation_bounded"] for item in per_seed),
            "carrier_port_semantics_preassigned": False,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "Subject Graph node state reached through the ordinary ThoughtEvent recall path can drive a bounded role-neutral direct SignalEvent carrier projection",
            "projection structure is heritable and its gate admits bounded deterministic mutation",
            "projection physical cost is reconstructable and independent of carrier content under the controlled panel",
            "the existing public three-channel environmental signal plan remains unchanged",
        ],
        "forbidden_claims": [
            "communication improves ecological performance",
            "carrier coordinates have designer semantics or constitute language",
            "structured sensory ingress or ST-0 is implemented",
            "sender projection is optimized, selected, or naturally useful",
            "communication factorial is qualified",
        ],
        "communication_factorial_authorized": passed,
        "structured_ingress_authorized": False,
        "language_claim_authorized": False,
        "next_stage": (
            "C4 preregister a communication factorial separating internal thought continuity, sender projection, transport and receiver availability."
            if passed
            else "Do not run C4; repair the failed C3 mechanism gate without semantic carrier labels or outcome-driven cost tuning."
        ),
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report)
    _write_json(Path(args.output), result)
    if args.summary_output:
        Path(args.summary_output).write_text(
            "# COMM-C3 sender projection qualification\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n"
            f"- seeds: `{result['passed_seed_count']}/{result['seed_count']}`\n",
            encoding="utf-8",
        )
    print(json.dumps({
        "passed": result["passed"],
        "status": result["status"],
        "assessment_sha256": result["assessment_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
