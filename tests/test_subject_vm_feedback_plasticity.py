from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config
from se.runtime.sim import Simulation
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMFeedbackPlasticityEvolutionConfig,
    SubjectVMFeedbackPlasticityPhysicalCostConfig,
    SubjectVMRegionConfig,
    SubjectVMTraceConfig,
    subject_vm_feedback_event_width,
    strip_disabled_subject_vm_section,
    validate_subject_vm_config,
)
from se.subject_vm.feedback_ingress import SubjectVMFeedbackIngressAccounting
from se.subject_vm.feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from se.subject_vm.lifecycle import inherit_birth_rows
from se.subject_vm.storage import (
    ACTIVATION_PHASE_MASK,
    LOCAL_ELIGIBILITY_FLAG,
    STORAGE_SCHEMA_V8,
    SubjectVMStorage,
)


def _cfg(*, plasticity: bool = True, physical: bool = True, evolution: bool = False, dual_basis: bool = False) -> SubjectVMConfig:
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )
    feedback_plasticity = SubjectVMFeedbackPlasticityConfig()
    if plasticity:
        feedback_plasticity = SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=0.25,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=1.0,
            evolution=(
                SubjectVMFeedbackPlasticityEvolutionConfig(
                    schema=SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
                    enabled=True,
                    mutation_probability=1.0,
                    node_eligibility_probability=1.0,
                    edge_eligibility_probability=1.0,
                    disable_probability=0.0,
                    gate_mutation_std=0.5,
                    gate_min=-2.0,
                    gate_max=2.0,
                )
                if evolution
                else SubjectVMFeedbackPlasticityEvolutionConfig()
            ),
            physical_cost=(
                SubjectVMFeedbackPlasticityPhysicalCostConfig(
                    schema=SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA,
                    enabled=True,
                    update_base_cost_units=2,
                    per_updated_target_cost_units=3,
                    energy_per_cost_unit=1.0e-5,
                )
                if physical
                else SubjectVMFeedbackPlasticityPhysicalCostConfig()
            ),
        )
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=regions,
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=2,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=4.0,
            max_age_ticks=4,
            temporal_basis_schema=(
                SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA if dual_basis else "single-exponential-scalar-v1"
            ),
            temporal_mix_clip=2.0 if dual_basis else 0.0,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=8.0,
            max_ingress_paths=4,
        ),
        feedback_plasticity=feedback_plasticity,
    )


def _storage(cfg: SubjectVMConfig) -> SubjectVMStorage:
    validate_subject_vm_config(cfg)
    storage = SubjectVMStorage(cfg, 1)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([11], dtype=np.uint64),
        np.asarray([101], dtype=np.uint64),
    )
    # Three generic expressed nodes, one historical edge. Node 1 routes feedback;
    # node 0 and the edge carry historical eligibility. No semantic role labels.
    storage.node_expressed[0, :3] = True
    storage.node_activation_phase[0, 0] = np.uint16(1)
    storage.node_bias[0, 0] = np.float32(1.0)
    storage.node_bias[0, 1] = np.float32(0.0)
    storage.node_bias[0, 2] = np.float32(0.5)
    storage.node_output_port[0, 0] = np.int16(0)
    storage.node_output_gate[0, 0] = np.float32(1.0)
    storage.node_feedback_port[0, 1] = np.int16(0)
    storage.node_feedback_gate[0, 1] = np.float32(1.0)
    storage.node_plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.node_eligibility_gate[0, 0] = np.float32(1.0)
    storage.node_eligibility_value[0, 0] = np.float32(1.0)
    storage.node_eligibility_age[0, 0] = np.uint16(0)
    storage.eligibility_last_tick[0] = np.int64(0)

    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(2)
    storage.edge_target[0, 0] = np.int32(0)
    storage.edge_forward_gate[0, 0] = np.float32(0.2)
    storage.edge_bandwidth[0, 0] = np.float32(8.0)
    storage.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK
    storage.plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.edge_eligibility_gate[0, 0] = np.float32(1.0)
    storage.eligibility_value[0, 0] = np.float32(0.5)
    storage.eligibility_age[0, 0] = np.uint16(0)
    storage.validate_internal()
    return storage


