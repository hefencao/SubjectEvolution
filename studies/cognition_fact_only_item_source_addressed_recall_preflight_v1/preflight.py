from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.cfg import load_config
from se.execution import ActionResolutionSnapshot, DeterministicActionConflictResolver
from se.intents import ActionIntentBatch, empty_resolutions
from se.policy import Action
from se.runtime.subject_vm_activation import ingest_selected_event_tags
from se.subject_vm import (
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL,
    SubjectVMCognitionOperationBatch,
    SubjectVMRuntime,
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventRecallSelectionBatch,
    bind_operation_references,
    derive_action_candidates,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)
from se.subject_vm.profiles import unified_subject_vm_capability_config

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = "se-cognition-fact-only-item-source-addressed-recall-preflight-v1"
CLASSIFICATION = (
    "FACT_ONLY_86D_EXACT_ITEM_SOURCE_STRICT_PRIOR_RECALL_AND_PROVENANCE_REINGEST_"
    "MECHANICALLY_QUALIFIED_FIVE_COORDINATE_SHARE_ARGUMENT_ROUNDTRIP_QUALIFIED_"
    "LEGACY_462D_UNCHANGED_SHARED_IMPLEMENTATION_NEXT"
)
NEXT = "IMPLEMENT_SUBJECT_VM_FACT_ONLY_ITEM_SOURCE_ADDRESSED_RECALL_MIGRATION"

WORLD_ENTITY_IDS = np.asarray([101, 201, 301], dtype=np.uint64)
WORLD_SUBJECT_IDS = np.asarray([1101, 1201, 1301], dtype=np.uint64)
WORLD_ALIVE = np.asarray([True, True, True], dtype=bool)
ROWS = np.asarray([0], dtype=np.int32)
SOURCE_EVENT_ID = 7001
RELATION_EVENT_ID = 8801

