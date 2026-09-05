from __future__ import annotations

from studies.knowledge_post_86d_dedicated_epistemic_query_readback_preflight_v1.preflight import build_preflight


def test_all_source_facts_pass() -> None:
    result = build_preflight()
    assert result["source_fact_passed"] == result["source_fact_total"] == 19


def test_all_mechanical_contracts_pass() -> None:
    result = build_preflight()
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 27


def test_storage_migration_and_structural_lifecycle_are_explicit() -> None:
    result = build_preflight()
    c = result["mechanical_contracts"]
    assert c["single_parent_exact"]
    assert c["two_parent_whole_node_origin_exact"]
    assert c["move_exact"]
    assert c["clear_defaults_exact"]
    assert c["checkpoint_roundtrip_exact"]
    assert c["clone_exact"]
    assert c["legacy_real_v14_snapshot_defaults_new_fields_disabled"]
    assert c["current_loader_rejects_planned_v15_until_shared_implementation"]
    assert c["default_off_birth_mutation_gate_draws_zero_rng"]
    patch = result["patch_map"]["storage_schema"]
    assert patch["current"] == "se-subject-vm-storage-v14"
    assert patch["planned"] == "se-subject-vm-storage-v15"


def test_staged_energy_fail_close_is_transactional() -> None:
    examples = build_preflight()["examples"]
    projection = examples["projection_block"]
    search = examples["search_block"]
    read = examples["read_block"]
    success = examples["success"]
    assert projection["status"] == "projection-energy-block"
    assert projection["end_energy"] == projection["start_energy"]
    assert projection["ranking_payload_reads"] == 0
    assert search["status"] == "search-energy-block"
    assert search["projection_units"] == 6 and search["search_units"] == 3
    assert search["ranking_payload_reads"] == 0
    assert read["status"] == "read-energy-block"
    assert read["ranking_payload_reads"] == 2 and read["payload_decodes"] == 0
    assert read["neural_exposed"] is False
    assert success["status"] == "selected"
    assert success["projection_units"] == 6
    assert success["search_units"] == 3
    assert success["read_ingress_units"] == 29
    assert success["payload_decodes"] == 1
    assert success["neural_exposed"] is True


def test_content_ranking_duplicate_and_tie_contracts() -> None:
    examples = build_preflight()["examples"]
    success = examples["success"]
    excluded = examples["same_chain_excluded"]
    tied = examples["equal_best_tie"]
    assert success["scanned_copies"] == 3
    assert success["ranked_contents"] == 2
    assert excluded["scanned_copies"] == 3
    assert excluded["search_units"] == 3
    assert excluded["selected_content_id"] != success["selected_content_id"]
    assert tied["status"] == "no-unique-content"
    assert tied["selected_content_id"] == 0
    assert tied["payload_decodes"] == 0


def test_scheduler_and_overlay_boundary_is_exact() -> None:
    result = build_preflight()
    c = result["mechanical_contracts"]
    terminal = result["examples"]["terminal"]
    assert c["future_input_geometry_is86_plus25_equals111"]
    assert c["selected_overlay_preserves_first86_exact"]
    assert c["selected_overlay_preserves_unselected111_exact"]
    assert c["selected_overlay_changes_only_selected25d_suffix"]
    assert c["two_readback_transitions_fit_existing_max2_internal_budget"]
    assert terminal["status"] == "no-next-activation"
    assert terminal["end_energy"] == terminal["start_energy"]
    assert terminal["search_units"] == 0
    assert terminal["read_ingress_units"] == 0


def test_no_request_and_zero_query_never_scan() -> None:
    examples = build_preflight()["examples"]
    assert examples["no_request"]["status"] == "no-request"
    assert examples["no_request"]["scanned_copies"] == 0
    assert examples["zero_query"]["status"] == "zero-query"
    assert examples["zero_query"]["scanned_copies"] == 0


def test_preflight_only_admits_implementation_review() -> None:
    result = build_preflight()
    scope = result["implementation_scope"]
    assert scope["shared_implementation_admissible_next"] is True
    assert scope["expected_semantic_type"] == "EVOLVE-SUBJECT"
    assert scope["version_bump_required"] is True
    assert scope["storage_schema_bump_required"] is True
    assert scope["full_validation_required_for_accepted_implementation"] is True
    assert result["next_p0"] == "REVIEW_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK_SHARED_IMPLEMENTATION_ADMISSION"
    assert result["shared_runtime_change"] is False
    assert result["simulation_runs"] == 0
    assert result["fresh_scientific_runs"] == 0
