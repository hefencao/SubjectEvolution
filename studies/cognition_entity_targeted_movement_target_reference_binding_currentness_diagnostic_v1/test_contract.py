from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path[:0] = [str(STUDY), str(PROJECT / "src")]

import contract
from recorder import METRICS, REFERENCE_AGE_BUCKETS


def test_fresh_family_and_fixed_budget():
    assert contract.SEEDS == tuple(range(422101, 422133))
    assert len(contract.SEEDS) == 32
    assert contract.EXPOSURE_WINDOW_STEPS == 1024
    assert contract.MAXIMUM_TOTAL_WORLD_STEPS == 32768
    assert contract.REFERENCE_AGE_BUCKETS == REFERENCE_AGE_BUCKETS == 24


def test_fresh_seed_audit_is_prospective_and_clean():
    audit = json.loads((STUDY / "fresh_seed_audit.json").read_text())
    assert audit["status"] == "PASS"
    assert audit["selected_family"] == "422xxx"
    assert audit["candidate_seeds"] == list(contract.SEEDS)
    assert audit["git_independent_selected_family_hits"] == 0
    assert audit["external_bounded_selected_family_hits"] == 0
    assert audit["simulation_step_calls_during_audit"] == 0
    assert audit["candidate_outcome_data_read_for_selection"] is False


def test_design_rule_keeps_supply_and_selection_non_nested():
    design = json.loads((STUDY / "design_contract.json").read_text())
    assert design["recording_only"] is True
    assert "compare" in design["breadth_factor_rule"]
    assert "not a causal repair rule" in design["breadth_factor_rule"]
    assert design["joint_alignment_rule"].startswith("Report source and row support")
    assert design["self_reference_reported_separately"] is True
    required = {
        "move_social_candidate",
        "move_social_external_reference_any",
        "move_social_single_external_selection",
        "move_social_single_external_selected_present",
        "move_social_external_bound",
        "movement_requested_external",
        "movement_current_observed_external",
        "movement_valid_external",
    }
    assert required.issubset(set(METRICS))


def test_streaming_preexec_is_exact_neutral_and_nonfresh():
    report = json.loads((STUDY / "preexec_integration.json").read_text())
    assert report["status"] == "PASS"
    assert report["mechanical_seed"] == 5440001
    assert report["mechanical_seed_is_422_panel_seed"] is False
    assert report["fresh_scientific_runs"] == report["fresh_scientific_world_steps"] == 0
    assert report["frozen_421_source_rerun"] is False
    assert report["shared_runtime_or_config_change"] is False
    assert report["mechanical_simulation_instances"] == 3
    assert report["mechanical_world_step_calls"] == 4
    assert all(
        row["intent_exact"]
        and row["resolution_exact"]
        and row["candidate_exact"]
        and row["operation_exact"]
        and row["bearing_cut_audit_exact"]
        for row in report["step_reports"]
    )
    assert all(int(value) == 0 for value in report["diagnostic_payload"]["alignment"].values())
    assert report["diagnostic_payload"]["max_pending_prebind_records"] <= 64
    assert report["diagnostic_payload"]["max_pending_candidate_records"] <= 256


