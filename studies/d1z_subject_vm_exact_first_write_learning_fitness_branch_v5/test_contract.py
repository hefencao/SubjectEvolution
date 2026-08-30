from __future__ import annotations

import copy
import inspect
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY))

from contract import (
    BRANCH_FOLLOWUP_TICKS,
    IDENTIFIED_LABEL,
    PANEL_SEEDS,
    RAW_SCHEMA,
    SUCCESS_LABEL,
    assemble_panel,
    assess_seed,
    differing_intent_owners,
)
from run_panel import resolve_max_workers
from run_probe import (
    PREINTENT_ENTITY_ARRAY_FIELDS,
    PREINTENT_ENTITY_SCALAR_FIELDS,
    PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS,
    PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS,
    PREINTENT_PROJECTION_SCHEMA,
    PREINTENT_SOCIAL_ARRAY_FIELDS,
    PREINTENT_SOCIAL_SCALAR_FIELDS,
    PREINTENT_SPATIAL_FIELDS,
    PREINTENT_TOP_LEVEL_OWNERS,
    _preintent_world_body_sha,
    preintent_world_body_projection,
    _feedback_plasticity_accounting_snapshot,
    _pre_learned_snapshot,
    detect_first_write_owners,
    finalize_seed_directory,
    intervention_scope_exact,
    neutralize_treated_learned_state,
)


def _intent(entity: int, subject: int, action: int = 0, *, target: int = 0) -> dict:
    return {
        "entity_id": entity,
        "subject_id": subject,
        "intent_id": entity * 100 + subject,
        "final_action": action,
        "controller_kind": 1,
        "target_index": -1 if target == 0 else 0,
        "target_entity_id": target,
        "direction_x": 0,
        "direction_y": 0,
        "argument_coordinates": None,
        "argument_values": None,
    }


def _owner(entity: int, subject: int, *, energy: float = 1.0, fertility: float = 0.5,
           eligible: bool = True, probability: float = 0.25, accepted: bool = False) -> dict:
    return {
        "entity_id": entity,
        "subject_id": subject,
        "lineage_id": entity,
        "generation": 0,
        "pre_energy": energy,
        "pre_fertility": fertility,
        "reproduction_requirement": 1.0,
        "reproduction_eligible": eligible,
        "reproduction_probability": probability,
        "post_energy": energy,
        "post_fertility": fertility,
        "accepted_reproduction": accepted,
    }


def _branch(pre_hash: str, intents: list[dict], owners: list[dict], *, resolution_success: bool = True) -> dict:
    downstream = [
        {
            "entity_id": x["entity_id"],
            "subject_id": x["subject_id"],
            "intent_id": x["intent_id"],
            "resolution_success": resolution_success,
            "failure_reason": 0 if resolution_success else 1,
            "resource_delta": [0.0, 0.0, 0.0, 0.0],
            "internal_resource_delta": [0.0, 0.0, 0.0, 0.0],
            "energy_cost": 0.0,
        }
        for x in intents
    ]
    return {
        "pre_world_body_sha256": pre_hash,
        "canonical_intents": copy.deepcopy(intents),
        "downstream_resolutions": downstream,
        "owners": copy.deepcopy(owners),
    }


def _base_report(seed: int = PANEL_SEEDS[0], treated: tuple[str, ...] = ("1:11",)) -> dict:
    intents = [_intent(1, 11), _intent(2, 22)]
    owners = [_owner(1, 11), _owner(2, 22)]
    records = [
        {
            "record_index": i,
            "learned": _branch(f"same-{i}", intents, owners),
            "neutral": _branch(f"same-{i}", intents, owners),
        }
        for i in range(BRANCH_FOLLOWUP_TICKS)
    ]
    return {
        "schema": RAW_SCHEMA,
        "seed": seed,
        "raw_status": "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN",
        "branch_created": True,
        "source_ticks_recorded": 7,
        "branch_followup_ticks_recorded": BRANCH_FOLLOWUP_TICKS,
        "initial_world_sha256": "world",
        "initial_graph_sha256": "graph",
        "boundary": {
            "treated_owner_keys": list(treated),
            "treated_owner_count": len(treated),
            "write_rows": [{"owner_key": key} for key in treated],
            "source_clone_exact": True,
            "learned_clone_exact": True,
            "neutral_clone_exact_before_intervention": True,
            "neutral_intervention_scope_exact": True,
            "neutral_masked_post_intervention_matches_learned": True,
            "future_learning_enabled_both_branches": True,
        },
        "branch_records": records,
        "observer_feedback_to_subject": False,
        "designer_fitness_or_reward": False,
    }


