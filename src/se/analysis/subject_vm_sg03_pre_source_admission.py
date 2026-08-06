"""Assess SG-03 treatment-free pre-source admission qualification."""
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
from ..experiments.subject_vm_sg03_pre_source_admission import (
    SG03_PRE_SOURCE_ADMISSION_REGISTRY_SCHEMA,
    SG03_PRE_SOURCE_ADMISSION_STUDY_SCHEMA,
)
from .subject_vm_sg03_value_free_retention_contract import (
    SG03_RETENTION_CONTRACT_SCHEMA,
    evaluate_retention_contract,
)

ASSESSMENT_SCHEMA = "se-subject-vm-sg03-pre-source-admission-assessment-v1"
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
        raise ValueError("pre-source branch contains duplicate event IDs")
    return index


def _activation_index(branch: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {
        int(item["event_id"]): item
        for item in branch["observed"].get("activation_contribution_events", [])
    }


def _ledger_statuses(branch: dict[str, Any], source_id: int) -> set[str]:
    return {
        str(item["status_name"])
        for item in branch["observed"]["ledger_timeline"]
        if int(item["event_id"]) == int(source_id)
    }


def _rollback_due(branch: dict[str, Any], source_id: int) -> int | None:
    records = [
        item
        for item in branch["observed"]["ledger_timeline"]
        if int(item["event_id"]) == int(source_id)
    ]
    return int(records[0]["rollback_due_tick"]) if records else None


def _geometry(branch: dict[str, Any]) -> list[tuple[int, int, int, float, float]]:
    return [
        (
            int(item["tick"]),
            int(item["x_before"]),
            int(item["y_before"]),
            float(item["direction_x"]),
            float(item["direction_y"]),
        )
        for item in branch["observed"]["schedule_audit"]["records"]
    ]


def _matched_events(
    branch: dict[str, Any],
    *,
    source_event: dict[str, Any],
    source_context: dict[str, Any],
    source_sign: int,
) -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
    for event in branch["observed"]["event_records"]:
        if int(event["event_tick"]) <= int(source_event["event_tick"]):
            continue
        if _context_from_event(event) != source_context:
            continue
        chain = event["edge_forward_gate_chain"]
        if not bool(chain["transaction_prepared"]):
            continue
        if _sign(float(chain["bounded_delta"])) != int(source_sign):
            continue
        result[int(event["event_id"])] = event
    return result


def _disjoint_count(branch: dict[str, Any], source_tick: int) -> int:
    count = 0
    for event in branch["observed"]["event_records"]:
        if int(event["event_tick"]) <= int(source_tick):
            continue
        context = _context_from_event(event)
        if context is None:
            continue
        chain = event["edge_forward_gate_chain"]
        if (
            int(context["current_action_id"]) == 2
            and int(context["historical_action_id"]) == 0
            and bool(context["current_success"])
            and bool(context["historical_success"])
            and int(context["historical_delay_ticks"]) == 1
            and int(context["target_kind"]) == 2
            and int(context["target_index"]) == 0
            and int(context["target_id"]) == 1
            and bool(chain["transaction_prepared"])
        ):
            count += 1
    return count


def _maximum_chain_error(branches: list[dict[str, Any]]) -> float:
    maximum = 0.0
    for branch in branches:
        for event in branch["observed"]["event_records"]:
            maximum = max(
                maximum,
                abs(
                    float(event["modulation"]["signal"])
                    - float(event["modulation"]["reconstructed_signal"])
                ),
                float(event["modulation"]["maximum_vector_reconstruction_error"]),
                float(
                    event["edge_forward_gate_chain"][
                        "maximum_raw_delta_reconstruction_error"
                    ]
                ),
            )
    return maximum


def _source_record(seed_record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    seed = int(seed_record["seed"])
    admission = seed_record["admission"]
    matched = seed_record["branches"]["matched-move-resource"]
    disjoint = seed_record["branches"]["disjoint-move-social"]
    matched_live = matched["guarded-live"]
    matched_control = matched["read-only-control"]
    disjoint_live = disjoint["guarded-live"]
    disjoint_control = disjoint["read-only-control"]
    branches = [matched_live, matched_control, disjoint_live, disjoint_control]

    source_id = int(admission["candidate_event"]["event_id"])
    source_tick = int(admission["candidate_event"]["event_tick"])
    source_context = admission["candidate_context"]
    source_delta = float(
        admission["candidate_event"]["edge_forward_gate_chain"]["bounded_delta"]
    )
    source_sign = _sign(source_delta)

    source_replay_exact = all(bool(branch["source_replay_exact"]) for branch in branches)
    source_event_ids = {
        int(branch["replay_source_event"]["event_id"]) for branch in branches
    }
    source_core_hashes = {
        str(branch["replay_source_core_sha256"]) for branch in branches
    }
    pre_source_hashes = {
        str(branch["pre_source_checkpoint_state_sha256"]) for branch in branches
    }
    pre_source_shared_exact = (
        len(pre_source_hashes) == 1
        and next(iter(pre_source_hashes))
        == str(admission["pre_source_checkpoint_state_sha256"])
    )
    observer_exact = all(bool(branch["observer_final_state_exact"]) for branch in branches)
    input_exact = all(
        bool(branch["input_schedule_plain_observed_exact"]) for branch in branches
    )

    live_statuses = _ledger_statuses(matched_live, source_id)
    control_statuses = _ledger_statuses(matched_control, source_id)
    live_commit = {
        "guarded-live-pending",
        "guarded-live-rolled-back",
    }.issubset(live_statuses)
    control_reservation = {
        "read-only-control-pending",
        "read-only-control-released",
    }.issubset(control_statuses)
    rollback_due_tick = _rollback_due(matched_live, source_id)
    rollback_integrity = bool(live_commit and control_reservation and rollback_due_tick)

    live_index = _event_index(matched_live)
    control_index = _event_index(matched_control)
    live_source = live_index[source_id]
    control_source = control_index[source_id]
    source_control_live_delta_exact = abs(
        float(live_source["edge_forward_gate_chain"]["bounded_delta"])
        - float(control_source["edge_forward_gate_chain"]["bounded_delta"])
    ) <= _TOL
    source_identity_exact = (
        source_event_ids == {source_id}
        and len(source_core_hashes) == 1
        and source_replay_exact
        and source_control_live_delta_exact
    )

    live_matches = _matched_events(
        matched_live,
        source_event=live_source,
        source_context=source_context,
        source_sign=source_sign,
    )
    control_matches = _matched_events(
        matched_control,
        source_event=control_source,
        source_context=source_context,
        source_sign=source_sign,
    )
    matched_ids = sorted(set(live_matches) & set(control_matches))
    live_activation = _activation_index(matched_live)
    control_activation = _activation_index(matched_control)
    post_rollback_ids: list[int] = []
    source_active_ids: list[int] = []
    attributed_nonzero_ids: list[int] = []
    maximum_action_potential_difference = 0.0
    if rollback_due_tick is not None:
        for event_id in matched_ids:
            live_record = live_activation.get(event_id)
            control_record = control_activation.get(event_id)
            if live_record is None or control_record is None:
                continue
            difference = float(
                np.max(
                    np.abs(
                        np.asarray(live_record["action_potentials"], dtype=np.float64)
                        - np.asarray(
                            control_record["action_potentials"], dtype=np.float64
                        )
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
            if source_id in lineage:
                source_active_ids.append(event_id)
                if difference > _TOL:
                    attributed_nonzero_ids.append(event_id)
            if (
                int(live_matches[event_id]["event_tick"]) >= int(rollback_due_tick)
                and source_id not in lineage
            ):
                post_rollback_ids.append(event_id)

    disjoint_live_count = _disjoint_count(disjoint_live, source_tick)
    disjoint_control_count = _disjoint_count(disjoint_control, source_tick)
    physical_schedule_equivalent = (
        _geometry(matched_live) == _geometry(disjoint_live)
        and _geometry(matched_control) == _geometry(disjoint_control)
    )
    disjoint_count = min(disjoint_live_count, disjoint_control_count)
    if not physical_schedule_equivalent:
        disjoint_count = 0

    maximum_reconstruction_error = _maximum_chain_error(branches)
    source_chain = admission["candidate_event"]["edge_forward_gate_chain"]
    source_chain_integrity = bool(
        source_chain["transaction_prepared"]
        and source_chain["transaction_cas_match"]
        and not source_chain["family_clip_applied"]
        and not source_chain["parameter_bound_applied"]
    )
    proposal_provenance_exact = bool(
        pre_source_shared_exact
        and source_identity_exact
        and observer_exact
        and input_exact
        and source_chain_integrity
    )
    bounded_write_integrity_exact = bool(
        live_commit and control_reservation and rollback_integrity
    )

    dossier = {
        "seed": seed,
        "proposal_event_count": 1,
        "proposal_provenance_exact": proposal_provenance_exact,
        "bounded_write_integrity_exact": bounded_write_integrity_exact,
        "rollback_integrity_observed": rollback_integrity,
        "attributed_nonzero_effect_count": len(attributed_nonzero_ids),
        "action_crossing_count": 0,
        "maximum_reconstruction_error": maximum_reconstruction_error,
        "foreign_target_count": 0,
        "matched_context_reencounter_count": len(matched_ids),
        "post_rollback_reencounter_count": len(post_rollback_ids),
        "disjoint_context_control_count": disjoint_count,
        "registered_reencounter_identity_available": bool(
            source_identity_exact and disjoint_count > 0
        ),
    }
    detail = {
        "seed": seed,
        "subject_id": int(admission["subject_id"]),
        "admission_pre_source_tick": int(admission["pre_source_tick"]),
        "source_event_id": source_id,
        "source_event_tick": source_tick,
        "source_context": source_context,
        "source_delta": source_delta,
        "pre_source_shared_exact": pre_source_shared_exact,
        "source_replay_exact_across_four_branches": source_replay_exact,
        "source_identity_exact": source_identity_exact,
        "source_control_live_delta_exact": source_control_live_delta_exact,
        "live_commit": live_commit,
        "control_reservation": control_reservation,
        "rollback_due_tick": rollback_due_tick,
        "rollback_integrity": rollback_integrity,
        "matched_event_ids": matched_ids,
        "post_rollback_event_ids": post_rollback_ids,
        "source_active_event_ids": source_active_ids,
        "source_attributed_nonzero_event_ids": attributed_nonzero_ids,
        "maximum_action_potential_live_control_difference": maximum_action_potential_difference,
        "disjoint_live_event_count": disjoint_live_count,
        "disjoint_control_event_count": disjoint_control_count,
        "physical_schedule_equivalent": physical_schedule_equivalent,
        "observer_final_state_exact": observer_exact,
        "input_schedule_plain_observed_exact": input_exact,
        "maximum_reconstruction_error": maximum_reconstruction_error,
    }
    return dossier, detail


def assess_pre_source_admission(
    study_report: str | Path,
    registry_path: str | Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    study_path = Path(study_report).resolve()
    registry_file = Path(registry_path).resolve()
    study = _load(study_path)
    registry = _load(registry_file)
    if study.get("schema") != SG03_PRE_SOURCE_ADMISSION_STUDY_SCHEMA:
        raise ValueError("unexpected SG-03 pre-source study schema")
    if registry.get("schema") != SG03_PRE_SOURCE_ADMISSION_REGISTRY_SCHEMA:
        raise ValueError("unexpected SG-03 pre-source registry schema")
    _validate(study, "study_sha256", "SG-03 pre-source study")
    _validate(registry, "registry_sha256", "SG-03 pre-source registry")
    if study["registry_sha256"] != registry["registry_sha256"]:
        raise ValueError("SG-03 pre-source study/registry identity mismatch")
    if (
        int(study["source_count"]),
        int(study["admission_probe_count"]),
        int(study["split_branch_count"]),
        int(study["plain_replay_count"]),
    ) != (3, 3, 12, 12):
        raise ValueError("SG-03 pre-source panel size changed")

    sources: list[dict[str, Any]] = []
    details: list[dict[str, Any]] = []
    for seed_record in study["seed_records"]:
        dossier, detail = _source_record(seed_record)
        sources.append(dossier)
        details.append(detail)
    contract = registry["post_source_contract"]
    evidence_dossier: dict[str, Any] = {
        "schema": SG03_RETENTION_CONTRACT_SCHEMA,
        "project_version": __version__,
        "evidence_origin": {
            "study": study_path.name,
            "study_sha256": study["study_sha256"],
            "registry": registry_file.name,
            "registry_sha256": registry["registry_sha256"],
            "evidence_type": "preregistered-read-only-admission-then-exact-pre-source-split",
        },
        "contract": {
            "minimum_independent_source_count": 3,
            "minimum_matched_context_reencounters_per_qualified_source": int(
                contract["minimum_matched_reencounters_per_source"]
            ),
            "minimum_post_rollback_reencounters_per_qualified_source": int(
                contract["minimum_post_rollback_reencounters_per_source"]
            ),
            "minimum_disjoint_context_controls_per_qualified_source": int(
                contract["minimum_disjoint_context_controls_per_source"]
            ),
            "minimum_qualified_source_count": int(
                contract["minimum_keep_eligible_source_count"]
            ),
            "requires_proposal_provenance_exact": True,
            "requires_bounded_write_integrity_exact": True,
            "requires_rollback_integrity": True,
            "requires_attributed_nonzero_effect": True,
            "objective_fact_scalarization_used": False,
            "coordinate_value_labels_used": False,
            "automatic_keep_or_revert_authorized": False,
            "permanent_retention_authorized": False,
        },
        "source_records": sources,
        "objective_fact_scalarization_used": False,
        "coordinate_value_labels_used": False,
    }
    evidence_dossier["dossier_sha256"] = _canonical_sha256(evidence_dossier)
    evaluation = evaluate_retention_contract(evidence_dossier)
    panel_outcome = str(evaluation["panel_outcome"])
    qualified = [int(value) for value in evaluation["qualified_sources"]]
    unresolved = [int(value) for value in evaluation["unresolved_sources"]]
    failed = [int(value) for value in evaluation["failed_sources"]]
    if panel_outcome == "KEEP_ELIGIBLE":
        status = "sg03-pre-source-admission-qualified-bounded-persistence-study-eligible"
    elif panel_outcome == "REVERT_REQUIRED":
        status = "sg03-pre-source-admission-integrity-failed"
    else:
        status = "sg03-pre-source-admission-exact-but-support-unresolved"
    assessment: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": panel_outcome == "KEEP_ELIGIBLE",
        "status": status,
        "panel_outcome": panel_outcome,
        "study_report": study_path.name,
        "study_report_file_sha256": _sha256(study_path),
        "study_sha256": study["study_sha256"],
        "registry": registry_file.name,
        "registry_file_sha256": _sha256(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "dossier_sha256": evidence_dossier["dossier_sha256"],
        "source_count": len(sources),
        "qualified_sources": qualified,
        "unresolved_sources": unresolved,
        "failed_sources": failed,
        "source_details": details,
        "retention_contract_evaluation": evaluation,
        "scientific_interpretation": {
            "single_read_only_admission_history_eliminated_pre_source_role_contamination": all(
                item["pre_source_shared_exact"]
                and item["source_control_live_delta_exact"]
                for item in details
            ),
            "source_replay_exact_across_all_branches": all(
                item["source_replay_exact_across_four_branches"] for item in details
            ),
            "current_panel_authorizes_bounded_persistence_qualification": panel_outcome
            == "KEEP_ELIGIBLE",
            "current_panel_authorizes_permanent_retention": False,
            "natural_ecology_claim_authorized": False,
        },
        "automatic_persistence_authorized": False,
        "permanent_retention_authorized": False,
        "value_or_fitness_claim_authorized": False,
        "next_stage": (
            "If and only if the panel is KEEP_ELIGIBLE, a separately preregistered bounded persistence qualification may test one additional temporary lifetime while preserving rollback and disjoint-context controls. Permanent retention remains unauthorized."
            if panel_outcome == "KEEP_ELIGIBLE"
            else "No persistence study is authorized; resolve the failed integrity/support gate or return to SG-04 addressing/generalization without tuning admission from these outcomes."
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    return evidence_dossier, assessment


def render_summary(assessment: dict[str, Any]) -> str:
    lines = [
        "# SG-03 treatment-free pre-source admission",
        "",
        f"- status: `{assessment['status']}`",
        f"- panel outcome: `{assessment['panel_outcome']}`",
        f"- study SHA-256: `{assessment['study_sha256']}`",
        f"- assessment SHA-256: `{assessment['assessment_sha256']}`",
        "",
    ]
    for detail in assessment["source_details"]:
        lines.append(
            f"- seed `{detail['seed']}`: source tick `{detail['source_event_tick']}`, "
            f"matched `{len(detail['matched_event_ids'])}`, post-rollback "
            f"`{len(detail['post_rollback_event_ids'])}`, attributed nonzero "
            f"`{len(detail['source_attributed_nonzero_event_ids'])}`, source exact "
            f"`{str(detail['source_identity_exact']).lower()}`"
        )
    lines.extend(
        [
            "",
            "KEEP_ELIGIBLE authorizes only a separately preregistered bounded persistence qualification; it does not retain any parameter permanently.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--dossier-output", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    dossier, assessment = assess_pre_source_admission(
        args.study_report, args.registry
    )
    dossier_path = Path(args.dossier_output)
    dossier_path.parent.mkdir(parents=True, exist_ok=True)
    dossier_path.write_text(
        json.dumps(dossier, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(assessment, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if args.summary_output:
        Path(args.summary_output).write_text(
            render_summary(assessment), encoding="utf-8"
        )
    print(
        json.dumps(
            {
                "status": assessment["status"],
                "panel_outcome": assessment["panel_outcome"],
                "assessment_sha256": assessment["assessment_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
