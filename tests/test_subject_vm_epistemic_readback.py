from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from se.knowledge.epistemic_packet import dequantize_thought_token, quantize_thought_token
from se.knowledge.epistemic_readback import (
    epistemic_readback_eligible_copy_counts,
    materialize_epistemic_readback_tokens,
    select_epistemic_readback_contents,
)
from se.knowledge.epistemic_storage import ThoughtTokenPayloadStore
from se.knowledge.storage import KnowledgeArena
from se.knowledge.types import ACQUISITION_TRANSFER
from se.runtime.subject_vm_epistemic_readback import prepare_epistemic_readback_transition
from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_EPISTEMIC_READBACK_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    SubjectVMEpistemicReadbackConfig,
    SubjectVMEpistemicReadbackPhysicalCostConfig,
    SubjectVMRuntime,
)
from se.subject_vm.config import validate_subject_vm_config
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.runtime import RUNTIME_SCHEMA, RUNTIME_SCHEMA_V29
from se.subject_vm.storage import STORAGE_SCHEMA, STORAGE_SCHEMA_V14, SubjectVMStorage


def _readback_subject_vm_config():
    base = unified_subject_vm_capability_config()
    activation = replace(
        base.activation,
        epistemic_ingress=SubjectVMEpistemicIngressConfig(
            schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
            enabled=True,
        ),
    )
    readback = SubjectVMEpistemicReadbackConfig(
        schema=SUBJECT_VM_EPISTEMIC_READBACK_SCHEMA,
        enabled=True,
        query_width=24,
        query_clip=8.0,
        request_threshold=0.5,
        similarity_threshold=0.8,
        max_query_paths=16,
        max_request_paths=16,
        physical_cost=SubjectVMEpistemicReadbackPhysicalCostConfig(
            schema=SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_SCHEMA,
            enabled=True,
            projection_path_cost_units=2,
            search_copy_cost_units=1,
            read_base_cost_units=2,
            read_per_coordinate_cost_units=1,
            ingress_cost_units=3,
            energy_per_cost_unit=7.8125e-6,
        ),
    )
    cfg = replace(base, activation=activation, epistemic_readback=readback)
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(cfg=None):
    cfg = _readback_subject_vm_config() if cfg is None else cfg
    entity_ids = np.asarray([101], dtype=np.uint64)
    subject_ids = np.asarray([201], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert runtime.storage is not None
    return runtime, entity_ids, subject_ids


def _install_query_structure(runtime: SubjectVMRuntime, *, request_value: float = 0.6) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :2] = True
    storage.node_state[0, 0, 0] = np.float32(1.0)
    storage.node_state[0, 1, 0] = np.float32(request_value)
    storage.node_epistemic_query_port[0, 0] = np.int16(0)
    storage.node_epistemic_query_gate[0, 0] = np.float32(1.0)
    storage.node_epistemic_request_gate[0, 1] = np.float32(1.0)
    storage.validate_internal()


def _knowledge_with_content(*, duplicate: bool = False, tie: bool = False):
    arena = KnowledgeArena(initial_capacity=8)
    store = ThoughtTokenPayloadStore()
    holder = 201
    first_q = quantize_thought_token(np.asarray([1.0] + [0.0] * 23, dtype=np.float32))
    first = store.intern(holder_subject_id=holder, payload_q=first_q)

    def append(content_id: int, payload_source: int, receive_tick: int = 1):
        copy_id = arena.append(
            holder_subject_id=holder,
            content_id=content_id,
            source_subject_id=301 + payload_source,
            confidence=0.0,
            sample_count=0,
            created_tick=receive_tick,
            last_verified_tick=0,
            encoded_bytes=64,
            acquisition_kind=ACQUISITION_TRANSFER,
        )
        store.record_copy(
            copy_id=copy_id,
            local_content_id=content_id,
            holder_subject_id=holder,
            source_subject_id=301 + payload_source,
            source_action_event_id=401 + payload_source,
            physical_signal_event_id=501 + payload_source,
            receive_tick=receive_tick,
            transport_confidence=1.0,
        )
        return copy_id

    append(first, 0)
    if duplicate:
        append(first, 1)
    second = None
    if tie:
        second_q = quantize_thought_token(
            np.asarray([2.0] + [0.0] * 23, dtype=np.float32)
        )
        second = store.intern(holder_subject_id=holder, payload_q=second_q)
        assert second != first
        append(second, 2)
    return arena, store, first, second


