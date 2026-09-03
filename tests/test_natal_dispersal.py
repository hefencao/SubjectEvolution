from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.evolution.lifecycle import BirthRequestPlan, canonical_genetic_parentage_plan, plan_birth_allocations
from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
    recombine_entity_scalar_loci,
)
from se.policy import ParametricPolicy
from se.runtime.reproduction import offspring_energy_endowment
from se.runtime.sim import Simulation
from se.runtime.state import EntityState

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "mvp_small.json"
ENABLED_SCHEMA = "inherited-energy-costed-isotropic-natal-dispersal-v1"


def _enabled_cfg(*, max_distance: float = 4.0, energy_per_distance: float = 0.05):
    base = load_config(CONFIG)
    cfg = replace(
        base,
        entities=replace(
            base.entities,
            natal_dispersal_schema=ENABLED_SCHEMA,
            natal_dispersal_max_distance=max_distance,
            natal_dispersal_energy_per_distance=energy_per_distance,
        ),
    )
    validate_config(cfg)
    return cfg


def _close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def _birth_request(entities: EntityState, parent_rows: list[int], *, tick: int = 7, genetic_parentage=None):
    rows = np.asarray(parent_rows, dtype=np.int32)
    request = BirthRequestPlan(
        source_rows=np.arange(rows.size, dtype=np.int32),
        parent_indices=rows,
        parent_entity_ids=entities.entity_id[rows].copy(),
        parent_subject_ids=entities.primary_subject_id[rows].copy(),
        tick=tick,
        genetic_parentage=genetic_parentage,
        capacity_arbitration=str(entities.cfg.entities.reproduction_capacity_arbitration),
        capacity_candidate_count=int(rows.size),
        capacity_available_slots=len(entities.free_slots),
    )
    return request, plan_birth_allocations(
        request,
        entities.free_slots,
        int(entities.next_entity_id),
        entities.free_slot_version,
    )


def test_natal_dispersal_config_is_default_off_and_fail_closed() -> None:
    base = load_config(CONFIG)
    assert base.entities.natal_dispersal_schema == "disabled"
    assert base.entities.natal_dispersal_max_distance == 0.0
    assert base.entities.natal_dispersal_energy_per_distance == 0.0

    cfg = _enabled_cfg(max_distance=4.0, energy_per_distance=0.05)
    assert cfg.entities.natal_dispersal_schema == ENABLED_SCHEMA

    with pytest.raises(ValueError):
        validate_config(replace(base, entities=replace(base.entities, natal_dispersal_max_distance=1.0)))
    with pytest.raises(ValueError):
        validate_config(
            replace(
                base,
                entities=replace(
                    base.entities,
                    natal_dispersal_schema=ENABLED_SCHEMA,
                    natal_dispersal_max_distance=0.0,
                    natal_dispersal_energy_per_distance=0.05,
                ),
            )
        )
    with pytest.raises(ValueError):
        _enabled_cfg(max_distance=min(base.world.width, base.world.height), energy_per_distance=0.05)


def test_enabled_schema_appends_one_tail_locus_without_moving_existing_offsets() -> None:
    base = load_config(CONFIG)
    enabled = _enabled_cfg()
    base_size = ParametricPolicy.genome_size_for_config(base)
    assert base_size == 136
    assert ParametricPolicy.natal_dispersal_gene_index(base) is None
    assert ParametricPolicy.natal_dispersal_gene_index(enabled) == base_size
    assert ParametricPolicy.genome_size_for_config(enabled) == base_size + 1
    assert ParametricPolicy.capacity_gene_start(enabled) == ParametricPolicy.capacity_gene_start(base)
    assert ParametricPolicy.functional_module_gene_start(enabled) == ParametricPolicy.functional_module_gene_start(base)
    assert ParametricPolicy.physiology_gene_start(enabled) == ParametricPolicy.physiology_gene_start(base)
    assert ParametricPolicy.subject_object_intent_gene_start(enabled) == ParametricPolicy.subject_object_intent_gene_start(base)
    assert ParametricPolicy.subject_object_movement_gene_start(enabled) == ParametricPolicy.subject_object_movement_gene_start(base)


