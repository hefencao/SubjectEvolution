from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.config_identity import strip_inactive_extensions
from se.env.object_custody import ObjectCustodyTransition
from se.runtime.load_burden import load_speed_multiplier, raw_resource_load_fraction
from se.runtime.sim import Simulation
from se.runtime.subject_object_interaction import (
    SUBJECT_OBJECT_INTERACTION_SCHEMA,
    SubjectObjectInteractionFailure,
    SubjectObjectInteractionKind,
    build_subject_object_interaction_intents,
)


ROOT = Path(__file__).resolve().parents[1]
ENV_F = ROOT / "configs/mvp_short_spatial_niche_composition_v1.json"
ENV_E2 = ROOT / "configs/mvp_short_subject_object_interaction_v1.json"
ENV_E3 = ROOT / "configs/mvp_short_object_custody_contested_access_v1.json"


def _intent(sim: Simulation, rows, object_ids, kinds, channels, amounts):
    return build_subject_object_interaction_intents(
        entity_ids=sim.entities.entity_id,
        subject_indices=np.asarray(rows, dtype=np.int32),
        object_ids=np.asarray(object_ids, dtype=np.uint64),
        kinds=np.asarray(kinds, dtype=np.int16),
        material_channels=np.asarray(channels, dtype=np.int16),
        requested_amounts=np.asarray(amounts, dtype=np.float32),
        tick=sim.tick,
    )


def _place_at_object(sim: Simulation, rows, object_row: int) -> None:
    rows = np.asarray(rows, dtype=np.int32)
    sim.entities.x[rows] = sim.environment.object_store.x[object_row]
    sim.entities.y[rows] = sim.environment.object_store.y[object_row]


def test_disabled_env_e2_is_inert_and_stripped_from_previous_config_identity() -> None:
    cfg = load_config(ENV_F)
    validate_config(cfg)
    assert cfg.environment.environment_subject_object_interaction_schema == "disabled"
    assert cfg.environment.environment_subject_object_contact_radius == 0.0
    assert cfg.environment.environment_subject_object_energy_cost_per_material_unit == 0.0
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    assert "environment_subject_object_interaction_schema" not in payload
    assert "environment_subject_object_contact_radius" not in payload
    assert "environment_subject_object_energy_cost_per_material_unit" not in payload


def test_env_e2_transfer_carry_and_deposit_are_conservative(tmp_path: Path) -> None:
    cfg = load_config(ENV_E2)
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    assert sim.subject_object_interaction_system.schema == SUBJECT_OBJECT_INTERACTION_SCHEMA
    row = 0
    _place_at_object(sim, [row], 0)
    before_object = sim.environment.object_store.material_state.copy()
    before_store = sim.entities.resource_store.copy()
    before_energy = float(sim.entities.energy[row])

    transfer = _intent(
        sim, [row], [101], [SubjectObjectInteractionKind.TRANSFER], [0], [0.4]
    )
    transfer_result = sim.settle_subject_object_interactions(transfer)
    assert transfer_result.success.tolist() == [True]
    assert transfer_result.settled_amount[0] == pytest.approx(0.4, abs=1e-7)
    assert sim.environment.object_store.material_state[0, 0] == pytest.approx(
        before_object[0, 0] - 0.4, abs=1e-6
    )
    assert sim.entities.resource_store[row, 0] == pytest.approx(0.4, abs=1e-6)
    assert float(sim.entities.energy[row]) == pytest.approx(
        before_energy - 0.4 * cfg.environment.environment_subject_object_energy_cost_per_material_unit,
        abs=1e-6,
    )
    load = raw_resource_load_fraction(
        sim.entities,
        np.asarray([row], dtype=np.int32),
        cfg,
        genotype=sim.entities.genotype[[row]],
        gene_start=sim.policy.physiology_gene_start(cfg),
        neutralize_store_allocation=False,
    )
    assert load[0] > 0.0
    assert load_speed_multiplier(load, cfg)[0] < 1.0

    deposit = _intent(
        sim, [row], [101], [SubjectObjectInteractionKind.DEPOSIT], [0], [0.15]
    )
    deposit_result = sim.settle_subject_object_interactions(deposit)
    assert deposit_result.success.tolist() == [True]
    assert sim.entities.resource_store[row, 0] == pytest.approx(0.25, abs=1e-6)
    combined_before = float(before_object.sum(dtype=np.float64) + before_store.sum(dtype=np.float64))
    combined_after = float(
        sim.environment.object_store.material_state.sum(dtype=np.float64)
        + sim.entities.resource_store.sum(dtype=np.float64)
    )
    assert (combined_after - combined_before) == pytest.approx(
        sim.subject_object_interaction_system.conservation_roundoff_total, abs=1e-10
    )
    audit = sim.subject_object_interaction_system.audit_payload()
    assert audit["policy_consumer"] is False
    assert audit["subject_graph_consumer"] is False
    assert audit["carry_state_owner"] == "EntityState.resource_store"
    assert audit["carry_movement_burden_owner_if_enabled"] == "runtime.load_burden"
    assert audit["carry_movement_burden_enabled"] is True
    assert audit["population_feedback"] is False


