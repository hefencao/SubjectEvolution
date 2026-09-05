from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

from se.subject_vm import recall_request
from se.subject_vm import runtime as runtime_mod
from se.subject_vm.profiles import unified_subject_vm_capability_config

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = "se-cognition-post-packet-fact-only-migration-implementation-admission-v1"
CLASSIFICATION = (
    "POST_PACKET_86D_FACT_ITEM_SOURCE_FIVE_ARGUMENT_SHARED_REIMPLEMENTATION_"
    "ADMITTED_FRESH_FROM_MAIN_ENGINEERING_0_286_RUNTIME_V29_FULL_REQUIRED"
)
NEXT = "IMPLEMENT_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_FRESH_FROM_MAIN"

SOURCE_PATHS = (
    "src/se/subject_vm/profiles.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/runtime.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/config_identity.py",
    "docs/迭代/v0.620_post_packet_fact_only_item_source_migration_composition机械预检.md",
    "studies/cognition_post_packet_fact_only_migration_composition_preflight_v1/preflight.json",
    "docs/迭代/v0.618_thought_token_packet_epistemic_substrate工程实现.md",
)


def _text(path: str) -> str:
    return (PROJECT / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((PROJECT / path).read_bytes()).hexdigest()


def _canonical(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_review() -> dict[str, object]:
    preflight = json.loads(
        (PROJECT / "studies/cognition_post_packet_fact_only_migration_composition_preflight_v1/preflight.json").read_text(encoding="utf-8")
    )
    cfg = unified_subject_vm_capability_config()
    rr = _text("src/se/subject_vm/recall_request.py")
    ws = _text("src/se/subject_vm/entity_relation_working_set.py")
    te = _text("src/se/subject_vm/thought_event.py")
    rt = _text("src/se/subject_vm/runtime.py")
    prof = _text("src/se/subject_vm/profiles.py")

    facts = {
        "v620_mechanical_composition_passed": preflight["decision"]["preflight_passed"] is True,
        "v620_111d_composition_exact": preflight["input_composition"]["fact_plus_epistemic_width"] == 111,
        "current_production_profile_is_still_462_before_implementation": preflight["input_composition"]["current_legacy_width"] == 462,
        "existing_86d_schema_needs_no_new_config_schema": preflight["input_composition"]["fact_only_width"] == 86,
        "working_set_already_owns_item_source_event_id": "objective_item_source_event_ids" in ws,
        "working_set_already_owns_item_source_event_tick": "objective_item_source_event_ticks" in ws,
        "operation_currently_does_not_carry_item_source_event": "objective_item_source_event_ids: np.ndarray | None" not in rr,
        "recall_request_currently_has_no_exact_event_address": "address_event_ids" not in inspect.getsource(recall_request.SubjectVMThoughtEventRecallRequest),
        "thought_event_owner_has_exact_event_slot_lookup": "def event_slot(" in te,
        "current_selector_still_uses_similarity_after_structural_filters": "rank_token_similarity_candidates(" in te,
        "carried_recall_request_is_checkpointed": "carried_recall_request.snapshot_state()" in rt and 'payload["carried_recall_request"]' in rt,
        "current_runtime_schema_is_v28": runtime_mod.RUNTIME_SCHEMA == "se-subject-vm-runtime-v28",
        "production_candidate_argument_ports_still_three": tuple(cfg.activation.candidate_argument_token_ports) == (16, 17, 18),
        "production_profile_currently_uses_derived_462_schema": "SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA" in prof,
        "packet_concat_owner_is_outside_fact_builder": "build_epistemic_input_ports(" in _text("src/se/runtime/subject_vm_activation.py"),
        "epistemic_descriptor_remains_out_of_scope": preflight["decision"]["epistemic_addressability_remains_open"] is True,
    }
    if not all(facts.values()):
        failed = [key for key, value in facts.items() if not value]
        raise RuntimeError(f"implementation admission source facts failed: {failed}")

    result: dict[str, object] = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "source_facts": facts,
        "source_fact_passed": len(facts),
        "source_fact_total": len(facts),
        "admission_contract": {
            "shared_implementation_admitted": True,
            "engineering_version_from": "0.285.0",
            "engineering_version_to": "0.286.0",
            "runtime_schema_from": "se-subject-vm-runtime-v28",
            "runtime_schema_to": "se-subject-vm-runtime-v29",
            "runtime_schema_bump_reason": "new exact event id/tick address fields can persist inside carried_recall_request snapshots",
            "legacy_runtime_v28_restore_required": True,
            "legacy_missing_event_address_restores_zero_tick_minus_one": True,
            "production_input_schema": "objective-entity-relation-objective-item-feedback-input-ports-v1",
            "production_fact_width": 86,
            "production_argument_ports": [16, 17, 18, 22, 23],
            "active_packet_combined_width": 111,
            "legacy_462_schema_retained_as_explicit_compatibility_surface": True,
            "bounded_full_required": True,
            "fresh_science_required": False,
        },
        "implementation_scope": {
            "profiles": "switch only production unified input schema to existing 86D fact-only schema and candidate argument ports to five coordinates",
            "working_set_binding": "carry already-owned ObjectiveItem source ThoughtEvent id/tick into the graph-selected cognition operation; no new memory owner",
            "operation_contract": "add objective_item_source_event_ids/ticks structural sidecars with shape/pair validation and fail-closed semantics",
            "recall_request_contract": "add optional address_event_ids/address_event_ticks; exact pair is structural identity, never neural float or similarity input",
            "shared_recall_contract": "when exact event address is present, require retained exact id+tick, strict-prior age, exclusions, owner row and any supplied entity/relation structural intersection; select exact event without cosine ranking or fallback",
            "checkpoint_contract": "persist exact event address only when present; v29 writes it, v28/missing nested fields restore as zero ids and tick=-1",
            "packet_contract": "leave packet transport/storage/25D suffix code unchanged; 86D fact builder plus existing suffix composes to 111D",
            "compatibility_contract": "retain old 462 schema/parser/control, default-off packet identity stripping, and historical explicit configs",
        },
        "explicit_exclusions": [
            "no epistemic input descriptor/addressability repair in this epoch",
            "no stored packet reservoir readback",
            "no new memory, semantic embedding, binder, selector, reward or value owner",
            "no runtime-selected important ObjectiveItem; graph exact-one item reference remains the authority",
            "no event id/tick neural coordinates and no event-id similarity weighting",
            "no packet evidence relabeling as Objective-Fact truth",
            "no fresh Knowledge-ON panel, Selection or V7",
            "no reuse/merge of old dirty v0.607 implementation bytes",
        ],
        "required_focused_acceptance": [
            "86D profile and 111D active packet composition",
            "item-selected exact source event success and same-tick/missing/ambiguous/wrong-owner/expired fail-close",
            "exact event address bypasses similarity and never falls back to another event",
            "entity/relation structural intersection remains fail-closed when combined with exact event address",
            "carried recall clone/checkpoint v29 round-trip plus v28/missing-field compatibility",
            "five SHARE coordinates 0..4 and coords3/4 ordinary world round-trip",
            "legacy462 explicit config/load compatibility",
            "default-off packet/config identity compatibility",
            "active 86D+epistemic CPU/GPU input-width/parity regression",
        ],
        "decision": {
            "admitted": True,
            "next": NEXT,
            "implementation_must_start_from_current_main": True,
            "dirty_wip_resume_authorized": False,
            "bounded_full_required": True,
            "fresh_science_authorized": False,
            "selection_V7_authorized": False,
        },
        "source_identity": [
            {"path": path, "sha256": _sha(path)} for path in SOURCE_PATHS
        ],
    }
    result["canonical_sha256"] = _canonical(result)
    return result


def main() -> None:
    result = build_review()
    (STUDY / "review.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"classification": result["classification"], "canonical_sha256": result["canonical_sha256"]}))


if __name__ == "__main__":
    main()