def _activate(storage: SubjectVMStorage, feedback: np.ndarray, *, tick: int = 1):
    return execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=tick,
        output_width=8,
        feedback_values=feedback,
        feedback_event_ids=np.asarray([17], dtype=np.uint64),
        feedback_event_ticks=np.asarray([0], dtype=np.int64),
    )



def test_modulation_readout_schema_preserves_legacy_identity_and_serializes_opt_in() -> None:
    cfg = _cfg(physical=False)
    legacy = strip_disabled_subject_vm_section({"subject_vm": asdict(cfg)})
    plasticity = legacy["subject_vm"]["feedback_plasticity"]
    assert "modulation_readout_schema" not in plasticity

    fact_causal = replace(
        cfg,
        feedback_plasticity=replace(
            cfg.feedback_plasticity,
            modulation_readout_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA
            ),
        ),
    )
    validate_subject_vm_config(fact_causal)
    serialized = strip_disabled_subject_vm_section(
        {"subject_vm": asdict(fact_causal)}
    )
    assert serialized["subject_vm"]["feedback_plasticity"][
        "modulation_readout_schema"
    ] == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA

    graph_owned = replace(
        cfg,
        feedback_plasticity=replace(
            cfg.feedback_plasticity,
            modulation_readout_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
            ),
        ),
    )
    validate_subject_vm_config(graph_owned)
    graph_owned_serialized = strip_disabled_subject_vm_section(
        {"subject_vm": asdict(graph_owned)}
    )
    assert graph_owned_serialized["subject_vm"]["feedback_plasticity"][
        "modulation_readout_schema"
    ] == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA

    explicit_legacy = replace(
        cfg,
        feedback_plasticity=replace(
            cfg.feedback_plasticity,
            modulation_readout_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA
            ),
        ),
    )
    assert strip_disabled_subject_vm_section(
        {"subject_vm": asdict(explicit_legacy)}
    ) == legacy

def test_selector_free_feedback_plasticity_uses_prior_eligibility_and_updates_all_live_carriers() -> None:
    cfg = _cfg()
    storage = _storage(cfg)
    width = subject_vm_feedback_event_width(cfg.feedback_ingress)
    feedback = np.zeros((1, width), dtype=np.float32)
    feedback[0, 0] = 1.0

    pre_bias = float(storage.node_bias[0, 0])
    pre_edge = float(storage.edge_forward_gate[0, 0])
    assert float(storage.node_learned_bias_delta[0, 0]) == 0.0
    assert float(storage.edge_learned_forward_gate_delta[0, 0]) == 0.0
    result = _activate(storage, feedback)

    # Current action was produced before the lifetime write.
    assert float(result.action_potentials[0, 0]) == pytest.approx(1.1)
    assert result.feedback_plasticity is not None
    batch = result.feedback_plasticity
    assert batch.feedback_routed.tolist() == [True]
    assert batch.updated_nodes.tolist() == [1]
    assert batch.updated_edges.tolist() == [1]
    # Genetic/structural parameters stay unchanged; lifetime learning is held in
    # non-inherited phenotype deltas.
    assert float(storage.node_bias[0, 0]) == pytest.approx(pre_bias)
    assert float(storage.edge_forward_gate[0, 0]) == pytest.approx(pre_edge)
    assert float(storage.node_learned_bias_delta[0, 0]) != pytest.approx(0.0)
    assert float(storage.edge_learned_forward_gate_delta[0, 0]) != pytest.approx(0.0)
    assert batch.cost_units.tolist() == [8]  # base 2 + 2 targets * 3
    assert batch.energy_cost.tolist() == pytest.approx([8.0e-5])


