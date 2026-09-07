from __future__ import annotations

import hashlib
import json
from pathlib import Path
from statistics import median
from typing import Any

from studies.knowledge_natural_horizontal_exposure_panel_v1.closeout_raw import build_closeout
from studies.knowledge_natural_horizontal_exposure_panel_v1.contract import (
    BREADTH_FLOOR,
    LAYER_IDS,
    RAW_SCHEMA,
    RESULT_ROOT,
    SEEDS,
    SOURCE_COUNT,
    canonical_sha256,
    verify_target,
)

HERE = Path(__file__).resolve().parent
RAW_CLOSEOUT = HERE / "raw_closeout.json"
ASSESSMENT = HERE / "assessment.json"
SCHEMA = "se-knowledge-natural-horizontal-exposure-assessment-v1"
EXPECTED_TARGET = "41e896d53d8abe49a33260f8ba6ae183d67be7876487fe585597e2478625fc12"
EXPECTED_RAW = "2508a74d542930c713ed6b447019386fd7c80082a9c115080399e7ca59ad119c"
EXPECTED_MANIFEST = "bab9b0e9b6a9d7e593bd906c71f7b90a6462614019d30c2e36e4b6e4e57673d9"

LAYER_COUNT_KEYS = {
    "L0_ACTIVE": "L0_active_entity_ticks",
    "L1_PENDING_TOKEN": "L1_pending_token_rows",
    "L2_SIGNAL_TARGET": "L2_valid_signal_target_events",
    "L3_PACKET_FROZEN": "L3_packet_frozen",
    "L4_PHYSICAL_DELIVERY": "L4_delivered_packet_events",
    "L5_RECEIVER_COMMIT": "L5_receiver_commits",
    "L6_ADDRESS_SUPPLY": "L6_addressed_entity_ticks",
    "L7_RECEIVER_COEXPOSURE": "L7_coexposed_entity_ticks",
}


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ratio(numerator: int, denominator: int) -> float | None:
    return None if denominator == 0 else numerator / denominator


def quantiles(values: list[int]) -> dict[str, float | int]:
    ordered = sorted(values)
    if not ordered:
        return {"min": 0, "median": 0.0, "max": 0}
    return {
        "min": int(ordered[0]),
        "median": float(median(ordered)),
        "max": int(ordered[-1]),
    }


def classify_l7(support: int) -> str:
    if support >= BREADTH_FLOOR:
        return "BROAD"
    if support >= 1:
        return "SPARSE"
    return "ZERO"


def classify_bottleneck(support: dict[str, int]) -> str:
    if support["L3_PACKET_FROZEN"] < BREADTH_FLOOR:
        return "SENDER_LIMITED"
    if support["L5_RECEIVER_COMMIT"] < BREADTH_FLOOR:
        return "TRANSPORT_OR_ADMISSION_LIMITED"
    if support["L6_ADDRESS_SUPPLY"] < BREADTH_FLOOR:
        return "ADDRESS_SUPPLY_LIMITED"
    if support["L7_RECEIVER_COEXPOSURE"] < BREADTH_FLOOR:
        return "RECIPIENT_ALIGNMENT_LIMITED"
    return "NO_BREADTH_BOTTLENECK"


