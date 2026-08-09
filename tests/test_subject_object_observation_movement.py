from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path

import numpy as np

from se.cfg import load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.env.object_observation import EncodedSensoryObservationBatch
from se.evolution.lifecycle import BirthRequestPlan, plan_birth_allocations
from se.policy import Action, ParametricPolicy, PolicyDecision
from se.runtime.sim import Simulation
from se.runtime.state import EntityState
from se.subjects.object_movement_mediation import (
    SUBJECT_OBJECT_MOVEMENT_MEDIATION_SCHEMA,
    SubjectObjectMovementMediationSystem,
    mediate_subject_object_movement,
)

ROOT = Path(__file__).resolve().parents[1]
SUBJ_OI1 = ROOT / "configs/mvp_short_subject_object_endogenous_intent_v1.json"
SUBJ_OM1 = ROOT / "configs/mvp_short_subject_object_observation_movement_v1.json"
SUBJ_OI1_CHECKPOINT_SHA256 = "7dff404767f31e71b8c393ce40ae1e4f9f0697fc190438843a9b525fce55abd5"
SUBJ_OI1_CANONICAL_SHA256 = "c604d692e60b8ae43189079dd2e1ffb2459d35c80eb27bc6cd6609c4a693bcae"


def _canonical_sha(cfg) -> str:
    payload = strip_inactive_extensions(asdict(cfg))
    return hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _observation(*, object_id: int = 101, relx: float = 0.5, rely: float = 0.0) -> EncodedSensoryObservationBatch:
    return EncodedSensoryObservationBatch(
        schema="partial-object-field-observation-v1",
        transduction_schema="configurable-linear-carrier-transduction-v1",
        field_carrier=np.zeros((1, 4), dtype=np.float32),
        encoded_object=np.asarray([[[0.3, -0.2, 0.4, 0.1], [0, 0, 0, 0], [0, 0, 0, 0]]], dtype=np.float32),
        relative_position=np.asarray([[[relx, rely], [0, 0], [0, 0]]], dtype=np.float32),
        relative_distance=np.asarray([[0.3, 0.0, 0.0]], dtype=np.float32),
        object_mask=np.asarray([[True, False, False]], dtype=bool),
        source_object_id=np.asarray([[object_id, 0, 0]], dtype=np.uint64),
        effective_radius=np.asarray([18.0], dtype=np.float32),
    )


def _decision(action: Action = Action.MOVE_RESOURCE, dx: float = 0.0, dy: float = 1.0) -> PolicyDecision:
    return PolicyDecision(
        action=np.asarray([int(action)], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32),
        entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.asarray([dx], dtype=np.float32),
        direction_y=np.asarray([dy], dtype=np.float32),
        selected_partner=np.asarray([-1], dtype=np.int32),
        logits=np.zeros((1, len(Action)), dtype=np.float32),
    )