def _simulation(runtime, arena, store, *, tick: int = 2):
    return SimpleNamespace(
        subject_vm=runtime,
        knowledge=SimpleNamespace(arena=arena, epistemic_payload_store=store),
        entities=SimpleNamespace(primary_subject_id=np.asarray([201], dtype=np.uint64)),
        tick=tick,
    )


def test_enabled_contract_requires_existing_epistemic_ingress():
    base = unified_subject_vm_capability_config()
    readback = replace(
        _readback_subject_vm_config().epistemic_readback,
    )
    with pytest.raises(ValueError, match="existing25D epistemic ingress"):
        validate_subject_vm_config(replace(base, epistemic_readback=readback))


def test_projection_is_independent_24d_query_plus_scalar_request():
    runtime, _, _ = _runtime()
    _install_query_structure(runtime)
    batch = runtime.project_epistemic_query(np.asarray([0], dtype=np.int32))
    assert batch.query_values.shape == (1, 24)
    assert batch.query_values[0, 0] == pytest.approx(1.0)
    assert np.count_nonzero(batch.query_values[0, 1:]) == 0
    assert batch.request_values[0] == pytest.approx(0.6)
    assert batch.requested.tolist() == [True]
    assert batch.query_path_count.tolist() == [1]
    assert batch.request_path_count.tolist() == [1]
    assert batch.projection_cost_units.tolist() == [4]


def test_duplicate_copies_pay_scan_but_collapse_before_ranking():
    arena, store, first, _ = _knowledge_with_content(duplicate=True)
    counts = epistemic_readback_eligible_copy_counts(
        arena, store,
        holder_subject_ids=np.asarray([201], dtype=np.uint64), tick=2,
    )
    assert counts.tolist() == [2]
    selection = select_epistemic_readback_contents(
        arena, store,
        rows=np.asarray([0], dtype=np.int32),
        holder_subject_ids=np.asarray([201], dtype=np.uint64),
        tick=2,
        query_values=np.asarray([[1.0] + [0.0] * 23], dtype=np.float32),
        requested=np.asarray([True]), similarity_threshold=0.8,
    )
    assert selection.eligible_copy_counts.tolist() == [2]
    assert selection.ranked_content_counts.tolist() == [1]
    assert selection.selected.tolist() == [True]
    assert selection.local_content_ids.tolist() == [first]


def test_exact_distinct_content_tie_fails_closed():
    arena, store, _, _ = _knowledge_with_content(tie=True)
    selection = select_epistemic_readback_contents(
        arena, store,
        rows=np.asarray([0], dtype=np.int32),
        holder_subject_ids=np.asarray([201], dtype=np.uint64),
        tick=2,
        query_values=np.asarray([[1.0] + [0.0] * 23], dtype=np.float32),
        requested=np.asarray([True]), similarity_threshold=0.8,
    )
    assert selection.ranked_content_counts.tolist() == [2]
    assert selection.selected.tolist() == [False]
    assert selection.similarities[0] == pytest.approx(1.0)


def test_payload_materialization_requires_paid_read_ingress():
    arena, store, first, _ = _knowledge_with_content()
    selection = select_epistemic_readback_contents(
        arena, store,
        rows=np.asarray([0], dtype=np.int32),
        holder_subject_ids=np.asarray([201], dtype=np.uint64), tick=2,
        query_values=np.asarray([[1.0] + [0.0] * 23], dtype=np.float32),
        requested=np.asarray([True]), similarity_threshold=0.8,
    )
    exposed, tokens = materialize_epistemic_readback_tokens(
        store, selection, paid=np.asarray([False])
    )
    assert exposed.tolist() == [False]
    assert np.count_nonzero(tokens) == 0
    exposed, tokens = materialize_epistemic_readback_tokens(
        store, selection, paid=np.asarray([True])
    )
    assert exposed.tolist() == [True]
    np.testing.assert_array_equal(
        tokens[0], dequantize_thought_token(store.payload(first))
    )


