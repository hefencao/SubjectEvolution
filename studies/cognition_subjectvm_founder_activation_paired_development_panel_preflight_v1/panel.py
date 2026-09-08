from __future__ import annotations

from contextlib import AbstractContextManager
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import validate_config
from se.runtime.sim import Simulation
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH
from studies.cognition_subjectvm_founder_activation_source_first_review_v1 import review as v0916

SEEDS = tuple(v0916.SEEDS)
TICKS = v0916.TICKS
INITIAL = v0916.INITIAL
MAX_ENTITIES = v0916.MAX_ENTITIES
METRIC_GROUPS = {
    "initial_generic_supply": ("nonempty", "generic_io", "fact_feedback", "eligibility", "feedback_eligibility_joint"),
    "lifetime_generic_learning": ("active_joint_entity_count", "first_joint_tick", "active_learned_entity_count", "first_learned_tick", "learned_node_l1", "learned_edge_l1"),
    "ongoing_churn": ("topology_mutated_birth_fraction", "feedback_ingress_mutated_birth_fraction", "feedback_plasticity_mutated_birth_fraction", "inherited_structure_retention"),
    "physical_cost": ("topology_maintenance_energy", "topology_maintenance_cost_units"),
    "secondary_safety": ("births", "deaths", "alive", "living_max_generation"),
}
FORBIDDEN_GATE_TERMS = ("knowledge", "share", "packet", "receiver", "e/f", "fitness", "selection")


def build_config(seed: int, *, founder_on: bool):
    off, on = v0916.build_configs()
    cfg = on if founder_on else off
    cfg = replace(cfg, run=replace(cfg.run, seed=int(seed), ticks=TICKS))
    validate_config(cfg)
    return cfg


def _surface(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, Any]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    rows = np.asarray(rows, dtype=np.int32)
    node = np.asarray(storage.node_expressed[rows], dtype=bool)
    edge = np.asarray(storage.edge_expressed[rows], dtype=bool)
    inp = node & (np.asarray(storage.node_input_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_input_gate[rows], dtype=np.float64)) > 1e-8)
    trace = node & (np.asarray(storage.node_trace_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_trace_gate[rows], dtype=np.float64)) > 1e-8)
    out = node & (np.asarray(storage.node_output_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_output_gate[rows], dtype=np.float64)) > 1e-8)
    feedback_port = np.asarray(storage.node_feedback_port[rows], dtype=np.int16)
    feedback_gate = np.asarray(storage.node_feedback_gate[rows], dtype=np.float64)
    fact_feedback = node & (feedback_port >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH) & (feedback_port < SUBJECT_VM_FEEDBACK_EVENT_WIDTH) & (np.abs(feedback_gate) > 1e-8)
    node_elig = node & ((np.asarray(storage.node_plasticity_flags[rows]) & 1) != 0) & (np.abs(np.asarray(storage.node_eligibility_gate[rows], dtype=np.float64)) > 1e-8)
    edge_elig = edge & ((np.asarray(storage.plasticity_flags[rows]) & 1) != 0) & (np.abs(np.asarray(storage.edge_eligibility_gate[rows], dtype=np.float64)) > 1e-8)
    has_node = np.any(node, axis=1)
    has_edge = np.any(edge, axis=1)
    has_io = np.any(inp, axis=1) & np.any(trace, axis=1) & np.any(out, axis=1)
    has_fact = np.any(fact_feedback, axis=1)
    has_elig = np.any(node_elig, axis=1) | np.any(edge_elig, axis=1)
    joint = has_fact & has_elig
    learned = np.any(np.abs(np.asarray(storage.node_learned_bias_delta[rows], dtype=np.float64)) > 1e-12, axis=1) | np.any(np.abs(np.asarray(storage.edge_learned_forward_gate_delta[rows], dtype=np.float64)) > 1e-12, axis=1)
    return {
        "rows": int(rows.size),
        "nonempty": int(np.count_nonzero(has_node | has_edge)),
        "generic_io": int(np.count_nonzero(has_io)),
        "fact_feedback": int(np.count_nonzero(has_fact)),
        "eligibility": int(np.count_nonzero(has_elig)),
        "feedback_eligibility_joint": int(np.count_nonzero(joint)),
        "joint_mask": joint,
        "learned_mask": learned,
    }


