from __future__ import annotations

import copy
from dataclasses import replace
import hashlib
from pathlib import Path

import numpy as np
import pytest

from se.cfg import (
    REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA,
    REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
    load_config,
    validate_config,
)
from se.checkpointing import config_sha256
from se.evolution.lifecycle import BirthRequestPlan, canonical_genetic_parentage_plan
from se.runtime.birth_ancestry import (
    BirthAncestryEventBatch,
    empty_birth_ancestry_events,
)
from se.runtime.reproduction_pairing import apply_reproduction_genetic_exchange
from se.runtime.sim import Simulation

ROOT = Path(__file__).resolve().parents[1]
PAIRING_SCHEMA = "local-reciprocal-accepted-reproduce-hash-greedy-v1"
LEGACY_MVP_SMALL_CHECKPOINT_CONFIG_SHA256 = (
    "48b69bdc4969cda87359ca1f49d4127ddf5467c4b3b7a66047bb72c1984e922b"
)


def _request(parent_rows: list[int], entity_ids: np.ndarray, subject_ids: np.ndarray, *, tick: int = 7) -> BirthRequestPlan:
    rows = np.asarray(parent_rows, dtype=np.int32)
    return BirthRequestPlan(
        source_rows=np.arange(100, 100 + rows.size, dtype=np.int32),
        parent_indices=rows,
        parent_entity_ids=entity_ids[rows].copy(),
        parent_subject_ids=subject_ids[rows].copy(),
        tick=tick,
        capacity_arbitration="stateless-random-v1",
        capacity_candidate_count=int(rows.size),
        capacity_available_slots=int(rows.size + 3),
    )


def _apply(
    request: BirthRequestPlan,
    *,
    active: np.ndarray,
    cells: np.ndarray,
    entity_ids: np.ndarray,
    subject_ids: np.ndarray,
    seed: int = 77,
    grid_x: int = 8,
    grid_y: int = 8,
    periodic: bool = True,
    schema: str = PAIRING_SCHEMA,
) -> BirthRequestPlan:
    return apply_reproduction_genetic_exchange(
        request,
        schema=schema,
        active_indices=active,
        active_cells=cells,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        run_seed=seed,
        grid_x=grid_x,
        grid_y=grid_y,
        periodic=periodic,
    )


def _reference_pairs(
    request: BirthRequestPlan,
    active: np.ndarray,
    cells: np.ndarray,
    *,
    seed: int,
    grid_x: int,
    grid_y: int,
) -> tuple[tuple[int, int], ...]:
    cell_by_row = {int(r): int(c) for r, c in zip(active.tolist(), cells.tolist(), strict=True)}
    ids = [int(v) for v in request.parent_entity_ids.tolist()]
    actor_cells = [cell_by_row[int(row)] for row in request.parent_indices.tolist()]

    def local(a: int, b: int) -> bool:
        ax, ay = a % grid_x, a // grid_x
        bx, by = b % grid_x, b // grid_x
        dx, dy = abs(ax - bx), abs(ay - by)
        dx, dy = min(dx, grid_x - dx), min(dy, grid_y - dy)
        return dx <= 1 and dy <= 1

    edges: list[tuple[str, int, int]] = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            if local(actor_cells[i], actor_cells[j]):
                lo, hi = sorted((ids[i], ids[j]))
                key = hashlib.sha256(
                    f"{PAIRING_SCHEMA}:{seed}:{request.tick}:{lo}:{hi}".encode()
                ).hexdigest()
                edges.append((key, lo, hi))
    used: set[int] = set()
    pairs: list[tuple[int, int]] = []
    for _, a, b in sorted(edges):
        if a in used or b in used:
            continue
        used.update((a, b))
        pairs.append((a, b))
    return tuple(pairs)


def _output_pairs(request: BirthRequestPlan) -> tuple[tuple[int, int], ...]:
    plan = request.genetic_parentage
    if plan is None:
        return ()
    counts: dict[tuple[int, int], int] = {}
    for a, b in zip(plan.parent_a_entity_ids.tolist(), plan.parent_b_entity_ids.tolist(), strict=True):
        pair = (int(a), int(b))
        counts[pair] = counts.get(pair, 0) + 1
    assert all(count == 2 for count in counts.values())
    return tuple(sorted(counts))


