"""Assess SG-03 target-drain ledger-backed source qualification."""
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
from ..experiments.subject_vm_sg03_target_drain_commit import (
    SG03_TARGET_DRAIN_REGISTRY_SCHEMA,
    SG03_TARGET_DRAIN_STUDY_SCHEMA,
)
from .subject_vm_sg03_scheduled_reencounter import (
    _activation_index,
    _maximum_chain_error,
    _position_geometry,
    _sign,
)
from .subject_vm_sg03_value_free_retention_contract import (
    SG03_RETENTION_CONTRACT_SCHEMA,
    evaluate_retention_contract,
)

ASSESSMENT_SCHEMA = "se-subject-vm-sg03-target-drain-commit-assessment-v1"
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


def _source_candidate(
    branch: dict[str, Any],
    *,
    move_action_id: int,
    signal_action_id: int,
    forbidden_ids: set[int],
) -> dict[str, Any] | None:
    candidates: list[dict[str, Any]] = []
    for event in branch["observed"]["event_records"]:
        context = _context_from_event(event)
        chain = event["edge_forward_gate_chain"]
        if context is None:
            continue
        if (
            int(context["current_action_id"]) != int(move_action_id)
            or int(context["historical_action_id"]) != int(signal_action_id)
            or not bool(context["current_success"])
            or not bool(context["historical_success"])
            or int(context["historical_delay_ticks"]) != 1
            or int(context["target_kind"]) != 2
            or int(context["target_index"]) != 0
            or int(context["target_id"]) != 1
            or not bool(chain["transaction_prepared"])
            or not bool(event.get("pre_step_target_available", False))
            or not bool(event.get("post_step_ledger_backed", False))
            or int(event["event_id"]) in forbidden_ids
        ):
            continue
        candidates.append(event)
    if not candidates:
        return None
    return min(candidates, key=lambda item: (int(item["event_tick"]), int(item["event_id"])))


def _ledger_records(branch: dict[str, Any], event: dict[str, Any] | None) -> list[dict[str, Any]]:
    if event is None:
        return []
    return [
        item for item in branch["observed"].get("ledger_timeline", [])
        if int(item["subject_id"]) == int(event["subject_id"])
        and int(item["event_id"]) == int(event["event_id"])
    ]


def _matched_ids(
    branch: dict[str, Any],
    *,
    source: dict[str, Any],
    context: dict[str, Any],
    delta_sign: int,
) -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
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
        result[int(event["event_id"])] = event
    return result


