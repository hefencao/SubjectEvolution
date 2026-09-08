from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import validate_config
from se.runtime.sim import Simulation
from se.subject_vm import SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA, SubjectVMFounderInitializationConfig
from studies.cognition_subjectvm_founder_activation_source_first_review_v1 import review as v0916
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908
from studies.knowledge_integrated_natural_sender_content_development_observer_v1.observer import IntegratedSenderContentObserver

SEEDS = tuple(v0916.SEEDS)
TICKS = 256
INITIAL = 24
MAX_ENTITIES = 64


def build_config(seed: int, *, founder_on: bool):
    _, _, candidate = v0908.build_candidate()
    founder = SubjectVMFounderInitializationConfig(
        schema=SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA if founder_on else "disabled",
        enabled=bool(founder_on),
    )
    cfg = replace(
        candidate,
        run=replace(candidate.run, seed=int(seed), ticks=TICKS),
        world=replace(candidate.world, initial_entities=INITIAL, max_entities=MAX_ENTITIES),
        subject_vm=replace(candidate.subject_vm, founder_initialization=founder),
    )
    validate_config(cfg)
    return cfg


def _close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def run_arm(root: Path, *, seed: int, founder_on: bool) -> dict[str, Any]:
    cfg = build_config(seed, founder_on=founder_on)
    sim = Simulation(cfg, root, backend="cpu")
    observer = IntegratedSenderContentObserver()
    try:
        with observer:
            for _ in range(TICKS):
                sim.step()
        alive = np.flatnonzero(np.asarray(sim.entities.alive, dtype=bool))
        generation = np.asarray(sim.entities.generation[alive], dtype=np.uint32) if alive.size else np.zeros(0, dtype=np.uint32)
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("SubjectVM storage required")
        return {
            "seed": int(seed),
            "founder_on": bool(founder_on),
            "ticks": int(sim.tick),
            "observer": observer.payload(),
            "learned_node_l1": float(np.sum(np.abs(storage.node_learned_bias_delta), dtype=np.float64)),
            "learned_edge_l1": float(np.sum(np.abs(storage.edge_learned_forward_gate_delta), dtype=np.float64)),
            "topology_energy": float(sim.subject_vm.topology_evolution_accounting.physical_energy),
            "births": int(sim.total_births),
            "deaths": int(sim.total_deaths),
            "alive": int(sim.entities.alive.sum()),
            "living_max_generation": int(generation.max()) if generation.size else 0,
        }
    finally:
        _close(sim)