def test_default_disabled_config_preserves_frozen_identity_and_enabled_requires_periodic() -> None:
    cfg = load_config(ROOT / "configs" / "mvp_small.json")
    assert cfg.entities.reproduction_genetic_exchange_schema == REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA
    assert config_sha256(cfg) == LEGACY_MVP_SMALL_CHECKPOINT_CONFIG_SHA256
    enabled = replace(
        cfg,
        entities=replace(
            cfg.entities,
            reproduction_genetic_exchange_schema=REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
        ),
    )
    validate_config(enabled)
    with pytest.raises(ValueError, match="requires periodic"):
        validate_config(replace(enabled, world=replace(enabled.world, periodic=False)))
    with pytest.raises(ValueError, match="reproduction_genetic_exchange_schema"):
        validate_config(
            replace(cfg, entities=replace(cfg.entities, reproduction_genetic_exchange_schema="semantic-best-mate"))
        )


def test_disabled_and_no_pair_paths_return_exact_request_object() -> None:
    entity_ids = np.asarray([11, 22, 33, 44], dtype=np.uint64)
    subject_ids = np.asarray([111, 222, 333, 444], dtype=np.uint64)
    request = _request([0, 1], entity_ids, subject_ids)
    active = np.asarray([0, 1], dtype=np.int32)
    far_cells = np.asarray([0, 27], dtype=np.int32)
    assert _apply(
        request,
        active=active,
        cells=far_cells,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        schema=REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA,
    ) is request
    assert _apply(
        request,
        active=active,
        cells=far_cells,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    ) is request


def test_spatial_bucket_pairing_matches_frozen_exhaustive_reference_and_preserves_birth_request() -> None:
    rng = np.random.default_rng(901)
    capacity = 48
    entity_ids = np.arange(1001, 1001 + capacity, dtype=np.uint64)
    subject_ids = np.arange(5001, 5001 + capacity, dtype=np.uint64)
    active = np.arange(capacity, dtype=np.int32)
    for seed in (3, 9, 41, 77):
        cells = rng.integers(0, 8 * 8, size=capacity, dtype=np.int32)
        parent_rows = rng.choice(active, size=31, replace=False).astype(np.int32).tolist()
        request = _request(parent_rows, entity_ids, subject_ids, tick=13)
        output = _apply(
            request,
            active=active,
            cells=cells,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
            seed=seed,
        )
        assert _output_pairs(output) == tuple(
            sorted(_reference_pairs(request, active, cells, seed=seed, grid_x=8, grid_y=8))
        )
        np.testing.assert_array_equal(output.source_rows, request.source_rows)
        np.testing.assert_array_equal(output.parent_indices, request.parent_indices)
        np.testing.assert_array_equal(output.parent_entity_ids, request.parent_entity_ids)
        np.testing.assert_array_equal(output.parent_subject_ids, request.parent_subject_ids)
        assert output.tick == request.tick
        assert output.capacity_arbitration == request.capacity_arbitration
        assert output.capacity_candidate_count == request.capacity_candidate_count
        assert output.capacity_available_slots == request.capacity_available_slots
        if output.genetic_parentage is not None:
            assert output.genetic_parentage.birth_request_indices is not None
            assert output.genetic_parentage.size == 2 * len(_reference_pairs(request, active, cells, seed=seed, grid_x=8, grid_y=8))


@pytest.mark.parametrize(("grid_x", "grid_y"), ((1, 1), (2, 2), (2, 1)))
def test_small_periodic_grids_deduplicate_neighbor_cells_and_match_reference(
    grid_x: int, grid_y: int
) -> None:
    entity_ids = np.asarray([101, 202, 303, 404, 505], dtype=np.uint64)
    subject_ids = np.asarray([1001, 2002, 3003, 4004, 5005], dtype=np.uint64)
    active = np.arange(5, dtype=np.int32)
    cell_count = grid_x * grid_y
    cells = (np.arange(5, dtype=np.int32) % cell_count).astype(np.int32)
    request = _request([4, 1, 3, 0, 2], entity_ids, subject_ids, tick=17)
    output = _apply(
        request,
        active=active,
        cells=cells,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        seed=31,
        grid_x=grid_x,
        grid_y=grid_y,
    )
    assert _output_pairs(output) == tuple(
        sorted(
            _reference_pairs(
                request, active, cells, seed=31, grid_x=grid_x, grid_y=grid_y
            )
        )
    )


