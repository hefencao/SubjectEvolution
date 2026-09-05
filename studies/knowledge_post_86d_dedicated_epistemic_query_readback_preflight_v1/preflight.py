from __future__ import annotations

import copy
import hashlib
import inspect
import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

from se.knowledge.epistemic_packet import (
    TOKEN_WIDTH,
    dequantize_thought_token,
    quantize_thought_token,
)
from se.knowledge.epistemic_storage import ThoughtTokenPayloadStore
from se.knowledge.storage import KnowledgeArena
from se.knowledge.types import ACQUISITION_TRANSFER
from se.subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH,
    SubjectVMEpistemicIngressConfig,
    subject_vm_input_port_width,
)
from se.subject_vm.ports import build_epistemic_input_ports
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.storage import STORAGE_SCHEMA, SubjectVMStorage
import se.subject_vm.lifecycle as lifecycle
import se.subject_vm.recombination as recombination
import se.subject_vm.genome_organization as genome_organization
import se.runtime.subject_vm_activation as activation_adapter

from studies.knowledge_post_86d_dedicated_epistemic_query_readback_design_v1.design import (
    ENERGY_PER_COST_UNIT,
    INGRESS_UNITS,
    PROJECTION_PATH_COST_UNITS,
    READ_BASE_UNITS,
    READ_PER_COORDINATE_UNITS,
    REQUEST_THRESHOLD,
    SEARCH_PER_COPY_COST_UNITS,
    SIMILARITY_THRESHOLD,
    project_query,
    select_content,
)

OUT = Path(__file__).with_name("preflight.json")
NEW_FIELDS = (
    "node_epistemic_query_port",
    "node_epistemic_query_gate",
    "node_epistemic_request_gate",
)
LEGACY_STORAGE_SCHEMA = STORAGE_SCHEMA
PLANNED_STORAGE_SCHEMA = "se-subject-vm-storage-v15"


def _sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


@dataclass
class ProjectionStructuralShadow:
    """Study-local model of the three proposed whole-node structural fields."""

    entity_capacity: int
    node_capacity: int

    def __post_init__(self) -> None:
        shape = (int(self.entity_capacity), int(self.node_capacity))
        self.node_epistemic_query_port = np.full(shape, -1, dtype=np.int16)
        self.node_epistemic_query_gate = np.zeros(shape, dtype=np.float32)
        self.node_epistemic_request_gate = np.zeros(shape, dtype=np.float32)

    @classmethod
    def field_names(cls) -> tuple[str, ...]:
        return NEW_FIELDS

    def clear_rows(self, rows: np.ndarray) -> None:
        r = np.asarray(rows, dtype=np.int32)
        self.node_epistemic_query_port[r] = -1
        self.node_epistemic_query_gate[r] = 0.0
        self.node_epistemic_request_gate[r] = 0.0

    def move_rows(self, sources: np.ndarray, destinations: np.ndarray) -> None:
        src = np.asarray(sources, dtype=np.int32)
        dst = np.asarray(destinations, dtype=np.int32)
        for name in self.field_names():
            getattr(self, name)[dst] = getattr(self, name)[src]
        self.clear_rows(src)

    def inherit_single_parent(self, parents: np.ndarray, children: np.ndarray) -> None:
        p = np.asarray(parents, dtype=np.int32)
        c = np.asarray(children, dtype=np.int32)
        self.clear_rows(c)
        for name in self.field_names():
            getattr(self, name)[c] = getattr(self, name)[p]

    @classmethod
    def recombine_two_parent(
        cls,
        parent_a: "ProjectionStructuralShadow",
        parent_b: "ProjectionStructuralShadow",
        *,
        a_row: int,
        b_row: int,
        origins: np.ndarray,
    ) -> "ProjectionStructuralShadow":
        o = np.asarray(origins, dtype=np.int8)
        if o.shape != (parent_a.node_capacity,) or np.any((o != 0) & (o != 1)):
            raise ValueError("node origin mask must contain one parent index per node")
        child = cls(1, parent_a.node_capacity)
        for node, origin in enumerate(o.tolist()):
            source = parent_a if origin == 0 else parent_b
            row = int(a_row if origin == 0 else b_row)
            # All three fields move together with one node-locus origin.
            for name in cls.field_names():
                getattr(child, name)[0, node] = getattr(source, name)[row, node]
        return child

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema": PLANNED_STORAGE_SCHEMA,
            "arrays": {name: getattr(self, name).copy() for name in self.field_names()},
        }

    @classmethod
    def from_snapshot(
        cls,
        payload: dict[str, Any],
        *,
        entity_capacity: int,
        node_capacity: int,
    ) -> "ProjectionStructuralShadow":
        result = cls(entity_capacity, node_capacity)
        schema = str(payload.get("schema"))
        arrays = payload.get("arrays", {})
        if not isinstance(arrays, dict):
            raise ValueError("shadow checkpoint arrays missing")
        if schema == LEGACY_STORAGE_SCHEMA:
            # v14 predates all three fields; disabled constructor defaults are authority.
            return result
        if schema != PLANNED_STORAGE_SCHEMA:
            raise ValueError("unsupported shadow storage schema")
        for name in cls.field_names():
            if name not in arrays:
                raise ValueError(f"new schema missing {name}")
            expected = getattr(result, name)
            restored = np.asarray(arrays[name], dtype=expected.dtype)
            if restored.shape != expected.shape:
                raise ValueError(f"shape mismatch for {name}")
            setattr(result, name, restored.copy())
        return result

    def clone(self) -> "ProjectionStructuralShadow":
        return copy.deepcopy(self)