def _genotype(cfg, *, signed_bias: float) -> np.ndarray:
    genotype = np.zeros((1, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32)
    start = ParametricPolicy.subject_object_movement_gene_start(cfg)
    # slot scorer is irrelevant with one visible slot. Signed mediator bias controls
    # toward (+) versus away (-) without any world-authored value label.
    genotype[0, start + ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_FEATURES] = np.float32(signed_bias)
    return genotype


def _mediate(cfg, *, signed_bias: float, observation=None, action=Action.MOVE_RESOURCE):
    if observation is None:
        observation = _observation()
    return mediate_subject_object_movement(
        cfg=cfg,
        system=SubjectObjectMovementMediationSystem.from_config(cfg),
        active=np.asarray([0], dtype=np.int32),
        stable_ids=np.asarray([77], dtype=np.uint64),
        genotype=_genotype(cfg, signed_bias=signed_bias),
        energy=np.asarray([cfg.entities.initial_energy], dtype=np.float32),
        resource_store=np.zeros((1, 4), dtype=np.float32),
        observation=observation,
        decision=_decision(action=action),
        tick=5,
    )


def test_disabled_mediator_preserves_subj_oi1_identity_and_genome_width() -> None:
    cfg = load_config(SUBJ_OI1)
    validate_config(cfg)
    assert cfg.policy.subject_object_movement_mediation_schema == "disabled"
    assert config_sha256(cfg) == SUBJ_OI1_CHECKPOINT_SHA256
    assert _canonical_sha(cfg) == SUBJ_OI1_CANONICAL_SHA256
    assert ParametricPolicy.genome_size_for_config(cfg) == 759
    payload = strip_inactive_extensions(asdict(cfg))["policy"]
    assert "subject_object_movement_mediation_schema" not in payload


def test_enabled_mediator_appends_independent_16_gene_block() -> None:
    cfg = load_config(SUBJ_OM1)
    validate_config(cfg)
    assert cfg.policy.subject_object_movement_mediation_schema == SUBJECT_OBJECT_MOVEMENT_MEDIATION_SCHEMA
    assert ParametricPolicy.subject_object_movement_gene_start(cfg) == 759
    assert ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_GENES == 16
    assert ParametricPolicy.genome_size_for_config(cfg) == 775


def test_positive_and_negative_inherited_strength_bend_toward_or_away() -> None:
    cfg = load_config(SUBJ_OM1)
    positive, pdiag = _mediate(cfg, signed_bias=10.0)
    negative, ndiag = _mediate(cfg, signed_bias=-10.0)
    assert bool(pdiag.applied[0]) and bool(ndiag.applied[0])
    assert pdiag.signed_strength[0] > 0.99
    assert ndiag.signed_strength[0] < -0.99
    assert positive.direction_x[0] > 0.99 and abs(float(positive.direction_y[0])) < 0.02
    assert negative.direction_x[0] < -0.99 and abs(float(negative.direction_y[0])) < 0.02


def test_object_id_is_not_a_movement_feature() -> None:
    cfg = load_config(SUBJ_OM1)
    a, adiag = _mediate(cfg, signed_bias=0.7, observation=_observation(object_id=101))
    b, bdiag = _mediate(cfg, signed_bias=0.7, observation=_observation(object_id=999))
    for field in ("selected_slot", "slot_probability", "signed_strength", "applied", "direction_x", "direction_y"):
        np.testing.assert_array_equal(getattr(adiag, field), getattr(bdiag, field))
    np.testing.assert_array_equal(a.direction_x, b.direction_x)
    np.testing.assert_array_equal(a.direction_y, b.direction_y)


def test_non_movement_action_is_never_mediated() -> None:
    cfg = load_config(SUBJ_OM1)
    mediated, diag = _mediate(cfg, signed_bias=10.0, action=Action.REST)
    assert not bool(diag.applied[0])
    assert int(diag.selected_slot[0]) == -1
    np.testing.assert_array_equal(mediated.direction_x, np.asarray([0.0], dtype=np.float32))
    np.testing.assert_array_equal(mediated.direction_y, np.asarray([1.0], dtype=np.float32))



def test_forced_inherited_mediator_reduces_object_distance_without_resampling_action(tmp_path: Path) -> None:
    base = load_config(SUBJ_OM1)
    cfg = replace(base, world=replace(base.world, initial_entities=64, max_entities=128), run=replace(base.run, ticks=1))
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    row = 0
    # Put one carrier inside ENV-D range but outside ENV-E2 contact range.
    object_x = float(sim.environment.object_store.x[0]); object_y = float(sim.environment.object_store.y[0])
    sim.entities.x[row] = np.float32(object_x - 5.0); sim.entities.y[row] = np.float32(object_y)
    # Existing action owner remains authoritative: force its inherited bias to MOVE_RESOURCE.
    strategy = sim.entities.genotype[row, ParametricPolicy.STRATEGY_START:ParametricPolicy.STRATEGY_STOP].reshape(len(Action), ParametricPolicy.STRATEGY_FEATURES)
    strategy[:] = 0.0; strategy[:, 0] = -30.0; strategy[int(Action.MOVE_RESOURCE), 0] = 30.0
    start = ParametricPolicy.subject_object_movement_gene_start(cfg)
    sim.entities.genotype[row, start:start + ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_GENES] = 0.0
    sim.entities.genotype[row, start + ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_FEATURES] = 10.0
    before = abs(float(sim.entities.x[row]) - object_x)
    sim.step()
    after = abs(float(sim.entities.x[row]) - object_x)
    assert int(sim.last_policy_decision.action[0]) == int(Action.MOVE_RESOURCE)
    assert sim.last_subject_object_movement_decision is not None
    assert bool(sim.last_subject_object_movement_decision.applied[0])
    assert after < before


def test_newborn_exactly_inherits_movement_block_when_policy_mutation_disabled() -> None:
    cfg = load_config(SUBJ_OM1)
    cfg = replace(cfg, world=replace(cfg.world, initial_entities=1, max_entities=3), policy=replace(cfg.policy, mutation_probability=0.0))
    entities = EntityState(cfg)
    start = ParametricPolicy.subject_object_movement_gene_start(cfg)
    stop = start + ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_GENES
    entities.genotype[0, start:stop] = np.linspace(-1.0, 1.0, ParametricPolicy.SUBJECT_OBJECT_MOVEMENT_GENES, dtype=np.float32)
    entities.primary_subject_id[0] = np.uint64(1)
    request = BirthRequestPlan(
        source_rows=np.asarray([0], dtype=np.int32), parent_indices=np.asarray([0], dtype=np.int32),
        parent_entity_ids=np.asarray([1], dtype=np.uint64), parent_subject_ids=np.asarray([1], dtype=np.uint64), tick=1,
        capacity_arbitration=cfg.entities.reproduction_capacity_arbitration, capacity_candidate_count=1, capacity_available_slots=2,
    )
    plan = plan_birth_allocations(request, entities.free_slots, int(entities.next_entity_id), entities.free_slot_version)
    _, newborns = entities.commit_births(plan)
    np.testing.assert_array_equal(entities.genotype[newborns[0], start:stop], entities.genotype[0, start:stop])

def test_checkpoint_and_clone_preserve_movement_mediator_state(tmp_path: Path) -> None:
    base = load_config(SUBJ_OM1)
    cfg = replace(base, world=replace(base.world, initial_entities=64, max_entities=128), run=replace(base.run, ticks=2))
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    sim.step()
    checkpoint = sim.save_full_checkpoint(tmp_path / "subj-om1.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    clone = sim.clone(tmp_path / "clone")
    for other in (restored, clone):
        assert other.entities.genotype.shape[1] == 775
        assert other.subject_object_movement_system.audit_payload() == sim.subject_object_movement_system.audit_payload()
    sim.step(); restored.step(); clone.step()
    assert restored.subject_object_movement_system.audit_payload() == sim.subject_object_movement_system.audit_payload()
    assert clone.subject_object_movement_system.audit_payload() == sim.subject_object_movement_system.audit_payload()


def test_reporting_keeps_intent_and_movement_gene_spans_disjoint(tmp_path: Path) -> None:
    base = load_config(SUBJ_OM1)
    cfg = replace(base, run=replace(base.run, ticks=1))
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    sim.run(until_tick=1)
    manifest = json.loads((tmp_path / "run/run_manifest.json").read_text(encoding="utf-8"))
    assert manifest["subject_object_movement_mediation"]["subject_graph_consumer"] is False
    validity = json.loads((tmp_path / "run/scientific_validity.json").read_text(encoding="utf-8"))
    strategy = validity["strategy"]
    intent = strategy["subject_object_intent_gene_semantics"]
    movement = strategy["subject_object_movement_gene_semantics"]
    assert (intent["gene_start"], intent["gene_stop"], intent["gene_count"]) == (704, 759, 55)
    assert (movement["gene_start"], movement["gene_stop"], movement["gene_count"]) == (759, 775, 16)


def test_invalid_mediator_contract_is_rejected(tmp_path: Path) -> None:
    cfg = load_config(SUBJ_OM1)
    env = replace(
        cfg.environment,
        environment_object_observation_schema="disabled",
        environment_transduction_schema="disabled",
        environment_object_observation_radius=0.0,
        environment_object_observation_capacity=0,
        environment_field_transduction_matrix=(),
        environment_object_transduction_matrix=(),
    )
    policy = replace(
        cfg.policy,
        subject_object_intent_schema="disabled",
        subject_object_intent_max_request_amount=0.0,
    )
    bad = replace(cfg, environment=env, policy=policy)
    try:
        validate_config(bad)
    except ValueError as exc:
        assert "movement mediation requires enabled ENV-D" in str(exc)
    else:
        raise AssertionError("invalid movement mediation config was accepted")


def test_movement_mediation_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_object_observation_movement_mediation_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert hashlib.sha256(encoded).hexdigest() == recorded
