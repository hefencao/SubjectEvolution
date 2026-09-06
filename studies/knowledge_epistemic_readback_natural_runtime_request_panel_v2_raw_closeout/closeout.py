from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2.contract import (
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_PATH,
    canonical_sha256,
    file_sha256,
)

HERE = Path(__file__).resolve().parent
EXPECTED_TARGET_SHA = "84de079db9fe68064f76591f40e176428bc8b16bf1488fd044a41689fc4e618c"
EXPECTED_EXECUTION_CANONICAL_SHA = "32a24e6350eca96bdf14323ef0090d3daa25819b5e9cab30d963fa8a58736232"
EXPECTED_EXECUTION_FILE_SHA = "500ca7f5dcfd6a6a5d7f9d384b47c03d78e6f9fcaa0c9b0a3bffb13394501590"
EXPECTED_TREE_DIGEST = "567faaab568a5173ed3a15c8ad722732db358ac3abc7ee74b12d2bac7af88247"
CLASSIFICATION = "FRESH_652XXX_RAW_COMPLETE_SINGLE_USE_CONSUMED_ASSESSMENT_SEPARATE"
NEXT_COMPONENT = "ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_REPLACEMENT_PANEL"


def tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        rel = str(path.relative_to(root))
        digest.update(rel.encode())
        digest.update(b"\0")
        if path.is_file():
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _any_record(raw: dict[str, Any], key: str) -> bool:
    return any(bool(record[key]) for record in raw["focus_records"])