def test_current_tick_marks_cannot_self_select_into_same_feedback_update() -> None:
    cfg = _cfg()
    storage = _storage(cfg)
    storage.node_eligibility_value[0] = 0.0
    storage.eligibility_value[0] = 0.0
    width = subject_vm_feedback_event_width(cfg.feedback_ingress)
    feedback = np.zeros((1, width), dtype=np.float32)
    feedback[0, 0] = 1.0
    pre_bias = storage.node_bias.copy()
    pre_edge = storage.edge_forward_gate.copy()
    pre_bias_delta = storage.node_learned_bias_delta.copy()
    pre_edge_delta = storage.edge_learned_forward_gate_delta.copy()

    result = _activate(storage, feedback)
    assert result.feedback_plasticity is not None
    assert result.feedback_plasticity.updated_nodes.tolist() == [0]
    assert result.feedback_plasticity.updated_edges.tolist() == [0]
    # Activation created fresh local marks, but they are only eligible later.
    assert np.any(storage.node_eligibility_value[0] != 0.0)
    np.testing.assert_array_equal(storage.node_bias, pre_bias)
    np.testing.assert_array_equal(storage.edge_forward_gate, pre_edge)
    np.testing.assert_array_equal(storage.node_learned_bias_delta, pre_bias_delta)
    np.testing.assert_array_equal(storage.edge_learned_forward_gate_delta, pre_edge_delta)


def test_feedback_presence_without_graph_routing_cannot_trigger_plasticity() -> None:
    cfg = _cfg()
    storage = _storage(cfg)
    storage.node_feedback_gate[0, 1] = np.float32(0.0)
    width = subject_vm_feedback_event_width(cfg.feedback_ingress)
    feedback = np.zeros((1, width), dtype=np.float32)
    feedback[0, 0] = 1.0
    pre_bias = storage.node_bias.copy()
    pre_delta = storage.node_learned_bias_delta.copy()

    result = _activate(storage, feedback)
    assert result.feedback_plasticity is not None
    assert result.feedback_plasticity.feedback_routed.tolist() == [False]
    assert result.feedback_plasticity.total_updated_targets == 0
    np.testing.assert_array_equal(storage.node_bias, pre_bias)
    np.testing.assert_array_equal(storage.node_learned_bias_delta, pre_delta)


def test_raw_feedback_sign_is_not_used_as_direct_reward_sign() -> None:
    cfg = _cfg(physical=False)
    a = _storage(cfg)
    b = _storage(cfg)
    width = subject_vm_feedback_event_width(cfg.feedback_ingress)
    positive = np.zeros((1, width), dtype=np.float32)
    negative = np.zeros((1, width), dtype=np.float32)
    # Same routed coordinate. An unrelated opposite-sign coordinate is present
    # but has no graph path; it therefore cannot directly flip the update sign.
    positive[0, 0] = negative[0, 0] = 1.0
    positive[0, 1] = 1.0
    negative[0, 1] = -1.0

    _activate(a, positive)
    _activate(b, negative)
    assert float(a.node_bias[0, 0]) == pytest.approx(float(b.node_bias[0, 0]))
    assert float(a.edge_forward_gate[0, 0]) == pytest.approx(float(b.edge_forward_gate[0, 0]))
    assert float(a.node_learned_bias_delta[0, 0]) == pytest.approx(
        float(b.node_learned_bias_delta[0, 0])
    )
    assert float(a.edge_learned_forward_gate_delta[0, 0]) == pytest.approx(
        float(b.edge_learned_forward_gate_delta[0, 0])
    )


def test_feedback_plasticity_requires_feedback_and_eligibility_and_disabled_identity_is_exact() -> None:
    enabled = _cfg()
    validate_subject_vm_config(enabled)
    assert "reward" not in str(asdict(enabled.feedback_plasticity)).lower()
    disabled = _cfg(plasticity=False)
    validate_subject_vm_config(disabled)
    with pytest.raises(ValueError, match="requires feedback ingress"):
        validate_subject_vm_config(
            SubjectVMConfig(**{**disabled.__dict__, "feedback_ingress": SubjectVMFeedbackIngressConfig(), "feedback_plasticity": enabled.feedback_plasticity})
        )