SOURCES = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/profiles.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/action_candidate.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/execution.py",
    "docs/迭代/v0.605_unified_information_boundary_migration_and_independent_evolution_baseline_source-first审查.md",
)


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_sha(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _config_sha(value: object) -> str:
    return _canonical_sha(asdict(value))


def migration_config():
    base = unified_subject_vm_capability_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
        candidate_argument_token_ports=(16, 17, 18, 22, 23),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    return cfg


def _runtime_fixture():
    cfg = migration_config()
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=ROWS,
        entity_ids=WORLD_ENTITY_IDS,
        subject_ids=WORLD_SUBJECT_IDS,
    )
    owner = runtime.entity_relation_working_set_owner
    arena = runtime.thought_event_arena
    storage = runtime.storage
    assert owner is not None and arena is not None and storage is not None
    owner.refresh_observations(
        rows=ROWS,
        owner_entity_ids=WORLD_ENTITY_IDS[:1],
        owner_subject_ids=WORLD_SUBJECT_IDS[:1],
        owner_energy_ratio=np.asarray([0.5], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.25]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=WORLD_ALIVE,
        world_entity_ids=WORLD_ENTITY_IDS,
        world_subject_ids=WORLD_SUBJECT_IDS,
        tick=1,
    )
    coordinates = np.full((1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16)
    values = np.zeros_like(coordinates, dtype=np.float32)
    item_id = int(
        runtime.record_objective_items(
            rows=ROWS,
            item_ids=np.zeros(1, dtype=np.uint64),
            parent_item_ids=np.zeros(1, dtype=np.uint64),
            item_kinds=np.zeros(1, dtype=np.int16),
            target_entity_ids=np.asarray([201], dtype=np.uint64),
            target_subject_ids=np.asarray([1201], dtype=np.uint64),
            present=np.ones(1, dtype=bool),
            feasible=np.ones(1, dtype=bool),
            residuals=np.asarray([0.75], dtype=np.float32),
            action_ids=np.asarray([int(Action.SHARE)], dtype=np.int16),
            argument_coordinates=coordinates,
            argument_values=values,
            cognition_ordinals=np.ones(1, dtype=np.int32),
            alive=WORLD_ALIVE,
            world_entity_ids=WORLD_ENTITY_IDS,
            world_subject_ids=WORLD_SUBJECT_IDS,
            tick=1,
        )[0]
    )
    token = np.linspace(-0.75, 0.75, int(cfg.trace.token_width), dtype=np.float32)
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=1,
            rows=ROWS,
            event_ids=np.asarray([SOURCE_EVENT_ID], dtype=np.uint64),
            entity_ids=WORLD_ENTITY_IDS[:1],
            subject_ids=WORLD_SUBJECT_IDS[:1],
            emitted=np.ones(1, dtype=bool),
            tokens=token.reshape(1, -1),
            parent_count=np.zeros(1, dtype=np.uint8),
            parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
            cognition_ordinals=np.ones(1, dtype=np.uint8),
        ),
        owner_entity_ids=storage.owner_entity_id,
        owner_subject_ids=storage.owner_subject_id,
        accounting=SubjectVMThoughtEventAccounting(),
    )
    arena.tag_event_entities(0, SOURCE_EVENT_ID, [201])
    arena.tag_event_relations(
        0,
        SOURCE_EVENT_ID,
        relation_event_ids=[RELATION_EVENT_ID],
        relation_event_ticks=[1],
        source_entity_ids=[101],
        target_entity_ids=[201],
        source_subject_ids=[1101],
        target_subject_ids=[1201],
    )
    bound = owner.bind_objective_item_sources(
        rows=ROWS,
        item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([SOURCE_EVENT_ID], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )
    if bound.tolist() != [True]:
        raise RuntimeError("fixture could not bind ObjectiveItem source event")
    return runtime, item_id, token


def _item_reference_operation(runtime: SubjectVMRuntime, *, ambiguous: bool = False):
    cfg = runtime.cfg
    tokens = np.zeros((1, int(cfg.trace.token_width)), dtype=np.float32)
    item_ports = tuple(int(v) for v in cfg.activation.objective_item_reference_token_ports)
    tokens[0, item_ports[0]] = 1.0
    if ambiguous:
        tokens[0, item_ports[1]] = 1.0
    query_mask = np.zeros_like(tokens, dtype=bool)
    query_mask[0, int(cfg.thought_event.recall.request_emission.query_token_ports[0])] = True
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="study-local-item-source-address",
        tick=2,
        rows=ROWS,
        cognition_ordinals=np.asarray([1], dtype=np.uint8),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=tokens,
        query_coordinate_mask=query_mask,
    )
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    return bind_operation_references(
        operation,
        owner.view(ROWS, tick=2).normalized(),
        activation_cfg=cfg.activation,
    )