def test_resolution_only_difference_does_not_count_as_b2_manifestation() -> None:
    report = _base_report()
    # Resolution is deliberately excluded from canonical intent B2.
    report["branch_records"][0]["neutral"]["downstream_resolutions"][0]["resolution_success"] = False
    result = assess_seed(report)
    assert result["valid"] is True
    assert result["evaluable"] is True
    assert result["identified"] is False
    assert result["status"] == "EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE"


def test_preintent_world_divergence_fails_closed_before_intent_comparison() -> None:
    report = _base_report()
    report["branch_records"][3]["neutral"]["pre_world_body_sha256"] = "different"
    result = assess_seed(report)
    assert result["valid"] is False
    assert result["status"] == "INVALID_PREINTENT_WORLD_DIVERGENCE"
    assert result["record"] == 3


def test_first_intent_divergence_by_untreated_owner_fails_closed() -> None:
    report = _base_report(treated=("1:11",))
    report["branch_records"][4]["neutral"]["canonical_intents"][1]["final_action"] = 2
    result = assess_seed(report)
    assert result["valid"] is False
    assert result["status"] == "FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH"
    assert result["first_divergent_owner_keys"] == ["2:22"]


def test_treated_owner_indirect_action_then_same_owner_fitness_difference_identifies() -> None:
    report = _base_report(treated=("1:11",))
    # B2 can be an ordinary non-reproduction action (e.g. HARVEST/MOVE-like action id).
    report["branch_records"][5]["neutral"]["canonical_intents"][0]["final_action"] = 2
    # B3 later appears through ordinary body state, without requiring REPRODUCE at B2.
    report["branch_records"][8]["neutral"]["owners"][0]["post_energy"] = 0.75
    # B4 is exact accepted-parent difference for the same B2 owner.
    report["branch_records"][12]["learned"]["owners"][0]["accepted_reproduction"] = True
    result = assess_seed(report)
    assert result["valid"] is True
    assert result["identified"] is True
    assert result["status"] == IDENTIFIED_LABEL
    assert result["first_divergent_owner_keys"] == ["1:11"]
    assert result["witnesses"] == [{"owner_key": "1:11", "B2_record": 5, "B3_record": 8, "B4_record": 12}]


def test_cross_owner_b4_cannot_be_stitched_to_treated_b2_owner() -> None:
    report = _base_report(treated=("1:11",))
    report["branch_records"][5]["neutral"]["canonical_intents"][0]["final_action"] = 2
    report["branch_records"][8]["neutral"]["owners"][0]["post_energy"] = 0.75
    # Only another owner gets accepted reproduction; this must not close B4 for owner 1:11.
    report["branch_records"][12]["learned"]["owners"][1]["accepted_reproduction"] = True
    result = assess_seed(report)
    assert result["valid"] is True
    assert result["identified"] is False
    assert result["witnesses"] == []


def test_first_divergent_owner_set_may_be_strict_subset_of_frozen_treatment_set() -> None:
    report = _base_report(treated=("1:11", "2:22"))
    report["branch_records"][1]["neutral"]["canonical_intents"][0]["final_action"] = 3
    result = assess_seed(report)
    assert result["valid"] is True
    assert result["first_divergent_owner_keys"] == ["1:11"]


def test_nonbranch_censors_are_valid_nonevaluable() -> None:
    for status in ("CENSOR_NO_FIRST_WRITE_OPPORTUNITY", "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE"):
        report = {
            "schema": RAW_SCHEMA,
            "seed": PANEL_SEEDS[0],
            "raw_status": status,
            "branch_created": False,
            "source_ticks_recorded": 128,
            "branch_followup_ticks_recorded": 0,
            "observer_feedback_to_subject": False,
            "designer_fitness_or_reward": False,
        }
        result = assess_seed(report)
        assert result == {
            "schema": "se-subject-vm-exact-first-write-learning-fitness-seed-v5",
            "seed": PANEL_SEEDS[0],
            "valid": True,
            "evaluable": False,
            "identified": False,
            "status": status,
        }


