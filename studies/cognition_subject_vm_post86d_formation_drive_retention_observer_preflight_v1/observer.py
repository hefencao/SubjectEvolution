from __future__ import annotations

from types import MethodType
from typing import Any

import numpy as np

from se.policy import Action

_EPS = 1.0e-8


def _row_by_entity_id(simulation: Any) -> dict[int, int]:
    rows = np.flatnonzero(np.asarray(simulation.entities.alive, dtype=bool)).astype(np.int32)
    return {
        int(simulation.entities.entity_id[row]): int(row)
        for row in rows.tolist()
    }


def _formation_snapshot(simulation: Any, row: int) -> dict[str, Any]:
    storage = simulation.subject_vm.storage
    if storage is None:
        return {
            "expressed_nodes": 0,
            "active_input_nodes": 0,
            "active_trace_nodes": 0,
            "active_edges": 0,
            "direct_input_trace_nodes": 0,
            "reachable_input_trace_nodes": 0,
            "candidate_node_ids": [],
            "candidate_affordance_keys": [],
        }

    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    input_ports = np.asarray(storage.node_input_port[row], dtype=np.int32)
    input_gates = np.asarray(storage.node_input_gate[row], dtype=np.float32)
    trace_ports = np.asarray(storage.node_trace_port[row], dtype=np.int32)
    trace_gates = np.asarray(storage.node_trace_gate[row], dtype=np.float32)
    input_active = expressed & (input_ports >= 0) & (np.abs(input_gates) > _EPS)
    trace_active = expressed & (trace_ports >= 0) & (np.abs(trace_gates) > _EPS)

    edge_expressed = np.asarray(storage.edge_expressed[row], dtype=bool)
    edge_source = np.asarray(storage.edge_source[row], dtype=np.int32)
    edge_target = np.asarray(storage.edge_target[row], dtype=np.int32)
    edge_gate = np.asarray(storage.edge_forward_gate[row], dtype=np.float32)
    valid_edge = edge_expressed & (np.abs(edge_gate) > _EPS)
    valid_edge &= (edge_source >= 0) & (edge_source < expressed.size)
    valid_edge &= (edge_target >= 0) & (edge_target < expressed.size)
    if np.any(valid_edge):
        valid_indices = np.flatnonzero(valid_edge)
        valid_edge[valid_indices] &= (
            expressed[edge_source[valid_indices]] & expressed[edge_target[valid_indices]]
        )

    adjacency: dict[int, set[int]] = {
        int(node): set() for node in np.flatnonzero(expressed).tolist()
    }
    for edge in np.flatnonzero(valid_edge).tolist():
        adjacency[int(edge_source[edge])].add(int(edge_target[edge]))

    source_reach: dict[int, set[int]] = {}
    for source in np.flatnonzero(input_active).tolist():
        seen = {int(source)}
        stack = [int(source)]
        while stack:
            current = stack.pop()
            for target in adjacency.get(current, ()):
                if target not in seen:
                    seen.add(target)
                    stack.append(target)
        source_reach[int(source)] = seen

    candidate_nodes: list[int] = []
    affordance_keys: list[dict[str, Any]] = []
    for target in np.flatnonzero(trace_active).tolist():
        sources = sorted(
            source for source, reached in source_reach.items() if int(target) in reached
        )
        if not sources:
            continue
        candidate_nodes.append(int(target))
        affordance_keys.append(
            {
                "trace_node_index": int(target),
                "trace_node_id": int(storage.node_id[row, target]),
                "trace_port": int(trace_ports[target]),
                "input_sources": [
                    [int(source), int(input_ports[source])] for source in sources
                ],
            }
        )

    return {
        "expressed_nodes": int(np.count_nonzero(expressed)),
        "active_input_nodes": int(np.count_nonzero(input_active)),
        "active_trace_nodes": int(np.count_nonzero(trace_active)),
        "active_edges": int(np.count_nonzero(valid_edge)),
        "direct_input_trace_nodes": int(np.count_nonzero(input_active & trace_active)),
        "reachable_input_trace_nodes": len(candidate_nodes),
        "candidate_node_ids": [
            int(storage.node_id[row, node]) for node in candidate_nodes
        ],
        "candidate_affordance_keys": affordance_keys,
    }


