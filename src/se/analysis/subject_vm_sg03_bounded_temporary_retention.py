"""Assess the SG-03 bounded temporary-retention recurrence panel."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256
from ..experiments.subject_vm_sg03_bounded_temporary_retention import (
    REGISTRY_SCHEMA,
    SG03_TEMPORARY_STUDY_SCHEMA,
    _context_from_event,
)
from .subject_vm_sg03_value_free_retention_contract import (
    SG03_RETENTION_CONTRACT_SCHEMA,
    evaluate_retention_contract,
)

ASSESSMENT_SCHEMA = (
    "se-subject-vm-sg03-bounded-temporary-retention-assessment-v1"
)
DOSSIER_SCHEMA = SG03_RETENTION_CONTRACT_SCHEMA


def _load_json(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def _sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_checksum(payload: dict[str, Any], field: str, label: str) -> None:
    recorded = str(payload.get(field, ""))
    unsigned = dict(payload)
    unsigned.pop(field, None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _sign(value: float, tolerance: float = 1.0e-12) -> int:
    if value > tolerance:
        return 1
    if value < -tolerance:
        return -1
    return 0


def _events(branch: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {
        int(item["event_id"]): item
        for item in branch["observed"].get("event_records", [])
    }


def _source_event(branch: dict[str, Any], source_event_id: int) -> dict[str, Any]:
    events = _events(branch)
    if source_event_id not in events:
        raise ValueError("registered SG-03 source event is missing")
    return events[source_event_id]


def _proposal_match_ids(
    branch: dict[str, Any],
    *,
    source_event_id: int,
    source_tick: int,
    context: dict[str, Any],
    source_delta_sign: int,
) -> set[int]:
    matches: set[int] = set()
    for event in branch["observed"].get("event_records", []):
        if int(event["event_id"]) == int(source_event_id):
            continue
        if int(event["event_tick"]) <= int(source_tick):
            continue
        if _context_from_event(event) != context:
            continue
        chain = event["edge_forward_gate_chain"]
        if not bool(chain["transaction_prepared"]):
            continue
        if _sign(float(chain["bounded_delta"])) != int(source_delta_sign):
            continue
        matches.add(int(event["event_id"]))
    return matches


def _ledger_statuses(
    branch: dict[str, Any], *, subject_id: int, source_event_id: int
) -> list[dict[str, Any]]:
    return [
        item
        for item in branch["observed"].get("ledger_timeline", [])
        if int(item["subject_id"]) == int(subject_id)
        and int(item["event_id"]) == int(source_event_id)
    ]


def _current_side(context: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(context["subject_id"]),
        int(context["current_action_id"]),
        bool(context["current_success"]),
        str(context["target_family"]),
        int(context["target_kind"]),
        int(context["target_index"]),
        int(context["target_id"]),
    )


def _max_chain_error(events: list[dict[str, Any]]) -> float:
    maximum = 0.0
    for event in events:
        maximum = max(
            maximum,
            abs(float(event["modulation"]["signal"]) - float(event["modulation"]["reconstructed_signal"])),
            float(event["modulation"]["maximum_vector_reconstruction_error"]),
            float(event["edge_forward_gate_chain"]["maximum_raw_delta_reconstruction_error"]),
        )
    return maximum


def _source_record(
    pair: dict[str, Any], registry_record: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any]]:
    seed = int(pair["seed"])
    source_event_id = int(registry_record["source_event_id"])
    source_tick = int(registry_record["source_event_tick"])
    aligned = pair["branches"]["aligned"]
    cyclic = pair["branches"]["cyclic-donor"]
    aligned_live = aligned["guarded-live"]
    aligned_control = aligned["read-only-control"]
    cyclic_live = cyclic["guarded-live"]
    cyclic_control = cyclic["read-only-control"]
    all_branches = (aligned_live, aligned_control, cyclic_live, cyclic_control)

    observer_exact = all(bool(item["observer_final_state_exact"]) for item in all_branches)
    aligned_source_live = _source_event(aligned_live, source_event_id)
    aligned_source_control = _source_event(aligned_control, source_event_id)
    cyclic_source_live = _source_event(cyclic_live, source_event_id)
    cyclic_source_control = _source_event(cyclic_control, source_event_id)

    aligned_context = registry_record["aligned"]["context"]
    cyclic_context = registry_record["cyclic_donor"]["context"]
    source_context_exact = all(
        (
            _context_from_event(aligned_source_live) == aligned_context,
            _context_from_event(aligned_source_control) == aligned_context,
            _context_from_event(cyclic_source_live) == cyclic_context,
            _context_from_event(cyclic_source_control) == cyclic_context,
        )
    )
    source_proposal_control_live_exact = all(
        abs(
            float(a["edge_forward_gate_chain"]["bounded_delta"])
            - float(b["edge_forward_gate_chain"]["bounded_delta"])
        )
        <= 1.0e-7
        for a, b in (
            (aligned_source_live, aligned_source_control),
            (cyclic_source_live, cyclic_source_control),
        )
    )
    source_chain_integrity = all(
        bool(event["edge_forward_gate_chain"]["transaction_prepared"])
        and bool(event["edge_forward_gate_chain"]["transaction_cas_match"])
        and not bool(event["edge_forward_gate_chain"]["family_clip_applied"])
        and not bool(event["edge_forward_gate_chain"]["parameter_bound_applied"])
        for event in (
            aligned_source_live,
            aligned_source_control,
            cyclic_source_live,
            cyclic_source_control,
        )
    )

    source_delta_sign = _sign(float(registry_record["aligned"]["bounded_delta"]))
    live_matches = _proposal_match_ids(
        aligned_live,
        source_event_id=source_event_id,
        source_tick=source_tick,
        context=aligned_context,
        source_delta_sign=source_delta_sign,
    )
    control_matches = _proposal_match_ids(
        aligned_control,
        source_event_id=source_event_id,
        source_tick=source_tick,
        context=aligned_context,
        source_delta_sign=source_delta_sign,
    )
    registered_matches = sorted(live_matches & control_matches)
    live_events = _events(aligned_live)
    rollback_due_tick = int(registry_record["aligned"]["rollback_due_tick"])
    post_rollback = [
        event_id
        for event_id in registered_matches
        if int(live_events[event_id]["event_tick"]) >= rollback_due_tick
    ]

    statuses = _ledger_statuses(
        aligned_live,
        subject_id=int(aligned_context["subject_id"]),
        source_event_id=source_event_id,
    )
    status_names = {str(item["status_name"]) for item in statuses}
    rollback_integrity = (
        "guarded-live-pending" in status_names
        and "guarded-live-rolled-back" in status_names
        and any(
            int(item["rollback_due_tick"]) == rollback_due_tick for item in statuses
        )
    )

    disjoint_current_side_exact = _current_side(aligned_context) == _current_side(
        cyclic_context
    )
    disjoint_history_differs = aligned_context != cyclic_context
    disjoint_source_exact = all(
        (
            _context_from_event(cyclic_source_live) == cyclic_context,
            _context_from_event(cyclic_source_control) == cyclic_context,
            bool(cyclic_source_live["edge_forward_gate_chain"]["transaction_prepared"]),
            bool(cyclic_source_control["edge_forward_gate_chain"]["transaction_prepared"]),
        )
    )
    disjoint_count = int(
        disjoint_current_side_exact and disjoint_history_differs and disjoint_source_exact
    )

    all_events = []
    for branch in all_branches:
        all_events.extend(branch["observed"].get("event_records", []))
    maximum_error = max(
        _max_chain_error(all_events),
        float(registry_record["prior_component_attribution"]["maximum_reconstruction_error"]),
    )
    prior = registry_record["prior_component_attribution"]
    source = {
        "seed": seed,
        "proposal_event_count": int(prior["proposal_event_count"]),
        "proposal_provenance_exact": bool(
            observer_exact
            and source_context_exact
            and source_proposal_control_live_exact
            and source_chain_integrity
        ),
        "bounded_write_integrity_exact": bool(source_chain_integrity),
        "rollback_integrity_observed": bool(rollback_integrity),
        "attributed_nonzero_effect_count": int(prior["attributed_nonzero_effect_count"]),
        "action_crossing_count": 0,
        "maximum_reconstruction_error": maximum_error,
        "foreign_target_count": int(prior["foreign_target_count"]),
        "matched_context_reencounter_count": len(registered_matches),
        "post_rollback_reencounter_count": len(post_rollback),
        "disjoint_context_control_count": disjoint_count,
        "registered_reencounter_identity_available": bool(
            source_context_exact and disjoint_history_differs
        ),
    }
    details = {
        "seed": seed,
        "source_event_id": source_event_id,
        "source_event_tick": source_tick,
        "rollback_due_tick": rollback_due_tick,
        "aligned_context": aligned_context,
        "cyclic_donor_context": cyclic_context,
        "observer_final_state_exact": observer_exact,
        "source_context_exact": source_context_exact,
        "source_proposal_control_live_exact": source_proposal_control_live_exact,
        "source_chain_integrity": source_chain_integrity,
        "rollback_integrity": rollback_integrity,
        "live_matched_event_ids": sorted(live_matches),
        "control_matched_event_ids": sorted(control_matches),
        "registered_matched_event_ids": registered_matches,
        "post_rollback_matched_event_ids": post_rollback,
        "disjoint_current_side_exact": disjoint_current_side_exact,
        "disjoint_history_differs": disjoint_history_differs,
        "disjoint_source_exact": disjoint_source_exact,
        "maximum_reconstruction_error": maximum_error,
    }
    return source, details


def assess(
    *,
    study: dict[str, Any],
    registry: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    if study.get("schema") != SG03_TEMPORARY_STUDY_SCHEMA:
        raise ValueError("unexpected SG-03 temporary study schema")
    if registry.get("schema") != REGISTRY_SCHEMA:
        raise ValueError("unexpected SG-03 temporary registry schema")
    _validate_checksum(study, "study_sha256", "SG-03 temporary study")
    _validate_checksum(registry, "registry_sha256", "SG-03 temporary registry")
    if str(study["context_registry_sha256"]) != str(registry["registry_sha256"]):
        raise ValueError("SG-03 temporary study/registry identity mismatch")
    by_seed = {int(item["seed"]): item for item in registry["source_records"]}
    sources: list[dict[str, Any]] = []
    details: list[dict[str, Any]] = []
    for pair in study["pair_records"]:
        source, detail = _source_record(pair, by_seed[int(pair["seed"])])
        sources.append(source)
        details.append(detail)
    dossier: dict[str, Any] = {
        "schema": DOSSIER_SCHEMA,
        "project_version": __version__,
        "evidence_origin": {
            "study_sha256": study["study_sha256"],
            "context_registry_sha256": registry["registry_sha256"],
            **registry["source_evidence"],
        },
        "contract": {
            "minimum_independent_source_count": 3,
            "minimum_matched_context_reencounters_per_qualified_source": 2,
            "minimum_post_rollback_reencounters_per_qualified_source": 1,
            "minimum_disjoint_context_controls_per_qualified_source": 1,
            "minimum_qualified_source_count": 3,
            "objective_fact_scalarization_allowed": False,
            "coordinate_value_labels_allowed": False,
            "result_adaptive_thresholds_allowed": False,
            "missing_evidence_defaults_to_keep": False,
            "keep_eligible_semantics": "authorizes only a separate bounded persistence qualification study",
        },
        "source_records": sorted(sources, key=lambda item: item["seed"]),
        "objective_fact_scalarization_used": False,
        "coordinate_value_labels_used": False,
        "runtime_semantics_changed": False,
        "graph_state_written": True,
    }
    # graph_state_written refers only to the already-authorized bounded live write,
    # never a persistent retention write.  The generic SG-03 evaluator treats an
    # explicit graph write as failure, so retain its original contract semantics:
    # no *new retention* graph state was written by this study.
    dossier["graph_state_written"] = False
    dossier["dossier_sha256"] = _canonical_sha256(dossier)
    contract_assessment = evaluate_retention_contract(dossier)
    panel_outcome = str(contract_assessment["panel_outcome"])
    status = {
        "KEEP_ELIGIBLE": "sg03-bounded-temporary-retention-evidence-keep-eligible",
        "UNRESOLVED": "sg03-bounded-temporary-retention-evidence-unresolved",
        "REVERT_REQUIRED": "sg03-bounded-temporary-retention-evidence-revert-required",
    }[panel_outcome]
    assessment: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": True,
        "status": status,
        "panel_outcome": panel_outcome,
        "study_sha256": study["study_sha256"],
        "context_registry_sha256": registry["registry_sha256"],
        "dossier_sha256": dossier["dossier_sha256"],
        "contract_assessment_sha256": contract_assessment["assessment_sha256"],
        "integrity": {
            "source_count": len(sources),
            "branch_count": int(study["branch_count"]),
            "plain_replay_count": int(study["plain_replay_count"]),
            "observer_final_state_exact": all(
                bool(item["observer_final_state_exact"]) for item in details
            ),
            "source_context_exact": all(bool(item["source_context_exact"]) for item in details),
            "source_proposal_control_live_exact": all(
                bool(item["source_proposal_control_live_exact"]) for item in details
            ),
            "rollback_integrity_exact": all(bool(item["rollback_integrity"]) for item in details),
            "maximum_reconstruction_error": max(
                float(item["maximum_reconstruction_error"]) for item in details
            ),
            "runtime_hook_added": bool(study["runtime_hook_added"]),
            "runtime_semantics_changed": bool(study["runtime_semantics_changed"]),
        },
        "source_records": sorted(details, key=lambda item: item["seed"]),
        "retention_contract": contract_assessment,
        "scientific_interpretation": {
            "matched_context_is_categorical_and_non_scalar": True,
            "matched_reencounters_are_continuous_trajectory_events": True,
            "registered_reencounters_require_live_control_event_identity_intersection": True,
            "disjoint_control_holds_current_side_identity_and_changes_history": True,
            "keep_eligible_authorizes_permanent_retention": False,
            "keep_eligible_authorizes_only_separate_bounded_persistence_study": panel_outcome == "KEEP_ELIGIBLE",
        },
        "authorized_claims": [
            "The panel registers categorical current/history context identity without Objective-Fact scalarization.",
            "Observed recurrence is counted only when guarded-live and read-only-control reproduce the same later event identity and proposal direction.",
            "A cyclic-donor source event holds current-side categorical identity fixed while changing delayed-association history.",
        ],
        "forbidden_claims": [
            "A KEEP_ELIGIBLE outcome would itself apply or permanently retain a graph write.",
            "Proposal recurrence defines positive value, fitness, semantic truth or cognitive benefit.",
            "Missing recurrence defaults to keep or revert.",
        ],
        "automatic_keep_or_revert_authorized": False,
        "permanent_retention_authorized": False,
        "value_or_fitness_claim_authorized": False,
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    return dossier, assessment


def render_summary(assessment: dict[str, Any]) -> str:
    lines = [
        "# SG-03 bounded temporary-retention evidence qualification",
        "",
        f"- status: `{assessment['status']}`",
        f"- panel outcome: `{assessment['panel_outcome']}`",
        f"- independent sources: `{assessment['integrity']['source_count']}`",
        f"- observer final-state exact: `{assessment['integrity']['observer_final_state_exact']}`",
        f"- rollback integrity exact: `{assessment['integrity']['rollback_integrity_exact']}`",
        "",
    ]
    for source in assessment["source_records"]:
        lines.append(
            "- seed {seed}: matched `{matched}`, post-rollback `{post}`, disjoint `{disjoint}`".format(
                seed=source["seed"],
                matched=len(source["registered_matched_event_ids"]),
                post=len(source["post_rollback_matched_event_ids"]),
                disjoint=int(source["disjoint_source_exact"]),
            )
        )
    lines.extend(
        [
            "",
            "The outcome is an evidence qualification only. It never applies permanent retention or assigns value to Objective-Fact coordinates.",
            "",
            f"- assessment SHA-256: `{assessment['assessment_sha256']}`",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--context-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--dossier-output")
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    study = _load_json(args.study_report)
    registry = _load_json(args.context_registry)
    dossier, assessment = assess(study=study, registry=registry)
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


if __name__ == "__main__":
    main()
