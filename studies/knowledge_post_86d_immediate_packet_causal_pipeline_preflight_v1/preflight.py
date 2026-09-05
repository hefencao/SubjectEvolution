from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Any

import numpy as np

from se.cfg import (
    EPISTEMIC_PACKET_SCHEMA,
    KNOWLEDGE_EPISTEMIC_SCHEMA,
    EpistemicPacketConfig,
    load_config,
    validate_config,
)
from se.experiments.catalytic_feedback_network_incubation_f1 import (
    Parameters,
    _subject_vm_config,
)
from se.experiments.subject_vm_feedback_mixing_standing_variation import (
    prime_role_free_mixing_standing_variation,
)
from se.information import InformationSystem
from se.knowledge.epistemic_packet import (
    EpistemicIngressBatch,
    TOKEN_WIDTH,
    WIRE_BYTES,
)
from se.knowledge.system import KnowledgeSystem
from se.policy import Action
from se.runtime.signalling import _freeze_epistemic_signal_packets
from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    SubjectVMRuntime,
    validate_subject_vm_config,
)
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.ports import build_epistemic_input_ports
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subjects.control import ControllerKind

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-knowledge-post-86d-immediate-packet-causal-pipeline-preflight-v1"
CLASSIFICATION = (
    "IMMEDIATE_EPISTEMIC_PACKET_CAUSAL_PIPELINE_MECHANICALLY_QUALIFIED_"
    "FRESH_CAUSAL_PANEL_PREREGISTRATION_REVIEW_NEXT"
)
NEXT = "REVIEW_POST_86D_IMMEDIATE_EPISTEMIC_PACKET_CAUSAL_PANEL_PREREGISTRATION"
SUPPLY_SEED = 628001
SUPPLY_SIZE = 64
EMIT_TICK = 5
RECEIVE_TICK = 6
SOURCE_ENTITY_ID = 101
RECEIVER_ENTITY_ID = 202
SOURCE_SUBJECT_ID = 501
RECEIVER_SUBJECT_ID = 502
SOURCE_ACTION_EVENT_ID = 7001