def test_feedback_plasticity_participation_has_heritable_birth_variation_without_world_outcome_reads() -> None:
    cfg = _cfg(physical=False, evolution=True)
    validate_subject_vm_config(cfg)
    storage = SubjectVMStorage(cfg, 2)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([11], dtype=np.uint64),
        np.asarray([101], dtype=np.uint64),
    )
    storage.node_expressed[0, :3] = True
    storage.node_activation_phase[0, 0] = np.uint16(1)
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(2)
    storage.edge_target[0, 0] = np.int32(0)
    storage.edge_forward_gate[0, 0] = np.float32(0.2)
    storage.edge_bandwidth[0, 0] = np.float32(8.0)
    storage.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK
    # Parent has lifetime-acquired changes. These are phenotype state and must
    # not be copied to the child even though the learning participation genes are.
    storage.node_learned_bias_delta[0, 0] = np.float32(0.375)
    storage.edge_learned_forward_gate_delta[0, 0] = np.float32(-0.125)
    accounting = SubjectVMFeedbackPlasticityAccounting()
    inherit_birth_rows(
        storage,
        parent_rows=np.asarray([0], dtype=np.int32),
        child_rows=np.asarray([1], dtype=np.int32),
        child_entity_ids=np.asarray([12], dtype=np.uint64),
        child_subject_ids=np.asarray([102], dtype=np.uint64),
        feedback_ingress_accounting=SubjectVMFeedbackIngressAccounting(),
        feedback_plasticity_accounting=accounting,
    )
    assert accounting.inherited_births == 1
    assert accounting.mutated_births == 1
    assert accounting.node_eligibility_mutations == 1
    assert accounting.edge_eligibility_mutations == 1
    assert int(storage.node_plasticity_flags[1].max()) & int(LOCAL_ELIGIBILITY_FLAG)
    assert int(storage.plasticity_flags[1].max()) & int(LOCAL_ELIGIBILITY_FLAG)
    assert np.any(storage.node_eligibility_gate[1] != 0.0)
    assert np.any(storage.edge_eligibility_gate[1] != 0.0)
    # Dynamic eligibility state itself is not inherited.
    assert not np.any(storage.node_eligibility_value[1])
    assert not np.any(storage.eligibility_value[1])
    # Acquired parameter content is also reset at birth.
    assert not np.any(storage.node_learned_bias_delta[1])
    assert not np.any(storage.edge_learned_forward_gate_delta[1])


def test_feedback_plasticity_learned_deltas_checkpoint_but_do_not_backfill_legacy_v8() -> None:
    cfg = _cfg(physical=False)
    storage = _storage(cfg)
    storage.node_learned_bias_delta[0, 0] = np.float32(0.25)
    storage.edge_learned_forward_gate_delta[0, 0] = np.float32(-0.125)
    payload = storage.snapshot_state()
    restored = SubjectVMStorage.from_snapshot(cfg, 1, payload)
    np.testing.assert_array_equal(
        restored.node_learned_bias_delta, storage.node_learned_bias_delta
    )
    np.testing.assert_array_equal(
        restored.edge_learned_forward_gate_delta,
        storage.edge_learned_forward_gate_delta,
    )

    legacy = storage.snapshot_state()
    legacy["schema"] = STORAGE_SCHEMA_V8
    legacy["arrays"].pop("node_learned_bias_delta")
    legacy["arrays"].pop("edge_learned_forward_gate_delta")
    restored_legacy = SubjectVMStorage.from_snapshot(cfg, 1, legacy)
    assert not np.any(restored_legacy.node_learned_bias_delta)
    assert not np.any(restored_legacy.edge_learned_forward_gate_delta)