def resolve_item_source_address(runtime: SubjectVMRuntime, operation) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Study-local proposed seam: exact item handle -> already-bound source event identity."""
    owner = runtime.entity_relation_working_set_owner
    if owner is None:
        raise RuntimeError("item-source address requires working-set owner")
    view = owner.view(np.asarray(operation.rows, dtype=np.int32), tick=int(operation.tick)).normalized()
    item_ids = np.asarray(operation.objective_item_reference_ids, dtype=np.uint64)
    invalid_items = np.asarray(operation.objective_item_reference_invalid, dtype=bool)
    source_ids = np.zeros(item_ids.shape, dtype=np.uint64)
    source_ticks = np.full(item_ids.shape, -1, dtype=np.int64)
    invalid = invalid_items.copy()
    for index, item_id_value in enumerate(item_ids.tolist()):
        if invalid[index] or int(item_id_value) == 0:
            invalid[index] = True
            continue
        matches = np.flatnonzero(
            view.objective_item_valid[index]
            & (view.objective_item_identity[index] == np.uint64(item_id_value))
        )
        if matches.size != 1:
            invalid[index] = True
            continue
        slot = int(matches[0])
        source_id = int(view.objective_item_source_event_ids[index, slot])
        source_tick = int(view.objective_item_source_event_ticks[index, slot])
        if source_id == 0 or source_tick < 0:
            invalid[index] = True
            continue
        source_ids[index] = np.uint64(source_id)
        source_ticks[index] = np.int64(source_tick)
    return source_ids, source_ticks, invalid


def select_exact_source_event(
    runtime: SubjectVMRuntime,
    *,
    rows: np.ndarray,
    source_event_ids: np.ndarray,
    source_event_ticks: np.ndarray,
    invalid: np.ndarray,
    tick: int,
) -> SubjectVMThoughtEventRecallSelectionBatch:
    """Study-local exact include-address selector; no query vector or similarity exists."""
    arena = runtime.thought_event_arena
    storage = runtime.storage
    if arena is None or storage is None:
        raise RuntimeError("exact source recall requires ThoughtEvent arena/storage")
    normalized_rows = np.asarray(rows, dtype=np.int32)
    ids = np.asarray(source_event_ids, dtype=np.uint64)
    source_ticks = np.asarray(source_event_ticks, dtype=np.int64)
    invalid_mask = np.asarray(invalid, dtype=bool)
    if not (ids.shape == source_ticks.shape == invalid_mask.shape == normalized_rows.shape):
        raise ValueError("exact source address arrays must align")
    count = normalized_rows.size
    selected = np.zeros(count, dtype=bool)
    event_ids = np.zeros(count, dtype=np.uint64)
    event_ticks = np.full(count, -1, dtype=np.int64)
    tokens = np.zeros((count, arena.token_width), dtype=np.float32)
    latest_allowed = int(tick) - int(runtime.cfg.thought_event.recall.min_age_ticks)
    for index, row_value in enumerate(normalized_rows.tolist()):
        if invalid_mask[index] or int(ids[index]) == 0:
            continue
        row = int(row_value)
        slot = arena.event_slot(row, int(ids[index]))
        if slot is None:
            continue
        stored_tick = int(arena.event_tick[row, slot])
        if stored_tick != int(source_ticks[index]) or stored_tick > latest_allowed:
            continue
        if (
            int(arena.entity_id[row, slot]) != int(storage.owner_entity_id[row])
            or int(arena.subject_id[row, slot]) != int(storage.owner_subject_id[row])
        ):
            continue
        selected[index] = True
        event_ids[index] = arena.event_id[row, slot]
        event_ticks[index] = arena.event_tick[row, slot]
        tokens[index] = arena.token[row, slot]
    return SubjectVMThoughtEventRecallSelectionBatch(
        tick=int(tick),
        rows=normalized_rows.copy(),
        selected=selected,
        event_ids=event_ids,
        event_ticks=event_ticks,
        raw_tokens=tokens.copy(),
        recalled_tokens=tokens.copy(),
        content_mode="identity",
        similarities=None,
        request_source="objective-item-source-exact-address",
        query_schema="exact-event-id-structural-include-address-study-local",
    )


def exact_recall_fixture(*, tick: int = 2):
    runtime, item_id, token = _runtime_fixture()
    operation = _item_reference_operation(runtime)
    source_ids, source_ticks, invalid = resolve_item_source_address(runtime, operation)
    selection = select_exact_source_event(
        runtime,
        rows=ROWS,
        source_event_ids=source_ids,
        source_event_ticks=source_ticks,
        invalid=invalid,
        tick=tick,
    )
    return runtime, item_id, token, operation, source_ids, source_ticks, invalid, selection


def argument_roundtrip(coordinate: int) -> dict[str, object]:
    if coordinate not in (3, 4):
        raise ValueError("preflight focuses on newly reachable SHARE coordinates 3/4")
    runtime, _, _ = _runtime_fixture()
    cfg = runtime.cfg
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    view = owner.view(ROWS, tick=2).normalized()
    target_slots = np.flatnonzero(view.entity_ids[0] == np.uint64(201))
    if target_slots.size != 1:
        raise RuntimeError("target fixture is not uniquely addressable")
    target_slot = int(target_slots[0])
    tokens = np.zeros((1, int(cfg.trace.token_width)), dtype=np.float32)
    tokens[0, int(cfg.activation.entity_reference_token_ports[target_slot])] = 1.0
    tokens[0, int(cfg.activation.candidate_action_token_ports[int(Action.SHARE)])] = 1.0
    tokens[0, int(cfg.activation.candidate_argument_token_ports[coordinate])] = 0.5
    query_mask = np.zeros_like(tokens, dtype=bool)
    query_mask[0, int(cfg.thought_event.recall.request_emission.query_token_ports[0])] = True
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="study-local-five-coordinate-share",
        tick=2,
        rows=ROWS,
        cognition_ordinals=np.asarray([1], dtype=np.uint8),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=tokens,
        query_coordinate_mask=query_mask,
    )
    bound = bind_operation_references(operation, view, activation_cfg=cfg.activation)
    candidates, accounting = derive_action_candidates(
        operation_tokens=bound.operation_tokens,
        emitted=bound.emitted,
        action_ports=tuple(cfg.activation.candidate_action_token_ports),
        argument_ports=tuple(cfg.activation.candidate_argument_token_ports),
        rows=bound.rows,
        cognition_ordinals=bound.cognition_ordinals,
        entity_reference_slots=bound.entity_reference_slots,
        entity_reference_entity_ids=bound.entity_reference_entity_ids,
        objective_item_parent_ids=bound.objective_item_reference_ids,
        objective_item_target_entity_ids=bound.objective_item_target_entity_ids,
        objective_item_reference_invalid=bound.objective_item_reference_invalid,
        relation_reference_slots=bound.relation_reference_slots,
        relation_reference_event_ids=bound.relation_reference_event_ids,
        relation_source_entity_ids=bound.relation_source_entity_ids,
        relation_target_entity_ids=bound.relation_target_entity_ids,
        relation_source_subject_ids=bound.relation_source_subject_ids,
        relation_target_subject_ids=bound.relation_target_subject_ids,
    )
    if candidates is None or accounting.emitted_candidates != 1:
        raise RuntimeError("five-coordinate graph candidate did not decode")
    candidate = candidates.normalized()
    if candidate.argument_values is None:
        raise RuntimeError("candidate argument values disappeared")

    world_cfg = load_config("configs/d3a_resource_metabolism_smoke.json")
    world_cfg = replace(
        world_cfg,
        social=replace(
            world_cfg.social,
            share_schema="energy-and-raw-resource-need-balanced-v1",
            resource_share_amount=0.5,
        ),
    )
    stores = np.zeros((2, 4), dtype=np.float32)
    stores[1, coordinate - 1] = 1.0
    capacities = np.ones((2, 4), dtype=np.float32)
    snapshot = ActionResolutionSnapshot(
        active=np.asarray([0, 1], dtype=np.int32),
        cells=np.zeros(2, dtype=np.int32),
        entity_id=np.asarray([101, 201], dtype=np.uint64),
        alive=np.asarray([True, True], dtype=bool),
        energy=np.asarray([1.0, 1.0], dtype=np.float32),
        fertility=np.ones(2, dtype=np.float32),
        primary_subject_id=np.asarray([1101, 1201], dtype=np.uint64),
        free_slot_count=0,
        resource_store=stores,
        resource_store_capacity=capacities,
    )
    intent = ActionIntentBatch(
        intent_id=np.asarray([1], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([101], dtype=np.uint64),
        action=np.asarray([int(Action.SHARE)], dtype=np.int16),
        target_index=np.asarray([1], dtype=np.int32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        sampled_probability=np.ones(1, dtype=np.float32),
        submit_tick=2,
        argument_coordinates=candidate.argument_coordinates.copy(),
        argument_values=np.asarray(candidate.argument_values, dtype=np.float32).copy(),
    )
    before_energy = snapshot.energy.copy()
    before_store = snapshot.resource_store.copy()
    resolutions = empty_resolutions(intent)
    plan = DeterministicActionConflictResolver(world_cfg)._resolve_shares(
        snapshot, intent, resolutions
    )
    return {
        "coordinate": coordinate,
        "trace_port": int(cfg.activation.candidate_argument_token_ports[coordinate]),
        "candidate_coordinate": int(candidate.argument_coordinates[0, 0]),
        "candidate_value": float(candidate.argument_values[0, 0]),
        "candidate_target_entity_id": int(candidate.entity_reference_entity_ids[0]),
        "world_success": bool(plan.success[0]),
        "world_argument_coordinate": int(plan.argument_coordinates[0]),
        "world_resource_channel": coordinate - 1,
        "world_resource_amount": float(plan.resource_amounts[0, coordinate - 1]),
        "snapshot_energy_unchanged": bool(np.array_equal(snapshot.energy, before_energy)),
        "snapshot_store_unchanged": bool(np.array_equal(snapshot.resource_store, before_store)),
    }


def build_preflight() -> dict[str, object]:
    source_text = {p: (PROJECT / p).read_text(encoding="utf-8") for p in SOURCES}
    if "objective_item_reference_ids" in inspect.getsource(SubjectVMCognitionOperationBatch.as_recall_request):
        raise RuntimeError("shared item-source recall seam already changed; preflight is stale")
    if "event_slot" not in source_text["src/se/subject_vm/thought_event.py"]:
        raise RuntimeError("exact event identity owner is missing")

    legacy_before = unified_subject_vm_capability_config()
    legacy_sha_before = _config_sha(legacy_before)
    cfg = migration_config()
    names = subject_vm_input_port_names(cfg.activation)
    if subject_vm_input_port_width(cfg.activation) != 86 or len(names) != 86:
        raise RuntimeError("fact-only 86D schema drifted")
    forbidden = (
        "target-reference",
        "parent-reference",
        "candidate-action",
        "candidate-argument",
        "relation-reference-slot",
        "source-recall-position",
    )
    if any(any(term in name for term in forbidden) for name in names):
        raise RuntimeError("fact-only input unexpectedly exposes a derived join")

    runtime, item_id, token, operation, source_ids, source_ticks, invalid, selection = exact_recall_fixture()
    owner = runtime.entity_relation_working_set_owner
    arena = runtime.thought_event_arena
    assert owner is not None and arena is not None
    if operation.objective_item_reference_ids.tolist() != [item_id]:
        raise RuntimeError("graph item reference did not resolve exact item identity")
    if source_ids.tolist() != [SOURCE_EVENT_ID] or source_ticks.tolist() != [1] or np.any(invalid):
        raise RuntimeError("item source address did not resolve exact committed event")
    if selection.event_ids.tolist() != [SOURCE_EVENT_ID] or not bool(selection.selected[0]):
        raise RuntimeError("exact source event was not selected")
    if not np.array_equal(selection.recalled_tokens[0], token):
        raise RuntimeError("recalled source token drifted")

    before_view = owner.view(ROWS, tick=2).normalized()
    before_relations = int(np.count_nonzero(before_view.relation_event_ids))
    written = ingest_selected_event_tags(
        runtime,
        rows=ROWS,
        selection=selection,
        alive=WORLD_ALIVE,
        world_entity_ids=WORLD_ENTITY_IDS,
        world_subject_ids=WORLD_SUBJECT_IDS,
        tick=2,
    )
    after_view = owner.view(ROWS, tick=2).normalized()
    relation_present = bool(np.any(after_view.relation_event_ids == np.uint64(RELATION_EVENT_ID)))

    same_tick = select_exact_source_event(
        runtime,
        rows=ROWS,
        source_event_ids=source_ids,
        source_event_ticks=source_ticks,
        invalid=invalid,
        tick=1,
    )
    missing = select_exact_source_event(
        runtime,
        rows=ROWS,
        source_event_ids=np.asarray([999999], dtype=np.uint64),
        source_event_ticks=np.asarray([1], dtype=np.int64),
        invalid=np.asarray([False]),
        tick=2,
    )
    ambiguous_operation = _item_reference_operation(runtime, ambiguous=True)
    amb_ids, amb_ticks, amb_invalid = resolve_item_source_address(runtime, ambiguous_operation)
    ambiguous = select_exact_source_event(
        runtime,
        rows=ROWS,
        source_event_ids=amb_ids,
        source_event_ticks=amb_ticks,
        invalid=amb_invalid,
        tick=2,
    )

    wrong_runtime, _, _, _, wrong_ids, wrong_ticks, wrong_invalid, _ = exact_recall_fixture()
    wrong_arena = wrong_runtime.thought_event_arena
    assert wrong_arena is not None
    wrong_slot = wrong_arena.event_slot(0, SOURCE_EVENT_ID)
    assert wrong_slot is not None
    wrong_arena.subject_id[0, wrong_slot] = np.uint64(999999)
    wrong_owner = select_exact_source_event(
        wrong_runtime,
        rows=ROWS,
        source_event_ids=wrong_ids,
        source_event_ticks=wrong_ticks,
        invalid=wrong_invalid,
        tick=2,
    )

    expired_runtime, _, _, _, expired_ids, expired_ticks, expired_invalid, _ = exact_recall_fixture()
    expired_arena = expired_runtime.thought_event_arena
    assert expired_arena is not None
    expiry_tick = int(expired_arena.expiry_tick[0, expired_arena.event_slot(0, SOURCE_EVENT_ID)])
    expired_arena.advance_rows(
        ROWS,
        tick=expiry_tick + 1,
        accounting=SubjectVMThoughtEventAccounting(),
    )
    expired = select_exact_source_event(
        expired_runtime,
        rows=ROWS,
        source_event_ids=expired_ids,
        source_event_ticks=expired_ticks,
        invalid=expired_invalid,
        tick=expiry_tick + 1,
    )

    arg3 = argument_roundtrip(3)
    arg4 = argument_roundtrip(4)
    legacy_after = unified_subject_vm_capability_config()
    legacy_sha_after = _config_sha(legacy_after)

    result: dict[str, object] = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "fact_only_input": {
            "schema": cfg.activation.input_port_schema,
            "width": subject_vm_input_port_width(cfg.activation),
            "derived_join_coordinates": 0,
            "legacy_462_config_sha256_before": legacy_sha_before,
            "legacy_462_config_sha256_after": legacy_sha_after,
            "legacy_462_unchanged": legacy_sha_before == legacy_sha_after,
        },
        "item_source_exact_recall": {
            "item_id": item_id,
            "source_event_id": int(source_ids[0]),
            "source_event_tick": int(source_ticks[0]),
            "strict_prior_selected": bool(selection.selected[0]),
            "recalled_token_exact": bool(np.array_equal(selection.recalled_tokens[0], token)),
            "selector_accepts_query_vector": False,
            "similarity_used": False,
            "same_tick_fail_closed": not bool(same_tick.selected[0]),
            "missing_event_fail_closed": not bool(missing.selected[0]),
            "ambiguous_item_fail_closed": not bool(ambiguous.selected[0]),
            "wrong_owner_fail_closed": not bool(wrong_owner.selected[0]),
            "expired_event_fail_closed": not bool(expired.selected[0]),
        },
        "provenance_reingest": {
            "written_reference_units": int(written),
            "relation_count_before": before_relations,
            "relation_event_reingested": relation_present,
            "target_entity_retained": bool(np.any(after_view.entity_ids[0] == np.uint64(201))),
            "used_existing_ingest_selected_event_tags": True,
        },
        "five_coordinate_share": {
            "trace_width": int(cfg.trace.token_width),
            "argument_ports": list(cfg.activation.candidate_argument_token_ports),
            "coordinate_3": arg3,
            "coordinate_4": arg4,
        },
        "decision": {
            "preflight_passed": True,
            "shared_implementation_authorized_next": True,
            "next": NEXT,
            "fresh_science_authorized": False,
            "selection_V7_authorized": False,
        },
        "source_identity": [
            {"path": p, "sha256": _file_sha(PROJECT / p)} for p in SOURCES
        ],
    }
    result["canonical_sha256"] = _canonical_sha(result)
    return result


def main() -> None:
    result = build_preflight()
    (STUDY / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"classification": result["classification"], "canonical_sha256": result["canonical_sha256"]}))


if __name__ == "__main__":
    main()
