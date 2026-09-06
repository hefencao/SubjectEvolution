from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/generic_first_newborn_channel0_harvest_observer_panel_v1"
)
HERE = Path(__file__).resolve().parent
RAW_CLOSEOUT = Path(
    "studies/heredity_first_newborn_channel0_harvest_observer_panel_v1/raw_execution.json"
)
V0745_REVIEW = Path(
    "studies/knowledge_first_newborn_channel0_harvest_allocation_opportunity_identifiability_review_v1/review.json"
)
RAW_CLOSEOUT_CANON = "efa3298b71e0f4135e1e81a113742a21fb0b21f004123d7eb9753ce14e6772f2"
V0745_CANON = "baa38a673106a8c955d631580bbcb929821a2c0d9ce5c8e57eccc33f1929e084"
TARGET_SHA = "15a1c3f269ab7681ea6d9e4da22e9ed52f3b5e1c1dce30bb9514acdb0ce38901"
EXECUTION_SHA = "5bc536f385884b852a91d36326f7eb4bff61869c20c28d3b03d7c0d831162769"
TOTAL_HARVEST_BUDGET = 0.78
TOL = 1.0e-8
PACKET_POSITIVE = {66100107, 66100220}
GROSS_SUFFICIENT = {66100111, 66100132, 66100206, 66100213, 66100218}
NEXT_C = "REVIEW_GENERIC_FIRST_NEWBORN_EXCLUSIVE_HARVEST_ALLOCATION_BODY_ENERGY_REQUIREMENT_MECHANISM_ADMISSION"
NEXT_MIXED = "REVIEW_GENERIC_FIRST_NEWBORN_CHANNEL0_OBSERVER_MIXED_OWNER_ROUTE_HARD_STOP"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def desc(values: list[float]) -> dict[str, Any]:
    x = [float(v) for v in values]
    if not x:
        return {"n": 0}
    ordered = sorted(x)
    def quantile(q: float) -> float:
        if len(ordered) == 1:
            return ordered[0]
        pos = q * (len(ordered) - 1)
        lo = int(math.floor(pos)); hi = int(math.ceil(pos))
        if lo == hi:
            return ordered[lo]
        frac = pos - lo
        return ordered[lo] * (1.0 - frac) + ordered[hi] * frac
    return {
        "n": len(x),
        "mean": statistics.mean(x),
        "median": statistics.median(x),
        "q25": quantile(0.25),
        "q75": quantile(0.75),
        "min": min(x),
        "max": max(x),
    }


def load_source_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for directory in sorted(ROOT.glob("source_*_*")):
        raw = json.loads((directory / "raw.json").read_text())
        seed = int(raw["seed"])
        events: list[dict[str, Any]] = []
        for event in raw["harvest_records"]:
            affinity_q = [int(v) for v in event["resource_affinity_q"]]
            affinity_total = sum(affinity_q)
            if affinity_total <= 0:
                raise RuntimeError("invalid affinity probability budget")
            baseline_p0 = float(affinity_q[0] / affinity_total)
            p0 = float(event["channel0_preference_probability"])
            admitted0 = float(event["channel0_counterfactual_admitted_request"])
            events.append(
                {
                    "seed": seed,
                    "panel": str(raw["panel"]),
                    "submit_tick": int(event["submit_tick"]),
                    "opportunity0": float(event["channel0_immediate_opportunity"]),
                    "fair_share0": float(event["channel0_local_fair_share"]),
                    "p0": p0,
                    "baseline_p0": baseline_p0,
                    "delta_p0": p0 - baseline_p0,
                    "selected0": bool(event["selected_channel0"]),
                    "selected_other_with_opportunity": bool(
                        event["channel0_opportunity_positive_but_selected_other"]
                    ),
                    "storage_clipped0": admitted0 < TOTAL_HARVEST_BUDGET - 1.0e-7,
                    "counterfactual_admitted0": admitted0,
                    "gathered0": float(event["gathered"][0]),
                    "same_cell_harvester_count": int(event["same_cell_harvester_count"]),
                    "keyed_reconstruction_exact": bool(
                        event["keyed_draw_reconstructs_unconstrained_request"]
                    ) and int(event["selected_channel"]) == int(event["selected_channel_from_probability_draw"]),
                }
            )
        rows.append(
            {
                "seed": seed,
                "panel": str(raw["panel"]),
                "packet_negative": seed not in PACKET_POSITIVE,
                "gross_sufficient": seed in GROSS_SUFFICIENT,
                "events": events,
            }
        )
    return rows


def group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    events = [event for row in rows for event in row["events"]]
    expected = sum(event["p0"] for event in events)
    variance = sum(event["p0"] * (1.0 - event["p0"]) for event in events)
    realized = sum(event["selected0"] for event in events)
    delta = [event["delta_p0"] for event in events]
    return {
        "source_count": len(rows),
        "harvest_event_count": len(events),
        "channel0_opportunity_positive_events": sum(event["opportunity0"] > TOL for event in events),
        "channel0_opportunity_zero_events": sum(event["opportunity0"] <= TOL for event in events),
        "channel0_immediate_opportunity": desc([event["opportunity0"] for event in events]),
        "channel0_local_fair_share": desc([event["fair_share0"] for event in events]),
        "effective_p0": desc([event["p0"] for event in events]),
        "inherited_baseline_p0": desc([event["baseline_p0"] for event in events]),
        "contextual_delta_p0": desc(delta),
        "contextual_p0_changed_events": sum(abs(value) > 1.0e-12 for value in delta),
        "contextual_p0_lower_events": sum(value < -1.0e-12 for value in delta),
        "contextual_p0_higher_events": sum(value > 1.0e-12 for value in delta),
        "expected_selected0_sum_p0": expected,
        "realized_selected0": realized,
        "realized_minus_expected_selected0": realized - expected,
        "sampling_standard_deviation": math.sqrt(variance),
        "sampling_standardized_difference": (
            (realized - expected) / math.sqrt(variance) if variance > 0 else 0.0
        ),
        "selected_other_with_positive_channel0_opportunity": sum(
            event["selected_other_with_opportunity"] for event in events
        ),
        "channel0_storage_clipped_events": sum(event["storage_clipped0"] for event in events),
        "channel0_counterfactual_admitted_request": desc(
            [event["counterfactual_admitted0"] for event in events]
        ),
        "actual_gathered0_positive_events": sum(event["gathered0"] > TOL for event in events),
        "all_keyed_reconstruction_exact": all(event["keyed_reconstruction_exact"] for event in events),
    }


