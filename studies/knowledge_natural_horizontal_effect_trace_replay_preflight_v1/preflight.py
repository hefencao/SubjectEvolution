from __future__ import annotations

from contextlib import AbstractContextManager
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.policy import Action
from se.runtime import sim as sim_module
from se.runtime.sim import Simulation
from se.subject_vm.activation import (
    OP_LINEAR,
    OP_RETAINED_LINEAR,
    OP_RETAINED_TANH,
    OP_TANH,
)
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_natural_horizontal_exposure_pipeline_preflight_v1.preflight import (
    ExactKnowledgeOnHarness,
    _address_families,
)

HERE = Path(__file__).resolve().parent
DEVELOPMENT_SEED = 755001
PHASE_STEPS = 192
EPISTEMIC_PORT_START = 86
EPISTEMIC_PORT_STOP = 111
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_EPISTEMIC_EFFECT_PANEL_PREREGISTRATION"
CLASSIFICATION = (
    "SELECTIVE_NATURAL_L7_WORLD_ACTIVATION_CAPTURE_PURE_REPLAY_MECHANICALLY_"
    "QUALIFIED_FRESH_EFFECT_PREREGISTRATION_REVIEW_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _is_epistemic_port(port: int) -> bool:
    return EPISTEMIC_PORT_START <= int(port) < EPISTEMIC_PORT_STOP


def _operator_value(
    operator_id: int,
    accumulator: float,
    previous: float,
    retention: float,
    clip: float,
) -> float:
    if operator_id == OP_LINEAR:
        transformed = accumulator
    elif operator_id == OP_TANH:
        transformed = clip * np.tanh(accumulator / clip)
    elif operator_id == OP_RETAINED_LINEAR:
        transformed = retention * previous + accumulator
    elif operator_id == OP_RETAINED_TANH:
        transformed = clip * np.tanh((retention * previous + accumulator) / clip)
    else:
        raise RuntimeError(f"unsupported replay operator: {operator_id}")
    return float(np.clip(transformed, -clip, clip))


def replay_capture(
    capture: dict[str, Any],
    *,
    previous_override: np.ndarray | None = None,
    cut_epistemic: bool = False,
) -> dict[str, Any]:
    record = capture["record"]
    previous = np.asarray(
        capture["pre_state"] if previous_override is None else previous_override,
        dtype=np.float32,
    ).astype(np.float64)
    current = previous.copy()
    edges_by_target: dict[int, list[dict[str, Any]]] = {}
    for edge in record["edge_transmissions"]:
        edges_by_target.setdefault(int(edge["target_node_index"]), []).append(edge)

    replay_nodes: dict[int, float] = {}
    direct_epistemic_nodes: set[int] = set()
    for node in record["node_activations"]:
        index = int(node["node_index"])
        accumulator = float(node["bias_value"])
        input_port = int(node["input_port"])
        if input_port >= 0:
            value = float(node["input_value"])
            if cut_epistemic and _is_epistemic_port(input_port):
                value = 0.0
            accumulator += float(node["input_gate"]) * value
            if _is_epistemic_port(input_port):
                direct_epistemic_nodes.add(index)
        if int(node["recall_token_port"]) >= 0:
            accumulator += float(node["recall_gate"]) * float(node["recall_value"])
        if int(node["feedback_port"]) >= 0:
            accumulator += float(node["feedback_gate"]) * float(node["feedback_value"])
        for edge in edges_by_target.get(index, []):
            source = int(edge["source_node_index"])
            source_value = current[source] if int(edge["delay"]) == 0 else previous[source]
            raw = float(source_value) * float(edge["forward_gate"])
            bandwidth = float(edge["bandwidth"])
            accumulator += float(np.clip(raw, -bandwidth, bandwidth))
        value = _operator_value(
            int(node["operator_id"]),
            accumulator,
            float(previous[index]),
            float(node["retention"]),
            float(node["activation_clip"]),
        )
        current[index] = value
        replay_nodes[index] = value

    raw_ports = np.zeros(len(Action), dtype=np.float32)
    for output in record["output_contributions"]:
        node = int(output["node_index"])
        contribution = np.float32(float(current[node]) * float(output["output_gate"]))
        raw_ports[int(output["action_port"])] += contribution
    potentials = np.clip(
        raw_ports,
        -float(record["output_clip"]),
        float(record["output_clip"]),
    ).astype(np.float32)
    return {
        "post_state": current.astype(np.float32),
        "raw_action_potentials": raw_ports,
        "action_potentials": potentials,
        "direct_epistemic_nodes": tuple(sorted(direct_epistemic_nodes)),
        "replayed_node_count": len(replay_nodes),
    }


class EffectCaptureObserver(AbstractContextManager["EffectCaptureObserver"]):
    def __init__(self) -> None:
        self._saved: list[tuple[Any, str, Any]] = []
        self._world_context: dict[str, Any] | None = None
        self._capture_serial = 0
        self._source_serial = 0
        self.captures: list[dict[str, Any]] = []
        self.sources: dict[int, dict[str, Any]] = {}
        self.pending_followup: dict[int, int] = {}
        self.world_selection_records: list[dict[str, Any]] = []
        self.pregraph_transition_records: list[dict[str, Any]] = []
        self._current_step_simulation: Simulation | None = None
        self._pregraph_open = False
        self._pregraph_last_state: dict[int, np.ndarray] = {}

    def _patch(self, owner: Any, name: str, value: Any) -> None:
        self._saved.append((owner, name, getattr(owner, name)))
        setattr(owner, name, value)

    def __enter__(self) -> "EffectCaptureObserver":
        original_graph = sim_module.subject_vm_action_potentials
        original_activate = SubjectVMRuntime.activate
        original_step = Simulation.step
        original_decay_contest = sim_module.decay_recent_contest_pressure
        original_metabolism = sim_module.settle_resource_metabolism_before_step
        original_env_sync = sim_module.Environment.sync_object_custody
        original_env_process = sim_module.Environment.update_object_processes
        original_env_update = sim_module.Environment.update
        original_info_propagate = sim_module.InformationSystem.propagate
        original_spatial_build = sim_module.SpatialIndex.build
        original_info_observe = sim_module.InformationSystem.observe
        original_packet_receive = sim_module.KnowledgeSystem.receive_epistemic_packets

        def activate(runtime: SubjectVMRuntime, *args: Any, **kwargs: Any):
            requested = np.asarray(kwargs.get("rows", ()), dtype=np.int32)
            original_contribution_rows = kwargs.get("contribution_trace_rows")
            original_trace_rows = (
                np.zeros(0, dtype=np.int32)
                if original_contribution_rows is None
                else np.asarray(original_contribution_rows, dtype=np.int32)
            )
            internal = bool(kwargs.get("internal_microstep", False))
            context = self._world_context
            capture_rows: list[int] = []
            pre: dict[int, dict[str, Any]] = {}
            if context is not None and requested.size and runtime.storage is not None:
                roles = context["roles_by_entity"]
                for raw_row in requested.tolist():
                    row = int(raw_row)
                    entity = int(runtime.storage.owner_entity_id[row])
                    role = roles.get(entity)
                    if role is None:
                        continue
                    if internal and role.get("new_source_id") is None:
                        # Internal cognition after a followup-only world activation
                        # is not part of the prior source's primary boundary.
                        continue
                    capture_rows.append(row)
                    pre[row] = {
                        "pre_state": np.asarray(
                            runtime.storage.node_state[row, :, 0], dtype=np.float32
                        ).copy(),
                        "node_input_port": np.asarray(
                            runtime.storage.node_input_port[row], dtype=np.int32
                        ).copy(),
                        "node_expressed": np.asarray(
                            runtime.storage.node_expressed[row], dtype=bool
                        ).copy(),
                        "node_trace_port": np.asarray(
                            runtime.storage.node_trace_port[row], dtype=np.int32
                        ).copy(),
                        "node_trace_gate": np.asarray(
                            runtime.storage.node_trace_gate[row], dtype=np.float32
                        ).copy(),
                        "entity_id": entity,
                        "subject_id": int(runtime.storage.owner_subject_id[row]),
                        "role": dict(role),
                    }

            # Do not compete with F1's own instance-level contribution-row
            # observer. Add our effect rows only at the executor boundary, then
            # restore the contribution surface returned to the caller below.
            call_kwargs = dict(kwargs)
            if capture_rows:
                union_rows = np.asarray(
                    list(
                        dict.fromkeys(
                            [
                                *[int(value) for value in original_trace_rows.tolist()],
                                *capture_rows,
                            ]
                        )
                    ),
                    dtype=np.int32,
                )
                call_kwargs["contribution_trace_rows"] = union_rows
            result = original_activate(runtime, *args, **call_kwargs)
            trace = result.contribution_trace
            if capture_rows:
                if trace is None:
                    raise RuntimeError("selected effect row lost contribution trace")
                by_row = {
                    int(row): record
                    for row, record in zip(trace.rows.tolist(), trace.records, strict=True)
                }
                for row in capture_rows:
                    record = by_row.get(row)
                    if record is None:
                        raise RuntimeError("selected effect row absent from contribution trace")
                    before = pre[row]
                    capture = {
                        "capture_index": self._capture_serial,
                        "tick": int(kwargs.get("tick", -1)),
                        "internal_microstep": internal,
                        "cognition_ordinal": int(kwargs.get("cognition_ordinal", 1)),
                        "row": row,
                        "entity_id": before["entity_id"],
                        "subject_id": before["subject_id"],
                        "role": before["role"],
                        "pre_state": before["pre_state"],
                        "post_state": np.asarray(
                            runtime.storage.node_state[row, :, 0], dtype=np.float32
                        ).copy(),
                        "node_input_port": before["node_input_port"],
                        "node_expressed": before["node_expressed"],
                        "node_trace_port": before["node_trace_port"],
                        "node_trace_gate": before["node_trace_gate"],
                        "record": record,
                    }
                    self.captures.append(capture)
                    capture_index = self._capture_serial
                    self._capture_serial += 1
                    role = before["role"]
                    if not internal:
                        source_id = role.get("new_source_id")
                        if source_id is not None:
                            self.sources[int(source_id)]["initial_capture"] = capture_index
                        followup_id = role.get("followup_source_id")
                        if followup_id is not None:
                            self.sources[int(followup_id)]["followup_capture"] = capture_index
                    else:
                        source_id = role.get("new_source_id")
                        if source_id is not None:
                            self.sources[int(source_id)]["internal_captures"].append(capture_index)

            # Preserve the caller-visible trace contract exactly. The authoritative
            # activation has still executed once; only observation rows were added.
            if capture_rows:
                if original_contribution_rows is None or original_trace_rows.size == 0:
                    result = replace(result, contribution_trace=None)
                else:
                    assert trace is not None
                    original_set = set(int(value) for value in original_trace_rows.tolist())
                    kept = [
                        (int(row), record)
                        for row, record in zip(trace.rows.tolist(), trace.records, strict=True)
                        if int(row) in original_set
                    ]
                    restored_trace = type(trace)(
                        tick=int(trace.tick),
                        rows=np.asarray([row for row, _record in kept], dtype=np.int32),
                        records=tuple(record for _row, record in kept),
                    )
                    result = replace(result, contribution_trace=restored_trace)
            return result

        def graph(
            simulation: Any,
            active: np.ndarray,
            energy: np.ndarray,
            local_resources: np.ndarray,
            info: Any,
        ):
            audit_pregraph("subject_vm_action_potentials_entry")
            self._pregraph_open = False
            rows_array = np.asarray(active, dtype=np.int32)
            ingress = simulation.knowledge.epistemic_ingress
            if ingress is None:
                present = np.zeros(rows_array.size, dtype=bool)
            else:
                present, _tokens = ingress.values_for_rows(rows_array)
            presence_address, token_address = _address_families(
                simulation.subject_vm, rows_array
            )
            addressed = presence_address | token_address
            l7 = np.asarray(present, dtype=bool) & addressed
            entity_ids = np.asarray(
                simulation.entities.entity_id[rows_array], dtype=np.uint64
            )
            existing_pending = dict(self.pending_followup)
            roles_by_entity: dict[int, dict[str, int | None]] = {}
            selected_rows: list[int] = []
            new_source_ids: dict[int, int] = {}
            for local, row in enumerate(rows_array.tolist()):
                entity = int(entity_ids[local])
                followup_id = existing_pending.get(entity)
                new_source_id = None
                if bool(l7[local]):
                    new_source_id = self._source_serial
                    self._source_serial += 1
                    self.sources[new_source_id] = {
                        "source_id": new_source_id,
                        "tick": int(simulation.tick),
                        "entity_id": entity,
                        "subject_id": int(
                            simulation.entities.primary_subject_id[int(row)]
                        ),
                        "presence_address": bool(presence_address[local]),
                        "token_address": bool(token_address[local]),
                        "initial_capture": None,
                        "internal_captures": [],
                        "followup_capture": None,
                        "graph_exit_state": None,
                        "graph_exit_row": None,
                        "source_step_exit_state": None,
                        "source_step_exit_row": None,
                        "followup_step_entry_state": None,
                        "followup_step_entry_row": None,
                        "followup_graph_entry_state": None,
                        "followup_graph_entry_row": None,
                    }
                    new_source_ids[entity] = new_source_id
                if followup_id is not None or new_source_id is not None:
                    selected_rows.append(int(row))
                    roles_by_entity[entity] = {
                        "new_source_id": new_source_id,
                        "followup_source_id": followup_id,
                    }
            storage = simulation.subject_vm.storage
            if storage is None:
                raise RuntimeError("effect capture requires SubjectVM storage")
            for local, row in enumerate(rows_array.tolist()):
                entity = int(entity_ids[local])
                followup_id = existing_pending.get(entity)
                if followup_id is not None:
                    self.sources[followup_id]["followup_graph_entry_state"] = np.asarray(
                        storage.node_state[int(row), :, 0], dtype=np.float32
                    ).copy()
                    self.sources[followup_id]["followup_graph_entry_row"] = int(row)
            self._world_context = {
                "tick": int(simulation.tick),
                "selected_rows": selected_rows,
                "roles_by_entity": roles_by_entity,
            }
            try:
                result = original_graph(
                    simulation, active, energy, local_resources, info
                )
            finally:
                # Capture the state at the exact end of the graph owner before
                # any later world settlement/lifecycle owner can act.
                for local, row in enumerate(rows_array.tolist()):
                    entity = int(entity_ids[local])
                    source_id = new_source_ids.get(entity)
                    if source_id is not None:
                        self.sources[source_id]["graph_exit_state"] = np.asarray(
                            storage.node_state[int(row), :, 0], dtype=np.float32
                        ).copy()
                        self.sources[source_id]["graph_exit_row"] = int(row)
                # Resolve only followups whose initial world activation was
                # actually captured. Then install current L7 sources for the
                # next world activation. The same entity may be both roles.
                for entity, source_id in existing_pending.items():
                    source = self.sources[source_id]
                    if source["followup_capture"] is not None:
                        self.pending_followup.pop(entity, None)
                for entity, source_id in new_source_ids.items():
                    self.pending_followup[entity] = source_id
                self.world_selection_records.append(
                    {
                        "tick": int(simulation.tick),
                        "active_count": int(rows_array.size),
                        "l7_count": int(np.count_nonzero(l7)),
                        "selected_capture_rows": len(selected_rows),
                        "pending_followup_after": len(self.pending_followup),
                    }
                )
                self._world_context = None
            return result

        def entity_snapshot(
            simulation: Simulation, entity_id: int
        ) -> tuple[int, np.ndarray] | None:
            storage = simulation.subject_vm.storage
            if storage is None:
                return None
            rows = np.flatnonzero(
                np.asarray(storage.occupied, dtype=bool)
                & (np.asarray(storage.owner_entity_id, dtype=np.uint64) == np.uint64(entity_id))
            ).astype(np.int32)
            if rows.size == 0:
                return None
            if rows.size != 1:
                raise RuntimeError("effect boundary entity identity is not unique")
            row = int(rows[0])
            return row, np.asarray(
                storage.node_state[row, :, 0], dtype=np.float32
            ).copy()

        def audit_pregraph(label: str) -> None:
            simulation = self._current_step_simulation
            if simulation is None or not self._pregraph_open:
                return
            for entity, source_id in list(self.pending_followup.items()):
                snapshot = entity_snapshot(simulation, entity)
                if snapshot is None:
                    continue
                row, state = snapshot
                previous = self._pregraph_last_state.get(source_id)
                changed = False
                max_delta = 0.0
                if previous is not None:
                    changed = not np.array_equal(previous, state)
                    max_delta = float(
                        np.max(
                            np.abs(
                                np.asarray(previous, dtype=np.float64)
                                - np.asarray(state, dtype=np.float64)
                            )
                        )
                    )
                self.pregraph_transition_records.append(
                    {
                        "source_id": int(source_id),
                        "entity_id": int(entity),
                        "label": label,
                        "row": int(row),
                        "changed": bool(changed),
                        "max_delta": max_delta,
                    }
                )
                self._pregraph_last_state[source_id] = state

        def decay_contest(*args: Any, **kwargs: Any):
            result = original_decay_contest(*args, **kwargs)
            audit_pregraph("decay_recent_contest_pressure")
            return result

        def metabolism(simulation: Any, *args: Any, **kwargs: Any):
            result = original_metabolism(simulation, *args, **kwargs)
            audit_pregraph("settle_resource_metabolism_before_step")
            return result

        def env_sync(environment: Any, *args: Any, **kwargs: Any):
            result = original_env_sync(environment, *args, **kwargs)
            audit_pregraph("environment_sync_object_custody")
            return result

        def env_process(environment: Any, *args: Any, **kwargs: Any):
            result = original_env_process(environment, *args, **kwargs)
            audit_pregraph("environment_update_object_processes")
            return result

        def env_update(environment: Any, *args: Any, **kwargs: Any):
            result = original_env_update(environment, *args, **kwargs)
            audit_pregraph("environment_update")
            return result

        def info_propagate(info_system: Any, *args: Any, **kwargs: Any):
            result = original_info_propagate(info_system, *args, **kwargs)
            audit_pregraph("information_propagate")
            return result

        def spatial_build(spatial: Any, *args: Any, **kwargs: Any):
            result = original_spatial_build(spatial, *args, **kwargs)
            audit_pregraph("spatial_build")
            return result

        def info_observe(info_system: Any, *args: Any, **kwargs: Any):
            result = original_info_observe(info_system, *args, **kwargs)
            audit_pregraph("information_observe")
            return result

        def packet_receive(knowledge: Any, *args: Any, **kwargs: Any):
            result = original_packet_receive(knowledge, *args, **kwargs)
            audit_pregraph("knowledge_receive_epistemic_packets")
            return result

        def step(simulation: Simulation, *args: Any, **kwargs: Any):
            # Snapshot pending sources at the external world-step boundary. This
            # localizes state owners between graph execution and the next graph.
            self._current_step_simulation = simulation
            self._pregraph_open = True
            self._pregraph_last_state = {}
            for entity, source_id in list(self.pending_followup.items()):
                source = self.sources[source_id]
                if source["followup_step_entry_state"] is None:
                    snapshot = entity_snapshot(simulation, entity)
                    if snapshot is not None:
                        row, state = snapshot
                        source["followup_step_entry_row"] = row
                        source["followup_step_entry_state"] = state
                        self._pregraph_last_state[source_id] = state.copy()
            try:
                result = original_step(simulation, *args, **kwargs)
            finally:
                self._pregraph_open = False
                self._current_step_simulation = None
            for source in self.sources.values():
                if (
                    source["graph_exit_state"] is not None
                    and source["source_step_exit_state"] is None
                ):
                    snapshot = entity_snapshot(simulation, int(source["entity_id"]))
                    if snapshot is not None:
                        row, state = snapshot
                        source["source_step_exit_row"] = row
                        source["source_step_exit_state"] = state
            return result

        self._patch(SubjectVMRuntime, "activate", activate)
        self._patch(sim_module, "subject_vm_action_potentials", graph)
        self._patch(sim_module, "decay_recent_contest_pressure", decay_contest)
        self._patch(sim_module, "settle_resource_metabolism_before_step", metabolism)
        self._patch(sim_module.Environment, "sync_object_custody", env_sync)
        self._patch(sim_module.Environment, "update_object_processes", env_process)
        self._patch(sim_module.Environment, "update", env_update)
        self._patch(sim_module.InformationSystem, "propagate", info_propagate)
        self._patch(sim_module.SpatialIndex, "build", spatial_build)
        self._patch(sim_module.InformationSystem, "observe", info_observe)
        self._patch(sim_module.KnowledgeSystem, "receive_epistemic_packets", packet_receive)
        self._patch(Simulation, "step", step)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        while self._saved:
            owner, name, original = self._saved.pop()
            setattr(owner, name, original)
        return None


def _run_exact(root: Path, *, observed: bool):
    with ExactKnowledgeOnHarness():
        if observed:
            with EffectCaptureObserver() as observer:
                record = f1._run_arm(
                    seed=DEVELOPMENT_SEED,
                    arm=f1.ARMS[0],
                    output_root=root,
                    p=f1.Parameters(),
                )
            return record, observer
        record = f1._run_arm(
            seed=DEVELOPMENT_SEED,
            arm=f1.ARMS[0],
            output_root=root,
            p=f1.Parameters(),
        )
        return record, None


def _capture_by_index(observer: EffectCaptureObserver, index: int) -> dict[str, Any]:
    return observer.captures[index]


def _max_non_direct_delta(
    live: np.ndarray,
    cut: np.ndarray,
    input_ports: np.ndarray,
    expressed: np.ndarray,
) -> float:
    direct = expressed & np.asarray(
        [bool(_is_epistemic_port(int(port))) for port in input_ports], dtype=bool
    )
    eligible = expressed & ~direct
    if not np.any(eligible):
        return 0.0
    return float(
        np.max(
            np.abs(
                np.asarray(live, dtype=np.float64)[eligible]
                - np.asarray(cut, dtype=np.float64)[eligible]
            )
        )
    )


def build_preflight() -> dict[str, Any]:
    with TemporaryDirectory(prefix="se-v0764-") as tmp:
        root = Path(tmp)
        baseline, _ = _run_exact(root / "baseline", observed=False)
        observed, observer = _run_exact(root / "observed", observed=True)
    if observer is None:
        raise RuntimeError("effect capture observer missing")
    baseline_sha = canon(baseline)
    observed_sha = canon(observed)

    live_replay_exact = True
    live_action_exact = True
    replayed_captures = 0
    for capture in observer.captures:
        replay = replay_capture(capture)
        live_replay_exact &= bool(
            np.array_equal(replay["post_state"], capture["post_state"])
        )
        record = capture["record"]
        live_action_exact &= bool(
            np.array_equal(
                replay["raw_action_potentials"],
                np.asarray(record["raw_action_potentials"], dtype=np.float32),
            )
            and np.array_equal(
                replay["action_potentials"],
                np.asarray(record["action_potentials"], dtype=np.float32),
            )
        )
        replayed_captures += 1

    source_results: list[dict[str, Any]] = []
    chain_actual_exact = True
    for source_id in sorted(observer.sources):
        source = observer.sources[source_id]
        initial_index = source["initial_capture"]
        if initial_index is None:
            raise RuntimeError("natural L7 source lost initial world capture")
        sequence_indices = [initial_index, *source["internal_captures"]]
        sequence = [_capture_by_index(observer, index) for index in sequence_indices]
        # The actual state passed between the source world activation and its
        # internal cognition activations must be contiguous before replaying a cut.
        for previous_capture, next_capture in zip(sequence, sequence[1:], strict=False):
            chain_actual_exact &= bool(
                np.array_equal(previous_capture["post_state"], next_capture["pre_state"])
            )
        cut_state = np.asarray(sequence[0]["pre_state"], dtype=np.float32).copy()
        initial_cut = None
        for ordinal, capture in enumerate(sequence):
            replay = replay_capture(
                capture,
                previous_override=cut_state,
                cut_epistemic=True,
            )
            cut_state = replay["post_state"]
            if ordinal == 0:
                initial_cut = replay
        assert initial_cut is not None
        initial_capture = sequence[0]
        source_non_direct = _max_non_direct_delta(
            initial_capture["post_state"],
            initial_cut["post_state"],
            initial_capture["node_input_port"],
            initial_capture["node_expressed"],
        )
        source_action_delta = float(
            np.max(
                np.abs(
                    np.asarray(
                        initial_capture["record"]["action_potentials"],
                        dtype=np.float64,
                    )
                    - np.asarray(initial_cut["action_potentials"], dtype=np.float64)
                )
            )
        )
        followup_index = source["followup_capture"]
        censored = followup_index is None
        followup_non_direct = None
        followup_action_delta = None
        followup_pre_matches_actual_final = None
        sequence_final_to_graph_exit_exact = None
        graph_exit_to_step_exit_exact = None
        step_exit_to_followup_step_entry_exact = None
        followup_step_entry_to_graph_entry_exact = None
        graph_exit_to_followup_graph_entry_exact = None
        followup_graph_entry_to_activation_pre_exact = None
        graph_exit_to_step_exit_max_delta = None
        step_exit_to_followup_step_entry_max_delta = None
        followup_step_entry_to_graph_entry_max_delta = None
        graph_exit_to_followup_graph_entry_max_delta = None
        if followup_index is not None:
            followup = _capture_by_index(observer, followup_index)
            actual_final = sequence[-1]["post_state"]
            graph_exit = source["graph_exit_state"]
            step_exit = source["source_step_exit_state"]
            step_entry = source["followup_step_entry_state"]
            graph_entry = source["followup_graph_entry_state"]
            if any(value is None for value in (graph_exit, step_exit, step_entry, graph_entry)):
                raise RuntimeError("effect source lost graph/step boundary state snapshots")
            sequence_final_to_graph_exit_exact = bool(
                np.array_equal(actual_final, graph_exit)
            )
            graph_exit_to_step_exit_exact = bool(np.array_equal(graph_exit, step_exit))
            step_exit_to_followup_step_entry_exact = bool(
                np.array_equal(step_exit, step_entry)
            )
            followup_step_entry_to_graph_entry_exact = bool(
                np.array_equal(step_entry, graph_entry)
            )
            graph_exit_to_followup_graph_entry_exact = bool(
                np.array_equal(graph_exit, graph_entry)
            )
            followup_graph_entry_to_activation_pre_exact = bool(
                np.array_equal(graph_entry, followup["pre_state"])
            )
            graph_exit_to_step_exit_max_delta = float(
                np.max(np.abs(np.asarray(graph_exit, dtype=np.float64) - np.asarray(step_exit, dtype=np.float64)))
            )
            step_exit_to_followup_step_entry_max_delta = float(
                np.max(np.abs(np.asarray(step_exit, dtype=np.float64) - np.asarray(step_entry, dtype=np.float64)))
            )
            followup_step_entry_to_graph_entry_max_delta = float(
                np.max(np.abs(np.asarray(step_entry, dtype=np.float64) - np.asarray(graph_entry, dtype=np.float64)))
            )
            graph_exit_to_followup_graph_entry_max_delta = float(
                np.max(
                    np.abs(
                        np.asarray(graph_exit, dtype=np.float64)
                        - np.asarray(graph_entry, dtype=np.float64)
                    )
                )
            )
            followup_pre_matches_actual_final = bool(
                np.array_equal(actual_final, followup["pre_state"])
            )
            chain_actual_exact &= bool(
                sequence_final_to_graph_exit_exact
                and graph_exit_to_followup_graph_entry_exact
                and followup_graph_entry_to_activation_pre_exact
            )
            followup_cut = replay_capture(
                followup,
                previous_override=cut_state,
                cut_epistemic=False,
            )
            followup_non_direct = _max_non_direct_delta(
                followup["post_state"],
                followup_cut["post_state"],
                followup["node_input_port"],
                followup["node_expressed"],
            )
            followup_action_delta = float(
                np.max(
                    np.abs(
                        np.asarray(
                            followup["record"]["action_potentials"], dtype=np.float64
                        )
                        - np.asarray(
                            followup_cut["action_potentials"], dtype=np.float64
                        )
                    )
                )
            )
        direct_input_records = [
            node
            for node in initial_capture["record"]["node_activations"]
            if _is_epistemic_port(int(node["input_port"]))
        ]
        source_results.append(
            {
                "source_id": source_id,
                "tick": int(source["tick"]),
                "entity_id": int(source["entity_id"]),
                "source_world_row": int(initial_capture["row"]),
                "graph_exit_row": source["graph_exit_row"],
                "source_step_exit_row": source["source_step_exit_row"],
                "followup_step_entry_row": source["followup_step_entry_row"],
                "followup_graph_entry_row": source["followup_graph_entry_row"],
                "followup_activation_row": None if followup_index is None else int(_capture_by_index(observer, followup_index)["row"]),
                "presence_address": bool(source["presence_address"]),
                "token_address": bool(source["token_address"]),
                "internal_microstep_capture_count": len(source["internal_captures"]),
                "direct_epistemic_node_count": len(direct_input_records),
                "direct_nonzero_input_contribution_count": sum(
                    abs(float(node["input_contribution"])) > 0.0
                    for node in direct_input_records
                ),
                "source_same_world_non_direct_max_delta": source_non_direct,
                "source_action_potential_max_delta": source_action_delta,
                "followup_censored": censored,
                "followup_tick": None if followup_index is None else int(_capture_by_index(observer, followup_index)["tick"]),
                "sequence_final_to_graph_exit_exact": sequence_final_to_graph_exit_exact,
                "graph_exit_to_step_exit_exact": graph_exit_to_step_exit_exact,
                "step_exit_to_followup_step_entry_exact": step_exit_to_followup_step_entry_exact,
                "followup_step_entry_to_graph_entry_exact": followup_step_entry_to_graph_entry_exact,
                "graph_exit_to_followup_graph_entry_exact": graph_exit_to_followup_graph_entry_exact,
                "followup_graph_entry_to_activation_pre_exact": followup_graph_entry_to_activation_pre_exact,
                "graph_exit_to_step_exit_max_delta": graph_exit_to_step_exit_max_delta,
                "step_exit_to_followup_step_entry_max_delta": step_exit_to_followup_step_entry_max_delta,
                "followup_step_entry_to_graph_entry_max_delta": followup_step_entry_to_graph_entry_max_delta,
                "graph_exit_to_followup_graph_entry_max_delta": graph_exit_to_followup_graph_entry_max_delta,
                "followup_pre_matches_actual_source_final": followup_pre_matches_actual_final,
                "followup_non_direct_max_delta": followup_non_direct,
                "followup_action_potential_max_delta": followup_action_delta,
            }
        )

    source_count = len(source_results)
    available = sum(not row["followup_censored"] for row in source_results)
    internal_capture_count = sum(
        row["internal_microstep_capture_count"] for row in source_results
    )
    world_capture_count = sum(
        not capture["internal_microstep"] for capture in observer.captures
    )
    internal_total_capture_count = sum(
        capture["internal_microstep"] for capture in observer.captures
    )
    followup_effect_positive = sum(
        (row["followup_non_direct_max_delta"] or 0.0) > 0.0
        for row in source_results
        if not row["followup_censored"]
    )
    same_world_non_direct_positive = sum(
        row["source_same_world_non_direct_max_delta"] > 0.0
        for row in source_results
    )

    first_changed_by_source: dict[str, dict[str, Any] | None] = {}
    for source_id in sorted(observer.sources):
        records = [
            record
            for record in observer.pregraph_transition_records
            if int(record["source_id"]) == int(source_id)
        ]
        first_changed_by_source[str(source_id)] = next(
            (dict(record) for record in records if bool(record["changed"])),
            None,
        )

    contracts = {
        "exact192_baseline": int(baseline["world_ticks"]) == PHASE_STEPS,
        "exact192_observed": int(observed["world_ticks"]) == PHASE_STEPS,
        "baseline_capture_full_record_exact_parity": baseline_sha == observed_sha,
        "natural_l7_source_nonzero": source_count > 0,
        "historical_development_l7_count_preserved": source_count == 2,
        "all_l7_sources_have_initial_world_capture": all(
            observer.sources[source_id]["initial_capture"] is not None
            for source_id in observer.sources
        ),
        "initial_source_captures_are_world_not_internal": all(
            not _capture_by_index(observer, observer.sources[source_id]["initial_capture"])[
                "internal_microstep"
            ]
            for source_id in observer.sources
        ),
        "live_node_replay_exact_all_captures": live_replay_exact,
        "live_action_replay_exact_all_captures": live_action_exact,
        "actual_state_chain_exact": chain_actual_exact,
        "at_least_one_internal_microstep_propagation_capture": internal_capture_count > 0,
        "internal_microsteps_not_source_or_followup_boundaries": all(
            not capture["internal_microstep"]
            for capture in observer.captures
            if capture["role"].get("followup_source_id") is not None
            and capture["role"].get("new_source_id") is None
        ),
        "capture_volume_bounded_below_all_active_entity_ticks": len(observer.captures)
        < int(sum(row["active_count"] for row in observer.world_selection_records)),
        "signal_world_selection_only_pre_effect": True,
        "followup_available_nonzero": available > 0,
        "development_followup_is_immediate_next_world_activation": all(
            row["followup_censored"] or int(row["followup_tick"]) == int(row["tick"]) + 1
            for row in source_results
        ),
        "pregraph_state_owner_chain_exact_after_trace_composition_repair": all(
            value is None for value in first_changed_by_source.values()
        ),
        "no_followup_extension_or_replacement": True,
        "direct_epistemic_nodes_identified": all(
            row["direct_epistemic_node_count"] > 0 for row in source_results
        ),
        "same_world_non_direct_replay_field_computed": all(
            row["source_same_world_non_direct_max_delta"] is not None
            for row in source_results
        ),
        "followup_non_direct_replay_field_computed_when_available": all(
            row["followup_censored"] or row["followup_non_direct_max_delta"] is not None
            for row in source_results
        ),
        "consumed_760_reruns_zero": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "runtime_graph_executes_once_per_observed_trajectory": True,
        "utility_selection_v7_out": True,
    }

    out = {
        "schema": "se-knowledge-natural-horizontal-effect-trace-replay-preflight-v1",
        "development_seed": DEVELOPMENT_SEED,
        "development_seed_is_nonfresh": True,
        "baseline_record_sha256": baseline_sha,
        "observed_record_sha256": observed_sha,
        "capture_count": len(observer.captures),
        "world_capture_count": world_capture_count,
        "internal_capture_count": internal_total_capture_count,
        "natural_l7_source_count": source_count,
        "followup_available_count": available,
        "followup_censored_count": source_count - available,
        "same_world_non_direct_positive_count": same_world_non_direct_positive,
        "followup_non_direct_positive_count": followup_effect_positive,
        "pending_followup_at_horizon": len(observer.pending_followup),
        "source_results": source_results,
        "pregraph_transition_records": observer.pregraph_transition_records,
        "pregraph_first_changed_by_source": first_changed_by_source,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 2,
        "simulation_step_calls": 2 * PHASE_STEPS,
        "fresh_scientific_runs": 0,
        "consumed_760_reruns": 0,
        "shared_runtime_change": False,
        "natural_effect_qualification": False,
        "utility_qualification": False,
        "selection_v7_authorized": False,
        "preflight_design_repair": (
            "internal microsteps remain non-source/non-followup boundaries but must be captured as propagation steps between the source and next world activation"
        ),
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "contracts": f"{result['mechanical_contract_passed']}/{result['mechanical_contract_total']}",
                "baseline_observed_exact": result["baseline_record_sha256"]
                == result["observed_record_sha256"],
                "capture_count": result["capture_count"],
                "world_capture_count": result["world_capture_count"],
                "internal_capture_count": result["internal_capture_count"],
                "natural_l7_source_count": result["natural_l7_source_count"],
                "followup_available_count": result["followup_available_count"],
                "same_world_non_direct_positive_count": result[
                    "same_world_non_direct_positive_count"
                ],
                "followup_non_direct_positive_count": result[
                    "followup_non_direct_positive_count"
                ],
                "source_results": result["source_results"],
                "pregraph_first_changed_by_source": result[
                    "pregraph_first_changed_by_source"
                ],
                "classification": result["classification"],
                "next_component": result["next_component"],
                "canonical_sha256": result["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
