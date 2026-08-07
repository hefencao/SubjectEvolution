"""Assess the preregistered 256-founder support-scale repair panel.

The historical 128-founder 1920-tick panel remains formally NOT QUALIFIED
because its every-episode common-reservoir support fell below the frozen floor
of eight.  This analysis evaluates a paired 256-founder candidate with the
same six seeds, ecology, task schedule, hazards, thought costs and support
floor.  A pass qualifies only the support substrate and authorizes a new-seed
independent replication; it never retroactively changes the historical result.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_chain_long_horizon_effectiveness import (
    STUDY_SCHEMA,
    SUPPORT_SCALE_REGISTRY_SCHEMA,
    load_registry,
)
from .subject_vm_thought_chain_long_horizon_effectiveness import assess as assess_formal

ASSESSMENT_SCHEMA = "se-subject-vm-thought-chain-support-scale-adequacy-assessment-v1"


def _load(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _validate_canonical(payload: dict[str, Any], field: str, label: str) -> None:
    unsigned = dict(payload)
    recorded = str(unsigned.pop(field, ""))
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def assess(
    study_report: str | Path,
    registry_path: str | Path,
    baseline_assessment_path: str | Path,
) -> dict[str, Any]:
    registry = load_registry(registry_path)
    if registry.get("schema") != SUPPORT_SCALE_REGISTRY_SCHEMA:
        raise ValueError("support-scale assessment requires the 256-founder registry")
    baseline = _load(baseline_assessment_path)
    _validate_canonical(baseline, "assessment_sha256", "128-founder assessment")
    if baseline.get("status") != "long-horizon-ordered-thought-chain-effectiveness-not-qualified":
        raise ValueError("unexpected 128-founder baseline status")
    if baseline.get("passed") is not False:
        raise ValueError("128-founder baseline must remain not qualified")
    if int(baseline["paired_support_contract"]["required_floor"]) != 8:
        raise ValueError("historical support floor changed")
    if int(baseline["paired_support_contract"]["minimum_common_support_observed"]) != 6:
        raise ValueError("historical support failure identity changed")

    study = _load(study_report)
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported support-scale study schema")
    candidate = assess_formal(study_report, registry_path)
    sources = study.get("source_records", [])
    source_population_exact = (
        len(sources) == 6
        and all(int(item.get("initial_alive", -1)) == 256 for item in sources)
    )
    reservoir_partition_exact = (
        len(sources) == 6
        and all(
            len(item.get("reservoirs", [])) == 16
            and all(len(slot.get("lineage_ids", [])) == 16 for slot in item.get("reservoirs", []))
            for item in sources
        )
    )
    candidate_all_gates = bool(candidate["passed"])
    support_passed = bool(candidate["paired_support_contract"]["every_episode_common_support_passed"])
    candidate_minimum = int(candidate["paired_support_contract"]["minimum_common_support_observed"])
    required_floor = int(candidate["paired_support_contract"]["required_floor"])
    passed = bool(
        source_population_exact
        and reservoir_partition_exact
        and required_floor == 8
        and support_passed
        and candidate_minimum >= required_floor
        and candidate_all_gates
        and candidate["mechanism_contract"]["all_four_blocks_passed"]
        and candidate["cost_contract"]["passed"]
        and candidate["environment_contract"]["passed"]
        and candidate["causal_validity_contract"]["reactive_all_ready"]
        and candidate["causal_validity_contract"]["delayed_all_ready"]
        and candidate["registered_ecological_consequence"]["passed"]
    )
    status = (
        "qualified-256-founder-reservoir-support-scale"
        if passed
        else "256-founder-reservoir-support-scale-not-qualified"
    )
    payload: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "candidate_study_sha256": candidate["study_sha256"],
        "candidate_registry_sha256": registry["registry_sha256"],
        "baseline_128": {
            "study_sha256": baseline["study_sha256"],
            "assessment_sha256": baseline["assessment_sha256"],
            "status": baseline["status"],
            "initial_population": 128,
            "reservoir_partition": "16x8",
            "required_support_floor": 8,
            "minimum_common_support_observed": 6,
            "all_four_mechanism_blocks_passed": bool(
                baseline["mechanism_contract"]["all_four_blocks_passed"]
            ),
            "formal_result_reclassified": False,
        },
        "candidate_256": {
            "initial_population": 256,
            "reservoir_partition": "16x16",
            "source_population_exact": source_population_exact,
            "reservoir_partition_exact": reservoir_partition_exact,
            "required_support_floor": required_floor,
            "minimum_common_support_observed": candidate_minimum,
            "every_episode_common_support_passed": support_passed,
            "all_original_non_support_gates_passed": candidate_all_gates,
            "formal_panel_assessment": candidate,
        },
        "scale_contrast": {
            "changed_factor": "founder population and lineages per fixed reservoir",
            "population_multiplier": 2.0,
            "reservoir_width_multiplier": 2.0,
            "minimum_support_change": candidate_minimum - 6,
            "same_seed_panel": True,
            "same_world_geometry_and_max_entities": True,
            "same_resources_hazards_task_schedule_costs_and_support_floor": True,
            "single_resource_tuning_used": False,
        },
        "authorized_claims": [
            "the 256-founder substrate is adequate for the frozen 1920-tick paired-reservoir support contract if and only if this assessment passes",
            "the 32-entity field in the short P3 task template is not the ecological source population",
        ],
        "forbidden_claims": [
            "the historical 128-founder formal result passed",
            "the support floor may be lowered from eight to six",
            "the scale-repair panel is an independent replication",
            "long-horizon thought-chain effectiveness, fitness, natural selection, communication or language is qualified from this scale repair alone",
        ],
        "independent_replication_authorized": passed,
        "long_horizon_effectiveness_claim_authorized": False,
        "next_stage": (
            "Run a new six-seed 256-founder independent replication with the same frozen 1920-tick design before considering a long-horizon effectiveness claim."
            if passed
            else
            "Keep the 128-founder result not qualified and do not tune resources, support floor, hazard or thought cost; inspect the failed 256-founder gate."
        ),
    }
    payload["assessment_sha256"] = _canonical_sha256(payload)
    return payload


def summary_markdown(payload: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# 256-founder thought-chain support-scale adequacy",
            "",
            f"- status: `{payload['status']}`",
            f"- passed: `{str(payload['passed']).lower()}`",
            f"- 128-founder minimum support: `{payload['baseline_128']['minimum_common_support_observed']}`",
            f"- 256-founder minimum support: `{payload['candidate_256']['minimum_common_support_observed']}`",
            f"- frozen support floor: `{payload['candidate_256']['required_support_floor']}`",
            f"- independent replication authorized: `{str(payload['independent_replication_authorized']).lower()}`",
            "",
            "The historical 128-founder result remains not qualified regardless of this scale-repair result.",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--baseline-assessment", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, args.registry, args.baseline_assessment)
    _write_json(Path(args.output), result)
    if args.summary_output:
        Path(args.summary_output).write_text(summary_markdown(result), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": result["passed"],
                "status": result["status"],
                "assessment_sha256": result["assessment_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
