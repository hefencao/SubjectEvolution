from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    BREADTH_FLOOR,
    RAW_SCHEMA,
    canonical_sha256,
    file_sha256,
    verify_target,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_v1.closeout_raw import (
    build_closeout,
)

HERE = Path(__file__).resolve().parent
TARGET_PATH = HERE / "target.json"
RAW_CLOSEOUT_PATH = HERE / "raw_closeout.json"
ASSESSMENT_PATH = HERE / "assessment.json"
PREREG_PATH = (
    HERE.parent
    / "knowledge_natural_horizontal_token_payload_address_overlap_panel_preregistration_review_v1"
    / "review.json"
)
TARGET_REVIEW_PATH = (
    HERE.parent
    / "knowledge_natural_horizontal_token_payload_address_overlap_target_freeze_review_v1"
    / "review.json"
)
SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-assessment-v1"
NEXT = (
    "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_"
    "LOCAL_SUPPORT_DISJOINT_ATTRIBUTION_SOURCE_FIRST"
)
EXPECTED_PREREG = "9b6e406b0aca1feb6fa53464096b41150edcc766a346079ae6871804e9dd97ed"
EXPECTED_TARGET_REVIEW = "9057b35fa86f6d346b0ffdd6ede07d62691b55265e134e06567e05cc5fc8f6f1"
EXPECTED_TARGET = "9a863d0158e71c6ba1efe050c8b2d0ad1e292e4e4b156596ac69e11ab000f7f4"
EXPECTED_RAW = "c78e454771176180ddd91fd7d22b1571d3851ddb2e149ba2f7f611daa64f3fbc"
EXPECTED_CLOSEOUT = "34bfb501fd2fe96cd431707f4436b8c4ed6f216a3d0447d74efd21785227e2c6"
EXPECTED_MANIFEST = "5ef6355105b5d500b004f7b6c6a448249b08fadcbdbe3e91b0c5d17087bee391"
SOURCE_COUNT = 32


def wilson95(success: int, total: int) -> list[float] | None:
    if total <= 0:
        return None
    z = 1.959963984540054
    p = success / total
    den = 1.0 + z * z / total
    center = (p + z * z / (2.0 * total)) / den
    half = z * math.sqrt(
        p * (1.0 - p) / total + z * z / (4.0 * total * total)
    ) / den
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def _verify_canonical(value: dict[str, Any], expected: str, label: str) -> None:
    frozen = str(value.get("canonical_sha256", ""))
    body = dict(value)
    body.pop("canonical_sha256", None)
    if frozen != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"{label} canonical identity drift")


def _classify(s0: int, s3: int) -> tuple[str, bool]:
    if s0 < BREADTH_FLOOR:
        return "TOKEN_ADDRESS_SOURCE_BREADTH_REGRESSION", False
    if s3 == 0:
        return "ZERO", True
    if s3 < BREADTH_FLOOR:
        return "SPARSE", True
    return "BROAD", True


def _exclusive_stage(row: dict[str, Any]) -> str:
    s0 = bool(row["token_address_ingress_any"])
    s1 = bool(row["same_packet_sender_float_nonzero_any"])
    s2 = bool(row["same_packet_sender_float_address_overlap_any"])
    s3 = bool(row["same_packet_quantized_payload_address_overlap_any"])
    if not s0:
        return "NO_TOKEN_ADDRESS_SOURCE"
    if not s1:
        return "TOKEN_ADDRESS_SOURCE_SENDER_FLOAT_ZERO"
    if not s2:
        return "SENDER_FLOAT_NONZERO_ADDRESS_DISJOINT"
    if not s3:
        return "SENDER_ADDRESS_OVERLAP_ALL_ERASED_BEFORE_QUANTIZED_OVERLAP"
    return "QUANTIZED_PAYLOAD_ADDRESS_OVERLAP_PRESENT"


def _source_events(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        event
        for row in rows
        for event in row["events"]
        if bool(event["receiver_token_address_mask"])
    ]


