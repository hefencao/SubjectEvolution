"""Assess T12 phenotype-sensitive recall-structure cost substrate."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t12_phenotype_cost import T12_STUDY_SCHEMA

T12_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t12-phenotype-cost-assessment-v1"


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T12_STUDY_SCHEMA:
        raise ValueError("unsupported T12 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T12 study checksum mismatch")
    records = report["seed_records"]
    if len(records) < 3:
        raise ValueError("T12 requires at least three seeds")

    expected_static = {
        "legacy-cost-disabled-control": 0,
        "disabled-path": 0,
        "configured-zero-gate": 0,
        "low-phenotype": 14,
        "medium-phenotype": 21,
        "alternate-port-equal-width-control": 21,
        "high-cross-region-phenotype": 37,
        "zero-content-equal-structure-control": 21,
        "invalid-neutralized": 0,
    }
    exact_costs = all(
        int(record["arms"][arm]["static_structure_cost_units"]) == cost
        and int(record["arms"][arm]["recall_accounting"]["counted_structure_maintenance_cost_units"]) == cost
        for record in records for arm, cost in expected_static.items()
    )
    active_arms = (
        "legacy-cost-disabled-control", "low-phenotype", "medium-phenotype",
        "alternate-port-equal-width-control", "high-cross-region-phenotype",
        "zero-content-equal-structure-control",
    )
    dynamic_exact = all(
        int(record["arms"][arm]["recall_accounting"]["candidate_slots_scanned"]) == 16
        and int(record["arms"][arm]["recall_accounting"]["read_coordinates"]) == 32
        and int(record["arms"][arm]["recall_accounting"]["ingress_paths"]) == 1
        and int(record["arms"][arm]["recall_accounting"]["counted_search_cost_units"]) == 16
        and int(record["arms"][arm]["recall_accounting"]["counted_read_cost_units"]) == 34
        and int(record["arms"][arm]["recall_accounting"]["counted_ingress_cost_units"]) == 3
        for record in records for arm in active_arms
    )
    inactive_exact = all(
        all(int(record["arms"][arm]["recall_accounting"][key]) == 0 for key in (
            "candidate_slots_scanned", "read_coordinates", "ingress_paths",
            "counted_search_cost_units", "counted_read_cost_units", "counted_ingress_cost_units",
        ))
        for record in records for arm in ("disabled-path", "configured-zero-gate", "invalid-neutralized")
    )
    port_equal = all(
        int(record["arms"]["medium-phenotype"]["static_structure_cost_units"])
        == int(record["arms"]["alternate-port-equal-width-control"]["static_structure_cost_units"])
        and record["arms"]["medium-phenotype"]["activation"]["thought_token_sha256"]
        != record["arms"]["alternate-port-equal-width-control"]["activation"]["thought_token_sha256"]
        for record in records
    )
    content_equal_cost = all(
        int(record["arms"]["medium-phenotype"]["static_structure_cost_units"])
        == int(record["arms"]["zero-content-equal-structure-control"]["static_structure_cost_units"])
        and record["arms"]["medium-phenotype"]["activation"]["thought_token_sha256"]
        != record["arms"]["zero-content-equal-structure-control"]["activation"]["thought_token_sha256"]
        for record in records
    )
    disabled_semantics = all(
        record["arms"]["legacy-cost-disabled-control"]["activation"]["thought_token_sha256"]
        == record["arms"]["medium-phenotype"]["activation"]["thought_token_sha256"]
        and record["arms"]["legacy-cost-disabled-control"]["activation"]["action_potentials"]
        == record["arms"]["medium-phenotype"]["activation"]["action_potentials"]
        for record in records
    )
    neutralization = all(
        int(record["arms"]["invalid-neutralized"]["recall_accounting"]["counted_structure_neutralization_cost_units"]) == 24
        and int(record["arms"]["invalid-neutralized"]["structure"]["neutralization"]["neutralized_recall_paths"]) == 1
        and int(record["arms"]["invalid-neutralized"]["structure"]["neutralization"]["neutralized_edges"]) == 1
        for record in records
    )
    clone_checkpoint = all(
        arm["clone_exact"] and arm["checkpoint_exact"]
        for record in records for arm in record["arms"].values()
    )
    no_value = all(
        arm["energy_debited"] is False and arm["objective_fact_or_value_used"] is False
        for record in records for arm in record["arms"].values()
    )
    ordered = all(
        int(r["arms"]["disabled-path"]["static_structure_cost_units"])
        < int(r["arms"]["low-phenotype"]["static_structure_cost_units"])
        < int(r["arms"]["medium-phenotype"]["static_structure_cost_units"])
        < int(r["arms"]["high-cross-region-phenotype"]["static_structure_cost_units"])
        for r in records
    )
    passed = bool(
        exact_costs and dynamic_exact and inactive_exact and port_equal
        and content_equal_cost and disabled_semantics and neutralization
        and clone_checkpoint and no_value and ordered
    )
    status = (
        "qualified-phenotype-sensitive-value-free-recall-structure-cost-substrate"
        if passed else "t12-phenotype-cost-contract-failed"
    )
    result: dict[str, Any] = {
        "schema": T12_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(records),
        "seeds": [int(r["seed"]) for r in records],
        "status": status,
        "passed": passed,
        "mechanism_contract": {
            "exact_pre_registered_static_costs": exact_costs,
            "active_path_search_read_ingress_exact": dynamic_exact,
            "disabled_or_zero_gate_avoids_search_and_read": inactive_exact,
            "equal_width_port_identity_has_equal_cost": port_equal,
            "content_mode_does_not_change_structure_cost": content_equal_cost,
            "cost_substrate_disabled_preserves_activation_semantics": disabled_semantics,
            "invalid_structure_neutralization_is_one_time_costed": neutralization,
            "clone_and_checkpoint_exact": clone_checkpoint,
            "cost_order_disabled_low_medium_high": ordered,
            "energy_debited": False,
            "objective_fact_value_or_fitness_used": False,
        },
        "cost_schedule": expected_static,
        "qualification": {
            "phenotype_sensitive_cost_substrate_authorized": passed,
            "physical_energy_coupling_authorized": False,
            "natural_selection_claim_authorized": False,
            "cognitive_value_claim_authorized": False,
            "next_stage": "T13 shared-source physical cost coupling and ablation audit before ecological selection claims",
        },
        "forbidden_claims": [
            "higher counted cost is lower cognitive value",
            "T12 proves natural selection or ecological fitness",
            "port identity has designer-assigned value",
            "multi-head, retention or language is authorized",
        ],
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    _write_json(Path(output), result)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T12 表型敏感结构成本底物\n\n"
            f"状态：`{status}`\n\n"
            "T12 建立了对 active path、单 coordinate ingress、gate magnitude、routing gate、bandwidth、跨 region 和中和状态敏感的 value-free 计数成本。"
            "成本尚未扣除实体能量，也不具有 Objective-Fact、fitness 或认知价值语义。\n",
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