def test_pairing_is_input_permutation_invariant_and_periodic_wrap_local() -> None:
    entity_ids = np.asarray([101, 202, 303, 404], dtype=np.uint64)
    subject_ids = np.asarray([1001, 2002, 3003, 4004], dtype=np.uint64)
    active = np.arange(4, dtype=np.int32)
    # Cell 0 and cell 3 are wrapped neighbors on a 4-wide periodic grid; rows 2/3 are another local pair.
    cells = np.asarray([0, 3, 10, 11], dtype=np.int32)
    first = _request([0, 1, 2, 3], entity_ids, subject_ids, tick=5)
    second = _request([3, 1, 0, 2], entity_ids, subject_ids, tick=5)
    a = _apply(first, active=active, cells=cells, entity_ids=entity_ids, subject_ids=subject_ids, seed=19, grid_x=4, grid_y=4)
    b = _apply(second, active=active, cells=cells, entity_ids=entity_ids, subject_ids=subject_ids, seed=19, grid_x=4, grid_y=4)
    expected = tuple(sorted(_reference_pairs(first, active, cells, seed=19, grid_x=4, grid_y=4)))
    assert expected
    assert _output_pairs(a) == expected
    assert _output_pairs(b) == expected


def test_conflict_matching_gives_each_actor_at_most_one_pair_and_both_births_receive_pair() -> None:
    entity_ids = np.asarray([10, 20, 30], dtype=np.uint64)
    subject_ids = np.asarray([110, 120, 130], dtype=np.uint64)
    active = np.arange(3, dtype=np.int32)
    cells = np.asarray([9, 9, 9], dtype=np.int32)
    request = _request([0, 1, 2], entity_ids, subject_ids, tick=21)
    output = _apply(request, active=active, cells=cells, entity_ids=entity_ids, subject_ids=subject_ids, seed=8)
    expected = _reference_pairs(request, active, cells, seed=8, grid_x=8, grid_y=8)
    assert len(expected) == 1
    assert _output_pairs(output) == expected
    plan = output.genetic_parentage
    assert plan is not None and plan.birth_request_indices is not None
    assert plan.size == 2
    selected_ids = set(expected[0])
    selected_request_rows = {
        i for i, eid in enumerate(request.parent_entity_ids.tolist()) if int(eid) in selected_ids
    }
    assert set(int(v) for v in plan.birth_request_indices.tolist()) == selected_request_rows


def test_malformed_or_preexisting_parentage_fails_closed_before_allocation() -> None:
    entity_ids = np.asarray([10, 20, 30], dtype=np.uint64)
    subject_ids = np.asarray([110, 120, 130], dtype=np.uint64)
    active = np.arange(3, dtype=np.int32)
    cells = np.asarray([0, 1, 2], dtype=np.int32)
    request = _request([0, 1], entity_ids, subject_ids)
    existing = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([0], dtype=np.int32),
        parent_b_indices=np.asarray([1], dtype=np.int32),
        parent_a_entity_ids=entity_ids[[0]],
        parent_a_subject_ids=subject_ids[[0]],
        parent_b_entity_ids=entity_ids[[1]],
        parent_b_subject_ids=subject_ids[[1]],
        birth_request_indices=np.asarray([0], dtype=np.int32),
    )
    with pytest.raises(ValueError, match="preexisting genetic_parentage"):
        _apply(replace(request, genetic_parentage=existing), active=active, cells=cells, entity_ids=entity_ids, subject_ids=subject_ids)
    with pytest.raises(ValueError, match="duplicate accepted reproduction parent"):
        dup = replace(request, parent_entity_ids=np.asarray([10, 10], dtype=np.uint64))
        _apply(dup, active=active, cells=cells, entity_ids=entity_ids, subject_ids=subject_ids)
    with pytest.raises(ValueError, match="missing from active cell snapshot"):
        _apply(request, active=np.asarray([0, 2], dtype=np.int32), cells=np.asarray([0, 2], dtype=np.int32), entity_ids=entity_ids, subject_ids=subject_ids)
    stale_subjects = request.parent_subject_ids.copy(); stale_subjects[1] = np.uint64(999)
    with pytest.raises(ValueError, match="subject IDs are stale"):
        _apply(replace(request, parent_subject_ids=stale_subjects), active=active, cells=cells, entity_ids=entity_ids, subject_ids=subject_ids)


