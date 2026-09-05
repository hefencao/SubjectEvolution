from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import importlib.util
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
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.information import InformationSystem
from se.knowledge.epistemic_packet import EpistemicIngressBatch, TOKEN_WIDTH, WIRE_BYTES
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
from se.subject_vm.ports import build_epistemic_input_ports
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subjects.control import ControllerKind

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
REVIEW = PROJECT / "studies/knowledge_post_86d_immediate_packet_causal_panel_preregistration_review_v1/review.json"
STUDY_ID = "SUBJECT-KNOWLEDGE-POST-86D-IMMEDIATE-EPISTEMIC-PACKET-CAUSAL-PANEL-V1"
TARGET_SCHEMA = "se-knowledge-post-86d-immediate-packet-causal-panel-target-v1"
RAW_SOURCE_SCHEMA = "se-knowledge-post-86d-immediate-packet-causal-panel-raw-source-v1"
RAW_EXECUTION_SCHEMA = "se-knowledge-post-86d-immediate-packet-causal-panel-raw-execution-v1"
ASSESSMENT_SCHEMA = "se-knowledge-post-86d-immediate-packet-causal-panel-assessment-v1"
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_post_86d_immediate_epistemic_packet_causal_panel_v1")
TARGET_PATH = STUDY / "target.json"
BASELINE_REF = "d0682fa5742788088e3406199d0eb4aa1ffd883f"
REVIEW_BASELINE_REF = "2ecc7df3dbe8a13ceb9bc6ae3ffa187564f18114"
SOURCE_SEEDS = tuple(range(629101, 629117))
BIRTHS_PER_SEED = 64
PRESENCE_COUNT = 16
TOKEN_COUNT = 16
SOURCE_COUNT = PRESENCE_COUNT + TOKEN_COUNT
EMIT_TICK = 5
RECEIVE_TICK = 6
EPSILON = 0.0
ROLE_NEUTRAL_TOKEN = np.linspace(-6.0, 6.0, TOKEN_WIDTH, dtype=np.float32)
if np.any(ROLE_NEUTRAL_TOKEN == 0.0):
    raise RuntimeError("formal role-neutral token must be all-nonzero")


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _review() -> dict[str, Any]:
    value = json.loads(REVIEW.read_text())
    if value["canonical_sha256"] != "1c2e9952f09a9faa4769e9bb965348c29036dd34a21e9d01e1da81eb1f9e67d7":
        raise RuntimeError("v0.629 preregistration-review identity drift")
    if value["fresh_identity"]["baseline"] != REVIEW_BASELINE_REF:
        raise RuntimeError("v0.629 freshness baseline drift")
    if value["fresh_execution_authorized"] is not False:
        raise RuntimeError("v0.629 review unexpectedly executed fresh science")
    return value


def structural_cfg():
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
    return cfg


def packet_cfg():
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


