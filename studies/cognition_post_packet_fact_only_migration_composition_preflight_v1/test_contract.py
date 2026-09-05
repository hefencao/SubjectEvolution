from __future__ import annotations

import json
from pathlib import Path

import preflight

STUDY = Path(__file__).resolve().parent


def test_rebuild_exact() -> None:
    assert preflight.build_preflight() == json.loads(
        (STUDY / "preflight.json").read_text(encoding="utf-8")
    )


def test_v606_semantics_reconstruct_on_canonical_post_packet_main() -> None:
    d = preflight.build_preflight()["v606_reconstruction"]
    assert d["fact_only_width"] == 86
    assert d["legacy_462_unchanged"] is True
    assert d["strict_prior_selected"] is True
    assert d["recalled_token_exact"] is True
    assert d["all_fail_close_controls"] is True
    assert d["provenance_reingest"]["relation_event_reingested"] is True
    assert d["argument_ports"] == [16, 17, 18, 22, 23]
    for coordinate in (3, 4):
        row = d[f"coordinate_{coordinate}"]
        assert row["candidate_coordinate"] == coordinate
        assert row["world_argument_coordinate"] == coordinate
        assert row["world_success"] is True
        assert row["snapshot_energy_unchanged"] is True
        assert row["snapshot_store_unchanged"] is True


def test_86d_plus_epistemic_is_exact_111d_with_separate_suffix() -> None:
    d = preflight.build_preflight()["input_composition"]
    assert d["current_legacy_width"] == 462
    assert d["fact_only_width"] == 86
    assert d["epistemic_suffix_width"] == 25
    assert d["fact_plus_epistemic_width"] == 111
    assert d["fact_prefix_exact"] is True
    assert d["epistemic_suffix_exact"] is True
    assert d["objective_builder_width_with_epistemic_enabled"] == 86
    assert d["explicit_concat_width"] == 111
    assert d["epistemic_is_separate_from_fact_builder"] is True


def test_known_epistemic_addressability_gap_is_preserved_not_hidden() -> None:
    d = preflight.build_preflight()["input_composition"]
    assert d["descriptor_failure_expected_open_gap"] == (
        "unclassified SubjectVM input port: epistemic-packet-present"
    )
    assert d["addressability_fixed_in_this_preflight"] is False


def test_epistemic_packet_cross_config_is_valid_without_legacy_routers() -> None:
    d = preflight.build_preflight()["packet_composition"]
    assert d["simulation_config_valid"] is True
    assert d["knowledge_schema"] == "dynamic-knowledge-epistemic-v1"
    assert d["packet_schema"] == "subject-thought-token-packet-v1"
    assert d["packet_enabled"] is True
    assert d["subject_vm_epistemic_ingress_enabled"] is True
    assert d["legacy_learning_disabled"] is True
    assert d["legacy_policy_router_disabled"] is True
    assert d["legacy_latent_router_disabled"] is True
    assert d["legacy_working_memory_router_disabled"] is True
    assert d["legacy_sparse_router_disabled"] is True
    assert d["legacy_candidate_tracking_disabled"] is True
    assert d["legacy_45d_bus_slots"] == 0


def test_identity_and_provenance_authorities_remain_orthogonal() -> None:
    d = preflight.build_preflight()["identity_and_authority"]
    assert d["current_unified_identity_repeat_exact"] is True
    assert d["disabled_epistemic_ingress_stripped"] is True
    assert d["disabled_epistemic_packet_stripped"] is True
    assert d["item_source_event_identity_is_structural_sidecar"] is True
    assert d["packet_remote_content_id_authority"] is False
    assert d["packet_and_item_source_provenance_are_distinct"] is True
    assert d["trace_width"] == 24
    assert d["argument_ports"] == [16, 17, 18, 22, 23]
    assert d["epistemic_coordinates_are_input_suffix_not_trace_ports"] is True


def test_dirty_wip_is_not_an_authority_or_resume_path() -> None:
    d = preflight.build_preflight()["dirty_wip_independence"]
    assert d["external_dirty_worktree_read"] is False
    assert d["source_identity_is_repo_relative"] is True
    assert d["shared_source_modified"] is False
    assert d["old_dirty_implementation_resume_authorized"] is False


def test_preflight_routes_to_admission_review_not_direct_engineering_or_fresh_science() -> None:
    d = preflight.build_preflight()["decision"]
    assert d["preflight_passed"] is True
    assert d["shared_reimplementation_directly_authorized"] is False
    assert d["shared_implementation_admission_review_next"] is True
    assert d["next"] == preflight.NEXT
    assert d["fresh_science_authorized"] is False
    assert d["epistemic_addressability_remains_open"] is True
    assert d["reservoir_readback_remains_open"] is True
    assert d["selection_V7_authorized"] is False
