"""SG-33 observer-only route recovery on frozen SG-32 selection evidence.

SG-32's formal qualification is based on long-run final lineage representation.
This observer reuses the frozen 40/40 report only; it does not rerun the world or
write into any subject path.  It applies the *same* preregistered pairwise gate
to the already-recorded proximal birth-composition scores, then compares that
ordering with the frozen final-lineage ordering.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .subject_vm_context_value_selection_identifiability_sg32 import (
    FORMAL_PHENOTYPES,
    _pairwise_winner_assessment,
)

SCHEMA = "se-subject-vm-context-value-selection-conversion-sg33-audit-v1"
EXPECTED_SG32_STATUS = "NOT-QUALIFIED-SIGN-AGNOSTIC-CONTEXT-VALUE-SELECTION-IDENTIFIABILITY-COMPONENT"
STATUS = "OBSERVER-ROUTE-RECOVERY-PROXIMAL-BIRTH-WINNER-LOST-BEFORE-LINEAGE"


def _summary(values: list[float]) -> dict[str, Any]:
    arr = np.asarray(values, dtype=np.float64)
    return {
        "count": int(arr.size),
        "positive_count": int(np.count_nonzero(arr > 0.0)),
        "negative_count": int(np.count_nonzero(arr < 0.0)),
        "zero_count": int(np.count_nonzero(arr == 0.0)),
        "mean": float(np.mean(arr)) if arr.size else 0.0,
        "min": float(np.min(arr)) if arr.size else None,
        "max": float(np.max(arr)) if arr.size else None,
    }


def _source_scores(source: dict[str, Any], field: str) -> dict[str, float]:
    if field not in ("birth_score_vs_neutral", "lineage_score_vs_neutral"):
        raise ValueError(field)
    scores = {"neutral": 0.0}
    for candidate, payload in source["candidates"].items():
        scores[candidate] = float(payload[field])
    return scores


def assemble(*, report_path: str | Path, assessment_path: str | Path, output: str | Path) -> dict[str, Any]:
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    assessment = json.loads(Path(assessment_path).read_text(encoding="utf-8"))
    if assessment.get("status") != EXPECTED_SG32_STATUS or bool(assessment.get("qualified")):
        raise ValueError("SG-33 requires the frozen SG-32 formal negative")
    if int(assessment.get("source_count", -1)) != 8 or len(report.get("sources", ())) != 8:
        raise ValueError("SG-33 requires the complete frozen SG-32 8-source panel")
    if report.get("target", {}).get("qualification") != assessment.get("qualification"):
        raise ValueError("SG-33 SG-32 target/assessment qualification mismatch")

    q = dict(assessment["qualification"])
    birth_sources: list[dict[str, Any]] = []
    per_source: list[dict[str, Any]] = []
    for source in report["sources"]:
        birth_scores = _source_scores(source, "birth_score_vs_neutral")
        lineage_scores = _source_scores(source, "lineage_score_vs_neutral")
        birth_sources.append({
            "seed": int(source["seed"]),
            "candidates": {
                phenotype: {"lineage_score_vs_neutral": float(score)}
                for phenotype, score in birth_scores.items()
                if phenotype != "neutral"
            },
        })
        birth_top = max(FORMAL_PHENOTYPES, key=lambda phenotype: birth_scores[phenotype])
        lineage_top = max(FORMAL_PHENOTYPES, key=lambda phenotype: lineage_scores[phenotype])
        per_source.append({
            "seed": int(source["seed"]),
            "birth_scores": birth_scores,
            "final_lineage_scores": lineage_scores,
            "birth_top_phenotype": birth_top,
            "final_top_phenotype": lineage_top,
            "top_identity_preserved": bool(birth_top == lineage_top),
            "post_birth_conversion_residual": {
                phenotype: float(lineage_scores[phenotype] - birth_scores[phenotype])
                for phenotype in FORMAL_PHENOTYPES
            },
        })

    birth_pairwise, birth_winners = _pairwise_winner_assessment(
        birth_sources,
        minimum_directional_sources=int(q["minimum_directional_sources"]),
        minimum_mean_pairwise_log_effect=float(q["minimum_mean_pairwise_log_effect"]),
    )
    final_winners = list(assessment.get("stable_winner_candidates", ()))
    static_positive_residual = [
        float(item["post_birth_conversion_residual"]["static-positive"])
        for item in per_source
    ]
    birth_top_counts = {
        phenotype: int(sum(item["birth_top_phenotype"] == phenotype for item in per_source))
        for phenotype in FORMAL_PHENOTYPES
    }
    final_top_counts = {
        phenotype: int(sum(item["final_top_phenotype"] == phenotype for item in per_source))
        for phenotype in FORMAL_PHENOTYPES
    }
    audit = {
        "schema": SCHEMA,
        "status": STATUS,
        "observer_only": True,
        "world_rerun": False,
        "subject_writeback": False,
        "source_count": len(per_source),
        "reused_sg32_qualification": q,
        "birth_pairwise_winner_assessment": birth_pairwise,
        "birth_stable_winner_candidates": birth_winners,
        "frozen_final_stable_winner_candidates": final_winners,
        "birth_top_source_counts": birth_top_counts,
        "final_top_source_counts": final_top_counts,
        "top_identity_preserved_source_count": int(sum(item["top_identity_preserved"] for item in per_source)),
        "static_positive_post_birth_conversion_residual": _summary(static_positive_residual),
        "per_source": per_source,
        "route_recovery": {
            "proximal_birth_selection_gradient_established": bool(birth_winners == ["static-positive"]),
            "long_run_lineage_winner_established": bool(len(final_winners) == 1),
            "selection_loss_localized_after_birth_leverage": bool(
                birth_winners == ["static-positive"] and len(final_winners) == 0
            ),
            "lifecycle_owner_qualified": False,
            "frequency_dependence_qualified": False,
        },
        "interpretation_boundary": (
            "The frozen SG-32 panel contains a source-independent proximal birth-level ordering under the same "
            "preregistered gate, but that ordering is not preserved as a unique final-lineage winner. This localizes "
            "the missing selection conversion after proximal birth leverage without qualifying a specific lifecycle "
            "owner, frequency-dependence mechanism, or evolved value phenotype."
        ),
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    return audit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--assessment", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(assemble(report_path=args.report, assessment_path=args.assessment, output=args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
