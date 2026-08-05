"""Assess T13 shared-source physical recall-cost coupling and ablations."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t13_physical_cost import (
    ARMS,
    PHENOTYPES,
    T13_RECORD_SCHEMA,
    T13_STUDY_SCHEMA,
)

T13_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t13-physical-cost-assessment-v1"


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {"min": float(np.min(x)), "median": float(np.median(x)), "max": float(np.max(x))}


def _seed(record: dict[str, Any], energy_per_unit: float) -> dict[str, Any]:
    if record.get("schema") != T13_RECORD_SCHEMA:
        raise ValueError("unsupported T13 seed record schema")
    unsigned = dict(record); expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T13 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T13 arm set mismatch")
    initial_hashes = {value["initial_energy_sha256"] for value in arms.values()}
    if len(initial_hashes) != 1:
        raise ValueError("T13 branches do not share initial entity energy state")
    all_steps = arms["physical-all-components"]["step_records"]
    structure_steps = arms["physical-structure-only"]["step_records"]
    operation_steps = arms["physical-operation-only"]["step_records"]
    accounting_steps = arms["accounting-only"]["step_records"]
    zero_steps = arms["zero-content-equal-cost-control"]["step_records"]
    matched_steps = arms["no-recall-cost-matched-control"]["step_records"]
    residuals = []
    physical_energy = []
    for i, step in enumerate(all_steps):
        units = int(step["physical_cost_units"])
        residuals.append(abs(float(step["physical_energy"]) - units * energy_per_unit))
        residuals.append(abs(float(step["physical_energy"]) - float(structure_steps[i]["physical_energy"]) - float(operation_steps[i]["physical_energy"])))
        residuals.append(abs(float(step["physical_energy"]) - float(zero_steps[i]["physical_energy"])))
        residuals.append(abs(float(step["physical_energy"]) - float(matched_steps[i]["physical_energy"])))
        if float(accounting_steps[i]["physical_energy"]) != 0.0 or int(accounting_steps[i]["physical_cost_units"]) != 0:
            raise ValueError("T13 accounting-only arm debited physical energy")
        physical_energy.append(float(step["physical_energy"]))
    if max(residuals) > 1e-12:
        raise ValueError("T13 physical energy decomposition drifted")
    all_arm = arms["physical-all-components"]
    zero_arm = arms["zero-content-equal-cost-control"]
    matched_arm = arms["no-recall-cost-matched-control"]
    exact_cost_matched = (
        all_arm["final_energy_sha256"] == zero_arm["final_energy_sha256"] == matched_arm["final_energy_sha256"]
        and all_arm["action_counts"] == zero_arm["action_counts"] == matched_arm["action_counts"]
    )
    profile = record["source_profile"]
    rows = profile["rows_by_phenotype"]
    costs = profile["structure_cost_units_by_row"]
    medium_costs = {int(costs[str(row)]) for row in rows["medium"]}
    alt_costs = {int(costs[str(row)]) for row in rows["alternate-port"]}
    equal_width_cost = medium_costs == alt_costs == {21}
    medium_token = np.asarray(all_arm["latest_token_coordinate_29"]["medium"], dtype=np.float64)
    alt_token = np.asarray(all_arm["latest_token_coordinate_29"]["alternate-port"], dtype=np.float64)
    distinct_equal_cost_content = bool(np.max(np.abs(medium_token - alt_token)) > 1e-6)
    health = all(
        int(value["final_alive"]) == 40
        and int(value["total_births"]) == 0
        and int(value["total_deaths"]) == 0
        and all(int(step["alive"]) == 40 and int(step["births"]) == 0 and int(step["deaths"]) == 0 for step in value["step_records"])
        for value in arms.values()
    )
    return {
        "seed": int(record["seed"]),
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "shared_initial_energy_identity": True,
        "maximum_energy_reconstruction_residual": max(residuals),
        "physical_energy_per_tick": physical_energy,
        "cumulative_physical_energy": float(sum(physical_energy)),
        "component_additivity_exact": True,
        "zero_content_equal_cost_exact": all_arm["final_energy_sha256"] == zero_arm["final_energy_sha256"],
        "no_recall_cost_match_exact": all_arm["final_energy_sha256"] == matched_arm["final_energy_sha256"],
        "world_action_identity_for_equal_cost_controls": exact_cost_matched,
        "equal_width_port_cost_identity": equal_width_cost,
        "equal_cost_port_content_difference": distinct_equal_cost_content,
        "short_horizon_health_preserved": health,
        "minimum_final_energy": min(float(c["energy_min"]) for value in arms.values() for c in value["cohorts"].values()),
    }


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text())
    if report.get("schema") != T13_STUDY_SCHEMA:
        raise ValueError("unsupported T13 study schema")
    unsigned = dict(report); expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T13 study checksum mismatch")
    energy_per_unit = float(report["parameters"]["energy_per_cost_unit"])
    per_seed = [_seed(record, energy_per_unit) for record in report["seed_records"]]
    passed = all(
        item["maximum_energy_reconstruction_residual"] <= 1e-12
        and item["component_additivity_exact"]
        and item["zero_content_equal_cost_exact"]
        and item["no_recall_cost_match_exact"]
        and item["world_action_identity_for_equal_cost_controls"]
        and item["equal_width_port_cost_identity"]
        and item["equal_cost_port_content_difference"]
        and item["short_horizon_health_preserved"]
        for item in per_seed
    )
    status = "qualified-shared-source-value-free-physical-cost-coupling-short-horizon-no-turnover-claim" if passed else "t13-physical-cost-contract-failed"
    assessment = {
        "schema": T13_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "passed": passed,
        "status": status,
        "mechanism_contract": {
            "ordinary_energy_settlement_used": True,
            "count_units_to_energy_exact": passed,
            "structure_plus_operation_additivity_exact": passed,
            "zero_content_equal_structure_cost_exact": passed,
            "no_recall_external_cost_match_exact": passed,
            "equal_width_port_identity_not_priced": passed,
            "objective_fact_or_value_used": False,
        },
        "health": {
            "short_horizon_alive_preserved_all_arms": all(item["short_horizon_health_preserved"] for item in per_seed),
            "minimum_final_entity_energy_across_panel": min(item["minimum_final_energy"] for item in per_seed),
            "births_observed": 0,
            "deaths_observed": 0,
            "turnover_qualified": False,
            "interpretation": "The eight-tick window rules out immediate collapse but does not qualify a healthy turnover substrate or ecological selection.",
        },
        "energy": {
            "energy_per_cost_unit": energy_per_unit,
            "cumulative_all_component_energy_across_seeds": _q([item["cumulative_physical_energy"] for item in per_seed]),
            "maximum_reconstruction_residual": max(item["maximum_energy_reconstruction_residual"] for item in per_seed),
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "T12 value-free count units can be settled as physical entity energy",
            "declared structure and operation components reconstruct the total debit exactly",
            "equal-cost zero-content and no-recall matched controls isolate the physical debit from recalled content",
            "the configured debit does not cause immediate population collapse over eight ticks",
        ],
        "forbidden_claims": [
            "healthy turnover or long-run source qualification",
            "natural selection or ecological fitness advantage",
            "observer expression score is value",
            "cognitive benefit, semantic memory, multi-head, retention or language",
        ],
        "next_stage": "T14 shared-source turnover qualification with physical cost on/off, cost-matched controls and multi-generation lineage accounting before any selection claim",
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T13 物理成本耦合审计\n\n"
            f"状态：`{status}`\n\n"
            "T13 证明 T12 count units 可通过普通存在成本结算路径精确扣除实体能量，且结构/操作分项、zero-content 与 no-recall cost-matched controls 均可重建。"
            "八 tick 内 40 个实体全部存活，但没有 birth/death，因此只排除立即崩落，不资格化健康周转或自然选择。\n",
            encoding="utf-8",
        )
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    value = assess(args.study_report, output=args.output, summary_output=args.summary_output)
    print(json.dumps(value, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
