from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY))
from contract import (
    ASSIGNMENTS, BLOCKS, BRANCH_SCHEMA, CELLS, D, IDENTIFIED_LABEL, MEDIATION_PAIR_SAMPLE_SEEDS,
    PANEL_TICKS, STRUCTURE_PANELS, SUCCESS_LABEL, aligned_nonzero, assemble_panel, assess_block,
    assess_branch, mediation_pair_ordinals, mediation_pairs, sign, structure_pairs,
)


def _intent(entity: int = 1, subject: int = 11, action: int = 0) -> dict:
    return {"entity_id": entity, "subject_id": subject, "intent_id": 7, "final_action": action, "controller_kind": 1, "target_index": -1, "target_entity_id": 0, "direction_x": 0, "direction_y": 0, "argument_coordinates": None, "argument_values": None}


def _owner(entity: int = 1, subject: int = 11, accepted: bool = False, energy: float = 10.0) -> dict:
    return {"entity_id": entity, "subject_id": subject, "lineage_id": 5, "generation": 1, "pre_energy": energy, "pre_fertility": 1.0, "reproduction_requirement": 4.0, "reproduction_eligible": True, "reproduction_probability": 0.25, "post_energy": energy, "post_fertility": 1.0, "accepted_reproduction": accepted}


def _identified_branch(pair_ordinal: int, structures: tuple[int, int], side: int, learned_accepts: bool = True) -> dict:
    orientation = 1 if side == structures[0] else -1
    neutral_accepts = not learned_accepts
    return {
        "schema": BRANCH_SCHEMA, "pair_ordinal": pair_ordinal, "structures": list(structures), "structure_side": side, "side_orientation": orientation,
        "raw_status": "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN", "anchor_tick": 20,
        "boundary": {
            "treated_owner_keys": ["1:11"], "treated_owner_count": 1,
            "write_rows": [{"owner_key": "1:11", "entity_id": 1, "subject_id": 11, "generation": 1, "treatment_structure_index": side, "current_structure_index": side}],
            "neutral_clone_exact_before_intervention": True, "neutral_intervention_scope_exact": True,
            "neutral_masked_post_intervention_matches_source": True, "future_learning_enabled_both_branches": True,
            "owner_generation_requirement": 1, "structure_identity_exact": True,
        },
        "branch_records": [{
            "record_index": 0, "world_tick": 21,
            "learned": {"pre_world_body_sha256": "same", "canonical_intents": [_intent(action=1)], "owners": [_owner(accepted=learned_accepts)]},
            "neutral": {"pre_world_body_sha256": "same", "canonical_intents": [_intent(action=2)], "owners": [_owner(accepted=neutral_accepts)]},
        }],
    }


def _censor_branch(pair_ordinal: int, structures: tuple[int, int], side: int) -> dict:
    return {"schema": BRANCH_SCHEMA, "pair_ordinal": pair_ordinal, "structures": list(structures), "structure_side": side, "side_orientation": 1 if side == structures[0] else -1, "raw_status": "CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY", "anchor_tick": None, "branch_records": []}


def _arm(block: dict, assignment: str, cell: str, *, support_pair: int | None = None, support_cohort: bool = False) -> dict:
    panel = block["panel"]
    counts = {}
    if support_pair is not None:
        s1, s2 = structure_pairs()[support_pair]
        if cell == "H1":
            counts = {str(s1): 2, str(s2): 0}
        else:
            counts = {str(s1): 1, str(s2): 1}
    branches = []
    if cell == "H1":
        for pi, pair in zip(mediation_pair_ordinals(panel), mediation_pairs(panel), strict=True):
            for side in pair:
                if support_cohort and pi == support_pair and assignment == "A" and side == pair[0]:
                    branches.append(_identified_branch(pi, pair, side, learned_accepts=True))
                else:
                    branches.append(_censor_branch(pi, pair, side))
    return {
        "block_id": block["id"], "panel": panel, "cohort": block["cohort"], "world_seed": block["world_seed"],
        "assignment_seed": block["assignment_seed"], "replacement_seed": block["replacement_seed"], "structure_seed": STRUCTURE_PANELS[panel],
        "assignment": assignment, "cell": cell, "ticks_recorded": PANEL_TICKS,
        "world_identity_sha256": f"world-{block['id']}", "structure_panel_sha256": f"panel-{panel}",
        "treatment_structure_index_by_lineage": {"1": 0}, "reciprocal_assignment_integrity": True,
        "descendant_parent_births_by_treatment_structure_index": counts,
        "parent_child_identity_all": True, "newborn_acquired_delta_zero_all": True, "inherit_structure_on_birth": True,
        "parent_copy_pre_replacement_all": True, "neutral_replacement_count": 1 if cell == "H0" else 0, "birth_count": 1,
        "neutral_replacement_parent_identity_different_all": True, "neutral_replacement_source_panel_all": True,
        "neutral_replacement_nonstructural_unchanged_all": True, "neutral_replacement_before_next_activation_all": True,
        "observer_lineage_or_structure_feedback": False, "designer_fitness_or_reward": False,
        "mediation_branches": branches,
    }