def test_staged_reservation_fail_close_and_success_overlay():
    scale = 7.8125e-6
    cases = (
        (3.5 * scale, (0, 0, 0, 0), False),
        (4.5 * scale, (4, 0, 0, 0), False),
        (5.5 * scale, (4, 1, 0, 0), False),
        (34.0 * scale, (4, 1, 26, 3), True),
    )
    for available, expected_units, expected_exposed in cases:
        runtime, _, _ = _runtime()
        _install_query_structure(runtime)
        arena, store, first, _ = _knowledge_with_content()
        simulation = _simulation(runtime, arena, store)
        inputs = np.arange(111, dtype=np.float32)[None, :]
        result = prepare_epistemic_readback_transition(
            simulation,
            rows=np.asarray([0], dtype=np.int32), input_values=inputs,
            available_energy=np.asarray([available], dtype=np.float64),
            excluded_content_ids=(frozenset(),),
        )
        actual = (
            int(result.cost_batch.projection_cost_units[0]),
            int(result.cost_batch.search_cost_units[0]),
            int(result.cost_batch.read_cost_units[0]),
            int(result.cost_batch.ingress_cost_units[0]),
        )
        assert actual == expected_units
        assert result.exposed.tolist() == [expected_exposed]
        np.testing.assert_array_equal(result.input_values[:, :86], inputs[:, :86])
        if expected_exposed:
            assert result.selected_content_ids.tolist() == [first]
            assert result.input_values[0, 86] == pytest.approx(1.0)
            np.testing.assert_array_equal(
                result.input_values[0, 87:], dequantize_thought_token(store.payload(first))
            )
        else:
            np.testing.assert_array_equal(result.input_values, inputs)


def test_same_chain_exclusion_keeps_scan_cost_but_prevents_second_exposure():
    runtime, _, _ = _runtime()
    _install_query_structure(runtime)
    arena, store, _, _ = _knowledge_with_content()
    simulation = _simulation(runtime, arena, store)
    inputs = np.zeros((1, 111), dtype=np.float32)
    first = prepare_epistemic_readback_transition(
        simulation, rows=np.asarray([0], dtype=np.int32), input_values=inputs,
        available_energy=np.asarray([1.0], dtype=np.float64),
        excluded_content_ids=(frozenset(),),
    )
    assert first.exposed.tolist() == [True]
    second = prepare_epistemic_readback_transition(
        simulation, rows=np.asarray([0], dtype=np.int32), input_values=inputs,
        available_energy=first.remaining_energy,
        excluded_content_ids=first.excluded_content_ids,
    )
    assert second.eligible_copy_counts.tolist() == [1]
    assert second.cost_batch.search_cost_units.tolist() == [1]
    assert second.exposed.tolist() == [False]


