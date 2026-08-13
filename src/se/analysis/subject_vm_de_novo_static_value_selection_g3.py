"""Assessment for SG-11G3 de-novo static value selection."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from se.experiments.subject_vm_short_paired_study import _sha256_file, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-de-novo-static-value-selection-g3-assessment-v1"


def assess(report: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    q = dict(target["qualification"])
    rows: list[dict[str, Any]] = []
    for record in report["records"]:
        intact = record["arms"]["mutation-intact"]
        cut = record["arms"]["mutation-write-cut"]
        supply = intact["neutral_parent_mutation_supply"]
        final = intact["final_alive_gate_distribution"]
        cut_supply = cut["neutral_parent_mutation_supply"]
        cut_final = cut["final_alive_gate_distribution"]
        intact_enrichment = float(final["positive_fraction_nonzero"] - supply["positive_fraction_nonzero"])
        cut_enrichment = float(cut_final["positive_fraction_nonzero"] - cut_supply["positive_fraction_nonzero"])
        enrichment_gap = float(intact_enrichment - cut_enrichment)
        cut_zero = max(
            abs(float(cut["final_positive_mean_harvest_learned_bias"])),
            abs(float(cut["final_negative_mean_harvest_learned_bias"])),
            abs(float(cut["final_zero_mean_harvest_learned_bias"])),
        ) <= float(q["write_cut_learned_bias_abs_max"])
        checks = {
            "neutral_founders": bool(intact["founders_zero_exact"] and cut["founders_zero_exact"]),
            "fixed_budget": bool(intact["resource_budget_exact_every_tick"] and cut["resource_budget_exact_every_tick"]),
            "mutation_supply": bool(
                int(supply["count"]) >= int(q["minimum_neutral_parent_mutants"])
                and int(supply["positive"]) >= int(q["minimum_each_sign"])
                and int(supply["negative"]) >= int(q["minimum_each_sign"])
                and int(cut_supply["count"]) >= int(q["minimum_neutral_parent_mutants"])
                and int(cut_supply["positive"]) >= int(q["minimum_each_sign"])
                and int(cut_supply["negative"]) >= int(q["minimum_each_sign"])
            ),
            "intact_positive_survival": int(intact["final_positive_alive"]) >= int(q["minimum_final_positive_alive"]),
            "intact_negative_suppression": int(intact["final_negative_alive"]) <= int(q["maximum_final_negative_alive"]),
            "intact_positive_fraction": float(final["positive_fraction_nonzero"]) >= float(q["minimum_final_positive_fraction_nonzero"]),
            "intact_sign_enrichment": intact_enrichment >= float(q["minimum_positive_fraction_enrichment"]),
            "learning_specific_enrichment": enrichment_gap >= float(q["minimum_enrichment_gap_over_write_cut"]),
            "positive_lifetime_learning": float(intact["final_positive_mean_harvest_learned_bias"]) >= float(q["minimum_positive_mean_harvest_learned_bias"]),
            "write_cut_zero": bool(cut_zero),
            "no_oracle_subject_path": bool(
                not record["subject_path_uses_scalar_reward"]
                and not record["subject_path_uses_attribution_selector"]
                and not record["subject_path_uses_a7_or_causal_resolver"]
                and not record["subject_path_uses_candidate_credit_field"]
                and not record["subject_path_uses_bespoke_write"]
                and not record["founder_value_gate_is_staged"]
                and record["ordinary_birth_mutation_is_only_nonzero_value_source"]
            ),
        }
        rows.append({
            "seed": int(record["seed"]), "qualified": bool(all(checks.values())), "checks": checks,
            "intact_enrichment": intact_enrichment, "write_cut_enrichment": cut_enrichment,
            "enrichment_gap": enrichment_gap,
            "intact": {
                "supply": supply,
                "final": final,
                "final_positive_alive": int(intact["final_positive_alive"]),
                "final_negative_alive": int(intact["final_negative_alive"]),
                "positive_mean_harvest_learned_bias": float(intact["final_positive_mean_harvest_learned_bias"]),
                "alive": int(intact["final_alive"]), "births": int(intact["total_births"]),
            },
            "write_cut": {"supply": cut_supply, "final": cut_final, "alive": int(cut["final_alive"]), "births": int(cut["total_births"])},
            "fingerprint": record["action_trajectory_fingerprint"],
        })
    unique_fp = len({r["fingerprint"] for r in rows}) == len(rows)
    qualified = sum(int(r["qualified"]) for r in rows)
    passed = bool(qualified >= int(q["required_qualified_sources"]) and unique_fp)
    return {
        "schema": ASSESSMENT_SCHEMA,
        "status": "QUALIFIED-DE-NOVO-STATIC-VALUE-SELECTION" if passed else "NOT-QUALIFIED-DE-NOVO-STATIC-VALUE-SELECTION",
        "qualified_source_count": int(qualified), "source_count": int(len(rows)),
        "action_trajectory_fingerprints_unique": bool(unique_fp), "source_results": rows,
        "target_file_sha256": target.get("target_file_sha256"),
        "study_file_sha256": None,
        "interpretation": (
            "Qualifies only de-novo birth-mutation supply and lifecycle enrichment of a static HARVEST value sign through ordinary Subject-Graph lifetime learning; "
            "it does not qualify context-generalized value, language/cognition value, or autonomous attribution."
        ),
    }


def main() -> None:
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("--report", required=True); p.add_argument("--target", required=True); p.add_argument("--output", required=True); a = p.parse_args()
    report_path = Path(a.report).resolve(); target_path = Path(a.target).resolve()
    report = json.loads(report_path.read_text(encoding="utf-8")); target = json.loads(target_path.read_text(encoding="utf-8"))
    target = dict(target); target["target_file_sha256"] = _sha256_file(target_path)
    result = assess(report, target); result["study_file_sha256"] = _sha256_file(report_path)
    _write_json(Path(a.output).resolve(), result)
    print(json.dumps({"status": result["status"], "qualified_source_count": result["qualified_source_count"]}, indent=2))


if __name__ == "__main__": main()
