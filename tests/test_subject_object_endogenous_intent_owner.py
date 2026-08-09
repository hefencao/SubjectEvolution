from __future__ import annotations

from dataclasses import asdict, replace
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.env.object_observation import EncodedSensoryObservationBatch
from se.evolution.lifecycle import BirthRequestPlan, plan_birth_allocations
from se.policy import ParametricPolicy
from se.runtime.sim import Simulation
from se.runtime.state import EntityState
from se.runtime.subject_object_interaction import SubjectObjectInteractionKind
from se.subjects.object_interaction_intent import (
    SUBJECT_OBJECT_INTENT_SCHEMA,
    SubjectObjectIntentChoice,
    SubjectObjectIntentSystem,
    build_subject_object_intent_decision,
    materialize_subject_object_interaction_intents,
)

ROOT = Path(__file__).resolve().parents[1]
ENV_E2 = ROOT / "configs/mvp_short_subject_object_interaction_v1.json"
SUBJ_OI1 = ROOT / "configs/mvp_short_subject_object_endogenous_intent_v1.json"
ENV_E2_CHECKPOINT_SHA256 = "acbe1b8a7339706788424cc61fa25cdb3e6a8f3ab78f46534364f7b4151d066c"
ENV_E2_CANONICAL_SHA256 = "4bf789bb8c157a51eff8df85061f3af7383113bb26961fde21b759e01f3c1e3f"


def _canonical_sha(cfg) -> str:
    payload = strip_inactive_extensions(asdict(cfg))
    return hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _observation(*, object_id: int = 101, relative_distance: float = 0.05) -> EncodedSensoryObservationBatch:
    return EncodedSensoryObservationBatch(
        schema="partial-object-field-observation-v1",
        transduction_schema="configurable-linear-carrier-transduction-v1",
        field_carrier=np.zeros((1, 4), dtype=np.float32),
        encoded_object=np.asarray([[[0.3, -0.2, 0.4, 0.1], [0, 0, 0, 0], [0, 0, 0, 0]]], dtype=np.float32),
        relative_position=np.asarray([[[0.01, -0.01], [0, 0], [0, 0]]], dtype=np.float32),
        relative_distance=np.asarray([[relative_distance, 0.0, 0.0]], dtype=np.float32),
        object_mask=np.asarray([[True, False, False]], dtype=bool),
        source_object_id=np.asarray([[object_id, 0, 0]], dtype=np.uint64),
        effective_radius=np.asarray([18.0], dtype=np.float32),
    )


def _force_transfer_genes(genotype: np.ndarray, cfg) -> None:
    start = ParametricPolicy.subject_object_intent_gene_start(cfg)
    block = genotype[:, start : start + ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES]
    block[:] = 0.0
    # Kind logits: make TRANSFER overwhelmingly preferred whenever physically allowed.
    for kind in range(4):
        block[:, kind * 5] = -30.0
    block[:, int(SubjectObjectIntentChoice.TRANSFER) * 5] = 30.0
    cursor = 4 * 5 + 8
    # Channel logits: channel 0 overwhelmingly preferred.
    for ch in range(4):
        block[:, cursor + ch * 6] = -30.0
    block[:, cursor] = 30.0
    # Amount weights remain zero -> sigmoid(0) = 0.5 -> request 0.15.


def test_disabled_owner_preserves_env_e2_identity_and_genome_width() -> None:
    cfg = load_config(ENV_E2)
    validate_config(cfg)
    assert cfg.policy.subject_object_intent_schema == "disabled"
    assert cfg.policy.subject_object_intent_max_request_amount == 0.0
    assert config_sha256(cfg) == ENV_E2_CHECKPOINT_SHA256
    assert _canonical_sha(cfg) == ENV_E2_CANONICAL_SHA256
    assert ParametricPolicy.genome_size_for_config(cfg) == 704
    payload = strip_inactive_extensions(asdict(cfg))["policy"]
    assert "subject_object_intent_schema" not in payload
    assert "subject_object_intent_max_request_amount" not in payload


def test_enabled_owner_appends_independent_55_gene_block() -> None:
    cfg = load_config(SUBJ_OI1)
    validate_config(cfg)
    assert cfg.policy.subject_object_intent_schema == SUBJECT_OBJECT_INTENT_SCHEMA
    assert ParametricPolicy.subject_object_intent_gene_start(cfg) == 704
    assert ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES == 55
    assert ParametricPolicy.genome_size_for_config(cfg) == 759


