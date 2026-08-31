from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

import contract as C
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG


class TinyStorage(SimpleNamespace):
    pass


def tiny_storage(*, nodes: int = 4, edges: int = 3) -> TinyStorage:
    s = TinyStorage()
    s.node_capacity = nodes
    s.edge_capacity = edges
    s.node_expressed = np.zeros((1, nodes), dtype=bool)
    s.node_activation_phase = np.arange(nodes, dtype=np.uint16)[None, :]
    s.node_output_port = np.full((1, nodes), -1, dtype=np.int16)
    s.node_output_gate = np.zeros((1, nodes), dtype=np.float32)
    s.node_plasticity_flags = np.zeros((1, nodes), dtype=np.uint8)
    s.node_eligibility_gate = np.zeros((1, nodes), dtype=np.float32)
    s.edge_expressed = np.zeros((1, edges), dtype=bool)
    s.edge_source = np.full((1, edges), -1, dtype=np.int32)
    s.edge_target = np.full((1, edges), -1, dtype=np.int32)
    s.edge_forward_gate = np.zeros((1, edges), dtype=np.float32)
    s.edge_delay = np.zeros((1, edges), dtype=np.uint16)
    s.edge_bandwidth = np.zeros((1, edges), dtype=np.float32)
    s.edge_phase_mask = np.zeros((1, edges), dtype=np.uint8)
    s.edge_eligibility_gate = np.zeros((1, edges), dtype=np.float32)
    s.plasticity_flags = np.zeros((1, edges), dtype=np.uint8)
    return s


def express_node(s: TinyStorage, node: int, *, output: int | None = None, eligible: bool = False) -> None:
    s.node_expressed[0, node] = True
    if output is not None:
        s.node_output_port[0, node] = np.int16(output)
        s.node_output_gate[0, node] = np.float32(1.0)
    if eligible:
        s.node_plasticity_flags[0, node] = LOCAL_ELIGIBILITY_FLAG
        s.node_eligibility_gate[0, node] = np.float32(1.0)


def express_edge(
    s: TinyStorage,
    edge: int,
    source: int,
    target: int,
    *,
    gate: float = 1.0,
    delay: int = 0,
    eligible: bool = False,
) -> None:
    s.edge_expressed[0, edge] = True
    s.edge_source[0, edge] = np.int32(source)
    s.edge_target[0, edge] = np.int32(target)
    s.edge_forward_gate[0, edge] = np.float32(gate)
    s.edge_delay[0, edge] = np.uint16(delay)
    s.edge_bandwidth[0, edge] = np.float32(10.0)
    s.edge_phase_mask[0, edge] = ACTIVATION_PHASE_MASK
    if eligible:
        s.plasticity_flags[0, edge] = LOCAL_ELIGIBILITY_FLAG
        s.edge_eligibility_gate[0, edge] = np.float32(1.0)


def test_direct_eligible_output_node_has_static_overlap() -> None:
    s = tiny_storage()
    express_node(s, 0, output=2, eligible=True)
    rec = C.sampled_policy_causal_overlap_record(s, 0)
    assert rec["sampled_policy_causal_overlap_potential"] is True
    assert rec["local_eligible_policy_causal_node_count"] == 1
    assert rec["local_eligible_policy_causal_edge_count"] == 0


def test_disconnected_eligible_node_is_not_overlap() -> None:
    s = tiny_storage()
    express_node(s, 0, eligible=True)
    express_node(s, 3, output=2)
    rec = C.sampled_policy_causal_overlap_record(s, 0)
    assert rec["sampled_policy_causal_overlap_potential"] is False
    assert rec["policy_causal_reachable_node_count"] == 1


def test_node_bias_ancestry_requires_zero_delay_nonzero_inherited_gate() -> None:
    s = tiny_storage()
    express_node(s, 0, eligible=True)
    express_node(s, 1)
    express_node(s, 2, output=1)
    express_edge(s, 0, 0, 1, gate=1.0, delay=0)
    express_edge(s, 1, 1, 2, gate=1.0, delay=0)
    assert C.sampled_policy_causal_overlap_record(s, 0)["sampled_policy_causal_overlap_potential"] is True
    s.edge_delay[0, 0] = np.uint16(1)
    assert C.sampled_policy_causal_overlap_record(s, 0)["sampled_policy_causal_overlap_potential"] is False
    s.edge_delay[0, 0] = np.uint16(0)
    s.edge_forward_gate[0, 0] = np.float32(0.0)
    assert C.sampled_policy_causal_overlap_record(s, 0)["sampled_policy_causal_overlap_potential"] is False


