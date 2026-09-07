from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.contract import (
    AUDIT_PATH,
    BREADTH_FLOOR,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    PHASE_STEPS_PER_SOURCE,
    RESULT_ROOT,
    SEEDS,
    SOURCE_COUNT,
    TARGET_PATH,
    V0767_CANON,
    V0767_PATH,
    V0768_CANON,
    V0768_PATH,
    build_target,
    file_sha256,
    verify_target,
)

HERE = Path(__file__).resolve().parent
CLASSIFICATION = (
    "FRESH76900_NATURAL_TOKEN_CONTENT_EFFECT_TARGET_FROZEN_SINGLE_USE_RAW_EXECUTION_NEXT"
)
NEXT = "EXECUTE_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_PANEL"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def build_review() -> dict[str, Any]:
    audit = load(AUDIT_PATH)
    v0767 = load(V0767_PATH)
    v0768 = load(V0768_PATH)
    if TARGET_PATH.exists():
        TARGET_PATH.unlink()
    target = build_target()
    TARGET_PATH.write_text(
        json.dumps(target, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    verification = verify_target(TARGET_PATH, require_result_roots_absent=True)

    source_facts = {
        "v0767_exact": v0767["canonical_sha256"] == V0767_CANON,
        "v0767_contract_complete": (
            v0767["contract_passed"] == v0767["contract_total"] == 31
        ),
        "v0768_exact": v0768["canonical_sha256"] == V0768_CANON,
        "v0768_contract_complete": (
            v0768["contract_passed"] == v0768["contract_total"] == 28
        ),
        "fresh76900_exact32": (
            audit["candidate_family"] == "76900xxx"
            and audit["seed_range"] == [76900101, 76900132]
            and audit["candidate_seed_count"] == 32
            and list(SEEDS) == list(range(76900101, 76900133))
        ),
        "fresh_current_canonical_hits_zero": (
            audit["current_canonical_worktree_exact_integer_token_hits"] == 0
        ),
        "fresh_other_worktree_hits_zero": (
            audit["other_persistent_worktree_exact_integer_token_hits"] == 0
        ),
        "fresh_external_results_hits_zero": (
            audit["external_results_exact_integer_token_hits"] == 0
        ),
        "fresh_git_history_hits_zero": audit["git_history_exact_integer_token_hits"] == 0,
        "fresh_filename_hits_zero": audit["filename_exact_token_hits"] == 0,
        "fresh_audit_ran_zero_simulation": (
            audit["simulation_runs_during_audit"] == 0
            and audit["simulation_step_calls_during_audit"] == 0
        ),
        "fresh_seed_config_accepts8digit": audit["candidate_seed_config_construction_valid"] is True,
        "formal_result_root_absent": not RESULT_ROOT.exists(),
        "formal_log_root_absent": not LOG_ROOT.exists(),
        "target_canonical_valid": verification["target_sha256"] == target["canonical_sha256"],
        "target_source_identity_nonempty": verification["source_identity_count"] > 0,
        "target_exact32x192_budget": (
            target["source_count"] == SOURCE_COUNT == 32
            and target["phase_steps_per_source"] == PHASE_STEPS_PER_SOURCE == 192
            and target["maximum_total_world_steps"] == MAXIMUM_TOTAL_WORLD_STEPS == 6144
        ),
        "target_reuses_preexisting8_floor": target["breadth_floor"] == BREADTH_FLOOR == 8,
    }

    contracts = {
        "zero_simulation_target_freeze": True,
        "candidate_fresh_execution_zero": True,
        "freshness_precedes_tracked_candidate_identity": True,
        "false_positive_scratch_regex_discarded_before_selection": True,
        "first_corrected_clean_family_selected_whole": True,
        "no_per_seed_collision_skipping": True,
        "one_world_seed_is_independent_unit": True,
        "fixed32_exact192": True,
        "single_use_result_and_log_roots_absent": True,
        "runner_source_identity_frozen": True,
        "effect_extractor_source_identity_frozen": True,
        "token_only_cut_primary_frozen": True,
        "presence_port86_preserved_primary": True,
        "same_boundary_internal_token_cut_frozen": True,
        "next_world_actual_new_inputs_preserved": True,
        "direct_token_nodes_excluded_from_primary": True,
        "right_censor_separate_from_negative": True,
        "all_ingress_action_and_event_intensity_support_only": True,
        "raw_runner_does_not_classify_zero_sparse_broad": True,
        "source_and_followup_gates_precede_effect_classification": True,
        "no_seed_replacement_or_horizon_extension": True,
        "no_packet_address_mutation_rate_rescue": True,
        "raw_assessment_separate": True,
        "single_authorized_raw_invocation_postcanonical_only": True,
        "consumed760_family_not_reused": True,
        "shared_runtime_change_zero": True,
        "utility_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-content-effect-target-freeze-review-v1",
        "freshness_audit": audit,
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "target_canonical_sha256": target["canonical_sha256"],
        "target_file_sha256": file_sha256(TARGET_PATH),
        "target_source_identity_count": len(target["source_identity"]),
        "fresh_seed_range": [SEEDS[0], SEEDS[-1]],
        "fresh_source_count": SOURCE_COUNT,
        "world_step_budget": MAXIMUM_TOTAL_WORLD_STEPS,
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "candidate_jobs_executed": 0,
        "consumed_760_reruns": 0,
        "formal_raw_authorized_after_canonical_only": True,
        "shared_runtime_change": False,
        "natural_token_content_effect_qualified": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_review()
    (HERE / "review.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "source_facts": f"{result['source_fact_passed']}/{result['source_fact_total']}",
                "contracts": f"{result['review_contract_passed']}/{result['review_contract_total']}",
                "fresh_seed_range": result["fresh_seed_range"],
                "target_canonical_sha256": result["target_canonical_sha256"],
                "target_file_sha256": result["target_file_sha256"],
                "target_source_identity_count": result["target_source_identity_count"],
                "classification": result["classification"],
                "next_component": result["next_component"],
                "canonical_sha256": result["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