def _append_epistemic_copy(
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    *,
    holder: int,
    source: int,
    tick: int,
    payload_q: np.ndarray,
) -> tuple[int, int]:
    content_id = store.intern(holder_subject_id=holder, payload_q=np.asarray(payload_q, dtype=np.int16))
    copy_id = arena.append(
        holder_subject_id=holder,
        content_id=content_id,
        source_subject_id=source,
        confidence=0.0,
        sample_count=0,
        created_tick=tick,
        last_verified_tick=0,
        encoded_bytes=64,
        acquisition_kind=ACQUISITION_TRANSFER,
    )
    store.record_copy(
        copy_id=copy_id,
        local_content_id=content_id,
        holder_subject_id=holder,
        source_subject_id=source,
        source_action_event_id=10_000 + copy_id,
        physical_signal_event_id=20_000 + copy_id,
        receive_tick=tick,
        transport_confidence=0.5,
    )
    return copy_id, content_id


def build_fixture() -> tuple[KnowledgeArena, ThoughtTokenPayloadStore, int, int]:
    arena = KnowledgeArena(initial_capacity=4)
    store = ThoughtTokenPayloadStore()
    a = quantize_thought_token(np.asarray([1.0, 0.75] + [0.0] * 22, dtype=np.float32))
    b = quantize_thought_token(np.asarray([1.0, 0.50] + [0.0] * 22, dtype=np.float32))
    _, a_content = _append_epistemic_copy(arena, store, holder=7, source=2, tick=3, payload_q=a)
    _append_epistemic_copy(arena, store, holder=7, source=3, tick=4, payload_q=a)
    _, b_content = _append_epistemic_copy(arena, store, holder=7, source=4, tick=5, payload_q=b)
    return arena, store, a_content, b_content


def eligible_copy_count(
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    *,
    holder_subject_id: int,
    tick: int,
) -> int:
    count = 0
    for row in arena.rows_for_holder(holder_subject_id):
        if not bool(arena.active[row]):
            continue
        if int(arena.created_tick[row]) >= int(tick):
            continue
        if int(arena.acquisition_kind[row]) != ACQUISITION_TRANSFER:
            continue
        copy_id = int(arena.copy_id[row])
        if copy_id not in store.copy_provenance:
            continue
        record = store.copy_provenance[copy_id]
        if record.local_content_id != int(arena.content_id[row]):
            raise AssertionError("epistemic content authority drifted")
        if record.holder_subject_id != int(holder_subject_id):
            raise AssertionError("epistemic holder authority drifted")
        count += 1
    return count


def _future_input_geometry() -> tuple[int, int, int]:
    cfg = unified_subject_vm_capability_config()
    base_width = subject_vm_input_port_width(cfg.activation)
    future_activation = replace(
        cfg.activation,
        epistemic_ingress=SubjectVMEpistemicIngressConfig(
            schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
            enabled=True,
        ),
    )
    total_width = subject_vm_input_port_width(future_activation)
    return int(base_width), int(SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH), int(total_width)


