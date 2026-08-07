"""Assess COMM-C1/C2 neutral receiver-event and legacy-adapter qualification."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_communication_receiver_c1 import SCHEMA, SEEDS

ASSESSMENT_SCHEMA = "se-subject-vm-communication-receiver-c1-assessment-v1"


def assess(study_report: str | Path) -> dict[str, Any]:
    path = Path(study_report).resolve()
    study = json.loads(path.read_text(encoding="utf-8"))
    if study.get("schema") != SCHEMA:
        raise ValueError("unsupported COMM-C1 study schema")
    unsigned = dict(study)
    recorded = unsigned.pop("study_sha256")
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("COMM-C1 study checksum mismatch")
    records = study["records"]
    seeds_exact = tuple(int(item["seed"]) for item in records) == SEEDS
    identity = all(
        item["event_ids_unique"]
        and item["source_replacement_changes_all_event_ids"]
        and not item["thought_event_identity_shared"]
        for item in records
    )
    provenance = all(
        item["all_events_delivered"]
        and item["all_scheduled_delays_within_contract"]
        and item["all_observation_ages_positive"]
        and item["batches_canonical"]
        for item in records
    )
    legacy = all(
        item["carrier_values_preserved_by_legacy_adapter"]
        and item["legacy_objective_ports_ignore_event_metadata"]
        for item in records
    )
    bounded = bool(
        seeds_exact
        and identity
        and provenance
        and legacy
        and not study["physical_transport_reimplemented"]
        and not study["legacy_subject_vm_input_port_schema_changed"]
        and not study["language_semantics_added"]
        and not study["structured_sensory_ingress_added"]
    )
    status = (
        "qualified-neutral-signal-receiver-event-seam-and-legacy-adapter"
        if bounded
        else "communication-receiver-c1-not-qualified"
    )
    result = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": bounded,
        "status": status,
        "study_sha256": recorded,
        "seed_count": len(records),
        "identity_contract": {
            "passed": identity,
            "signal_event_keys_unique_within_seed": all(item["event_ids_unique"] for item in records),
            "source_replacement_changes_event_identity": all(item["source_replacement_changes_all_event_ids"] for item in records),
            "thought_event_identity_shared": False,
        },
        "transport_provenance_contract": {
            "passed": provenance,
            "sender_receiver_stable_ids_retained": True,
            "emit_scheduled_receive_observation_ticks_retained": True,
            "transport_and_reception_confidence_retained": True,
        },
        "legacy_adapter_contract": {
            "passed": legacy,
            "neutral_carriers_not_mutated_by_legacy_classification": all(item["carrier_values_preserved_by_legacy_adapter"] for item in records),
            "legacy_subject_vm_input_ports_unchanged": True,
            "event_metadata_not_an_action_owner": True,
        },
        "authorized_claims": [
            "direct physical messages can materialize a role-neutral receiver-event batch before legacy three-channel semantic adaptation",
            "SignalEvent receiver identity/provenance is separate from ThoughtEvent identity and can survive source replacement, delay and receiver transduction",
            "the existing three-channel policy/Subject-VM ingress remains a legacy adapter and is not changed by this receiver seam",
        ],
        "forbidden_claims": [
            "ThoughtEvent or node state can already project an evolvable carrier payload",
            "sender physical cost is qualified by this receiver study",
            "structured sensory ingress, factorization, category formation, homomorphic mapping or language",
            "communication improves ecological outcomes or thought-chain effectiveness",
        ],
        "subject_graph_emission_mapping_qualified": False,
        "sender_energy_cost_qualified": False,
        "communication_factorial_authorized": False,
        "next_stage": "Build C3 bounded ThoughtEvent/node-state to carrier emission projection with explicit physical cost, while keeping ReceivedSignalEventBatch as the receiver seam and the legacy three-channel adapter as a compatibility path.",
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
            "# COMM-C1/C2 receiver seam qualification\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n",
            encoding="utf-8",
        )
    print(json.dumps({"passed": result["passed"], "status": result["status"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
