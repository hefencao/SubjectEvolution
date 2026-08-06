"""Compact SG-04 fixed-bootstrap addressing sensitivity assessment."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_sg04_addressing_sensitivity import SG04_STUDY_SCHEMA
from ..experiments.subject_vm_short_paired_study import _canonical_sha256

SG04_ASSESSMENT_SCHEMA = "se-subject-vm-sg04-addressing-sensitivity-assessment-v1"
_PROFILES = ("latest-top1", "oldest-top1", "latest-top2", "oldest-top2")
_TOL = 1.0e-7


def _load(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _file_sha(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _validate_canonical(payload: dict[str, Any], field: str, label: str) -> None:
    recorded = str(payload.get(field, ""))
    unsigned = dict(payload)
    unsigned.pop(field, None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _sign(value: float) -> int:
    if abs(float(value)) <= _TOL:
        return 0
    return 1 if float(value) > 0.0 else -1


def _event_index(branch: dict[str, Any]) -> dict[int, dict[str, Any]]:
    result = {int(item["event_id"]): item for item in branch["event_records"]}
    if len(result) != len(branch["event_records"]):
        raise ValueError("SG-04 branch contains duplicate event IDs")
    return result


def _target_identity(event: dict[str, Any]) -> tuple[int, int, int]:
    chain = event["edge_forward_gate_chain"]
    return (
        int(chain["target_kind"]),
        int(chain["target_index"]),
        int(chain["target_id"]),
    )


def _proposal_core(event: dict[str, Any]) -> dict[str, Any]:
    association = event["association"]
    modulation = event["modulation"]
    chain = event["edge_forward_gate_chain"]
    return {
        "selected_event_ids": [int(v) for v in association["selected_event_ids"]],
        "selected_event_ticks": [int(v) for v in association["selected_event_ticks"]],
        "selected_delay_ticks": [int(v) for v in association["selected_delay_ticks"]],
        "modulation_proposed": bool(modulation["proposed"]),
        "modulation_signal": float(modulation["signal"]),
        "modulation_vector": [float(v) for v in modulation["vector"]],
        "target_identity": list(_target_identity(event)),
        "transaction_prepared": bool(chain["transaction_prepared"]),
        "bounded_delta": float(chain["bounded_delta"]),
    }


def assess_sg04_addressing_sensitivity(
    study_report: str | Path,
    registry_path: str | Path,
    source_registry_path: str | Path,
) -> dict[str, Any]:
    study_file = Path(study_report).resolve()
    registry_file = Path(registry_path).resolve()
    source_registry_file = Path(source_registry_path).resolve()
    study = _load(study_file)
    registry = _load(registry_file)
    source_registry = _load(source_registry_file)
    if study.get("schema") != SG04_STUDY_SCHEMA:
        raise ValueError("unsupported SG-04 study report")
    if registry.get("schema") != "se-subject-vm-sg04-addressing-sensitivity-registry-v1":
        raise ValueError("unsupported SG-04 registry")
    _validate_canonical(study, "study_sha256", "SG-04 study")
    _validate_canonical(registry, "registry_sha256", "SG-04 registry")
    if str(study["registry_sha256"]) != str(registry["registry_sha256"]):
        raise ValueError("SG-04 study/registry identity mismatch")
    if str(study["source_registry_sha256"]) != str(source_registry["registry_sha256"]):
        raise ValueError("SG-04 source registry identity mismatch")
    if (int(study["source_count"]), int(study["profile_count"]), int(study["branch_count"])) != (4, 4, 16):
        raise ValueError("SG-04 branch panel changed")

    target_ids: dict[int, list[int]] = {}
    for item in source_registry["target_mode_events"]:
        if str(item["mode"]) == "aligned":
            target_ids.setdefault(int(item["seed"]), []).append(int(item["target_event_id"]))
    if sum(len(values) for values in target_ids.values()) != 20:
        raise ValueError("SG-04 aligned target panel changed")

    branches = {
        (int(item["seed"]), str(item["profile"])): item
        for item in study["branches"]
    }
    expected_keys = {
        (seed, profile)
        for seed in target_ids
        for profile in _PROFILES
    }
    branch_identity_exact = set(branches) == expected_keys

    target_event_coverage_exact = True
    physical_neutral_sources: list[int] = []
    tie_break_robust_sources: list[int] = []
    primary_identity_robust_sources: list[int] = []
    structurally_robust_sources: list[int] = []
    per_source: list[dict[str, Any]] = []
    total_tie_break_changed = 0
    total_primary_changed = 0
    total_selected_set_changed = 0
    total_signal_changed = 0
    total_delta_changed = 0
    total_transaction_changed = 0
    total_target_changed = 0
    total_sign_changed = 0
    sign_transition_counter: Counter[tuple[int, int]] = Counter()
    maximum_absolute_delta_difference = 0.0

    for seed in sorted(target_ids):
        profile_branches = {profile: branches[(seed, profile)] for profile in _PROFILES}
        hashes = {str(item["physical_state_sha256"]) for item in profile_branches.values()}
        actions = {
            tuple(int(v) for v in item["action_counts_since_source"])
            for item in profile_branches.values()
        }
        physical_exact = len(hashes) == 1 and len(actions) == 1
        if physical_exact:
            physical_neutral_sources.append(seed)
        indices = {profile: _event_index(item) for profile, item in profile_branches.items()}
        required = set(target_ids[seed])
        if any(not required.issubset(index) for index in indices.values()):
            target_event_coverage_exact = False

        source_tie_break_exact = True
        source_primary_exact = True
        source_structural_exact = True
        source_details: list[dict[str, Any]] = []
        for event_id in sorted(required):
            events = {profile: indices[profile][event_id] for profile in _PROFILES}
            latest_top1 = events["latest-top1"]
            oldest_top1 = events["oldest-top1"]
            latest_top2 = events["latest-top2"]
            oldest_top2 = events["oldest-top2"]
            current_core = _proposal_core(latest_top1)
            oldest_top1_core = _proposal_core(oldest_top1)
            latest_top2_core = _proposal_core(latest_top2)
            oldest_top2_core = _proposal_core(oldest_top2)

            top1_tie_exact = current_core == oldest_top1_core
            top2_tie_exact = latest_top2_core == oldest_top2_core
            tie_exact = top1_tie_exact and top2_tie_exact
            if not tie_exact:
                total_tie_break_changed += 1
                source_tie_break_exact = False

            primary_ids = []
            for profile in _PROFILES:
                selected = events[profile]["association"]["selected_event_ids"]
                primary_ids.append(None if not selected else int(selected[0]))
            primary_exact = len(set(primary_ids)) == 1
            if not primary_exact:
                total_primary_changed += 1
                source_primary_exact = False

            selected_set_changed = (
                current_core["selected_event_ids"] != latest_top2_core["selected_event_ids"]
            )
            signal_changed = abs(
                float(current_core["modulation_signal"])
                - float(latest_top2_core["modulation_signal"])
            ) > _TOL
            delta_difference = abs(
                float(current_core["bounded_delta"])
                - float(latest_top2_core["bounded_delta"])
            )
            delta_changed = delta_difference > _TOL
            transaction_changed = (
                bool(current_core["transaction_prepared"])
                != bool(latest_top2_core["transaction_prepared"])
            )
            target_changed = (
                current_core["target_identity"] != latest_top2_core["target_identity"]
            )
            baseline_sign = _sign(float(current_core["bounded_delta"]))
            top2_sign = _sign(float(latest_top2_core["bounded_delta"]))
            sign_changed = baseline_sign != top2_sign
            sign_transition_counter[(baseline_sign, top2_sign)] += 1
            structural_exact = not (transaction_changed or target_changed or sign_changed)
            if not structural_exact:
                source_structural_exact = False

            total_selected_set_changed += int(selected_set_changed)
            total_signal_changed += int(signal_changed)
            total_delta_changed += int(delta_changed)
            total_transaction_changed += int(transaction_changed)
            total_target_changed += int(target_changed)
            total_sign_changed += int(sign_changed)
            maximum_absolute_delta_difference = max(
                maximum_absolute_delta_difference, delta_difference
            )
            source_details.append(
                {
                    "target_event_id": event_id,
                    "tie_break_exact": tie_exact,
                    "primary_history_identity_exact": primary_exact,
                    "latest_top1_selected_event_ids": current_core["selected_event_ids"],
                    "latest_top2_selected_event_ids": latest_top2_core["selected_event_ids"],
                    "selected_set_changed_under_top2": selected_set_changed,
                    "modulation_signal_changed_under_top2": signal_changed,
                    "bounded_delta_changed_under_top2": delta_changed,
                    "transaction_availability_changed_under_top2": transaction_changed,
                    "target_identity_changed_under_top2": target_changed,
                    "bounded_delta_sign_changed_under_top2": sign_changed,
                    "latest_top1_bounded_delta": current_core["bounded_delta"],
                    "latest_top2_bounded_delta": latest_top2_core["bounded_delta"],
                    "latest_top1_transaction_prepared": current_core["transaction_prepared"],
                    "latest_top2_transaction_prepared": latest_top2_core["transaction_prepared"],
                }
            )

        if source_tie_break_exact:
            tie_break_robust_sources.append(seed)
        if source_primary_exact:
            primary_identity_robust_sources.append(seed)
        if source_structural_exact:
            structurally_robust_sources.append(seed)
        per_source.append(
            {
                "seed": seed,
                "physical_neutral": physical_exact,
                "tie_break_robust": source_tie_break_exact,
                "primary_history_identity_robust": source_primary_exact,
                "top1_top2_structurally_robust": source_structural_exact,
                "target_details": source_details,
            }
        )

    physical_neutral = len(physical_neutral_sources) == 4
    tie_break_robust = len(tie_break_robust_sources) == 4
    primary_identity_robust = len(primary_identity_robust_sources) == 4
    structural_robust = len(structurally_robust_sources) == 4
    audit_integrity = bool(branch_identity_exact and target_event_coverage_exact and physical_neutral)
    addressing_generalization_qualified = bool(
        audit_integrity and tie_break_robust and primary_identity_robust and structural_robust
    )
    if not audit_integrity:
        status = "sg04-addressing-audit-integrity-failed"
    elif addressing_generalization_qualified:
        status = "qualified-sg04-fixed-bootstrap-addressing-invariant"
    elif tie_break_robust and primary_identity_robust and not structural_robust:
        status = "sg04-primary-history-and-tie-break-stable-but-top2-allocation-structurally-sensitive"
    else:
        status = "sg04-fixed-bootstrap-addressing-identity-sensitive"

    assessment: dict[str, Any] = {
        "schema": SG04_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": addressing_generalization_qualified,
        "audit_integrity_passed": audit_integrity,
        "status": status,
        "study_report": study_file.name,
        "study_report_file_sha256": _file_sha(study_file),
        "study_sha256": study["study_sha256"],
        "registry": registry_file.name,
        "registry_file_sha256": _file_sha(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "source_registry": source_registry_file.name,
        "source_registry_file_sha256": _file_sha(source_registry_file),
        "source_registry_sha256": source_registry["registry_sha256"],
        "integrity_contract": {
            "source_count": 4,
            "profile_count": 4,
            "branch_count": 16,
            "target_event_count": 20,
            "branch_identity_exact": branch_identity_exact,
            "target_event_coverage_exact": target_event_coverage_exact,
            "physical_neutral_source_count": len(physical_neutral_sources),
            "required_physical_neutral_source_count": 4,
            "physical_neutral": physical_neutral,
            "read_only_control_only": bool(study["read_only_control_only"]),
            "runtime_graph_write": bool(study["runtime_graph_write"]),
            "retention_write": bool(study["retention_write"]),
        },
        "addressing_contract": {
            "tie_break_robust_source_count": len(tie_break_robust_sources),
            "required_tie_break_robust_source_count": 4,
            "primary_history_identity_robust_source_count": len(primary_identity_robust_sources),
            "required_primary_history_identity_robust_source_count": 4,
            "top1_top2_structurally_robust_source_count": len(structurally_robust_sources),
            "required_structurally_robust_source_count": 4,
            "tie_break_changed_target_count": total_tie_break_changed,
            "primary_history_changed_target_count": total_primary_changed,
            "top2_selected_set_changed_target_count": total_selected_set_changed,
            "top2_modulation_signal_changed_target_count": total_signal_changed,
            "top2_bounded_delta_changed_target_count": total_delta_changed,
            "top2_transaction_availability_changed_target_count": total_transaction_changed,
            "top2_target_identity_changed_target_count": total_target_changed,
            "top2_bounded_delta_sign_changed_target_count": total_sign_changed,
            "top2_sign_transitions": [
                {"from": int(pair[0]), "to": int(pair[1]), "count": int(count)}
                for pair, count in sorted(sign_transition_counter.items())
            ],
            "maximum_absolute_top1_top2_delta_difference": maximum_absolute_delta_difference,
            "tie_break_robust": tie_break_robust,
            "primary_history_identity_robust": primary_identity_robust,
            "top1_top2_structurally_robust": structural_robust,
            "addressing_generalization_qualified": addressing_generalization_qualified,
        },
        "per_source": per_source,
        "scientific_interpretation": {
            "latest_vs_oldest_tie_break_changes_registered_chain": not tie_break_robust,
            "primary_top1_history_identity_depends_on_candidate_limit": not primary_identity_robust,
            "multi_history_equal_allocation_changes_proposal_structure": not structural_robust,
            "current_top1_results_generalize_to_top2": addressing_generalization_qualified,
            "top2_or_multi_head_runtime_authorized": False,
            "best_profile_selected_from_outcomes": False,
        },
        "authorized_claims": [
            "The four registered addressing profiles are physically neutral on the frozen four-source panel.",
            "Latest versus oldest tie-breaking is exact on the twenty registered target events because the ranked candidate identities are unchanged.",
            "The primary historical event remains the same under top-2 allocation on this panel.",
            "Equal aggregation of a second historical candidate can change modulation, transaction availability, target binding or bounded-delta sign even when the primary historical event is unchanged.",
        ],
        "forbidden_claims": [
            "Top-2, oldest or any other profile is better, more valuable or more fit.",
            "The current top-1 SG-09/SG-03 evidence generalizes to multi-history or multi-head recall.",
            "The panel authorizes a runtime addressing change, retention, persistence or language semantics.",
        ],
        "next_stage": (
            "Do not promote top-2 or multi-history addressing. SG-04 is resolved only for tie-break invariance and primary-history identity on the frozen fixed-bootstrap panel; candidate allocation remains structurally sensitive. Any multi-history implementation requires a separate one-proposal aggregation contract and source-health qualification."
        ),
        "runtime_addressing_change_authorized": False,
        "multi_history_or_multi_head_authorized": False,
        "retention_authorized": False,
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    return assessment


def summary_markdown(assessment: dict[str, Any]) -> str:
    integrity = assessment["integrity_contract"]
    contract = assessment["addressing_contract"]
    return "\n".join(
        [
            "# SG-04 fixed-bootstrap addressing sensitivity",
            "",
            f"- status: `{assessment['status']}`",
            f"- audit integrity: `{str(assessment['audit_integrity_passed']).lower()}`",
            f"- addressing generalization qualified: `{str(assessment['passed']).lower()}`",
            f"- study SHA-256: `{assessment['study_sha256']}`",
            f"- assessment SHA-256: `{assessment['assessment_sha256']}`",
            "",
            "## Exactness",
            "",
            f"- physical-neutral sources: `{integrity['physical_neutral_source_count']}/4`",
            f"- tie-break robust sources: `{contract['tie_break_robust_source_count']}/4`",
            f"- primary-history robust sources: `{contract['primary_history_identity_robust_source_count']}/4`",
            f"- top1/top2 structurally robust sources: `{contract['top1_top2_structurally_robust_source_count']}/4`",
            "",
            "## Top-2 sensitivity",
            "",
            f"- selected set changed targets: `{contract['top2_selected_set_changed_target_count']}/20`",
            f"- modulation signal changed targets: `{contract['top2_modulation_signal_changed_target_count']}/20`",
            f"- bounded delta changed targets: `{contract['top2_bounded_delta_changed_target_count']}/20`",
            f"- transaction availability changed targets: `{contract['top2_transaction_availability_changed_target_count']}/20`",
            f"- target identity changed targets: `{contract['top2_target_identity_changed_target_count']}/20`",
            f"- bounded-delta sign changed targets: `{contract['top2_bounded_delta_sign_changed_target_count']}/20`",
            "",
            "No profile is selected as better. Runtime top-2/multi-history addressing remains unauthorized.",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--source-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    assessment = assess_sg04_addressing_sensitivity(
        args.study_report, args.registry, args.source_registry
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n")
    if args.summary_output:
        Path(args.summary_output).write_text(summary_markdown(assessment), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": assessment["passed"],
                "audit_integrity_passed": assessment["audit_integrity_passed"],
                "status": assessment["status"],
                "assessment_sha256": assessment["assessment_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