def overlay_epistemic_suffix(
    inputs: np.ndarray,
    *,
    selected_positions: np.ndarray,
    payload_q: np.ndarray,
) -> np.ndarray:
    base_width, suffix_width, total_width = _future_input_geometry()
    values = np.asarray(inputs, dtype=np.float32)
    if values.ndim != 2 or values.shape[1] != total_width:
        raise ValueError("future epistemic overlay requires the full input width")
    positions = np.asarray(selected_positions, dtype=np.int32)
    payload = np.asarray(payload_q, dtype=np.int16)
    if payload.shape != (positions.size, TOKEN_WIDTH):
        raise ValueError("selected payload rows must align")
    out = values.copy()
    if positions.size:
        suffix = build_epistemic_input_ports(
            present=np.ones(positions.size, dtype=bool),
            thought_tokens=np.stack([dequantize_thought_token(row) for row in payload]),
        )
        out[positions, base_width : base_width + suffix_width] = suffix
    return out


def staged_readback(
    *,
    energy: float,
    node_values: np.ndarray,
    query_ports: np.ndarray,
    query_gates: np.ndarray,
    request_gates: np.ndarray,
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    holder_subject_id: int,
    tick: int,
    inputs: np.ndarray,
    input_position: int,
    excluded_content_ids: frozenset[int] = frozenset(),
    transition_has_next_activation: bool = True,
) -> dict[str, Any]:
    start = float(energy)
    remaining = float(energy)
    projection = project_query(node_values, query_ports, query_gates, request_gates)
    projection_units = int(projection["projection_cost_units"])
    projection_energy = projection_units * ENERGY_PER_COST_UNIT
    base = np.asarray(inputs, dtype=np.float32)

    result: dict[str, Any] = {
        "status": "",
        "start_energy": start,
        "end_energy": start,
        "projection_units": projection_units,
        "search_units": 0,
        "read_ingress_units": 0,
        "scanned_copies": 0,
        "ranked_contents": 0,
        "selected_content_id": 0,
        "similarity": None,
        "request_exposed_to_reservoir": False,
        "ranking_payload_reads": 0,
        "payload_decodes": 0,
        "neural_exposed": False,
        "inputs": base.copy(),
    }
    if not transition_has_next_activation:
        result["status"] = "no-next-activation"
        return result
    if remaining + 1e-15 < projection_energy:
        result["status"] = "projection-energy-block"
        return result
    remaining -= projection_energy
    result["request_exposed_to_reservoir"] = True
    if not bool(projection["requested"]):
        result["status"] = "no-request"
        result["end_energy"] = remaining
        return result
    query_q = np.asarray(projection["query_q"], dtype=np.int16)
    if not np.any(query_q):
        result["status"] = "zero-query"
        result["end_energy"] = remaining
        return result

    scanned = eligible_copy_count(
        arena, store, holder_subject_id=holder_subject_id, tick=tick
    )
    search_units = scanned * SEARCH_PER_COPY_COST_UNITS
    search_energy = search_units * ENERGY_PER_COST_UNIT
    result["scanned_copies"] = scanned
    result["search_units"] = search_units
    if remaining + 1e-15 < search_energy:
        result["status"] = "search-energy-block"
        result["end_energy"] = remaining
        return result
    remaining -= search_energy

    selection = select_content(
        arena=arena,
        store=store,
        holder_subject_id=holder_subject_id,
        tick=tick,
        requested=True,
        query_q=query_q,
        excluded_content_ids=excluded_content_ids,
    )
    result["ranked_contents"] = int(selection["eligible_contents"])
    result["ranking_payload_reads"] = int(selection["eligible_contents"])
    result["selected_content_id"] = int(selection["selected"])
    result["similarity"] = selection["similarity"]
    if int(selection["selected"]) == 0:
        result["status"] = "no-unique-content"
        result["end_energy"] = remaining
        return result

    read_ingress_units = READ_BASE_UNITS + TOKEN_WIDTH * READ_PER_COORDINATE_UNITS + INGRESS_UNITS
    read_energy = read_ingress_units * ENERGY_PER_COST_UNIT
    result["read_ingress_units"] = int(read_ingress_units)
    if remaining + 1e-15 < read_energy:
        result["status"] = "read-energy-block"
        result["end_energy"] = remaining
        return result
    remaining -= read_energy

    content_id = int(selection["selected"])
    payload_q = np.asarray(store.payload_q[content_id], dtype=np.int16)[None, :]
    overlaid = overlay_epistemic_suffix(
        base,
        selected_positions=np.asarray([input_position], dtype=np.int32),
        payload_q=payload_q,
    )
    result["payload_decodes"] = 1
    result["neural_exposed"] = True
    result["inputs"] = overlaid
    result["status"] = "selected"
    result["end_energy"] = remaining
    return result