def test_target_identity_and_immutability_when_frozen():
    target = STUDY / "target.json"
    if not target.exists():
        pytest.skip("target not frozen yet")
    before = hashlib.sha256(target.read_bytes()).hexdigest()
    info = contract.verify_target(target)
    assert info["target_file_sha256"] == before
    with pytest.raises(FileExistsError):
        contract.write_target(target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == before


def test_formal_roots_are_fixed():
    assert str(contract.RESULT_ROOT).endswith(
        "cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1"
    )
    assert str(contract.LOG_ROOT).endswith(
        "cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1_logs"
    )
    assert contract.BREADTH_METRICS["external_reference_supply"] == "move_social_external_reference_any"
    assert contract.BREADTH_METRICS["graph_external_selection"] == "move_social_single_external_selection"


def test_streaming_recorder_separates_direct_and_objective_item_binding_routes():
    from types import SimpleNamespace
    import numpy as np
    from se.policy import Action
    from se.subject_vm.action_candidate import derive_action_candidates
    from recorder import TargetReferenceBindingCurrentnessAccumulator

    action_ports = tuple(range(8, 16))
    argument_ports = (16, 17, 18)
    activation = SimpleNamespace(entity_reference_token_ports=(0, 1, 2, 3, 4))

    def execute(*, direct_slot: int | None, bound_slot: int, bound_id: int, observed: bool, last_seen: int, item_id: int):
        tokens = np.zeros((1, 24), dtype=np.float32)
        tokens[0, 8 + int(Action.MOVE_SOCIAL)] = 1.0
        if direct_slot is not None:
            tokens[0, direct_slot] = 1.0
        operation = SimpleNamespace(
            tick=7,
            rows=np.asarray([3], dtype=np.int32),
            cognition_ordinals=np.asarray([1], dtype=np.int32),
            emitted=np.asarray([True], dtype=bool),
            operation_tokens=tokens,
        )
        ids = [101, 0, 0, 0, 0]
        flags = [True, False, False, False, False]
        seen = [7, 0, 0, 0, 0]
        ids[bound_slot] = bound_id
        flags[bound_slot] = observed
        seen[bound_slot] = last_seen
        view = SimpleNamespace(
            entity_ids=np.asarray([ids], dtype=np.uint64),
            entity_observed=np.asarray([flags], dtype=bool),
            entity_last_seen_ticks=np.asarray([seen], dtype=np.int64),
        )
        acc = TargetReferenceBindingCurrentnessAccumulator()
        acc.observe_prebind(operation, view, activation)
        bound = SimpleNamespace(
            tick=7,
            rows=operation.rows,
            cognition_ordinals=operation.cognition_ordinals,
            emitted=operation.emitted,
            entity_reference_slots=np.asarray([bound_slot], dtype=np.int16),
            entity_reference_entity_ids=np.asarray([bound_id], dtype=np.uint64),
            objective_item_reference_ids=np.asarray([item_id], dtype=np.uint64),
            objective_item_target_entity_ids=np.asarray([bound_id if item_id else 0], dtype=np.uint64),
        )
        acc.observe_postbind(bound)
        batch, accounting = derive_action_candidates(
            operation_tokens=tokens,
            emitted=operation.emitted,
            action_ports=action_ports,
            argument_ports=argument_ports,
            rows=operation.rows,
            cognition_ordinals=operation.cognition_ordinals,
            entity_reference_slots=bound.entity_reference_slots,
            entity_reference_entity_ids=bound.entity_reference_entity_ids,
            objective_item_parent_ids=np.asarray([item_id], dtype=np.uint64),
            objective_item_target_entity_ids=np.asarray([bound_id if item_id else 0], dtype=np.uint64),
            objective_item_reference_invalid=np.asarray([False], dtype=bool),
        )
        acc.observe_candidates(batch, accounting, tick=7)
        intents = SimpleNamespace(
            candidate_route=np.asarray([True], dtype=bool),
            cognition_ordinal=np.asarray([1], dtype=np.int32),
            candidate_action_id=np.asarray([int(Action.MOVE_SOCIAL)], dtype=np.int16),
            carrier_index=np.asarray([3], dtype=np.int32),
            carrier_id=np.asarray([101], dtype=np.uint64),
            target_entity_id=np.asarray([bound_id], dtype=np.uint64),
            action=np.asarray([int(Action.MOVE_SOCIAL)], dtype=np.int16),
            submit_tick=7,
        )
        plan = SimpleNamespace(
            requested=np.asarray([True], dtype=bool),
            current_observed=np.asarray([observed], dtype=bool),
            valid_target=np.asarray([observed], dtype=bool),
        )
        acc.observe_movement(intents, plan)
        return acc.payload()

    direct = execute(direct_slot=1, bound_slot=1, bound_id=202, observed=True, last_seen=7, item_id=0)
    assert direct["counts"]["move_social_direct_external_bound"] == 1
    assert direct["counts"]["move_social_objective_item_external_bound"] == 0
    assert direct["counts"]["move_social_single_external_selection"] == 1
    assert direct["counts"]["movement_current_observed_external"] == 1

    item = execute(direct_slot=None, bound_slot=2, bound_id=303, observed=False, last_seen=5, item_id=77)
    assert item["counts"]["move_social_direct_external_bound"] == 0
    assert item["counts"]["move_social_objective_item_external_bound"] == 1
    assert item["counts"]["move_social_single_external_selection"] == 0
    assert item["counts"]["move_social_external_bound_retained_only"] == 1
    assert item["counts"]["movement_requested_external_prebind_retained_only"] == 1
    assert item["counts"]["movement_invalid_external"] == 1
    assert item["candidate_route_accounting_totals"]["objective_item_continuation_rows"] == 1