def test_fresh_geometry_and_pair_sampling_are_deterministic() -> None:
    assert STRUCTURE_PANELS == {"P1": 90101, "P2": 90102}
    assert MEDIATION_PAIR_SAMPLE_SEEDS == {"P1": 90051, "P2": 90052}
    assert len(BLOCKS) == 8 and len(ASSIGNMENTS) == 2 and CELLS == ("H1", "H0")
    assert mediation_pair_ordinals("P1") == [7, 9]
    assert mediation_pairs("P1") == [(14, 15), (18, 19)]
    assert mediation_pair_ordinals("P2") == [0, 8]
    assert mediation_pairs("P2") == [(0, 1), (16, 17)]
    for panel in STRUCTURE_PANELS:
        assert len(set(mediation_pair_ordinals(panel))) == 2


def test_primary_contrast_zero_denominator_and_alignment() -> None:
    assert D(0, 0) == 0.0 and D(2, 0) == 1.0 and D(0, 2) == -1.0
    assert sign(0.0) == 0 and sign(0.1) == 1 and sign(-0.1) == -1
    assert aligned_nonzero(0.2, 1.0) is True
    assert aligned_nonzero(-0.2, 1.0) is False


def test_branch_censor_is_valid_and_never_evaluable() -> None:
    pair = (2, 3)
    row = assess_branch(_censor_branch(1, pair, 2))
    assert row["valid"] is True and row["evaluable"] is False and row["identified"] is False


def test_branch_identifies_same_owner_and_structure_oriented_positive_S1() -> None:
    row = assess_branch(_identified_branch(1, (2, 3), 2, learned_accepts=True))
    assert row["valid"] is True and row["identified"] is True and row["status"] == IDENTIFIED_LABEL
    assert row["witnesses"][0]["structure_oriented_M"] == 1


def test_branch_identifies_structure_oriented_positive_S2_with_opposite_raw_direction() -> None:
    row = assess_branch(_identified_branch(1, (2, 3), 3, learned_accepts=False))
    assert row["identified"] is True
    assert row["witnesses"][0]["branch_B4_direction"] == -1
    assert row["witnesses"][0]["structure_oriented_M"] == 1


def test_branch_wrong_anchor_structure_fails_closed() -> None:
    raw = _identified_branch(1, (2, 3), 2)
    raw["boundary"]["write_rows"][0]["current_structure_index"] = 3
    row = assess_branch(raw)
    assert row["valid"] is False and row["status"] == "INVALID_ANCHOR_SCOPE"


def test_branch_first_divergence_outside_treated_owner_fails_closed() -> None:
    raw = _identified_branch(1, (2, 3), 2)
    raw["branch_records"][0]["learned"]["canonical_intents"] = [_intent(entity=9, subject=99, action=1)]
    raw["branch_records"][0]["neutral"]["canonical_intents"] = [_intent(entity=9, subject=99, action=2)]
    row = assess_branch(raw)
    assert row["valid"] is False and row["status"] == "FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH"


def test_branch_preintent_projection_mismatch_fails_closed() -> None:
    raw = _identified_branch(1, (2, 3), 2)
    raw["branch_records"][0]["neutral"]["pre_world_body_sha256"] = "different"
    row = assess_branch(raw)
    assert row["valid"] is False and row["status"] == "INVALID_PREINTENT_WORLD_DIVERGENCE"


