from __future__ import annotations

import json
from pathlib import Path
import review

STUDY = Path(__file__).resolve().parent


def test_rebuild_exact() -> None:
    assert review.build_review() == json.loads((STUDY / "review.json").read_text(encoding="utf-8"))


def test_existing_86d_fact_only_schema_removes_all_derived_echo() -> None:
    d = review.build_review()["input_migration"]
    assert d["current_width"] == 462
    assert d["fact_only_width"] == 86
    assert d["retired_derived_echo_width"] == 376
    assert d["new_input_schema_required"] is False
    assert all(value == 0 for value in d["fact_only_derived_join_name_counts"].values())


def test_item_source_recall_is_the_missing_structural_seam() -> None:
    d = review.build_review()
    assert all(d["existing_sidecar_reuse"].values())
    seam = d["missing_seam"]
    assert seam["operation_has_objective_item_reference_sidecar"] is True
    assert seam["recall_request_has_generic_exact_event_include_address"] is False
    assert seam["current_operation_to_recall_drops_objective_item_reference"] is True


def test_five_argument_ports_complete_world_without_width_growth() -> None:
    d = review.build_review()["actuator_capacity_completion"]
    assert d["current_argument_port_count"] == 3
    assert d["ordinary_share_coordinate_count"] == 5
    assert d["current_unreachable_share_coordinates"] == [3, 4]
    assert d["candidate_argument_ports_migration"] == [16, 17, 18, 22, 23]
    assert d["migration_config_valid_without_trace_width_growth"] is True
    assert d["fixed_consumer_port_count_after_completion"] == 24
    assert d["spare_trace_ports_after_completion"] == []


def test_knowledge_is_accelerator_not_baseline_selection_prerequisite() -> None:
    d = review.build_review()["evolution_and_knowledge_ordering"]
    assert d["knowledge_is_required_for_baseline_genetic_selection_trend"] is False
    assert d["knowledge_on_still_requires_genetic_evolution"] is True
    assert d["knowledge_on_can_coevolve_storage_routing_verification_and_accumulated_content"] is True


def test_next_is_mechanical_preflight_not_fresh_science() -> None:
    d = review.build_review()
    assert d["simulation_runs"] == 0
    assert d["shared_runtime_change"] is False
    assert d["direction"]["next_p0"] == review.NEXT_P0
    assert d["direction"]["knowledge_axis_blocks_genetic_baseline"] is False
    assert d["direction"]["selection_V7_authorized"] is False
