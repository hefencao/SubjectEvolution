from __future__ import annotations

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("endpoint_observer_v3", HERE / "endpoint_observer.py")
assert spec and spec.loader
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)

from se.runtime.birth_ancestry import BirthAncestryEventBatch, empty_birth_ancestry_events


def _event() -> BirthAncestryEventBatch:
    return BirthAncestryEventBatch(
        tick=7,
        child_entity_ids=np.asarray([30], dtype=np.uint64),
        child_subject_ids=np.asarray([300], dtype=np.uint64),
        genetic_parent_count=np.asarray([1], dtype=np.uint8),
        genetic_parent_entity_ids=np.asarray([[10, 0]], dtype=np.uint64),
        genetic_parent_subject_ids=np.asarray([[100, 0]], dtype=np.uint64),
    )


def _sim(endpoint, *, exchange="disabled"):
    return SimpleNamespace(
        cfg=SimpleNamespace(entities=SimpleNamespace(reproduction_genetic_exchange_schema=exchange)),
        last_birth_ancestry_events=endpoint,
    )


def _allocation(*, genetic_parentage=None):
    return SimpleNamespace(requests=SimpleNamespace(genetic_parentage=genetic_parentage))


def test_disabled_ordinary_birth_requires_empty_runtime_endpoint_but_keeps_analysis_event() -> None:
    event = _event(); sim = _sim(empty_birth_ancestry_events(event.tick))
    assert E.assert_runtime_endpoint_scope(sim, _allocation(), event) is False
    assert event.size == 1 and event.genetic_parent_count.tolist() == [1]


def test_disabled_explicit_parentage_requires_exact_runtime_endpoint() -> None:
    event = _event(); sim = _sim(event)
    assert E.assert_runtime_endpoint_scope(sim, _allocation(genetic_parentage=object()), event) is True


def test_enabled_exchange_requires_exact_runtime_endpoint() -> None:
    event = _event(); sim = _sim(event, exchange="local-reciprocal-accepted-reproduce")
    assert E.assert_runtime_endpoint_scope(sim, _allocation(), event) is True


def test_unexpected_ordinary_endpoint_fails_closed() -> None:
    event = _event(); sim = _sim(event)
    with pytest.raises(RuntimeError, match="unexpectedly published"):
        E.assert_runtime_endpoint_scope(sim, _allocation(), event)


def test_published_endpoint_identity_mismatch_fails_closed() -> None:
    event = _event(); bad = _event(); bad.child_entity_ids[0] = np.uint64(31)
    sim = _sim(bad)
    with pytest.raises(RuntimeError, match="child_entity_ids"):
        E.assert_runtime_endpoint_scope(sim, _allocation(genetic_parentage=object()), event)


def test_source_is_study_local_and_does_not_change_production_runtime() -> None:
    text=(HERE/'endpoint_observer.py').read_text()
    assert 'sim_module.commit_subject_vm_birth_runtime = wrapper' in text
    assert 'sim_module.commit_subject_vm_birth_runtime = original' in text
    assert 'runtime_endpoint_should_publish' in text
    assert 'materialize_birth_ancestry_events' in text
