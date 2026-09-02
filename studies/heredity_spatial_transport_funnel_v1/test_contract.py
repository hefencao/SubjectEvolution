from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("transport_contract", HERE / "contract.py")
C = importlib.util.module_from_spec(_spec); assert _spec and _spec.loader; _spec.loader.exec_module(C)
_rspec = importlib.util.spec_from_file_location("transport_runner", HERE / "run_audit.py")
R = importlib.util.module_from_spec(_rspec); assert _rspec and _rspec.loader; _rspec.loader.exec_module(R)


def test_fresh_seed_audit_and_budget_are_frozen_without_execution():
    audit = json.loads((HERE / "fresh_seed_audit.json").read_text())
    assert audit["selected_family"] == "408xxx"
    assert audit["candidate_seeds"] == list(range(408101, 408133))
    assert audit["git_independent_selected_family_hits"] == audit["external_bounded_selected_family_hits"] == 0
    assert audit["historical_science_used_for_seed_selection"] is False
    assert audit["simulation_runs_during_audit"] == audit["simulation_step_calls_during_audit"] == 0
    assert C.SEEDS == tuple(range(408101, 408133)) and C.TICKS == 1024 and C.MAXIMUM_TOTAL_WORLD_STEPS == 32768
    assert not C.RESULT_ROOT.exists()


def test_funnel_classifier_has_only_structural_ordered_states():
    cases = [
        ((0, 0, 0, 0), C.NO_CROSS_CONTACT),
        ((5, 0, 0, 0), C.CROSS_CONTACT_NO_ACCEPTED),
        ((5, 2, 0, 0), C.CROSS_ACCEPTED_NO_CANONICAL),
        ((5, 2, 1, 0), C.CROSS_CANONICAL_NO_SVM),
        ((5, 2, 1, 1), C.CROSS_CANONICAL_WITH_SVM),
    ]
    for args, expected in cases:
        d = C.classify_funnel(
            cross_contact_count=args[0], cross_accepted_edge_count=args[1],
            cross_canonical_pair_count=args[2], cross_canonical_subject_vm_nonzero_count=args[3],
        )
        assert d["status"] == expected and d["adequacy_threshold"] is None and d["adequacy_claim"] is False
        assert d["fitness_effect_claim"] is False and d["selection_qualification"] is False and d["V7_authorized"] is False
    with pytest.raises(ValueError):
        C.classify_funnel(cross_contact_count=1, cross_accepted_edge_count=2, cross_canonical_pair_count=0, cross_canonical_subject_vm_nonzero_count=0)


def test_pure_radius1_helpers_partition_descriptive_lineage_without_selection():
    rows = np.asarray([0, 1, 2, 3], dtype=np.int32)
    # cells 0/1 are neighbors; 100 is distant on 64x64; row3 joins row2.
    cells = np.asarray([0, 1, 100, 100], dtype=np.int32)
    lineage = np.asarray([10, 10, 20, 30], dtype=np.uint64)
    counts = R._radius1_unordered_counts(rows, cells, lineage, grid_x=64, grid_y=64)
    assert counts == {"total": 2, "same": 1, "cross": 1}
    class Requests:
        parent_indices = np.asarray([0, 1, 2], dtype=np.int32)
        parent_entity_ids = np.asarray([11, 12, 13], dtype=np.uint64)
        parent_subject_ids = np.asarray([101, 102, 103], dtype=np.uint64)
    world_entities = np.asarray([11, 12, 13, 14], dtype=np.uint64)
    world_subjects = np.asarray([101, 102, 103, 104], dtype=np.uint64)
    accepted = R._accepted_parent_edge_counts(
        requests=Requests(), active_rows=rows, active_cells=cells,
        world_entity_ids=world_entities, world_subject_ids=world_subjects,
        lineage_id=lineage, grid_x=64, grid_y=64,
    )
    assert accepted == {"total": 1, "same": 1, "cross": 0}


def test_periodic_displacement_is_world_wrap_safe():
    d = R._periodic_euclidean_displacement(
        np.asarray([255.9, 10.0]), np.asarray([10.0, 255.9]),
        np.asarray([0.1, 10.3]), np.asarray([10.0, 0.1]),
        width=256.0, height=256.0,
    )
    assert np.allclose(d, [0.2, np.sqrt(0.13)], atol=1e-6)


def test_target_contract_is_observer_only_and_has_five_funnel_stages():
    target = C.build_target()
    assert target["fresh_source_panel"]["selected_family"] == "408xxx"
    assert target["panel_contract"]["maximum_total_world_steps"] == 32768
    assert target["baseline_context"]["runtime_reproduction_genetic_exchange_schema"] == "disabled"
    assert target["observer_contract"]["returns_original_birth_request_plan"] is True
    assert target["observer_contract"]["runtime_changes"] == target["observer_contract"]["ecology_changes"] == 0
    assert target["observer_contract"]["lineage_reads_affect_decision"] is False
    assert target["observer_contract"]["genotype_or_subject_vm_reads_affect_pair_selection"] is False
    m = target["measurement_contract"]
    for key in (
        "successful_ordinary_move_displacement", "parent_child_birth_displacement",
        "radius1_living_contact", "local_accepted_reproducer_edge", "canonical_pair",
    ):
        assert key in m
    assert target["classification_contract"]["adequacy_threshold"] is None
    assert target["panel_contract"]["posthoc_adequacy_threshold"] is False
    assert target["preregistration_execution_audit"] == {
        "simulation_runs": 0, "simulation_step_calls": 0, "fresh_worlds_executed": 0, "future_result_root_created": False,
    }
