from studies.knowledge_thought_token_packet_shared_implementation_admission_v1.review import (
    CLASSIFICATION,
    NEXT,
    build_review,
)


def test_source_facts_all_pass() -> None:
    review = build_review()
    assert review["source_fact_passed"] == review["source_fact_total"] == 17
    assert review["classification"] == CLASSIFICATION
    assert review["next_p0"] == NEXT
    assert review["simulation_runs"] == 0
    assert review["shared_runtime_change"] is False


def test_new_epistemic_schema_is_exclusive_default_off_not_legacy_flag_stack() -> None:
    c = build_review()["implementation_contract"]
    k = c["knowledge_schema"]
    assert k["name"] == "dynamic-knowledge-epistemic-v1"
    assert k["default_off"] is True
    assert k["legacy_schema_coexecution"] is False
    assert "legacy_policy_residual" in k["forbids"]
    assert "subjectvm_45d_per_copy_knowledge_response_bus" in k["forbids"]


def test_one_physical_queue_and_receiver_timing_are_frozen() -> None:
    c = build_review()["implementation_contract"]
    p = c["physical_transport"]
    assert p["new_queue_allowed"] is False
    assert p["event_id_owner"] == "InformationSystem.emit_direct"
    assert p["damage_stream"] == 93 and p["damage_phase"] == 194
    assert c["receiver_order"].index("epistemic ingress batch publish") < c["receiver_order"].index("legacy knowledge routing / policy-energy snapshots")


def test_storage_reuses_one_capacity_owner_without_legacy_semantic_catalog() -> None:
    s = build_review()["implementation_contract"]["storage"]
    assert s["copy_capacity_owner"] == "existing KnowledgeArena"
    assert s["new_payload_store"] == "receiver-local ThoughtTokenPayloadStore"
    assert s["schema_is_exclusive_so_content_kind_field_not_required_v1"] is True
    assert s["arena_encoded_bytes_per_copy"] == 64
    assert s["logical_capacity_discount_for_payload_dedup"] is False
    assert s["legacy_KnowledgeObservationPlan_under_epistemic_schema"] == "always-empty"
    assert s["transport_confidence_is_truth_confidence"] is False


def test_epistemic_ingress_is_separate_suffix_and_v1_compute_bound_is_explicit() -> None:
    i = build_review()["implementation_contract"]["subjectvm_ingress"]
    assert i["width"] == 25
    assert i["objective_fact_builder_modified_semantically"] is False
    assert i["immediate_packets_per_receiver_tick_v1"] == 1
    assert i["selection_reads_payload_or_source_value"] is False
    assert i["multi_packet_external_evidence_scheduler"] == "deferred"


def test_cpu_gpu_and_checkpoint_contracts_do_not_require_second_backend_owner() -> None:
    c = build_review()["implementation_contract"]
    g = c["cpu_gpu"]
    assert g["packet_pending_and_delivery"] == "host-authoritative both backends"
    assert g["receiver_helper_shared"] is True
    assert g["new_gpu_packet_kernel_required"] is False
    q = c["checkpoint"]
    assert "existing deepcopy" in q["InformationSystem_pending_sidecar"]
    assert "missing-field empty default" in q["KnowledgeSystem_payload_store"]


def test_paused_86d_is_explicitly_separate_engineering_epoch() -> None:
    c = build_review()["implementation_contract"]
    p = c["paused_86d"]
    assert c["engineering_epoch"] == "separate-from-paused-fact-only-86d"
    assert p["merge_same_epoch"] is False
    assert p["preserve_dirty_branch"] is True
    assert p["later_rule"] == "epistemic suffix remains separate from fact vocabulary"


def test_shared_change_requires_full_but_not_fresh_science() -> None:
    a = build_review()["implementation_contract"]["acceptance"]
    assert a["full_required"] is True
    assert a["fresh_simulation_required_for_engineering_acceptance"] is False
    assert a["knowledge_on_science_after_engineering"] is True