def test_eligible_edge_gate_can_overlap_with_zero_inherited_gate_and_delay() -> None:
    s = tiny_storage()
    express_node(s, 0)
    express_node(s, 2, output=0)
    express_edge(s, 0, 0, 2, gate=0.0, delay=1, eligible=True)
    rec = C.sampled_policy_causal_overlap_record(s, 0)
    assert rec["sampled_policy_causal_overlap_potential"] is True
    assert rec["local_eligible_policy_causal_edge_count"] == 1
    # This is the edge-forward-gate parameter's own derivative; the delayed
    # source does not create same-tick node-bias ancestry upstream of source.
    assert rec["policy_causal_reachable_node_count"] == 1


def test_inactive_or_zero_bandwidth_eligible_edge_is_not_overlap() -> None:
    s = tiny_storage()
    express_node(s, 0)
    express_node(s, 2, output=0)
    express_edge(s, 0, 0, 2, eligible=True)
    s.edge_phase_mask[0, 0] = np.uint8(0)
    assert C.sampled_policy_causal_overlap_record(s, 0)["sampled_policy_causal_overlap_potential"] is False
    s.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK
    s.edge_bandwidth[0, 0] = np.float32(0.0)
    assert C.sampled_policy_causal_overlap_record(s, 0)["sampled_policy_causal_overlap_potential"] is False


def test_historical_selected_counts_reproduce_source_review() -> None:
    audit = C.historical_selected_audit()
    assert {p: audit["V3"][p]["v1_positive"] for p in ("P1", "P2")} == {"P1": 24, "P2": 24}
    assert {p: audit["V3"][p]["v2_positive"] for p in ("P1", "P2")} == {"P1": 18, "P2": 17}
    assert {p: audit["V3"][p]["disconnected"] for p in ("P1", "P2")} == {"P1": 6, "P2": 7}
    assert {p: audit["V4"][p]["v2_positive"] for p in ("P1", "P2")} == {"P1": 18, "P2": 18}
    assert {p: audit["V4"][p]["disconnected"] for p in ("P1", "P2")} == {"P1": 6, "P2": 6}


def test_fresh_329_fixed_pool_supply_is_sufficient_without_widening() -> None:
    assert C.FRESH_FAMILY == "329xxx"
    assert C.FRESH_STRUCTURE_CANDIDATE_SEEDS["P1"] == tuple(range(329101, 329125))
    assert C.FRESH_STRUCTURE_CANDIDATE_SEEDS["P2"] == tuple(range(329125, 329149))
    audit = C.fresh_supply_audit()
    assert audit["P1"]["v1_positive"] == 52
    assert audit["P1"]["v2_positive"] == 42
    assert audit["P2"]["v1_positive"] == 44
    assert audit["P2"]["v2_positive"] == 30
    assert audit["P1"]["first24_available"] is True and audit["P1"]["first24_unique"] is True
    assert audit["P2"]["first24_available"] is True and audit["P2"]["first24_unique"] is True
    assert audit["P1"]["first24_descriptor_sha256"] == "e783a61ee58ab7337d06e4b0a11848db7b06d3ed3644b88bd1b7d6b202a25b63"
    assert audit["P2"]["first24_descriptor_sha256"] == "2ab987532b4a630408aaa38be37ca66276037e8ea74072eaf3b28006a0a76863"


def test_v2_record_is_structural_only_and_preserves_v1_separately() -> None:
    runtime = C._candidate_runtime(329101)
    storage = runtime.storage
    assert storage is not None
    checked = 0
    for row in range(C.INITIAL_ENTITIES):
        v1 = C.V1.static_affordance_record(storage, row)
        v2 = C.static_affordance_v2_record(storage, row)
        assert v2["schema"] == C.STATIC_AFFORDANCE_SCHEMA_V2
        assert v2["historical_schema"] == C.STATIC_AFFORDANCE_SCHEMA_V1
        assert v2["structural_arrays_only"] is True
        assert v2["world_or_fitness_outcome_used"] is False
        assert v2["static_policy_learning_affordance_v1"] is bool(v1["static_policy_learning_affordance"])
        checked += 1
    assert checked == C.INITIAL_ENTITIES


def test_study_sources_do_not_instantiate_or_step_simulation() -> None:
    for name in ("contract.py", "run_audit.py"):
        text = (C.STUDY / name).read_text()
        assert "Simulation(" not in text
        assert ".step(" not in text
    target_path = C.STUDY / "target.json"
    if target_path.exists():
        import json
        C.verify_target(json.loads(target_path.read_text()))


def test_target_source_paths_exist_before_freeze() -> None:
    assert len(C.target_source_paths()) == len(set(C.target_source_paths()))
    for relative in C.target_source_paths():
        assert (C.PROJECT / relative).exists(), relative
