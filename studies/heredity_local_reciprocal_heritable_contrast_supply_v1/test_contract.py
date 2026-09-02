from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = _load("contrast_supply_contract", "contract.py")
R = _load("contrast_supply_runner", "run_audit.py")


def test_fresh_seed_audit_and_fixed_budget_are_frozen_without_execution():
    audit = json.loads((HERE / "fresh_seed_audit.json").read_text())
    assert audit["candidate_seeds"] == list(range(407101, 407133))
    assert audit["git_independent_selected_family_hits"] == 0
    assert audit["external_bounded_selected_family_hits"] == 0
    assert audit["historical_science_used_for_seed_selection"] is False
    assert audit["simulation_runs_during_audit"] == audit["simulation_step_calls_during_audit"] == 0
    assert C.SEEDS == tuple(range(407101, 407133))
    assert C.TICKS == 1024
    assert C.MAXIMUM_TOTAL_WORLD_STEPS == 32768
    assert not C.RESULT_ROOT.exists()


def test_supply_classification_has_no_adequacy_threshold():
    assert C.classify_supply([], [])["status"] == C.NO_PAIR
    assert C.classify_supply([0, 0], [0, 0])["status"] == C.ZERO_CONTRAST
    nonzero = C.classify_supply([0, 1], [0, 0])
    assert nonzero["status"] == C.NONZERO_CONTRAST
    assert nonzero["any_direct_contrast_pair_count"] == 1
    assert nonzero["adequacy_threshold"] is None
    assert nonzero["adequacy_claim"] is False
    assert nonzero["next_component"] == C.NEXT_REVIEW
    assert nonzero["selection_qualification"] is False and nonzero["V7_authorized"] is False


def test_pair_measurement_deduplicates_two_reciprocal_birth_overrides_after_pair_selection():
    from se.evolution.lifecycle import BirthRequestPlan, canonical_genetic_parentage_plan

    parentage = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([0, 0], dtype=np.int32),
        parent_b_indices=np.asarray([1, 1], dtype=np.int32),
        parent_a_entity_ids=np.asarray([10, 10], dtype=np.uint64),
        parent_a_subject_ids=np.asarray([100, 100], dtype=np.uint64),
        parent_b_entity_ids=np.asarray([20, 20], dtype=np.uint64),
        parent_b_subject_ids=np.asarray([200, 200], dtype=np.uint64),
        birth_request_indices=np.asarray([0, 1], dtype=np.int32),
    )
    prospective = BirthRequestPlan(
        source_rows=np.asarray([0, 1], dtype=np.int32),
        parent_indices=np.asarray([0, 1], dtype=np.int32),
        parent_entity_ids=np.asarray([10, 20], dtype=np.uint64),
        parent_subject_ids=np.asarray([100, 200], dtype=np.uint64),
        tick=7,
        genetic_parentage=parentage,
    )
    structural = {}
    for name in R.SubjectVMStorage.structural_array_names():
        structural[name] = np.zeros((2, 1), dtype=np.float32)
    # One structural element and one BODY locus differ, but the reciprocal two
    # birth overrides must still produce only one parent-pair event.
    first_name = R.SubjectVMStorage.structural_array_names()[0]
    structural[first_name][1, 0] = 1.0
    events = R._measure_plan_contrast(
        prospective=prospective,
        accepted_parent_entity_ids=np.asarray([10, 20], dtype=np.uint64),
        accepted_parent_subject_ids=np.asarray([100, 200], dtype=np.uint64),
        genotype=np.asarray([[0.0, 0.0], [0.0, 1.0]], dtype=np.float32),
        lineage_id=np.asarray([1, 2], dtype=np.uint64),
        generation=np.asarray([3, 4], dtype=np.int32),
        world_entity_ids=np.asarray([10, 20], dtype=np.uint64),
        world_subject_ids=np.asarray([100, 200], dtype=np.uint64),
        active_indices=np.asarray([0, 1], dtype=np.int32),
        active_cells=np.asarray([0, 1], dtype=np.int32),
        structural_arrays=structural,
        grid_x=8,
        grid_y=8,
    )
    assert len(events) == 1
    assert events[0]["birth_request_indices"] == [0, 1]
    assert events[0]["body_differing_locus_count"] == 1
    assert events[0]["subject_vm_structural_differing_element_count"] == 1
    assert events[0]["same_legacy_lineage_descriptive"] is False


def test_target_freezes_pair_first_contrast_second_and_unchanged_baseline():
    target = json.loads((HERE / "target.json").read_text())
    verified = C.verify_target(HERE / "target.json")
    assert verified["source_count"] == 32
    assert verified["ticks_per_source"] == 1024
    assert verified["maximum_total_world_steps"] == 32768
    observer = target["observer_contract"]
    assert observer["pair_selection_reads_body_genotype"] is False
    assert observer["pair_selection_reads_subject_vm_structure"] is False
    assert observer["pair_selection_reads_legacy_lineage"] is False
    assert observer["contrast_read_only_after_prospective_parentage_frozen"] is True
    assert observer["returns_original_birth_request_plan"] is True
    baseline = target["baseline_context"]
    assert baseline["runtime_reproduction_genetic_exchange_schema"] == "disabled"
    assert baseline["environment_or_density_retuning"] is False
    assert baseline["movement_or_birth_placement_retuning"] is False
    assert target["panel_contract"]["posthoc_adequacy_threshold"] is False
    assert target["panel_contract"]["dense_auxiliary"] is False


def test_target_claim_boundary_keeps_execution_and_selection_separate():
    target = json.loads((HERE / "target.json").read_text())
    assert target["preregistration_execution_audit"] == {
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_worlds_executed": 0,
        "future_result_root_created": False,
    }
    assert target["classification_contract"]["fitness_effect_test"] is False
    assert target["classification_contract"]["selection_qualification"] is False
    assert target["classification_contract"]["V7_authorized"] is False
    assert target["classification_contract"]["all_statuses_route_to"] == C.NEXT_REVIEW