def test_block_keeps_primary_with_mediation_censors() -> None:
    block = BLOCKS[0]
    pi = mediation_pair_ordinals(block["panel"])[0]
    reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=False) for a in ASSIGNMENTS for c in CELLS}
    assessed = assess_block(reports, block["id"])
    pair = assessed["pair_results"][pi]
    assert assessed["integrity_ok"] is True and assessed["invalid_branch_count"] == 0
    assert pair["C_H1"] == 1.0 and pair["C_H0"] == 0.0
    assert all(not x["evaluable"] for x in pair["mediation_branches"])


def test_full_synthetic_panel_identifies_same_selected_pair_per_panel() -> None:
    blocks = []
    for block in BLOCKS:
        pi = mediation_pair_ordinals(block["panel"])[0]
        support = block["id"].endswith("A1") or block["id"].endswith("B1")
        reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=support) for a in ASSIGNMENTS for c in CELLS}
        blocks.append(assess_block(reports, block["id"]))
    panel = assemble_panel(blocks)
    assert panel["status"] == SUCCESS_LABEL
    assert panel["selection_qualification"] is True and panel["identified_pair_count"] == 2
    assert panel["all_predeclared_blocks_used"] is True and panel["mediation_opportunity_primary_censor"] is False


def test_wrong_structure_oriented_branch_direction_does_not_support_pair() -> None:
    blocks = []
    for block in BLOCKS:
        pi = mediation_pair_ordinals(block["panel"])[0]
        reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=False) for a in ASSIGNMENTS for c in CELLS}
        if block["id"].endswith("A1") or block["id"].endswith("B1"):
            pair = mediation_pairs(block["panel"])[0]; s1 = pair[0]
            reports[("A", "H1")]["mediation_branches"] = [
                _identified_branch(pi, pair, s1, learned_accepts=False) if int(x["pair_ordinal"]) == pi and int(x["structure_side"]) == s1 else x
                for x in reports[("A", "H1")]["mediation_branches"]
            ]
        blocks.append(assess_block(reports, block["id"]))
    panel = assemble_panel(blocks)
    assert panel["selection_qualification"] is False


def test_any_mechanical_branch_invalidity_fails_panel_closed() -> None:
    blocks = []
    for block in BLOCKS:
        pi = mediation_pair_ordinals(block["panel"])[0]
        reports = {(a, c): _arm(block, a, c, support_pair=pi, support_cohort=True) for a in ASSIGNMENTS for c in CELLS}
        if block["id"] == "P1A1":
            raw = reports[("A", "H1")]["mediation_branches"][0]
            raw["boundary"]["neutral_clone_exact_before_intervention"] = False
        blocks.append(assess_block(reports, block["id"]))
    panel = assemble_panel(blocks)
    assert panel["status"] == "INVALID_FAIL_CLOSED" and panel["selection_qualification"] is False
    assert panel["invalid_branch_count"] == 1


