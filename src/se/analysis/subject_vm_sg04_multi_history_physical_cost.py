"""Assess SG-04 extra-history Objective-Fact physical debit qualification."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_sg04_multi_history_physical_cost import (
    EXTRA_REFERENCE_BASE_COST_UNITS,
    EXTRA_REFERENCE_PER_COORDINATE_COST_UNITS,
    OBJECTIVE_FACT_WIDTH,
    SAFE_ENERGY_PER_COST_UNIT,
    SG04_COST_STUDY_SCHEMA,
)
from ..experiments.subject_vm_short_paired_study import _canonical_sha256

SG04_COST_ASSESSMENT_SCHEMA = (
    "se-subject-vm-sg04-multi-history-physical-cost-assessment-v1"
)


def _load(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text())
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _sha(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _validate_checksum(value: dict[str, Any], field: str, label: str) -> None:
    unsigned = dict(value)
    recorded = str(unsigned.pop(field, ""))
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _numeric_compare(left: Any, right: Any) -> tuple[float, list[str]]:
    maximum = 0.0
    non_numeric: list[str] = []

    def walk(a: Any, b: Any, path: str) -> None:
        nonlocal maximum
        if isinstance(a, dict) and isinstance(b, dict):
            if set(a) != set(b):
                non_numeric.append(path + ":keys")
                return
            for key in sorted(a):
                walk(a[key], b[key], f"{path}.{key}")
            return
        if isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                non_numeric.append(path + ":length")
                return
            for index, (aa, bb) in enumerate(zip(a, b, strict=True)):
                walk(aa, bb, f"{path}[{index}]")
            return
        if (
            isinstance(a, (int, float))
            and isinstance(b, (int, float))
            and not isinstance(a, bool)
            and not isinstance(b, bool)
        ):
            maximum = max(maximum, abs(float(a) - float(b)))
            return
        if a != b:
            non_numeric.append(path + ":value")

    walk(left, right, "root")
    return maximum, non_numeric


def _proposal_core(event: dict[str, Any]) -> dict[str, Any]:
    return {
        key: event[key]
        for key in (
            "event_id",
            "event_tick",
            "entity_id",
            "subject_id",
            "action_id",
            "success",
            "association",
            "current_objective_facts",
            "historical_objective_facts",
            "fact_contrast",
            "modulation",
            "edge_forward_gate_chain",
        )
    }


def _expected_cost(branch: dict[str, Any]) -> dict[str, Any]:
    extra = sum(
        max(len(event["association"]["selected_event_ids"]) - 1, 0)
        for event in branch["event_records"]
    )
    coordinates = extra * OBJECTIVE_FACT_WIDTH
    units = (
        extra * EXTRA_REFERENCE_BASE_COST_UNITS
        + coordinates * EXTRA_REFERENCE_PER_COORDINATE_COST_UNITS
    )
    return {
        "extra_references": int(extra),
        "extra_coordinates": int(coordinates),
        "cost_units": int(units),
        "physical_energy": float(units * SAFE_ENERGY_PER_COST_UNIT),
    }


def _energy_debit_residual(
    count_only: dict[str, Any], physical: dict[str, Any]
) -> float:
    left = {int(item["entity_id"]): item for item in count_only["final_energy_by_entity"]}
    right = {int(item["entity_id"]): item for item in physical["final_energy_by_entity"]}
    if set(left) != set(right):
        return float("inf")
    return max(
        (
            abs(
                (float(left[entity_id]["energy"]) - float(right[entity_id]["energy"]))
                - float(right[entity_id]["expected_cumulative_debit"])
            )
            for entity_id in left
        ),
        default=0.0,
    )


def assess_sg04_multi_history_physical_cost(
    study_report: str | Path,
    registry_path: str | Path,
) -> dict[str, Any]:
    study_path = Path(study_report).resolve()
    registry_file = Path(registry_path).resolve()
    study = _load(study_path)
    registry = _load(registry_file)
    if study.get("schema") != SG04_COST_STUDY_SCHEMA:
        raise ValueError("unsupported SG-04 physical-cost study")
    if registry.get("schema") != "se-subject-vm-sg04-multi-history-physical-cost-registry-v1":
        raise ValueError("unsupported SG-04 physical-cost registry")
    _validate_checksum(study, "study_sha256", "SG-04 physical-cost study")
    _validate_checksum(registry, "registry_sha256", "SG-04 physical-cost registry")
    if study["registry_sha256"] != registry["registry_sha256"]:
        raise ValueError("SG-04 physical-cost study/registry mismatch")

    branches = {
        (int(item["seed"]), str(item["profile"])): item
        for item in study["branches"]
    }
    seeds = sorted({seed for seed, _ in branches})
    required_profiles = {
        "top1-cost-disabled",
        "top1-cost-sham",
        "top2-count-only",
        "top2-physical",
    }
    if len(seeds) != 4 or any(
        {profile for candidate_seed, profile in branches if candidate_seed == seed}
        != required_profiles
        for seed in seeds
    ):
        raise ValueError("SG-04 physical-cost source/profile panel changed")

    proposal_tolerance = float(
        registry["qualification_contract"]["maximum_proposal_numeric_residual"]
    )
    energy_tolerance = float(
        registry["qualification_contract"][
            "maximum_energy_debit_residual_per_entity"
        ]
    )
    source_exact = {
        int(item["seed"]): bool(item["physical_state_exact"])
        for item in study["source_pairs"]
    }
    source_results: list[dict[str, Any]] = []
    for seed in seeds:
        top1_disabled = branches[(seed, "top1-cost-disabled")]
        top1_sham = branches[(seed, "top1-cost-sham")]
        top2_count = branches[(seed, "top2-count-only")]
        top2_physical = branches[(seed, "top2-physical")]

        top1_exact = (
            top1_disabled["physical_state_sha256"]
            == top1_sham["physical_state_sha256"]
            and top1_disabled["event_records"] == top1_sham["event_records"]
            and int(top1_disabled["total_cost_units"]) == 0
            and int(top1_sham["total_cost_units"]) == 0
        )
        count_events = {
            int(item["event_id"]): _proposal_core(item)
            for item in top2_count["event_records"]
        }
        physical_events = {
            int(item["event_id"]): _proposal_core(item)
            for item in top2_physical["event_records"]
        }
        proposal_maximum = float("inf")
        proposal_non_numeric: list[str] = ["event-identity"]
        if set(count_events) == set(physical_events):
            proposal_maximum = 0.0
            proposal_non_numeric = []
            for event_id in sorted(count_events):
                difference, mismatches = _numeric_compare(
                    count_events[event_id], physical_events[event_id]
                )
                proposal_maximum = max(proposal_maximum, difference)
                proposal_non_numeric.extend(
                    f"event-{event_id}:{item}" for item in mismatches
                )
        proposal_exact = (
            not proposal_non_numeric and proposal_maximum <= proposal_tolerance
        )
        action_exact = (
            top2_count["event_sequence_sha256"]
            == top2_physical["event_sequence_sha256"]
        )
        expected = _expected_cost(top2_physical)
        cost_exact = all(
            (
                int(top2_count["total_extra_references"])
                == int(top2_physical["total_extra_references"])
                == expected["extra_references"],
                int(top2_count["total_extra_coordinates"])
                == int(top2_physical["total_extra_coordinates"])
                == expected["extra_coordinates"],
                int(top2_count["total_cost_units"])
                == int(top2_physical["total_cost_units"])
                == expected["cost_units"],
                abs(
                    float(top2_count["total_physical_energy"])
                    - expected["physical_energy"]
                )
                <= 1e-12,
                abs(
                    float(top2_physical["total_physical_energy"])
                    - expected["physical_energy"]
                )
                <= 1e-12,
            )
        )
        count_only_ablation_exact = all(
            (not int(item["cost_units"]) or bool(item["settlement_ablated"]))
            for item in top2_count["cost_steps"]
        ) and all(
            not bool(item["settlement_ablated"])
            for item in top2_physical["cost_steps"]
        )
        energy_residual = _energy_debit_residual(top2_count, top2_physical)
        health = all(
            (
                int(top2_count["final_alive"]) == int(top2_count["initial_alive"]),
                int(top2_physical["final_alive"])
                == int(top2_physical["initial_alive"]),
                int(top2_count["deaths"]) == 0,
                int(top2_physical["deaths"]) == 0,
                float(top2_physical["final_minimum_energy"]) > 0.0,
            )
        )
        qualified = all(
            (
                source_exact[seed],
                top1_exact,
                proposal_exact,
                action_exact,
                cost_exact,
                count_only_ablation_exact,
                energy_residual <= energy_tolerance,
                health,
            )
        )
        source_results.append(
            {
                "seed": seed,
                "source_physical_state_exact": source_exact[seed],
                "top1_sham_exact": top1_exact,
                "top2_proposal_numeric_maximum_residual": proposal_maximum,
                "top2_proposal_non_numeric_mismatch_count": len(
                    proposal_non_numeric
                ),
                "top2_proposal_exact_within_tolerance": proposal_exact,
                "top2_action_event_sequence_exact": action_exact,
                "expected_cost": expected,
                "cost_count_reconstruction_exact": cost_exact,
                "count_only_ablation_exact": count_only_ablation_exact,
                "maximum_entity_energy_debit_residual": energy_residual,
                "short_horizon_health_passed": health,
                "qualified": qualified,
            }
        )

    qualified_count = sum(bool(item["qualified"]) for item in source_results)
    passed = qualified_count == 4
    assessment: dict[str, Any] = {
        "schema": SG04_COST_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": (
            "qualified-multi-history-extra-fact-read-physical-debit-safe-scale"
            if passed
            else "multi-history-extra-fact-read-physical-debit-not-qualified"
        ),
        "study_report": study_path.name,
        "study_report_file_sha256": _sha(study_path),
        "study_sha256": study["study_sha256"],
        "registry": registry_file.name,
        "registry_file_sha256": _sha(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "source_count": 4,
        "qualified_source_count": qualified_count,
        "source_results": source_results,
        "cost_contract": {
            "extra_reference_base_cost_units": EXTRA_REFERENCE_BASE_COST_UNITS,
            "extra_reference_per_coordinate_cost_units": (
                EXTRA_REFERENCE_PER_COORDINATE_COST_UNITS
            ),
            "objective_fact_width": OBJECTIVE_FACT_WIDTH,
            "cost_units_per_extra_reference": (
                EXTRA_REFERENCE_BASE_COST_UNITS
                + OBJECTIVE_FACT_WIDTH
                * EXTRA_REFERENCE_PER_COORDINATE_COST_UNITS
            ),
            "energy_per_cost_unit": SAFE_ENERGY_PER_COST_UNIT,
            "content_or_outcome_weighted": False,
            "similarity_weighted": False,
            "primary_reference_repriced": False,
            "ordinary_entity_energy_settlement_used": True,
            "settlement_phase": "post-objective-event-pre-death-planning",
        },
        "qualification_contract": {
            "source_physical_state_exact_count": sum(
                item["source_physical_state_exact"] for item in source_results
            ),
            "top1_sham_exact_count": sum(
                item["top1_sham_exact"] for item in source_results
            ),
            "top2_proposal_exact_count": sum(
                item["top2_proposal_exact_within_tolerance"]
                for item in source_results
            ),
            "top2_action_sequence_exact_count": sum(
                item["top2_action_event_sequence_exact"]
                for item in source_results
            ),
            "cost_reconstruction_exact_count": sum(
                item["cost_count_reconstruction_exact"]
                for item in source_results
            ),
            "short_horizon_health_passed_count": sum(
                item["short_horizon_health_passed"] for item in source_results
            ),
            "maximum_proposal_numeric_residual": max(
                item["top2_proposal_numeric_maximum_residual"]
                for item in source_results
            ),
            "maximum_entity_energy_debit_residual": max(
                item["maximum_entity_energy_debit_residual"]
                for item in source_results
            ),
            "proposal_tolerance": proposal_tolerance,
            "energy_debit_tolerance": energy_tolerance,
        },
        "scientific_interpretation": {
            "extra_fact_read_physical_debit_qualified_at_safe_scale": passed,
            "short_horizon_action_bridge_caused_by_cost": False,
            "turnover_health_qualified": False,
            "aggregation_normalization_placement_qualified": False,
            "runtime_top2_authorized": False,
            "multi_head_authorized": False,
            "retention_or_persistence_authorized": False,
        },
        "authorized_claims": [
            "References after the primary history can be priced by operation count without reading similarity, fact content, proposal direction, target identity or outcomes.",
            "At the frozen safe energy scale, the registered 11-tick four-source panel preserves the top-2 proposal/action sequence while settling the reconstructed debit into ordinary entity energy.",
            "Candidate-limit one incurs no extra-history debit and remains exactly neutral relative to the disabled configuration.",
        ],
        "forbidden_claims": [
            "The short-horizon panel qualifies turnover health or long-run evolutionary viability.",
            "The result selects equal-fact or equal-proposal normalization.",
            "The result authorizes runtime top-2, multi-head recall, persistence or permanent retention.",
            "The physical cost assigns value to any historical fact or proposal.",
        ],
        "next_stage": (
            "Normalization placement remains independently unresolved. Before any runtime multi-history authorization, run a separately preregistered source-health/turnover qualification using this fixed debit contract and a placement chosen without using the existing target outcomes."
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    return assessment


def _summary(value: dict[str, Any]) -> str:
    q = value["qualification_contract"]
    return "\n".join(
        [
            "# SG-04 multi-history physical read cost",
            "",
            f"- status: `{value['status']}`",
            f"- passed: `{str(value['passed']).lower()}`",
            f"- qualified sources: `{value['qualified_source_count']}/4`",
            f"- top-1 sham exact: `{q['top1_sham_exact_count']}/4`",
            f"- top-2 proposal exact: `{q['top2_proposal_exact_count']}/4`",
            f"- top-2 action sequence exact: `{q['top2_action_sequence_exact_count']}/4`",
            f"- cost reconstruction exact: `{q['cost_reconstruction_exact_count']}/4`",
            f"- short-horizon health: `{q['short_horizon_health_passed_count']}/4`",
            f"- maximum proposal residual: `{q['maximum_proposal_numeric_residual']}`",
            f"- maximum per-entity energy debit residual: `{q['maximum_entity_energy_debit_residual']}`",
            "",
            "This qualifies the count-only physical debit at the frozen safe scale. It does not select a normalization placement or authorize runtime top-2.",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    assessment = assess_sg04_multi_history_physical_cost(
        args.study_report, args.registry
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n")
    if args.summary_output:
        summary = Path(args.summary_output)
        summary.parent.mkdir(parents=True, exist_ok=True)
        summary.write_text(_summary(assessment))
    print(
        json.dumps(
            {
                "passed": assessment["passed"],
                "status": assessment["status"],
                "assessment_sha256": assessment["assessment_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
