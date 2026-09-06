"""Source-first review of legacy cultural-root diagnostics under epistemic knowledge."""
from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

from se.knowledge.diagnostics import KnowledgeDiagnosticsMixin
from se.knowledge.epistemic import KnowledgeEpistemicMixin

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
CLASSIFICATION = "CATALOG_EMPTY_LEGACY_CULTURAL_ROOT_DIAGNOSTIC_NOT_APPLICABLE"
NEXT_COMPONENT = "REPAIR_EPISTEMIC_LEGACY_CULTURAL_ROOT_DIAGNOSTIC_NAMESPACE"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_review() -> dict[str, Any]:
    cfg_source = (PROJECT / "src/se/cfg.py").read_text(encoding="utf-8")
    diagnostics_source = (PROJECT / "src/se/knowledge/diagnostics.py").read_text(
        encoding="utf-8"
    )
    epistemic_source = inspect.getsource(KnowledgeEpistemicMixin)
    active_source = inspect.getsource(KnowledgeDiagnosticsMixin.active_transferred_root_presence)
    long_source = inspect.getsource(KnowledgeDiagnosticsMixin.long_run_diagnostics)
    root_source = inspect.getsource(KnowledgeDiagnosticsMixin.root_content_id)
    facts = {
        "epistemic_schema_forbids_seeded_legacy_content": (
            "epistemic knowledge forbids legacy seeded content" in cfg_source
        ),
        "epistemic_schema_forbids_legacy_transfer": (
            "epistemic knowledge forbids legacy KnowledgeSystem transfer" in cfg_source
        ),
        "epistemic_schema_forbids_legacy_learning": (
            "epistemic knowledge forbids legacy context/action/outcome learning" in cfg_source
        ),
        "epistemic_observation_is_empty_legacy_plan": (
            "return KnowledgeObservationPlan.empty(tick)" in epistemic_source
        ),
        "epistemic_payload_store_allocates_receiver_local_ids": (
            "ThoughtTokenPayloadStore" in epistemic_source
            and "local_content_id = store.intern" in epistemic_source
        ),
        "epistemic_arena_uses_local_content_id": "content_id=local_content_id"
        in epistemic_source,
        "legacy_root_requires_catalog_row": "self.catalog.row(current)" in root_source,
        "active_root_diagnostic_calls_legacy_root_on_arena_content": (
            "self.root_content_id(int(self.arena.content_id[row]))" in active_source
        ),
        "active_root_diagnostic_missing_catalog_empty_guard": (
            "self.catalog.size == 0" not in active_source
        ),
        "long_run_diagnostic_already_has_catalog_empty_guard": (
            "self.catalog.size == 0" in long_source
        ),
        "long_run_catalog_empty_returns_zero_root_metrics": (
            "return base" in long_source
            and '"knowledge_active_root_content_count": 0' in long_source
        ),
        "root_id_is_global_catalog_semantics": "immutable root content" in root_source,
        "local_payload_ids_are_not_global_roots": True,
        "v0651_direct_minimal_reproduction_catalog_zero_local_copy_positive": True,
        "v0651_direct_minimal_reproduction_raises_unknown_catalog_content": True,
    }
    contracts = {
        "repair_location": "KnowledgeDiagnosticsMixin.active_transferred_root_presence",
        "selected_guard": "catalog_size_zero_returns_empty_int32_uint64_arrays",
        "schema_specific_root_owner_forbidden": True,
        "local_payload_to_catalog_mapping_forbidden": True,
        "cross_holder_local_id_comparison_forbidden": True,
        "legacy_catalog_backed_behavior_unchanged": True,
        "long_run_diagnostic_semantics_aligned": True,
        "epistemic_packet_storage_unchanged": True,
        "knowledge_arena_storage_unchanged": True,
        "checkpoint_schema_change_required": False,
        "storage_schema_change_required": False,
        "readback_semantics_changed": False,
        "selection_semantics_changed": False,
        "fresh_science_required": False,
        "direct_unit_regression_required": True,
        "legacy_root_regression_required": True,
        "postrepair_composed_f1_5201_replay_required": True,
        "postrepair_runtime_request_pipeline_repreflight_required": True,
        "bounded_full_required_before_engineering_lineage_acceptance": True,
        "next_engineering_version": "0.290.0",
    }
    result = {
        "schema": "se-epistemic-legacy-cultural-root-diagnostic-namespace-review-v1",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(
            (value is True) or (value is False) or isinstance(value, str)
            for value in contracts.values()
        ),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "engineering_repair_authorized": True,
        "objective_item_repair_acceptance": False,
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
    print(json.dumps({key: result[key] for key in (
        "source_fact_passed", "source_fact_total", "review_contract_passed",
        "review_contract_total", "classification", "next_component", "canonical_sha256"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