def test_enabled_entity_birth_uses_transmitted_pre_mutation_allele_and_debits_energy() -> None:
    from se.runtime.natal_dispersal import settle_natal_dispersal

    cfg = _enabled_cfg(max_distance=4.0, energy_per_distance=0.05)
    entities = EntityState(cfg)
    parent = 0
    entities.primary_subject_id[parent] = np.uint64(1001)
    gene = ParametricPolicy.natal_dispersal_gene_index(cfg)
    assert gene is not None
    entities.genotype[parent, gene] = np.float32(1.0)

    request, allocation = _birth_request(entities, [parent], tick=7)
    child_id = int(allocation.offspring_entity_ids[0])
    inherited = entities.genotype[parent].copy()
    baseline_endowment = float(np.asarray(offspring_energy_endowment(entities.genotype[[parent]], cfg))[0])

    # Compute the expected enabled settlement from the same production seam.
    from se.random_api import RandomContext, Stream, normal
    from se.runtime.state import _wrap_periodic_float32
    ctx = RandomContext(cfg.run.seed, request.tick, phase=70, stream=Stream.REPRODUCTION)
    ids = np.asarray([child_id], dtype=np.uint64)
    base_x = entities.x[[parent]] + normal(ctx, ids, 0.0, 0.35, 0).astype(np.float32)
    base_y = entities.y[[parent]] + normal(ctx, ids, 0.0, 0.35, 2).astype(np.float32)
    base_x = _wrap_periodic_float32(base_x.astype(np.float32), cfg.world.width)
    base_y = _wrap_periodic_float32(base_y.astype(np.float32), cfg.world.height)
    expected = settle_natal_dispersal(
        cfg=cfg,
        child_entity_ids=ids,
        base_x=base_x,
        base_y=base_y,
        transmitted_allele=inherited[[gene]],
        offspring_energy=np.asarray([baseline_endowment], dtype=np.float32),
        tick=request.tick,
    )

    _, newborns = entities.commit_births(allocation, mutation_std=0.0)
    child = int(newborns[0])
    assert entities.genotype[child, gene] == inherited[gene]
    assert entities.x[child].tobytes() == np.asarray(expected.final_x[0], dtype=np.float32).tobytes()
    assert entities.y[child].tobytes() == np.asarray(expected.final_y[0], dtype=np.float32).tobytes()
    assert float(expected.realized_distance[0]) > 0.0
    assert float(expected.energy_debit[0]) > 0.0
    assert float(entities.energy[child]) == pytest.approx(float(expected.energy_after[0]), abs=2e-6)
    assert float(entities.energy[child]) < baseline_endowment


def test_two_parent_tail_locus_reuses_caller_order_neutral_fixed_locus_recombination() -> None:
    cfg = _enabled_cfg(max_distance=4.0, energy_per_distance=0.05)
    entities = EntityState(cfg)
    entities.primary_subject_id[:2] = np.asarray([1001, 1002], dtype=np.uint64)
    gene = ParametricPolicy.natal_dispersal_gene_index(cfg)
    assert gene is not None
    entities.genotype[0, gene] = np.float32(-1.0)
    entities.genotype[1, gene] = np.float32(1.0)
    child_id = int(entities.next_entity_id)

    expected_ab = recombine_entity_scalar_loci(
        cfg=FixedLocusRecombinationConfig(schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True),
        parent_a_alleles=entities.genotype[0],
        parent_b_alleles=entities.genotype[1],
        parent_a_entity_id=int(entities.entity_id[0]),
        parent_a_subject_id=int(entities.primary_subject_id[0]),
        parent_b_entity_id=int(entities.entity_id[1]),
        parent_b_subject_id=int(entities.primary_subject_id[1]),
        run_seed=int(cfg.run.seed),
        child_entity_id=child_id,
    ).child_alleles
    expected_ba = recombine_entity_scalar_loci(
        cfg=FixedLocusRecombinationConfig(schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True),
        parent_a_alleles=entities.genotype[1],
        parent_b_alleles=entities.genotype[0],
        parent_a_entity_id=int(entities.entity_id[1]),
        parent_a_subject_id=int(entities.primary_subject_id[1]),
        parent_b_entity_id=int(entities.entity_id[0]),
        parent_b_subject_id=int(entities.primary_subject_id[0]),
        run_seed=int(cfg.run.seed),
        child_entity_id=child_id,
    ).child_alleles
    np.testing.assert_array_equal(expected_ab, expected_ba)

    parentage = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([0], dtype=np.int32),
        parent_b_indices=np.asarray([1], dtype=np.int32),
        parent_a_entity_ids=entities.entity_id[[0]],
        parent_a_subject_ids=entities.primary_subject_id[[0]],
        parent_b_entity_ids=entities.entity_id[[1]],
        parent_b_subject_ids=entities.primary_subject_id[[1]],
        birth_request_indices=np.asarray([0], dtype=np.int32),
    )
    request = BirthRequestPlan(
        source_rows=np.asarray([0], dtype=np.int32),
        parent_indices=np.asarray([0], dtype=np.int32),
        parent_entity_ids=entities.entity_id[[0]].copy(),
        parent_subject_ids=entities.primary_subject_id[[0]].copy(),
        tick=9,
        genetic_parentage=parentage,
        capacity_arbitration=str(cfg.entities.reproduction_capacity_arbitration),
        capacity_candidate_count=1,
        capacity_available_slots=len(entities.free_slots),
    )
    allocation = plan_birth_allocations(request, entities.free_slots, int(entities.next_entity_id), entities.free_slot_version)
    _, newborns = entities.commit_births(allocation, mutation_std=0.0)
    np.testing.assert_array_equal(entities.genotype[int(newborns[0])], expected_ab)
    assert entities.genotype[int(newborns[0]), gene] in (entities.genotype[0, gene], entities.genotype[1, gene])


