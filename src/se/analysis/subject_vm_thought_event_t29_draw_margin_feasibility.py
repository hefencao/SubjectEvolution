"""Assessment for T29 exact draw-margin and bounded crossing feasibility."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t28_dose_exposure_panel import DOSE_PANEL
from ..experiments.subject_vm_thought_event_t29_draw_margin_feasibility import (
    T29_RECORD_SCHEMA,
    T29_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health

T29_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t29-draw-margin-feasibility-assessment-v1"


def _load_t28_crossings(path: str | Path) -> dict[tuple[int, float], tuple[bool, bool]]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value.get("schema") != "se-subject-vm-thought-event-t28-dose-exposure-panel-assessment-v1":
        raise ValueError("unsupported T28 assessment schema for T29")
    result: dict[tuple[int, float], tuple[bool, bool]] = {}
    for dose_summary in value["dose_summaries"]:
        dose = float(dose_summary["requested_dose_l2"])
        for item in dose_summary["per_seed"]:
            result[(int(item["seed"]), dose)] = (
                bool(item["targeted_same_state_action_changed"]),
                bool(item["equal_dose_same_state_action_changed"]),
            )
    expected = {(seed, float(dose)) for seed in value["seeds"] for dose in DOSE_PANEL}
    if set(result) != expected:
        raise ValueError("T28 assessment lacks the complete seed×dose crossing registry")
    return result


def _minimum(values: list[float]) -> float | None:
    return float(min(values)) if values else None


def _range(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"minimum": None, "median": None, "maximum": None}
    array = np.asarray(values, dtype=np.float64)
    return {
        "minimum": float(np.min(array)),
        "median": float(np.median(array)),
        "maximum": float(np.max(array)),
    }


def _seed(
    record: dict[str, Any],
    *,
    expected_crossings: dict[tuple[int, float], tuple[bool, bool]],
) -> dict[str, Any]:
    if record.get("schema") != T29_RECORD_SCHEMA:
        raise ValueError("unsupported T29 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T29 seed record checksum mismatch")
    seed = int(record["seed"])
    plain = record["plain"]
    traced = record["traced"]
    plain_health, plain_checks = _health({"checkpoint_records": plain["checkpoint_records"]})
    traced_health, traced_checks = _health({"checkpoint_records": traced["checkpoint_records"]})
    observer_exact = bool(
        plain["state_sha256"] == traced["state_sha256"]
        and plain["action_counts"] == traced["action_counts"]
        and plain["physical_cost_units_total"] == traced["physical_cost_units_total"]
        and abs(float(plain["physical_energy_total"]) - float(traced["physical_energy_total"])) <= 1e-12
        and plain["final_metrics"]["world_state_sha256"] == traced["final_metrics"]["world_state_sha256"]
        and plain["final_metrics"]["action_counts_since_branch"]
        == traced["final_metrics"]["action_counts_since_branch"]
    )
    audit = traced["margin_audit"]
    events = audit["events"]
    predicted: dict[str, dict[str, bool]] = {}
    reproduction_matches = True
    for dose in DOSE_PANEL:
        key = f"{dose:.2f}"
        donor = any(bool(event["frozen_dose_crossings"][key]["donor"]) for event in events)
        orthogonal = any(
            bool(event["frozen_dose_crossings"][key]["orthogonal"]) for event in events
        )
        expected_donor, expected_orthogonal = expected_crossings[(seed, float(dose))]
        predicted[key] = {
            "donor_predicted": donor,
            "orthogonal_predicted": orthogonal,
            "donor_t28_observed": expected_donor,
            "orthogonal_t28_observed": expected_orthogonal,
            "exact_match": donor == expected_donor and orthogonal == expected_orthogonal,
        }
        reproduction_matches &= bool(predicted[key]["exact_match"])

    donor_roots = [
        float(event["donor"]["minimum_crossing_l2_infimum"])
        for event in events
        if event["donor"]["crossing_feasible_within_gene_bound"]
        and event["donor"]["minimum_crossing_l2_infimum"] is not None
    ]
    orthogonal_roots = [
        float(event["orthogonal"]["minimum_crossing_l2_infimum"])
        for event in events
        if event["orthogonal"]["crossing_feasible_within_gene_bound"]
        and event["orthogonal"]["minimum_crossing_l2_infimum"] is not None
    ]
    donor_min = _minimum(donor_roots)
    orthogonal_min = _minimum(orthogonal_roots)
    donor_feasible = donor_min is not None
    orthogonal_feasible = orthogonal_min is not None
    donor_preferred = bool(
        donor_feasible
        and (
            not orthogonal_feasible
            or float(donor_min) + 1e-12 < float(orthogonal_min)
        )
    )
    if not events:
        classification = "no-reproduction-eligible-target-exposure"
    elif not donor_feasible:
        classification = "donor-direction-gene-bound-infeasible"
    elif donor_preferred:
        classification = "donor-direction-bounded-crossing-feasible-and-preferred"
    else:
        classification = "bounded-crossing-feasible-but-not-donor-direction-specific"
    return {
        "seed": seed,
        "source_panel": record["source_panel"],
        "selected_group": record["target"]["selected_group"],
        "anchor_lineage_id": int(record["target"]["anchor_lineage_id"]),
        "strategy_donor_lineage_id": int(record["target"]["strategy_donor_lineage_id"]),
        "plain_health_ready": plain_health,
        "traced_health_ready": traced_health,
        "health_checks": {"plain": plain_checks, "traced": traced_checks},
        "observer_world_exact": observer_exact,
        "trace_action_reconstruction_exact": int(audit["maximum_action_reconstruction_error"]) == 0,
        "anchor_row_exact": float(audit["maximum_anchor_row_error"]) <= 1e-7,
        "target_lineage_entity_exposures": int(audit["target_lineage_entity_exposures"]),
        "target_reproduction_eligible_exposures": int(audit["target_reproduction_eligible_exposures"]),
        "donor_bound_l2": float(traced["donor_bound_l2"]),
        "orthogonal_bound_l2": float(traced["orthogonal_bound_l2"]),
        "shared_bound_l2": float(traced["shared_bound_l2"]),
        "donor_feasible_exposure_count": len(donor_roots),
        "orthogonal_feasible_exposure_count": len(orthogonal_roots),
        "donor_minimum_crossing_l2": donor_min,
        "orthogonal_minimum_crossing_l2": orthogonal_min,
        "donor_crossing_feasible_within_gene_bound": donor_feasible,
        "orthogonal_crossing_feasible_within_gene_bound": orthogonal_feasible,
        "donor_minimum_better_than_orthogonal": donor_preferred,
        "frozen_t28_crossing_reproduced": reproduction_matches,
        "frozen_dose_crossing_prediction": predicted,
        "donor_event_class_counts": dict(sorted(Counter(
            event["donor"]["classification"] for event in events
        ).items())),
        "orthogonal_event_class_counts": dict(sorted(Counter(
            event["orthogonal"]["classification"] for event in events
        ).items())),
        "event_records_sha256": hashlib.sha256(
            json.dumps(events, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
        "classification": classification,
    }


def assess(
    study_report: str | Path,
    *,
    t28_assessment: str | Path,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T29_STUDY_SCHEMA:
        raise ValueError("unsupported T29 study schema")
    if report.get("project_version") != __version__:
        raise ValueError("T29 study project version mismatch")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T29 study checksum mismatch")
    expected_crossings = _load_t28_crossings(t28_assessment)
    per_seed = [
        _seed(record, expected_crossings=expected_crossings)
        for record in report["seed_records"]
    ]
    thresholds = report["qualification_thresholds"]
    observer_exact_count = sum(int(item["observer_world_exact"]) for item in per_seed)
    trace_exact_count = sum(int(
        item["trace_action_reconstruction_exact"] and item["anchor_row_exact"]
    ) for item in per_seed)
    t28_reproduced_count = sum(int(item["frozen_t28_crossing_reproduced"]) for item in per_seed)
    donor_feasible_count = sum(int(item["donor_crossing_feasible_within_gene_bound"]) for item in per_seed)
    orthogonal_feasible_count = sum(int(item["orthogonal_crossing_feasible_within_gene_bound"]) for item in per_seed)
    donor_preferred_count = sum(int(item["donor_minimum_better_than_orthogonal"]) for item in per_seed)
    health_count = sum(int(item["plain_health_ready"] and item["traced_health_ready"]) for item in per_seed)
    preconditions = bool(
        health_count == len(per_seed)
        and observer_exact_count == int(thresholds["required_observer_exact_seed_count"])
        and trace_exact_count == len(per_seed)
        and t28_reproduced_count == int(thresholds["required_t28_crossing_reproduction_seed_count"])
    )
    bounded_bridge_feasible = bool(
        preconditions
        and donor_feasible_count >= int(thresholds["required_bounded_donor_feasible_seed_count"])
    )
    direction_specific = bool(
        bounded_bridge_feasible
        and donor_preferred_count >= int(thresholds["required_donor_preferred_over_orthogonal_seed_count"])
    )
    passed = direction_specific
    if not preconditions:
        status = "t29-draw-margin-precondition-failed"
    elif donor_feasible_count < int(thresholds["required_bounded_donor_feasible_seed_count"]):
        status = "t29-donor-direction-crossing-infeasible-within-gene-bounds"
    elif not direction_specific:
        status = "t29-bounded-crossing-feasible-but-not-donor-direction-specific"
    else:
        status = "qualified-bounded-donor-direction-categorical-crossing-feasibility"
    donor_minima = [
        float(item["donor_minimum_crossing_l2"])
        for item in per_seed
        if item["donor_minimum_crossing_l2"] is not None
    ]
    orthogonal_minima = [
        float(item["orthogonal_minimum_crossing_l2"])
        for item in per_seed
        if item["orthogonal_minimum_crossing_l2"] is not None
    ]
    assessment: dict[str, Any] = {
        "schema": T29_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "t28_assessment": Path(t28_assessment).name,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "source_panels": report["source_panels"],
        "passed": passed,
        "status": status,
        "integrity_contract": {
            "health_ready_seed_count": health_count,
            "observer_world_exact_seed_count": observer_exact_count,
            "trace_and_anchor_exact_seed_count": trace_exact_count,
            "t28_crossing_reproduced_seed_count": t28_reproduced_count,
            "plain_traced_pair_per_source": report["plain_traced_pair_per_source"],
            "world_intervention": report["world_intervention"],
        },
        "bounded_feasibility_contract": {
            "donor_feasible_seed_count": donor_feasible_count,
            "orthogonal_feasible_seed_count": orthogonal_feasible_count,
            "donor_preferred_seed_count": donor_preferred_count,
            "required_donor_feasible_seed_count": int(thresholds["required_bounded_donor_feasible_seed_count"]),
            "required_donor_preferred_seed_count": int(thresholds["required_donor_preferred_over_orthogonal_seed_count"]),
            "bounded_bridge_feasible": bounded_bridge_feasible,
            "donor_direction_specific": direction_specific,
            "donor_minimum_crossing_l2_range": _range(donor_minima),
            "orthogonal_minimum_crossing_l2_range": _range(orthogonal_minima),
        },
        "per_seed": per_seed,
        "authorized_claims": (
            [
                "the frozen donor REPRODUCE-row direction has exact categorical crossings inside source-specific gene bounds in the required source majority",
                "the donor direction reaches the first categorical boundary at lower L2 than the deterministic orthogonal direction in the required source majority",
                "the read-only draw-margin solver reproduces the frozen T28 source-level crossing panel",
            ]
            if passed
            else [
                "exact categorical draw margins and source-specific gene-bound crossing feasibility were measured without world intervention",
                "the frozen T28 source-level dose crossings were reproduced from baseline traces",
                "only source-level feasibility and direction comparisons explicitly marked true are supported",
            ]
        ),
        "forbidden_claims": [
            "a feasible categorical crossing establishes a world-trajectory or demographic effect",
            "the donor direction is evolved, adaptive or cognitively preferred",
            "an infeasible source may be repaired by appending a higher dose outside the frozen gene bound",
            "eligible exposure count may be increased post hoc by extending the frozen T28 horizon",
            "categorical draw margin establishes natural selection, fitness, intent or value",
        ],
        "next_stage": (
            "T30 may preregister a threshold-aligned bounded intervention using only T29-feasible source/direction contracts, with independent world controls"
            if passed
            else "Close the current donor-direction dose-escalation route; any T30 alternative target or pulse design requires a new preregistered scientific rationale rather than extending T28/T29"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        lines = [
            "# ThoughtEvent T29 精确 categorical draw-margin 与有界 crossing 可行性审计",
            "",
            f"- 状态：`{status}`",
            f"- observer/world exact：`{observer_exact_count}/{len(per_seed)}`",
            f"- T28 crossing 重建：`{t28_reproduced_count}/{len(per_seed)}`",
            f"- donor gene-bound feasible：`{donor_feasible_count}/{len(per_seed)}`",
            f"- orthogonal gene-bound feasible：`{orthogonal_feasible_count}/{len(per_seed)}`",
            f"- donor minimum 优于 orthogonal：`{donor_preferred_count}/{len(per_seed)}`",
            "",
            "该审计只测量冻结随机 draw 与 categorical boundary，不执行 world intervention，也不授权自然选择、适应度或认知意图解释。",
            "",
        ]
        Path(summary_output).write_text("\n".join(lines), encoding="utf-8")
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--t28-assessment", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(
        args.study_report,
        t28_assessment=args.t28_assessment,
        output=args.output,
        summary_output=args.summary_output,
    )
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