def test_empty_ancestry_endpoint_and_checkpoint_clone_legacy_restore_are_bounded(tmp_path: Path) -> None:
    empty = empty_birth_ancestry_events(12)
    assert empty.tick == 12 and empty.size == 0
    assert empty.genetic_parent_entity_ids.shape == (0, 2)
    assert empty.genetic_parent_subject_ids.shape == (0, 2)

    cfg = load_config(ROOT / "configs" / "mvp_small.json")
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    try:
        event = BirthAncestryEventBatch(
            tick=0,
            child_entity_ids=np.asarray([900], dtype=np.uint64),
            child_subject_ids=np.asarray([1900], dtype=np.uint64),
            genetic_parent_count=np.asarray([2], dtype=np.uint8),
            genetic_parent_entity_ids=np.asarray([[10, 20]], dtype=np.uint64),
            genetic_parent_subject_ids=np.asarray([[110, 120]], dtype=np.uint64),
        )
        sim.last_birth_ancestry_events = event
        checkpoint = sim.save_full_checkpoint(tmp_path / "ancestry-endpoint.sechk")
        clone = sim.clone(tmp_path / "clone")
        restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
        try:
            for candidate in (clone, restored):
                assert candidate.last_birth_ancestry_events.tick == 0
                np.testing.assert_array_equal(candidate.last_birth_ancestry_events.child_entity_ids, event.child_entity_ids)
                np.testing.assert_array_equal(candidate.last_birth_ancestry_events.genetic_parent_entity_ids, event.genetic_parent_entity_ids)
        finally:
            for candidate in (clone, restored):
                candidate.metrics.close(); candidate.evolution_progress.close(); candidate.knowledge.close()

        legacy_state = copy.deepcopy(sim._full_checkpoint_state())
        legacy_state.pop("last_birth_ancestry_events")
        legacy = Simulation(cfg, tmp_path / "legacy", backend="cpu")
        try:
            legacy._restore_full_checkpoint_state(legacy_state)
            assert legacy.last_birth_ancestry_events.tick == sim.tick
            assert legacy.last_birth_ancestry_events.size == 0
        finally:
            legacy.metrics.close(); legacy.evolution_progress.close(); legacy.knowledge.close()
    finally:
        sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def test_simulation_source_wires_pairing_after_resolver_and_ancestry_after_heredity() -> None:
    source = (ROOT / "src/se/runtime/sim.py").read_text(encoding="utf-8")
    pairing = source.index(
        "birth_requests = prepare_birth_requests(self, resolution_plan.birth_requests, snapshot)"
    )
    allocation = source.index("birth_allocation = plan_birth_allocations(", pairing)
    staged = source.index("stage_birth_allocation(self, birth_allocation)", allocation)
    heredity = source.index("commit_subject_vm_birth_runtime(", staged)
    debit = source.index("settle_reproduction_parent_debits(", heredity)
    assert pairing < allocation < staged < heredity < debit

    runtime = (ROOT / "src/se/runtime/birth_runtime.py").read_text(encoding="utf-8")
    prepare = runtime.index("def prepare_birth_requests(")
    apply_pairing = runtime.index("return apply_reproduction_genetic_exchange(", prepare)
    commit = runtime.index("def commit_subject_vm_birth_runtime(")
    inherit = runtime.index("inherit_subject_vm_births_from_allocation(", commit)
    ancestry = runtime.index("materialize_birth_ancestry_events(", inherit)
    assert prepare < apply_pairing < commit < inherit < ancestry