def _affordance_key_set(snapshot: dict[str, Any]) -> set[tuple[Any, ...]]:
    keys: set[tuple[Any, ...]] = set()
    for item in snapshot["candidate_affordance_keys"]:
        keys.add(
            (
                int(item["trace_node_index"]),
                int(item["trace_port"]),
                tuple((int(source), int(port)) for source, port in item["input_sources"]),
            )
        )
    return keys


class FormationDriveRetentionObserver:
    """Study-local read-only join from accepted births to later graph execution."""

    def __init__(self, simulation: Any) -> None:
        self.simulation = simulation
        self.births: dict[int, dict[str, Any]] = {}
        self._saved_rows = None
        self._saved_stage = None
        self.stage_calls = 0
        self.contribution_records = 0
        self.join_misses = 0
        self.transmission_events = 0
        self.transmission_preserved = 0

    def __enter__(self) -> "FormationDriveRetentionObserver":
        sim = self.simulation
        self._saved_rows = sim._subject_vm_activation_contribution_rows
        self._saved_stage = sim._stage_subject_vm_activation_contribution_trace
        observer = self

        def rows(_sim: Any, active: np.ndarray) -> np.ndarray:
            values = np.asarray(active, dtype=np.int32)
            if values.size == 0 or not observer.births:
                return np.zeros(0, dtype=np.int32)
            entity_ids = np.asarray(_sim.entities.entity_id[values], dtype=np.uint64)
            selected = np.fromiter(
                (int(entity_id) in observer.births for entity_id in entity_ids.tolist()),
                dtype=bool,
                count=values.size,
            )
            return values[selected].copy()

        def stage(_sim: Any, batch: Any) -> None:
            observer._consume_contribution_batch(batch)
            assert observer._saved_stage is not None
            observer._saved_stage(batch)

        sim._subject_vm_activation_contribution_rows = MethodType(rows, sim)
        sim._stage_subject_vm_activation_contribution_trace = MethodType(stage, sim)
        return self

    def __exit__(self, *_args: Any) -> None:
        if self._saved_rows is not None:
            self.simulation._subject_vm_activation_contribution_rows = self._saved_rows
        if self._saved_stage is not None:
            self.simulation._stage_subject_vm_activation_contribution_trace = self._saved_stage

    def _consume_contribution_batch(self, batch: Any) -> None:
        self.stage_calls += 1
        if batch is None:
            return
        storage = self.simulation.subject_vm.storage
        if storage is None:
            return
        for record in batch.records:
            self.contribution_records += 1
            row = int(record["world_row"])
            entity_id = int(self.simulation.entities.entity_id[row])
            tracked = self.births.get(entity_id)
            if tracked is None:
                self.join_misses += 1
                continue
            tick = int(batch.tick)
            tracked["activation_ticks"].add(tick)
            candidate_ids = set(int(value) for value in tracked["formation"]["candidate_node_ids"])
            for node in record["node_activations"]:
                node_id = int(node["node_id"])
                if node_id not in candidate_ids:
                    continue
                tracked["candidate_node_activation_count"] += 1
                input_edge_drive = (
                    abs(float(node["input_contribution"])) > _EPS
                    or abs(float(node["incoming_edge_contribution"])) > _EPS
                )
                accumulator_nonzero = abs(float(node["accumulator"])) > _EPS
                node_nonzero = abs(float(node["node_value"])) > _EPS
                node_index = int(node["node_index"])
                trace_gate = float(storage.node_trace_gate[row, node_index])
                trace_nonzero = abs(float(node["node_value"]) * trace_gate) > _EPS
                if input_edge_drive:
                    tracked["input_edge_drive_count"] += 1
                    tracked["first_input_edge_drive_tick"] = (
                        tick
                        if tracked["first_input_edge_drive_tick"] is None
                        else tracked["first_input_edge_drive_tick"]
                    )
                if accumulator_nonzero:
                    tracked["nonzero_accumulator_count"] += 1
                if node_nonzero:
                    tracked["nonzero_node_count"] += 1
                if trace_nonzero:
                    tracked["nonzero_trace_count"] += 1
                    tracked["first_nonzero_trace_tick"] = (
                        tick
                        if tracked["first_nonzero_trace_tick"] is None
                        else tracked["first_nonzero_trace_tick"]
                    )

    def register_post_step(self) -> None:
        sim = self.simulation
        tick = int(sim.tick - 1)

        intents = sim.last_intents
        if intents is not None:
            carrier_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
            actions = np.asarray(intents.action, dtype=np.int16)
            reproduce = actions == int(Action.REPRODUCE)
            for entity_id in carrier_ids[reproduce].tolist():
                tracked = self.births.get(int(entity_id))
                if tracked is not None:
                    tracked["reproduce_attempts"] += 1
                    tracked["first_reproduce_attempt_tick"] = (
                        tick
                        if tracked["first_reproduce_attempt_tick"] is None
                        else tracked["first_reproduce_attempt_tick"]
                    )

        plan = sim.last_birth_allocation
        parent_ids = np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64)
        child_ids = np.asarray(plan.offspring_entity_ids, dtype=np.uint64)
        if parent_ids.size != child_ids.size:
            raise RuntimeError("accepted birth parent/child identity arrays drifted")
        row_by_id = _row_by_entity_id(sim)

        for parent_id, child_id in zip(parent_ids.tolist(), child_ids.tolist(), strict=True):
            parent = self.births.get(int(parent_id))
            if parent is not None:
                parent["accepted_parent_births"] += 1
                parent["first_accepted_parent_tick"] = (
                    tick
                    if parent["first_accepted_parent_tick"] is None
                    else parent["first_accepted_parent_tick"]
                )
            child_row = row_by_id.get(int(child_id))
            if child_row is None:
                raise RuntimeError("committed newborn missing at post-step observer seam")
            formation = _formation_snapshot(sim, child_row)
            self.births[int(child_id)] = {
                "entity_id": int(child_id),
                "subject_id": int(sim.entities.primary_subject_id[child_row]),
                "parent_entity_id": int(parent_id),
                "birth_tick": tick,
                "formation": formation,
                "activation_ticks": set(),
                "candidate_node_activation_count": 0,
                "input_edge_drive_count": 0,
                "nonzero_accumulator_count": 0,
                "nonzero_node_count": 0,
                "nonzero_trace_count": 0,
                "first_input_edge_drive_tick": None,
                "first_nonzero_trace_tick": None,
                "reproduce_attempts": 0,
                "first_reproduce_attempt_tick": None,
                "accepted_parent_births": 0,
                "first_accepted_parent_tick": None,
                "death_tick": None,
                "final_alive": False,
            }
            if parent is not None and parent["formation"]["reachable_input_trace_nodes"] > 0:
                self.transmission_events += 1
                parent_keys = _affordance_key_set(parent["formation"])
                child_keys = _affordance_key_set(formation)
                if parent_keys & child_keys:
                    self.transmission_preserved += 1

        deaths = sim.last_death_events
        for entity_id in np.asarray(deaths.entity_ids, dtype=np.uint64).tolist():
            tracked = self.births.get(int(entity_id))
            if tracked is not None and tracked["death_tick"] is None:
                tracked["death_tick"] = tick

    def payload(self) -> dict[str, Any]:
        alive_ids = {
            int(value)
            for value in self.simulation.entities.entity_id[
                np.flatnonzero(self.simulation.entities.alive)
            ].tolist()
        }
        records: list[dict[str, Any]] = []
        for entity_id in sorted(self.births):
            record = self.births[entity_id]
            record["final_alive"] = entity_id in alive_ids
            serialized = dict(record)
            serialized["activation_ticks"] = sorted(int(v) for v in record["activation_ticks"])
            records.append(serialized)

        total = len(records)
        formation = sum(r["formation"]["reachable_input_trace_nodes"] > 0 for r in records)
        activated = sum(r["candidate_node_activation_count"] > 0 for r in records)
        driven = sum(r["input_edge_drive_count"] > 0 for r in records)
        trace = sum(r["nonzero_trace_count"] > 0 for r in records)
        attempts = sum(r["reproduce_attempts"] > 0 for r in records)
        accepted = sum(r["accepted_parent_births"] > 0 for r in records)
        return {
            "denominator": "ALL_ACCEPTED_ORDINARY_BIRTHS_NO_POSITIVE_PREFILTER",
            "birth_count": total,
            "formation_birth_count": formation,
            "candidate_activated_birth_count": activated,
            "input_edge_driven_birth_count": driven,
            "nonzero_trace_birth_count": trace,
            "reproduce_attempt_birth_count": attempts,
            "accepted_parent_birth_count": accepted,
            "transmission_events_from_formed_parents": self.transmission_events,
            "transmission_events_preserving_affordance": self.transmission_preserved,
            "stage_calls": self.stage_calls,
            "contribution_records": self.contribution_records,
            "join_misses": self.join_misses,
            "birth_records": records,
        }
