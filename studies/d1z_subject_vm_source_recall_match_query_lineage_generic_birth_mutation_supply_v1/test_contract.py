from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

STUDY = Path(__file__).resolve().parent


def _contract():
    path = STUDY / "contract.py"
    spec = importlib.util.spec_from_file_location("query_lineage_birth_supply_contract_test", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_fixed_parent_and_child_budget_is_data_independent() -> None:
    c = _contract()
    assert c.PANEL_SEEDS["P1"] == tuple(range(164101, 164133))
    assert c.PANEL_SEEDS["P2"] == tuple(range(164133, 164165))
    assert c.PARENT_ROWS == 24
    assert c.CHILDREN_PER_PARENT == 4
    assert c.TOTAL_PARENT_STRUCTURES == 1536
    assert c.TOTAL_CHILD_BIRTHS == 6144
    if c.RESULT_ROOT.exists():
        result = c.RESULT_ROOT / "result.json"
        assert result.is_file()
    else:
        assert not c.RESULT_ROOT.exists()


def test_child_identity_mapping_is_injective_over_frozen_budget() -> None:
    c = _contract()
    identities = []
    for seed in (164101, 164132, 164133, 164164):
        for row in (0, 23):
            for ordinal in range(c.CHILDREN_PER_PARENT):
                identities.append(c.child_identity(seed, row, ordinal))
    pairs = [(entity, subject) for entity, subject, _ in identities]
    assert len(pairs) == len(set(pairs))
    assert c.child_identity(164101, 0, 0) == (164200001, 164300001, 0)
    assert c.child_identity(164164, 23, 3) == (164206144, 164306144, 6143)


def test_combined_profile_is_maximal_generic_and_does_not_add_trace_or_recall_mutation() -> None:
    c = _contract()
    cfg = c.combined_subject_vm_config()
    top = cfg.topology_evolution
    fi = cfg.feedback_ingress.evolution
    fp = cfg.feedback_plasticity.evolution
    assert top.enabled and top.mutation_probability == 1.0
    assert all(
        value == 1.0
        for value in (
            top.node_expression_probability,
            top.node_operator_probability,
            top.node_phase_probability,
            top.node_input_probability,
            top.node_output_probability,
            top.node_modulation_probability,
            top.edge_expression_probability,
            top.edge_routing_probability,
            top.edge_parameter_probability,
        )
    )
    assert top.max_expressed_nodes == sum(int(r.node_capacity) for r in cfg.regions)
    assert top.max_expressed_edges == sum(int(r.edge_capacity) for r in cfg.regions)
    assert fi.enabled and fi.mutation_probability == fi.port_mutation_probability == fi.gate_mutation_probability == 1.0
    assert fp.enabled and fp.mutation_probability == fp.node_eligibility_probability == fp.edge_eligibility_probability == 1.0
    assert fp.disable_probability == 0.0
    assert not cfg.thought_event.recall.structure_evolution.enabled


def test_parent_classifier_keeps_query_and_downstream_as_separate_read_only_axes() -> None:
    c = _contract()
    # Historical non-fresh founder only: this checks classifier shape without reading 164xxx supply.
    runtime = c.V2.candidate_runtime(146124)
    storage = runtime.storage
    assert storage is not None
    record = c.parent_classifier(storage, 0)
    assert "query_production_affordance" in record
    assert "v1_downstream_static_preconditioned_positive" in record
    assert "static_preconditioned_positive_v2" in record
    assert record["world_or_fitness_outcome_used"] is False


def test_materialization_preserves_trace_projection_before_any_birth_operator() -> None:
    c = _contract()
    runtime = c.V2.candidate_runtime(146124)
    source = runtime.storage
    assert source is not None
    parent = c._materialize_parent(source, 0)
    np.testing.assert_array_equal(parent.node_trace_port[0], source.node_trace_port[0])
    np.testing.assert_array_equal(parent.node_trace_gate[0], source.node_trace_gate[0])
    parent.validate_internal()
