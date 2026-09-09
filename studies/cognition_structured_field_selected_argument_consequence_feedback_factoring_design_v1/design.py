"""Zero-Simulation design for selected-argument consequence feedback factoring.

The design keeps physical Action semantics in the world/action owner, preserves
existing feedback-port identities, and adds no learner, critic, reward owner,
or event-keyed delayed Action consumer.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4.contract import subject_vm_task_config
from se.subject_vm.config import subject_vm_feedback_event_width

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "se-cognition-selected-argument-consequence-feedback-factoring-design-v1"
PARENT_SHA = "656edec220aff8ac195bac3c11386cd8622106c577741856b769259426969226"
REFERENCE_ENTITY_CAPACITY = 131_072

SOURCES = (
    "src/se/intents.py",
    "src/se/execution.py",
    "src/se/runtime/share_settlement.py",
    "src/se/runtime/subject_vm_trace.py",
    "src/se/subject_vm/trace.py",
    "src/se/subject_vm/feedback_ingress.py",
    "src/se/subject_vm/storage.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/structured_operation_field_readout.py",
    "src/se/subject_vm/canonical_decision_ancestry.py",
    "src/se/subject_vm/settlement_credit_binding.py",
    "docs/迭代/v0.301_delayed_evidence_consumer必要性source-first审查.md",
    "docs/迭代/v0.970_structured_operation_field_readout工程实现.md",
    "docs/迭代/v0.987_structured_field_complete_operation_source_development_H128_source-first收口.md",
    "docs/迭代/v0.988_selected_argument_consequence_feedback_factoring_source-first审查.md",
)


def _text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def _canonical(value: dict) -> str:
    payload = dict(value)
    payload.pop("canonical_sha256", None)
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_design() -> dict:
    cfg = subject_vm_task_config()
    current_width = int(subject_vm_feedback_event_width(cfg.feedback_ingress))
    intents = _text("src/se/intents.py")
    execution = _text("src/se/execution.py")
    share = _text("src/se/runtime/share_settlement.py")
    trace_bridge = _text("src/se/runtime/subject_vm_trace.py")
    trace = _text("src/se/subject_vm/trace.py")
    ingress = _text("src/se/subject_vm/feedback_ingress.py")
    storage = _text("src/se/subject_vm/storage.py")
    structured = _text("src/se/subject_vm/structured_operation_field_readout.py")
    canonical = _text("src/se/subject_vm/canonical_decision_ancestry.py")
    settlement_binding = _text("src/se/subject_vm/settlement_credit_binding.py")
    v301 = _text("docs/迭代/v0.301_delayed_evidence_consumer必要性source-first审查.md")
    v970 = _text("docs/迭代/v0.970_structured_operation_field_readout工程实现.md")
    v987 = _text("docs/迭代/v0.987_structured_field_complete_operation_source_development_H128_source-first收口.md")
    parent = json.loads((ROOT / "studies/cognition_structured_field_selected_argument_consequence_feedback_factoring_review_v1/review.json").read_text(encoding="utf-8"))

    per_entity_bytes = 1 + 4  # bool presence + float32 signed settled value
    reference_bytes = REFERENCE_ENTITY_CAPACITY * per_entity_bytes

    facts = {
        "parent_review_exact": parent.get("canonical_sha256") == PARENT_SHA,
        "action_intent_has_argument_sidecars": "argument_coordinates: np.ndarray | None" in intents and "argument_values: np.ndarray | None" in intents,
        "resolution_has_settled_energy_and_raw_facts": "resource_delta: np.ndarray" in intents and "internal_resource_delta: np.ndarray" in intents,
        "parameterized_share_physically_maps_coordinate_zero_to_energy": "coordinates == 0" in share and "actual_energy" in share,
        "parameterized_share_physically_maps_one_through_raw_channels": "coordinates >= 1" in share and "channel_index = channel - 1" in share,
        "share_resolution_preserves_argument_coordinate": "argument_coordinates=coordinates.copy()" in share,
        "objective_snapshot_carries_argument_coordinates": "argument_coordinates=snapshot.argument_coordinates" in trace_bridge,
        "objective_event_carries_argument_coordinates": "argument_coordinates: np.ndarray | None = None" in trace,
        "objective_event_carries_internal_resource_delta": "resolution_internal_resource_delta" in trace,
        "latest_feedback_storage_is_flat_fact_only": "self.feedback_fact = np.zeros((e, SUBJECT_VM_MODULATION_FACT_WIDTH)" in storage,
        "latest_feedback_commit_drops_argument_identity": "storage.feedback_fact[row] = facts.astype(np.float32)" in ingress and "argument_coordinates" not in _text("src/se/subject_vm/feedback_ingress.py").split("def commit_latest_objective_feedback",1)[1].split("def read_latest_objective_feedback",1)[0],
        "current_v4_feedback_width_is_33": current_width == 33,
        "current_v4_uses_sampled_policy_eligibility": cfg.feedback_plasticity.eligibility_source_schema == "sampled-policy-decision-v1",
        "current_v4_canonical_ancestry_is_disabled": cfg.eligibility.canonical_decision_ancestry_carrier_schema == "disabled",
        "structured_field_has_single_final_enum_coordinate": "argument_coordinates: np.ndarray" in structured and "np.asarray(getattr(self, name)).shape != (n,)" in structured,
        "old_e6_binding_is_candidate_specific": "candidates: SubjectVMActionCandidateBatch" in settlement_binding and "argument_coordinate" in settlement_binding,
        "canonical_ancestry_is_provenance_only": "never reads world consequence" in canonical and "updates learned parameters" in canonical,
        "v0301_event_consumer_still_requires_independent_event_ambiguity": "event-identity ambiguity" in v301 and "NO NEW CONSUMER ADMISSION" in v301,
        "v0970_field_credit_reuses_existing_policy_eligibility": "三部分都 additive 进入同一 policy eligibility" in v970,
        "v0987_identifies_flat_coordinate_feedback_debt": "flat" in v987 and "feedback" in v987,
        "storage_has_zero_width_optional_slab_precedent": "structured_width" in storage and "if cfg.structured_operation_field_readout.enabled" in storage,
        "feedback_ports_are_heritable_numeric_identity": "node_feedback_port" in storage and "node_feedback_gate" in storage,
        "feedback_port_evolution_is_enabled_in_v4": cfg.feedback_ingress.evolution.enabled,
        "zero_simulation": True,
        "zero_world_steps": True,
        "no_shared_runtime_change": True,
    }

    alternatives = {
        "A_EXTEND_ACTION_RESOLUTION_BATCH": {
            "form": "add generic argument-settlement sidecars to ActionResolutionBatch",
            "physical_owner_correct": True,
            "subject_graph_semantic_leak": False,
            "impact": "widens the sole world-resolution ABI, reporting/checkpoint/replay touch points and all Action resolvers",
            "persistent_cost": 0,
            "decision": "REJECT_AS_UNNECESSARY_WIDE_ABI_CHANGE",
        },
        "B_GRAPH_INDEXES_FLAT_FACT_BY_ARGUMENT_COORDINATE": {
            "form": "store final argument coordinate and let SubjectGraph map it into flat Objective-Fact coordinates",
            "physical_owner_correct": False,
            "subject_graph_semantic_leak": True,
            "impact": "reintroduces physical SHARE coordinate semantics into cognition and costs at least int16+float32 per entity if retained",
            "persistent_cost": "at_least_6_bytes_per_entity",
            "decision": "REJECT_RESPONSIBILITY_BOUNDARY_AND_REFACTORIZATION_REGRESSION",
        },
        "C_ACTION_OWNED_LOCAL_FRAME_PROJECTION_TO_APPENDED_FEEDBACK_SEGMENT": {
            "form": "Action/world pure projection maps final Action+argument+same-event resolution to [present, signed settled value]; ObjectiveEvent carries the transient local-frame sidecar; latest feedback stores it and appends two graph-visible coordinates after all existing segments",
            "physical_owner_correct": True,
            "subject_graph_semantic_leak": False,
            "impact": "one stateless Action projection helper + optional ObjectiveEvent sidecar + conditional one-step feedback carrier + appended two-port ingress",
            "persistent_cost": f"{per_entity_bytes}_bytes_per_entity_when_enabled_zero_payload_when_disabled",
            "decision": "SELECT",
        },
        "D_EVENT_KEYED_CANONICAL_ANCESTRY_CONSUMER": {
            "form": "join settled ObjectiveEvent to canonical decision ancestry and consume exact event credit",
            "physical_owner_correct": True,
            "subject_graph_semantic_leak": False,
            "impact": "new delayed-event consumer authority",
            "persistent_cost": "requires_additional_lifecycle_or_join_state",
            "decision": "REJECT_CURRENTLY_V0301_EVENT_IDENTITY_GATE_NOT_MET",
        },
    }

    selected = {
        "name": "ACTION_OWNED_SELECTED_ARGUMENT_CONSEQUENCE_LOCAL_FRAME_V1",
        "world_projection": {
            "owner": "Action/world execution layer, not SubjectGraph",
            "input": "final action id + final argument coordinate sidecar + same-event ActionResolutionBatch",
            "identity_guard": "resolution.intent_id must align exactly with the ObjectiveSnapshot canonical event ids in the same step; this is a same-event integrity check, not a delayed event consumer",
            "supported_physical_rule_v1": "parameterized SHARE only because it is the only current Action consuming argument_coordinates",
            "share_mapping": {
                "coordinate_0": "proposer-relative resolution.resource_delta[:,0]",
                "coordinates_1_to_4": "proposer-relative resolution.internal_resource_delta[:,coordinate-1]",
            },
            "output": "present bool + signed float32 settled value in the selected argument local frame",
            "zero_settlement": "present=true,value=0 when a valid selected physical argument settles to zero; this remains distinct from no selected argument",
            "unsupported_or_malformed": "present=false,value=0 fail-closed; no fallback coordinate inference",
            "forbidden": "hidden X/Y, task/assessor labels, reward/value interpretation, target winner, semantic coordinate embedding",
        },
        "objective_event": {
            "change": "add optional transient selected-argument consequence sidecar; do not widen ActionResolutionBatch",
            "why": "the ObjectiveEvent construction seam already co-locates final argument provenance and ordinary settlement, so the factoring can happen without a new persistent owner",
            "trace_history": "do not add this local-frame sidecar to the bounded historical trace ring in phase1; current need is latest-prior ordinary feedback only",
        },
        "feedback_ingress": {
            "schema": "default-off optional selected-argument-consequence segment",
            "segment_width": 2,
            "coordinates": ["present", "signed_settled_value_clipped_by_existing_fact_clip"],
            "placement": "append strictly after every existing dynamic feedback segment",
            "current_v4_start": current_width,
            "current_v4_new_ports": [current_width, current_width + 1],
            "current_v4_new_total_width": current_width + 2,
            "compatibility": "all pre-existing node_feedback_port integers keep exactly the same meaning when the feature is enabled; only new high ports expose the new carrier",
            "flat_21d": "preserve unchanged as a control and for all non-local-frame facts",
            "physical_cost": "reuse existing feedback active-path accounting; no free extra semantic scorer or learner",
        },
        "storage": {
            "enabled_payload": "one conditional bool presence + one conditional float32 value per entity",
            "bytes_per_entity": per_entity_bytes,
            "reference_entity_capacity": REFERENCE_ENTITY_CAPACITY,
            "reference_total_bytes": reference_bytes,
            "reference_total_mib": reference_bytes / (1024 * 1024),
            "disabled": "zero-width arrays, zero per-entity data payload, following the existing optional structured-readout slab pattern",
            "checkpoint": "future storage schema bump; older checkpoint may restore only when the new ingress is disabled. Enabling it from an older checkpoint with missing latest-feedback local-frame state must fail closed rather than fabricate state",
            "clear_move_clone": "new arrays participate in existing storage snapshot/move/clear/clone lifecycle only when present",
        },
        "learning": {
            "eligibility_owner": "existing sampled-policy-decision eligibility, already additive over Action + structured REFERENCE + ENUM",
            "modulation_owner": "existing graph-owned feedback routing/modulation",
            "writer": "existing bounded feedback-plasticity learned-delta writer only",
            "canonical_ancestry": "not required for this representation repair; v0.301 delayed event consumer remains closed",
            "scalar_specific_credit": "still HOLD; local-frame settled consequence is feedback content, not a direct scalar target or regression loss",
        },
        "source_reacquisition": {
            "old_source_rule": "never rewrite v0.987 source node_feedback_port values to the new ports",
            "post_implementation": "task-blind generic source reacquisition may use the ordinary feedback-port mutation surface whose width now includes the two appended ports",
            "qualification": "require a generic selected-argument feedback route plus existing structured operation/Learning surfaces without reading hidden E/F assignments or prior outcomes",
            "why_general": "one local selected-argument carrier replaces per-physical-coordinate feedback vocabulary; it does not encode which coordinate is correct",
        },
        "scope_holds": [
            "fresh_v5",
            "transfer",
            "G_composition",
            "fitness",
            "Selection",
            "event_keyed_delayed_Action_consumer",
            "direct_ObjectiveEvent_delta_times_policy_marks",
            "scalar_specific_delayed_learner",
        ],
    }

    contracts = {
        "compare_resolution_graph_localframe_and_event_consumer_options": all(k in alternatives for k in (
            "A_EXTEND_ACTION_RESOLUTION_BATCH",
            "B_GRAPH_INDEXES_FLAT_FACT_BY_ARGUMENT_COORDINATE",
            "C_ACTION_OWNED_LOCAL_FRAME_PROJECTION_TO_APPENDED_FEEDBACK_SEGMENT",
            "D_EVENT_KEYED_CANONICAL_ANCESTRY_CONSUMER",
        )),
        "selected_is_action_owned_stateless_projection": selected["world_projection"]["owner"].startswith("Action/world") and "pure projection" in alternatives["C_ACTION_OWNED_LOCAL_FRAME_PROJECTION_TO_APPENDED_FEEDBACK_SEGMENT"]["form"],
        "do_not_widen_action_resolution_batch": "do not widen ActionResolutionBatch" in selected["objective_event"]["change"],
        "share_physical_mapping_stays_out_of_graph": "not SubjectGraph" in selected["world_projection"]["owner"],
        "same_event_identity_guard_not_delayed_consumer": "same-event integrity" in selected["world_projection"]["identity_guard"],
        "zero_settlement_distinct_from_absence": "distinct" in selected["world_projection"]["zero_settlement"],
        "segment_is_two_coordinates": selected["feedback_ingress"]["segment_width"] == 2,
        "segment_appended_after_all_existing_ports": selected["feedback_ingress"]["placement"].startswith("append strictly after"),
        "existing_v4_ports_remain_identity_stable": selected["feedback_ingress"]["current_v4_start"] == 33 and selected["feedback_ingress"]["current_v4_new_ports"] == [33,34],
        "flat_facts_preserved": "preserve unchanged" in selected["feedback_ingress"]["flat_21d"],
        "enabled_memory_is_five_bytes_per_entity": selected["storage"]["bytes_per_entity"] == 5,
        "reference_memory_is_0655360_bytes": selected["storage"]["reference_total_bytes"] == 655360,
        "disabled_payload_zero": "zero-width" in selected["storage"]["disabled"],
        "old_checkpoint_enabled_restore_fails_closed": "fail closed" in selected["storage"]["checkpoint"],
        "existing_sampled_policy_eligibility_reused": "existing sampled-policy-decision" in selected["learning"]["eligibility_owner"],
        "graph_owned_modulation_reused": "existing graph-owned" in selected["learning"]["modulation_owner"],
        "existing_writer_only": "only" in selected["learning"]["writer"],
        "canonical_event_consumer_not_reopened": "not required" in selected["learning"]["canonical_ancestry"],
        "scalar_specific_learning_stays_hold": "HOLD" in selected["learning"]["scalar_specific_credit"],
        "old_sources_never_rewritten": "never rewrite" in selected["source_reacquisition"]["old_source_rule"],
        "future_source_search_hidden_blind": "without reading hidden E/F" in selected["source_reacquisition"]["qualification"],
        "no_shared_runtime_implementation": True,
        "zero_simulation": True,
        "fresh_transfer_g_selection_hold": all(x in selected["scope_holds"] for x in ("fresh_v5","transfer","G_composition","Selection")),
    }

    value = {
        "schema": SCHEMA,
        "status": "ACTION_OWNED_SELECTED_ARGUMENT_LOCAL_FRAME_DESIGN_SELECTED_MECHANICAL_PREFLIGHT_NEXT",
        "source_sha256": {path: _sha(path) for path in SOURCES},
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "alternatives": alternatives,
        "selected_design": selected,
        "design_contracts": contracts,
        "design_contract_passed": sum(bool(v) for v in contracts.values()),
        "design_contract_total": len(contracts),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "next_component": "PREFLIGHT_GENERIC_SUBJECT_VM_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING",
    }
    value["canonical_sha256"] = _canonical(value)
    return value


def validate_design(value: dict) -> None:
    failed_facts = [k for k,v in value["source_facts"].items() if not v]
    failed_contracts = [k for k,v in value["design_contracts"].items() if not v]
    if failed_facts or failed_contracts:
        raise RuntimeError(f"design failed facts={failed_facts} contracts={failed_contracts}")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["shared_runtime_change"]:
        raise RuntimeError("v0.989 design must be zero-Simulation and source-only")
    if value["canonical_sha256"] != _canonical(value):
        raise RuntimeError("canonical hash drift")


def main() -> None:
    value = build_design()
    validate_design(value)
    out = Path(__file__).with_name("design.json")
    out.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['design_contract_passed']}/{value['design_contract_total']}",
        "new_ports": value["selected_design"]["feedback_ingress"]["current_v4_new_ports"],
        "memory_mib_131072": value["selected_design"]["storage"]["reference_total_mib"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