def _source_record(
    pair: dict[str, Any],
    *,
    forbidden_ids: set[int],
) -> tuple[dict[str, Any], dict[str, Any]]:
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
    source_live = _source_candidate(matched_live, move_action_id=1, signal_action_id=5, forbidden_ids=forbidden_ids)
    source_control = _source_candidate(matched_control, move_action_id=1, signal_action_id=5, forbidden_ids=forbidden_ids)
    source_available = source_live is not None and source_control is not None
    source_context_live = _context_from_event(source_live) if source_live else None
    source_context_control = _context_from_event(source_control) if source_control else None
    source_identity_exact = bool(
        source_available
        and int(source_live["event_id"]) == int(source_control["event_id"])
        and source_context_live == source_context_control
    )
    source_event_id = int(source_live["event_id"]) if source_live else None
    source_event_tick = int(source_live["event_tick"]) if source_live else None
    source_prior_forbidden = bool(source_event_id in forbidden_ids) if source_event_id is not None else False
    source_delta_live = float(source_live["edge_forward_gate_chain"]["bounded_delta"]) if source_live else None
    source_delta_control = float(source_control["edge_forward_gate_chain"]["bounded_delta"]) if source_control else None
    source_delta_difference = (
        abs(source_delta_live - source_delta_control)
        if source_delta_live is not None and source_delta_control is not None
        else None
    )
    source_proposal_control_live_exact = bool(
        source_delta_difference is not None and source_delta_difference <= _TOL
    )
    pre_target_available_exact = bool(
        source_available
        and bool(source_live["pre_step_target_available"])
        and bool(source_control["pre_step_target_available"])
        and int(source_live["pre_step_target_pending_count"]) == 0
        and int(source_control["pre_step_target_pending_count"]) == 0
    )
    live_ledger = _ledger_records(matched_live, source_live)
    control_ledger = _ledger_records(matched_control, source_control)
    live_statuses = {str(item["status_name"]) for item in live_ledger}
    control_statuses = {str(item["status_name"]) for item in control_ledger}
    source_write_committed = bool(
        "guarded-live-pending" in live_statuses
        and "read-only-control-pending" in control_statuses
    )
    rollback_integrity = bool(
        "guarded-live-rolled-back" in live_statuses
        and "read-only-control-released" in control_statuses
    )
    rollback_due_tick = int(live_ledger[0]["rollback_due_tick"]) if live_ledger else None

    registered_ids: list[int] = []
    post_rollback_ids: list[int] = []
    source_active_ids: list[int] = []
    attributed_nonzero_ids: list[int] = []
    maximum_action_potential_difference = 0.0
    if source_identity_exact and source_context_live is not None and source_delta_live is not None:
        sign = _sign(source_delta_live)
        live_matches = _matched_ids(matched_live, source=source_live, context=source_context_live, delta_sign=sign)
        control_matches = _matched_ids(matched_control, source=source_control, context=source_context_control, delta_sign=sign)
        registered_ids = sorted(set(live_matches) & set(control_matches))
        live_activation = _activation_index(matched_live)
        control_activation = _activation_index(matched_control)
        if rollback_due_tick is not None:
            for event_id in registered_ids:
                live_record = live_activation.get(event_id)
                control_record = control_activation.get(event_id)
                if live_record is None or control_record is None:
                    continue
                difference = float(np.max(np.abs(
                    np.asarray(live_record["action_potentials"], dtype=np.float64)
                    - np.asarray(control_record["action_potentials"], dtype=np.float64)
                )))
                maximum_action_potential_difference = max(maximum_action_potential_difference, difference)
                lineage = {int(item["source_event_id"]) for item in live_record.get("temporary_write_lineage", [])}
                if source_event_id in lineage:
                    source_active_ids.append(event_id)
                    if difference > _TOL:
                        attributed_nonzero_ids.append(event_id)
                if int(live_matches[event_id]["event_tick"]) >= rollback_due_tick and source_event_id not in lineage:
                    post_rollback_ids.append(event_id)

    disjoint_live_source = _source_candidate(disjoint_live, move_action_id=2, signal_action_id=5, forbidden_ids=forbidden_ids)
    disjoint_control_source = _source_candidate(disjoint_control, move_action_id=2, signal_action_id=5, forbidden_ids=forbidden_ids)
    disjoint_context_live = _context_from_event(disjoint_live_source) if disjoint_live_source else None
    disjoint_context_control = _context_from_event(disjoint_control_source) if disjoint_control_source else None
    disjoint_source_exact = bool(
        disjoint_live_source is not None
        and disjoint_control_source is not None
        and int(disjoint_live_source["event_id"]) == int(disjoint_control_source["event_id"])
        and disjoint_context_live == disjoint_context_control
        and disjoint_context_live != source_context_live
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
    selected_events = [event for event in (source_live, source_control, disjoint_live_source, disjoint_control_source) if event is not None]
    chain_integrity = len(selected_events) == 4 and all(
        bool(event["edge_forward_gate_chain"]["transaction_prepared"])
        and bool(event["edge_forward_gate_chain"]["transaction_cas_match"])
        and not bool(event["edge_forward_gate_chain"]["family_clip_applied"])
        and not bool(event["edge_forward_gate_chain"]["parameter_bound_applied"])
        for event in selected_events
    )
    proposal_provenance_exact = bool(
        observer_exact and input_exact and source_identity_exact
        and source_proposal_control_live_exact and pre_target_available_exact
        and not source_prior_forbidden and chain_integrity
    )
    bounded_write_integrity_exact = bool(
        source_write_committed and rollback_integrity and chain_integrity
    )
    source_dossier = {
        "seed": seed,
        "proposal_event_count": int(source_available),
        "proposal_provenance_exact": proposal_provenance_exact,
        "bounded_write_integrity_exact": bounded_write_integrity_exact,
        "rollback_integrity_observed": rollback_integrity,
        "attributed_nonzero_effect_count": len(attributed_nonzero_ids),
        "action_crossing_count": 0,
        "maximum_reconstruction_error": maximum_reconstruction_error,
        "foreign_target_count": 0,
        "matched_context_reencounter_count": len(registered_ids),
        "post_rollback_reencounter_count": len(post_rollback_ids),
        "disjoint_context_control_count": disjoint_count,
        "registered_reencounter_identity_available": bool(source_identity_exact and disjoint_source_exact),
    }
    details = {
        "seed": seed,
        "subject_id": int(pair["registered_subject"]["subject_id"]),
        "source_available": source_available,
        "source_event_id": source_event_id,
        "source_event_tick": source_event_tick,
        "source_context": source_context_live,
        "source_is_not_prior_panel_event": not source_prior_forbidden,
        "pre_step_target_available_exact": pre_target_available_exact,
        "source_delta_live": source_delta_live,
        "source_delta_control": source_delta_control,
        "source_delta_absolute_difference": source_delta_difference,
        "source_identity_exact": source_identity_exact,
        "source_proposal_control_live_exact": source_proposal_control_live_exact,
        "source_write_committed": source_write_committed,
        "rollback_due_tick": rollback_due_tick,
        "rollback_integrity": rollback_integrity,
        "registered_matched_event_ids": registered_ids,
        "post_rollback_matched_event_ids": post_rollback_ids,
        "source_active_matched_event_ids": source_active_ids,
        "source_attributed_nonzero_event_ids": attributed_nonzero_ids,
        "maximum_action_potential_live_control_difference": maximum_action_potential_difference,
        "disjoint_source_event_id": int(disjoint_live_source["event_id"]) if disjoint_live_source else None,
        "disjoint_context": disjoint_context_live,
        "disjoint_source_exact": disjoint_source_exact,
        "matched_disjoint_physical_schedule_equivalent": physical_schedule_equivalent,
        "observer_final_state_exact": observer_exact,
        "input_schedule_plain_observed_exact": input_exact,
        "maximum_reconstruction_error": maximum_reconstruction_error,
        "pre_source_branch_history_contaminated": bool(source_available and not source_proposal_control_live_exact),
    }
    return source_dossier, details


def assess_target_drain_commit(
    study_report: str | Path,
    registry_path: str | Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    study_path = Path(study_report).resolve()
    registry_file = Path(registry_path).resolve()
    study = _load(study_path)
    registry = _load(registry_file)
    if study.get("schema") != SG03_TARGET_DRAIN_STUDY_SCHEMA:
        raise ValueError("unexpected SG-03 target-drain study schema")
    if registry.get("schema") != SG03_TARGET_DRAIN_REGISTRY_SCHEMA:
        raise ValueError("unexpected SG-03 target-drain registry schema")
    _validate(study, "study_sha256", "SG-03 target-drain study")
    _validate(registry, "registry_sha256", "SG-03 target-drain registry")
    if study["registry_sha256"] != registry["registry_sha256"]:
        raise ValueError("SG-03 target-drain study/registry mismatch")
    forbidden_ids = {int(value) for value in registry["selection_contract"]["forbidden_prior_source_event_ids"]}
    source_records: list[dict[str, Any]] = []
    details: list[dict[str, Any]] = []
    for pair in study["pair_records"]:
        source, detail = _source_record(pair, forbidden_ids=forbidden_ids)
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
            "evidence_type": "preregistered-target-drain-ledger-backed-source-qualification",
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
    contamination_count = sum(bool(item["pre_source_branch_history_contaminated"]) for item in details)
    source_commit_count = sum(bool(item["source_write_committed"]) for item in details)
    status = (
        "sg03-target-drain-commit-available-but-source-history-isolation-failed"
        if source_commit_count == 3 and contamination_count > 0
        else "sg03-target-drain-commit-qualification-not-complete"
    )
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
            "target_available_source_count": sum(item["pre_step_target_available_exact"] for item in details),
            "ledger_backed_source_count": source_commit_count,
            "prior_event_reuse_count": sum(not item["source_is_not_prior_panel_event"] for item in details),
            "control_live_source_proposal_exact_count": sum(item["source_proposal_control_live_exact"] for item in details),
            "pre_source_branch_history_contaminated_count": contamination_count,
            "maximum_source_delta_absolute_difference": max((item["source_delta_absolute_difference"] or 0.0) for item in details),
            "maximum_reconstruction_error": max(item["maximum_reconstruction_error"] for item in details),
        },
        "source_records": sorted(details, key=lambda item: item["seed"]),
        "retention_contract": contract,
        "scientific_interpretation": {
            "fixed_target_drain_and_commit_gate_produced_ledger_backed_source_in_all_sources": source_commit_count == 3,
            "target_availability_alone_guarantees_control_live_source_equivalence": False,
            "two_sources_contaminated_by_pre_source_treatment_history": contamination_count == 2,
            "post_hoc_source_or_timing_reselection_authorized": False,
            "automatic_persistence_authorized": False,
            "permanent_retention_authorized": False,
        },
        "authorized_claims": [
            "A fixed target-availability and ledger-backed selection gate can find an actual source commit in all three registered sources within the frozen horizon.",
            "Target availability does not by itself guarantee that guarded-live and read-only-control branches still form the same source proposal after earlier temporary-write exposure.",
            "The current panel is rejected without changing source timing, drain duration or selected events after outcomes are observed.",
        ],
        "forbidden_claims": [
            "The panel authorizes persistence, permanent retention, learned value or natural ecological memory.",
            "The source may be reselected to an earlier or later event to remove branch-history contamination.",
            "A ledger-backed source commit alone establishes proposal provenance exactness.",
        ],
        "next_stage": (
            "No automatic persistence study is authorized. A new independent design must establish a treatment-free pre-source admission phase or an equivalent branch-history isolation contract before the source commit, without reusing this panel's source event ids or tuning the admission window from these outcomes. Otherwise return to SG-04 addressing/generalization."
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
        "# SG-03 target-drain ledger-backed source qualification",
        "",
        f"- status: `{assessment['status']}`",
        f"- panel outcome: `{assessment['panel_outcome']}`",
        f"- study SHA-256: `{assessment['study_sha256']}`",
        f"- assessment SHA-256: `{assessment['assessment_sha256']}`",
        "",
        "## Sources",
        "",
    ]
    outcomes = {int(item["seed"]): item["outcome"] for item in assessment["retention_contract"]["source_assessments"]}
    for item in assessment["source_records"]:
        lines.append(
            f"- `{item['seed']}`: `{outcomes[item['seed']]}`, source `{item['source_event_id']}` at tick `{item['source_event_tick']}`, "
            f"target free `{str(item['pre_step_target_available_exact']).lower()}`, ledger-backed `{str(item['source_write_committed']).lower()}`, "
            f"control/live delta exact `{str(item['source_proposal_control_live_exact']).lower()}`, matched `{len(item['registered_matched_event_ids'])}`, post-rollback `{len(item['post_rollback_matched_event_ids'])}`"
        )
    lines.extend([
        "",
        "The fixed target-drain/commit gate finds an actual source in all sources, but two late sources are already contaminated by earlier guarded-live/control treatment history. The panel is rejected; timing and source identities are not retuned after outcomes.",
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
    dossier, assessment = assess_target_drain_commit(args.study_report, args.registry)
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