def test_storage_v14_and_runtime_v29_restore_new_fields_disabled():
    cfg = _readback_subject_vm_config()
    runtime, entity_ids, subject_ids = _runtime(cfg)
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    assert snapshot["schema"] == RUNTIME_SCHEMA
    assert snapshot["storage"]["schema"] == STORAGE_SCHEMA

    legacy = deepcopy(snapshot)
    legacy["schema"] = RUNTIME_SCHEMA_V29
    legacy.pop("epistemic_readback_accounting", None)
    legacy["storage"]["schema"] = STORAGE_SCHEMA_V14
    for name in (
        "node_epistemic_query_port",
        "node_epistemic_query_gate",
        "node_epistemic_request_gate",
    ):
        legacy["storage"]["arrays"].pop(name)
    restored = SubjectVMRuntime.restore(
        cfg, entity_capacity=1, payload=legacy,
        alive=np.asarray([True]), entity_ids=entity_ids, subject_ids=subject_ids,
    )
    assert restored.storage is not None
    assert np.all(restored.storage.node_epistemic_query_port == -1)
    assert np.all(restored.storage.node_epistemic_query_gate == 0.0)
    assert np.all(restored.storage.node_epistemic_request_gate == 0.0)
    assert restored.epistemic_readback_accounting.projection_calls == 0

    malformed = deepcopy(snapshot)
    malformed.pop("epistemic_readback_accounting")
    with pytest.raises(ValueError, match="missing epistemic_readback_accounting"):
        SubjectVMRuntime.restore(
            cfg, entity_capacity=1, payload=malformed,
            alive=np.asarray([True]), entity_ids=entity_ids, subject_ids=subject_ids,
        )


def test_two_transitions_accumulate_and_world_settle_once():
    from se.runtime.state import StepStats
    from se.runtime.subject_vm_epistemic_readback_cost import (
        add_subject_vm_epistemic_readback_physical_cost,
    )

    runtime, _, _ = _runtime()
    _install_query_structure(runtime)
    arena, store, _, _ = _knowledge_with_content()
    simulation = _simulation(runtime, arena, store)
    inputs = np.zeros((1, 111), dtype=np.float32)
    first = prepare_epistemic_readback_transition(
        simulation, rows=np.asarray([0], dtype=np.int32), input_values=inputs,
        available_energy=np.asarray([1.0], dtype=np.float64),
        excluded_content_ids=(frozenset(),),
    )
    second = prepare_epistemic_readback_transition(
        simulation, rows=np.asarray([0], dtype=np.int32), input_values=inputs,
        available_energy=first.remaining_energy,
        excluded_content_ids=first.excluded_content_ids,
    )
    accumulated = runtime.epistemic_readback_physical_cost_for_rows(
        np.asarray([0], dtype=np.int32), tick=2
    )
    assert accumulated.projection_cost_units.tolist() == [8]
    assert accumulated.search_cost_units.tolist() == [2]
    assert accumulated.read_cost_units.tolist() == [26]
    assert accumulated.ingress_cost_units.tolist() == [3]
    assert accumulated.total_cost_units.tolist() == [39]
    assert runtime.epistemic_readback_accounting.projection_cost_units == 0

    stats = StepStats()
    settled = add_subject_vm_epistemic_readback_physical_cost(
        simulation, np.asarray([0], dtype=np.int32), np.asarray([0.25]), stats
    )
    scale = 7.8125e-6
    assert settled.tolist() == pytest.approx([0.25 + 39 * scale])
    assert stats.subject_vm_epistemic_readback_projection_cost_units == 8
    assert stats.subject_vm_epistemic_readback_search_cost_units == 2
    assert stats.subject_vm_epistemic_readback_read_cost_units == 26
    assert stats.subject_vm_epistemic_readback_ingress_cost_units == 3
    assert stats.subject_vm_epistemic_readback_physical_cost_units == 39
    assert stats.subject_vm_epistemic_readback_physical_energy == pytest.approx(39 * scale)
    assert runtime.epistemic_readback_accounting.projection_cost_units == 8
    assert runtime.epistemic_readback_accounting.search_cost_units == 2
    assert runtime.epistemic_readback_accounting.read_cost_units == 26
    assert runtime.epistemic_readback_accounting.ingress_cost_units == 3
    assert runtime.last_epistemic_readback_physical_cost_batch is None

    second_stats = StepStats()
    unchanged = add_subject_vm_epistemic_readback_physical_cost(
        simulation, np.asarray([0], dtype=np.int32), np.asarray([0.25]), second_stats
    )
    assert unchanged.tolist() == pytest.approx([0.25])
    assert second_stats.subject_vm_epistemic_readback_physical_cost_units == 0
    assert runtime.epistemic_readback_accounting.projection_cost_units == 8


