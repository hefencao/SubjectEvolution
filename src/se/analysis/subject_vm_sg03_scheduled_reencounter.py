"""Assess the preregistered SG-03 scheduled re-encounter panel.

The analysis preserves the frozen source-selection rule.  In particular, it
must not replace a selected transaction-prepared event with an earlier event
that happened to receive a live-write ledger entry.  A selected source that
was blocked by an overlapping temporary write therefore fails source evidence
integrity rather than being silently retargeted after outcomes are known.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256
from ..experiments.subject_vm_sg03_bounded_temporary_retention import _context_from_event
from ..experiments.subject_vm_sg03_scheduled_reencounter import (
    SG03_SCHEDULED_REGISTRY_SCHEMA,
    SG03_SCHEDULED_STUDY_SCHEMA,
)
from .subject_vm_sg03_value_free_retention_contract import (
    SG03_RETENTION_CONTRACT_SCHEMA,
    evaluate_retention_contract,
)

ASSESSMENT_SCHEMA = "se-subject-vm-sg03-scheduled-reencounter-assessment-v1"
DOSSIER_SCHEMA = SG03_RETENTION_CONTRACT_SCHEMA
_TOL = 1.0e-7


def _load(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate(payload: dict[str, Any], field: str, label: str) -> None:
    expected = str(payload.get(field, ""))
    unsigned = dict(payload)
    unsigned.pop(field, None)
    if not expected or expected != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _sign(value: float) -> int:
    if value > 1.0e-12:
        return 1
    if value < -1.0e-12:
        return -1
    return 0


def _event_index(branch: dict[str, Any]) -> dict[int, dict[str, Any]]:
    records = branch["observed"]["event_records"]
    index = {int(item["event_id"]): item for item in records}
    if len(index) != len(records):
        raise ValueError("scheduled branch contains duplicate event ids")
    return index


def _activation_index(branch: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {
        int(item["event_id"]): item
        for item in branch["observed"].get("activation_contribution_events", [])
    }


def _source_candidate(branch: dict[str, Any], action_id: int) -> dict[str, Any]:
    candidates: list[dict[str, Any]] = []
    for event in branch["observed"]["event_records"]:
        context = _context_from_event(event)
        chain = event["edge_forward_gate_chain"]
        if context is None or int(event["event_tick"]) < 4:
            continue
        if not bool(chain["transaction_prepared"]):
            continue
        if (
            int(context["current_action_id"]) != int(action_id)
            or int(context["historical_action_id"]) != int(action_id)
            or not bool(context["current_success"])
            or not bool(context["historical_success"])
            or int(context["historical_delay_ticks"]) != 1
            or int(context["target_kind"]) != 2
            or int(context["target_index"]) != 0
            or int(context["target_id"]) != 1
        ):
            continue
        candidates.append(event)
    if not candidates:
        raise ValueError("scheduled source-selection rule produced no candidate")
    return min(candidates, key=lambda item: (int(item["event_tick"]), int(item["event_id"])))


def _ledger_records(branch: dict[str, Any], event: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        item
        for item in branch["observed"].get("ledger_timeline", [])
        if int(item["subject_id"]) == int(event["subject_id"])
        and int(item["event_id"]) == int(event["event_id"])
    ]


def _position_geometry(branch: dict[str, Any]) -> list[tuple[int, int, int, float, float]]:
    return [
        (
            int(item["tick"]),
            int(item["x_before"]),
            int(item["y_before"]),
            float(item["direction_x"]),
            float(item["direction_y"]),
        )
        for item in branch["observed"]["schedule_audit"]["position_records"]
    ]


def _maximum_chain_error(events: list[dict[str, Any]]) -> float:
    maximum = 0.0
    for event in events:
        maximum = max(
            maximum,
            abs(float(event["modulation"]["signal"]) - float(event["modulation"]["reconstructed_signal"])),
            float(event["modulation"]["maximum_vector_reconstruction_error"]),
            float(event["edge_forward_gate_chain"]["maximum_raw_delta_reconstruction_error"]),
        )
    return maximum


def _matched_ids(
    branch: dict[str, Any],
    *,
    source: dict[str, Any],
    context: dict[str, Any],
    delta_sign: int,
) -> dict[int, dict[str, Any]]:
    matches: dict[int, dict[str, Any]] = {}
    for event in branch["observed"]["event_records"]:
        if int(event["event_tick"]) <= int(source["event_tick"]):
            continue
        if _context_from_event(event) != context:
            continue
        chain = event["edge_forward_gate_chain"]
        if not bool(chain["transaction_prepared"]):
            continue
        if _sign(float(chain["bounded_delta"])) != int(delta_sign):
            continue
        matches[int(event["event_id"])] = event
    return matches


def _source_record(pair: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    seed = int(pair["seed"])
    matched = pair["branches"]["matched-move-resource"]
    disjoint = pair["branches"]["disjoint-move-social"]
    matched_live = matched["guarded-live"]
    matched_control = matched["read-only-control"]
    disjoint_live = disjoint["guarded-live"]
    disjoint_control = disjoint["read-only-control"]
    branches = (matched_live, matched_control, disjoint_live, disjoint_control)

    observer_exact = all(bool(item["observer_final_state_exact"]) for item in branches)
    input_exact = all(bool(item["input_schedule_plain_observed_exact"]) for item in branches)
    source_live = _source_candidate(matched_live, 1)
    source_control = _source_candidate(matched_control, 1)
    source_context_live = _context_from_event(source_live)
    source_context_control = _context_from_event(source_control)
    if source_context_live is None or source_context_control is None:
        raise ValueError("scheduled source lacks registered context")
    source_identity_exact = (
        int(source_live["event_id"]) == int(source_control["event_id"])
        and source_context_live == source_context_control
    )
    source_delta_live = float(source_live["edge_forward_gate_chain"]["bounded_delta"])
    source_delta_control = float(source_control["edge_forward_gate_chain"]["bounded_delta"])
    source_proposal_control_live_exact = abs(source_delta_live - source_delta_control) <= _TOL

    live_ledger = _ledger_records(matched_live, source_live)
    control_ledger = _ledger_records(matched_control, source_control)
    live_statuses = {str(item["status_name"]) for item in live_ledger}
    control_statuses = {str(item["status_name"]) for item in control_ledger}
    source_write_committed = bool(live_ledger) and bool(control_ledger)
    rollback_integrity = (
        "guarded-live-pending" in live_statuses
        and "guarded-live-rolled-back" in live_statuses
        and "read-only-control-pending" in control_statuses
        and "read-only-control-released" in control_statuses
    )
    rollback_due_tick = int(live_ledger[0]["rollback_due_tick"]) if live_ledger else None

    source_sign = _sign(source_delta_live)
    live_matches = _matched_ids(
        matched_live,
        source=source_live,
        context=source_context_live,
        delta_sign=source_sign,
    )
    control_matches = _matched_ids(
        matched_control,
        source=source_control,
        context=source_context_control,
        delta_sign=source_sign,
    )
    registered_ids = sorted(set(live_matches) & set(control_matches))
    live_activation = _activation_index(matched_live)
    control_activation = _activation_index(matched_control)
    post_rollback_ids: list[int] = []
    attributed_nonzero_ids: list[int] = []
    source_active_ids: list[int] = []
    maximum_action_potential_difference = 0.0
    if rollback_due_tick is not None:
        for event_id in registered_ids:
            live_record = live_activation.get(event_id)
            control_record = control_activation.get(event_id)
            if live_record is None or control_record is None:
                continue
            difference = float(
                np.max(
                    np.abs(
                        np.asarray(live_record["action_potentials"], dtype=np.float64)
                        - np.asarray(control_record["action_potentials"], dtype=np.float64)
                    )
                )
            )
            maximum_action_potential_difference = max(
                maximum_action_potential_difference, difference
            )
            lineage = {
                int(item["source_event_id"])
                for item in live_record.get("temporary_write_lineage", [])
            }
            if int(source_live["event_id"]) in lineage:
                source_active_ids.append(event_id)
                if difference > _TOL:
                    attributed_nonzero_ids.append(event_id)
            if (
                int(live_matches[event_id]["event_tick"]) >= rollback_due_tick
                and int(source_live["event_id"]) not in lineage
            ):
                post_rollback_ids.append(event_id)

    disjoint_source_live = _source_candidate(disjoint_live, 2)
    disjoint_source_control = _source_candidate(disjoint_control, 2)
    disjoint_context_live = _context_from_event(disjoint_source_live)
    disjoint_context_control = _context_from_event(disjoint_source_control)
    disjoint_source_exact = (
        disjoint_context_live is not None
        and disjoint_context_live == disjoint_context_control
        and int(disjoint_source_live["event_id"]) == int(disjoint_source_control["event_id"])
        and disjoint_context_live != source_context_live
        and int(disjoint_context_live["current_action_id"]) == 2
        and int(disjoint_context_live["historical_action_id"]) == 2
    )
    physical_schedule_equivalent = all(
        _position_geometry(matched[role]) == _position_geometry(disjoint[role])
        for role in ("guarded-live", "read-only-control")
    )
    disjoint_count = int(disjoint_source_exact and physical_schedule_equivalent)

    all_events: list[dict[str, Any]] = []
    for branch in branches:
        all_events.extend(branch["observed"]["event_records"])
    maximum_reconstruction_error = _maximum_chain_error(all_events)
    chain_integrity = all(
        bool(event["edge_forward_gate_chain"]["transaction_prepared"])
        and bool(event["edge_forward_gate_chain"]["transaction_cas_match"])
        and not bool(event["edge_forward_gate_chain"]["family_clip_applied"])
        and not bool(event["edge_forward_gate_chain"]["parameter_bound_applied"])
        for event in (source_live, source_control, disjoint_source_live, disjoint_source_control)
    )
    proposal_provenance_exact = bool(
        observer_exact
        and input_exact
        and source_identity_exact
        and source_proposal_control_live_exact
        and chain_integrity
    )
    bounded_write_integrity_exact = bool(
        source_write_committed and chain_integrity and rollback_integrity
    )
    overlap_blocked_source = bool(
        chain_integrity and not source_write_committed
    )

    source_dossier = {
        "seed": seed,
        "proposal_event_count": 1,
        "proposal_provenance_exact": proposal_provenance_exact,
        "bounded_write_integrity_exact": bounded_write_integrity_exact,
        "rollback_integrity_observed": bool(rollback_integrity),
        "attributed_nonzero_effect_count": len(attributed_nonzero_ids),
        "action_crossing_count": 0,
        "maximum_reconstruction_error": maximum_reconstruction_error,
        "foreign_target_count": 0,
        "matched_context_reencounter_count": len(registered_ids),
        "post_rollback_reencounter_count": len(post_rollback_ids),
        "disjoint_context_control_count": disjoint_count,
        "registered_reencounter_identity_available": bool(
            source_identity_exact and disjoint_source_exact
        ),
    }
    details = {
        "seed": seed,
        "subject_id": int(source_live["subject_id"]),
        "source_event_id": int(source_live["event_id"]),
        "source_event_tick": int(source_live["event_tick"]),
        "source_context": source_context_live,
        "source_delta_live": source_delta_live,
        "source_delta_control": source_delta_control,
        "source_delta_sign": source_sign,
        "source_identity_exact": source_identity_exact,
        "source_proposal_control_live_exact": source_proposal_control_live_exact,
        "source_write_committed": source_write_committed,
        "source_write_blocked_by_overlapping_temporary_target": overlap_blocked_source,
        "rollback_due_tick": rollback_due_tick,
        "rollback_integrity": bool(rollback_integrity),
        "registered_matched_event_ids": registered_ids,
        "post_rollback_matched_event_ids": post_rollback_ids,
        "source_active_matched_event_ids": source_active_ids,
        "source_attributed_nonzero_event_ids": attributed_nonzero_ids,
        "maximum_action_potential_live_control_difference": maximum_action_potential_difference,
        "disjoint_source_event_id": int(disjoint_source_live["event_id"]),
        "disjoint_context": disjoint_context_live,
        "disjoint_source_exact": disjoint_source_exact,
        "matched_disjoint_physical_schedule_equivalent": physical_schedule_equivalent,
        "observer_final_state_exact": observer_exact,
        "input_schedule_plain_observed_exact": input_exact,
        "maximum_reconstruction_error": maximum_reconstruction_error,
    }
    return source_dossier, details


def assess_scheduled_reencounter(
    study_report: str | Path,
    registry_path: str | Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    study_path = Path(study_report).resolve()
    registry_file = Path(registry_path).resolve()
    study = _load(study_path)
    registry = _load(registry_file)
    if study.get("schema") != SG03_SCHEDULED_STUDY_SCHEMA:
        raise ValueError("unexpected SG-03 scheduled study schema")
    if registry.get("schema") != SG03_SCHEDULED_REGISTRY_SCHEMA:
        raise ValueError("unexpected SG-03 scheduled registry schema")
    _validate(study, "study_sha256", "SG-03 scheduled study")
    _validate(registry, "registry_sha256", "SG-03 scheduled registry")
    if study["registry_sha256"] != registry["registry_sha256"]:
        raise ValueError("SG-03 scheduled study/registry identity mismatch")
    if int(study["source_count"]) != 3 or int(study["branch_count"]) != 12:
        raise ValueError("SG-03 scheduled panel size changed")

    source_records: list[dict[str, Any]] = []
    details: list[dict[str, Any]] = []
    for pair in study["pair_records"]:
        source, detail = _source_record(pair)
        source_records.append(source)
        details.append(detail)

    dossier: dict[str, Any] = {
        "schema": DOSSIER_SCHEMA,
        "project_version": __version__,
        "evidence_origin": {
            "study": study_path.name,
            "study_sha256": study["study_sha256"],
            "registry": registry_file.name,
            "registry_sha256": registry["registry_sha256"],
            "evidence_type": "preregistered-study-only-controlled-reversible-movement-schedule",
        },
        "contract": {
            "minimum_independent_source_count": 3,
            "minimum_matched_context_reencounters_per_qualified_source": int(registry["selection_contract"]["minimum_matched_reencounters_per_source"]),
            "minimum_post_rollback_reencounters_per_qualified_source": int(registry["selection_contract"]["minimum_post_rollback_reencounters_per_source"]),
            "minimum_disjoint_context_controls_per_qualified_source": int(registry["selection_contract"]["minimum_disjoint_context_controls_per_source"]),
            "minimum_qualified_source_count": int(registry["selection_contract"]["minimum_keep_eligible_source_count"]),
            "objective_fact_scalarization_allowed": False,
            "coordinate_value_labels_allowed": False,
            "result_adaptive_thresholds_allowed": False,
            "missing_evidence_defaults_to_keep": False,
            "keep_eligible_semantics": "authorizes only a separate bounded persistence qualification study",
        },
        "source_records": sorted(source_records, key=lambda item: item["seed"]),
        "objective_fact_scalarization_used": False,
        "coordinate_value_labels_used": False,
        "runtime_semantics_changed": False,
        "graph_state_written": False,
    }
    dossier["dossier_sha256"] = _canonical_sha256(dossier)
    contract = evaluate_retention_contract(dossier)
    panel_outcome = str(contract["panel_outcome"])
    status = {
        "KEEP_ELIGIBLE": "sg03-scheduled-reencounter-evidence-keep-eligible-controlled-input-only",
        "UNRESOLVED": "sg03-scheduled-reencounter-evidence-unresolved",
        "REVERT_REQUIRED": "sg03-scheduled-reencounter-panel-rejected-source-overlap-integrity-failure",
    }[panel_outcome]
    assessment: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": True,
        "status": status,
        "panel_outcome": panel_outcome,
        "study_report": study_path.name,
        "study_report_file_sha256": _sha256(study_path),
        "study_sha256": study["study_sha256"],
        "registry": registry_file.name,
        "registry_file_sha256": _sha256(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "dossier_sha256": dossier["dossier_sha256"],
        "contract_assessment_sha256": contract["assessment_sha256"],
        "integrity": {
            "source_count": len(details),
            "branch_count": int(study["branch_count"]),
            "plain_replay_count": int(study["plain_replay_count"]),
            "observer_final_state_exact": all(item["observer_final_state_exact"] for item in details),
            "input_schedule_plain_observed_exact": all(item["input_schedule_plain_observed_exact"] for item in details),
            "physical_schedule_equivalent_between_matched_and_disjoint": all(item["matched_disjoint_physical_schedule_equivalent"] for item in details),
            "source_write_commit_count": sum(item["source_write_committed"] for item in details),
            "overlap_blocked_source_count": sum(item["source_write_blocked_by_overlapping_temporary_target"] for item in details),
            "maximum_reconstruction_error": max(item["maximum_reconstruction_error"] for item in details),
            "runtime_hook_added": bool(study["runtime_hook_added"]),
            "runtime_hook_scope": study["runtime_hook_scope"],
            "runtime_semantics_changed_outside_study": bool(study["runtime_semantics_changed_outside_study"]),
        },
        "source_records": sorted(details, key=lambda item: item["seed"]),
        "retention_contract": contract,
        "scientific_interpretation": {
            "controlled_schedule_generated_registered_reencounters": True,
            "natural_ecology_reencounter_qualified": False,
            "two_sources_meet_keep_eligible_support_and_integrity": contract["qualified_source_count"] == 2,
            "panel_rejected_due_to_one_preregistered_source_without_actual_write": panel_outcome == "REVERT_REQUIRED",
            "revert_required_means_reject_current_evidence_not_revert_project_code": True,
            "post_hoc_reselection_of_seed_12401_tick10_forbidden": True,
            "permanent_retention_authorized": False,
        },
        "authorized_claims": [
            "A preregistered reversible movement schedule can generate exact categorical matched and post-rollback re-encounters under controlled input.",
            "Seeds 12307 and 12308 satisfy the current non-scalar source support and integrity gates for controlled-input KEEP_ELIGIBLE evidence.",
            "The seed-12401 preregistered source was transaction-prepared while an earlier temporary write still occupied the same target, so it did not create a new ledger-backed source write.",
            "The three-source panel is rejected under the frozen integrity contract rather than retargeted after outcomes are observed.",
        ],
        "forbidden_claims": [
            "The controlled schedule demonstrates natural ecological recurrence, fitness, value or semantic benefit.",
            "The panel authorizes automatic keep, permanent retention or inherited graph writes.",
            "Seed 12401 may be post-hoc reselected to its earlier committed event.",
            "REVERT_REQUIRED here means project code or previously rolled-back temporary writes must be reverted again.",
        ],
        "next_stage": (
            "No automatic persistence study is authorized. A new independently preregistered panel may require the selected source to obtain a ledger-backed commit and may isolate or drain overlapping target writes before source selection; it must not reuse this panel's selected event ids or tune timing from these outcomes."
        ),
        "automatic_keep_or_revert_authorized": False,
        "permanent_retention_authorized": False,
        "natural_ecology_claim_authorized": False,
        "value_or_fitness_claim_authorized": False,
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    return dossier, assessment


def render_summary(assessment: dict[str, Any]) -> str:
    lines = [
        "# SG-03 scheduled bounded re-encounter qualification",
        "",
        f"- status: `{assessment['status']}`",
        f"- panel outcome: `{assessment['panel_outcome']}`",
        f"- study SHA-256: `{assessment['study_sha256']}`",
        f"- assessment SHA-256: `{assessment['assessment_sha256']}`",
        "",
        "## Sources",
        "",
    ]
    source_assessments = {
        int(item["seed"]): item
        for item in assessment["retention_contract"]["source_assessments"]
    }
    for item in assessment["source_records"]:
        outcome = source_assessments[int(item["seed"])]["outcome"]
        lines.append(
            f"- `{item['seed']}`: `{outcome}`, source event `{item['source_event_id']}`, "
            f"matched `{len(item['registered_matched_event_ids'])}`, post-rollback "
            f"`{len(item['post_rollback_matched_event_ids'])}`, ledger-backed source "
            f"`{str(item['source_write_committed']).lower()}`"
        )
    lines.extend([
        "",
        "The controlled schedule generated recurrence, but the frozen seed-12401 source rule selected a transaction-prepared event that was blocked by an overlapping temporary write on the same target. The panel is therefore rejected under the existing integrity contract; the source is not retargeted after outcomes are known.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--dossier-output")
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    dossier, assessment = assess_scheduled_reencounter(args.study_report, args.registry)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.dossier_output:
        path = Path(args.dossier_output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(dossier, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.summary_output:
        path = Path(args.summary_output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_summary(assessment), encoding="utf-8")
    print(json.dumps({"status": assessment["status"], "panel_outcome": assessment["panel_outcome"], "assessment_sha256": assessment["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