def test_runtime_object_id_is_not_an_intent_feature() -> None:
    cfg = load_config(SUBJ_OI1)
    genotype = np.zeros((1, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32)
    _force_transfer_genes(genotype, cfg)
    kwargs = dict(
        cfg=cfg,
        active=np.asarray([0], dtype=np.int32),
        stable_ids=np.asarray([77], dtype=np.uint64),
        genotype=genotype,
        energy=np.asarray([cfg.entities.initial_energy], dtype=np.float32),
        resource_store=np.zeros((1, 4), dtype=np.float32),
        store_capacity=np.ones((1, 4), dtype=np.float64),
        store_room=np.ones((1, 4), dtype=np.float64),
        tick=5,
    )
    a = build_subject_object_intent_decision(system=SubjectObjectIntentSystem.from_config(cfg), observation=_observation(object_id=101), **kwargs)
    b = build_subject_object_intent_decision(system=SubjectObjectIntentSystem.from_config(cfg), observation=_observation(object_id=999), **kwargs)
    for field in ("choice", "selected_slot", "selected_channel", "requested_amount", "choice_probability", "slot_probability", "channel_probability"):
        np.testing.assert_array_equal(getattr(a, field), getattr(b, field))
    ia = materialize_subject_object_interaction_intents(decision=a, observation=_observation(object_id=101), active=np.asarray([0], dtype=np.int32), stable_ids=np.asarray([77], dtype=np.uint64), tick=5)
    ib = materialize_subject_object_interaction_intents(decision=b, observation=_observation(object_id=999), active=np.asarray([0], dtype=np.int32), stable_ids=np.asarray([77], dtype=np.uint64), tick=5)
    assert int(ia.object_id[0]) == 101 and int(ib.object_id[0]) == 999


def test_visible_but_out_of_contact_object_cannot_generate_non_none_intent() -> None:
    cfg = load_config(SUBJ_OI1)
    genotype = np.zeros((1, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32)
    _force_transfer_genes(genotype, cfg)
    decision = build_subject_object_intent_decision(
        cfg=cfg,
        system=SubjectObjectIntentSystem.from_config(cfg),
        active=np.asarray([0], dtype=np.int32), stable_ids=np.asarray([77], dtype=np.uint64),
        genotype=genotype, energy=np.asarray([cfg.entities.initial_energy], dtype=np.float32),
        resource_store=np.zeros((1, 4), dtype=np.float32), store_capacity=np.ones((1, 4)), store_room=np.ones((1, 4)),
        observation=_observation(relative_distance=0.5), tick=5,
    )
    assert int(decision.choice[0]) == int(SubjectObjectIntentChoice.NONE)
    assert int(decision.selected_slot[0]) == -1


def test_forced_inherited_owner_can_settle_endogenous_transfer_without_staging_provenance(tmp_path: Path) -> None:
    cfg = replace(load_config(SUBJ_OI1), world=replace(load_config(SUBJ_OI1).world, initial_entities=64, max_entities=128))
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    _force_transfer_genes(sim.entities.genotype, cfg)
    row = 0
    sim.entities.x[row] = sim.environment.object_store.x[0]
    sim.entities.y[row] = sim.environment.object_store.y[0]
    sim.entities.resource_store[row] = 0.0
    before_object = float(sim.environment.object_store.material_state[0, 0])
    sim.step()
    assert sim.subject_object_interaction_system.endogenous_subject_settlements >= 1
    assert sim.subject_object_interaction_system.explicit_staging_settlements == 0
    assert float(sim.environment.object_store.material_state[0, 0]) < before_object
    assert float(sim.entities.resource_store[row, 0]) > 0.0
    validity = sim.scientific_validity()
    assert validity["structural_evolution_provenance_valid"] is True


def test_explicit_staging_remains_an_intervention_with_owner_enabled(tmp_path: Path) -> None:
    cfg = load_config(SUBJ_OI1)
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    sim.entities.x[0] = sim.environment.object_store.x[0]
    sim.entities.y[0] = sim.environment.object_store.y[0]
    from se.runtime.subject_object_interaction import build_subject_object_interaction_intents
    intents = build_subject_object_interaction_intents(
        entity_ids=sim.entities.entity_id,
        subject_indices=np.asarray([0], dtype=np.int32),
        object_ids=np.asarray([101], dtype=np.uint64),
        kinds=np.asarray([int(SubjectObjectInteractionKind.TRANSFER)], dtype=np.int16),
        material_channels=np.asarray([0], dtype=np.int16),
        requested_amounts=np.asarray([0.05], dtype=np.float32), tick=sim.tick,
    )
    result = sim.settle_subject_object_interactions(intents)
    assert bool(result.success[0])
    assert sim.subject_object_interaction_system.explicit_staging_settlements == 1
    assert sim.scientific_validity()["structural_evolution_provenance_valid"] is False


def test_checkpoint_and_clone_preserve_owner_state_and_genome_width(tmp_path: Path) -> None:
    cfg = replace(load_config(SUBJ_OI1), world=replace(load_config(SUBJ_OI1).world, initial_entities=64, max_entities=128))
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    sim.step()
    checkpoint = sim.save_full_checkpoint(tmp_path / "subj-oi1.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    clone = sim.clone(tmp_path / "clone")
    for other in (restored, clone):
        assert other.entities.genotype.shape[1] == 759
        assert other.subject_object_intent_system.audit_payload() == sim.subject_object_intent_system.audit_payload()
    sim.step(); restored.step(); clone.step()
    assert restored.subject_object_intent_system.audit_payload() == sim.subject_object_intent_system.audit_payload()
    assert clone.subject_object_intent_system.audit_payload() == sim.subject_object_intent_system.audit_payload()


def test_newborn_exactly_inherits_intent_block_when_policy_mutation_disabled() -> None:
    cfg = load_config(SUBJ_OI1)
    cfg = replace(cfg, world=replace(cfg.world, initial_entities=1, max_entities=3), policy=replace(cfg.policy, mutation_probability=0.0))
    entities = EntityState(cfg)
    start = ParametricPolicy.subject_object_intent_gene_start(cfg)
    stop = start + ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES
    entities.genotype[0, start:stop] = np.linspace(-1.0, 1.0, ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES, dtype=np.float32)
    entities.primary_subject_id[0] = np.uint64(1)
    request = BirthRequestPlan(
        source_rows=np.asarray([0], dtype=np.int32), parent_indices=np.asarray([0], dtype=np.int32),
        parent_entity_ids=np.asarray([1], dtype=np.uint64), parent_subject_ids=np.asarray([1], dtype=np.uint64), tick=1,
        capacity_arbitration=cfg.entities.reproduction_capacity_arbitration, capacity_candidate_count=1, capacity_available_slots=2,
    )
    plan = plan_birth_allocations(request, entities.free_slots, int(entities.next_entity_id), entities.free_slot_version)
    _, newborns = entities.commit_births(plan)
    np.testing.assert_array_equal(entities.genotype[newborns[0], start:stop], entities.genotype[0, start:stop])


def test_reporting_keeps_gene_spans_disjoint(tmp_path: Path) -> None:
    cfg = replace(load_config(SUBJ_OI1), run=replace(load_config(SUBJ_OI1).run, ticks=1))
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    sim.run(until_tick=1)
    manifest = json.loads((tmp_path / "run/run_manifest.json").read_text(encoding="utf-8"))
    owner = manifest["subject_object_intent_owner"]
    assert owner["subject_graph_consumer"] is False
    validity = json.loads((tmp_path / "run/scientific_validity.json").read_text(encoding="utf-8"))
    strategy = validity["strategy"]
    semantics = strategy["subject_object_intent_gene_semantics"]
    assert semantics["gene_start"] == 704
    assert semantics["gene_stop"] == 759
    assert semantics["gene_count"] == 55
    if strategy["knowledge_preference_gene_semantics"]:
        assert strategy["knowledge_preference_gene_semantics"]["latent_router_gene_stop"] == ParametricPolicy.core_genome_size_for_config(cfg)
    if manifest["functional_modules_enabled"]:
        assert manifest["functional_modules_gene_count"] == ParametricPolicy.physiology_gene_start(cfg) - ParametricPolicy.functional_module_gene_start(cfg)


def test_invalid_owner_contracts_are_rejected(tmp_path: Path) -> None:
    raw = json.loads(SUBJ_OI1.read_text(encoding="utf-8"))
    cases = [
        (lambda d: d["policy"].__setitem__("subject_object_intent_max_request_amount", 0.0), "max request amount"),
        (lambda d: d["environment"].__setitem__("environment_subject_object_interaction_schema", "disabled"), "ENV-E2"),
        (lambda d: d["environment"].__setitem__("environment_object_observation_schema", "disabled"), "ENV-D"),
    ]
    for i, (mutator, message) in enumerate(cases):
        candidate = copy.deepcopy(raw); mutator(candidate)
        path = tmp_path / f"bad-{i}.json"; path.write_text(json.dumps(candidate), encoding="utf-8")
        with pytest.raises(ValueError, match=message): load_config(path)


def test_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_object_endogenous_intent_owner_v1.json"
    decision = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(decision); recorded = unsigned.pop("decision_sha256")
    encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert recorded == hashlib.sha256(encoded).hexdigest()
    assert decision["scientific_boundary"]["subject_graph_mediated_object_interaction"] is False
    assert decision["scientific_boundary"]["formal_capability_claim_authorized"] is False