def test_checkpoint_rejects_unsettled_ephemeral_readback_cost():
    runtime, _, _ = _runtime()
    _install_query_structure(runtime)
    arena, store, _, _ = _knowledge_with_content()
    simulation = _simulation(runtime, arena, store)
    prepare_epistemic_readback_transition(
        simulation, rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 111), dtype=np.float32),
        available_energy=np.asarray([1.0], dtype=np.float64),
        excluded_content_ids=(frozenset(),),
    )
    with pytest.raises(RuntimeError, match="unsettled epistemic readback"):
        runtime.snapshot_state()


def test_default_off_birth_path_never_calls_readback_mutator(monkeypatch):
    import se.subject_vm.lifecycle as lifecycle

    base = unified_subject_vm_capability_config()
    storage = SubjectVMStorage(base, 2)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([101], dtype=np.uint64),
        np.asarray([201], dtype=np.uint64),
    )
    storage.node_expressed[0, 0] = True
    called = 0

    def forbidden(*_args, **_kwargs):
        nonlocal called
        called += 1
        raise AssertionError("default-off readback mutator was called")

    monkeypatch.setattr(lifecycle, "_mutate_epistemic_readback_row", forbidden)
    lifecycle.inherit_birth_rows(
        storage,
        parent_rows=np.asarray([0], dtype=np.int32),
        child_rows=np.asarray([1], dtype=np.int32),
        child_entity_ids=np.asarray([102], dtype=np.uint64),
        child_subject_ids=np.asarray([202], dtype=np.uint64),
        accounting=lifecycle.SubjectVMThoughtEventRecallAccounting(),
        topology_evolution_accounting=lifecycle.SubjectVMTopologyEvolutionAccounting(),
        node_local_mutation_linkage_accounting=lifecycle.SubjectVMNodeLocalMutationLinkageAccounting(),
        feedback_ingress_accounting=lifecycle.SubjectVMFeedbackIngressAccounting(),
        feedback_plasticity_accounting=lifecycle.SubjectVMFeedbackPlasticityAccounting(),
        signal_projection_accounting=lifecycle.SubjectVMSignalProjectionAccounting(),
        signal_target_projection_accounting=lifecycle.SubjectVMSignalTargetProjectionAccounting(),
    )
    assert called == 0
    assert np.all(storage.node_epistemic_query_port[1] == -1)
    assert np.all(storage.node_epistemic_query_gate[1] == 0.0)
    assert np.all(storage.node_epistemic_request_gate[1] == 0.0)


def _prepare_paired_simulation_readback_fixture(tmp_path, *, backend: str):
    from dataclasses import replace
    from tests.test_knowledge_epistemic_packet_substrate import _epistemic_sim_cfg_for_unit
    from se.cfg import validate_config
    from se.runtime.sim import Simulation

    base = _epistemic_sim_cfg_for_unit(tmp_path)
    cfg = replace(
        base,
        subject_vm=replace(
            base.subject_vm,
            epistemic_readback=_readback_subject_vm_config().epistemic_readback,
        ),
    )
    validate_config(cfg)
    control = Simulation(cfg, tmp_path / f"control-{backend}", backend=backend)
    treated = Simulation(cfg, tmp_path / f"treated-{backend}", backend=backend)
    row = 0
    for sim in (control, treated):
        holder = int(sim.entities.primary_subject_id[row])
        sim.entities.knowledge_capacity_bytes[row] = 256
        store = sim.knowledge.epistemic_payload_store
        assert store is not None
        payload = quantize_thought_token(
            np.asarray([1.0] + [0.0] * 23, dtype=np.float32)
        )
        content_id = store.intern(holder_subject_id=holder, payload_q=payload)
        copy_id = sim.knowledge.arena.append(
            holder_subject_id=holder,
            content_id=content_id,
            source_subject_id=holder + 1000,
            confidence=0.0,
            sample_count=0,
            created_tick=0,
            last_verified_tick=0,
            encoded_bytes=64,
            acquisition_kind=ACQUISITION_TRANSFER,
        )
        store.record_copy(
            copy_id=copy_id,
            local_content_id=content_id,
            holder_subject_id=holder,
            source_subject_id=holder + 1000,
            source_action_event_id=9001,
            physical_signal_event_id=9002,
            receive_tick=0,
            transport_confidence=1.0,
        )
        storage = sim.subject_vm.storage
        assert storage is not None
        storage.node_expressed[row, :2] = True
        storage.node_bias[row, 0] = np.float32(1.0)
        storage.node_bias[row, 1] = np.float32(0.6)
        storage.validate_internal()
        # The persisted copy must be older than the world boundary under test.
        sim.tick = 1
    treated_storage = treated.subject_vm.storage
    assert treated_storage is not None
    treated_storage.node_epistemic_query_port[row, 0] = np.int16(0)
    treated_storage.node_epistemic_query_gate[row, 0] = np.float32(1.0)
    treated_storage.node_epistemic_request_gate[row, 1] = np.float32(1.0)
    treated_storage.validate_internal()
    return control, treated, row


