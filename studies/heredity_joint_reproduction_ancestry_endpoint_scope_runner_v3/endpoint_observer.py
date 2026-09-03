from __future__ import annotations

import copy
from contextlib import contextmanager
from pathlib import Path
import sys
from typing import Any, Iterator

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.cfg import REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA
from se.runtime.birth_ancestry import BirthAncestryEventBatch, materialize_birth_ancestry_events
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module


def runtime_endpoint_should_publish(simulation: Simulation, allocation: Any) -> bool:
    """Mirror the production publication guard without changing runtime ownership."""
    return bool(
        simulation.cfg.entities.reproduction_genetic_exchange_schema
        != REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA
        or allocation.requests.genetic_parentage is not None
    )


def _assert_event_exact(endpoint: BirthAncestryEventBatch, event: BirthAncestryEventBatch) -> None:
    if endpoint.tick != event.tick or endpoint.size != event.size:
        raise RuntimeError("runtime ancestry endpoint size/tick disagrees with materializer")
    for name in (
        "child_entity_ids",
        "child_subject_ids",
        "genetic_parent_count",
        "genetic_parent_entity_ids",
        "genetic_parent_subject_ids",
    ):
        if not np.array_equal(np.asarray(getattr(endpoint, name)), np.asarray(getattr(event, name))):
            raise RuntimeError(f"runtime ancestry endpoint {name} disagrees with materializer")


def assert_runtime_endpoint_scope(
    simulation: Simulation,
    allocation: Any,
    event: BirthAncestryEventBatch,
) -> bool:
    """Validate endpoint publication scope and return whether publication was required."""
    endpoint = simulation.last_birth_ancestry_events
    publish = runtime_endpoint_should_publish(simulation, allocation)
    if publish:
        _assert_event_exact(endpoint, event)
    else:
        if endpoint.tick != event.tick or endpoint.size != 0:
            raise RuntimeError("ordinary disabled-exchange birth unexpectedly published runtime ancestry endpoint")
    return publish


@contextmanager
def birth_event_observer(simulation: Simulation) -> Iterator[list[dict[str, Any]]]:
    """Observe analysis ancestry while respecting the production runtime endpoint boundary."""
    original = sim_module.commit_subject_vm_birth_runtime
    observed: list[dict[str, Any]] = []

    def wrapper(sim: Simulation, allocation: Any, accepted_parents: np.ndarray, newborns: np.ndarray) -> None:
        original(sim, allocation, accepted_parents, newborns)
        if sim is not simulation or not allocation.size:
            return
        child_subject_ids = np.asarray(sim.entities.primary_subject_id[newborns], dtype=np.uint64)
        event = materialize_birth_ancestry_events(allocation, child_subject_ids)
        published = assert_runtime_endpoint_scope(sim, allocation, event)
        observed.append(
            {
                "event": copy.deepcopy(event),
                "runtime_endpoint_published": bool(published),
                "explicit_genetic_parentage": allocation.requests.genetic_parentage is not None,
                "exchange_schema": str(sim.cfg.entities.reproduction_genetic_exchange_schema),
            }
        )

    sim_module.commit_subject_vm_birth_runtime = wrapper
    try:
        yield observed
    finally:
        sim_module.commit_subject_vm_birth_runtime = original