def test_lifetime_delta_changes_next_activation_without_mutating_inherited_base() -> None:
    cfg = _cfg(physical=False)
    storage = _storage(cfg)
    width = subject_vm_feedback_event_width(cfg.feedback_ingress)
    feedback = np.zeros((1, width), dtype=np.float32)
    feedback[0, 0] = 1.0
    base_bias = float(storage.node_bias[0, 0])
    first = _activate(storage, feedback, tick=1)
    learned = float(storage.node_learned_bias_delta[0, 0])
    assert learned != 0.0
    # Disable fresh feedback so the second probe reads the already learned
    # phenotype without another write.
    second = _activate(storage, np.zeros_like(feedback), tick=2)
    assert float(storage.node_bias[0, 0]) == pytest.approx(base_bias)
    assert float(second.action_potentials[0, 0]) != pytest.approx(
        float(first.action_potentials[0, 0])
    )



def _small_sim_config(subject_vm: SubjectVMConfig):
    cfg = load_config("configs/mvp_small.json")
    return replace(
        cfg,
        run=replace(
            cfg.run, ticks=3, metrics_period=100, checkpoint_period=100,
            full_checkpoint_enabled=False,
        ),
        world=replace(cfg.world, initial_entities=32, max_entities=64),
        subject_vm=subject_vm,
    )


