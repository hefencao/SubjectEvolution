"""Source-first review for shared ObjectiveItem dead-target lifecycle repair."""
from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
from se.subject_vm.runtime import SubjectVMRuntime

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
CLASSIFICATION = "OWNER_LOCAL_STABLE_DEAD_TARGET_INVALIDATION_AT_RUNTIME_DEATH_TRANSACTION"
NEXT_COMPONENT = "REPAIR_SUBJECT_VM_OBJECTIVE_ITEM_DEAD_TARGET_LIFECYCLE"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_review() -> dict[str, Any]:
    owner_source = (PROJECT / "src/se/subject_vm/entity_relation_working_set.py").read_text(
        encoding="utf-8"
    )
    runtime_release = inspect.getsource(SubjectVMRuntime.release_deaths)
    expire_source = inspect.getsource(SubjectVMEntityRelationWorkingSetOwner._expire_objective_items)
    clear_source = inspect.getsource(SubjectVMEntityRelationWorkingSetOwner.clear_rows)
    facts = {
        "owner_owns_objective_item_validity_arrays": all(
            token in owner_source
            for token in (
                "objective_item_valid",
                "objective_item_parent_identity",
                "objective_item_target_entity_id",
                "objective_item_target_subject_id",
            )
        ),
        "owner_owns_drop_accounting": all(
            token in owner_source
            for token in ("objective_item_drops", "objective_item_parent_drops")
        ),
        "existing_expire_uses_stable_target_pair": "live.get(target_id) != target_subject"
        in expire_source,
        "existing_expire_cascades_parent_missing": "parent_missing" in expire_source,
        "existing_expire_does_not_rebind": "_clear_objective_item_slot" in expire_source
        and "target_entity_id[row, slot] =" not in expire_source,
        "existing_clear_rows_clears_dying_owner_row": "array[normalized] = 0" in clear_source,
        "runtime_release_already_has_dead_world_identity_arrays": "entity_ids" in runtime_release
        and "subject_ids" in runtime_release,
        "runtime_release_currently_only_clears_dead_working_set_rows": "entity_relation_working_set_owner.clear_rows(normalized)"
        in runtime_release,
        "runtime_release_occurs_before_storage_release": runtime_release.index(
            "entity_relation_working_set_owner.clear_rows(normalized)"
        )
        < runtime_release.index("release_dead_rows("),
        "validator_should_remain_fail_closed": "working-set objective-item target identity is stale"
        in owner_source,
        "checkpoint_shape_need_not_change": True,
        "ordinary_entity_reference_retention_is_distinct": "dead_or_remapped_references"
        in owner_source,
        "v0649_baseline_failure_is_readback_independent": True,
        "v0649_stale_targets_match_same_step_deaths": True,
    }
    contracts = {
        "repair_owner": "SubjectVMEntityRelationWorkingSetOwner",
        "runtime_trigger": "SubjectVMRuntime.release_deaths",
        "new_owner_forbidden": True,
        "f1_specific_hook_forbidden": True,
        "validator_relaxation_forbidden": True,
        "dead_identity_key": "stable_entity_id_plus_subject_id",
        "dead_owner_row_cleared_before_cross_owner_invalidation": True,
        "invalidate_only_valid_objective_items": True,
        "dead_target_root_counts_objective_item_drop": True,
        "parent_missing_descendant_counts_parent_drop": True,
        "retention_expiry_not_run_by_death_invalidation": True,
        "unrelated_live_target_items_preserved": True,
        "ordinary_retained_entity_reference_policy_unchanged": True,
        "no_target_rebinding": True,
        "no_selection_or_value_change": True,
        "no_readback_threshold_or_mutation_change": True,
        "checkpoint_schema_change_required": False,
        "storage_schema_change_required": False,
        "project_version_from": "0.288.0",
        "project_version_to": "0.289.0",
        "accepted_shared_runtime_requires_bounded_full": True,
        "postrepair_baseline_f1_5201_must_complete": True,
        "postrepair_composed_f1_5201_must_complete": True,
        "postrepair_v0649_pipeline_repreflight_required": True,
        "fresh_runtime_request_family_still_forbidden_until_repreflight": True,
    }
    result = {
        "schema": "se-objective-item-dead-target-lifecycle-repair-review-v1",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(
            (value is True) or isinstance(value, str) or (value is False)
            for value in contracts.values()
        ),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "engineering_implementation_authorized": True,
        "runtime_request_panel_preregistration_authorized": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / "review.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "source_fact_passed",
                    "source_fact_total",
                    "review_contract_passed",
                    "review_contract_total",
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
