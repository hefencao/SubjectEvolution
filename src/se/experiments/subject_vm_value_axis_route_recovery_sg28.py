"""SG-28 retrospective route recovery across frozen SG-19 and SG-25 value-axis evidence.

This module does not rerun the world and does not qualify a new capability.  It
exists to stop treating a designer-chosen positive reproduction readout as the
value-system target after the frozen evidence failed to establish that scalar
sign as a source-independent fitness direction.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .subject_vm_multiopportunity_value_system_sg15 import REPRODUCTION_FACT_INDEX
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES

SCHEMA = "se-subject-vm-value-axis-route-recovery-sg28-v1"
STATUS = "ROUTE-RECOVERY-STATIC-REPRODUCTION-SIGN-IDENTIFIABILITY-NOT-ESTABLISHED"
SG19_ASSESSMENT_SCHEMA = "se-subject-vm-denovo-context-joint-value-formation-sg19-assessment-v1"
SG25_ASSESSMENT_SCHEMA = "se-subject-vm-rare-reproduction-sign-invasion-sg25-formal-assessment-v1"


def _mean(values: list[float]) -> float:
    return float(np.mean(np.asarray(values, dtype=np.float64))) if values else 0.0


def _sg19_axis(sources: list[dict[str, Any]], axis: str) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for source in sources:
        d = source[axis]
        rows.append(
            {
                "seed": int(source["seed"]),
                "supply_positive_fraction_nonzero": float(d["supply"]["positive_fraction_nonzero"]),
                "final_positive_fraction_nonzero": float(d["final"]["positive_fraction_nonzero"]),
                "positive_enrichment": float(d["positive_enrichment"]),
                "write_cut_positive_enrichment": float(d["write_cut_positive_enrichment"]),
                "learning_specific_enrichment_gap": float(d["learning_specific_enrichment_gap"]),
            }
        )
    enrichment = [r["positive_enrichment"] for r in rows]
    learning_gap = [r["learning_specific_enrichment_gap"] for r in rows]
    return {
        "source_count": len(rows),
        "positive_enrichment_positive_count": sum(v > 0.0 for v in enrichment),
        "positive_enrichment_negative_count": sum(v < 0.0 for v in enrichment),
        "mean_positive_enrichment": _mean(enrichment),
        "learning_specific_gap_positive_count": sum(v > 0.0 for v in learning_gap),
        "learning_specific_gap_negative_count": sum(v < 0.0 for v in learning_gap),
        "mean_learning_specific_enrichment_gap": _mean(learning_gap),
        "per_source": rows,
    }


def audit(
    *,
    sg19_assessment_path: str | Path,
    sg25_assessment_path: str | Path,
    output: str | Path,
) -> dict[str, Any]:
    sg19 = json.loads(Path(sg19_assessment_path).read_text(encoding="utf-8"))
    sg25 = json.loads(Path(sg25_assessment_path).read_text(encoding="utf-8"))
    if sg19.get("schema") != SG19_ASSESSMENT_SCHEMA or not sg19.get("formal"):
        raise ValueError("SG-28 requires the frozen SG-19 formal assessment")
    if sg19.get("acquisition_selection_qualified") is not True or sg19.get("joint_selection_qualified") is not False:
        raise ValueError("SG-28 expected the frozen SG-19 acquisition-qualified / joint-negative boundary")
    if sg25.get("schema") != SG25_ASSESSMENT_SCHEMA or not sg25.get("formal"):
        raise ValueError("SG-28 requires the frozen SG-25 formal assessment")
    if sg25.get("qualified") is not False or sg25.get("stable_winner_sign") is not None:
        raise ValueError("SG-28 expected the frozen SG-25 no-stable-winner result")

    acquisition = _sg19_axis(sg19["sources"], "acquisition")
    reproduction = _sg19_axis(sg19["sources"], "reproduction")
    sg25_surface = {
        "source_count": int(sg25["source_count"]),
        "positive_vs_neutral_positive_count": int(sg25["positive_directional_count"]),
        "negative_vs_neutral_negative_count": int(sg25["negative_negative_count"]),
        "positive_vs_negative_positive_count": int(sg25["positive_minus_negative_directional_count"]),
        "mean_positive_vs_neutral": float(sg25["mean_positive_invasion_effect"]),
        "mean_negative_vs_neutral": float(sg25["mean_negative_invasion_effect"]),
        "mean_positive_vs_negative": float(sg25["mean_positive_minus_negative_effect"]),
        "winner_candidates": dict(sg25["winner_candidates"]),
        "stable_winner_sign": sg25["stable_winner_sign"],
    }

    expected_reproduction_index = len(OBJECTIVE_EVENT_DELTA_NAMES) + 8
    if REPRODUCTION_FACT_INDEX != expected_reproduction_index:
        raise ValueError("SG-28 reproduction Objective-Fact identity changed")

    out = {
        "schema": SCHEMA,
        "status": STATUS,
        "observer_only": True,
        "retrospective_route_recovery": True,
        "qualified_capability_claim": False,
        "reruns_world": False,
        "reproduction_objective_fact": {
            "experiment_label": "reproduction",
            "fact_coordinate": "resolution_energy_cost",
            "fact_index": int(REPRODUCTION_FACT_INDEX),
            "objective_fact_encodes_good_bad": False,
            "fixed_positive_sign_is_value_authority": False,
        },
        "sg19_axis_evidence": {
            "acquisition": acquisition,
            "reproduction": reproduction,
            "frozen_acquisition_selection_qualified": True,
            "frozen_joint_positive_selection_qualified": False,
        },
        "sg25_controlled_reproduction_sign_surface": sg25_surface,
        "route_decision": {
            "static_reproduction_positive_is_known_correct_direction": False,
            "static_reproduction_scalar_sign_identifiability_established": False,
            "continue_later_turnover_as_primary_value_system_route": False,
            "retain_sg26_sg27_as_negative_localization_evidence": True,
            "next_capability_question": (
                "Can the unified Subject Graph make interpretation of the same objective reproduction-cost fact "
                "depend on ordinary endogenous context/state, and can that graph-owned interpretation drive the "
                "existing lifetime-learning path without an experiment-side sign selector?"
            ),
        },
        "interpretation_boundary": (
            "SG-19 supports a stable selected direction on the acquisition axis, but its reproduction-cost axis is "
            "source-heterogeneous; SG-25 independently fails to identify positive, negative, or neutral as a stable "
            "controlled rare-focal scalar winner. Therefore later-cohort turnover may explain individual trajectories "
            "but must not be used to rescue a designer-chosen positive reproduction sign as the VAL-01 target."
        ),
        "next_component_boundary": (
            "Use controlled-value middleware only to test the downstream expressivity of context-conditioned, graph-owned "
            "interpretation of the same Objective-Fact using ordinary Subject Graph state/input. Do not encode a correct sign "
            "in the world, do not feed lifecycle outcome back as a selector, and do not change shared runtime unless an actual "
            "generic substrate gap is demonstrated."
        ),
        "shared_runtime_changed": False,
    }
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sg19-assessment", required=True)
    parser.add_argument("--sg25-assessment", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(audit(sg19_assessment_path=args.sg19_assessment, sg25_assessment_path=args.sg25_assessment, output=args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