def _express_sim_plastic_graph(sim: Simulation, row: int) -> None:
    storage = sim.subject_vm.storage
    assert storage is not None
    storage.node_expressed[row, :3] = True
    storage.node_activation_phase[row, 0] = np.uint16(1)
    storage.node_bias[row, 0] = np.float32(1.0)
    storage.node_bias[row, 2] = np.float32(0.5)
    storage.node_output_port[row, 0] = np.int16(0)
    storage.node_output_gate[row, 0] = np.float32(1.0)
    # Previous Action one-hot REST coordinate.
    storage.node_feedback_port[row, 1] = np.int16(0)
    storage.node_feedback_gate[row, 1] = np.float32(1.0)
    storage.node_plasticity_flags[row, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.node_eligibility_gate[row, 0] = np.float32(1.0)
    storage.edge_expressed[row, 0] = True
    storage.edge_source[row, 0] = np.int32(2)
    storage.edge_target[row, 0] = np.int32(0)
    storage.edge_forward_gate[row, 0] = np.float32(0.2)
    storage.edge_bandwidth[row, 0] = np.float32(8.0)
    storage.edge_phase_mask[row, 0] = ACTIVATION_PHASE_MASK
    storage.plasticity_flags[row, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.edge_eligibility_gate[row, 0] = np.float32(1.0)
    storage.validate_internal()


def test_feedback_plasticity_operation_cost_is_debited_by_ordinary_simulation(tmp_path: Path) -> None:
    paid = Simulation(_small_sim_config(_cfg(physical=True)), tmp_path / "paid", backend="cpu")
    free = Simulation(_small_sim_config(_cfg(physical=False)), tmp_path / "free", backend="cpu")
    row = int(np.flatnonzero(paid.entities.alive)[0])
    assert row == int(np.flatnonzero(free.entities.alive)[0])
    _express_sim_plastic_graph(paid, row)
    _express_sim_plastic_graph(free, row)

    # Tick 0 creates local eligibility and commits the first ordinary Action fact.
    paid.step(); free.step()
    np.testing.assert_array_equal(paid.entities.energy, free.entities.energy)
    action_id = int(paid.subject_vm.storage.feedback_action_id[row])
    assert action_id == int(free.subject_vm.storage.feedback_action_id[row])
    assert 0 <= action_id < 8
    paid.subject_vm.storage.node_feedback_port[row, 1] = np.int16(action_id)
    free.subject_vm.storage.node_feedback_port[row, 1] = np.int16(action_id)
    # Tick 1 routes prior Action feedback, applies the same plastic write in both
    # arms, then only the paid arm settles the operation cost into energy.
    paid.step(); free.step()
    pbatch = paid.subject_vm.last_feedback_plasticity_batch
    fbatch = free.subject_vm.last_feedback_plasticity_batch
    assert pbatch is not None and fbatch is not None
    assert int(pbatch.updated_nodes[0] + pbatch.updated_edges[0]) == int(
        fbatch.updated_nodes[0] + fbatch.updated_edges[0]
    )
    assert pbatch.cost_units[0] > 0
    expected = float(pbatch.energy_cost[0])
    assert float(free.entities.energy[row] - paid.entities.energy[row]) == pytest.approx(expected, abs=1e-7)


def test_dual_temporal_basis_separates_adjacent_marks_without_event_identity() -> None:
    cfg = _cfg(dual_basis=True)
    storage = _storage(cfg)
    # A signed mix is a hereditary carrier-local temporal readout, not an event selector.
    storage.node_eligibility_temporal_mix[0, 0] = np.float32(-1.0)
    storage.node_eligibility_value[0, 0] = np.float32(0.0)
    storage.node_eligibility_fast_value[0, 0] = np.float32(0.0)
    storage.node_eligibility_age[0, 0] = np.uint16(0)
    storage.eligibility_last_tick[0] = np.int64(0)

    from se.subject_vm.eligibility import advance_local_eligibility, mark_node_eligibility

    assert mark_node_eligibility(storage, row=0, node=0, local_activity=1.0)
    assert float(storage.node_eligibility_value[0, 0]) == pytest.approx(1.0)
    assert float(storage.node_eligibility_fast_value[0, 0]) == pytest.approx(1.0)
    advance_local_eligibility(storage, rows=np.asarray([0], dtype=np.int32), tick=1)
    # slow decay=.5, fast decay=.25.  Equal marks therefore acquire distinct time signatures.
    assert float(storage.node_eligibility_value[0, 0]) == pytest.approx(0.5)
    assert float(storage.node_eligibility_fast_value[0, 0]) == pytest.approx(0.25)
    older_effective = float(storage.node_eligibility_value[0, 0] - storage.node_eligibility_fast_value[0, 0])
    assert older_effective == pytest.approx(0.25)
    assert mark_node_eligibility(storage, row=0, node=0, local_activity=1.0)
    newer_effective = float(storage.node_eligibility_value[0, 0] - storage.node_eligibility_fast_value[0, 0])
    assert newer_effective == pytest.approx(0.25)
    # No phase/event/relation/action identity is stored by the basis.
    assert storage.node_eligibility_fast_value.shape == storage.node_eligibility_value.shape


def test_dual_temporal_basis_inherits_mix_but_not_dynamic_basis_state() -> None:
    cfg = _cfg(dual_basis=True, evolution=True)
    storage = SubjectVMStorage(cfg, 2)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([11], dtype=np.uint64),
        np.asarray([101], dtype=np.uint64),
    )
    storage.node_expressed[0, 0] = True
    storage.node_plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.node_eligibility_gate[0, 0] = np.float32(1.0)
    storage.node_eligibility_temporal_mix[0, 0] = np.float32(-0.75)
    storage.node_eligibility_value[0, 0] = np.float32(1.5)
    storage.node_eligibility_fast_value[0, 0] = np.float32(0.5)
    storage.eligibility_last_tick[0] = np.int64(3)
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = 0
    storage.edge_target[0, 0] = 0
    storage.edge_bandwidth[0, 0] = np.float32(1.0)
    storage.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK

    storage.inherit_structure(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        np.asarray([12], dtype=np.uint64),
        np.asarray([102], dtype=np.uint64),
    )
    assert float(storage.node_eligibility_temporal_mix[1, 0]) == pytest.approx(-0.75)
    assert not np.any(storage.node_eligibility_value[1])
    assert not np.any(storage.node_eligibility_fast_value[1])
    assert int(storage.eligibility_last_tick[1]) == -1


def test_v9_snapshot_restores_dual_basis_extensions_as_zero_for_compatibility() -> None:
    cfg = _cfg()
    storage = _storage(cfg)
    snapshot = storage.snapshot_state()
    snapshot["schema"] = "se-subject-vm-storage-v9"
    for name in (
        "node_eligibility_fast_value",
        "node_eligibility_temporal_mix",
        "eligibility_fast_value",
        "edge_eligibility_temporal_mix",
    ):
        snapshot["arrays"].pop(name)
    restored = SubjectVMStorage.from_snapshot(cfg, 1, snapshot)
    assert not np.any(restored.node_eligibility_fast_value)
    assert not np.any(restored.node_eligibility_temporal_mix)
    assert not np.any(restored.eligibility_fast_value)
    assert not np.any(restored.edge_eligibility_temporal_mix)


def test_dual_temporal_basis_snapshot_roundtrip_is_exact() -> None:
    cfg = _cfg(dual_basis=True)
    storage = _storage(cfg)
    storage.node_eligibility_value[0, 0] = np.float32(1.25)
    storage.node_eligibility_fast_value[0, 0] = np.float32(0.75)
    storage.node_eligibility_temporal_mix[0, 0] = np.float32(-0.625)
    storage.eligibility_value[0, 0] = np.float32(-1.5)
    storage.eligibility_fast_value[0, 0] = np.float32(-0.5)
    storage.edge_eligibility_temporal_mix[0, 0] = np.float32(0.875)
    restored = SubjectVMStorage.from_snapshot(cfg, 1, storage.snapshot_state())
    for name in (
        "node_eligibility_value",
        "node_eligibility_fast_value",
        "node_eligibility_temporal_mix",
        "eligibility_value",
        "eligibility_fast_value",
        "edge_eligibility_temporal_mix",
    ):
        np.testing.assert_array_equal(getattr(restored, name), getattr(storage, name))


def test_graph_owned_modulation_gate_excludes_zero_gated_fact_descendants() -> None:
    base = _cfg(physical=False)
    cfg = replace(
        base,
        feedback_plasticity=replace(
            base.feedback_plasticity,
            modulation_readout_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
            ),
        ),
    )

    def once(*, descendant_gate: float):
        storage = _storage(cfg)
        storage.node_feedback_port[0, 1] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
        storage.node_feedback_gate[0, 1] = np.float32(4.0)
        storage.node_activation_phase[0, 1] = np.uint16(0)
        storage.node_activation_phase[0, 2] = np.uint16(1)
        storage.node_bias[0, 2] = np.float32(0.0)
        storage.edge_delay[0, 0] = np.uint16(1)
        storage.node_modulation_gate[0, 1] = np.float32(1.0)
        storage.node_modulation_gate[0, 2] = np.float32(descendant_gate)
        storage.edge_expressed[0, 1] = True
        storage.edge_source[0, 1] = np.int32(1)
        storage.edge_target[0, 1] = np.int32(2)
        storage.edge_forward_gate[0, 1] = np.float32(-1.0)
        storage.edge_delay[0, 1] = np.uint16(0)
        storage.edge_bandwidth[0, 1] = np.float32(8.0)
        storage.edge_phase_mask[0, 1] = ACTIVATION_PHASE_MASK
        storage.validate_internal()
        width = subject_vm_feedback_event_width(cfg.feedback_ingress)
        feedback = np.zeros((1, width), dtype=np.float32)
        feedback[0, SUBJECT_VM_FEEDBACK_ACTION_WIDTH] = np.float32(1.0)
        result = _activate(storage, feedback)
        assert result.feedback_plasticity is not None
        return result.feedback_plasticity

    unowned = once(descendant_gate=0.0)
    coowned = once(descendant_gate=1.0)
    assert unowned.feedback_routed.tolist() == [True]
    assert float(unowned.modulation[0]) == pytest.approx(4.0)
    assert float(coowned.modulation[0]) == pytest.approx(0.0)
    assert int(unowned.updated_edges[0]) == 1
    assert int(coowned.updated_edges[0]) == 0