def build_assessment() -> dict[str, Any]:
    closeout = json.loads(RAW_CLOSEOUT.read_text())
    v0745 = json.loads(V0745_REVIEW.read_text())
    if closeout.get("canonical_sha256") != RAW_CLOSEOUT_CANON:
        raise RuntimeError("raw closeout drift")
    if v0745.get("canonical_sha256") != V0745_CANON:
        raise RuntimeError("v0.745 review drift")
    if not v0745["source_facts"]["equal_channel_multipliers"]:
        raise RuntimeError("baseline p0 formula requires equal channel multipliers")
    execution = json.loads((ROOT / "execution.json").read_text())
    if execution.get("canonical_sha256") != EXECUTION_SHA:
        raise RuntimeError("execution drift")
    if execution.get("target_sha256") != TARGET_SHA:
        raise RuntimeError("target drift")

    rows = load_source_rows()
    all32 = group(rows)
    packet_negative = [row for row in rows if row["packet_negative"]]
    gross_insufficient = [row for row in packet_negative if not row["gross_sufficient"]]
    gross_sufficient = [row for row in rows if row["gross_sufficient"]]
    p1 = [row for row in rows if row["panel"] == "P1"]
    p2 = [row for row in rows if row["panel"] == "P2"]

    clean_c_route = (
        all32["channel0_opportunity_zero_events"] == 0
        and all32["contextual_p0_changed_events"] == 0
        and all32["channel0_storage_clipped_events"] == 0
        and all32["all_keyed_reconstruction_exact"]
    )
    classification = (
        "CURRENT_CELL_CHANNEL0_OPPORTUNITY_PRESENT_CONTEXTUAL_PREFERENCE_EQUALS_INHERITED_BASELINE_"
        "NO_STORAGE_CLIP_EXCLUSIVE_KEYED_SAMPLING_REMAINS_ARCHITECTURE_REVIEW"
        if clean_c_route
        else "MIXED_CHANNEL0_OPPORTUNITY_PREFERENCE_STORAGE_COMPOSITION_ROUTE_HARD_STOP_REVIEW_REQUIRED"
    )
    next_component = NEXT_C if clean_c_route else NEXT_MIXED
    source_facts = {
        "raw_closeout_exact": closeout["canonical_sha256"] == RAW_CLOSEOUT_CANON,
        "execution_exact": execution["canonical_sha256"] == EXECUTION_SHA,
        "source32": len(rows) == 32,
        "harvest_event122": all32["harvest_event_count"] == 122,
        "realized_selected0_36": all32["realized_selected0"] == 36,
        "actual_gathered0_positive_36": all32["actual_gathered0_positive_events"] == 36,
        "all_keyed_reconstruction_exact": all32["all_keyed_reconstruction_exact"],
        "support_packet_negative30": len(packet_negative) == 30,
        "support_gross_insufficient25": len(gross_insufficient) == 25,
        "support_gross_sufficient5": len(gross_sufficient) == 5,
        "simulation_runs_zero": True,
    }
    assessment = {
        "schema": "se-generic-first-newborn-channel0-harvest-observer-assessment-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "all32": all32,
        "support_strata": {
            "P1": group(p1),
            "P2": group(p2),
            "packet_negative30": group(packet_negative),
            "gross_insufficient25": group(gross_insufficient),
            "gross_sufficient5": group(gross_sufficient),
        },
        "route_interpretation": {
            "current_cell_opportunity_branch_A_supported": all32["channel0_opportunity_zero_events"] > 0,
            "contextual_preference_branch_B_supported": all32["contextual_p0_changed_events"] > 0,
            "exclusive_sampling_branch_C_selected": clean_c_route,
            "storage_room_branch_D_supported": all32["channel0_storage_clipped_events"] > 0,
            "sampling_difference_is_descriptive_not_a_formal_gate": True,
            "post_assessment_hard_stop_obeyed": True,
        },
        "classification": classification,
        "next_component": next_component,
        "simulation_runs": 0,
        "raw_mutation": False,
        "scientific_replay_runs": 0,
        "intervention_authorized": False,
        "knowledge_readback_claim_authorized": False,
    }
    assessment["canonical_sha256"] = canon(assessment)
    return assessment


def main() -> None:
    assessment = build_assessment()
    (HERE / "assessment.json").write_text(
        json.dumps(assessment, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "source_fact_passed": assessment["source_fact_passed"],
                "source_fact_total": assessment["source_fact_total"],
                "all32": assessment["all32"],
                "classification": assessment["classification"],
                "next_component": assessment["next_component"],
                "canonical_sha256": assessment["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
