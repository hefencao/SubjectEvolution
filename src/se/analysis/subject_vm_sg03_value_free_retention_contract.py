"""SG-03 value-free retention evidence-contract assessment.

This module defines and evaluates a non-scalar evidence contract for deciding
whether a temporary Subject VM write is *eligible for a later bounded
persistence experiment*.  It never writes graph state and does not assign
positive or negative value to Objective-Fact coordinates.

The three outcomes are:

* KEEP_ELIGIBLE: evidence is sufficient to authorize a separate bounded
  persistence qualification study, not automatic or permanent retention.
* REVERT_REQUIRED: integrity, rollback, bounds, or context-isolation evidence
  fails explicitly.
* UNRESOLVED: evidence support is insufficient or mixed.  This is the default;
  missing evidence is never imputed as KEEP.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256

SG03_RETENTION_CONTRACT_SCHEMA = "se-subject-vm-sg03-value-free-retention-contract-v1"
SG03_RETENTION_ASSESSMENT_SCHEMA = "se-subject-vm-sg03-value-free-retention-assessment-v1"

CONTRACT = {
    "minimum_independent_source_count": 3,
    "minimum_matched_context_reencounters_per_qualified_source": 2,
    "minimum_post_rollback_reencounters_per_qualified_source": 1,
    "minimum_disjoint_context_controls_per_qualified_source": 1,
    "minimum_qualified_source_count": 3,
    "objective_fact_scalarization_allowed": False,
    "coordinate_value_labels_allowed": False,
    "result_adaptive_thresholds_allowed": False,
    "missing_evidence_defaults_to_keep": False,
    "keep_eligible_semantics": (
        "authorizes only a separate bounded persistence qualification study"
    ),
}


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


def _linked_source_event_ids(target_registry: dict[str, Any]) -> dict[tuple[int, str], set[int]]:
    result: dict[tuple[int, str], set[int]] = defaultdict(set)
    for target in target_registry.get("target_mode_events", []):
        key = (int(target["seed"]), str(target["mode"]))
        for field in ("horizon_active_writes", "extended_active_writes"):
            for write in target.get(field, []):
                result[key].add(int(write["source_event_id"]))
    return result


def _sg09_source_evidence(
    study: dict[str, Any], target_registry: dict[str, Any]
) -> dict[int, dict[str, Any]]:
    linked_ids = _linked_source_event_ids(target_registry)
    by_seed: dict[int, dict[str, Any]] = defaultdict(
        lambda: {
            "proposal_event_keys": set(),
            "family_clip_count": 0,
            "parameter_bound_count": 0,
            "transaction_cas_failure_count": 0,
        }
    )
    for pair in study.get("pair_records", []):
        seed = int(pair["seed"])
        mode = str(pair["mode"])
        # Read-only-control is sufficient for proposal provenance and avoids
        # double-counting the identical guarded-live pre-commit proposal.
        branch = pair.get("branches", {}).get("read-only-control", {})
        for event in branch.get("event_records", []):
            chain = event.get("edge_forward_gate_chain", {})
            event_id = int(event["event_id"])
            if not bool(chain.get("transaction_prepared", False)):
                continue
            if event_id not in linked_ids.get((seed, mode), set()):
                continue
            key = (mode, event_id)
            target = by_seed[seed]
            target["proposal_event_keys"].add(key)
            target["family_clip_count"] += int(
                bool(chain.get("family_clip_applied", False))
            )
            target["parameter_bound_count"] += int(
                bool(chain.get("parameter_bound_applied", False))
            )
            target["transaction_cas_failure_count"] += int(
                not bool(chain.get("transaction_cas_match", False))
            )
    return by_seed


def _stage3c42_source_evidence(assessment: dict[str, Any]) -> dict[int, dict[str, Any]]:
    by_seed: dict[int, dict[str, Any]] = defaultdict(
        lambda: {
            "attributed_nonzero_effect_count": 0,
            "action_crossing_count": 0,
            "maximum_reconstruction_error": 0.0,
            "foreign_target_count": 0,
        }
    )
    for event in assessment.get("event_records", []):
        seed = int(event["seed"])
        target = by_seed[seed]
        effect = float(event.get("rest_output_exposure_did", 0.0))
        components = event.get("rest_output_exposure_did_components", {})
        edge_component = float(components.get("current_edge_gate", 0.0))
        if abs(effect) > 1.0e-12 and abs(edge_component) > 1.0e-12:
            target["attributed_nonzero_effect_count"] += 1
        target["action_crossing_count"] += int(
            bool(event.get("frozen_action_crossing", False))
        )
        target["maximum_reconstruction_error"] = max(
            float(target["maximum_reconstruction_error"]),
            abs(float(event.get("did_absolute_reconstruction_error", 0.0))),
        )
        for branch_name in ("horizon_live_control", "extended_live_control"):
            target["foreign_target_count"] += int(
                event.get(branch_name, {}).get("foreign_target_count", 0)
            )
    return by_seed


def build_current_evidence_dossier(
    *,
    sg09_study: dict[str, Any],
    sg09_assessment: dict[str, Any],
    stage3c42_assessment: dict[str, Any],
    target_registry: dict[str, Any],
) -> dict[str, Any]:
    """Build a compact SG-03 dossier from frozen SG-09/Stage-3C-42 evidence.

    The source studies did not preregister matched-context re-encounter,
    post-rollback replay, or disjoint-context retention controls.  Those fields
    therefore remain zero rather than being inferred from superficially similar
    repeated events.
    """
    sg09_by_seed = _sg09_source_evidence(sg09_study, target_registry)
    c42_by_seed = _stage3c42_source_evidence(stage3c42_assessment)
    seeds = sorted(set(sg09_by_seed) | set(c42_by_seed))
    source_records: list[dict[str, Any]] = []
    for seed in seeds:
        proposal = sg09_by_seed[seed]
        causal = c42_by_seed[seed]
        source_records.append(
            {
                "seed": seed,
                "proposal_event_count": len(proposal["proposal_event_keys"]),
                "proposal_provenance_exact": bool(
                    sg09_assessment["integrity_contract"][
                        "proposal_chain_reconstruction_exact"
                    ]
                ),
                "bounded_write_integrity_exact": (
                    proposal["family_clip_count"] == 0
                    and proposal["parameter_bound_count"] == 0
                    and proposal["transaction_cas_failure_count"] == 0
                ),
                "rollback_integrity_observed": bool(
                    stage3c42_assessment.get("activation_trace_integrity_sha256")
                ),
                "attributed_nonzero_effect_count": int(
                    causal["attributed_nonzero_effect_count"]
                ),
                "action_crossing_count": int(causal["action_crossing_count"]),
                "maximum_reconstruction_error": float(
                    causal["maximum_reconstruction_error"]
                ),
                "foreign_target_count": int(causal["foreign_target_count"]),
                "matched_context_reencounter_count": 0,
                "post_rollback_reencounter_count": 0,
                "disjoint_context_control_count": 0,
                "registered_reencounter_identity_available": False,
            }
        )
    dossier = {
        "schema": SG03_RETENTION_CONTRACT_SCHEMA,
        "project_version": __version__,
        "evidence_origin": {
            "sg09_study_sha256": str(sg09_assessment["study_sha256"]),
            "sg09_assessment_sha256": str(sg09_assessment["assessment_sha256"]),
            "stage3c42_study_sha256": str(stage3c42_assessment["study_sha256"]),
            "stage3c42_assessment_sha256": str(
                stage3c42_assessment["assessment_sha256"]
            ),
            "sg09_target_registry_sha256": str(target_registry["registry_sha256"]),
        },
        "contract": dict(CONTRACT),
        "source_records": source_records,
        "objective_fact_scalarization_used": False,
        "coordinate_value_labels_used": False,
        "runtime_semantics_changed": False,
        "graph_state_written": False,
    }
    dossier["dossier_sha256"] = _canonical_sha256(dossier)
    return dossier


def evaluate_retention_contract(dossier: dict[str, Any]) -> dict[str, Any]:
    if dossier.get("schema") != SG03_RETENTION_CONTRACT_SCHEMA:
        raise ValueError("unexpected SG-03 dossier schema")
    _validate_checksum(dossier, "dossier_sha256", "SG-03 dossier")
    contract = dossier["contract"]
    sources = list(dossier.get("source_records", []))
    if bool(dossier.get("objective_fact_scalarization_used", False)):
        explicit_failure = "objective-fact-scalarization-used"
    elif bool(dossier.get("coordinate_value_labels_used", False)):
        explicit_failure = "coordinate-value-labels-used"
    else:
        explicit_failure = ""

    qualified_sources: list[int] = []
    unresolved_sources: list[int] = []
    failed_sources: list[int] = []
    source_assessments: list[dict[str, Any]] = []
    for source in sources:
        integrity_pass = all(
            (
                bool(source["proposal_provenance_exact"]),
                bool(source["bounded_write_integrity_exact"]),
                bool(source["rollback_integrity_observed"]),
                int(source["foreign_target_count"]) == 0,
                float(source["maximum_reconstruction_error"]) <= 1.0e-6,
            )
        )
        support_pass = all(
            (
                int(source["attributed_nonzero_effect_count"]) > 0,
                int(source["matched_context_reencounter_count"])
                >= int(
                    contract[
                        "minimum_matched_context_reencounters_per_qualified_source"
                    ]
                ),
                int(source["post_rollback_reencounter_count"])
                >= int(
                    contract[
                        "minimum_post_rollback_reencounters_per_qualified_source"
                    ]
                ),
                int(source["disjoint_context_control_count"])
                >= int(
                    contract[
                        "minimum_disjoint_context_controls_per_qualified_source"
                    ]
                ),
                bool(source["registered_reencounter_identity_available"]),
            )
        )
        seed = int(source["seed"])
        if not integrity_pass:
            outcome = "REVERT_REQUIRED"
            failed_sources.append(seed)
        elif support_pass:
            outcome = "KEEP_ELIGIBLE"
            qualified_sources.append(seed)
        else:
            outcome = "UNRESOLVED"
            unresolved_sources.append(seed)
        source_assessments.append(
            {
                "seed": seed,
                "outcome": outcome,
                "integrity_pass": integrity_pass,
                "support_pass": support_pass,
                "proposal_event_count": int(source["proposal_event_count"]),
                "attributed_nonzero_effect_count": int(
                    source["attributed_nonzero_effect_count"]
                ),
                "matched_context_reencounter_count": int(
                    source["matched_context_reencounter_count"]
                ),
                "post_rollback_reencounter_count": int(
                    source["post_rollback_reencounter_count"]
                ),
                "disjoint_context_control_count": int(
                    source["disjoint_context_control_count"]
                ),
            }
        )

    source_count_pass = len(sources) >= int(contract["minimum_independent_source_count"])
    panel_keep_eligible = (
        not explicit_failure
        and source_count_pass
        and not failed_sources
        and len(qualified_sources) >= int(contract["minimum_qualified_source_count"])
    )
    if explicit_failure or failed_sources:
        panel_outcome = "REVERT_REQUIRED"
        status = "sg03-contract-rejects-evidence-on-explicit-integrity-or-value-failure"
    elif panel_keep_eligible:
        panel_outcome = "KEEP_ELIGIBLE"
        status = "sg03-value-free-retention-evidence-qualified-for-bounded-study-only"
    else:
        panel_outcome = "UNRESOLVED"
        status = "sg03-contract-qualified-current-evidence-insufficient-for-retention"

    assessment = {
        "schema": SG03_RETENTION_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": True,
        "status": status,
        "panel_outcome": panel_outcome,
        "contract": contract,
        "evidence_origin": dossier["evidence_origin"],
        "dossier_sha256": dossier["dossier_sha256"],
        "source_count": len(sources),
        "source_count_pass": source_count_pass,
        "qualified_source_count": len(qualified_sources),
        "unresolved_source_count": len(unresolved_sources),
        "failed_source_count": len(failed_sources),
        "qualified_sources": qualified_sources,
        "unresolved_sources": unresolved_sources,
        "failed_sources": failed_sources,
        "source_assessments": source_assessments,
        "missing_evidence": {
            "registered_matched_context_reencounters": all(
                int(item["matched_context_reencounter_count"]) == 0
                for item in sources
            ),
            "post_rollback_reencounters": all(
                int(item["post_rollback_reencounter_count"]) == 0
                for item in sources
            ),
            "disjoint_context_controls": all(
                int(item["disjoint_context_control_count"]) == 0
                for item in sources
            ),
        },
        "scientific_interpretation": {
            "contract_is_non_scalar_and_component_preserving": True,
            "keep_eligible_is_not_automatic_or_permanent_retention": True,
            "current_sg09_stage3c42_evidence_authorizes_keep": False,
            "current_evidence_requires_revert": bool(failed_sources),
            "current_evidence_is_unresolved_due_to_missing_reencounter_design": (
                panel_outcome == "UNRESOLVED"
            ),
        },
        "authorized_claims": [
            "A value-free retention evidence contract can use provenance, boundedness, reversibility, component-attributed expression, registered recurrence and context isolation without scalarizing Objective-Fact coordinates.",
            "Current SG-09 and Stage-3C-42 evidence passes proposal and bounded-write integrity but lacks preregistered matched-context, post-rollback and disjoint-context re-encounters.",
            "The current evidence is UNRESOLVED rather than KEEP_ELIGIBLE or REVERT_REQUIRED.",
        ],
        "forbidden_claims": [
            "Any Objective-Fact coordinate or direction has engine-defined positive value.",
            "UNRESOLVED defaults to keep, permanent retention or learned weight.",
            "A nonzero temporary-write effect alone authorizes persistence.",
            "KEEP_ELIGIBLE would prove fitness, natural selection, cognition or semantic truth.",
        ],
        "next_stage": (
            "A separate preregistered bounded retention-evidence qualification may collect matched-context recurrence, post-rollback re-encounter and disjoint-context controls. It must remain temporary and may not implement permanent keep/revert."
        ),
        "automatic_keep_or_revert_authorized": False,
        "permanent_retention_authorized": False,
        "value_or_fitness_claim_authorized": False,
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    return assessment



def render_summary(assessment: dict[str, Any]) -> str:
    lines = [
        "# SG-03 value-free retention evidence contract",
        "",
        f"- status: `{assessment['status']}`",
        f"- panel outcome: `{assessment['panel_outcome']}`",
        f"- independent sources: `{assessment['source_count']}`",
        f"- KEEP_ELIGIBLE sources: `{assessment['qualified_source_count']}`",
        f"- UNRESOLVED sources: `{assessment['unresolved_source_count']}`",
        f"- REVERT_REQUIRED sources: `{assessment['failed_source_count']}`",
        "",
        "Current SG-09/Stage-3C-42 evidence passes proposal provenance, bounded-write, rollback-trace and downstream component-attribution integrity, but it does not contain preregistered matched-context re-encounters, post-rollback re-encounters, or disjoint-context retention controls.",
        "",
        "Therefore the current evidence is `UNRESOLVED`: it neither authorizes keep nor requires revert. `KEEP_ELIGIBLE` would authorize only a separate bounded persistence qualification study, never automatic or permanent retention.",
        "",
        f"- assessment SHA-256: `{assessment['assessment_sha256']}`",
    ]
    return "\n".join(lines) + "\n"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sg09-study-report", required=True)
    parser.add_argument("--sg09-assessment", required=True)
    parser.add_argument("--stage3c42-assessment", required=True)
    parser.add_argument("--target-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--dossier-output")
    parser.add_argument("--summary-output")
    args = parser.parse_args()

    sg09_study = _load_json(args.sg09_study_report)
    sg09_assessment = _load_json(args.sg09_assessment)
    stage3c42_assessment = _load_json(args.stage3c42_assessment)
    target_registry = _load_json(args.target_registry)
    _validate_checksum(sg09_study, "study_sha256", "SG-09 study")
    _validate_checksum(sg09_assessment, "assessment_sha256", "SG-09 assessment")
    _validate_checksum(
        stage3c42_assessment, "assessment_sha256", "Stage-3C-42 assessment"
    )
    _validate_checksum(target_registry, "registry_sha256", "SG-09 target registry")
    dossier = build_current_evidence_dossier(
        sg09_study=sg09_study,
        sg09_assessment=sg09_assessment,
        stage3c42_assessment=stage3c42_assessment,
        target_registry=target_registry,
    )
    assessment = evaluate_retention_contract(dossier)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(assessment, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if args.summary_output:
        summary_output = Path(args.summary_output)
        summary_output.parent.mkdir(parents=True, exist_ok=True)
        summary_output.write_text(render_summary(assessment), encoding="utf-8")
    if args.dossier_output:
        dossier_output = Path(args.dossier_output)
        dossier_output.parent.mkdir(parents=True, exist_ok=True)
        dossier_output.write_text(
            json.dumps(dossier, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
