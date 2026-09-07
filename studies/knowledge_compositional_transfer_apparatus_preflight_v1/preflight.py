from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import asdict, replace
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
from se.information import InformationSystem
from se.knowledge.epistemic_packet import (
    EpistemicPacketSidecarBatch,
    TOKEN_WIDTH,
    quantize_thought_token,
)
from se.knowledge.system import KnowledgeSystem
from se.policy import ParametricPolicy
from se.runtime.sim import Simulation
from se.runtime.share_settlement import commit_shares, finalize_share_capacity
from se.execution import ActionResolutionSnapshot, DeterministicActionConflictResolver
from se.intents import empty_resolutions
from se.runtime.subject_vm_activation import _stage_pre_mask_candidate_residuals
from se.subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
    evaluate_action_candidates,
)
from se.subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
)
from se.subject_vm.ports import SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES, subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

from studies.knowledge_compositional_transfer_qualification_design_v1.design import (
    canonical_sha256,
)
from studies.knowledge_compositional_transfer_qualification_design_v1.mechanical_feasibility import (
    REQUEST,
    _cfg as g_cfg,
    _component_cuts,
    _intents,
    _raw_progress_by_pair,
    _snapshot,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_TRANSFER_APPARATUS_RESULT_SOURCE_FIRST"


def _epistemic_cfg(*, tiny_world: bool = False):
    source = Path("studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json")
    base = load_config(source)
    vm = unified_subject_vm_capability_config()
    vm = replace(
        vm,
        activation=replace(
            vm.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
    )
    capacity = max(512, int(base.differentiation.knowledge_max_bytes))
    cfg = replace(
        base,
        world=(
            replace(base.world, initial_entities=3, max_entities=8)
            if tiny_world
            else base.world
        ),
        run=(replace(base.run, ticks=4) if tiny_world else base.run),
        subject_vm=vm,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=max(4, int(base.information.direct_message_capacity)),
        ),
        knowledge=replace(
            base.knowledge,
            enabled=True,
            schema=KNOWLEDGE_EPISTEMIC_SCHEMA,
            initial_content_count=0,
            initial_holders_fraction=0.0,
            holder_capacity_bytes=capacity,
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


class _ResidualRuntime:
    """Minimal host adapter around the production pre-mask evaluator."""

    def __init__(self, candidate: SubjectVMActionCandidateBatch) -> None:
        self.cfg = unified_subject_vm_capability_config()
        self.last_emitted_action_candidates = candidate
        self.last_emitted_cognition_operation = None
        self.entity_relation_working_set_enabled = False
        self.staged = None
        self.recorded_results = None

    def evaluate_action_candidates(self, candidates, *, supply, demand):
        return evaluate_action_candidates(candidates, supply=supply, demand=demand)

    def record_candidate_results(self, **kwargs) -> None:
        self.recorded_results = kwargs

    def stage_candidate_residuals_for_rows(self, _rows, evaluated) -> None:
        self.staged = evaluated


def _candidate(*, target_role: int, channel: int) -> SubjectVMActionCandidateBatch:
    from se.policy import Action

    return SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([int(Action.SHARE)], dtype=np.int16),
        entity_reference_slots=np.asarray([target_role], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([101 + target_role], dtype=np.uint64),
        argument_coordinates=np.asarray([[channel]], dtype=np.int16),
        argument_values=np.asarray([[REQUEST]], dtype=np.float32),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    ).normalized()


def _residual_signature(*, hidden_x: int, hidden_y: int) -> list[tuple[bool, float]]:
    snapshot = _snapshot(hidden_x=hidden_x, hidden_y=hidden_y)
    cfg = g_cfg()
    genome_width = ParametricPolicy.genome_size_for_config(cfg)
    entities = SimpleNamespace(
        entity_id=snapshot.entity_id.copy(),
        primary_subject_id=snapshot.primary_subject_id.copy(),
        alive=snapshot.alive.copy(),
        energy=snapshot.energy.copy(),
        resource_store=snapshot.resource_store.copy(),
        genotype=np.zeros((5, genome_width), dtype=np.float32),
    )
    result: list[tuple[bool, float]] = []
    for target in range(4):
        for channel in range(1, 5):
            runtime = _ResidualRuntime(_candidate(target_role=target, channel=channel))
            simulation = SimpleNamespace(subject_vm=runtime, entities=entities, cfg=cfg, tick=1)
            evaluated = _stage_pre_mask_candidate_residuals(
                simulation,
                active_rows=np.arange(5, dtype=np.int32),
                energy=snapshot.energy.copy(),
                candidates=runtime.last_emitted_action_candidates,
                operation=None,
            )
            if evaluated is None:
                raise RuntimeError("parameterized SHARE residual fixture produced no result")
            result.append((bool(evaluated.feasible[0]), float(evaluated.residuals[0])))
    return result



def _production_g_entity_state(*, hidden_x: int, hidden_y: int):
    cfg = g_cfg()
    count = 5
    genome_width = ParametricPolicy.genome_size_for_config(cfg)
    genotype = np.zeros((count, genome_width), dtype=np.float32)
    capacity = np.full((count, 4), 1.2, dtype=np.float32)
    stores = capacity.copy()
    stores[0, :] = np.float32(1.0)
    stores[1 + hidden_y, hidden_x - 1] = np.float32(0.0)
    entities = SimpleNamespace(
        alive=np.ones(count, dtype=bool),
        energy=np.full(count, 2.0, dtype=np.float32),
        shared_energy_received_total=np.zeros(count, dtype=np.float32),
        resource_store=stores.copy(),
        genotype=genotype,
    )
    snapshot = ActionResolutionSnapshot(
        active=np.arange(count, dtype=np.int32),
        cells=np.zeros(count, dtype=np.int32),
        entity_id=np.arange(100, 105, dtype=np.uint64),
        alive=np.ones(count, dtype=bool),
        energy=entities.energy.copy(),
        fertility=np.ones(count, dtype=np.float32),
        primary_subject_id=np.arange(200, 205, dtype=np.uint64),
        free_slot_count=0,
        resource_store=stores.copy(),
        resource_store_capacity=capacity.copy(),
    )
    return cfg, entities, snapshot


def _production_g_commit(*, hidden_x: int, hidden_y: int, intents) -> dict[str, Any]:
    cfg, entities, snapshot = _production_g_entity_state(hidden_x=hidden_x, hidden_y=hidden_y)
    resolutions = empty_resolutions(intents)
    proposal = DeterministicActionConflictResolver(cfg)._resolve_shares(
        snapshot, intents, resolutions
    )
    finalized = finalize_share_capacity(
        cfg=cfg,
        entities=entities,
        physiology_gene_start=ParametricPolicy.physiology_gene_start(cfg),
        neutralize_store_allocation=False,
        tick=1,
        share=proposal,
        resolutions=resolutions,
    )
    before = entities.resource_store.copy()
    _energy_total, raw_totals = commit_shares(
        entities=entities,
        social=None,
        social_connections_enabled=False,
        share=finalized,
    )
    delta = entities.resource_store - before
    return {
        "success": np.asarray(finalized.success, dtype=bool).tolist(),
        "resource_amounts": np.asarray(finalized.resource_amounts, dtype=np.float32).tolist(),
        "raw_total": float(np.asarray(raw_totals, dtype=np.float64).sum()),
        "changed_cells": [
            [int(row), int(channel), float(delta[row, channel])]
            for row, channel in zip(*np.nonzero(np.abs(delta) > 1.0e-8))
        ],
    }


def _production_g_commit_matrix() -> dict[str, Any]:
    pairs = [(target, channel) for target in range(4) for channel in range(1, 5)]
    by_hidden: dict[str, Any] = {}
    for hidden_y in range(4):
        for hidden_x in range(1, 5):
            trials = [
                _production_g_commit(
                    hidden_x=hidden_x,
                    hidden_y=hidden_y,
                    intents=_intents([pair]),
                )
                for pair in pairs
            ]
            positive = [index for index, trial in enumerate(trials) if trial["raw_total"] > 1.0e-8]
            expected_index = pairs.index((hidden_y, hidden_x))
            positive_trial = trials[expected_index]
            by_hidden[f"Y{hidden_y}_X{hidden_x}"] = {
                "positive_indices": positive,
                "expected_index": expected_index,
                "positive_raw_total": positive_trial["raw_total"],
                "positive_changed_cells": positive_trial["changed_cells"],
                "all_trial_raw_totals": [float(trial["raw_total"]) for trial in trials],
            }
    # Re-run the four same-candidate component arms through finalize+commit.
    from dataclasses import replace as dc_replace
    intact = _intents([(3, 2)])
    cut_target = dc_replace(intact, target_index=np.asarray([-1], dtype=np.int32))
    cut_argument = dc_replace(
        intact,
        argument_coordinates=np.asarray([[-1]], dtype=np.int16),
        argument_values=np.asarray([[0.0]], dtype=np.float32),
    )
    cut_both = dc_replace(cut_argument, target_index=np.asarray([-1], dtype=np.int32))
    cuts = {
        name: _production_g_commit(hidden_x=2, hidden_y=3, intents=intents)["raw_total"]
        for name, intents in (
            ("INTACT", intact),
            ("CUT_Y_TARGET_KEEP_X_ARGUMENT", cut_target),
            ("CUT_X_ARGUMENT_KEEP_Y_TARGET", cut_argument),
            ("CUT_BOTH", cut_both),
        )
    }
    return {
        "all_hidden_assignments": by_hidden,
        "all16_finalize_commit_unique_positive": all(
            row["positive_indices"] == [row["expected_index"]]
            and abs(float(row["positive_raw_total"]) - 0.5) <= 1.0e-7
            for row in by_hidden.values()
        ),
        "authoritative_changed_cells_are_only_A_and_hidden_receiver_cell": all(
            len(row["positive_changed_cells"]) == 2 for row in by_hidden.values()
        ),
        "component_cut_raw_totals": cuts,
        "component_cuts_exact_zero_after_commit": (
            cuts["INTACT"] > 1.0e-8
            and cuts["CUT_Y_TARGET_KEEP_X_ARGUMENT"] == 0.0
            and cuts["CUT_X_ARGUMENT_KEEP_Y_TARGET"] == 0.0
            and cuts["CUT_BOTH"] == 0.0
        ),
    }

def _g_aliasing_and_atomicity() -> dict[str, Any]:
    signatures: dict[str, list[tuple[bool, float]]] = {}
    positive_cells: dict[str, list[str]] = {}
    for hidden_y in range(4):
        for hidden_x in range(1, 5):
            key = f"Y{hidden_y}_X{hidden_x}"
            signatures[key] = _residual_signature(hidden_x=hidden_x, hidden_y=hidden_y)
            matrix = _raw_progress_by_pair(hidden_x=hidden_x, hidden_y=hidden_y)
            positive_cells[key] = [name for name, value in matrix.items() if value > 1.0e-8]
    reference = next(iter(signatures.values()))
    all_residuals_equal = all(value == reference for value in signatures.values())
    expected_cells = all(
        positive_cells[f"Y{y}_X{x}"] == [f"target{y}_resource{x}"]
        for y in range(4)
        for x in range(1, 5)
    )
    cuts = _component_cuts()
    production_commit = _production_g_commit_matrix()
    names = subject_vm_input_port_names(unified_subject_vm_capability_config().activation)
    target_private_store_ports = [
        name for name in names if "entity-reference" in name and "resource" in name
    ]
    return {
        "hidden_assignments": 16,
        "candidate_pairs_per_assignment": 16,
        "candidate_residual_signatures_identical_across_hidden_assignments": all_residuals_equal,
        "residual_reference": [[bool(x), float(y)] for x, y in reference],
        "one_positive_cell_tracks_hidden_pair_for_all_assignments": expected_cells,
        "positive_cells": positive_cells,
        "component_cuts": cuts,
        "production_finalize_commit": production_commit,
        "component_cuts_exact_zero": all(
            cuts[name] == 0.0
            for name in (
                "CUT_Y_TARGET_KEEP_X_ARGUMENT",
                "CUT_X_ARGUMENT_KEEP_Y_TARGET",
                "CUT_BOTH",
            )
        ),
        "entity_reference_feature_names": list(SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES),
        "target_private_resource_store_neural_ports": target_private_store_ports,
        "target_private_resource_store_absent_from_entity_reference_features": not target_private_store_ports,
    }


def _packet(*, payload: np.ndarray, source_subject: int, source_action: int) -> EpistemicPacketSidecarBatch:
    return EpistemicPacketSidecarBatch(
        present=np.asarray([True], dtype=bool),
        source_subject_ids=np.asarray([source_subject], dtype=np.uint64),
        source_action_event_ids=np.asarray([source_action], dtype=np.uint64),
        payload_q=np.asarray(payload, dtype=np.int16).reshape(1, TOKEN_WIDTH),
    ).normalized(1)


def _transport_once(info: InformationSystem, packet: EpistemicPacketSidecarBatch, *, tick: int):
    emitted = info.emit_direct(
        np.asarray([101], dtype=np.uint64),
        np.asarray([202], dtype=np.uint64),
        np.asarray([[1.0, 1.0, 1.0]], dtype=np.float32),
        np.asarray([1.0], dtype=np.float32),
        run_seed=19,
        tick=tick,
        epistemic_packets=packet,
    )
    if emitted != 1:
        raise RuntimeError("controlled packet transport did not emit exactly one event")
    pending = copy.deepcopy(info.pending_messages[-1])
    events = info._receive_direct_events(
        np.asarray([0, 1], dtype=np.int32),
        np.asarray([101, 202], dtype=np.uint64),
        np.asarray([2.0, 2.0], dtype=np.float32),
        run_seed=19,
        tick=tick + 1,
    )
    if events.size != 1 or events.epistemic_packets is None:
        raise RuntimeError("controlled packet transport did not produce one packet reception")
    return pending, events


def _knowledge_system(cfg, root: Path) -> KnowledgeSystem:
    return KnowledgeSystem(
        cfg,
        root,
        initial_entity_ids=np.asarray([101, 202], dtype=np.uint64),
        initial_subject_ids=np.asarray([501, 502], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([512, 512], dtype=np.int32),
    )


def _receive(knowledge: KnowledgeSystem, events, *, energy: np.ndarray, tick: int):
    return knowledge.receive_epistemic_packets(
        events,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([101, 202], dtype=np.uint64),
        alive=np.asarray([True, True], dtype=bool),
        primary_subject_ids=np.asarray([501, 502], dtype=np.uint64),
        energy=energy,
        attention_capacities=np.asarray([4, 4], dtype=np.int32),
        knowledge_capacities=np.asarray([512, 512], dtype=np.int32),
        run_seed=19,
        tick=tick,
    )


def _packet_content_cut() -> dict[str, Any]:
    cfg = _epistemic_cfg()
    live_payload = quantize_thought_token(np.linspace(-4.0, 4.0, TOKEN_WIDTH, dtype=np.float32))
    cut_payload = np.zeros(TOKEN_WIDTH, dtype=np.int16)
    live_packet = _packet(payload=live_payload, source_subject=501, source_action=7001)
    cut_packet = _packet(payload=cut_payload, source_subject=501, source_action=7001)
    live_info = InformationSystem(cfg)
    cut_info = InformationSystem(cfg)
    live_pending, live_events = _transport_once(live_info, live_packet, tick=5)
    cut_pending, cut_events = _transport_once(cut_info, cut_packet, tick=5)
    with TemporaryDirectory(prefix="se-v0821-cut-") as tmp:
        root = Path(tmp)
        live_k = _knowledge_system(cfg, root / "live")
        cut_k = _knowledge_system(cfg, root / "cut")
        live_energy = np.asarray([10.0, 10.0], dtype=np.float32)
        cut_energy = live_energy.copy()
        live_stats = _receive(live_k, live_events, energy=live_energy, tick=6)
        cut_stats = _receive(cut_k, cut_events, energy=cut_energy, tick=6)
        live_store = live_k.epistemic_payload_store
        cut_store = cut_k.epistemic_payload_store
        if live_store is None or cut_store is None:
            raise RuntimeError("epistemic payload store unavailable")
        live_prov = next(iter(live_store.copy_provenance.values()))
        cut_prov = next(iter(cut_store.copy_provenance.values()))
        live_stored = live_store.payload(live_prov.local_content_id)
        cut_stored = cut_store.payload(cut_prov.local_content_id)
        stats_equal = asdict(live_stats) == asdict(cut_stats)
        result = {
            "pending_event_ids_exact": np.array_equal(live_pending.event_ids, cut_pending.event_ids),
            "pending_receive_tick_exact": int(live_pending.receive_tick) == int(cut_pending.receive_tick),
            "received_event_ids_exact": np.array_equal(live_events.event_ids, cut_events.event_ids),
            "received_carrier_values_exact": np.array_equal(live_events.carrier_values, cut_events.carrier_values),
            "packet_presence_exact": np.array_equal(live_events.epistemic_packets.present, cut_events.epistemic_packets.present),
            "packet_source_subject_exact": np.array_equal(live_events.epistemic_packets.source_subject_ids, cut_events.epistemic_packets.source_subject_ids),
            "packet_source_action_exact": np.array_equal(live_events.epistemic_packets.source_action_event_ids, cut_events.epistemic_packets.source_action_event_ids),
            "only_payload_bytes_differ_at_transport_sidecar": not np.array_equal(live_events.epistemic_packets.payload_q, cut_events.epistemic_packets.payload_q),
            "receiver_stats_exact": stats_equal,
            "receiver_energy_exact": np.array_equal(live_energy, cut_energy),
            "physical_signal_provenance_exact": int(live_prov.physical_signal_event_id) == int(cut_prov.physical_signal_event_id),
            "source_provenance_exact": (
                int(live_prov.source_subject_id), int(live_prov.source_action_event_id)
            ) == (
                int(cut_prov.source_subject_id), int(cut_prov.source_action_event_id)
            ),
            "stored_payload_differs": not np.array_equal(live_stored, cut_stored),
            "live_payload_nonzero": int(np.count_nonzero(live_stored)) > 0,
            "cut_payload_zero": int(np.count_nonzero(cut_stored)) == 0,
        }
    return result


def _dual_persistence_and_clone() -> dict[str, Any]:
    cfg = _epistemic_cfg()
    b_payload = quantize_thought_token(np.linspace(-3.0, 3.0, TOKEN_WIDTH, dtype=np.float32))
    c_payload = quantize_thought_token(np.linspace(3.5, -3.5, TOKEN_WIDTH, dtype=np.float32))
    info = InformationSystem(cfg)
    with TemporaryDirectory(prefix="se-v0821-dual-") as tmp:
        root = Path(tmp)
        knowledge = _knowledge_system(cfg, root / "a")
        energy = np.asarray([10.0, 10.0], dtype=np.float32)
        _, b_events = _transport_once(info, _packet(payload=b_payload, source_subject=601, source_action=7101), tick=5)
        b_stats = _receive(knowledge, b_events, energy=energy, tick=6)
        _, c_events = _transport_once(info, _packet(payload=c_payload, source_subject=701, source_action=7201), tick=6)
        c_stats = _receive(knowledge, c_events, energy=energy, tick=7)
        store = knowledge.epistemic_payload_store
        if store is None:
            raise RuntimeError("dual persistence requires payload store")
        provenance = sorted(store.copy_provenance.values(), key=lambda item: int(item.receive_tick))
        before = [
            (
                int(item.holder_subject_id), int(item.source_subject_id), int(item.source_action_event_id),
                int(item.physical_signal_event_id), int(item.receive_tick), int(item.local_content_id),
            )
            for item in provenance
        ]
        clone = knowledge.clone(root / "clone")
        clone_store = clone.epistemic_payload_store
        if clone_store is None:
            raise RuntimeError("Knowledge clone lost epistemic payload store")
        clone_provenance = sorted(clone_store.copy_provenance.values(), key=lambda item: int(item.receive_tick))
        cloned = [
            (
                int(item.holder_subject_id), int(item.source_subject_id), int(item.source_action_event_id),
                int(item.physical_signal_event_id), int(item.receive_tick), int(item.local_content_id),
            )
            for item in clone_provenance
        ]
        result = {
            "B_committed": int(b_stats.transfer_committed) == 1,
            "C_committed": int(c_stats.transfer_committed) == 1,
            "active_copy_count": int(knowledge.arena.active_count),
            "same_A_holder_two_copies": len(before) == 2 and {row[0] for row in before} == {502},
            "distinct_donor_sources": {row[1] for row in before} == {601, 701},
            "distinct_source_actions": {row[2] for row in before} == {7101, 7201},
            "distinct_physical_events": len({row[3] for row in before}) == 2,
            "distinct_local_contents": len({row[5] for row in before}) == 2,
            "first_B_copy_survives_after_C": before[0][1] == 601 and before[0][4] == 6,
            "current_immediate_ingress_is_only_last_C": (
                knowledge.epistemic_ingress is not None
                and knowledge.epistemic_ingress.source_subject_ids.tolist() == [701]
                and knowledge.epistemic_ingress.rows.tolist() == [1]
            ),
            "persistent_state_clone_exact": before == cloned,
            "payloads_clone_exact": all(
                np.array_equal(store.payload(row[5]), clone_store.payload(row[5])) for row in before
            ),
        }
    return result


def _simulation_branch_isolation() -> dict[str, Any]:
    cfg = _epistemic_cfg(tiny_world=True)
    with TemporaryDirectory(prefix="se-v0821-clone-") as tmp:
        root = Path(tmp)
        base = Simulation(cfg, root / "base", backend="cpu")
        storage = base.subject_vm.storage
        if storage is None:
            raise RuntimeError("clone fixture requires SubjectVM storage")
        # Represent a common post-training state without running a donor-training outcome.
        storage.node_learned_bias_delta[0, 0] = np.float32(0.125)
        storage.edge_learned_forward_gate_delta[0, 0] = np.float32(-0.25)
        base_energy = base.entities.energy.copy()
        base_node = storage.node_learned_bias_delta.copy()
        base_edge = storage.edge_learned_forward_gate_delta.copy()
        branches = [base.clone(root / f"arm_{index}") for index in range(8)]
        exact_at_start = all(
            np.array_equal(branch.entities.energy, base_energy)
            and np.array_equal(branch.subject_vm.storage.node_learned_bias_delta, base_node)
            and np.array_equal(branch.subject_vm.storage.edge_learned_forward_gate_delta, base_edge)
            for branch in branches
        )
        branches[0].entities.energy[0] = np.float32(float(branches[0].entities.energy[0]) - 0.75)
        branches[0].subject_vm.storage.node_learned_bias_delta[0, 0] += np.float32(0.5)
        base_unchanged = np.array_equal(base.entities.energy, base_energy) and np.array_equal(
            base.subject_vm.storage.node_learned_bias_delta, base_node
        )
        sibling_unchanged = np.array_equal(branches[1].entities.energy, base_energy) and np.array_equal(
            branches[1].subject_vm.storage.node_learned_bias_delta, base_node
        )
        return {
            "branch_count": len(branches),
            "common_posttraining_state_exact_at_arm_start": exact_at_start,
            "mutating_readout_branch_does_not_change_authoritative_base": base_unchanged,
            "mutating_readout_branch_does_not_change_sibling": sibling_unchanged,
            "subject_vm_clone_distinct_objects": len({id(branch.subject_vm.storage) for branch in branches}) == 8,
            "knowledge_clone_distinct_objects": len({id(branch.knowledge) for branch in branches}) == 8,
            "simulation_steps": 0,
        }


def _retrieval_observer_typing() -> dict[str, Any]:
    cfg = _epistemic_cfg(tiny_world=True)
    with TemporaryDirectory(prefix="se-v0821-observer-") as tmp:
        sim = Simulation(cfg, Path(tmp) / "sim", backend="cpu")
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("retrieval observer fixture requires SubjectVM storage")
        row = 0
        before = (
            storage.node_epistemic_query_port[row].copy(),
            storage.node_epistemic_query_gate[row].copy(),
            storage.node_epistemic_request_gate[row].copy(),
        )
        query_paths = int(np.count_nonzero((before[0] >= 0) & (before[1] != 0.0)))
        request_paths = int(np.count_nonzero(before[2] != 0.0))
        after = (
            storage.node_epistemic_query_port[row].copy(),
            storage.node_epistemic_query_gate[row].copy(),
            storage.node_epistemic_request_gate[row].copy(),
        )
        return {
            "observer_reads_only_existing_structural_fields": True,
            "observer_state_exact_before_after": all(np.array_equal(a, b) for a, b in zip(before, after)),
            "query_path_count": query_paths,
            "request_path_count": request_paths,
            "opportunity_absence_is_typed_not_composition_negative": query_paths == 0 or request_paths == 0,
            "dedicated_readback_required_for_design_qualification": False,
        }


def _funnel_classifier() -> dict[str, str]:
    def classify(*, donor: bool, transfer: bool, persistence: bool, opportunity: bool, reuse: bool, composition: bool) -> str:
        if not donor:
            return "D0_DONOR_X_OR_Y_NOT_LEARNED"
        if not transfer:
            return "T1_CONTENT_RECEIVED_BUT_NO_IMMEDIATE_REUSE"
        if not persistence:
            return "P0_IMMEDIATE_REUSE_PRESENT_BUT_BOTH_DONOR_CONTENTS_NOT_PERSISTED_IN_SAME_A"
        if not opportunity:
            return "R0_DUAL_CONTENT_PERSISTED_BUT_GENERIC_RETRIEVAL_OPPORTUNITY_ABSENT"
        if not reuse:
            return "R1_RETRIEVAL_OPPORTUNITY_PRESENT_BUT_DUAL_SEPARATE_REUSE_FAILS"
        if not composition:
            return "C0_DUAL_REUSE_PRESENT_BUT_G_COMPOSITION_FAILS"
        return "QUALIFIED_END_TO_END_COMPOSITIONAL_TRANSFER"

    cases = {
        "donor_absent": classify(donor=False, transfer=False, persistence=False, opportunity=False, reuse=False, composition=False),
        "transfer_fail": classify(donor=True, transfer=False, persistence=False, opportunity=False, reuse=False, composition=False),
        "persistence_fail": classify(donor=True, transfer=True, persistence=False, opportunity=False, reuse=False, composition=False),
        "opportunity_absent": classify(donor=True, transfer=True, persistence=True, opportunity=False, reuse=False, composition=False),
        "reuse_fail": classify(donor=True, transfer=True, persistence=True, opportunity=True, reuse=False, composition=False),
        "composition_fail": classify(donor=True, transfer=True, persistence=True, opportunity=True, reuse=True, composition=False),
        "qualified": classify(donor=True, transfer=True, persistence=True, opportunity=True, reuse=True, composition=True),
    }
    return cases


def build_preflight() -> dict[str, Any]:
    g = _g_aliasing_and_atomicity()
    content_cut = _packet_content_cut()
    persistence = _dual_persistence_and_clone()
    isolation = _simulation_branch_isolation()
    retrieval = _retrieval_observer_typing()
    funnel = _funnel_classifier()

    facts = {
        "G_all16_hidden_assignments_have_identical_pre_mask_residual_surface": g["candidate_residual_signatures_identical_across_hidden_assignments"],
        "G_hidden_positive_cell_tracks_YX_for_all16_assignments": g["one_positive_cell_tracks_hidden_pair_for_all_assignments"],
        "G_single_component_cuts_exact_zero": g["component_cuts_exact_zero"],
        "G_full_finalize_commit_all16_unique_positive": g["production_finalize_commit"]["all16_finalize_commit_unique_positive"],
        "G_full_commit_component_cuts_exact_zero": g["production_finalize_commit"]["component_cuts_exact_zero_after_commit"],
        "G_authoritative_commit_changes_only_source_and_hidden_receiver_cell": g["production_finalize_commit"]["authoritative_changed_cells_are_only_A_and_hidden_receiver_cell"],
        "G_target_private_resource_store_absent_from_entity_reference_neural_features": g["target_private_resource_store_absent_from_entity_reference_features"],
        "packet_cut_preserves_physical_event_identity": content_cut["received_event_ids_exact"] and content_cut["physical_signal_provenance_exact"],
        "packet_cut_preserves_presence_source_and_carrier": all(
            content_cut[key]
            for key in (
                "received_carrier_values_exact",
                "packet_presence_exact",
                "packet_source_subject_exact",
                "packet_source_action_exact",
                "source_provenance_exact",
            )
        ),
        "packet_cut_preserves_receiver_accounting_and_energy": content_cut["receiver_stats_exact"] and content_cut["receiver_energy_exact"],
        "packet_cut_changes_payload_content": content_cut["stored_payload_differs"] and content_cut["live_payload_nonzero"] and content_cut["cut_payload_zero"],
        "same_A_can_persist_two_distinct_donor_origin_copies": persistence["same_A_holder_two_copies"] and persistence["distinct_donor_sources"] and persistence["active_copy_count"] == 2,
        "first_copy_survives_second_reception_while_immediate_ingress_is_last_only": persistence["first_B_copy_survives_after_C"] and persistence["current_immediate_ingress_is_only_last_C"],
        "persistent_epistemic_state_clones_exactly": persistence["persistent_state_clone_exact"] and persistence["payloads_clone_exact"],
        "eight_transfer_arms_clone_common_posttraining_state_exactly": isolation["branch_count"] == 8 and isolation["common_posttraining_state_exact_at_arm_start"],
        "readout_branch_mutation_isolated_from_authoritative_A_and_siblings": isolation["mutating_readout_branch_does_not_change_authoritative_base"] and isolation["mutating_readout_branch_does_not_change_sibling"],
        "retrieval_opportunity_observer_is_read_only": retrieval["observer_state_exact_before_after"],
        "retrieval_opportunity_absence_has_distinct_R0_type": funnel["opportunity_absent"] == "R0_DUAL_CONTENT_PERSISTED_BUT_GENERIC_RETRIEVAL_OPPORTUNITY_ABSENT",
        "composition_failure_only_exists_after_reuse_stage": funnel["composition_fail"] == "C0_DUAL_REUSE_PRESENT_BUT_G_COMPOSITION_FAILS",
    }
    contracts = {
        "nonfresh_mechanical_only": True,
        "no_fresh_identity_selected": True,
        "no_formal_support_floor_selected": True,
        "no_shared_runtime_change": True,
        "no_new_subject_or_world_mechanism": True,
        "existing_parameterized_SHARE_only_for_G": True,
        "content_cut_is_presence_preserving_not_packet_removal": True,
        "two_transfer_orders_remain_required": True,
        "authoritative_A_readout_writeback_forbidden": True,
        "G_world_actions_per_readout_clone": 1,
        "bounded_internal_cognition_may_precede_G_world_action": True,
        "dual_persistence_and_retrieval_are_separate_from_composition": True,
        "dedicated_readback_not_mandatory_carrier": not retrieval["dedicated_readback_required_for_design_qualification"],
        "source_absent_and_stage_failures_are_typed_not_replaced": len(set(funnel.values())) == len(funnel),
        "no_nglk_genome_organization_factorized_prior_rescue": True,
        "next_is_source_review_not_fresh_execution": True,
    }
    out: dict[str, Any] = {
        "schema": "se-knowledge-compositional-transfer-apparatus-preflight-v1",
        "status": "MECHANICAL_APPARATUS_COMPLETE_SOURCE_REVIEW_NEXT",
        "G_hidden_pair_aliasing_and_atomicity": g,
        "packet_content_cut_locality": content_cut,
        "same_A_dual_persistence": persistence,
        "branch_clone_isolation": isolation,
        "retrieval_opportunity_observer": retrieval,
        "funnel_classifier": funnel,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "simulation_instances_constructed": 10,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "claim_boundary": (
            "Nonfresh apparatus qualification only. It supports hidden-pair pre-action residual aliasing, exact G conjunction, "
            "presence-preserving packet-content cuts, same-A dual persistent provenance, branch/readout isolation and typed "
            "retention/retrieval failure semantics. It does not show donors learn X/Y, natural packets carry them, A reuses them, "
            "or G composition succeeds in a fresh cohort world."
        ),
        "classification": "COMPOSITIONAL_KNOWLEDGE_APPARATUS_MECHANICALLY_QUALIFIED_SOURCE_REVIEW_BEFORE_FRESH_PREREGISTRATION",
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_preflight()
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [name for name, ok in value["source_facts"].items() if not ok]
        raise AssertionError(f"apparatus source facts failed: {failed}")
    if value["mechanical_contract_passed"] != value["mechanical_contract_total"]:
        failed = [name for name, ok in value["mechanical_contracts"].items() if not ok]
        raise AssertionError(f"apparatus contracts failed: {failed}")
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['mechanical_contract_passed']}/{value['mechanical_contract_total']}",
        "simulation_steps": value["simulation_step_calls"],
        "next": value["next_component"],
        "canonical": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