def build_closeout() -> dict[str, Any]:
    target = json.loads(TARGET_PATH.read_text(encoding="utf-8"))
    execution_path = RESULT_ROOT / "execution.json"
    execution = json.loads(execution_path.read_text(encoding="utf-8"))
    sources: list[dict[str, Any]] = []
    issues: list[str] = []
    expected_pairs = {(panel, int(seed)) for panel, seeds in PANEL_SEEDS.items() for seed in seeds}
    seen_pairs: set[tuple[str, int]] = set()

    for panel, seeds in PANEL_SEEDS.items():
        for seed in seeds:
            source_dir = RESULT_ROOT / f"source_{panel}_{seed}"
            raw_path = source_dir / "raw.json"
            manifest_path = source_dir / "manifest.json"
            raw = json.loads(raw_path.read_text(encoding="utf-8"))
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            seen_pairs.add((panel, int(seed)))
            unsigned = {key: value for key, value in raw.items() if key != "canonical_sha256"}
            if canonical_sha256(unsigned) != raw["canonical_sha256"]:
                issues.append(f"canonical:{panel}:{seed}")
            if file_sha256(raw_path) != manifest["raw_sha256"]:
                issues.append(f"raw_sha:{panel}:{seed}")
            if raw["canonical_sha256"] != manifest["raw_canonical_sha256"]:
                issues.append(f"manifest_canonical:{panel}:{seed}")
            if raw["panel"] != panel or int(raw["seed"]) != int(seed):
                issues.append(f"identity:{panel}:{seed}")
            if raw["source_available"]:
                if len(raw["focus_records"]) != 2:
                    issues.append(f"focus_count:{panel}:{seed}")
                if int(raw["phase_step_calls"]) != int(raw["source_birth_phase_step"]) + 1:
                    issues.append(f"followup:{panel}:{seed}")
                if raw["full_horizon_complete"]:
                    issues.append(f"found_full_horizon:{panel}:{seed}")
            else:
                if int(raw["phase_step_calls"]) != 192 or not raw["full_horizon_complete"] or raw["focus_records"]:
                    issues.append(f"absent_horizon:{panel}:{seed}")
            if int(raw["project_wrapper_calls"]) != int(raw["transition_wrapper_calls"]):
                issues.append(f"observer_calls:{panel}:{seed}")
            if any((raw["source_selection_uses_future_request"], raw["source_selection_uses_future_hit"], raw["source_selection_uses_fitness_or_action_success"])):
                issues.append(f"source_selection:{panel}:{seed}")
            sources.append(raw)

    execution_unsigned = {key: value for key, value in execution.items() if key != "canonical_sha256"}
    panel_raw: dict[str, Any] = {}
    for panel in PANEL_SEEDS:
        values = [source for source in sources if source["panel"] == panel]
        available = [source for source in values if source["source_available"]]
        panel_raw[panel] = {
            "source_count": len(values),
            "source_available_count_raw": len(available),
            "runtime_request_primary_count_raw": sum(bool(source["runtime_request_primary"]) for source in values),
            "threshold_requested_any_count_raw": sum(_any_record(source, "threshold_requested") for source in values),
            "quantized_query_nonzero_any_count_raw": sum(_any_record(source, "quantized_query_nonzero") for source in values),
            "projection_paid_any_count_raw": sum(_any_record(source, "projection_paid") for source in values),
            "older_content_opportunity_any_count_raw": sum(any(int(record["eligible_copy_count"]) > 0 for record in source["focus_records"]) for source in values),
            "selection_any_count_raw": sum(_any_record(source, "selected") for source in values),
            "exposure_any_count_raw": sum(_any_record(source, "exposed") for source in values),
            "available_source_birth_phase_steps_raw": [int(source["source_birth_phase_step"]) for source in available],
        }

    facts = {
        "target_identity_exact": target["canonical_sha256"] == EXPECTED_TARGET_SHA,
        "execution_canonical_exact": execution["canonical_sha256"] == EXPECTED_EXECUTION_CANONICAL_SHA and canonical_sha256(execution_unsigned) == execution["canonical_sha256"],
        "execution_file_sha_exact": file_sha256(execution_path) == EXPECTED_EXECUTION_FILE_SHA,
        "result_tree_digest_exact": tree_digest(RESULT_ROOT) == EXPECTED_TREE_DIGEST,
        "all_64_frozen_sources_present": seen_pairs == expected_pairs and len(sources) == 64,
        "execution_source_count_64": execution["source_count"] == execution["final_count"] == 64,
        "execution_partial_count_zero": execution["partial_count"] == 0,
        "no_failures_file": not (RESULT_ROOT / "failures.json").exists(),
        "all_source_hashes_and_canonical_ids_valid": not issues,
        "all_source_selections_prospective": all(not source["source_selection_uses_future_request"] and not source["source_selection_uses_future_hit"] and not source["source_selection_uses_fitness_or_action_success"] for source in sources),
        "all_source_found_followups_exact": all((not source["source_available"]) or (len(source["focus_records"]) == 2 and source["phase_step_calls"] == source["source_birth_phase_step"] + 1) for source in sources),
        "all_source_absent_horizons_exact": all(source["source_available"] or (source["phase_step_calls"] == 192 and source["full_horizon_complete"]) for source in sources),
        "observer_call_accounting_exact": all(source["project_wrapper_calls"] == source["transition_wrapper_calls"] for source in sources),
        "single_cli_invocation_recorded": execution["single_cli_invocation"] is True,
        "scientific_assessment_not_performed": execution["scientific_assessment_performed"] is False,
        "automatic_rerun_resume_overwrite_false": execution["automatic_resume_rerun_overwrite"] is False,
    }
    contracts = {
        "raw_counts_are_not_assessment": True,
        "do_not_interpret_8_of_32_floors_in_raw_unit": True,
        "fresh_652xxx_is_permanently_consumed": True,
        "raw_rerun_resume_overwrite_forbidden": True,
        "assessment_must_use_frozen_v0661_floors": True,
        "assessment_must_keep_source_and_request_gates_separate": True,
        "zero_request_raw_does_not_authorize_threshold_tuning": True,
        "older_content_hit_utility_selection_v7_remain_unqualified": True,
    }
    result = {
        "schema": "se-natural-epistemic-readback-runtime-request-panel-v2-raw-closeout-v1",
        "target_sha256": target["canonical_sha256"],
        "execution_canonical_sha256": execution["canonical_sha256"],
        "execution_file_sha256": file_sha256(execution_path),
        "result_tree_digest": tree_digest(RESULT_ROOT),
        "runner_invocation_count": 1,
        "requested_worker_count": int(execution["max_workers"]),
        "source_count": len(sources),
        "total_phase_step_calls": sum(int(source["phase_step_calls"]) for source in sources),
        "total_project_wrapper_calls": sum(int(source["project_wrapper_calls"]) for source in sources),
        "total_transition_wrapper_calls": sum(int(source["transition_wrapper_calls"]) for source in sources),
        "panel_raw": panel_raw,
        "aggregate_source_available_count_raw": sum(bool(source["source_available"]) for source in sources),
        "aggregate_runtime_request_primary_count_raw": sum(bool(source["runtime_request_primary"]) for source in sources),
        "source_facts": facts,
        "source_fact_passed": sum(bool(value) for value in facts.values()),
        "source_fact_total": len(facts),
        "closeout_contracts": contracts,
        "closeout_contract_passed": sum(bool(value) for value in contracts.values()),
        "closeout_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "fresh_identity_consumed": True,
        "scientific_assessment_performed": False,
        "runtime_request_qualification": False,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    result = build_closeout()
    (HERE / "closeout.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "source_fact_passed", "source_fact_total", "closeout_contract_passed", "closeout_contract_total",
        "aggregate_source_available_count_raw", "aggregate_runtime_request_primary_count_raw", "classification", "next_component", "canonical_sha256"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