def test_cpu_simulation_settles_exact_accumulated_readback_energy(tmp_path):
    control, treated, row = _prepare_paired_simulation_readback_fixture(
        tmp_path, backend="cpu"
    )
    control_stats = control.step()
    treated_stats = treated.step()
    assert control_stats.subject_vm_epistemic_readback_physical_cost_units == 0
    assert treated_stats.subject_vm_epistemic_readback_projection_cost_units == 8
    assert treated_stats.subject_vm_epistemic_readback_search_cost_units == 2
    assert treated_stats.subject_vm_epistemic_readback_read_cost_units == 26
    assert treated_stats.subject_vm_epistemic_readback_ingress_cost_units == 3
    assert treated_stats.subject_vm_epistemic_readback_physical_cost_units == 39
    expected = 39 * 7.8125e-6
    assert treated_stats.subject_vm_epistemic_readback_physical_energy == pytest.approx(expected)
    assert float(control.entities.energy[row] - treated.entities.energy[row]) == pytest.approx(
        expected, abs=2.0e-7
    )
    np.testing.assert_array_equal(
        control.entities.energy[1:], treated.entities.energy[1:]
    )
    trace = treated.subject_vm.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["epistemic_readback_exposed_rows_by_step"] == (1, 0)
    assert trace["epistemic_readback_cost_units_by_step"] == (
        (4, 1, 26, 3),
        (4, 1, 0, 0),
    )


def test_gpu_simulation_uses_same_host_readback_and_settlement(tmp_path):
    from se.backend import BackendUnavailableError

    try:
        control, treated, row = _prepare_paired_simulation_readback_fixture(
            tmp_path, backend="gpu"
        )
    except BackendUnavailableError:
        pytest.skip("CUDA/CuPy unavailable for epistemic readback parity")
    control_stats = control.step()
    treated_stats = treated.step()
    assert treated_stats.subject_vm_epistemic_readback_projection_cost_units == 8
    assert treated_stats.subject_vm_epistemic_readback_search_cost_units == 2
    assert treated_stats.subject_vm_epistemic_readback_read_cost_units == 26
    assert treated_stats.subject_vm_epistemic_readback_ingress_cost_units == 3
    assert treated_stats.subject_vm_epistemic_readback_physical_cost_units == 39
    expected = 39 * 7.8125e-6
    assert treated_stats.subject_vm_epistemic_readback_physical_energy == pytest.approx(expected)
    assert float(control.entities.energy[row] - treated.entities.energy[row]) == pytest.approx(
        expected, abs=2.0e-7
    )
    trace = treated.subject_vm.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["epistemic_readback_exposed_rows_by_step"] == (1, 0)
    assert trace["epistemic_readback_cost_units_by_step"] == (
        (4, 1, 26, 3),
        (4, 1, 0, 0),
    )
