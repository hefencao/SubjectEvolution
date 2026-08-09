from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config
from se.env.object_custody import ObjectCustodyMode
from se.runtime.sim import Simulation
from se.subject_vm.attribution_episode import (
    ATTRIBUTION_CONTROL_MODES,
    SubjectVMAttributionEpisodeLedger,
)
from se.subject_vm.thought_event import (
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventArena,
)

ROOT = Path(__file__).resolve().parents[1]
ENV_E3 = ROOT / "configs/mvp_short_object_custody_contested_access_v1.json"
THOUGHT = ROOT / "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"


def _small_env(tmp_path: Path) -> Simulation:
    cfg = load_config(ENV_E3)
    cfg = replace(cfg, world=replace(cfg.world, initial_entities=32, max_entities=64), run=replace(cfg.run, ticks=4))
    return Simulation(cfg, tmp_path, backend="cpu")


def test_sg11a_controls_only_change_candidate_eligibility_or_history_mapping() -> None:
    for mode in ATTRIBUTION_CONTROL_MODES:
        ledger = SubjectVMAttributionEpisodeLedger(entity_capacity=4, capacity_per_subject=4, consequence_width=3)
        record = ledger.register(
            row=0, episode_id=11, consequence_tick=9, early_event_id=101, late_event_id=202,
            objective_consequence=np.asarray([-1.0, -0.25, 0.0], dtype=np.float32),
            control_mode=mode,
        )
        assert np.array_equal(record.objective_consequence, [-1.0, -0.25, 0.0])
        assert ledger.audit_payload()["credit_assignment_enabled"] is False
        assert ledger.audit_payload()["live_write_enabled"] is False
        if mode == "early-locus-eligibility-cut":
            assert not record.early_eligible and record.late_eligible
        elif mode == "late-locus-eligibility-cut":
            assert record.early_eligible and not record.late_eligible
        elif mode == "historical-parent-shuffle":
            assert (record.early_event_id, record.late_event_id) == (202, 101)
        elif mode == "zero-content-no-recall":
            assert not record.early_eligible and not record.late_eligible
        elif mode == "plasticity-disabled":
            assert not record.plasticity_enabled
        else:
            assert record.early_eligible and record.late_eligible and record.plasticity_enabled


def test_sg11a_snapshot_clone_is_exact_and_independent() -> None:
    ledger = SubjectVMAttributionEpisodeLedger(entity_capacity=3, capacity_per_subject=2, consequence_width=4)
    ledger.register(
        row=1, episode_id=7, consequence_tick=12, early_event_id=31, late_event_id=47,
        objective_consequence=np.asarray([0.0, -1.0, 0.5, 0.25], dtype=np.float32),
        control_mode="intact",
    )
    restored = SubjectVMAttributionEpisodeLedger.from_snapshot(ledger.snapshot_state())
    clone = ledger.clone()
    for name in ledger.snapshot_state()["arrays"]:
        assert np.array_equal(getattr(restored, name), getattr(ledger, name))
        assert np.array_equal(getattr(clone, name), getattr(ledger, name))
    clone.objective_consequence[1, 0, 0] = np.float32(9.0)
    assert not np.array_equal(clone.objective_consequence, ledger.objective_consequence)