def test_competing_transfer_requests_share_prestate_object_stock_order_independently(tmp_path: Path) -> None:
    cfg = load_config(ENV_E2)
    a = Simulation(cfg, tmp_path / "a", backend="cpu")
    b = Simulation(cfg, tmp_path / "b", backend="cpu")
    rows = np.asarray([0, 1], dtype=np.int32)
    for sim in (a, b):
        _place_at_object(sim, rows, 0)
        sim.environment.object_store.material_state[0, 0] = np.float32(0.5)
        sim.entities.resource_store[rows] = 0.0
    first = _intent(
        a, rows, [101, 101],
        [SubjectObjectInteractionKind.TRANSFER, SubjectObjectInteractionKind.TRANSFER],
        [0, 0], [0.4, 0.6],
    )
    second = _intent(
        b, rows[::-1], [101, 101],
        [SubjectObjectInteractionKind.TRANSFER, SubjectObjectInteractionKind.TRANSFER],
        [0, 0], [0.6, 0.4],
    )
    ra = a.settle_subject_object_interactions(first)
    rb = b.settle_subject_object_interactions(second)
    assert np.allclose(np.sort(ra.settled_amount), [0.2, 0.3], atol=1e-6)
    assert np.allclose(np.sort(rb.settled_amount), [0.2, 0.3], atol=1e-6)
    assert a.environment.object_store.material_state[0, 0] == pytest.approx(0.0, abs=1e-6)
    assert b.environment.object_store.material_state[0, 0] == pytest.approx(0.0, abs=1e-6)
    assert np.allclose(a.entities.resource_store[rows, 0], b.entities.resource_store[rows, 0])


def test_competing_deposits_share_subject_prestate_inventory(tmp_path: Path) -> None:
    cfg = load_config(ENV_E2)
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    row = 0
    # Place both objects at the subject for this ownership test; positions are
    # world state and the resolver still enforces the configured contact radius.
    sim.entities.x[row] = np.float32(40.0)
    sim.entities.y[row] = np.float32(40.0)
    sim.environment.object_store.x[:2] = np.float32(40.0)
    sim.environment.object_store.y[:2] = np.float32(40.0)
    sim.entities.resource_store[row, 1] = np.float32(0.5)
    before = sim.environment.object_store.material_state[:, 1].copy()
    intents = _intent(
        sim, [row, row], [101, 205],
        [SubjectObjectInteractionKind.DEPOSIT, SubjectObjectInteractionKind.DEPOSIT],
        [1, 1], [0.4, 0.6],
    )
    result = sim.settle_subject_object_interactions(intents)
    assert np.allclose(result.settled_amount, [0.2, 0.3], atol=1e-6)
    assert sim.entities.resource_store[row, 1] == pytest.approx(0.0, abs=1e-6)
    delta = sim.environment.object_store.material_state[:, 1] - before
    assert delta[0] == pytest.approx(0.2, abs=1e-6)
    assert delta[1] == pytest.approx(0.3, abs=1e-6)


