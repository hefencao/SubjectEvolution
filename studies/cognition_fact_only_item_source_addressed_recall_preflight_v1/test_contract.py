from __future__ import annotations

import json
from pathlib import Path
import numpy as np

import preflight

STUDY = Path(__file__).resolve().parent


def test_rebuild_exact() -> None:
    assert preflight.build_preflight() == json.loads((STUDY / "preflight.json").read_text(encoding="utf-8"))


def test_fact_only_schema_is_existing_86d_and_legacy_is_unchanged() -> None:
    d = preflight.build_preflight()["fact_only_input"]
    assert d["width"] == 86
    assert d["derived_join_coordinates"] == 0
    assert d["legacy_462_unchanged"] is True
    assert d["legacy_462_config_sha256_before"] == d["legacy_462_config_sha256_after"]


def test_exact_item_source_recall_is_strict_prior_identity_only() -> None:
    d = preflight.build_preflight()["item_source_exact_recall"]
    assert d["source_event_id"] == preflight.SOURCE_EVENT_ID
    assert d["strict_prior_selected"] is True
    assert d["recalled_token_exact"] is True
    assert d["selector_accepts_query_vector"] is False
    assert d["similarity_used"] is False
    assert d["same_tick_fail_closed"] is True
    assert d["missing_event_fail_closed"] is True
    assert d["ambiguous_item_fail_closed"] is True
    assert d["wrong_owner_fail_closed"] is True
    assert d["expired_event_fail_closed"] is True


def test_provenance_reingest_reuses_existing_owner() -> None:
    d = preflight.build_preflight()["provenance_reingest"]
    assert d["used_existing_ingest_selected_event_tags"] is True
    assert d["relation_event_reingested"] is True
    assert d["target_entity_retained"] is True
    assert d["written_reference_units"] >= 2


def test_new_share_coordinates_round_trip_without_world_mutation() -> None:
    d = preflight.build_preflight()["five_coordinate_share"]
    assert d["trace_width"] == 24
    assert d["argument_ports"] == [16, 17, 18, 22, 23]
    for coordinate in (3, 4):
        row = d[f"coordinate_{coordinate}"]
        assert row["candidate_coordinate"] == coordinate
        assert row["world_argument_coordinate"] == coordinate
        assert row["world_resource_channel"] == coordinate - 1
        assert row["world_success"] is True
        assert row["world_resource_amount"] > 0.0
        assert row["snapshot_energy_unchanged"] is True
        assert row["snapshot_store_unchanged"] is True


def test_preflight_authorizes_only_shared_implementation_not_fresh_science() -> None:
    d = preflight.build_preflight()["decision"]
    assert d["preflight_passed"] is True
    assert d["shared_implementation_authorized_next"] is True
    assert d["next"] == preflight.NEXT
    assert d["fresh_science_authorized"] is False
    assert d["selection_V7_authorized"] is False