def test_enabled_runtime_pairing_changes_only_heredity_for_same_accepted_births(tmp_path: Path) -> None:
    from se.execution import DeterministicActionConflictResolver

    class ForcedAcceptedBirths:
        scientific_safe = True

        def __init__(self, cfg) -> None:
            self.cfg = cfg
            self.base = DeterministicActionConflictResolver(cfg)

        def resolve(self, snapshot, intents, harvest_allocator):
            plan = self.base.resolve(snapshot, intents, harvest_allocator)
            parents = np.asarray([0, 1], dtype=np.int32)
            source_rows = np.asarray(
                [int(np.flatnonzero(intents.carrier_index == parent)[0]) for parent in parents],
                dtype=np.int32,
            )
            request = BirthRequestPlan(
                source_rows=source_rows,
                parent_indices=parents,
                parent_entity_ids=np.asarray(snapshot.entity_id)[parents].astype(np.uint64, copy=True),
                parent_subject_ids=np.asarray(snapshot.primary_subject_id)[parents].astype(np.uint64, copy=True),
                tick=int(intents.submit_tick),
                capacity_arbitration=self.cfg.entities.reproduction_capacity_arbitration,
                capacity_candidate_count=2,
                capacity_available_slots=int(snapshot.free_slot_count),
            )
            return replace(plan, birth_requests=request)

    base = load_config(ROOT / "configs" / "mvp_small.json")
    base = replace(
        base,
        run=replace(base.run, ticks=1, metrics_period=100, checkpoint_period=100),
        world=replace(base.world, initial_entities=4, max_entities=8),
    )
    enabled = replace(
        base,
        entities=replace(
            base.entities,
            reproduction_genetic_exchange_schema=REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
        ),
    )
    validate_config(enabled)

    results = {}
    for name, cfg in (("disabled", base), ("enabled", enabled)):
        sim = Simulation(
            cfg,
            tmp_path / name,
            backend="cpu",
            conflict_resolver=ForcedAcceptedBirths(cfg),
        )
        try:
            sim.entities.x[[0, 1]] = np.float32(1.0)
            sim.entities.y[[0, 1]] = np.float32(1.0)
            sim.entities.energy[[0, 1]] = np.float32(cfg.entities.max_energy)
            sim.entities.fertility[[0, 1]] = np.float32(1.0)
            sim.step()
            alloc = sim.last_birth_allocation
            assert alloc.size == 2
            newborns = alloc.slots
            results[name] = {
                "parent_energy": sim.entities.energy[[0, 1]].copy(),
                "parent_fertility": sim.entities.fertility[[0, 1]].copy(),
                "child_x": sim.entities.x[newborns].copy(),
                "child_y": sim.entities.y[newborns].copy(),
                "child_energy": sim.entities.energy[newborns].copy(),
                "physical_parent_ids": alloc.requests.parent_entity_ids.copy(),
                "capacity": (
                    alloc.requests.capacity_arbitration,
                    alloc.requests.capacity_candidate_count,
                    alloc.requests.capacity_available_slots,
                ),
                "genetic_parentage": alloc.requests.genetic_parentage,
                "ancestry": copy.deepcopy(sim.last_birth_ancestry_events),
                "births": sim.last_birth_allocation.size,
            }
        finally:
            sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()

    disabled = results["disabled"]
    paired = results["enabled"]
    assert disabled["births"] == paired["births"] == 2
    np.testing.assert_array_equal(disabled["physical_parent_ids"], paired["physical_parent_ids"])
    assert disabled["capacity"] == paired["capacity"]
    np.testing.assert_array_equal(disabled["parent_energy"], paired["parent_energy"])
    np.testing.assert_array_equal(disabled["parent_fertility"], paired["parent_fertility"])
    np.testing.assert_array_equal(disabled["child_x"], paired["child_x"])
    np.testing.assert_array_equal(disabled["child_y"], paired["child_y"])
    np.testing.assert_array_equal(disabled["child_energy"], paired["child_energy"])
    assert disabled["genetic_parentage"] is None
    assert disabled["ancestry"].size == 0
    parentage = paired["genetic_parentage"]
    assert parentage is not None and parentage.birth_request_indices is not None
    assert parentage.birth_request_indices.tolist() == [0, 1]
    assert paired["ancestry"].genetic_parent_count.tolist() == [2, 2]
    assert paired["ancestry"].genetic_parent_entity_ids.tolist() == [[1, 2], [1, 2]]
