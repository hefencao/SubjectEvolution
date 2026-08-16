"""Post-run diagnosis for SG-52I's Action-recoding observer bug.

This module does *not* redefine or repair the frozen SG-52I formal.  The formal
source/target remain immutable evidence.  It only recomputes the observer-side
high/low custody contrast with the actual custody semantics of each frozen
Action recoding and reports how that mechanical correction changes diagnosis.
"""
from __future__ import annotations

from dataclasses import asdict
import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from .catalytic_hidden_aperiodic_graph_owned_value_locus_sg52 import _action_map
from .catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52 import (
    PRIMARY_LIFECYCLE_FIELDS,
    FormalCriteria,
    RECORD_SCHEMA,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..env.object_custody import ObjectCustodyTransition

SCHEMA = "se-sg52i-posthoc-recoding-observer-diagnosis-v1"
STATUS = "POSTHOC-DIAGNOSIS-ORIGINAL-FORMAL-INVALID-RECODING-OBSERVER"
RECODINGS = ("rest-contained", "signal-contained")
RESOURCE0_COORDINATE = "resolution_resource_delta.0"


def _contained_action(recoding: str) -> int:
    amap = _action_map(recoding)
    wanted = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    matches = [idx for idx, transition in enumerate(amap) if int(transition) == wanted]
    if len(matches) != 1:
        raise ValueError(f"SG-52I recoding {recoding!r} must expose exactly one contained Action")
    return int(matches[0])


def semantic_context_adaptation(record: dict[str, Any]) -> dict[str, Any]:
    recoding = str(record["recoding"])
    contained_action = _contained_action(recoding)
    rest = int(Action.REST)
    signal = int(Action.SIGNAL)
    result: dict[str, Any] = {
        "recoding": recoding,
        "contained_action": contained_action,
        "rest_action": rest,
        "signal_action": signal,
    }
    for cohort in ("intact", "write-cut"):
        bucket = record["cohort_accounting"][cohort]
        high = bucket["response_action_counts_high"]
        low = bucket["response_action_counts_low"]
        high_attached = int(high[rest] + high[signal])
        low_attached = int(low[rest] + low[signal])
        high_share = None if high_attached == 0 else float(high[contained_action] / high_attached)
        low_share = None if low_attached == 0 else float(low[contained_action] / low_attached)
        result[cohort] = {
            "high_attached_actions": high_attached,
            "low_attached_actions": low_attached,
            "high_contained_share_given_attached": high_share,
            "low_contained_share_given_attached": low_share,
            "high_minus_low_contained_share": (
                None if high_share is None or low_share is None else float(high_share - low_share)
            ),
        }
    intact = result["intact"]["high_minus_low_contained_share"]
    cut = result["write-cut"]["high_minus_low_contained_share"]
    result["intact_minus_cut_context_adaptation_contrast"] = (
        None if intact is None or cut is None else float(intact - cut)
    )
    return result


def _resource0_mean(record: dict[str, Any]) -> float:
    for item in record["final_intact_value_locus"]["per_coordinate"]:
        if item["coordinate"] == RESOURCE0_COORDINATE:
            return float(item["mean_gate"])
    raise ValueError(f"missing frozen Objective-Fact coordinate {RESOURCE0_COORDINATE}")


def diagnose(*, record_dir: Path, target: dict[str, Any], original_assessment: dict[str, Any]) -> dict[str, Any]:
    criteria = FormalCriteria(**dict(target["criteria"]))
    criteria.validate()
    expected = [(int(row["seed"]), str(row["recoding"])) for row in target["expected_records"]]
    records: dict[tuple[int, str], dict[str, Any]] = {}
    for seed, recoding in expected:
        path = record_dir / f"{seed}__{recoding}.json"
        row = json.loads(path.read_text(encoding="utf-8"))
        if (
            row.get("schema") != RECORD_SCHEMA
            or int(row.get("seed", -1)) != seed
            or row.get("recoding") != recoding
            or row.get("target_sha256") != target["canonical_sha256"]
        ):
            raise ValueError(f"SG-52I diagnostic record identity mismatch: {path}")
        records[(seed, recoding)] = row

    per_record = []
    corrected_source_count = 0
    primary_positive_records = 0
    mechanism_healthy_records = 0
    resource_mean_signs = {"positive": 0, "zero": 0, "negative": 0}
    source_rows = []
    for seed in target["parameters"]["seeds"]:
        seed = int(seed)
        corrected_values = []
        source_primary = True
        source_mechanism = True
        recoding_rows = {}
        for recoding in RECODINGS:
            row = records[(seed, recoding)]
            corrected = semantic_context_adaptation(row)
            old = row["context_adaptation_audit"]["intact_minus_cut_context_adaptation_contrast"]
            primary = all(float(row["selection_contrast"][field]) > 0.0 for field in PRIMARY_LIFECYCLE_FIELDS)
            mechanism = bool(all(row["hard_mechanism_gate"].values()))
            corrected_value = corrected["intact_minus_cut_context_adaptation_contrast"]
            source_primary &= primary
            source_mechanism &= mechanism
            corrected_values.append(corrected_value)
            primary_positive_records += int(primary)
            mechanism_healthy_records += int(mechanism)
            resource_mean = _resource0_mean(row)
            resource_mean_signs["positive" if resource_mean > 0.0 else "negative" if resource_mean < 0.0 else "zero"] += 1
            recoding_rows[recoding] = {
                "primary_lifecycle_direction_positive": primary,
                "hard_mechanism_healthy": mechanism,
                "original_context_adaptation_contrast": old,
                "corrected_context_adaptation_contrast": corrected_value,
                "resource0_final_intact_population_mean_gate": resource_mean,
            }
            per_record.append({
                "seed": seed,
                "recoding": recoding,
                "original_context_adaptation_contrast": old,
                "corrected_context_adaptation_contrast": corrected_value,
                "primary_lifecycle_direction_positive": primary,
                "hard_mechanism_healthy": mechanism,
                "resource0_final_intact_population_mean_gate": resource_mean,
            })
        evaluable = all(value is not None for value in corrected_values)
        corrected_mean = float(np.mean(corrected_values, dtype=np.float64)) if evaluable else None
        context_positive = bool(evaluable and corrected_mean > 0.0)
        corrected_source_qualified = bool(source_primary and source_mechanism and context_positive)
        corrected_source_count += int(corrected_source_qualified)
        source_rows.append({
            "seed": seed,
            "recodings": recoding_rows,
            "all_recodings_primary_lifecycle_positive": source_primary,
            "all_recodings_hard_mechanism_healthy": source_mechanism,
            "corrected_source_mean_context_adaptation": corrected_mean,
            "corrected_source_mean_context_adaptation_positive": context_positive,
            "posthoc_corrected_gate_would_qualify_source": corrected_source_qualified,
        })

    payload = {
        "schema": SCHEMA,
        "status": STATUS,
        "formal_target_sha256": target["canonical_sha256"],
        "original_formal_status": original_assessment["status"],
        "original_formal_qualified": bool(original_assessment["qualified"]),
        "original_qualified_source_count": int(original_assessment["qualified_source_count"]),
        "original_required_source_count": int(original_assessment["required_source_count"]),
        "bug": {
            "observer": "_attached_action_contrast",
            "fault": "hard-coded REST as contained under signal-contained recoding",
            "rest_action": int(Action.REST),
            "signal_action": int(Action.SIGNAL),
            "rest_contained_action": _contained_action("rest-contained"),
            "signal_contained_action": _contained_action("signal-contained"),
            "formal_scientific_verdict_valid": False,
        },
        "posthoc_corrected_gate_is_not_a_replacement_formal": True,
        "posthoc_corrected_source_count": corrected_source_count,
        "posthoc_corrected_gate_would_qualify": bool(corrected_source_count >= criteria.required_source_count),
        "record_count": len(per_record),
        "mechanism_healthy_records": mechanism_healthy_records,
        "primary_lifecycle_positive_records": primary_positive_records,
        "resource0_coordinate_identity": RESOURCE0_COORDINATE,
        "resource0_final_intact_population_mean_signs": resource_mean_signs,
        "sources": source_rows,
        "records": per_record,
        "claim_boundary": (
            "The frozen SG-52I formal assessor is invalid because its context observer does not follow the frozen Action recoding. "
            "A mechanical recoding-aware posthoc diagnosis still fails the preregistered 7/8 source requirement, so the bug does not rescue the route. "
            "This diagnosis is not a replacement formal and does not qualify long-run hidden-context value selection. Primary lifecycle and hereditary-value observations remain component evidence only."
        ),
    }
    payload["canonical_sha256"] = _canonical_sha256(payload)
    return payload


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record-dir", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--original-assessment", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    target = json.loads(args.target.read_text(encoding="utf-8"))
    assessment = json.loads(args.original_assessment.read_text(encoding="utf-8"))
    payload = diagnose(record_dir=args.record_dir, target=target, original_assessment=assessment)
    _write_json(args.output, payload)
    print(json.dumps({"status": payload["status"], "posthoc_corrected_source_count": payload["posthoc_corrected_source_count"], "canonical_sha256": payload["canonical_sha256"]}, sort_keys=True))


if __name__ == "__main__":
    main()