class BirthRetentionObserver(AbstractContextManager["BirthRetentionObserver"]):
    """Read-only exact parent→child structural retention observer."""

    def __init__(self) -> None:
        self.total = 0
        self.exact = 0
        self._original = None

    def __enter__(self):
        original = SubjectVMRuntime.inherit_births
        self._original = original
        observer = self

        def wrapped(runtime, parent_rows, child_rows, entity_ids, subject_ids, **kwargs):
            parents = np.asarray(parent_rows, dtype=np.int32)
            children = np.asarray(child_rows, dtype=np.int32)
            storage = runtime.storage
            names = () if storage is None else storage.structural_array_names()
            before = None if storage is None else {name: np.asarray(getattr(storage, name)[parents]).copy() for name in names}
            result = original(runtime, parent_rows, child_rows, entity_ids, subject_ids, **kwargs)
            if storage is not None and parents.size:
                exact = np.ones(parents.size, dtype=bool)
                for name in names:
                    after = np.asarray(getattr(storage, name)[children])
                    a = before[name]
                    axis = tuple(range(1, after.ndim))
                    if axis:
                        exact &= np.all(after == a, axis=axis)
                    else:
                        exact &= after == a
                observer.total += int(parents.size)
                observer.exact += int(np.count_nonzero(exact))
            return result

        SubjectVMRuntime.inherit_births = wrapped
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._original is not None:
            SubjectVMRuntime.inherit_births = self._original
        return None


def _close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def run_arm(root: Path, *, seed: int, founder_on: bool) -> dict[str, Any]:
    cfg = build_config(seed, founder_on=founder_on)
    sim = Simulation(cfg, root, backend="cpu")
    retained = BirthRetentionObserver()
    try:
        alive0 = np.flatnonzero(np.asarray(sim.entities.alive, dtype=bool))
        initial = _surface(sim.subject_vm, alive0)
        initial.pop("joint_mask"); initial.pop("learned_mask")
        joint_entities: set[int] = set()
        learned_entities: set[int] = set()
        first_joint_tick: int | None = None
        first_learned_tick: int | None = None
        with retained:
            for _ in range(TICKS):
                sim.step()
                alive = np.flatnonzero(np.asarray(sim.entities.alive, dtype=bool))
                surface = _surface(sim.subject_vm, alive)
                entity_ids = np.asarray(sim.entities.entity_id[alive], dtype=np.uint64)
                joint_ids = entity_ids[np.asarray(surface.pop("joint_mask"), dtype=bool)]
                learned_ids = entity_ids[np.asarray(surface.pop("learned_mask"), dtype=bool)]
                if joint_ids.size and first_joint_tick is None:
                    first_joint_tick = int(sim.tick)
                if learned_ids.size and first_learned_tick is None:
                    first_learned_tick = int(sim.tick)
                joint_entities.update(int(v) for v in joint_ids.tolist())
                learned_entities.update(int(v) for v in learned_ids.tolist())
        alive = np.flatnonzero(np.asarray(sim.entities.alive, dtype=bool))
        final_surface = _surface(sim.subject_vm, alive)
        final_surface.pop("joint_mask"); final_surface.pop("learned_mask")
        generation = np.asarray(sim.entities.generation[alive], dtype=np.uint32) if alive.size else np.zeros(0, dtype=np.uint32)
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("SubjectVM storage required")
        top = sim.subject_vm.topology_evolution_accounting
        ingress = sim.subject_vm.feedback_ingress_accounting
        plastic = sim.subject_vm.feedback_plasticity_accounting
        def frac(accounting) -> float:
            return 0.0 if int(accounting.inherited_births) == 0 else float(accounting.mutated_births) / float(accounting.inherited_births)
        return {
            "seed": int(seed),
            "founder_on": bool(founder_on),
            "ticks": int(sim.tick),
            "initial": initial,
            "final": final_surface,
            "active_joint_entity_count": len(joint_entities),
            "first_joint_tick": first_joint_tick,
            "active_learned_entity_count": len(learned_entities),
            "first_learned_tick": first_learned_tick,
            "learned_node_l1": float(np.sum(np.abs(storage.node_learned_bias_delta), dtype=np.float64)),
            "learned_edge_l1": float(np.sum(np.abs(storage.edge_learned_forward_gate_delta), dtype=np.float64)),
            "topology_mutated_birth_fraction": frac(top),
            "feedback_ingress_mutated_birth_fraction": frac(ingress),
            "feedback_plasticity_mutated_birth_fraction": frac(plastic),
            "inherited_structure_retention": 1.0 if retained.total == 0 else float(retained.exact) / float(retained.total),
            "retention_births": int(retained.total),
            "topology_maintenance_energy": float(top.physical_energy),
            "topology_maintenance_cost_units": int(top.maintenance_cost_units),
            "births": int(sim.total_births),
            "deaths": int(sim.total_deaths),
            "alive": int(sim.entities.alive.sum()),
            "living_max_generation": int(generation.max()) if generation.size else 0,
            "founder_accounting": asdict(sim.subject_vm.founder_initialization_accounting),
        }
    finally:
        _close(sim)