class _FakeStorage:
    def __init__(self) -> None:
        self.occupied = np.asarray([True, True], dtype=bool)
        self.owner_entity_id = np.asarray([1, 2], dtype=np.uint64)
        self.owner_subject_id = np.asarray([11, 22], dtype=np.uint64)
        self.node_learned_bias_delta = np.asarray([[0.4, 0.2], [0.8, 0.6]], dtype=np.float32)
        self.edge_learned_forward_gate_delta = np.asarray([[0.3, 0.1], [0.7, 0.5]], dtype=np.float32)
        self.other_state = np.asarray([[5, 6], [7, 8]], dtype=np.int32)

    def snapshot_array_names(self) -> tuple[str, ...]:
        return (
            "occupied",
            "owner_entity_id",
            "owner_subject_id",
            "node_learned_bias_delta",
            "edge_learned_forward_gate_delta",
            "other_state",
        )

    def validate_internal(self) -> None:
        assert self.node_learned_bias_delta.shape == (2, 2)


def _written() -> list[dict]:
    return [{
        "entity_id": 1,
        "subject_id": 11,
        "owner_key": "1:11",
        "node": np.asarray([0.0, 0.0], dtype=np.float32),
        "edge": np.asarray([0.0, 0.0], dtype=np.float32),
    }]


def test_neutral_intervention_changes_only_treated_learned_arrays() -> None:
    learned = _FakeStorage(); neutral = copy.deepcopy(learned)
    neutralize_treated_learned_state(neutral, _written())
    assert intervention_scope_exact(learned, neutral, _written()) is True
    np.testing.assert_array_equal(neutral.node_learned_bias_delta[0], [0.0, 0.0])
    np.testing.assert_array_equal(neutral.edge_learned_forward_gate_delta[0], [0.0, 0.0])
    np.testing.assert_array_equal(neutral.node_learned_bias_delta[1], learned.node_learned_bias_delta[1])
    np.testing.assert_array_equal(neutral.other_state, learned.other_state)


def test_intervention_scope_rejects_any_nonlearned_or_untreated_change() -> None:
    learned = _FakeStorage(); neutral = copy.deepcopy(learned)
    neutralize_treated_learned_state(neutral, _written())
    neutral.other_state[0, 0] += 1
    assert intervention_scope_exact(learned, neutral, _written()) is False
    neutral = copy.deepcopy(learned)
    neutralize_treated_learned_state(neutral, _written())
    neutral.node_learned_bias_delta[1, 0] += np.float32(0.1)
    assert intervention_scope_exact(learned, neutral, _written()) is False


def test_panel_requires_recurrent_identification_and_fails_closed_on_any_invalid() -> None:
    rows = []
    for seed in PANEL_SEEDS:
        rows.append({"seed": seed, "valid": True, "evaluable": True, "identified": seed in {98501, 98509}})
    panel = assemble_panel(rows)
    assert panel["status"] == SUCCESS_LABEL
    assert panel["repeatable_across_fresh_cohorts"] is True
    rows[3] = {"seed": PANEL_SEEDS[3], "valid": False, "evaluable": True, "identified": False}
    panel = assemble_panel(rows)
    assert panel["status"] == "INVALID_FAIL_CLOSED"
    assert panel["repeatable_across_fresh_cohorts"] is False