def test_settlement_is_child_local_and_batch_order_invariant() -> None:
    from se.runtime.natal_dispersal import settle_natal_dispersal

    cfg = _enabled_cfg(max_distance=4.0, energy_per_distance=0.05)
    ids = np.asarray([101, 202, 303, 404], dtype=np.uint64)
    x = np.asarray([20.0, 40.0, 60.0, 80.0], dtype=np.float32)
    y = np.asarray([21.0, 41.0, 61.0, 81.0], dtype=np.float32)
    allele = np.asarray([-0.5, 0.0, 0.5, 1.0], dtype=np.float32)
    energy = np.asarray([2.0, 2.0, 2.0, 2.0], dtype=np.float32)
    left = settle_natal_dispersal(cfg=cfg, child_entity_ids=ids, base_x=x, base_y=y, transmitted_allele=allele, offspring_energy=energy, tick=33)
    order = np.asarray([2, 0, 3, 1], dtype=np.int64)
    inv = np.argsort(order)
    right = settle_natal_dispersal(cfg=cfg, child_entity_ids=ids[order], base_x=x[order], base_y=y[order], transmitted_allele=allele[order], offspring_energy=energy[order], tick=33)
    for field in ("final_x", "final_y", "requested_distance", "affordable_distance", "realized_distance", "energy_debit", "energy_after"):
        np.testing.assert_array_equal(getattr(left, field), getattr(right, field)[inv])


def test_enabled_checkpoint_roundtrip_preserves_config_genome_and_positions(tmp_path: Path) -> None:
    cfg = _enabled_cfg(max_distance=4.0, energy_per_distance=0.05)
    cfg = replace(
        cfg,
        run=replace(cfg.run, ticks=2, metrics_period=100, checkpoint_period=100),
        world=replace(cfg.world, initial_entities=4, max_entities=8),
    )
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    try:
        gene = ParametricPolicy.natal_dispersal_gene_index(cfg)
        assert gene == 136
        assert sim.entities.genotype.shape == (8, 137)
        before_genotype = sim.entities.genotype.copy()
        before_x = sim.entities.x.copy()
        before_y = sim.entities.y.copy()
        checkpoint = sim.save_full_checkpoint(tmp_path / "natal-dispersal.sechk")
    finally:
        _close(sim)

    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu", until_tick=2)
    try:
        assert restored.cfg.entities.natal_dispersal_schema == ENABLED_SCHEMA
        assert restored.cfg.entities.natal_dispersal_max_distance == 4.0
        assert restored.cfg.entities.natal_dispersal_energy_per_distance == 0.05
        assert ParametricPolicy.natal_dispersal_gene_index(restored.cfg) == 136
        np.testing.assert_array_equal(restored.entities.genotype, before_genotype)
        np.testing.assert_array_equal(restored.entities.x, before_x)
        np.testing.assert_array_equal(restored.entities.y, before_y)
    finally:
        _close(restored)


def test_disabled_real_birth_keeps_historical_placement_and_skips_settlement(monkeypatch) -> None:
    from se.random_api import RandomContext, Stream, normal
    from se.runtime import state as state_module
    from se.runtime.state import _wrap_periodic_float32

    cfg = load_config(CONFIG)
    entities = EntityState(cfg)
    parent = 0
    entities.primary_subject_id[parent] = np.uint64(1001)
    request, allocation = _birth_request(entities, [parent], tick=13)
    ids = allocation.offspring_entity_ids.copy()
    ctx = RandomContext(cfg.run.seed, request.tick, phase=70, stream=Stream.REPRODUCTION)
    expected_x = entities.x[[parent]] + normal(ctx, ids, 0.0, 0.35, 0).astype(np.float32)
    expected_y = entities.y[[parent]] + normal(ctx, ids, 0.0, 0.35, 2).astype(np.float32)
    expected_x = _wrap_periodic_float32(expected_x.astype(np.float32), cfg.world.width)
    expected_y = _wrap_periodic_float32(expected_y.astype(np.float32), cfg.world.height)

    def _forbidden(**kwargs):
        raise AssertionError("disabled birth called natal dispersal settlement")

    monkeypatch.setattr(state_module, "settle_natal_dispersal", _forbidden)
    _, newborns = entities.commit_births(allocation, mutation_std=0.0)
    child = int(newborns[0])
    assert entities.genotype.shape[1] == 136
    assert entities.x[child].tobytes() == expected_x[0].tobytes()
    assert entities.y[child].tobytes() == expected_y[0].tobytes()