def test_contact_and_invalid_distance_have_no_material_side_effect(tmp_path: Path) -> None:
    cfg = load_config(ENV_E2)
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    before_object = sim.environment.object_store.material_state.copy()
    before_store = sim.entities.resource_store.copy()
    _place_at_object(sim, [0], 0)
    contact = _intent(sim, [0], [101], [SubjectObjectInteractionKind.CONTACT], [-1], [0.0])
    result = sim.settle_subject_object_interactions(contact)
    assert result.success.tolist() == [True]
    sim.entities.x[0] = np.float32(120.0)
    sim.entities.y[0] = np.float32(120.0)
    far = _intent(sim, [0], [101], [SubjectObjectInteractionKind.TRANSFER], [0], [0.1])
    result = sim.settle_subject_object_interactions(far)
    assert not bool(result.success[0])
    assert int(result.failure_reason[0]) == int(SubjectObjectInteractionFailure.OUT_OF_CONTACT_RANGE)
    assert np.array_equal(sim.environment.object_store.material_state, before_object)
    assert np.array_equal(sim.entities.resource_store, before_store)


def test_normal_run_has_no_hidden_env_e2_intent_producer(tmp_path: Path) -> None:
    cfg = replace(load_config(ENV_E2), run=replace(load_config(ENV_E2).run, ticks=3))
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    sim.run(until_tick=3)
    audit = sim.subject_object_interaction_system.audit_payload()
    assert audit["settlements"] == 0
    assert audit["transfer_attempts"] == 0
    assert audit["deposit_attempts"] == 0
    metadata = json.loads((tmp_path / "run/run_metadata.json").read_text(encoding="utf-8"))
    assert metadata["environment_subject_object_interaction"]["policy_consumer"] is False
    assert metadata["environment_subject_object_interaction"]["subject_graph_consumer"] is False
    assert metadata["scientific_validity"]["structural_evolution_provenance_valid"] is True


def test_explicit_env_e2_staging_is_visible_in_scientific_validity(tmp_path: Path) -> None:
    cfg = load_config(ENV_E2)
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    _place_at_object(sim, [0], 0)
    result = sim.settle_subject_object_interactions(
        _intent(sim, [0], [101], [SubjectObjectInteractionKind.TRANSFER], [0], [0.1])
    )
    assert result.success[0]
    validity = sim.scientific_validity()
    assert validity["structural_evolution_provenance_valid"] is False
    assert any("ENV-E2" in item for item in validity["violations"])