def _structural_shadow_examples() -> dict[str, Any]:
    cfg = unified_subject_vm_capability_config()
    real = SubjectVMStorage(cfg, entity_capacity=3)
    real.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([101], dtype=np.uint64),
        np.asarray([201], dtype=np.uint64),
    )
    real_v14_snapshot = real.snapshot_state()
    a = ProjectionStructuralShadow(3, 4)
    a.node_epistemic_query_port[0] = np.asarray([0, 2, -1, 7], dtype=np.int16)
    a.node_epistemic_query_gate[0] = np.asarray([1.0, -0.5, 0.0, 0.25], dtype=np.float32)
    a.node_epistemic_request_gate[0] = np.asarray([0.3, 0.0, -0.2, 0.1], dtype=np.float32)

    single = a.clone()
    single.inherit_single_parent(np.asarray([0]), np.asarray([1]))
    single_ok = all(
        np.array_equal(getattr(single, name)[1], getattr(single, name)[0])
        for name in NEW_FIELDS
    )

    moved = a.clone()
    original = {name: getattr(moved, name)[0].copy() for name in NEW_FIELDS}
    moved.move_rows(np.asarray([0]), np.asarray([2]))
    move_ok = all(np.array_equal(getattr(moved, name)[2], original[name]) for name in NEW_FIELDS)
    clear_ok = bool(
        np.all(moved.node_epistemic_query_port[0] == -1)
        and np.all(moved.node_epistemic_query_gate[0] == 0.0)
        and np.all(moved.node_epistemic_request_gate[0] == 0.0)
    )

    roundtrip = ProjectionStructuralShadow.from_snapshot(
        a.snapshot(), entity_capacity=3, node_capacity=4
    )
    checkpoint_ok = all(
        np.array_equal(getattr(roundtrip, name), getattr(a, name)) for name in NEW_FIELDS
    )
    cloned = a.clone()
    clone_ok = all(np.array_equal(getattr(cloned, name), getattr(a, name)) for name in NEW_FIELDS)

    legacy = ProjectionStructuralShadow.from_snapshot(
        real_v14_snapshot, entity_capacity=3, node_capacity=4
    )
    legacy_defaults_ok = bool(
        real_v14_snapshot["schema"] == LEGACY_STORAGE_SCHEMA
        and np.all(legacy.node_epistemic_query_port == -1)
        and np.all(legacy.node_epistemic_query_gate == 0.0)
        and np.all(legacy.node_epistemic_request_gate == 0.0)
    )
    planned_payload = real_v14_snapshot.copy()
    planned_payload["schema"] = PLANNED_STORAGE_SCHEMA
    current_loader_rejects_v15 = False
    try:
        SubjectVMStorage.from_snapshot(cfg, 3, planned_payload)
    except ValueError as exc:
        current_loader_rejects_v15 = "unsupported subject_vm storage snapshot schema" in str(exc)

    parent_a = ProjectionStructuralShadow(1, 4)
    parent_b = ProjectionStructuralShadow(1, 4)
    parent_a.node_epistemic_query_port[0] = [0, 1, 2, 3]
    parent_a.node_epistemic_query_gate[0] = [10, 11, 12, 13]
    parent_a.node_epistemic_request_gate[0] = [20, 21, 22, 23]
    parent_b.node_epistemic_query_port[0] = [4, 5, 6, 7]
    parent_b.node_epistemic_query_gate[0] = [30, 31, 32, 33]
    parent_b.node_epistemic_request_gate[0] = [40, 41, 42, 43]
    origins = np.asarray([0, 1, 1, 0], dtype=np.int8)
    child = ProjectionStructuralShadow.recombine_two_parent(
        parent_a, parent_b, a_row=0, b_row=0, origins=origins
    )
    whole_node_ok = True
    for node, origin in enumerate(origins.tolist()):
        source = parent_a if origin == 0 else parent_b
        for name in NEW_FIELDS:
            whole_node_ok &= bool(getattr(child, name)[0, node] == getattr(source, name)[0, node])

    return {
        "single_parent_exact": single_ok,
        "move_exact": move_ok,
        "clear_defaults_exact": clear_ok,
        "checkpoint_roundtrip_exact": checkpoint_ok,
        "clone_exact": clone_ok,
        "legacy_real_v14_snapshot_defaults_new_fields_disabled": legacy_defaults_ok,
        "current_loader_rejects_planned_v15_until_shared_implementation": current_loader_rejects_v15,
        "two_parent_whole_node_origin_exact": whole_node_ok,
    }


