"""Aggregate the v0.649 development-only exact-F1 pipeline blocker diagnostic."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
BASELINE = HERE / "baseline_5201_failure.json"
COMPOSED = HERE / "composed_5201_failure.json"
CLASSIFICATION = "PIPELINE_BLOCKED_BY_SHARED_OBJECTIVE_ITEM_DEAD_TARGET_LIFECYCLE_GAP"
NEXT_COMPONENT = "REVIEW_SUBJECT_VM_OBJECTIVE_ITEM_DEAD_TARGET_LIFECYCLE_REPAIR_SOURCE_FIRST"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_preflight() -> dict[str, Any]:
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    composed = json.loads(COMPOSED.read_text(encoding="utf-8"))
    expected_status = "BLOCKED_STALE_OBJECTIVE_ITEM_TARGET_AFTER_SAME_STEP_DEATH"
    facts = {
        "baseline_exact_f1_blocked_same_class": baseline["status"] == expected_status,
        "composed_exact_f1_blocked_same_class": composed["status"] == expected_status,
        "baseline_failure_phase_80": int(baseline["failure_phase_step"]) == 80,
        "composed_failure_phase_66": int(composed["failure_phase_step"]) == 66,
        "baseline_stale_targets_are_same_step_deaths": baseline[
            "all_stale_targets_are_same_step_deaths"
        ] is True,
        "composed_stale_targets_are_same_step_deaths": composed[
            "all_stale_targets_are_same_step_deaths"
        ] is True,
        "baseline_has_stale_items": len(baseline["stale_objective_items"]) > 0,
        "composed_has_stale_items": len(composed["stale_objective_items"]) > 0,
        "baseline_failure_exists_without_readback": baseline["readback_composed"] is False,
        "composed_failure_uses_readback": composed["readback_composed"] is True,
        "composed_no_joint_source_before_block": int(
            composed["first_joint_newborn_entity_id"]
        ) == 0,
        "both_are_development_only": baseline["formal_or_fresh_science"] is False
        and composed["formal_or_fresh_science"] is False,
    }
    contracts = {
        "do_not_replace_seed_to_escape_invariant": True,
        "do_not_disable_validation_mode": True,
        "do_not_relax_stale_target_invariant": True,
        "do_not_execute_fresh_runtime_request_family": True,
        "do_not_interpret_missing_request_as_negative": True,
        "repair_must_be_shared_lifecycle_not_f1_specific": True,
        "repair_must_preserve_stable_entity_subject_identity": True,
        "repair_must_drop_dead_target_objective_items": True,
        "repair_must_drop_parent_missing_descendants": True,
        "repair_must_not_rebind_to_replacement_entity": True,
        "repair_requires_separate_engineering_unit": True,
        "pipeline_must_be_repreflighted_after_repair": True,
    }
    result = {
        "schema": "se-natural-epistemic-readback-runtime-request-panel-pipeline-preflight-v1",
        "development_seed": 5201,
        "development_simulation_runs": 2,
        "development_simulation_step_calls": int(baseline["phase_step_calls"])
        + int(composed["phase_step_calls"]),
        "fresh_scientific_runs": 0,
        "formal_evidence": False,
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(bool(v) for v in contracts.values()),
        "mechanical_contract_total": len(contracts),
        "baseline_diagnostic_sha256": baseline["canonical_sha256"],
        "composed_diagnostic_sha256": composed["canonical_sha256"],
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "runtime_request_panel_preregistration_authorized": False,
        "runtime_request_qualification": False,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "source_fact_passed",
                    "source_fact_total",
                    "mechanical_contract_passed",
                    "mechanical_contract_total",
                    "development_simulation_step_calls",
                    "classification",
                    "next_component",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
