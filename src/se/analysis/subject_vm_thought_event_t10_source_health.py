"""Assess T10 controlled source-health and hereditary variation."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any
import numpy as np
from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t10_source_health import T10_STUDY_SCHEMA

T10_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t10-source-health-assessment-v1"


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T10_STUDY_SCHEMA:
        raise ValueError("unsupported T10 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T10 study checksum mismatch")
    records = report["seed_records"]
    if len(records) < 3:
        raise ValueError("T10 assessment requires at least three seeds")

    disabled = [r["arms"]["disabled-neutral-control"] for r in records]
    zero = [r["arms"]["enabled-zero-mutation-control"] for r in records]
    varied = [r["arms"]["bounded-hereditary-variation"] for r in records]
    stable_population = all(
        arm["total_births"] == 64
        and arm["stable_population_size"] == 16
        and all(g["population_after_replacement"] == 16 and g["founder_replacement_fraction"] == 1.0 for g in arm["generation_records"])
        for arm in disabled + zero + varied
    )
    exact_controls = all(
        all(g["direct_parent_exact_fraction"] == 1.0 for g in arm["generation_records"])
        and arm["final_founder_exact_fraction"] == 1.0
        for arm in disabled + zero
    )
    variation_present = all(
        any(g["changed_from_parent_count"] > 0 for g in arm["generation_records"])
        and arm["final_unique_structure_count"] > 1
        and arm["final_founder_exact_fraction"] < 1.0
        for arm in varied
    )
    hereditary_retention = all(
        arm["retained_variant_eligible"] > 0
        and arm["retained_variant_exact"] > 0
        and arm["retained_variant_exact_fraction"] > 0.10
        for arm in varied
    )
    source_health = all(
        min(g["active_recall_fraction"] for g in arm["generation_records"]) >= 0.75
        and arm["final_active_recall_fraction"] >= 0.75
        and all(g["expression"]["expressed_child_count"] > 0 for g in arm["generation_records"])
        for arm in varied
    )
    bounded_gates = all(
        all(-1.5 <= g["active_gate_min"] <= g["active_gate_max"] <= 1.5 for g in arm["generation_records"])
        for arm in varied
    )
    clone_checkpoint = all(arm["clone_exact"] and arm["checkpoint_exact"] for arm in disabled + zero + varied)
    neutralization_bounded = all(
        int(arm["recall_accounting"]["neutralized_recall_paths"]) <= 4
        and int(arm["recall_accounting"]["neutralized_edges"]) <= 4
        for arm in varied
    )
    mutation_and_cost = all(
        int(arm["recall_accounting"]["mutated_births"]) > 0
        and int(arm["recall_accounting"]["counted_birth_mutation_cost_units"]) > 0
        and int(arm["recall_accounting"]["counted_structure_maintenance_cost_units"]) > 0
        for arm in varied
    )
    cross_seed_diversity = len({arm["final_structure_sha256"] for arm in varied}) > 1
    no_selection = all(r["source_contract"]["selection_enabled"] is False for r in records)
    passed = bool(
        stable_population and exact_controls and variation_present and hereditary_retention
        and source_health and bounded_gates and clone_checkpoint and neutralization_bounded
        and mutation_and_cost and cross_seed_diversity and no_selection
    )
    status = (
        "qualified-controlled-source-health-with-multigeneration-hereditary-variation"
        if passed else "t10-source-health-contract-failed"
    )
    final_unique = [int(arm["final_unique_structure_count"]) for arm in varied]
    retention = [float(arm["retained_variant_exact_fraction"]) for arm in varied]
    active = [float(arm["final_active_recall_fraction"]) for arm in varied]
    result: dict[str, Any] = {
        "schema": T10_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(records),
        "seeds": [int(r["seed"]) for r in records],
        "status": status,
        "passed": passed,
        "source_health_contract": {
            "stable_population_through_four_replacements": stable_population,
            "disabled_and_zero_mutation_exact_inheritance": exact_controls,
            "bounded_variation_present": variation_present,
            "inherited_variants_persist_without_remutation": hereditary_retention,
            "active_recall_path_fraction_preserved": source_health,
            "gate_bounds_preserved": bounded_gates,
            "clone_and_checkpoint_exact": clone_checkpoint,
            "neutralization_rate_bounded": neutralization_bounded,
            "mutation_and_maintenance_costed": mutation_and_cost,
            "cross_seed_structure_diversity": cross_seed_diversity,
            "selection_enabled": not no_selection,
            "maximum_simultaneous_recall_paths": 1,
            "multi_head_enabled": False,
            "retention_policy_change": False,
        },
        "observed_ranges": {
            "final_unique_structure_count": [min(final_unique), max(final_unique)],
            "retained_variant_exact_fraction": [min(retention), max(retention)],
            "final_active_recall_fraction": [min(active), max(active)],
        },
        "qualification": {
            "controlled_source_health_authorized": passed,
            "natural_selection_claim_authorized": False,
            "fitness_advantage_claim_authorized": False,
            "thought_chain_emergence_claim_authorized": False,
            "multi_head_authorized": False,
            "retention_promotion_authorized": False,
            "language_authorized": False,
            "next_stage": "T11 shared-source neutral drift versus downstream selection audit before any adaptive claim",
        },
        "forbidden_claims": [
            "natural selection preferred a recall structure",
            "mutation persistence is cognitive value",
            "controlled population replacement is ecological fitness",
            "source health proves a chain of thought",
        ],
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    _write_json(Path(output), result)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T10 source-health 与遗传变异审计\n\n"
            f"状态：`{status}`\n\n"
            "T10 只证明有界 recall 结构变异能在四次完整代际替换中保持人口、表达、继承和可诊断性；"
            "人工保持 source population，不构成自然选择或适应度证据。\n",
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
