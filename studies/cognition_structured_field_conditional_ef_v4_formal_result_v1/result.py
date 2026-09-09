from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract

HERE = Path(__file__).resolve().parent
OUT = HERE / "result.json"
ROOT = contract.RESULT_ROOT
PANEL = ROOT / "raw_panel.json"
ASSESSMENT = ROOT / "assessment.json"
EXPECTED_PANEL_CANONICAL = "ea69235c84ffdadc974aa6bb2c7bc6780ae708f4e9725a1b073effe86a686f44"
EXPECTED_ASSESSMENT_CANONICAL = "7747018756ae9375b26fcab4e2650c76c66d0ce3150dff4c07af2892dce8ce91"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build() -> dict[str, Any]:
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    assessment = json.loads(ASSESSMENT.read_text(encoding="utf-8"))
    panel_unsigned = {k: v for k, v in panel.items() if k != "canonical_sha256"}
    assessment_unsigned = {k: v for k, v in assessment.items() if k != "canonical_sha256"}
    if canonical_sha256(panel_unsigned) != panel["canonical_sha256"] != EXPECTED_PANEL_CANONICAL:
        raise RuntimeError("raw panel canonical drift")
    if panel["canonical_sha256"] != EXPECTED_PANEL_CANONICAL:
        raise RuntimeError("raw panel identity drift")
    if canonical_sha256(assessment_unsigned) != assessment["canonical_sha256"]:
        raise RuntimeError("assessment canonical drift")
    if assessment["canonical_sha256"] != EXPECTED_ASSESSMENT_CANONICAL:
        raise RuntimeError("assessment identity drift")
    if (ROOT / "EXECUTION_INVALID.json").exists():
        raise RuntimeError("v4 formal root unexpectedly contains invalid marker")
    units = assessment["units"]
    attempt_by_task = {
        task: [int(u["training_attempt_count"]) for u in units if u["task"] == task]
        for task in ("E", "F")
    }
    identifying_by_task = {
        task: sum(bool(u["identifying_experience"]) for u in units if u["task"] == task)
        for task in ("E", "F")
    }
    write_by_task = {
        task: sum(bool(u["learning_write"]) for u in units if u["task"] == task)
        for task in ("E", "F")
    }
    facts = {
        "single_use_root_consumed": ROOT.exists(),
        "no_execution_invalid_marker": not (ROOT / "EXECUTION_INVALID.json").exists(),
        "raw_panel_complete16": panel["unit_count"] == 16 and len(panel["finals"]) == 16,
        "raw_panel_E8_F8": panel["E_unit_count"] == panel["F_unit_count"] == 8,
        "logical_steps2168": panel["logical_task_step_calls"] == 2168,
        "runner_performed_no_assessment": not panel["scientific_assessment_performed"],
        "assessment_complete16": len(units) == 16,
        "all_D0R_zero": all(assessment["primary_full_denominator_histograms"][task][contract.OUTCOMES[0]] == 0 for task in ("E", "F")),
        "all_D0P_zero": all(assessment["primary_full_denominator_histograms"][task][contract.OUTCOMES[1]] == 0 for task in ("E", "F")),
        "all_D2_zero": all(assessment["primary_full_denominator_histograms"][task][contract.OUTCOMES[-1]] == 0 for task in ("E", "F")),
        "E_identifying2": identifying_by_task["E"] == 2,
        "F_identifying1": identifying_by_task["F"] == 1,
        "E_write5": write_by_task["E"] == 5,
        "F_write4": write_by_task["F"] == 4,
        "E_attempt_vector_exact": attempt_by_task["E"] == [0, 0, 4, 0, 6, 3, 0, 1],
        "F_attempt_vector_exact": attempt_by_task["F"] == [0, 0, 4, 0, 0, 0, 0, 0],
        "source_replacement_false": not assessment["source_replacement_or_extra_readout"],
        "numeric_support_floor_none": assessment["numeric_source_inclusion_support_floor"] is None,
    }
    hist = assessment["primary_full_denominator_histograms"]
    out = {
        "schema": "se-cognition-structured-field-conditional-ef-v4-formal-result-v1",
        "status": "FORMAL_V4_COMPLETE_D0A_DOMINANT_SOURCE_FIRST_IDENTIFYING_EXPERIENCE_REVIEW_NEXT",
        "formal": True,
        "single_use_result_root": str(ROOT),
        "target_canonical_sha256": panel["target_canonical_sha256"],
        "raw_panel_canonical_sha256": panel["canonical_sha256"],
        "assessment_canonical_sha256": assessment["canonical_sha256"],
        "primary_full_denominator_histograms": hist,
        "descriptive_decomposition": assessment["descriptive_decomposition"],
        "attempt_count_by_task_source_ordinal": attempt_by_task,
        "identifying_count": identifying_by_task,
        "learning_write_count": write_by_task,
        "facts": facts,
        "fact_passed": sum(map(bool, facts.values())),
        "fact_total": len(facts),
        "formal_family_consumed": True,
        "rerun_resume_seed_source_horizon_change_forbidden": True,
        "D2": {"E": 0, "F": 0},
        "claim_boundary": (
            "Formal source-conditioned D result only. v4 establishes a complete/evaluable E/F panel and the frozen D histogram. "
            "It does not establish natural source prevalence, transfer, G, fitness or Selection. Post-hoc source/representation attribution is separate."
        ),
        "next": "REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_TASK_IDENTIFYING_EXPERIENCE_SUPPLY_AFTER_V4_FORMAL_SOURCE_FIRST",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value["fact_passed"] != value["fact_total"]:
        raise RuntimeError([k for k, ok in value["facts"].items() if not ok])
    if not value["formal_family_consumed"] or not value["rerun_resume_seed_source_horizon_change_forbidden"]:
        raise RuntimeError("formal family consumption contract drift")


def main() -> None:
    value = build(); validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['fact_passed']}/{value['fact_total']}",
        "histograms": value["primary_full_denominator_histograms"],
        "attempts": value["attempt_count_by_task_source_ordinal"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