def test_sg11a_accepts_real_parent_linked_thought_event_ids() -> None:
    cfg = load_config(THOUGHT)
    arena = SubjectVMThoughtEventArena(cfg.subject_vm, entity_capacity=4)
    accounting = SubjectVMThoughtEventAccounting()
    rows = np.asarray([0], dtype=np.int32)
    owner_entities = np.asarray([5001, 0, 0, 0], dtype=np.uint64)
    owner_subjects = np.asarray([7001, 0, 0, 0], dtype=np.uint64)
    width = arena.token_width
    parents = np.zeros((1, arena.max_parent_count), dtype=np.uint64)
    weights = np.zeros((1, arena.max_parent_count), dtype=np.float32)
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=3, rows=rows, event_ids=np.asarray([101], dtype=np.uint64),
            entity_ids=np.asarray([5001], dtype=np.uint64), subject_ids=np.asarray([7001], dtype=np.uint64),
            emitted=np.asarray([True]), tokens=np.ones((1, width), dtype=np.float32) * 0.1,
            parent_count=np.asarray([0], dtype=np.uint8), parent_event_ids=parents.copy(), parent_weights=weights.copy(),
        ), owner_entity_ids=owner_entities, owner_subject_ids=owner_subjects, accounting=accounting,
    )
    parents[0, 0] = 101; weights[0, 0] = 1.0
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=5, rows=rows, event_ids=np.asarray([202], dtype=np.uint64),
            entity_ids=np.asarray([5001], dtype=np.uint64), subject_ids=np.asarray([7001], dtype=np.uint64),
            emitted=np.asarray([True]), tokens=np.ones((1, width), dtype=np.float32) * 0.2,
            parent_count=np.asarray([1], dtype=np.uint8), parent_event_ids=parents, parent_weights=weights,
        ), owner_entity_ids=owner_entities, owner_subject_ids=owner_subjects, accounting=accounting,
    )
    late_slot = arena._event_slot(0, 202)
    assert late_slot is not None and int(arena.parent_event_id[0, late_slot, 0]) == 101
    ledger = SubjectVMAttributionEpisodeLedger(entity_capacity=4, capacity_per_subject=4, consequence_width=2)
    rec = ledger.register(
        row=0, episode_id=1, consequence_tick=8, early_event_id=101, late_event_id=202,
        objective_consequence=np.asarray([-1.0, -0.2], dtype=np.float32), control_mode="intact",
    )
    assert (rec.early_event_id, rec.late_event_id) == (101, 202)


def test_env_e3_supports_physical_double_dissociation_without_social_semantics(tmp_path: Path) -> None:
    sim = _small_env(tmp_path / "sim")
    custody = sim.environment.object_custody_system
    oid = int(sim.environment.object_store.object_id[0])
    actor, carrier = 0, 1
    sim.entities.genotype[actor, 0] = np.float32(1.0)
    sim.entities.information_store[actor] = np.float32(1.0)
    sim.entities.genotype[[actor, carrier], 5] = np.float32(0.0)
    sim.entities.energy[[actor, carrier]] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.integrity[[actor, carrier]] = np.float32(1.0)
    kwargs = dict(cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier, object_id=oid, tick=17)

    exposed = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), **kwargs)
    contained = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), **kwargs)
    assert exposed.detected and contained.detected and exposed.probability > contained.probability

    # Defense-causal contrast: hold exposure fixed and change only carrier physical defense.
    sim.entities.genotype[carrier, 5] = np.float32(1.0)
    sim.entities.energy[carrier] = np.float32(sim.cfg.entities.max_energy)
    high_defense = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), **kwargs)
    sim.entities.genotype[carrier, 5] = np.float32(-1.0)
    sim.entities.energy[carrier] = np.float32(0.02 * sim.cfg.entities.max_energy)
    low_defense = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), **kwargs)
    assert low_defense.probability > high_defense.probability
    assert custody.audit_payload()["social_ownership_world_truth"] is False


def test_sg11a_smoke_cli_contract(tmp_path: Path) -> None:
    from se.experiments.subject_vm_thought_event_sg11a_attribution_episode import run_smoke
    report = run_smoke(output=tmp_path / "smoke")
    assert report["formal_evidence"] is False
    exposure = report["physical_double_dissociation"]["exposure_causal"]
    defense = report["physical_double_dissociation"]["defense_causal"]
    assert exposure["same_draw"] is True
    assert exposure["exposed_access"] is True and exposure["contained_access"] is False
    assert defense["same_draw"] is True
    assert defense["high_defense_access"] is False and defense["low_defense_access"] is True
    assert report["credit_assignment_executed"] is False
    assert report["live_write_executed"] is False


def test_sg11_and_sg11a_decision_identities_are_canonical() -> None:
    import hashlib
    import json
    for name in (
        "subject_vm_thought_event_causal_attribution_behavioral_rewrite_design_v1.json",
        "subject_vm_thought_event_sg11a_attribution_episode_substrate_v1.json",
    ):
        path = ROOT / "protocols/decisions" / name
        payload = json.loads(path.read_text(encoding="utf-8"))
        recorded = payload.pop("decision_sha256")
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(encoded).hexdigest() == recorded
