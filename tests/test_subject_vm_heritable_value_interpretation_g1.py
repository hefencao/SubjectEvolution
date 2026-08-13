from dataclasses import replace
import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_heritable_value_interpretation_g1 import (
    FEEDBACK_NODES,
    Parameters,
    _cfg,
    _configure_neutral_value_graph,
)
from se.subject_vm import SubjectVMRuntime


def test_g1_birth_mutation_changes_only_feedback_gate_and_can_be_signed():
    base = load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    p = Parameters(seeds=(17201,))
    svm = _cfg(base, p)
    n = 48
    parent = np.arange(n, dtype=np.int32)
    child = np.arange(n, 2*n, dtype=np.int32)
    entity = np.zeros(2*n, dtype=np.uint64)
    subject = np.zeros(2*n, dtype=np.uint64)
    entity[parent] = np.arange(1, n+1, dtype=np.uint64)
    subject[parent] = np.arange(1001, 1001+n, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(svm, entity_capacity=2*n, active_rows=parent, entity_ids=entity, subject_ids=subject)
    _configure_neutral_value_graph(runtime, parent)
    entity[child] = np.arange(10_001, 10_001+n, dtype=np.uint64)
    subject[child] = np.arange(20_001, 20_001+n, dtype=np.uint64)
    runtime.inherit_births(parent, child, entity, subject)
    storage = runtime.storage
    assert storage is not None
    for name in storage.structural_array_names():
        if name == "node_feedback_gate":
            continue
        assert np.array_equal(getattr(storage, name)[child], getattr(storage, name)[parent])
    gates = storage.node_feedback_gate[np.ix_(child, np.asarray(FEEDBACK_NODES, dtype=np.int32))].sum(axis=1)
    assert np.count_nonzero(gates > 0) > 0
    assert np.count_nonzero(gates < 0) > 0
    assert runtime.feedback_ingress_accounting.gate_mutations > 0
    assert runtime.feedback_ingress_accounting.port_mutations == 0
