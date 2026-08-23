from __future__ import annotations

import importlib.util
from dataclasses import replace
from pathlib import Path

import numpy as np


PROJECT = Path(__file__).resolve().parents[1]
MODULE_PATH = (
    PROJECT
    / "studies"
    / "d1z_subject_vm_natural_trajectory_observation_v1"
    / "run_observation.py"
)
SPEC = importlib.util.spec_from_file_location("natural_observation", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def _runtime(seed: int):
    from se.subject_vm import SubjectVMRuntime

    cfg = MODULE.subject_vm_config()
    rows = np.arange(4, dtype=np.int32)
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=rows,
        entity_ids=np.asarray([11, 12, 13, 14], dtype=np.uint64),
        subject_ids=np.asarray([101, 102, 103, 104], dtype=np.uint64),
    ), rows, seed


def test_random_substrate_is_seeded_and_not_a_named_fixture() -> None:
    first, rows, seed = _runtime(91001)
    second, _, _ = _runtime(91001)
    first_hash = MODULE.randomize_graph_structure(first, rows, seed=seed)
    second_hash = MODULE.randomize_graph_structure(second, rows, seed=seed)
    assert first_hash == second_hash
    assert np.array_equal(first.storage.node_expressed, second.storage.node_expressed)
    assert np.array_equal(first.storage.edge_source, second.storage.edge_source)
    assert np.array_equal(first.storage.node_trace_port, second.storage.node_trace_port)
    assert first_hash != MODULE.randomize_graph_structure(
        _runtime(91002)[0], rows, seed=91002
    )
    # The initializer has no semantic role table or fixed X/Y/A/B wiring.
    assert not hasattr(first, "goal")
    assert not hasattr(first, "solver")


def test_random_substrate_uses_opt_in_candidate_result_width() -> None:
    from se.subject_vm import (
        SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        SubjectVMRuntime,
        subject_vm_input_port_width,
    )

    cfg = MODULE.subject_vm_config()
    cfg = replace(
        cfg,
        activation=replace(
            cfg.activation,
            input_port_schema=SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        ),
    )
    rows = np.arange(4, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=rows,
        entity_ids=np.asarray([11, 12, 13, 14], dtype=np.uint64),
        subject_ids=np.asarray([101, 102, 103, 104], dtype=np.uint64),
    )
    MODULE.randomize_graph_structure(runtime, rows, seed=91001)
    assert runtime.storage is not None
    width = subject_vm_input_port_width(cfg.activation)
    legacy_width = 16 + 5 * 6 + 1 * (2 + 2 * 5)
    selected = runtime.storage.node_input_port[runtime.storage.node_expressed]
    selected = selected[selected >= 0]
    assert selected.size
    assert np.all(selected < width)
    # The fixed seed reaches the opt-in candidate-result segment; this guards
    # against silently reverting to the legacy literal while keeping the
    # graph initializer role-neutral.
    assert np.any(selected >= legacy_width)


def test_summary_keeps_natural_observation_recording_only() -> None:
    records = [
        {
            "tick": 1,
            "candidate_emissions": [
                {
                    "row": 0,
                    "target_entity_id": 11,
                    "ordinary_route": True,
                    "world_success": False,
                },
                {
                    "row": 1,
                    "target_entity_id": 0,
                    "ordinary_route": True,
                    "world_success": True,
                },
            ],
            "pre_mask_residuals": [
                {"residual": -0.2}
            ],
            "selected_recall_count": 1,
            "selected_provenance_ingested": 1,
            "objective_events": [],
        },
        {
            "tick": 2,
            "candidate_emissions": [
                {
                    "row": 0,
                    "target_entity_id": 12,
                    "ordinary_route": True,
                    "world_success": True,
                },
                {
                    "row": 1,
                    "target_entity_id": 13,
                    "ordinary_route": False,
                    "world_success": True,
                },
            ],
            "pre_mask_residuals": [],
            "selected_recall_count": 0,
            "selected_provenance_ingested": 0,
            "objective_events": [],
        },
    ]
    report = MODULE.summarize_records(records, seed=1, graph_hash="hash")
    assert report["addressed_target_change_after_failure_count"] == 1
    assert report["ordinary_targeted_success_count"] == 1
    assert report["ordinary_targeted_failure_count"] == 1
    assert report["negative_pre_mask_residual_count"] == 1
    assert report["goal_or_value_inference_performed"] is False
    assert report["observer_target_selection_performed"] is False
    assert report["natural_capability_qualification"] is False


def test_target_change_requires_a_later_tick() -> None:
    records = [
        {
            "tick": 1,
            "candidate_emissions": [
                {
                    "row": 0,
                    "target_entity_id": 11,
                    "ordinary_route": True,
                    "world_success": False,
                },
                {
                    "row": 0,
                    "target_entity_id": 12,
                    "ordinary_route": True,
                    "world_success": True,
                },
            ],
            "pre_mask_residuals": [],
            "selected_recall_count": 0,
            "selected_provenance_ingested": 0,
            "objective_events": [],
        }
    ]
    report = MODULE.summarize_records(records, seed=1, graph_hash="hash")
    assert report["addressed_target_change_after_failure_count"] == 0


def test_non_route_candidate_does_not_inherit_ordinary_settlement_result(tmp_path: Path) -> None:
    report = MODULE.run_observation(output_root=tmp_path, seed=91006, ticks=1)
    non_route = [
        candidate
        for candidate in report["tick_records"][0]["candidate_emissions"]
        if not candidate["ordinary_route"]
    ]
    assert non_route
    assert all(candidate["world_success"] is None for candidate in non_route)


def test_recording_preserves_generic_provenance_sidecars(tmp_path: Path) -> None:
    report = MODULE.run_observation(output_root=tmp_path, seed=91006, ticks=1)
    tick = report["tick_records"][0]
    assert report["observer_provenance_join_schema"] == (
        "subject-vm-natural-observer-provenance-v1"
    )
    assert tick["candidate_emissions"]
    candidate = tick["candidate_emissions"][0]
    for key in (
        "intent_id",
        "policy_intent_id",
        "candidate_action_id",
        "objective_item_parent_id",
        "target_entity_present_after_step",
    ):
        assert key in candidate
    assert tick["objective_events"]
    event = tick["objective_events"][0]
    for key in (
        "intent_id",
        "target_entity_id",
        "argument_coordinates",
        "cognition_ordinal",
        "objective_item_parent_id",
    ):
        assert key in event


def test_summary_counts_parent_and_event_joins_without_semantic_inference() -> None:
    report = MODULE.summarize_records(
        [
            {
                "tick": 1,
                "candidate_emissions": [
                    {
                        "row": 0,
                        "target_entity_id": 11,
                        "objective_item_parent_id": 91,
                        "ordinary_route": True,
                        "world_success": False,
                    }
                ],
                "pre_mask_residuals": [
                    {"residual": -0.2, "objective_item_parent_id": 91}
                ],
                "selected_recall_count": 0,
                "selected_provenance_ingested": 0,
                "objective_events": [{"intent_id": 123}],
            }
        ],
        seed=1,
        graph_hash="hash",
    )
    assert report["candidate_parent_provenance_count"] == 1
    assert report["residual_parent_provenance_count"] == 1
    assert report["objective_event_intent_provenance_join_count"] == 1
    assert report["natural_capability_qualification"] is False