def test_energy_affordability_and_boundary_semantics_are_physical() -> None:
    from se.runtime.natal_dispersal import settle_natal_dispersal

    cfg = _enabled_cfg(max_distance=8.0, energy_per_distance=0.05)
    low = settle_natal_dispersal(
        cfg=cfg,
        child_entity_ids=np.asarray([9001], dtype=np.uint64),
        base_x=np.asarray([128.0], dtype=np.float32),
        base_y=np.asarray([128.0], dtype=np.float32),
        transmitted_allele=np.asarray([1.0], dtype=np.float32),
        offspring_energy=np.asarray([0.10], dtype=np.float32),
        tick=17,
    )
    assert float(low.requested_distance[0]) == 8.0
    assert float(low.affordable_distance[0]) == pytest.approx(2.0)
    assert float(low.realized_distance[0]) == pytest.approx(2.0, abs=2e-5)
    assert float(low.energy_debit[0]) == pytest.approx(0.10, abs=2e-6)
    assert 0.0 <= float(low.energy_after[0]) <= 2e-6

    edge_cfg = _enabled_cfg(max_distance=8.0, energy_per_distance=0.05)
    periodic = settle_natal_dispersal(
        cfg=edge_cfg,
        child_entity_ids=np.asarray([8801], dtype=np.uint64),
        base_x=np.asarray([255.8], dtype=np.float32),
        base_y=np.asarray([255.7], dtype=np.float32),
        transmitted_allele=np.asarray([1.0], dtype=np.float32),
        offspring_energy=np.asarray([10.0], dtype=np.float32),
        tick=55,
    )
    assert 0.0 <= float(periodic.final_x[0]) < edge_cfg.world.width
    assert 0.0 <= float(periodic.final_y[0]) < edge_cfg.world.height
    assert float(periodic.realized_distance[0]) == pytest.approx(float(periodic.affordable_distance[0]), abs=2e-5)

    nonperiodic_cfg = replace(edge_cfg, world=replace(edge_cfg.world, periodic=False))
    validate_config(nonperiodic_cfg)
    clipped = settle_natal_dispersal(
        cfg=nonperiodic_cfg,
        child_entity_ids=np.asarray([8801], dtype=np.uint64),
        base_x=np.asarray([255.8], dtype=np.float32),
        base_y=np.asarray([255.7], dtype=np.float32),
        transmitted_allele=np.asarray([1.0], dtype=np.float32),
        offspring_energy=np.asarray([10.0], dtype=np.float32),
        tick=55,
    )
    assert 0.0 <= float(clipped.final_x[0]) <= nonperiodic_cfg.world.width
    assert 0.0 <= float(clipped.final_y[0]) <= nonperiodic_cfg.world.height
    assert float(clipped.realized_distance[0]) <= float(clipped.affordable_distance[0]) + 2e-5
    assert float(clipped.energy_debit[0]) == pytest.approx(
        float(clipped.realized_distance[0]) * nonperiodic_cfg.entities.natal_dispersal_energy_per_distance,
        abs=2e-6,
    )


def test_gene_persistence_labels_enabled_natal_locus_as_life_history() -> None:
    from se.analysis.gene_persistence import _labels

    # gene_persistence is an integrated-genome analysis and its historical
    # labeler assumes the K3/integrated blocks are present.  Enable natal
    # dispersal on that supported config rather than broadening its scope here.
    base = load_config(ROOT / "studies/d1p_integrated_ecological_subject_v1/frozen/source/source_config.json")
    cfg = replace(
        base,
        entities=replace(
            base.entities,
            natal_dispersal_schema=ENABLED_SCHEMA,
            natal_dispersal_max_distance=4.0,
            natal_dispersal_energy_per_distance=0.05,
        ),
    )
    validate_config(cfg)
    names, blocks = _labels(cfg)
    gene = ParametricPolicy.natal_dispersal_gene_index(cfg)
    assert gene is not None
    assert len(names) == ParametricPolicy.genome_size_for_config(cfg)
    assert names[gene] == "life_history.natal_dispersal"
    assert blocks[gene] == "life_history"