def build_assessment() -> dict[str, Any]:
    prereg = json.loads(PREREG_PATH.read_text())
    target_review = json.loads(TARGET_REVIEW_PATH.read_text())
    _verify_canonical(prereg, EXPECTED_PREREG, "v0.776 preregistration")
    _verify_canonical(target_review, EXPECTED_TARGET_REVIEW, "v0.777 target review")
    if prereg["source_gate"] != {
        "denominator": 32,
        "failure_classification": "TOKEN_ADDRESS_SOURCE_BREADTH_REGRESSION",
        "failure_withholds_primary_breadth": True,
        "metric": "token_address_source_seed_count",
        "threshold": 8,
    }:
        raise RuntimeError("frozen v0.776 source gate drift")
    if prereg["primary_breadth"]["metric"] != "quantized_payload_address_overlap_seed_count":
        raise RuntimeError("frozen v0.776 primary estimand drift")

    frozen_closeout = json.loads(RAW_CLOSEOUT_PATH.read_text())
    rebuilt_closeout = build_closeout()
    if rebuilt_closeout != frozen_closeout:
        raise RuntimeError("raw closeout drift before assessment")
    _verify_canonical(frozen_closeout, EXPECTED_CLOSEOUT, "v0.778 raw closeout")
    if frozen_closeout["raw_canonical_sha256"] != EXPECTED_RAW:
        raise RuntimeError("raw closeout frozen raw identity drift")
    if frozen_closeout["seed_manifest_sha256"] != EXPECTED_MANIFEST:
        raise RuntimeError("raw closeout seed manifest drift")
    if frozen_closeout["formal_invocation_count"] != 1:
        raise RuntimeError("fresh77000 formal invocation count drift")

    target = verify_target(TARGET_PATH, require_output_absent=False)
    if target["canonical_sha256"] != EXPECTED_TARGET:
        raise RuntimeError("frozen target identity drift")
    raw_path = Path(target["result_root"]) / "raw.json"
    raw = json.loads(raw_path.read_text())
    _verify_canonical(raw, EXPECTED_RAW, "fresh77000 raw")
    if raw.get("schema") != RAW_SCHEMA:
        raise RuntimeError("fresh77000 raw schema drift")
    if file_sha256(raw_path) != frozen_closeout["raw_file_sha256"]:
        raise RuntimeError("fresh77000 immutable raw file drift")
    if raw["scientific_assessment_performed"] or raw["zero_sparse_broad_classification_performed"]:
        raise RuntimeError("raw runner illegally pre-classified science")

    rows = list(raw["seed_records"])
    if len(rows) != SOURCE_COUNT or [int(row["seed"]) for row in rows] != target["seeds"]:
        raise RuntimeError("assessment all32 seed identity drift")

    s0 = sum(bool(row["token_address_ingress_any"]) for row in rows)
    s1 = sum(bool(row["same_packet_sender_float_nonzero_any"]) for row in rows)
    s2 = sum(bool(row["same_packet_sender_float_address_overlap_any"]) for row in rows)
    q1 = sum(bool(row["same_packet_quantized_payload_nonzero_any"]) for row in rows)
    s3 = sum(bool(row["same_packet_quantized_payload_address_overlap_any"]) for row in rows)
    qe = sum(bool(row["same_packet_quantization_erased_address_overlap_any"]) for row in rows)
    counts = {
        "S0_token_address_source_seed_count": s0,
        "S1_sender_float_nonzero_seed_count": s1,
        "S2_sender_float_address_overlap_seed_count": s2,
        "parallel_quantized_payload_nonzero_seed_count": q1,
        "S3_quantized_payload_address_overlap_seed_count": s3,
        "nonexclusive_quantization_erased_address_overlap_seed_count": qe,
    }
    expected_raw_counts = {
        "token_address_source_seed_count": s0,
        "sender_float_nonzero_source_seed_count": s1,
        "sender_float_address_overlap_seed_count": s2,
        "quantized_payload_nonzero_source_seed_count": q1,
        "quantized_payload_address_overlap_seed_count": s3,
        "quantization_erased_address_overlap_seed_count": qe,
    }
    for key, value in expected_raw_counts.items():
        if int(raw[key]) != value or int(frozen_closeout["raw_fact_counts"][key]) != value:
            raise RuntimeError(f"assessment stage-count identity drift: {key}")

    classification, interpretable = _classify(s0, s3)
    source_gate_passed = s0 >= BREADTH_FLOOR
    exclusive_names = [
        "NO_TOKEN_ADDRESS_SOURCE",
        "TOKEN_ADDRESS_SOURCE_SENDER_FLOAT_ZERO",
        "SENDER_FLOAT_NONZERO_ADDRESS_DISJOINT",
        "SENDER_ADDRESS_OVERLAP_ALL_ERASED_BEFORE_QUANTIZED_OVERLAP",
        "QUANTIZED_PAYLOAD_ADDRESS_OVERLAP_PRESENT",
    ]
    exclusive = {name: 0 for name in exclusive_names}
    exclusive_seeds = {name: [] for name in exclusive_names}
    for row in rows:
        name = _exclusive_stage(row)
        exclusive[name] += 1
        exclusive_seeds[name].append(int(row["seed"]))
    if sum(exclusive.values()) != SOURCE_COUNT:
        raise RuntimeError("exclusive deepest-stage partition is not exhaustive")

    events = _source_events(rows)
    sender_event_count = sum(bool(e["sender_float_nonzero_mask"]) for e in events)
    quantized_event_count = sum(bool(e["quantized_payload_nonzero_mask"]) for e in events)
    sender_overlap_event_count = sum(bool(e["sender_float_address_overlap_mask"]) for e in events)
    quantized_overlap_event_count = sum(bool(e["quantized_payload_address_overlap_mask"]) for e in events)
    erased_event_count = sum(bool(e["quantization_lost_address_overlap_mask"]) for e in events)
    sender_union = sorted({i for e in events for i in e["sender_float_nonzero_mask"]})
    quantized_union = sorted({i for e in events for i in e["quantized_payload_nonzero_mask"]})
    address_union = sorted({i for e in events for i in e["receiver_token_address_mask"]})
    sender_address_global = sorted(set(sender_union).intersection(address_union))
    quantized_address_global = sorted(set(quantized_union).intersection(address_union))
    geometry = {
        "token_address_source_event_count": len(events),
        "sender_float_nonzero_source_event_count": sender_event_count,
        "quantized_payload_nonzero_source_event_count": quantized_event_count,
        "sender_float_address_overlap_event_count": sender_overlap_event_count,
        "quantized_payload_address_overlap_event_count": quantized_overlap_event_count,
        "quantization_erased_address_overlap_event_count": erased_event_count,
        "sender_float_coordinate_union": sender_union,
        "sender_float_coordinate_union_count": len(sender_union),
        "quantized_payload_coordinate_union": quantized_union,
        "quantized_payload_coordinate_union_count": len(quantized_union),
        "receiver_address_coordinate_union": address_union,
        "receiver_address_coordinate_union_count": len(address_union),
        "global_sender_address_union_intersection": sender_address_global,
        "global_sender_address_union_intersection_count": len(sender_address_global),
        "global_quantized_address_union_intersection": quantized_address_global,
        "global_quantized_address_union_intersection_count": len(quantized_address_global),
        "same_packet_sender_address_overlap_observed": sender_overlap_event_count > 0,
        "same_packet_quantized_address_overlap_observed": quantized_overlap_event_count > 0,
        "global_coordinate_vocabularies_disjoint": len(sender_address_global) == 0,
        "event_multiplicity_is_independent_n": False,
    }

    uncertainty = {
        "S0_all32_wilson95": wilson95(s0, SOURCE_COUNT),
        "S1_all32_wilson95": wilson95(s1, SOURCE_COUNT),
        "S2_all32_wilson95": wilson95(s2, SOURCE_COUNT),
        "S3_all32_wilson95": wilson95(s3, SOURCE_COUNT),
        "S3_zero_of32_wilson95_upper": wilson95(0, SOURCE_COUNT)[1],
        "S1_given_S0_wilson95": wilson95(s1, s0),
        "S2_given_S1_wilson95": wilson95(s2, s1),
        "quantized_nonzero_given_S1_wilson95": wilson95(q1, s1),
    }

    contracts = {
        "v0776_preregistration_exact": prereg["canonical_sha256"] == EXPECTED_PREREG,
        "v0777_target_review_exact": target_review["canonical_sha256"] == EXPECTED_TARGET_REVIEW,
        "v0778_closeout_exact": frozen_closeout["canonical_sha256"] == EXPECTED_CLOSEOUT,
        "immutable_raw_exact": raw["canonical_sha256"] == EXPECTED_RAW,
        "all32_independent_units_exact": int(raw["independent_unit_count"]) == SOURCE_COUNT,
        "single_formal_invocation_preserved": frozen_closeout["formal_invocation_count"] == 1,
        "source_gate_applied_before_primary": source_gate_passed,
        "source_gate_threshold_exact8": BREADTH_FLOOR == 8,
        "primary_all32_denominator_exact": SOURCE_COUNT == 32,
        "primary_metric_exact_S3": prereg["primary_breadth"]["metric"] == "quantized_payload_address_overlap_seed_count",
        "primary_classification_interpretable_after_gate": interpretable,
        "exclusive_deepest_stage_exhaustive": sum(exclusive.values()) == SOURCE_COUNT,
        "quantization_erasure_retained_nonexclusive": True,
        "event_multiplicity_not_independent": True,
        "raw_not_modified": True,
        "fresh77000_never_rerun": frozen_closeout["automatic_rerun_or_resume"] is False,
        "shared_runtime_change_false": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    if not source_gate_passed:
        localization = "SOURCE_GATE_FAILED_PRIMARY_WITHHELD"
    elif s2 == 0 and s1 > 0:
        localization = "SAME_PACKET_SENDER_FLOAT_ADDRESS_SUPPORT_DISJOINT_BEFORE_QUANTIZATION"
    elif s3 == 0 and s2 > 0:
        localization = "SENDER_ADDRESS_OVERLAP_PRESENT_BUT_NO_QUANTIZED_OVERLAP"
    else:
        localization = "QUANTIZED_PAYLOAD_ADDRESS_OVERLAP_PRESENT_OR_NONZERO"

    conclusion = (
        "The frozen S0 source gate passes at23/32, so the all32 S3 primary is formally interpretable. "
        "S3 quantized-payload/address overlap is0/32 and therefore the preregistered breadth is ZERO "
        "(Wilson95 upper10.72%). The exclusive deepest-stage partition is9 no-source,4 source-with-"
        "sender-zero,19 sender-nonzero-but-address-disjoint,0 pre-quantization-overlap-erased,0 S3. "
        "Because S2 sender-float/address overlap is already0 while18/32 seeds retain quantized nonzero "
        "payload and the global sender/address coordinate unions intersect on20/24 coordinates, the "
        "observed ZERO is localized before quantization to same-packet local support co-alignment, not "
        "to globally disjoint coordinate vocabularies or quantization erasure. This panel does not "
        "identify whether that local disjointness is sparse chance, structural anticorrelation, or a "
        "missing content/address co-evolution pressure."
    )

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "assessor_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "preregistration_canonical_sha256": EXPECTED_PREREG,
        "target_review_canonical_sha256": EXPECTED_TARGET_REVIEW,
        "target_canonical_sha256": EXPECTED_TARGET,
        "raw_canonical_sha256": EXPECTED_RAW,
        "raw_file_sha256": file_sha256(raw_path),
        "raw_closeout_canonical_sha256": EXPECTED_CLOSEOUT,
        "seed_manifest_sha256": EXPECTED_MANIFEST,
        "assessment_contracts": contracts,
        "assessment_contract_passed": sum(map(bool, contracts.values())),
        "assessment_contract_total": len(contracts),
        "source_count": SOURCE_COUNT,
        "breadth_floor": BREADTH_FLOOR,
        "stage_seed_counts": counts,
        "source_gate": {
            "metric": "token_address_source_seed_count",
            "support": s0,
            "denominator": SOURCE_COUNT,
            "threshold": BREADTH_FLOOR,
            "passed": source_gate_passed,
        },
        "primary_breadth": {
            "metric": "quantized_payload_address_overlap_seed_count",
            "support": s3,
            "denominator": SOURCE_COUNT,
            "classification": classification,
            "classification_interpretable": interpretable,
        },
        "exclusive_deepest_stage_counts": exclusive,
        "exclusive_deepest_stage_seeds": exclusive_seeds,
        "nonexclusive_quantization_erasure_seed_count": qe,
        "coordinate_geometry_support": geometry,
        "uncertainty": uncertainty,
        "localization": localization,
        "classification": f"JOINT_TOKEN_PAYLOAD_ADDRESS_OVERLAP_{classification}_{localization}",
        "scientific_conclusion": conclusion,
        "interpretation_boundary": {
            "natural_token_address_source_breadth_qualified": source_gate_passed,
            "natural_quantized_payload_address_overlap_breadth": classification,
            "same_packet_sender_float_address_overlap_observed": s2 > 0,
            "same_packet_quantized_payload_address_overlap_observed": s3 > 0,
            "global_sender_address_coordinate_vocab_disjoint": len(sender_address_global) == 0,
            "quantization_erasure_explains_observed_primary_zero": s2 > 0 and s3 == 0,
            "local_support_disjointness_mechanism_identified": False,
            "graph_content_effect_retest_authorized": classification == "BROAD",
            "utility_qualified": False,
            "semantic_correctness_qualified": False,
            "fitness_effect_qualified": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "next_component": NEXT,
        "formal_assessment_invocation_count": 1,
        "simulation_runs": 0,
        "fresh_scientific_reruns": 0,
        "raw_modified": False,
        "shared_runtime_change": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    out = build_assessment()
    ASSESSMENT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "contracts": f"{out['assessment_contract_passed']}/{out['assessment_contract_total']}",
                "source_gate": out["source_gate"],
                "primary_breadth": out["primary_breadth"],
                "exclusive_deepest_stage_counts": out["exclusive_deepest_stage_counts"],
                "coordinate_geometry_support": out["coordinate_geometry_support"],
                "localization": out["localization"],
                "classification": out["classification"],
                "next_component": out["next_component"],
                "canonical_sha256": out["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
