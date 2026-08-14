import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_context_value_candidate_space_sg31 import (
    CONTEXT_EDGE,
    FACT_EDGE,
    READOUT_NODE,
    Parameters,
    _analytic_modulation_matrix,
    _configure_neutral_scaffold,
    _probe_modulation,
    _phenotype_panel,
    _subject_vm,
)
from se.subject_vm import SubjectVMRuntime


def _runtime() -> tuple[SubjectVMRuntime, Parameters, np.ndarray]:
    p = Parameters(seeds=(31001,))
    base = load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    svm = _subject_vm(base, p, mutate=False)
    rows = np.arange(4, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=4,
        active_rows=rows,
        entity_ids=np.arange(1001, 1005, dtype=np.uint64),
        subject_ids=np.arange(5001, 5005, dtype=np.uint64),
    )
    _configure_neutral_scaffold(runtime, rows)
    return runtime, p, rows


def test_sg31_neutral_scaffold_has_no_value_interpretation() -> None:
    runtime, p, rows = _runtime()
    panel = _phenotype_panel(runtime, rows, p)
    assert panel["neutral_count"] == 4
    assert panel["sign_crossing_count"] == 0
    assert panel["modulation_abs_max"] == 0.0
    assert panel["context_edge_nonzero_count"] == 0
    assert panel["fact_edge_nonzero_count"] == 0
    assert panel["readout_modulation_nonzero_count"] == 0


def test_sg31_existing_generic_graph_parameters_can_express_sign_crossing_without_bias_or_threshold() -> None:
    runtime, p, rows = _runtime()
    storage = runtime.storage
    assert storage is not None
    # Same raw context and same fact for every row.  These are ordinary graph
    # parameters, not a helper-computed sign: m * (1.0*context - 0.5*fact).
    storage.edge_forward_gate[rows, CONTEXT_EDGE] = np.float32(1.0)
    storage.edge_forward_gate[rows, FACT_EDGE] = np.float32(-0.5)
    storage.node_modulation_gate[rows, READOUT_NODE] = np.float32(1.0)
    panel = _phenotype_panel(runtime, rows, p)
    assert panel["sign_crossing_count"] == 4
    assert panel["increasing_sign_crossing_count"] == 4
    assert panel["decreasing_sign_crossing_count"] == 0
    # Removing either ordinary causal edge removes context-dependent *span*.
    assert panel["context_cut_span_abs_max"] == 0.0
    assert panel["fact_cut_span_abs_max"] == 0.0


def test_sg31_mutation_config_reuses_existing_generic_owner_without_task_specific_families() -> None:
    p = Parameters(seeds=(31001,))
    base = load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    svm = _subject_vm(base, p, mutate=True)
    evo = svm.topology_evolution
    assert evo.mutation_probability == 0.75
    assert evo.edge_parameter_probability == 0.65
    assert evo.node_modulation_probability == 0.65
    assert evo.node_input_probability == 0.0
    assert evo.node_expression_probability == 0.0
    assert evo.edge_routing_probability == 0.0
    assert evo.node_output_probability == 0.0
    assert evo.gate_mutation_std == 0.25
    assert evo.gate_min == -1.5 and evo.gate_max == 1.5


def test_sg31_fast_observer_is_exact_with_runtime_graph_owned_readout() -> None:
    runtime, p, rows = _runtime()
    storage = runtime.storage
    assert storage is not None
    storage.edge_forward_gate[rows, CONTEXT_EDGE] = np.asarray([1.0, -0.75, 0.3, -0.2], dtype=np.float32)
    storage.edge_forward_gate[rows, FACT_EDGE] = np.asarray([-0.5, 0.6, -0.4, 0.25], dtype=np.float32)
    storage.node_modulation_gate[rows, READOUT_NODE] = np.asarray([1.0, -0.8, 0.5, -0.4], dtype=np.float32)
    storage.node_modulation_gate[rows, 9] = np.asarray([0.2, -0.1, 0.3, -0.2], dtype=np.float32)
    fast = _analytic_modulation_matrix(runtime, rows, p)
    reference = np.stack([
        _probe_modulation(runtime, rows, np.full(rows.size, value, dtype=np.float32), fact_value=p.objective_fact_value)
        for value in p.context_grid
    ], axis=1)
    np.testing.assert_array_equal(np.asarray(fast, dtype=np.float32), np.asarray(reference, dtype=np.float32))


def test_sg31_frozen_formal_result_preserves_candidate_space_only_claim() -> None:
    import json
    from pathlib import Path
    assessment = json.loads(Path(
        "studies/d1z_subject_vm_context_value_candidate_space_sg31_v1/formal/sg31_formal_assessment.json"
    ).read_text(encoding="utf-8"))
    assert assessment["status"] == "QUALIFIED-ORDINARY-CONTEXT-VALUE-CANDIDATE-SPACE-REACHABILITY"
    assert assessment["qualified"] is True
    assert assessment["qualified_sources"] == 8
    assert assessment["total_sources"] == 8
    assert assessment["evolved_context_value_qualified"] is False
    assert assessment["selection_claim_authorized"] is False
    for source in assessment["sources"]:
        assert source["passed"] is True
        assert source["zero_mutation_control_ok"] is True
        assert source["ordinary_mutation_owner_ok"] is True
        assert source["helper_shortcut_audit_ok"] is True
        assert source["context_fact_cut_spans_zero"] is True
        assert source["repeatability_exact"] is True
        assert source["increasing_crossing_exposures"] >= 1
        assert source["decreasing_crossing_exposures"] >= 1
        assert source["total_crossing_exposures"] >= 4