def build_assessment() -> dict[str, Any]:
    frozen_closeout = json.loads(RAW_CLOSEOUT.read_text())
    rebuilt_closeout = build_closeout()
    if rebuilt_closeout != frozen_closeout:
        raise RuntimeError("raw closeout drift before assessment")
    if frozen_closeout["target_sha256"] != EXPECTED_TARGET:
        raise RuntimeError("assessment target identity drift")
    if frozen_closeout["raw_canonical_sha256"] != EXPECTED_RAW:
        raise RuntimeError("assessment raw identity drift")
    if frozen_closeout["seed_manifest_sha256"] != EXPECTED_MANIFEST:
        raise RuntimeError("assessment seed manifest drift")
    if frozen_closeout["science_payload_interpreted"] is not False:
        raise RuntimeError("raw closeout already interpreted science payload")
    if frozen_closeout["formal_invocation_count"] != 1:
        raise RuntimeError("formal invocation count drift")
    target = verify_target()["target"]
    raw = json.loads((RESULT_ROOT / "raw.json").read_text())
    if raw.get("schema") != RAW_SCHEMA or raw.get("canonical_sha256") != EXPECTED_RAW:
        raise RuntimeError("immutable raw identity drift")
    sources = raw.get("sources")
    if not isinstance(sources, list) or len(sources) != SOURCE_COUNT:
        raise RuntimeError("assessment requires all32 raw sources")
    if tuple(sorted(int(source["seed"]) for source in sources)) != SEEDS:
        raise RuntimeError("assessment source identity drift")

    support = {layer: 0 for layer in LAYER_IDS}
    totals = {layer: 0 for layer in LAYER_IDS}
    per_source_counts = {layer: [] for layer in LAYER_IDS}
    extra_totals = {
        "L5_ingress_rows": 0,
        "L6_presence_address_entity_ticks": 0,
        "L6_token_address_entity_ticks": 0,
        "L7_presence_coexposed": 0,
        "L7_token_coexposed": 0,
        "graph_call_count": 0,
        "signal_commit_call_count": 0,
        "freeze_call_count": 0,
        "delivery_call_count": 0,
        "receive_call_count": 0,
    }
    family_support = {
        "L6_presence_address": 0,
        "L6_token_address": 0,
        "L7_presence_coexposure": 0,
        "L7_token_coexposure": 0,
    }
    source_rows: list[dict[str, Any]] = []

    for source in sorted(sources, key=lambda item: int(item["seed"])):
        flags = source["source_flags"]
        counts = source["layer_counts"]
        seed = int(source["seed"])
        for layer in LAYER_IDS:
            if bool(flags[layer]):
                support[layer] += 1
            value = int(counts[LAYER_COUNT_KEYS[layer]])
            totals[layer] += value
            per_source_counts[layer].append(value)
        for key in extra_totals:
            extra_totals[key] += int(counts[key])
        family_support["L6_presence_address"] += int(counts["L6_presence_address_entity_ticks"] > 0)
        family_support["L6_token_address"] += int(counts["L6_token_address_entity_ticks"] > 0)
        family_support["L7_presence_coexposure"] += int(counts["L7_presence_coexposed"] > 0)
        family_support["L7_token_coexposure"] += int(counts["L7_token_coexposed"] > 0)
        source_rows.append(
            {
                "seed": seed,
                "source_flags": {layer: bool(flags[layer]) for layer in LAYER_IDS},
                "layer_counts": {layer: int(counts[LAYER_COUNT_KEYS[layer]]) for layer in LAYER_IDS},
                "presence_address_entity_ticks": int(counts["L6_presence_address_entity_ticks"]),
                "token_address_entity_ticks": int(counts["L6_token_address_entity_ticks"]),
                "presence_coexposed": int(counts["L7_presence_coexposed"]),
                "token_coexposed": int(counts["L7_token_coexposed"]),
            }
        )

    if support["L0_ACTIVE"] != SOURCE_COUNT:
        raise RuntimeError("all32 exact trajectories must have L0 support")
    if extra_totals["graph_call_count"] != 32 * 192:
        raise RuntimeError("assessment graph-call total drift")
    if extra_totals["delivery_call_count"] != 32 * 192:
        raise RuntimeError("assessment delivery-call total drift")
    if extra_totals["receive_call_count"] != 32 * 192:
        raise RuntimeError("assessment receive-call total drift")
    if extra_totals["signal_commit_call_count"] != extra_totals["freeze_call_count"]:
        raise RuntimeError("assessment signal/freeze call identity drift")
    if totals["L5_RECEIVER_COMMIT"] != extra_totals["L5_ingress_rows"]:
        raise RuntimeError("assessment commit/ingress identity drift")
    if totals["L7_RECEIVER_COEXPOSURE"] > totals["L5_RECEIVER_COMMIT"]:
        raise RuntimeError("coexposure exceeds receiver ingress")
    if totals["L7_RECEIVER_COEXPOSURE"] > totals["L6_ADDRESS_SUPPLY"]:
        raise RuntimeError("coexposure exceeds global address supply")

    l7_class = classify_l7(support["L7_RECEIVER_COEXPOSURE"])
    bottleneck = classify_bottleneck(support)
    classification = f"NATURAL_HORIZONTAL_EXPOSURE_{l7_class}_{bottleneck}"
    layer_stats = {
        layer: {
            "source_support": support[layer],
            "source_rate": support[layer] / SOURCE_COUNT,
            "event_total": totals[layer],
            "per_source_count": quantiles(per_source_counts[layer]),
        }
        for layer in LAYER_IDS
    }
    transitions = {
        "L2_to_L3_packet_freeze_event_ratio": ratio(totals["L3_PACKET_FROZEN"], totals["L2_SIGNAL_TARGET"]),
        "L3_to_L4_delivery_event_ratio": ratio(totals["L4_PHYSICAL_DELIVERY"], totals["L3_PACKET_FROZEN"]),
        "L4_to_L5_commit_event_ratio": ratio(totals["L5_RECEIVER_COMMIT"], totals["L4_PHYSICAL_DELIVERY"]),
        "L5_to_L7_same_receiver_alignment_ratio": ratio(totals["L7_RECEIVER_COEXPOSURE"], totals["L5_RECEIVER_COMMIT"]),
    }
    contracts = {
        "raw_closeout_exact": rebuilt_closeout == frozen_closeout,
        "target_exact": frozen_closeout["target_sha256"] == EXPECTED_TARGET,
        "raw_exact": frozen_closeout["raw_canonical_sha256"] == EXPECTED_RAW,
        "manifest_exact": frozen_closeout["seed_manifest_sha256"] == EXPECTED_MANIFEST,
        "all32_sources_used": len(source_rows) == SOURCE_COUNT,
        "all32_unconditional_denominator": target["all_source_unconditional_denominator"] == SOURCE_COUNT,
        "breadth_floor_exact8": int(target["breadth_floor"]) == BREADTH_FLOOR == 8,
        "no_fresh_rerun": frozen_closeout["formal_invocation_count"] == 1,
        "full_budget": frozen_closeout["world_steps_observed"] == frozen_closeout["world_step_budget"] == 6144,
        "graph_calls_exact6144": extra_totals["graph_call_count"] == 6144,
        "delivery_calls_exact6144": extra_totals["delivery_call_count"] == 6144,
        "receive_calls_exact6144": extra_totals["receive_call_count"] == 6144,
        "signal_freeze_call_identity": extra_totals["signal_commit_call_count"] == extra_totals["freeze_call_count"],
        "commit_ingress_identity": totals["L5_RECEIVER_COMMIT"] == extra_totals["L5_ingress_rows"],
        "selection_v7_still_out": raw["selection_qualification"] is False and raw["V7_authorized"] is False,
    }

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "assessor_source_sha256": file_sha256(Path(__file__)),
        "target_sha256": EXPECTED_TARGET,
        "raw_canonical_sha256": EXPECTED_RAW,
        "seed_manifest_sha256": EXPECTED_MANIFEST,
        "assessment_contracts": contracts,
        "assessment_contract_passed": sum(map(bool, contracts.values())),
        "assessment_contract_total": len(contracts),
        "source_count": SOURCE_COUNT,
        "breadth_floor": BREADTH_FLOOR,
        "layer_stats": layer_stats,
        "family_support": family_support,
        "extra_event_totals": extra_totals,
        "transition_ratios": transitions,
        "l7_classification": l7_class,
        "bottleneck_classification": bottleneck,
        "classification": classification,
        "source_rows": source_rows,
        "interpretation_boundary": {
            "natural_exposure_qualified": l7_class == "BROAD",
            "same_receiver_coexposure_observed": support["L7_RECEIVER_COEXPOSURE"] > 0,
            "utility_qualified": False,
            "fitness_effect_qualified": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "inherited_readback_maturation_qualified": False,
        },
        "simulation_runs": 0,
        "fresh_scientific_reruns": 0,
        "raw_modified": False,
        "shared_runtime_change": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    if ASSESSMENT.exists():
        raise FileExistsError("assessment already exists; formal assessment is write-once")
    out = build_assessment()
    ASSESSMENT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "contracts": f"{out['assessment_contract_passed']}/{out['assessment_contract_total']}",
        "source_support": {layer: value["source_support"] for layer, value in out["layer_stats"].items()},
        "event_totals": {layer: value["event_total"] for layer, value in out["layer_stats"].items()},
        "family_support": out["family_support"],
        "transition_ratios": out["transition_ratios"],
        "l7_classification": out["l7_classification"],
        "bottleneck_classification": out["bottleneck_classification"],
        "classification": out["classification"],
        "canonical_sha256": out["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
