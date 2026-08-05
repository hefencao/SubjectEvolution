"""Assess T11 shared-source neutral drift versus downstream selection separation."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t11_selection_separation import T11_STUDY_SCHEMA

T11_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t11-selection-separation-assessment-v1"


def _q(values: list[float]) -> dict[str, float]:
    array = np.asarray(values, dtype=np.float64)
    return {
        "min": float(np.min(array)),
        "median": float(np.median(array)),
        "max": float(np.max(array)),
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T11_STUDY_SCHEMA:
        raise ValueError("unsupported T11 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T11 study checksum mismatch")
    records = report["seed_records"]
    if len(records) < 3:
        raise ValueError("T11 requires at least three seeds")

    arms = (
        "neutral-drift",
        "maintenance-cost-conditioned",
        "downstream-expression-conditioned",
        "permuted-expression-control",
    )
    shared_source_exact = all(
        len({record["arms"][arm]["shared_source_checkpoint_sha256"] for arm in arms}) == 1
        and len({record["arms"][arm]["shared_source_structure_sha256"] for arm in arms}) == 1
        and all(record["arms"][arm]["initial_source_exact"] for arm in arms)
        for record in records
    )
    population_matched = all(
        all(
            arm["total_births"] == 64
            and all(
                generation["population_before"] == 16
                and generation["births"] == 16
                and generation["deaths"] == 16
                and generation["population_after"] == 16
                and generation["pair_count"] == 8
                for generation in arm["generation_records"]
            )
            for arm in record["arms"].values()
        )
        for record in records
    )
    exact_inheritance = all(
        all(
            all(generation["exact_structural_inheritance"] for generation in arm["generation_records"])
            and arm["branch_mutation_enabled"] is False
            and int(arm["recall_accounting"]["mutated_births"]) == int(
                record["arms"]["neutral-drift"]["recall_accounting"]["mutated_births"]
            )
            for arm in record["arms"].values()
        )
        for record in records
    )
    clone_checkpoint = all(
        arm["clone_exact"] and arm["checkpoint_exact"]
        for record in records
        for arm in record["arms"].values()
    )

    source_cost_ranges = [record["shared_source"]["maintenance_range"] for record in records]
    cost_variant_seed_count = sum(1 for low, high in source_cost_ranges if low != high)
    cost_axis_has_variation = cost_variant_seed_count > 0
    constant_cost_records = [
        record for record in records
        if record["shared_source"]["maintenance_range"][0]
        == record["shared_source"]["maintenance_range"][1]
    ]
    cost_arm_matches_neutral_on_constant_sources = all(
        record["arms"]["maintenance-cost-conditioned"]["final_structure_sha256"]
        == record["arms"]["neutral-drift"]["final_structure_sha256"]
        and record["arms"]["maintenance-cost-conditioned"]["final_expression_mean"]
        == record["arms"]["neutral-drift"]["final_expression_mean"]
        and record["arms"]["maintenance-cost-conditioned"]["final_maintenance_mean"]
        == record["arms"]["neutral-drift"]["final_maintenance_mean"]
        for record in constant_cost_records
    )
    cost_response_seed_count = sum(
        1 for record in records
        if record["arms"]["maintenance-cost-conditioned"]["final_structure_sha256"]
        != record["arms"]["neutral-drift"]["final_structure_sha256"]
    )
    cost_source_balanced_support = cost_variant_seed_count == len(records)

    identity_differentials = [
        float(g["expression_selection_differential"])
        for record in records
        for g in record["arms"]["downstream-expression-conditioned"]["generation_records"]
    ]
    expression_choice_monotone = all(value >= -1e-12 for value in identity_differentials)
    expression_choice_strict = all(
        any(float(g["expression_selection_differential"]) > 1e-8 for g in record["arms"]["downstream-expression-conditioned"]["generation_records"])
        for record in records
    )
    final_expression_advantage_vs_neutral = [
        float(record["arms"]["downstream-expression-conditioned"]["final_expression_mean"])
        - float(record["arms"]["neutral-drift"]["final_expression_mean"])
        for record in records
    ]
    final_expression_advantage_vs_permuted = [
        float(record["arms"]["downstream-expression-conditioned"]["final_expression_mean"])
        - float(record["arms"]["permuted-expression-control"]["final_expression_mean"])
        for record in records
    ]
    downstream_separation = (
        expression_choice_monotone
        and expression_choice_strict
        and all(value > 1e-8 for value in final_expression_advantage_vs_neutral)
        and all(value > 1e-8 for value in final_expression_advantage_vs_permuted)
    )
    standing_variation = all(
        int(record["shared_source"]["unique_structure_count"]) > 1
        and float(record["shared_source"]["expression_range"][1])
        > float(record["shared_source"]["expression_range"][0])
        for record in records
    )
    lineage_concentration = [
        float(record["arms"]["downstream-expression-conditioned"]["final_dominant_source_origin_fraction"])
        - float(record["arms"]["neutral-drift"]["final_dominant_source_origin_fraction"])
        for record in records
    ]
    no_natural_claim = all(
        record["interpretation_boundary"]["natural_selection_or_ecological_fitness"] is False
        and record["interpretation_boundary"]["downstream_expression_is_observer_probe_not_reward"] is True
        for record in records
    )

    passed = bool(
        shared_source_exact
        and population_matched
        and exact_inheritance
        and clone_checkpoint
        and standing_variation
        and downstream_separation
        and cost_arm_matches_neutral_on_constant_sources
        and not cost_source_balanced_support
        and no_natural_claim
    )
    status = (
        "qualified-shared-source-downstream-expression-selection-separation-cost-support-sparse"
        if passed
        else "t11-selection-separation-contract-failed"
    )
    result: dict[str, Any] = {
        "schema": T11_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(records),
        "seeds": [int(record["seed"]) for record in records],
        "status": status,
        "passed": passed,
        "shared_source_contract": {
            "all_arms_restore_exact_same_checkpoint": shared_source_exact,
            "standing_structure_and_expression_variation_present": standing_variation,
            "population_pairing_birth_death_budget_matched": population_matched,
            "branch_mutation_disabled_and_inheritance_exact": exact_inheritance,
            "clone_and_checkpoint_exact": clone_checkpoint,
        },
        "selection_separation": {
            "downstream_expression_choice_nonnegative_within_every_pair_generation": expression_choice_monotone,
            "strict_downstream_expression_differential_present_in_every_seed": expression_choice_strict,
            "final_expression_advantage_vs_neutral": _q(final_expression_advantage_vs_neutral),
            "final_expression_advantage_vs_permuted_control": _q(final_expression_advantage_vs_permuted),
            "final_dominant_origin_difference_vs_neutral": _q(lineage_concentration),
            "experimental_downstream_selection_response_observed": downstream_separation,
            "natural_selection_or_fitness_test": False,
            "runtime_reward_or_value_added": False,
        },
        "cost_axis": {
            "source_maintenance_ranges": source_cost_ranges,
            "within_source_cost_variation_present": cost_axis_has_variation,
            "cost_variant_seed_count": cost_variant_seed_count,
            "cost_response_seed_count": cost_response_seed_count,
            "constant_cost_seed_count": len(constant_cost_records),
            "cost_conditioned_arm_matches_neutral_on_constant_cost_sources": cost_arm_matches_neutral_on_constant_sources,
            "source_balanced_cost_support": cost_source_balanced_support,
            "cost_mediated_selection_test_informative": False,
            "root_cause": (
                "Eight sources contain only valid one-path/one-edge structures and therefore all cost 12. "
                "One source contains a neutralized inactive path and exposes only the coarse 0-versus-12 "
                "difference. Current count-only cost does not distinguish valid active single-path variants."
            ),
        },
        "qualification": {
            "shared_source_neutral_vs_downstream_selection_separation_authorized": passed,
            "natural_selection_claim_authorized": False,
            "fitness_advantage_claim_authorized": False,
            "recall_structure_cognitive_advantage_claim_authorized": False,
            "cost_selection_claim_authorized": False,
            "thought_chain_claim_authorized": False,
            "multi_head_or_retention_authorized": False,
            "next_stage": (
                "T12 phenotype-sensitive recall-structure cost substrate and neutral-disabled contracts "
                "before any physical or ecological selection interpretation"
            ),
        },
        "forbidden_claims": [
            "natural selection discovered a useful recall structure",
            "larger readout effect is cognitive value or fitness",
            "count-only maintenance cost currently distinguishes recall structures",
            "lineage concentration proves adaptation",
            "T11 proves a chain of thought, semantic memory or language",
        ],
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    _write_json(Path(output), result)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T11 共享 source 选择分离审计\n\n"
            f"状态：`{status}`\n\n"
            "共享 source 的 downstream-expression 条件替换相对 neutral drift 与 score-permutation control "
            "产生稳定表达响应；该 selector 是观察者侧实验仪器，不是 reward 或自然选择。\n\n"
            "当前成本差异只在 1/9 source 的 neutralized inactive path 中出现；其余有效单路径变体均为 12。"
            "因此成本选择缺少 source-balanced 资格。\n",
            encoding="utf-8",
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study_report")
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, output=args.output, summary_output=args.summary_output)
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