def test_runner_worker_contract_without_execution() -> None:
    spec = importlib.util.spec_from_file_location("integrated_panel", STUDY / "run_panel.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    assert len(module.jobs()) == 32
    assert module.resolve_max_workers(16, 32) == 16
    assert 1 <= module.resolve_max_workers(0, 32) <= 16
    try:
        module.resolve_max_workers(8, 32)
    except ValueError:
        pass
    else:
        raise AssertionError("max-workers=8 must be rejected")


def test_source_declares_positive_allowlist_and_forbids_full_checkpoint_subtraction() -> None:
    source = (STUDY / "run_probe.py").read_text(encoding="utf-8")
    assert "def preintent_world_body_projection" in source
    assert "PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS" in source
    assert "last_feedback_plasticity_batch" not in source
    projection_body = source.split("def preintent_world_body_projection", 1)[1].split("def _preintent_world_body_sha", 1)[0]
    assert "_full_checkpoint_state" not in projection_body


def test_prereg_contract_contains_no_simulation_call() -> None:
    source = (STUDY / "contract.py").read_text(encoding="utf-8")
    assert "Simulation(" not in source


def test_finalization_closes_all_writers_before_atomic_publish(tmp_path: Path) -> None:
    spec = importlib.util.spec_from_file_location("integrated_probe", STUDY / "run_probe.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    partial = tmp_path / "_partial_arm"; final = tmp_path / "arm"; partial.mkdir()
    events = []
    class Owner:
        def __init__(self, name: str): self.name = name
        def close(self):
            assert partial.is_dir() and not final.exists()
            events.append(self.name)
    class Sim:
        def __init__(self):
            self.knowledge = Owner("knowledge"); self.evolution_progress = Owner("evolution"); self.metrics = Owner("metrics")
    sims = (Sim(), Sim())
    module.finalize_arm_directory(partial=partial, final=final, simulations=sims)
    assert final.is_dir() and not partial.exists()
    assert events == ["knowledge", "evolution", "metrics", "knowledge", "evolution", "metrics"]


def test_returned_batch_aggregate_must_match_whole_tick_accounting() -> None:
    spec = importlib.util.spec_from_file_location("integrated_probe_coverage", STUDY / "run_probe.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    delta = {"updated_nodes": 2, "updated_edges": 1, "applied_l1_delta": 0.75, "write_occurred": True}
    batch = {"updated_nodes": 2, "updated_edges": 1, "applied_l1_delta": 0.75, "write_occurred": True}
    assert module.batch_accounting_coverage_exact(delta, batch) is True
    batch["updated_nodes"] = 3
    assert module.batch_accounting_coverage_exact(delta, batch) is False


def _load_probe(name: str = "integrated_probe_capture"):
    spec = importlib.util.spec_from_file_location(name, STUDY / "run_probe.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


class _FakeStorage:
    def __init__(self) -> None:
        self.entity_capacity = 2
        self.occupied = np.array([True, True], dtype=bool)
        self.owner_entity_id = np.array([101, 102], dtype=np.uint64)
        self.owner_subject_id = np.array([1001, 1002], dtype=np.uint64)
        self.node_learned_bias_delta = np.zeros((2, 2), dtype=np.float32)
        self.edge_learned_forward_gate_delta = np.zeros((2, 2), dtype=np.float32)
        self.structure = np.array([[1, 2], [3, 4]], dtype=np.int16)

    def structural_array_names(self):
        return ("structure",)


class _FakeEntities:
    def __init__(self) -> None:
        self.alive = np.array([True, True], dtype=bool)
        self.entity_id = np.array([101, 102], dtype=np.uint64)
        self.primary_subject_id = np.array([1001, 1002], dtype=np.uint64)
        self.lineage_id = np.array([11, 12], dtype=np.uint64)
        self.generation = np.array([1, 2], dtype=np.int32)


class _FakeAccounting:
    def __init__(self) -> None:
        self.updated_nodes = 0
        self.updated_edges = 0
        self.total_applied_l1_delta = 0.0


class _FakeSim:
    def __init__(self, module, *, death_after_write: bool = False, internal_batch: bool = False, row_mismatch: bool = False, owner_drift: bool = False, count_mismatch: bool = False, l1_mismatch: bool = False, quantized_nonpersistent: bool = False, persistent_exceeds_batch: bool = False, accounting_mismatch: bool = False, raise_original: bool = False) -> None:
        self.module = module
        self.entities = _FakeEntities()
        self.subject_vm = SimpleNamespace(storage=_FakeStorage(), feedback_plasticity_accounting=_FakeAccounting())
        self.tick = 0
        self.death_after_write = death_after_write
        self.internal_batch = internal_batch
        self.row_mismatch = row_mismatch
        self.owner_drift = owner_drift
        self.count_mismatch = count_mismatch
        self.l1_mismatch = l1_mismatch
        self.quantized_nonpersistent = quantized_nonpersistent
        self.persistent_exceeds_batch = persistent_exceeds_batch
        self.accounting_mismatch = accounting_mismatch
        self.raise_original = raise_original

    def original_execute(self, storage, *args, **kwargs):
        if self.raise_original:
            raise RuntimeError("synthetic original failure")
        rows = np.asarray(kwargs["rows"], dtype=np.int32)
        enabled = bool(kwargs["enable_feedback_plasticity_writes"])
        if not enabled:
            batch = None
            if self.internal_batch:
                batch = SimpleNamespace(rows=rows.copy(), updated_nodes=np.zeros(rows.size, dtype=np.uint32), updated_edges=np.zeros(rows.size, dtype=np.uint32), applied_l1_delta=np.zeros(rows.size, dtype=np.float32))
            return SimpleNamespace(feedback_plasticity=batch)
        if not self.quantized_nonpersistent:
            storage.node_learned_bias_delta[0, 0] = np.float32(0.5)
        if self.owner_drift:
            storage.owner_entity_id[0] = np.uint64(999)
        batch_rows = np.array([1, 0], dtype=np.int32) if self.row_mismatch else rows.copy()
        first_nodes = 0 if self.persistent_exceeds_batch else (2 if self.count_mismatch else 1)
        nodes = np.array([first_nodes, 0], dtype=np.uint32)
        first_l1 = 1e-8 if self.quantized_nonpersistent else (0.75 if self.l1_mismatch else 0.5)
        l1 = np.array([first_l1, 0.0], dtype=np.float32)
        batch = SimpleNamespace(rows=batch_rows, updated_nodes=nodes, updated_edges=np.zeros(2, dtype=np.uint32), applied_l1_delta=l1)
        return SimpleNamespace(feedback_plasticity=batch)

    def step(self) -> None:
        rows = np.array([0, 1], dtype=np.int32)
        result = self.module.subject_vm_runtime_module.execute_activation(
            self.subject_vm.storage,
            rows=rows,
            enable_feedback_plasticity_writes=True,
        )
        batch = result.feedback_plasticity
        self.subject_vm.feedback_plasticity_accounting.updated_nodes += int(np.sum(batch.updated_nodes, dtype=np.int64))
        self.subject_vm.feedback_plasticity_accounting.updated_edges += int(np.sum(batch.updated_edges, dtype=np.int64))
        self.subject_vm.feedback_plasticity_accounting.total_applied_l1_delta += float(np.sum(batch.applied_l1_delta, dtype=np.float64))
        if self.accounting_mismatch:
            self.subject_vm.feedback_plasticity_accounting.updated_nodes += 1
        self.module.subject_vm_runtime_module.execute_activation(
            self.subject_vm.storage,
            rows=np.array([0], dtype=np.int32),
            enable_feedback_plasticity_writes=False,
        )
        if self.death_after_write:
            self.subject_vm.storage.occupied[0] = False
            self.entities.alive[0] = False
        self.tick += 1


def _run_fake_capture(sim: _FakeSim):
    module = sim.module
    original_runtime_execute = module.subject_vm_runtime_module.execute_activation
    module.subject_vm_runtime_module.execute_activation = sim.original_execute
    try:
        panel_hashes = [module._hash_row(sim.subject_vm.storage, 0), module._hash_row(sim.subject_vm.storage, 1)]
        return module.step_with_predeath_write_capture(
            sim,
            current_index_by_entity={101: 0, 102: 1},
            treatment_by_lineage={"11": 0, "12": 1},
            panel_hashes=panel_hashes,
        )
    finally:
        module.subject_vm_runtime_module.execute_activation = original_runtime_execute


def test_predeath_capture_records_ordinary_writer_and_exact_metadata() -> None:
    module = _load_probe("integrated_probe_capture_survive")
    sim = _FakeSim(module)
    writers, delta, info = _run_fake_capture(sim)
    assert delta["updated_nodes"] == 1 and delta["updated_edges"] == 0
    assert len(writers) == 1 and writers[0]["owner_key"] == "101:1001"
    assert writers[0]["generation"] == 1 and writers[0]["lineage_id"] == 11
    assert writers[0]["treatment_structure_index"] == 0 and writers[0]["current_structure_index"] == 0
    assert writers[0]["structure_identity_exact_at_write"] is True
    assert info["ordinary_activation_calls"] == 1 and info["internal_microstep_calls"] == 1
    assert info["captured_persistent_writer_count"] == 1 and info["quantized_nonpersistent_update_count"] == 0


def test_predeath_capture_retains_writer_after_same_tick_death_and_detects_nonbranchable() -> None:
    module = _load_probe("integrated_probe_capture_death")
    sim = _FakeSim(module, death_after_write=True)
    writers, delta, _ = _run_fake_capture(sim)
    assert delta["write_occurred"] is True and [x["owner_key"] for x in writers] == ["101:1001"]
    assert module._all_written_owners_branchable(sim, writers) is False


def test_internal_microstep_feedback_batch_fails_closed() -> None:
    module = _load_probe("integrated_probe_capture_internal")
    sim = _FakeSim(module, internal_batch=True)
    with pytest.raises(RuntimeError, match="internal microstep unexpectedly produced"):
        _run_fake_capture(sim)


def test_capture_batch_row_mismatch_fails_closed() -> None:
    module = _load_probe("integrated_probe_capture_rows")
    sim = _FakeSim(module, row_mismatch=True)
    with pytest.raises(RuntimeError, match="batch rows drifted"):
        _run_fake_capture(sim)


def test_capture_owner_drift_inside_execute_fails_closed() -> None:
    module = _load_probe("integrated_probe_capture_owner")
    sim = _FakeSim(module, owner_drift=True)
    with pytest.raises(RuntimeError, match="owner row changed"):
        _run_fake_capture(sim)


def test_capture_allows_batch_surplus_over_persistent_float32_changes() -> None:
    module = _load_probe("integrated_probe_capture_counts")
    writers, delta, info = _run_fake_capture(_FakeSim(module, count_mismatch=True, l1_mismatch=True))
    assert len(writers) == 1 and writers[0]["updated_nodes"] == 1
    assert writers[0]["batch_updated_nodes"] == 2 and writers[0]["batch_applied_l1_delta"] == pytest.approx(0.75)
    assert delta["updated_nodes"] == 2 and info["ordinary_batch_aggregate"]["updated_nodes"] == 2


def test_batch_positive_bitwise_nonpersistent_update_is_not_a_persistent_writer() -> None:
    module = _load_probe("integrated_probe_capture_quantized")
    writers, delta, info = _run_fake_capture(_FakeSim(module, quantized_nonpersistent=True))
    assert writers == [] and delta["write_occurred"] is True
    assert info["captured_persistent_writer_count"] == 0
    assert info["quantized_nonpersistent_update_count"] == 1
    assert info["quantized_nonpersistent_updates"][0]["status"] == "QUANTIZED_NONPERSISTENT_UPDATE"


def test_persistent_change_exceeding_batch_count_fails_closed() -> None:
    module = _load_probe("integrated_probe_capture_persistent_exceeds")
    with pytest.raises(RuntimeError, match="persistent learned-array changes exceed"):
        _run_fake_capture(_FakeSim(module, persistent_exceeds_batch=True))


def test_whole_tick_accounting_mismatch_fails_closed() -> None:
    module = _load_probe("integrated_probe_capture_accounting")
    sim = _FakeSim(module, accounting_mismatch=True)
    with pytest.raises(RuntimeError, match="whole-tick cumulative"):
        _run_fake_capture(sim)


def test_source_uses_persistent_first_write_and_never_consumes_quantized_noop() -> None:
    source = (STUDY / "run_probe.py").read_text(encoding="utf-8")
    assert "owner_ever_persistently_written" in source
    assert "QUANTIZED_NONPERSISTENT_UPDATE" in source
    assert "owner_ever_written: set[str]" not in source
    assert "actual_nodes != int(nodes[i])" not in source
    assert "batch L1 does not match learned-array changes" not in source


def test_capture_wrapper_is_restored_when_original_raises() -> None:
    module = _load_probe("integrated_probe_capture_restore")
    sim = _FakeSim(module, raise_original=True)
    sentinel = sim.original_execute
    previous = module.subject_vm_runtime_module.execute_activation
    module.subject_vm_runtime_module.execute_activation = sentinel
    try:
        with pytest.raises(RuntimeError, match="synthetic original failure"):
            module.step_with_predeath_write_capture(
                sim,
                current_index_by_entity={101: 0, 102: 1},
                treatment_by_lineage={"11": 0, "12": 1},
                panel_hashes=[module._hash_row(sim.subject_vm.storage, 0), module._hash_row(sim.subject_vm.storage, 1)],
            )
        assert module.subject_vm_runtime_module.execute_activation is sentinel
    finally:
        module.subject_vm_runtime_module.execute_activation = previous