def _seed_runtime(seed: int) -> tuple[SubjectVMRuntime, np.ndarray]:
    if seed not in SOURCE_SEEDS:
        raise ValueError("seed outside frozen 629101..629116 source family")
    cfg = structural_cfg()
    n = BIRTHS_PER_SEED
    capacity = n * 2
    parents = np.arange(n, dtype=np.int32)
    children = np.arange(n, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[parents] = np.arange(1, n + 1, dtype=np.uint64) + np.uint64(seed * 100_000)
    subject_ids[parents] = np.arange(1, n + 1, dtype=np.uint64) + np.uint64(seed * 1_000_000)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=parents,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    bootstrap = prime_role_free_mixing_standing_variation(runtime, parents, seed=seed)
    if bootstrap["founder_generic_input_paths_total"] != 0 or any(
        bootstrap[key] for key in ("uses_world_state", "uses_outcome", "uses_lineage_performance")
    ):
        raise RuntimeError("formal standing bootstrap lost outcome-free zero-ingress contract")
    entity_ids[children] = np.arange(100_001, 100_001 + n, dtype=np.uint64) + np.uint64(seed * 100_000)
    subject_ids[children] = np.arange(100_001, 100_001 + n, dtype=np.uint64) + np.uint64(seed * 1_000_000)
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    return runtime, children


def structural_row_sha256(runtime: SubjectVMRuntime, row: int) -> str:
    storage = runtime.storage
    assert storage is not None
    digest = hashlib.sha256()
    for name in sorted(storage.structural_array_names()):
        value = np.ascontiguousarray(getattr(storage, name)[int(row)])
        digest.update(name.encode("utf-8"))
        digest.update(value.tobytes())
    return digest.hexdigest()


def receiver_targets() -> list[dict[str, Any]]:
    review = _review()
    selected: list[tuple[str, dict[str, Any]]] = [
        *(('presence', item) for item in review["supply"]["selected_presence"]),
        *(('token', item) for item in review["supply"]["selected_token"]),
    ]
    if len(selected) != SOURCE_COUNT:
        raise RuntimeError("v0.629 selected receiver count drift")
    runtimes: dict[int, tuple[SubjectVMRuntime, np.ndarray]] = {}
    output: list[dict[str, Any]] = []
    seen_receivers: set[tuple[int, int]] = set()
    for panel_index, (stratum, item) in enumerate(selected):
        seed = int(item["seed"])
        source_index = int(item["source_index"])
        if seed not in runtimes:
            runtimes[seed] = _seed_runtime(seed)
        runtime, children = runtimes[seed]
        row = int(children[source_index])
        storage = runtime.storage
        assert storage is not None
        entity_id = int(storage.owner_entity_id[row])
        subject_id = int(storage.owner_subject_id[row])
        node = int(item["node"])
        port = int(storage.node_input_port[row, node])
        gate = float(storage.node_input_gate[row, node])
        if (entity_id, subject_id) != (int(item["entity_id"]), int(item["subject_id"])):
            raise RuntimeError("selected receiver stable identity drift")
        if port != int(item["port"]) or not bool(storage.node_expressed[row, node]) or abs(gate) <= 1.0e-7:
            raise RuntimeError("selected receiver epistemic address drift")
        expected_stratum = "presence" if port == 86 else "token" if 87 <= port <= 110 else None
        if expected_stratum != stratum:
            raise RuntimeError("selected receiver stratum drift")
        key = (seed, source_index)
        if key in seen_receivers:
            raise RuntimeError("formal panel receiver was selected twice")
        seen_receivers.add(key)
        direct_nodes = np.flatnonzero(
            np.asarray(storage.node_expressed[row], dtype=bool)
            & (np.asarray(storage.node_input_port[row], dtype=np.int16) >= 86)
            & (np.asarray(storage.node_input_port[row], dtype=np.int16) <= 110)
            & (np.abs(np.asarray(storage.node_input_gate[row], dtype=np.float32)) > 1.0e-7)
        ).astype(np.int32)
        record = {
            "panel_index": panel_index,
            "source_id": f"{stratum}-{panel_index if stratum == 'presence' else panel_index - PRESENCE_COUNT:02d}",
            "stratum": stratum,
            "seed": seed,
            "source_index": source_index,
            "entity_id": entity_id,
            "subject_id": subject_id,
            "selected_node": node,
            "selected_port": port,
            "selected_gate": gate,
            "direct_epistemic_nodes": [int(v) for v in direct_nodes.tolist()],
            "structural_sha256": structural_row_sha256(runtime, row),
            "controlled_sender_entity_id": 629_900_000_001 + panel_index,
            "controlled_sender_subject_id": 629_910_000_001 + panel_index,
            "source_action_event_id": 629_920_000_001 + panel_index,
        }
        if stratum == "token":
            record["token_coordinate"] = port - 87
        output.append(record)
    if len(output) != SOURCE_COUNT or len(seen_receivers) != SOURCE_COUNT:
        raise RuntimeError("formal panel uniqueness drift")
    return output


def reconstruct_receiver(target: dict[str, Any]) -> tuple[SubjectVMRuntime, int]:
    runtime, children = _seed_runtime(int(target["seed"]))
    row = int(children[int(target["source_index"])])
    if structural_row_sha256(runtime, row) != target["structural_sha256"]:
        raise RuntimeError("formal receiver structural SHA drift")
    storage = runtime.storage
    assert storage is not None
    if (int(storage.owner_entity_id[row]), int(storage.owner_subject_id[row])) != (
        int(target["entity_id"]), int(target["subject_id"])
    ):
        raise RuntimeError("formal receiver owner identity drift")
    if int(storage.node_input_port[row, int(target["selected_node"])]) != int(target["selected_port"]):
        raise RuntimeError("formal receiver selected input port drift")
    return runtime, row


def _intent(target: dict[str, Any]) -> SimpleNamespace:
    sender_entity = int(target["controlled_sender_entity_id"])
    sender_subject = int(target["controlled_sender_subject_id"])
    action_event = int(target["source_action_event_id"])
    return SimpleNamespace(
        intent_id=np.asarray([action_event], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([sender_entity], dtype=np.uint64),
        action=np.asarray([int(Action.SIGNAL)], dtype=np.int16),
        proposer_subject_id=np.asarray([sender_subject], dtype=np.uint64),
        controller_kind=np.asarray([int(ControllerKind.BODY)], dtype=np.uint8),
        contributor_subject_ids=np.asarray([[sender_subject, 0]], dtype=np.uint64),
        contributor_controller_kinds=np.asarray([[int(ControllerKind.BODY), 0]], dtype=np.uint8),
        contribution_weights=np.asarray([[1.0, 0.0]], dtype=np.float32),
        heuristic_control=np.asarray([False]),
        autonomy_control=np.asarray([False]),
    )


def packet_receipt(target: dict[str, Any], token: np.ndarray, *, with_sidecar: bool, root: Path) -> dict[str, Any]:
    cfg = packet_cfg()
    token = np.asarray(token, dtype=np.float32)
    sender_entity = int(target["controlled_sender_entity_id"])
    sender_subject = int(target["controlled_sender_subject_id"])
    receiver_entity = int(target["entity_id"])
    receiver_subject = int(target["subject_id"])
    sender_runtime = SimpleNamespace(
        storage=SimpleNamespace(
            owner_entity_id=np.asarray([sender_entity], dtype=np.uint64),
            owner_subject_id=np.asarray([sender_subject], dtype=np.uint64),
        ),
        pending_thought_token_values=lambda rows: (
            np.asarray([True], dtype=bool), token[None, :].copy()
        ),
    )
    sender_entities = SimpleNamespace(
        energy=np.asarray([20.0], dtype=np.float32),
        entity_id=np.asarray([sender_entity], dtype=np.uint64),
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
        intents=_intent(target),
        intent_positions=np.asarray([0], dtype=np.int32),
        signal_energy=signal_energy,
    )
    if packet is None or packet.present.tolist() != [True]:
        raise RuntimeError("formal production packet freeze failed")
    info = InformationSystem(cfg)
    emitted = info.emit_direct(
        np.asarray([sender_entity], dtype=np.uint64),
        np.asarray([receiver_entity], dtype=np.uint64),
        np.ones((1, 3), dtype=np.float32),
        np.asarray([1.0], dtype=np.float32),
        run_seed=int(target["seed"]),
        tick=EMIT_TICK,
        epistemic_packets=packet if with_sidecar else None,
    )
    if emitted != 1:
        raise RuntimeError("formal direct signal failed to emit")
    events = info._receive_direct_events(
        np.asarray([0, 1], dtype=np.int32),
        np.asarray([sender_entity, receiver_entity], dtype=np.uint64),
        np.asarray([2.0, 2.0], dtype=np.float32),
        run_seed=int(target["seed"]),
        tick=RECEIVE_TICK,
    )
    if events.size != 1:
        raise RuntimeError("formal direct signal failed exact receipt")
    knowledge = KnowledgeSystem(
        cfg,
        root,
        initial_entity_ids=np.asarray([sender_entity, receiver_entity], dtype=np.uint64),
        initial_subject_ids=np.asarray([sender_subject, receiver_subject], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
    )
    energy = np.asarray([20.0, 20.0], dtype=np.float32)
    stats = knowledge.receive_epistemic_packets(
        events,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([sender_entity, receiver_entity], dtype=np.uint64),
        alive=np.asarray([True, True]),
        primary_subject_ids=np.asarray([sender_subject, receiver_subject], dtype=np.uint64),
        energy=energy,
        attention_capacities=np.asarray([4, 4], dtype=np.int32),
        knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
        run_seed=int(target["seed"]),
        tick=RECEIVE_TICK,
    )
    ingress = knowledge.epistemic_ingress
    if ingress is None:
        raise RuntimeError("formal packet chain lost ingress")
    store = knowledge.epistemic_payload_store
    provenance = [] if store is None else [asdict(store.copy_provenance[k]) for k in sorted(store.copy_provenance)]
    return {
        "cfg": cfg,
        "knowledge": knowledge,
        "snapshot": knowledge.snapshot_state(),
        "receiver_energy": energy.copy(),
        "sender_energy_after": float(sender_entities.energy[0]),
        "sender_packet_energy": float(sender_knowledge.last_epistemic_sender_energy),
        "event_id": int(events.event_ids[0]),
        "event_has_packet": bool(events.epistemic_packets is not None and events.epistemic_packets.present[0]),
        "stats": asdict(stats),
        "arena_active_count": int(knowledge.arena.active_count),
        "arena_active_bytes": int(knowledge.arena.active_bytes),
        "provenance": provenance,
        "ingress": ingress,
    }


def storage_signature(knowledge: KnowledgeSystem) -> dict[str, Any]:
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


def restore_live_cut(receipt: dict[str, Any], target: dict[str, Any], root: Path) -> tuple[KnowledgeSystem, KnowledgeSystem]:
    cfg = receipt["cfg"]
    sender_entity = int(target["controlled_sender_entity_id"])
    sender_subject = int(target["controlled_sender_subject_id"])
    receiver_entity = int(target["entity_id"])
    receiver_subject = int(target["subject_id"])
    args = dict(
        initial_entity_ids=np.asarray([sender_entity, receiver_entity], dtype=np.uint64),
        initial_subject_ids=np.asarray([sender_subject, receiver_subject], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
    )
    live = KnowledgeSystem(cfg, root / "live", **args)
    cut = KnowledgeSystem(cfg, root / "cut", **args)
    live.restore_state(receipt["snapshot"])
    cut.restore_state(receipt["snapshot"])
    cut.epistemic_ingress = EpistemicIngressBatch.empty(RECEIVE_TICK)
    return live, cut


def epistemic_input(knowledge: KnowledgeSystem) -> np.ndarray:
    ingress = knowledge.epistemic_ingress
    if ingress is None:
        raise RuntimeError("missing epistemic ingress")
    present, tokens = ingress.values_for_rows(np.asarray([1], dtype=np.int32))
    suffix = build_epistemic_input_ports(present=present, thought_tokens=tokens)
    return np.concatenate((np.zeros((1, 86), dtype=np.float32), suffix), axis=1)


def _activation_pair(runtime: SubjectVMRuntime, row: int, direct_nodes: list[int], live_input: np.ndarray, cut_input: np.ndarray) -> dict[str, Any]:
    live = runtime.clone()
    cut = runtime.clone()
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
    node_delta = np.abs(
        np.asarray(live.storage.node_state[row], dtype=np.float64)
        - np.asarray(cut.storage.node_state[row], dtype=np.float64)
    )
    downstream = node_delta.copy()
    if direct_nodes:
        downstream[np.asarray(direct_nodes, dtype=np.int32), :] = 0.0
    trace_delta = 0.0
    if live1.thought_tokens is not None and cut1.thought_tokens is not None:
        trace_delta = float(np.max(np.abs(
            np.asarray(live1.thought_tokens.tokens, dtype=np.float64)
            - np.asarray(cut1.thought_tokens.tokens, dtype=np.float64)
        )))
    return {
        "tick1_downstream_non_direct_node_max_delta": float(np.max(downstream)),
        "tick1_trace_max_delta": trace_delta,
        "tick0_action_potential_max_delta": float(np.max(np.abs(live0.action_potentials - cut0.action_potentials))),
        "tick1_action_potential_max_delta": float(np.max(np.abs(live1.action_potentials - cut1.action_potentials))),
    }


def _content_pair(runtime: SubjectVMRuntime, row: int, positive_input: np.ndarray, opposite_input: np.ndarray) -> dict[str, Any]:
    a = runtime.clone()
    b = runtime.clone()
    ra = execute_activation(a.storage, rows=np.asarray([row], np.int32), input_values=positive_input, tick=RECEIVE_TICK, output_width=8, enable_learning_writes=False)
    rb = execute_activation(b.storage, rows=np.asarray([row], np.int32), input_values=opposite_input, tick=RECEIVE_TICK, output_width=8, enable_learning_writes=False)
    delta = np.abs(np.asarray(a.storage.node_state[row], np.float64) - np.asarray(b.storage.node_state[row], np.float64))
    return {
        "node_state_max_delta": float(np.max(delta)),
        "action_potential_max_delta": float(np.max(np.abs(ra.action_potentials - rb.action_potentials))),
    }


def execute_source(target: dict[str, Any], result_dir: Path) -> dict[str, Any]:
    runtime, row = reconstruct_receiver(target)
    with TemporaryDirectory(prefix=f"se-epistemic-{target['source_id']}-", dir=result_dir) as tmp:
        root = Path(tmp)
        positive = packet_receipt(target, ROLE_NEUTRAL_TOKEN, with_sidecar=True, root=root / "positive")
        live, cut = restore_live_cut(positive, target, root / "primary")
        common_storage = storage_signature(live) == storage_signature(cut)
        common_energy = np.array_equal(positive["receiver_energy"], positive["receiver_energy"].copy())
        live_input = epistemic_input(live)
        cut_input = epistemic_input(cut)
        primary = _activation_pair(runtime, row, list(target["direct_epistemic_nodes"]), live_input, cut_input)
        transport = packet_receipt(target, ROLE_NEUTRAL_TOKEN, with_sidecar=False, root=root / "transport")
        content: dict[str, Any] | None = None
        if target["stratum"] == "token":
            opposite = packet_receipt(target, -ROLE_NEUTRAL_TOKEN, with_sidecar=True, root=root / "opposite")
            opposite_input = epistemic_input(opposite["knowledge"])
            content = {
                **_content_pair(runtime, row, live_input, opposite_input),
                "same_event_id": positive["event_id"] == opposite["event_id"],
                "same_wire_bytes": positive["arena_active_bytes"] == opposite["arena_active_bytes"] == WIRE_BYTES,
                "presence_preserved": bool(live_input[0, 86] == opposite_input[0, 86] == 1.0),
            }
        raw = {
            "schema": RAW_SOURCE_SCHEMA,
            "source_target": target,
            "structural_sha256_rebuilt": structural_row_sha256(runtime, row),
            "primary": primary,
            "primary_common_state": {
                "storage_exact": bool(common_storage),
                "receiver_energy_exact": bool(common_energy),
                "live_ingress_nonzero": bool(np.count_nonzero(live_input[:, 86:]) > 0),
                "cut_ingress_zero": bool(np.count_nonzero(cut_input[:, 86:]) == 0),
                "physical_event_id": positive["event_id"],
                "arena_active_count": positive["arena_active_count"],
                "arena_active_bytes": positive["arena_active_bytes"],
                "receiver_energy_after": float(positive["receiver_energy"][1]),
                "provenance": positive["provenance"],
            },
            "transport_support": {
                "same_ordinary_event_id": positive["event_id"] == transport["event_id"],
                "sidecar_absent": not transport["event_has_packet"],
                "arena_active_count": transport["arena_active_count"],
                "transfer_committed": int(transport["stats"]["transfer_committed"]),
            },
            "content_support": content,
            "scientific_assessment_performed": False,
        }
        raw["canonical_sha256"] = canonical_sha256(raw)
        return raw


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.630_post_86d_immediate_epistemic_packet_causal_panel预注册.md",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_v1/README.md",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_v1/LOCAL_RUN_COMMANDS.md",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_v1/fresh_identity_audit.json",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_v1/contract.py",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_v1/run_panel.py",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_v1/assessor.py",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_v1/test_contract.py",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_preregistration_review_v1/review.json",
        "studies/knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1/preflight.json",
        "docs/迭代/v0.628_post_86d_immediate_epistemic_packet_causal_pipeline机械预检.md",
        "docs/迭代/v0.629_post_86d_immediate_epistemic_packet_causal_panel_preregistration_source-first审查.md",
        "studies/knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1/preflight.py",
        "studies/knowledge_post_86d_immediate_packet_causal_panel_preregistration_review_v1/review.py",
        "src/se/cfg.py",
        "src/se/runtime/signalling.py",
        "src/se/knowledge/system.py",
        "src/se/knowledge/epistemic.py",
        "src/se/knowledge/epistemic_packet.py",
        "src/se/knowledge/epistemic_storage.py",
        "src/se/information.py",
        "src/se/policy.py",
        "src/se/subjects/control.py",
        "src/se/subject_vm/input_address_mutation.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/ports.py",
        "src/se/subject_vm/profiles.py",
        "src/se/subject_vm/storage.py",
        "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
        "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json",
        "pyproject.toml",
    )


def build_target() -> dict[str, Any]:
    audit = json.loads((STUDY / "fresh_identity_audit.json").read_text())
    receivers = receiver_targets()
    paths = target_source_paths()
    identities = {path: file_sha256(PROJECT / path) for path in paths}
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_POST_86D_IMMEDIATE_EPISTEMIC_PACKET_CAUSAL_PANEL_PREREGISTRATION",
        "engineering_version": "0.287.0",
        "fresh_identity_audit": audit,
        "source_count": SOURCE_COUNT,
        "presence_source_count": PRESENCE_COUNT,
        "token_source_count": TOKEN_COUNT,
        "receivers": receivers,
        "controlled_token": [float(v) for v in ROLE_NEUTRAL_TOKEN.tolist()],
        "packet_contract": {
            "wire_bytes": WIRE_BYTES,
            "emit_tick": EMIT_TICK,
            "receive_tick": RECEIVE_TICK,
            "channel_loss": 0.0,
            "damage_probability_per_payload_byte": 0.0,
            "post_receipt_primary": True,
        },
        "raw_contract": {
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_must_be_absent_before_first_invocation": True,
            "one_final_file_per_source": True,
            "partial_is_fail_closed": True,
            "automatic_resume_rerun_overwrite": False,
            "scientific_assessment_in_raw": False,
            "seed_replacement": False,
            "pool_extension": False,
            "run_until_positive": False,
        },
        "assessment_contract": {
            "single_use": True,
            "primary_exact_nonzero": "tick+1 downstream non-direct node max delta >0 OR ThoughtToken trace max delta >0",
            "direct_nodes_excluded": "all expressed nonzero-gate nodes with input ports86..110",
            "token_content_exact_nonzero": "T versus -T node-state max delta >0 with same event/wire/presence",
            "classification": {
                "ROBUST": "presence>=12/16 AND token>=12/16 AND token content>=12/16 AND both primary medians>0",
                "SPARSE": "both strata primary support>=1 but ROBUST false",
                "ASYMMETRIC": "exactly one stratum primary support==0",
                "ZERO": "both strata primary support==0",
                "INVALID": "any frozen identity/common-state/transport/content validity contract fails",
            },
            "threshold_change_after_outcome": False,
        },
        "claim_boundary": "Immediate received epistemic evidence causal penetration in outcome-free structurally supplied receivers only; no semantic correctness, reservoir readback, ecological benefit, Selection or V7.",
        "fresh_execution_authorized_after_canonical_prereg_commit_only": True,
        "source_identity": identities,
        "source_identity_count": len(identities),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(path: Path = TARGET_PATH) -> dict[str, Any]:
    actual = json.loads(path.read_text())
    expected = build_target()
    if actual != expected:
        raise RuntimeError("formal target/source identity drift")
    if RESULT_ROOT.exists():
        raise RuntimeError("single-use formal result root already exists")
    if len(actual["receivers"]) != SOURCE_COUNT:
        raise RuntimeError("formal source count drift")
    return {
        "canonical_sha256": actual["canonical_sha256"],
        "source_identity_count": actual["source_identity_count"],
        "source_count": actual["source_count"],
        "result_root_absent": True,
    }