def build_preflight() -> dict[str, Any]:
    cfg = unified_subject_vm_capability_config()
    base_width, suffix_width, total_width = _future_input_geometry()

    storage_init = inspect.getsource(SubjectVMStorage.__init__)
    storage_clear = inspect.getsource(SubjectVMStorage.clear_rows)
    storage_move = inspect.getsource(SubjectVMStorage.move_rows)
    storage_inherit = inspect.getsource(SubjectVMStorage.inherit_structure)
    storage_structural = inspect.getsource(SubjectVMStorage.node_structural_array_names)
    storage_snapshot = inspect.getsource(SubjectVMStorage.snapshot_array_names)
    storage_restore = inspect.getsource(SubjectVMStorage.from_snapshot)
    lifecycle_disable = inspect.getsource(lifecycle._disable_node)
    lifecycle_mutate = inspect.getsource(lifecycle.mutate_birth_rows)
    recombine_source = inspect.getsource(recombination.recombine_subject_vm_fixed_loci)
    owner_plan_source = inspect.getsource(genome_organization.GenomeOwnershipPlan.canonical_node_order)
    activation_source = inspect.getsource(activation_adapter.subject_vm_action_potentials)

    source_facts = {
        "current_storage_schema_is_v14": STORAGE_SCHEMA == "se-subject-vm-storage-v14",
        "current_unified_base_input_width_is86": base_width == 86,
        "epistemic_suffix_width_is25": suffix_width == 25,
        "future_enabled_input_width_is111": total_width == 111,
        "current_ordered_microstep_budget_is2": bool(
            cfg.thought_event.recall.cognitive_microstep.enabled
            and cfg.thought_event.recall.cognitive_microstep.max_microsteps == 2
        ),
        "storage_constructor_has_existing_port_gate_pattern": "self.node_trace_port" in storage_init and "self.node_trace_gate" in storage_init,
        "clear_rows_explicitly_neutralizes_port_gate_families": "self.node_trace_port[rows] = -1" in storage_clear and "self.node_trace_gate[rows] = 0.0" in storage_clear,
        "move_rows_is_snapshot_array_generic": "for name in self.snapshot_array_names()" in storage_move,
        "single_parent_is_structural_array_generic": "for name in self.structural_array_names()" in storage_inherit,
        "whole_node_structural_list_is_recombination_authority": "names=child_storage.node_structural_array_names()" in recombine_source,
        "genome_organization_owner_plan_is_node_locus_not_field_specific": "canonical_node_order" in owner_plan_source and "node_worklists" in owner_plan_source,
        "node_disable_requires_explicit_projection_neutralization": "node_trace_port" in lifecycle_disable and "node_signal_port" in lifecycle_disable,
        "birth_mutation_requires_explicit_new_owner_hook": "_mutate_signal_projection_row" in lifecycle_mutate and "_mutate_signal_target_projection_row" in lifecycle_mutate,
        "existing_projection_mutation_hooks_are_feature_gated_before_call": "if storage.cfg.signal_projection.enabled:" in lifecycle_mutate and "if storage.cfg.signal_target_projection.enabled:" in lifecycle_mutate,
        "snapshot_array_list_is_explicit_schema_surface": "node_prediction_port" in storage_snapshot and "node_feedback_port" in storage_snapshot,
        "legacy_restore_uses_schema_specific_missing_field_filters": "STORAGE_SCHEMA_V13" in storage_restore and "node_prediction_port" in storage_restore,
        "common_activation_adapter_builds25d_epistemic_suffix": "build_epistemic_input_ports" in activation_source and "np.concatenate" in activation_source,
        "ordered_microsteps_reuse_same_inputs_array": "input_values=np.asarray(inputs, dtype=np.float32)" in activation_source,
        "activation_adapter_is_backend_shared_host_seam": "runtime.require_execution_backend" in activation_source,
    }

    structural_examples = _structural_shadow_examples()

    node_values = np.zeros(cfg.total_node_capacity, dtype=np.float32)
    node_values[0] = 1.0
    node_values[1] = 0.75
    ports = np.full(cfg.total_node_capacity, -1, dtype=np.int16)
    ports[0] = 0
    ports[1] = 1
    query_gates = np.zeros(cfg.total_node_capacity, dtype=np.float32)
    query_gates[:2] = 1.0
    request_gates = np.zeros(cfg.total_node_capacity, dtype=np.float32)
    request_gates[0] = 0.5
    projection = project_query(node_values, ports, query_gates, request_gates)
    arena, store, content_a, content_b = build_fixture()

    inputs = np.arange(3 * total_width, dtype=np.float32).reshape(3, total_width) / 1000.0
    initial_inputs = inputs.copy()
    required_projection = int(projection["projection_cost_units"])
    scanned = eligible_copy_count(arena, store, holder_subject_id=7, tick=9)
    required_search = scanned * SEARCH_PER_COPY_COST_UNITS
    required_read = READ_BASE_UNITS + TOKEN_WIDTH * READ_PER_COORDINATE_UNITS + INGRESS_UNITS

    epsilon_units = 0.25
    projection_block = staged_readback(
        energy=(required_projection - epsilon_units) * ENERGY_PER_COST_UNIT,
        node_values=node_values, query_ports=ports, query_gates=query_gates, request_gates=request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
    )
    search_block = staged_readback(
        energy=(required_projection + required_search - epsilon_units) * ENERGY_PER_COST_UNIT,
        node_values=node_values, query_ports=ports, query_gates=query_gates, request_gates=request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
    )
    read_block = staged_readback(
        energy=(required_projection + required_search + required_read - epsilon_units) * ENERGY_PER_COST_UNIT,
        node_values=node_values, query_ports=ports, query_gates=query_gates, request_gates=request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
    )
    success = staged_readback(
        energy=(required_projection + required_search + required_read) * ENERGY_PER_COST_UNIT,
        node_values=node_values, query_ports=ports, query_gates=query_gates, request_gates=request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
    )
    excluded = staged_readback(
        energy=(required_projection + required_search + required_read) * ENERGY_PER_COST_UNIT,
        node_values=node_values, query_ports=ports, query_gates=query_gates, request_gates=request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
        excluded_content_ids=frozenset({content_a}),
    )
    terminal = staged_readback(
        energy=1.0,
        node_values=node_values, query_ports=ports, query_gates=query_gates, request_gates=request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
        transition_has_next_activation=False,
    )

    no_request_gates = np.zeros_like(request_gates)
    no_request = staged_readback(
        energy=1.0,
        node_values=node_values, query_ports=ports, query_gates=query_gates, request_gates=no_request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
    )
    zero_values = np.zeros_like(node_values)
    zero_request_gates = request_gates.copy()
    zero_request_gates[0] = 1.0
    # Force request through a separate non-query node while query-producing nodes remain zero.
    zero_values[2] = 1.0
    zero_request_gates[:] = 0.0
    zero_request_gates[2] = 1.0
    zero_query = staged_readback(
        energy=1.0,
        node_values=zero_values, query_ports=ports, query_gates=query_gates, request_gates=zero_request_gates,
        arena=arena, store=store, holder_subject_id=7, tick=9,
        inputs=inputs, input_position=1,
    )

    tie_arena = KnowledgeArena(initial_capacity=2)
    tie_store = ThoughtTokenPayloadStore()
    tie_a = quantize_thought_token(np.asarray([1.0, 0.5] + [0.0] * 22, dtype=np.float32))
    tie_b = quantize_thought_token(np.asarray([1.0, -0.5] + [0.0] * 22, dtype=np.float32))
    _append_epistemic_copy(tie_arena, tie_store, holder=9, source=2, tick=1, payload_q=tie_a)
    _append_epistemic_copy(tie_arena, tie_store, holder=9, source=3, tick=2, payload_q=tie_b)
    tie_values = np.zeros(cfg.total_node_capacity, dtype=np.float32)
    tie_values[0] = 1.0
    tie_ports = np.full(cfg.total_node_capacity, -1, dtype=np.int16)
    tie_ports[0] = 0
    tie_qg = np.zeros(cfg.total_node_capacity, dtype=np.float32); tie_qg[0] = 1.0
    tie_rg = np.zeros(cfg.total_node_capacity, dtype=np.float32); tie_rg[0] = 0.5
    tie_scan = eligible_copy_count(tie_arena, tie_store, holder_subject_id=9, tick=5)
    tie_projection = project_query(tie_values, tie_ports, tie_qg, tie_rg)
    tied = staged_readback(
        energy=(int(tie_projection["projection_cost_units"]) + tie_scan) * ENERGY_PER_COST_UNIT,
        node_values=tie_values, query_ports=tie_ports, query_gates=tie_qg, request_gates=tie_rg,
        arena=tie_arena, store=tie_store, holder_subject_id=9, tick=5,
        inputs=inputs, input_position=1,
    )

    first86_exact = np.array_equal(
        np.asarray(success["inputs"], dtype=np.float32)[:, :base_width],
        initial_inputs[:, :base_width],
    )
    unselected_rows_exact = np.array_equal(
        np.asarray(success["inputs"], dtype=np.float32)[[0, 2]],
        initial_inputs[[0, 2]],
    )
    selected_suffix_changed = not np.array_equal(
        np.asarray(success["inputs"], dtype=np.float32)[1, base_width:],
        initial_inputs[1, base_width:],
    )

    mutation_draws = {"count": 0}
    def shadow_birth_mutation(*, feature_enabled: bool) -> None:
        if not feature_enabled:
            return
        mutation_draws["count"] += 1

    shadow_birth_mutation(feature_enabled=False)
    disabled_mutation_draws = int(mutation_draws["count"])
    shadow_birth_mutation(feature_enabled=True)
    enabled_mutation_draws = int(mutation_draws["count"])

    mechanical_contracts = {
        **structural_examples,
        "default_off_birth_mutation_gate_draws_zero_rng": disabled_mutation_draws == 0 and enabled_mutation_draws == 1,
        "projection_block_debits_nothing_and_exposes_nothing": (
            projection_block["status"] == "projection-energy-block"
            and projection_block["end_energy"] == projection_block["start_energy"]
            and not projection_block["request_exposed_to_reservoir"]
            and projection_block["ranking_payload_reads"] == 0
            and projection_block["payload_decodes"] == 0
        ),
        "search_block_keeps_projection_debit_but_never_reads_payload": (
            search_block["status"] == "search-energy-block"
            and search_block["search_units"] == 3
            and search_block["ranking_payload_reads"] == 0
            and search_block["payload_decodes"] == 0
            and search_block["end_energy"] < search_block["start_energy"]
        ),
        "read_block_keeps_projection_and_search_debit_without_neural_exposure": (
            read_block["status"] == "read-energy-block"
            and read_block["scanned_copies"] == 3
            and read_block["ranked_contents"] == 2
            and read_block["ranking_payload_reads"] == 2
            and read_block["payload_decodes"] == 0
            and not read_block["neural_exposed"]
        ),
        "success_pays6_projection_plus3_scan_plus29_read_ingress": (
            success["status"] == "selected"
            and success["projection_units"] == 6
            and success["search_units"] == 3
            and success["read_ingress_units"] == 29
            and success["selected_content_id"] == content_a
            and success["payload_decodes"] == 1
            and success["neural_exposed"]
        ),
        "duplicate_copies_pay3_scan_but_rank2_contents": (
            success["scanned_copies"] == 3 and success["ranked_contents"] == 2
        ),
        "same_chain_content_exclusion_selects_b_without_free_scan": (
            excluded["status"] == "selected"
            and excluded["selected_content_id"] == content_b
            and excluded["scanned_copies"] == 3
            and excluded["search_units"] == 3
        ),
        "distinct_equal_best_tie_fails_closed_after_paid_scan": (
            tied["status"] == "no-unique-content"
            and tied["selected_content_id"] == 0
            and tied["scanned_copies"] == 2
            and tied["search_units"] == 2
            and tied["payload_decodes"] == 0
        ),
        "no_request_pays_projection_only_and_does_not_scan": (
            no_request["status"] == "no-request"
            and no_request["scanned_copies"] == 0
            and no_request["ranking_payload_reads"] == 0
        ),
        "zero_query_pays_projection_only_and_does_not_scan": (
            zero_query["status"] == "zero-query"
            and zero_query["scanned_copies"] == 0
            and zero_query["ranking_payload_reads"] == 0
        ),
        "terminal_transition_has_zero_projection_scan_read_cost": (
            terminal["status"] == "no-next-activation"
            and terminal["end_energy"] == terminal["start_energy"]
            and not terminal["request_exposed_to_reservoir"]
            and terminal["search_units"] == 0
            and terminal["read_ingress_units"] == 0
        ),
        "selected_overlay_preserves_first86_exact": first86_exact,
        "selected_overlay_preserves_unselected111_exact": unselected_rows_exact,
        "selected_overlay_changes_only_selected25d_suffix": selected_suffix_changed,
        "future_input_geometry_is86_plus25_equals111": base_width == 86 and suffix_width == 25 and total_width == 111,
        "two_readback_transitions_fit_existing_max2_internal_budget": int(cfg.thought_event.recall.cognitive_microstep.max_microsteps) == 2,
        "packet_basis_similarity_threshold_unchanged": SIMILARITY_THRESHOLD == 0.8,
        "request_threshold_unchanged": REQUEST_THRESHOLD == 0.5,
        "safe_energy_scale_unchanged": ENERGY_PER_COST_UNIT == 7.8125e-6,
    }

    patch_map = {
        "storage_schema": {
            "required": True,
            "current": STORAGE_SCHEMA,
            "planned": PLANNED_STORAGE_SCHEMA,
            "actions": [
                "allocate three fields with -1/0/0 disabled defaults",
                "include three fields in node_structural_array_names and snapshot_array_names",
                "accept v14 as legacy and leave three new fields at constructor defaults",
                "require all three arrays for v15 snapshots",
            ],
        },
        "lifecycle": {
            "required": True,
            "automatic_via_structural_list": ["single-parent inheritance"],
            "explicit_changes": [
                "clear_rows defaults",
                "_disable_node neutralization",
                "birth mutation hook + accounting with default-off zero RNG draw",
            ],
        },
        "recombination_and_genome_organization": {
            "required": True,
            "automatic_via_node_locus": True,
            "reason": "two-parent recombination copies node_structural_array_names under one node-origin mask; GenomeOrganization modifies node origin/owner ordering, not individual structural fields",
        },
        "runtime_activation": {
            "required": True,
            "insertion": "before each existing internal activation only when a remaining transition exists",
            "overlay": "selected rows: replace25D epistemic suffix only; first86D exact; unselected111D exact",
            "host_authority": "shared activation adapter; no GPU-specific selector",
        },
        "knowledge": {
            "required": True,
            "selector_identity": "ThoughtTokenPayloadStore local_content_id",
            "copy_role": "eligibility and physical scan cost only",
            "persistent_state_change": False,
        },
    }

    result: dict[str, Any] = {
        "schema": "se-knowledge-post-86d-dedicated-epistemic-query-readback-preflight-v1",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "source_facts": source_facts,
        "mechanical_contracts": mechanical_contracts,
        "examples": {
            "projection_block": {k: v for k, v in projection_block.items() if k != "inputs"},
            "search_block": {k: v for k, v in search_block.items() if k != "inputs"},
            "read_block": {k: v for k, v in read_block.items() if k != "inputs"},
            "success": {k: v for k, v in success.items() if k != "inputs"},
            "same_chain_excluded": {k: v for k, v in excluded.items() if k != "inputs"},
            "equal_best_tie": {k: v for k, v in tied.items() if k != "inputs"},
            "no_request": {k: v for k, v in no_request.items() if k != "inputs"},
            "zero_query": {k: v for k, v in zero_query.items() if k != "inputs"},
            "terminal": {k: v for k, v in terminal.items() if k != "inputs"},
        },
        "patch_map": patch_map,
        "implementation_scope": {
            "shared_implementation_admissible_next": True,
            "expected_semantic_type": "EVOLVE-SUBJECT",
            "version_bump_required": True,
            "storage_schema_bump_required": True,
            "knowledge_persistent_schema_change": False,
            "fresh_science_required_before_implementation": False,
            "full_validation_required_for_accepted_implementation": True,
        },
        "classification": "DEDICATED_EPISTEMIC_QUERY_READBACK_MECHANICALLY_PREFLIGHTED_SHARED_IMPLEMENTATION_ADMISSION_REVIEW_NEXT",
        "next_p0": "REVIEW_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK_SHARED_IMPLEMENTATION_ADMISSION",
        "claim_boundary": "Zero-Simulation mechanical preflight only. It validates implementation feasibility and exact fail-closed/lifecycle/overlay contracts but does not implement shared runtime, show evolved query use, qualify retrieval utility or learning, or support Knowledge-ON ecology, Selection or V7.",
    }
    result["source_fact_passed"] = sum(bool(v) for v in source_facts.values())
    result["source_fact_total"] = len(source_facts)
    result["mechanical_contract_passed"] = sum(bool(v) for v in mechanical_contracts.values())
    result["mechanical_contract_total"] = len(mechanical_contracts)
    result["canonical_sha256"] = _sha(result)
    return result


def main() -> None:
    result = build_preflight()
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