def test_max_workers_contract_is_only_zero_auto_or_explicit_sixteen(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("run_panel.os.cpu_count", lambda: 20)
    assert resolve_max_workers(0) == 16
    assert resolve_max_workers(16) == 16
    with pytest.raises(ValueError):
        resolve_max_workers(8)



def test_branch_integrity_failures_have_distinct_fail_closed_statuses() -> None:
    report = _base_report()
    report["boundary"]["neutral_intervention_scope_exact"] = False
    assert assess_seed(report)["status"] == "INVALID_INTERVENTION_SCOPE"

    report = _base_report()
    report["boundary"]["future_learning_enabled_both_branches"] = False
    assert assess_seed(report)["status"] == "INVALID_FUTURE_LEARNING_DISABLED"

    report = _base_report()
    report["boundary"]["write_rows"] = [{"owner_key": "2:22"}]
    assert assess_seed(report)["status"] == "INVALID_TREATMENT_WRITE_SET_MISMATCH"


def test_frozen_tick_metadata_is_enforced() -> None:
    report = _base_report()
    report["source_ticks_recorded"] = 129
    with pytest.raises(ValueError, match="source search tick count"):
        assess_seed(report)

    report = _base_report()
    report["branch_followup_ticks_recorded"] = BRANCH_FOLLOWUP_TICKS - 1
    with pytest.raises(ValueError, match="branch followup metadata"):
        assess_seed(report)

def test_canonical_intent_comparison_excludes_resolution_fields() -> None:
    a = _branch("same", [_intent(1, 11, action=1)], [_owner(1, 11)], resolution_success=True)
    b = _branch("same", [_intent(1, 11, action=1)], [_owner(1, 11)], resolution_success=False)
    assert differing_intent_owners(a, b) == ()


class _FakeCloseOwner:
    def __init__(self, marker: Path, *, fail: bool = False) -> None:
        self.marker = marker
        self.fail = fail
        self.close_count = 0

    def close(self) -> None:
        self.close_count += 1
        self.marker.parent.mkdir(parents=True, exist_ok=True)
        self.marker.write_text(f"closed={self.close_count}\n", encoding="utf-8")
        if self.fail:
            raise RuntimeError("synthetic close failure")


class _FakeSimulation:
    def __init__(self, root: Path, name: str, *, fail_metrics: bool = False) -> None:
        self.knowledge = _FakeCloseOwner(root / name / "knowledge.closed")
        self.evolution_progress = _FakeCloseOwner(root / name / "evolution.closed")
        self.metrics = _FakeCloseOwner(root / name / "metrics.closed", fail=fail_metrics)


def test_finalize_closes_all_writers_before_atomic_rename(tmp_path: Path) -> None:
    partial = tmp_path / "_partial_seed_1"; final = tmp_path / "seed_1"; partial.mkdir()
    sims = (_FakeSimulation(partial, "source"), _FakeSimulation(partial, "learned"), _FakeSimulation(partial, "neutral"))
    finalize_seed_directory(partial=partial, final=final, simulations=sims)
    assert not partial.exists() and final.is_dir()
    for sim, name in zip(sims, ("source", "learned", "neutral"), strict=True):
        assert sim.knowledge.close_count == sim.evolution_progress.close_count == sim.metrics.close_count == 1
        assert (final / name / "metrics.closed").read_text(encoding="utf-8") == "closed=1\n"


def test_finalize_close_failure_keeps_partial_and_forbids_final(tmp_path: Path) -> None:
    partial = tmp_path / "_partial_seed_2"; final = tmp_path / "seed_2"; partial.mkdir()
    first = _FakeSimulation(partial, "source", fail_metrics=True); second = _FakeSimulation(partial, "learned")
    with pytest.raises(RuntimeError, match="synthetic close failure"):
        finalize_seed_directory(partial=partial, final=final, simulations=(first, second))
    assert partial.is_dir() and not final.exists()
    assert first.metrics.close_count == 1
    assert second.knowledge.close_count == second.evolution_progress.close_count == second.metrics.close_count == 1


def test_finalize_fails_closed_on_missing_partial_or_existing_final(tmp_path: Path) -> None:
    missing = tmp_path / "_partial_seed_3"; final = tmp_path / "seed_3"
    with pytest.raises(FileNotFoundError):
        finalize_seed_directory(partial=missing, final=final, simulations=())
    partial = tmp_path / "_partial_seed_4"; partial.mkdir(); final.mkdir()
    with pytest.raises(FileExistsError):
        finalize_seed_directory(partial=partial, final=final, simulations=())
    assert partial.is_dir() and final.is_dir()


class _FakeWriteSimulation:
    def __init__(self) -> None:
        self.subject_vm = SimpleNamespace(
            storage=_FakeStorage(),
            feedback_plasticity_accounting=SimpleNamespace(
                updated_nodes=0,
                updated_edges=0,
                total_applied_l1_delta=0.0,
            ),
            # The v2 bug depended on this transient field. v4 retains the v3 rule and must ignore it.
            last_feedback_plasticity_batch=None,
        )


def test_tick_cumulative_detector_finds_persistent_write_when_last_batch_was_overwritten() -> None:
    sim = _FakeWriteSimulation()
    pre = _pre_learned_snapshot(sim)
    accounting_before = _feedback_plasticity_accounting_snapshot(sim)
    sim.subject_vm.storage.node_learned_bias_delta[0, 0] += np.float32(0.125)
    sim.subject_vm.feedback_plasticity_accounting.updated_nodes = 1
    sim.subject_vm.feedback_plasticity_accounting.total_applied_l1_delta = 0.125
    owners, delta = detect_first_write_owners(sim, pre, accounting_before)
    assert sim.subject_vm.last_feedback_plasticity_batch is None
    assert owners is not None and [x["owner_key"] for x in owners] == ["1:11"]
    assert owners[0]["updated_nodes"] == 1 and owners[0]["updated_edges"] == 0
    assert delta == {"updated_nodes": 1, "updated_edges": 0, "applied_l1_delta": 0.125, "write_occurred": True}


def test_tick_cumulative_detector_does_not_infer_write_from_unaccounted_state_change() -> None:
    sim = _FakeWriteSimulation()
    pre = _pre_learned_snapshot(sim)
    accounting_before = _feedback_plasticity_accounting_snapshot(sim)
    sim.subject_vm.storage.edge_learned_forward_gate_delta[0, 0] += np.float32(0.25)
    owners, delta = detect_first_write_owners(sim, pre, accounting_before)
    assert owners is None
    assert delta["write_occurred"] is False


def test_tick_cumulative_detector_fails_closed_when_accounting_write_has_no_recoverable_owner() -> None:
    sim = _FakeWriteSimulation()
    pre = _pre_learned_snapshot(sim)
    accounting_before = _feedback_plasticity_accounting_snapshot(sim)
    sim.subject_vm.feedback_plasticity_accounting.updated_edges = 1
    sim.subject_vm.feedback_plasticity_accounting.total_applied_l1_delta = 0.2
    with pytest.raises(RuntimeError, match="without recoverable pre-existing stable learned owner"):
        detect_first_write_owners(sim, pre, accounting_before)


def test_tick_cumulative_detector_rejects_regressing_accounting() -> None:
    sim = _FakeWriteSimulation()
    sim.subject_vm.feedback_plasticity_accounting.updated_nodes = 2
    sim.subject_vm.feedback_plasticity_accounting.total_applied_l1_delta = 0.5
    pre = _pre_learned_snapshot(sim)
    accounting_before = _feedback_plasticity_accounting_snapshot(sim)
    sim.subject_vm.feedback_plasticity_accounting.updated_nodes = 1
    with pytest.raises(RuntimeError, match="accounting regressed"):
        detect_first_write_owners(sim, pre, accounting_before)

class _FakeArrayBackend:
    @staticmethod
    def to_numpy(value):
        return np.asarray(value)


def _fake_preintent_world() -> SimpleNamespace:
    entities = SimpleNamespace()
    for index, name in enumerate(PREINTENT_ENTITY_ARRAY_FIELDS, start=1):
        setattr(entities, name, np.asarray([float(index)], dtype=np.float32))
    entities.resource_store = np.asarray([[1.0, 2.0, 3.0, 4.0]], dtype=np.float32)
    entities.next_entity_id = np.uint64(2)
    entities.free_slots = [3, 2]
    entities.free_slot_version = 4
    # Explicit cognitive/controller state that the physical projection must ignore.
    entities.memory = np.asarray([[0.1, 0.2, 0.3, 0.4]], dtype=np.float32)
    entities.working_memory_q = np.asarray([[1, 2]], dtype=np.int16)
    entities.working_memory_previous_observation_q = np.asarray([[3, 4, 5, 6]], dtype=np.int16)

    social = SimpleNamespace()
    for index, name in enumerate(PREINTENT_SOCIAL_ARRAY_FIELDS, start=1):
        setattr(social, name, np.asarray([float(index)], dtype=np.float32))
    social.group_labels_dirty = True
    social.last_group_update_tick = 7
    social.next_group_decay_due_tick = 9
    social.last_group_update_reason = "synthetic"
    social.last_group_dirty_reason = "synthetic"

    return SimpleNamespace(
        tick=5,
        entities=entities,
        environment=SimpleNamespace(resources=np.asarray([1.0, 2.0], dtype=np.float32)),
        information=SimpleNamespace(pending=np.asarray([0.25], dtype=np.float32)),
        signal_scheduler=SimpleNamespace(pending=[("message", 3)]),
        spatial=SimpleNamespace(
            grid_x=2, grid_y=2, width=1.0, height=1.0, periodic=True,
            backend=_FakeArrayBackend(),
            sorted_entity_indices=np.asarray([0], dtype=np.int32),
            cell_starts=np.asarray([0, 1, 1, 1], dtype=np.int64),
            cell_sizes=np.asarray([1, 0, 0, 0], dtype=np.int32),
            entity_cells=np.asarray([0], dtype=np.int32),
        ),
        social=social,
        subjects=SimpleNamespace(version=1, nodes={1: "body"}),
        subject_vm=SimpleNamespace(latent="learned"),
        last_policy_decision=SimpleNamespace(logits=np.asarray([[1.0]], dtype=np.float32)),
        last_knowledge_policy_plan=SimpleNamespace(tick=5),
        local_stress_diagnostics=SimpleNamespace(counter=1),
    )


def test_preintent_projection_is_positive_allowlist_not_full_checkpoint_subtraction() -> None:
    source = inspect.getsource(preintent_world_body_projection)
    assert "_full_checkpoint_state" not in source
    assert "state.pop" not in source
    assert tuple(PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS) == ("memory", "working_memory_q", "working_memory_previous_observation_q")
    assert set(PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS).isdisjoint(PREINTENT_ENTITY_ARRAY_FIELDS)
    projection = preintent_world_body_projection(_fake_preintent_world())
    assert projection["schema"] == PREINTENT_PROJECTION_SCHEMA
    assert set(projection) == {"schema", *PREINTENT_TOP_LEVEL_OWNERS}
    assert set(projection["entities"]) == set(PREINTENT_ENTITY_ARRAY_FIELDS) | set(PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS) | set(PREINTENT_ENTITY_SCALAR_FIELDS)
    assert set(projection["spatial"]) == set(PREINTENT_SPATIAL_FIELDS)
    assert set(projection["social"]) == set(PREINTENT_SOCIAL_ARRAY_FIELDS) | set(PREINTENT_SOCIAL_SCALAR_FIELDS)


def test_preintent_projection_ignores_subjectvm_policy_and_entity_cognitive_memory() -> None:
    sim = _fake_preintent_world()
    before = _preintent_world_body_sha(sim)
    sim.subject_vm.latent = "neutral"
    sim.last_policy_decision.logits[0, 0] = np.float32(99.0)
    sim.last_knowledge_policy_plan.tick = 999
    sim.local_stress_diagnostics.counter = 999
    sim.entities.memory[:] = np.float32(9.0)
    sim.entities.working_memory_q[:] = np.int16(9)
    sim.entities.working_memory_previous_observation_q[:] = np.int16(9)
    assert _preintent_world_body_sha(sim) == before


def test_preintent_projection_detects_entity_and_environment_physical_changes() -> None:
    sim = _fake_preintent_world()
    base = _preintent_world_body_sha(sim)
    sim.entities.energy[0] += np.float32(0.5)
    assert _preintent_world_body_sha(sim) != base
    sim = _fake_preintent_world()
    base = _preintent_world_body_sha(sim)
    sim.environment.resources[0] += np.float32(0.5)
    assert _preintent_world_body_sha(sim) != base


def test_preintent_projection_detects_social_and_subject_identity_changes() -> None:
    sim = _fake_preintent_world()
    base = _preintent_world_body_sha(sim)
    sim.social.trust[0] += np.float32(0.5)
    assert _preintent_world_body_sha(sim) != base
    sim = _fake_preintent_world()
    base = _preintent_world_body_sha(sim)
    sim.subjects.version += 1
    assert _preintent_world_body_sha(sim) != base
