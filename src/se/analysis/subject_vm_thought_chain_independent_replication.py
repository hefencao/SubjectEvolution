"""Assess the frozen new-seed 256-founder independent replication.

The paired 256-founder scale repair only established support-substrate
adequacy.  This assessment accepts a disjoint six-seed panel and never pools
scale-repair observations into replication pass/fail.  A pass authorizes only
the bounded no-communication, single-cue delayed-contingency effectiveness
claim registered by the underlying 1920-tick design.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_chain_long_horizon_effectiveness import (
    INDEPENDENT_REPLICATION_REGISTRY_SCHEMA,
    STUDY_SCHEMA,
    load_registry,
)
from .subject_vm_thought_chain_long_horizon_effectiveness import assess as assess_formal

ASSESSMENT_SCHEMA = (
    "se-subject-vm-thought-chain-independent-replication-256-assessment-v1"
)
EXPECTED_SEEDS = (14301, 14302, 14303, 14304, 14305, 14306)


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
    scale_assessment_path: str | Path,
) -> dict[str, Any]:
    registry = load_registry(registry_path)
    if registry.get("schema") != INDEPENDENT_REPLICATION_REGISTRY_SCHEMA:
        raise ValueError("independent-replication assessment requires the replication registry")
    scale = _load(scale_assessment_path)
    _validate_canonical(scale, "assessment_sha256", "support-scale assessment")
    if scale.get("status") != "qualified-256-founder-reservoir-support-scale":
        raise ValueError("support scale is not qualified")
    if scale.get("passed") is not True:
        raise ValueError("support-scale assessment must pass")
    if not bool(scale.get("independent_replication_authorized")):
        raise ValueError("support-scale assessment did not authorize replication")

    study = _load(study_report)
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported independent-replication study schema")
    candidate = assess_formal(study_report, registry_path)
    sources = study.get("source_records", [])
    source_seed_panel_exact = tuple(int(item.get("seed", -1)) for item in sources) == EXPECTED_SEEDS
    source_population_exact = (
        len(sources) == 6
        and all(int(item.get("initial_alive", -1)) == 256 for item in sources)
    )
    reservoir_partition_exact = (
        len(sources) == 6
        and all(
            len(item.get("reservoirs", [])) == 16
            and all(
                len(slot.get("lineage_ids", [])) == 16
                for slot in item.get("reservoirs", [])
            )
            for item in sources
        )
    )
    scale_seed_panel = tuple(
        int(value) for value in registry["replication_contract"]["scale_repair_seed_panel"]
    )
    replication_seed_panel = tuple(int(value) for value in registry["source_panel"])
    seed_panels_disjoint = not set(scale_seed_panel).intersection(replication_seed_panel)
    scale_not_used_for_pass_fail = not bool(
        registry.get("scale_repair_panel_used_for_replication_pass_fail", True)
    )

    passed = bool(
        candidate["passed"]
        and source_seed_panel_exact
        and source_population_exact
        and reservoir_partition_exact
        and seed_panels_disjoint
        and scale_not_used_for_pass_fail
        and candidate["paired_support_contract"]["every_episode_common_support_passed"]
        and int(candidate["paired_support_contract"]["minimum_common_support_observed"])
        >= 8
        and candidate["mechanism_contract"]["all_four_blocks_passed"]
        and candidate["cost_contract"]["passed"]
        and candidate["environment_contract"]["passed"]
        and candidate["causal_validity_contract"]["reactive_all_ready"]
        and candidate["causal_validity_contract"]["delayed_all_ready"]
        and candidate["registered_ecological_consequence"]["passed"]
    )
    status = (
        "qualified-independent-256-founder-long-horizon-thought-chain-replication"
        if passed
        else "independent-256-founder-long-horizon-thought-chain-replication-not-qualified"
    )
    payload: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "candidate_study_sha256": candidate["study_sha256"],
        "candidate_registry_sha256": registry["registry_sha256"],
        "support_scale_authorization": {
            "study_sha256": scale["candidate_study_sha256"],
            "assessment_sha256": scale["assessment_sha256"],
            "status": scale["status"],
            "minimum_common_support_observed": scale["candidate_256"][
                "minimum_common_support_observed"
            ],
            "used_for_replication_pass_fail": False,
        },
        "replication_identity": {
            "source_panel": list(replication_seed_panel),
            "scale_repair_source_panel": list(scale_seed_panel),
            "source_seed_panel_exact": source_seed_panel_exact,
            "seed_panels_disjoint": seed_panels_disjoint,
            "initial_population": 256,
            "reservoir_partition": "16x16",
            "source_population_exact": source_population_exact,
            "reservoir_partition_exact": reservoir_partition_exact,
            "same_frozen_world_task_hazard_cost_and_support_contract": True,
        },
        "replication_formal_assessment": candidate,
        "authorized_claims": [
            "the preregistered ordered own-ThoughtEvent chain effect is independently replicated on a disjoint six-seed 256-founder panel if and only if this assessment passes",
            "the claim is bounded to the no-communication, single-cue delayed-contingency environment and five registered thought controls",
            "ecological outcomes remain separate outcome families without scalarization",
        ],
        "forbidden_claims": [
            "the historical 128-founder result passed",
            "the paired scale-repair panel is itself an independent replication",
            "a universal demographic, resource-acquisition or fitness advantage",
            "natural selection, language, general intelligence, communication benefit or two-cue compositional reasoning",
            "a production runtime default change",
        ],
        "long_horizon_thought_chain_effectiveness_claim_authorized": passed,
        "demographic_benefit_claim_authorized": False,
        "fitness_or_natural_selection_claim_authorized": False,
        "communication_panel_authorized": False,
        "secondary_two_cue_panel_authorized": False,
        "runtime_default_change_authorized": False,
        "next_stage": (
            "Freeze the independently replicated no-communication long-horizon result, then build and qualify ThoughtEvent/SignalEvent mapping before a separate communication factorial."
            if passed
            else
            "Freeze the failed independent replication boundary; do not replace seeds, lower support, tune resources, hazard or thought cost, or pool the scale-repair panel."
        ),
    }
    payload["assessment_sha256"] = _canonical_sha256(payload)
    return payload


def summary_markdown(payload: dict[str, Any]) -> str:
    formal = payload["replication_formal_assessment"]
    return "\n".join(
        [
            "# 256-founder independent thought-chain replication",
            "",
            f"- status: `{payload['status']}`",
            f"- passed: `{str(payload['passed']).lower()}`",
            f"- study SHA-256: `{payload['candidate_study_sha256']}`",
            f"- assessment SHA-256: `{payload['assessment_sha256']}`",
            f"- minimum common support: `{formal['paired_support_contract']['minimum_common_support_observed']}`",
            f"- all four mechanism blocks: `{str(formal['mechanism_contract']['all_four_blocks_passed']).lower()}`",
            f"- reactive validity: `{formal['causal_validity_contract']['reactive_ready_count']}/30`",
            f"- delayed validity: `{formal['causal_validity_contract']['delayed_ready_count']}/30`",
            "",
            "The paired scale-repair observations do not enter replication pass/fail.",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--scale-assessment", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, args.registry, args.scale_assessment)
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