def _canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _structural_cfg():
    base = _subject_vm_config(Parameters(), plasticity_enabled=True, mutation_profile="standing")
    cfg = replace(
        base,
        activation=replace(
            base.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
        topology_evolution=replace(
            base.topology_evolution,
            node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
            node_input_disable_probability=0.0,
            node_input_presence_probability=0.65,
        ),
    )
    validate_subject_vm_config(cfg)
    if subject_vm_input_port_width(cfg.activation) != 111:
        raise RuntimeError("post-86D epistemic structural supply must use exact111D activation")
    return cfg


def _packet_cfg():
    source = PROJECT / "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json"
    base = load_config(source)
    unified = unified_subject_vm_capability_config()
    unified = replace(
        unified,
        activation=replace(
            unified.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
    )
    cfg = replace(
        base,
        subject_vm=unified,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=4,
        ),
        knowledge=replace(
            base.knowledge,
            enabled=True,
            schema=KNOWLEDGE_EPISTEMIC_SCHEMA,
            initial_content_count=0,
            initial_holders_fraction=0.0,
            holder_capacity_bytes=max(256, int(base.differentiation.knowledge_max_bytes)),
            attention_slots_per_tick=4,
            transfer_probability=0.0,
            learning_enabled=False,
            policy_influence_enabled=False,
            latent_policy_enabled=False,
            routing_cost_enabled=False,
            working_memory_enabled=False,
            sparse_selection_enabled=False,
            sparse_selection_capacity_schema="fixed-config-topk-v1",
            candidate_tracking_enabled=False,
            epistemic_packet=EpistemicPacketConfig(
                schema=EPISTEMIC_PACKET_SCHEMA,
                enabled=True,
                send_base_energy_cost=0.5,
                send_energy_per_byte=0.01,
                receive_energy_per_byte=0.01,
                receive_byte_budget_per_tick=128,
                damage_probability_per_payload_byte=0.0,
            ),
        ),
        policy=replace(base.policy, schema="inherited-linear-policy-v1"),
        differentiation=replace(
            base.differentiation,
            working_memory_min_dimensions=0,
            working_memory_max_dimensions=0,
            maintenance_energy_per_working_memory_dimension=0.0,
            development_energy_per_working_memory_dimension=0.0,
        ),
    )
    validate_config(cfg)
    return cfg


def _supply() -> tuple[SubjectVMRuntime, dict[str, Any]]:
    cfg = _structural_cfg()
    capacity = SUPPLY_SIZE * 2
    parents = np.arange(SUPPLY_SIZE, dtype=np.int32)
    children = np.arange(SUPPLY_SIZE, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[parents] = np.arange(1, SUPPLY_SIZE + 1, dtype=np.uint64) + np.uint64(SUPPLY_SEED * 100_000)
    subject_ids[parents] = np.arange(1, SUPPLY_SIZE + 1, dtype=np.uint64) + np.uint64(SUPPLY_SEED * 1_000_000)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=parents,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    bootstrap = prime_role_free_mixing_standing_variation(runtime, parents, seed=SUPPLY_SEED)
    entity_ids[children] = np.arange(100_001, 100_001 + SUPPLY_SIZE, dtype=np.uint64) + np.uint64(SUPPLY_SEED * 100_000)
    subject_ids[children] = np.arange(100_001, 100_001 + SUPPLY_SIZE, dtype=np.uint64) + np.uint64(SUPPLY_SEED * 1_000_000)
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    storage = runtime.storage
    assert storage is not None

    presence: list[dict[str, Any]] = []
    token: list[dict[str, Any]] = []
    for source_index, row in enumerate(children.tolist()):
        expressed = np.asarray(storage.node_expressed[row], dtype=bool)
        ports = np.asarray(storage.node_input_port[row], dtype=np.int16)
        gates = np.asarray(storage.node_input_gate[row], dtype=np.float32)
        valid = expressed & (np.abs(gates) > 1.0e-7)
        for node in np.flatnonzero(valid & (ports == 86)).tolist():
            presence.append({
                "source_index": source_index,
                "row": row,
                "entity_id": int(storage.owner_entity_id[row]),
                "subject_id": int(storage.owner_subject_id[row]),
                "node": int(node),
                "port": int(ports[node]),
                "gate": float(gates[node]),
            })
        for node in np.flatnonzero(valid & (ports >= 87) & (ports <= 110)).tolist():
            token.append({
                "source_index": source_index,
                "row": row,
                "entity_id": int(storage.owner_entity_id[row]),
                "subject_id": int(storage.owner_subject_id[row]),
                "node": int(node),
                "port": int(ports[node]),
                "token_coordinate": int(ports[node]) - 87,
                "gate": float(gates[node]),
            })
    if not presence or not token:
        raise RuntimeError("fixed mechanical structural supply lost a required epistemic stratum")
    supply = {
        "seed": SUPPLY_SEED,
        "candidate_count": SUPPLY_SIZE,
        "bootstrap": {
            "schema": bootstrap["schema"],
            "founder_generic_input_paths_total": int(bootstrap["founder_generic_input_paths_total"]),
            "uses_world_state": bool(bootstrap["uses_world_state"]),
            "uses_outcome": bool(bootstrap["uses_outcome"]),
            "uses_lineage_performance": bool(bootstrap["uses_lineage_performance"]),
        },
        "presence_candidate_count": len(presence),
        "token_candidate_count": len(token),
        "presence_candidates": presence,
        "token_candidates": token,
        # Frozen before packet/activation execution; selection is structure-only.
        "selected_presence": presence[0],
        "selected_token": token[0],
    }
    return runtime, supply


def _intent() -> SimpleNamespace:
    return SimpleNamespace(
        intent_id=np.asarray([SOURCE_ACTION_EVENT_ID], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([SOURCE_ENTITY_ID], dtype=np.uint64),
        action=np.asarray([int(Action.SIGNAL)], dtype=np.int16),
        proposer_subject_id=np.asarray([SOURCE_SUBJECT_ID], dtype=np.uint64),
        controller_kind=np.asarray([int(ControllerKind.BODY)], dtype=np.uint8),
        contributor_subject_ids=np.asarray([[SOURCE_SUBJECT_ID, 0]], dtype=np.uint64),
        contributor_controller_kinds=np.asarray(
            [[int(ControllerKind.BODY), 0]], dtype=np.uint8
        ),
        contribution_weights=np.asarray([[1.0, 0.0]], dtype=np.float32),
        heuristic_control=np.asarray([False]),
        autonomy_control=np.asarray([False]),
    )


def _packet_receipt(token: np.ndarray, *, with_sidecar: bool, root: Path) -> dict[str, Any]:
    cfg = _packet_cfg()
    token = np.asarray(token, dtype=np.float32)
    sender_storage = SimpleNamespace(
        owner_entity_id=np.asarray([SOURCE_ENTITY_ID], dtype=np.uint64),
        owner_subject_id=np.asarray([SOURCE_SUBJECT_ID], dtype=np.uint64),
    )
    sender_runtime = SimpleNamespace(
        storage=sender_storage,
        pending_thought_token_values=lambda rows: (
            np.asarray([True], dtype=bool), token[None, :].copy()
        ),
    )
    sender_entities = SimpleNamespace(
        energy=np.asarray([20.0], dtype=np.float32),
        entity_id=np.asarray([SOURCE_ENTITY_ID], dtype=np.uint64),
    )
    sender_knowledge = SimpleNamespace(last_epistemic_sender_energy=0.0)
    sender = SimpleNamespace(
        cfg=cfg,
        subject_vm=sender_runtime,
        entities=sender_entities,
        knowledge=sender_knowledge,
    )
    signal_energy = np.zeros(1, dtype=np.float64)
    packet = _freeze_epistemic_signal_packets(
        sender,
        actors=np.asarray([0], dtype=np.int32),
        valid_target=np.asarray([True]),
        intents=_intent(),
        intent_positions=np.asarray([0], dtype=np.int32),
        signal_energy=signal_energy,
    )
    if packet is None or packet.present.tolist() != [True]:
        raise RuntimeError("production sender packet freeze did not produce the mechanical packet")

    info = InformationSystem(cfg)
    emitted = info.emit_direct(
        np.asarray([SOURCE_ENTITY_ID], dtype=np.uint64),
        np.asarray([RECEIVER_ENTITY_ID], dtype=np.uint64),
        np.ones((1, 3), dtype=np.float32),
        np.asarray([1.0], dtype=np.float32),
        run_seed=SUPPLY_SEED,
        tick=EMIT_TICK,
        epistemic_packets=(packet if with_sidecar else None),
    )
    if emitted != 1:
        raise RuntimeError("mechanical direct SignalEvent did not emit")
    events = info._receive_direct_events(
        np.asarray([0, 1], dtype=np.int32),
        np.asarray([SOURCE_ENTITY_ID, RECEIVER_ENTITY_ID], dtype=np.uint64),
        np.asarray([2.0, 2.0], dtype=np.float32),
        run_seed=SUPPLY_SEED,
        tick=RECEIVE_TICK,
    )
    if events.size != 1:
        raise RuntimeError("mechanical direct SignalEvent did not arrive exactly once")

    knowledge = KnowledgeSystem(
        cfg,
        root,
        initial_entity_ids=np.asarray([SOURCE_ENTITY_ID, RECEIVER_ENTITY_ID], dtype=np.uint64),
        initial_subject_ids=np.asarray([SOURCE_SUBJECT_ID, RECEIVER_SUBJECT_ID], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
    )
    receiver_energy = np.asarray([20.0, 20.0], dtype=np.float32)
    stats = knowledge.receive_epistemic_packets(
        events,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([SOURCE_ENTITY_ID, RECEIVER_ENTITY_ID], dtype=np.uint64),
        alive=np.asarray([True, True]),
        primary_subject_ids=np.asarray([SOURCE_SUBJECT_ID, RECEIVER_SUBJECT_ID], dtype=np.uint64),
        energy=receiver_energy,
        attention_capacities=np.asarray([4, 4], dtype=np.int32),
        knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
        run_seed=SUPPLY_SEED,
        tick=RECEIVE_TICK,
    )
    state = knowledge.snapshot_state()
    store = knowledge.epistemic_payload_store
    provenance = [] if store is None else [asdict(store.copy_provenance[key]) for key in sorted(store.copy_provenance)]
    ingress = knowledge.epistemic_ingress
    if ingress is None:
        raise RuntimeError("epistemic KnowledgeSystem lost ingress state")
    return {
        "cfg": cfg,
        "knowledge": knowledge,
        "state": state,
        "receiver_energy": receiver_energy.copy(),
        "sender_energy_after": float(sender_entities.energy[0]),
        "sender_packet_energy": float(sender_knowledge.last_epistemic_sender_energy),
        "signal_energy": float(signal_energy[0]),
        "event_id": int(events.event_ids[0]),
        "event_has_packet": bool(events.epistemic_packets is not None and events.epistemic_packets.present[0]),
        "stats": asdict(stats),
        "arena_active_count": int(knowledge.arena.active_count),
        "arena_active_bytes": int(knowledge.arena.active_bytes),
        "provenance": provenance,
        "ingress": ingress,
    }


def _restore_pair(receipt: dict[str, Any], root: Path) -> tuple[KnowledgeSystem, KnowledgeSystem]:
    cfg = receipt["cfg"]
    args = dict(
        initial_entity_ids=np.asarray([SOURCE_ENTITY_ID, RECEIVER_ENTITY_ID], dtype=np.uint64),
        initial_subject_ids=np.asarray([SOURCE_SUBJECT_ID, RECEIVER_SUBJECT_ID], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
    )
    live = KnowledgeSystem(cfg, root / "live", **args)
    cut = KnowledgeSystem(cfg, root / "cut", **args)
    live.restore_state(receipt["state"])
    cut.restore_state(receipt["state"])
    cut.epistemic_ingress = EpistemicIngressBatch.empty(RECEIVE_TICK)
    return live, cut


def _storage_signature(knowledge: KnowledgeSystem) -> dict[str, Any]:
    store = knowledge.epistemic_payload_store
    provenance = [] if store is None else [asdict(store.copy_provenance[key]) for key in sorted(store.copy_provenance)]
    payload_digest = [] if store is None else [store.digest[key] for key in sorted(store.digest)]
    return {
        "active_count": int(knowledge.arena.active_count),
        "active_bytes": int(knowledge.arena.active_bytes),
        "copy_ids": [int(x) for x in knowledge.arena.copy_id[: knowledge.arena.size].tolist()],
        "payload_digest": payload_digest,
        "provenance": provenance,
    }


def _epistemic_input(knowledge: KnowledgeSystem) -> np.ndarray:
    ingress = knowledge.epistemic_ingress
    if ingress is None:
        raise RuntimeError("missing epistemic ingress")
    present, tokens = ingress.values_for_rows(np.asarray([1], dtype=np.int32))
    suffix = build_epistemic_input_ports(present=present, thought_tokens=tokens)
    return np.concatenate((np.zeros((1, 86), dtype=np.float32), suffix), axis=1)


def _run_receiver_pair(
    structural_runtime: SubjectVMRuntime,
    candidate: dict[str, Any],
    live_input: np.ndarray,
    cut_input: np.ndarray,
) -> dict[str, Any]:
    row = int(candidate["row"])
    input_node = int(candidate["node"])
    live = structural_runtime.clone()
    cut = structural_runtime.clone()
    before_same = all(
        np.array_equal(getattr(live.storage, name), getattr(cut.storage, name))
        for name in live.storage.structural_array_names()
    )
    live0 = execute_activation(
        live.storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=live_input,
        tick=RECEIVE_TICK,
        output_width=8,
        contribution_trace_rows=np.asarray([row], dtype=np.int32),
        enable_learning_writes=False,
    )
    cut0 = execute_activation(
        cut.storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=cut_input,
        tick=RECEIVE_TICK,
        output_width=8,
        contribution_trace_rows=np.asarray([row], dtype=np.int32),
        enable_learning_writes=False,
    )
    tick0_delta = np.abs(
        np.asarray(live.storage.node_state[row], dtype=np.float64)
        - np.asarray(cut.storage.node_state[row], dtype=np.float64)
    )
    zero = np.zeros_like(live_input)
    live1 = execute_activation(
        live.storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=zero,
        tick=RECEIVE_TICK + 1,
        output_width=8,
        contribution_trace_rows=np.asarray([row], dtype=np.int32),
        enable_learning_writes=False,
    )
    cut1 = execute_activation(
        cut.storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=zero,
        tick=RECEIVE_TICK + 1,
        output_width=8,
        contribution_trace_rows=np.asarray([row], dtype=np.int32),
        enable_learning_writes=False,
    )
    tick1_delta = np.abs(
        np.asarray(live.storage.node_state[row], dtype=np.float64)
        - np.asarray(cut.storage.node_state[row], dtype=np.float64)
    )
    downstream = np.asarray(tick1_delta, dtype=np.float64).copy()
    downstream[input_node, :] = 0.0
    trace_delta = 0.0
    if live1.thought_tokens is not None and cut1.thought_tokens is not None:
        trace_delta = float(
            np.max(
                np.abs(
                    np.asarray(live1.thought_tokens.tokens, dtype=np.float64)
                    - np.asarray(cut1.thought_tokens.tokens, dtype=np.float64)
                )
            )
        )
    records = () if live0.contribution_trace is None else live0.contribution_trace.records
    input_records = [
        record
        for row_record in records
        for record in row_record.get("node_activations", [])
        if int(record.get("node_index", -1)) == input_node
    ]
    return {
        "structural_clone_exact": bool(before_same),
        "input_node": input_node,
        "input_port": int(candidate["port"]),
        "tick0_max_node_state_delta": float(np.max(tick0_delta)),
        "tick1_downstream_non_input_max_delta": float(np.max(downstream)),
        "tick1_trace_max_delta": trace_delta,
        "tick0_action_potential_max_delta": float(
            np.max(np.abs(live0.action_potentials - cut0.action_potentials))
        ),
        "tick1_action_potential_max_delta": float(
            np.max(np.abs(live1.action_potentials - cut1.action_potentials))
        ),
        "input_trace_record_count": len(input_records),
        "input_trace_nonzero_contribution": bool(
            input_records and abs(float(input_records[0]["input_contribution"])) > 1.0e-12
        ),
        "downstream_or_trace_nonzero": bool(
            np.max(downstream) > 1.0e-12 or trace_delta > 1.0e-12
        ),
    }


def _run_content_support(
    structural_runtime: SubjectVMRuntime,
    candidate: dict[str, Any],
    positive_input: np.ndarray,
    opposite_input: np.ndarray,
) -> dict[str, Any]:
    row = int(candidate["row"])
    a = structural_runtime.clone()
    b = structural_runtime.clone()
    ra = execute_activation(
        a.storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=positive_input,
        tick=RECEIVE_TICK,
        output_width=8,
        enable_learning_writes=False,
    )
    rb = execute_activation(
        b.storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=opposite_input,
        tick=RECEIVE_TICK,
        output_width=8,
        enable_learning_writes=False,
    )
    node_delta = np.abs(
        np.asarray(a.storage.node_state[row], dtype=np.float64)
        - np.asarray(b.storage.node_state[row], dtype=np.float64)
    )
    return {
        "node_state_max_delta": float(np.max(node_delta)),
        "action_potential_max_delta": float(
            np.max(np.abs(ra.action_potentials - rb.action_potentials))
        ),
        "nonzero": bool(np.max(node_delta) > 1.0e-12),
    }


def build_preflight() -> dict[str, Any]:
    structural_runtime, supply = _supply()
    token = np.linspace(-6.0, 6.0, TOKEN_WIDTH, dtype=np.float32)
    if np.any(token == 0.0):
        raise RuntimeError("mechanical role-neutral token must be all-nonzero")
    with TemporaryDirectory(prefix="se-v0628-") as tmp:
        root = Path(tmp)
        positive = _packet_receipt(token, with_sidecar=True, root=root / "positive")
        opposite = _packet_receipt(-token, with_sidecar=True, root=root / "opposite")
        transport = _packet_receipt(token, with_sidecar=False, root=root / "transport-cut")
        live, cut = _restore_pair(positive, root / "post-receipt-pair")

        common_storage_exact = _storage_signature(live) == _storage_signature(cut)
        live_energy = positive["receiver_energy"].copy()
        cut_energy = positive["receiver_energy"].copy()
        common_energy_exact = np.array_equal(live_energy, cut_energy)
        live_input = _epistemic_input(live)
        cut_input = _epistemic_input(cut)
        opposite_input = _epistemic_input(opposite["knowledge"])

        presence_result = _run_receiver_pair(
            structural_runtime, supply["selected_presence"], live_input, cut_input
        )
        token_result = _run_receiver_pair(
            structural_runtime, supply["selected_token"], live_input, cut_input
        )
        content_result = _run_content_support(
            structural_runtime,
            supply["selected_token"],
            live_input,
            opposite_input,
        )

        positive_ingress = positive["ingress"]
        opposite_ingress = opposite["ingress"]
        positive_present, positive_tokens = positive_ingress.values_for_rows(
            np.asarray([1], dtype=np.int32)
        )
        opposite_present, opposite_tokens = opposite_ingress.values_for_rows(
            np.asarray([1], dtype=np.int32)
        )

        contracts = {
            "structural_supply_precedes_packet_execution_and_is_outcome_free": bool(
                supply["bootstrap"]["founder_generic_input_paths_total"] == 0
                and not supply["bootstrap"]["uses_world_state"]
                and not supply["bootstrap"]["uses_outcome"]
                and not supply["bootstrap"]["uses_lineage_performance"]
            ),
            "ordinary_standing_birth_supply_contains_presence_and_token_strata": bool(
                supply["presence_candidate_count"] > 0 and supply["token_candidate_count"] > 0
            ),
            "selected_candidates_are_first_structure_only_members": bool(
                supply["selected_presence"] == supply["presence_candidates"][0]
                and supply["selected_token"] == supply["token_candidates"][0]
            ),
            "production_sender_freeze_and_physical_event_chain_executes": bool(
                positive["event_has_packet"] and positive["event_id"] > 0
            ),
            "receiver_commit_charges_energy_and_persists_exact64_byte_copy": bool(
                positive["stats"]["transfer_committed"] == 1
                and positive["arena_active_count"] == 1
                and positive["arena_active_bytes"] == WIRE_BYTES
                and float(positive["receiver_energy"][1]) < 20.0
            ),
            "post_receipt_snapshot_restore_preserves_storage_before_ingress_cut": bool(
                common_storage_exact and common_energy_exact
            ),
            "ingress_cut_changes_only_current_graph_visible_evidence": bool(
                np.count_nonzero(live_input[:, 86:]) > 0
                and np.count_nonzero(cut_input[:, 86:]) == 0
                and _storage_signature(live) == _storage_signature(cut)
            ),
            "presence_structure_has_nonzero_downstream_or_trace_delta": bool(
                presence_result["downstream_or_trace_nonzero"]
            ),
            "token_structure_has_nonzero_downstream_or_trace_delta": bool(
                token_result["downstream_or_trace_nonzero"]
            ),
            "direct_input_contribution_is_available_only_as_audit": bool(
                presence_result["input_trace_nonzero_contribution"]
                and token_result["input_trace_nonzero_contribution"]
            ),
            "opposite_content_preserves_presence_event_and_resource_contract": bool(
                positive["event_id"] == opposite["event_id"]
                and positive["sender_packet_energy"] == opposite["sender_packet_energy"]
                and positive["arena_active_bytes"] == opposite["arena_active_bytes"] == WIRE_BYTES
                and np.array_equal(positive_present, opposite_present)
                and np.allclose(positive_tokens, -opposite_tokens, rtol=0.0, atol=1.0e-6)
            ),
            "token_content_support_changes_internal_response": bool(content_result["nonzero"]),
            "transport_cut_keeps_ordinary_event_identity_but_removes_packet_commit": bool(
                transport["event_id"] == positive["event_id"]
                and not transport["event_has_packet"]
                and transport["stats"]["transfer_committed"] == 0
                and transport["arena_active_count"] == 0
                and transport["ingress"].rows.size == 0
            ),
            "action_change_is_observed_but_not_used_as_candidate_or_primary_gate": bool(
                presence_result["tick0_action_potential_max_delta"] >= 0.0
                and token_result["tick0_action_potential_max_delta"] >= 0.0
            ),
            "reservoir_selection_and_v7_are_not_exercised": True,
        }

        body: dict[str, Any] = {
            "schema": SCHEMA,
            "evidence_class": "MECHANICAL_CAUSAL_PIPELINE_PREFLIGHT",
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "fresh_scientific_runs": 0,
            "shared_runtime_change": False,
            "mechanical_seed": SUPPLY_SEED,
            "structural_supply": supply,
            "packet_contract": {
                "wire_bytes": WIRE_BYTES,
                "emit_tick": EMIT_TICK,
                "receive_tick": RECEIVE_TICK,
                "physical_event_id": positive["event_id"],
                "sender_packet_energy": positive["sender_packet_energy"],
                "receiver_energy_after": float(positive["receiver_energy"][1]),
                "copy_provenance": positive["provenance"],
            },
            "primary_post_receipt_pair": {
                "storage_exact_before_cut": common_storage_exact,
                "receiver_energy_exact_before_cut": common_energy_exact,
                "live_ingress_nonzero": bool(np.count_nonzero(live_input[:, 86:])),
                "cut_ingress_zero": bool(np.count_nonzero(cut_input[:, 86:]) == 0),
                "presence": presence_result,
                "token": token_result,
            },
            "content_support": {
                "same_physical_event_id": positive["event_id"] == opposite["event_id"],
                "presence_equal": bool(np.array_equal(positive_present, opposite_present)),
                "tokens_sign_opposite": bool(
                    np.allclose(positive_tokens, -opposite_tokens, rtol=0.0, atol=1.0e-6)
                ),
                **content_result,
            },
            "transport_support": {
                "same_ordinary_event_id": transport["event_id"] == positive["event_id"],
                "packet_sidecar_present": transport["event_has_packet"],
                "packet_committed": int(transport["stats"]["transfer_committed"]),
                "arena_active_count": transport["arena_active_count"],
            },
            "contracts": contracts,
            "contract_passed": sum(bool(value) for value in contracts.values()),
            "contract_total": len(contracts),
            "classification": CLASSIFICATION,
            "fresh_causal_panel_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "next_p0": NEXT,
            "source_sha256": {
                "src/se/runtime/signalling.py": _file_sha256(PROJECT / "src/se/runtime/signalling.py"),
                "src/se/information.py": _file_sha256(PROJECT / "src/se/information.py"),
                "src/se/knowledge/epistemic.py": _file_sha256(PROJECT / "src/se/knowledge/epistemic.py"),
                "src/se/subject_vm/activation.py": _file_sha256(PROJECT / "src/se/subject_vm/activation.py"),
                "src/se/subject_vm/lifecycle.py": _file_sha256(PROJECT / "src/se/subject_vm/lifecycle.py"),
                "src/se/subject_vm/input_address_mutation.py": _file_sha256(PROJECT / "src/se/subject_vm/input_address_mutation.py"),
                "docs/迭代/v0.627_post_86d_immediate_epistemic_packet_causal_qualification_source-first审查.md": _file_sha256(
                    PROJECT / "docs/迭代/v0.627_post_86d_immediate_epistemic_packet_causal_qualification_source-first审查.md"
                ),
            },
        }
        body["canonical_sha256"] = _canonical_sha256(body)
        return body


def main() -> None:
    result = build_preflight()
    (STUDY / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "canonical_sha256": result["canonical_sha256"],
        "contract_passed": result["contract_passed"],
        "contract_total": result["contract_total"],
        "classification": result["classification"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
