"""Assessment for T22 independent demographic-mechanism replication."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t22_independent_demographic_replication import (
    T22_RECORD_SCHEMA,
    T22_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t21_demographic_contributions import _q, _seed

T22_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t22-independent-demographic-replication-assessment-v1"
BIRTH_CLASSES = {"low_birth_advantage", "high_birth_suppression"}
SURVIVAL_CLASSES = {"low_survival_advantage", "high_mortality_excess"}
T21_ACCOUNTING_CLASSES = {"high_birth_suppression", "high_mortality_excess"}
T21_EQUALIZED_CLASSES = {"low_birth_advantage", "low_survival_advantage"}


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T22_STUDY_SCHEMA:
        raise ValueError("unsupported T22 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T22 study checksum mismatch")
    per_seed = [
        _seed(record, expected_schema=T22_RECORD_SCHEMA)
        for record in report["seed_records"]
    ]

    turnover_ready = all(item["all_arms_turnover_ready"] for item in per_seed)
    controls_exact = all(
        item["content_and_no_recall_controls_exact"]
        and item["equal_total_cost_control_exact"]
        for item in per_seed
    )
    reconstruction_exact = all(
        item["population_flow_reconstruction_exact"] for item in per_seed
    )
    transitions_present = all(
        item["complete_direction_transition_count"] >= 1 for item in per_seed
    )
    transitions_explained = all(
        item["all_transitions_have_observed_demographic_flow_difference"]
        for item in per_seed
    )

    accounting = [item["final_dominant_flow_vs_accounting"] for item in per_seed]
    equalized = [item["final_dominant_flow_vs_equalized"] for item in per_seed]
    observed = set(accounting) | set(equalized)
    birth_replicated = bool(observed & BIRTH_CLASSES)
    survival_replicated = bool(observed & SURVIVAL_CLASSES)
    heterogeneity_replicated = len(set(accounting)) > 1 or len(set(equalized)) > 1
    accounting_class_recurrence = bool(set(accounting) & T21_ACCOUNTING_CLASSES)
    equalized_class_recurrence = bool(set(equalized) & T21_EQUALIZED_CLASSES)

    low_expansion_deltas = [
        item["final_lineage_state"]["physical_low_expanded_lineages"]
        - item["final_lineage_state"]["equalized_low_expanded_lineages"]
        for item in per_seed
    ]
    high_extinction_deltas = [
        item["final_lineage_state"]["physical_high_extinct_lineages"]
        - item["final_lineage_state"]["equalized_high_extinct_lineages"]
        for item in per_seed
    ]
    low_expansion_replicated = any(value > 0 for value in low_expansion_deltas)
    high_extinction_replicated = any(value > 0 for value in high_extinction_deltas)

    passed = bool(
        turnover_ready
        and controls_exact
        and reconstruction_exact
        and transitions_present
        and transitions_explained
        and birth_replicated
        and survival_replicated
        and heterogeneity_replicated
        and accounting_class_recurrence
        and equalized_class_recurrence
        and low_expansion_replicated
        and high_extinction_replicated
    )
    status = (
        "qualified-independent-source-demographic-mechanism-heterogeneity-replication"
        if passed
        else "t22-independent-demographic-mechanism-replication-not-qualified"
    )

    assessment: dict[str, Any] = {
        "schema": T22_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "passed": passed,
        "status": status,
        "turnover_and_control_contract": {
            "all_arms_ready_in_all_sources": turnover_ready,
            "content_and_no_recall_controls_exact": all(
                item["content_and_no_recall_controls_exact"] for item in per_seed
            ),
            "equal_total_cost_control_exact": all(
                item["equal_total_cost_control_exact"] for item in per_seed
            ),
            "replicated_safe_scale": report["replicated_safe_scale"],
            "branch_mutation_enabled": False,
        },
        "demographic_accounting_contract": {
            "population_reconstruction_exact_in_all_arms": reconstruction_exact,
            "all_sources_have_direction_transitions": transitions_present,
            "all_direction_transitions_have_measured_flow_differences": transitions_explained,
            "founder_and_descendant_deaths_separated": True,
            "lineage_extinction_and_expansion_recorded": True,
        },
        "independent_replication_contract": {
            "independent_of_t21_sources": report["independent_of_t21_sources"],
            "birth_driven_class_replicated": birth_replicated,
            "survival_driven_class_replicated": survival_replicated,
            "source_specific_heterogeneity_replicated": heterogeneity_replicated,
            "t21_accounting_class_recurrence": accounting_class_recurrence,
            "t21_equalized_class_recurrence": equalized_class_recurrence,
            "low_cost_lineage_expansion_replicated": low_expansion_replicated,
            "high_cost_lineage_extinction_replicated": high_extinction_replicated,
            "seedwise_numeric_matching_required": False,
        },
        "cross_source_summary": {
            "transition_count_range": _q([
                float(item["complete_direction_transition_count"])
                for item in per_seed
            ]),
            "final_dominant_flow_vs_accounting": accounting,
            "final_dominant_flow_vs_equalized": equalized,
            "observed_mechanism_classes": sorted(observed),
            "low_cost_expanded_lineage_delta_vs_equalized": low_expansion_deltas,
            "high_cost_extinct_lineage_delta_vs_equalized": high_extinction_deltas,
            "one_universal_demographic_mechanism_observed": (
                len(set(accounting)) == 1 and len(set(equalized)) == 1
            ),
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "independent sources reproduce both birth-driven and survival-driven demographic mechanism classes under shared-source controls",
            "source-specific demographic heterogeneity and selected lineage expansion/extinction directions recur without seedwise numeric matching",
            "committed lifecycle plans continue to explain every observed direction transition",
        ] if passed else [
            "independent-source demographic flows and controls were measured exactly",
            "only the mechanism classes marked true in the replication contract were reproduced",
        ],
        "forbidden_claims": [
            "natural selection discovered a useful recall structure",
            "one demographic class is a universal ecological-fitness mechanism",
            "independent mechanism-class recurrence establishes cognition, value, reasoning or language",
            "new sources may be replaced after inspecting their demographic outcomes",
        ],
        "next_stage": (
            "T23 audit pre-registered prevalence and temporal persistence of replicated demographic mechanism classes on an expanded independent-source panel"
            if passed
            else
            "T23 refine the failed demographic mechanism-class boundary without changing safe scale, controls or existing independent sources"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        lines = [
            "# ThoughtEvent T22 独立 source 人口机制复现审计",
            "",
            f"- 状态：`{status}`",
            f"- birth-driven 类别复现：`{birth_replicated}`",
            f"- survival-driven 类别复现：`{survival_replicated}`",
            f"- source-specific 异质性复现：`{heterogeneity_replicated}`",
            f"- low-cost lineage expansion 复现：`{low_expansion_replicated}`",
            f"- high-cost lineage extinction 复现：`{high_extinction_replicated}`",
            "",
            "该结果只审计人口机制类别复现，不授权自然选择、适应度或认知价值解释。",
            "",
        ]
        Path(summary_output).write_text("\n".join(lines), encoding="utf-8")
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(
        args.study_report,
        output=args.output,
        summary_output=args.summary_output,
    )
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