def test_checkpoint_and_clone_preserve_env_e2_state_and_accounting(tmp_path: Path) -> None:
    cfg = load_config(ENV_E2)
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    _place_at_object(sim, [0], 0)
    sim.settle_subject_object_interactions(
        _intent(sim, [0], [101], [SubjectObjectInteractionKind.TRANSFER], [0], [0.2])
    )
    checkpoint = sim.save_full_checkpoint(tmp_path / "env-e2.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    clone = sim.clone(tmp_path / "clone")
    for other in (restored, clone):
        assert other.subject_object_interaction_system.audit_payload() == sim.subject_object_interaction_system.audit_payload()
        assert np.array_equal(other.environment.object_store.material_state, sim.environment.object_store.material_state)
        assert np.array_equal(other.entities.resource_store, sim.entities.resource_store)
    # Continue the same explicit deposit from equivalent states.
    for other in (sim, restored, clone):
        _place_at_object(other, [0], 0)
        other.settle_subject_object_interactions(
            _intent(other, [0], [101], [SubjectObjectInteractionKind.DEPOSIT], [0], [0.05])
        )
    assert restored.subject_object_interaction_system.audit_payload() == sim.subject_object_interaction_system.audit_payload()
    assert clone.subject_object_interaction_system.audit_payload() == sim.subject_object_interaction_system.audit_payload()


def test_env_e2_decision_identity_is_canonical() -> None:
    decision = ROOT / "protocols/decisions/environment_subject_object_interaction_v1.json"
    payload = json.loads(decision.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    import hashlib
    assert hashlib.sha256(encoded).hexdigest() == recorded


def test_invalid_env_e2_contracts_are_rejected(tmp_path: Path) -> None:
    raw = json.loads(ENV_E2.read_text(encoding="utf-8"))
    raw["environment"]["environment_subject_object_contact_radius"] = 0.0
    p = tmp_path / "radius.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="contact radius"):
        load_config(p)

    raw = json.loads(ENV_E2.read_text(encoding="utf-8"))
    raw["environment"]["environment_subject_object_energy_cost_per_material_unit"] = -0.1
    p = tmp_path / "cost.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="energy cost"):
        load_config(p)


def test_interaction_resolution_exposes_conditioning_custody_action_provenance(tmp_path: Path) -> None:
    base = load_config(ENV_E3)
    cfg = replace(
        base,
        environment=replace(
            base.environment,
            environment_object_exposed_access_base_probability=1.0e-9,
            environment_object_contested_failure_integrity_cost=0.03,
        ),
    )
    validate_config(cfg)
    sim = Simulation(cfg, tmp_path / "provenance", backend="cpu")
    requester, carrier = 0, 1
    store = sim.environment.object_store
    oid = int(store.object_id[0])
    _place_at_object(sim, [requester, carrier], 0)
    sim.entities.genotype[requester, 0] = np.float32(1.0)
    sim.entities.information_store[requester] = np.float32(1.0)
    sim.entities.genotype[requester, 5] = np.float32(-1.0)
    sim.entities.genotype[carrier, 5] = np.float32(1.0)
    sim.entities.energy[[requester, carrier]] = np.float32(cfg.entities.max_energy)
    sim.entities.integrity[[requester, carrier]] = np.float32(1.0)
    source_event_id = 424242
    source_tick = 11
    transition = sim.environment.object_custody_system.settle_transition(
        cfg=cfg, store=store, entities=sim.entities, actor_row=carrier, object_id=oid,
        transition=int(ObjectCustodyTransition.ATTACHED_EXPOSED), tick=source_tick,
        contact_radius=float(cfg.environment.environment_subject_object_contact_radius),
        source_action_event_id=source_event_id, source_action_event_tick=source_tick,
    )
    assert transition.success
    sim.tick = source_tick + 1
    intents = _intent(
        sim, [requester], [oid], [SubjectObjectInteractionKind.TRANSFER], [0], [0.1]
    )
    result = sim._settle_subject_object_interactions(intents, origin="subject-intent-owner")
    assert int(result.failure_reason[0]) == int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)
    assert float(result.requester_integrity_damage[0]) == pytest.approx(0.03, abs=1e-6)
    assert int(result.conditioning_custody_event_id[0]) == source_event_id
    assert int(result.conditioning_custody_event_tick[0]) == source_tick
    assert int(result.conditioning_actor_entity_id[0]) == int(sim.entities.entity_id[carrier])
    assert int(result.conditioning_actor_subject_id[0]) == int(sim.entities.primary_subject_id[carrier])
    assert int(result.conditioning_carrier_entity_id[0]) == int(sim.entities.entity_id[carrier])


def test_staged_custody_does_not_fabricate_conditioning_action_event(tmp_path: Path) -> None:
    base = load_config(ENV_E3)
    cfg = replace(
        base,
        environment=replace(base.environment, environment_object_exposed_access_base_probability=1.0e-9),
    )
    validate_config(cfg)
    sim = Simulation(cfg, tmp_path / "staged-provenance", backend="cpu")
    requester, carrier = 0, 1
    store = sim.environment.object_store
    oid = int(store.object_id[0])
    _place_at_object(sim, [requester, carrier], 0)
    sim.environment.object_custody_system.stage_attach(
        store, object_id=oid, carrier_entity_id=int(sim.entities.entity_id[carrier]), contained=False
    )
    sim.tick = 9
    result = sim._settle_subject_object_interactions(
        _intent(sim, [requester], [oid], [SubjectObjectInteractionKind.TRANSFER], [0], [0.1]),
        origin="subject-intent-owner",
    )
    assert int(result.conditioning_custody_event_id[0]) == 0
    assert int(result.conditioning_custody_event_tick[0]) == -1
    assert int(result.conditioning_actor_entity_id[0]) == 0
    assert int(result.conditioning_actor_subject_id[0]) == 0
