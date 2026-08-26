"""SUBJECT-NN-E4 deterministic mechanism tests for settlement credit binding."""
from __future__ import annotations

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    SubjectVMActionCandidateBatch,
    SubjectVMSettlementFact,
    bind_settlement_to_emission,
    settlement_sign_vs_residual,
)
from se.subject_vm.emission_credit import build_emission_credit_snapshot


def _candidates():
    return SubjectVMActionCandidateBatch(
        schema="se-subject-vm-action-candidate-v1",
        rows=np.asarray([0, 1], dtype=np.int32),
        action_ids=np.asarray([6, 6], dtype=np.int16),
        entity_reference_slots=np.asarray([1, 2], dtype=np.int16),
        argument_coordinates=np.asarray([[0], [0]], dtype=np.int16),
        cognition_ordinals=np.ones(2, dtype=np.int32),
    )


def _settlement(**kw):
    fields = dict(row=0, target_entity_id=201, argument_coordinate=0, signed_delta=0.4)
    fields.update(kw)
    return SubjectVMSettlementFact(**fields)


def test_match_both_directions() -> None:
    cands = _candidates()
    entity_ids = np.asarray([201, 301], dtype=np.uint64)
    residuals = np.asarray([-0.3, 0.7], dtype=np.float32)

    contradict = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(signed_delta=+0.4),
        row_world_entity_ids=entity_ids,
        emitted_residuals=residuals,
    )
    assert contradict.matched_index == 0 and contradict.score == -1.0

    consistent = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(signed_delta=-0.4),
        row_world_entity_ids=entity_ids,
        emitted_residuals=residuals,
    )
    assert consistent.matched_index == 0 and consistent.score == 1.0


def test_no_match_reasons_and_zero_write_intent() -> None:
    cands = _candidates()
    entity_ids = np.asarray([201, 301], dtype=np.uint64)
    residuals = np.asarray([-0.3, 0.0], dtype=np.float32)  # entry1 residual not comparable

    wrong_entity = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(target_entity_id=999),
        row_world_entity_ids=entity_ids,
        emitted_residuals=residuals,
    )
    assert wrong_entity.reason == "no_matching_emission" and wrong_entity.matched_index == -1

    with pytest.raises(ValueError, match="non-zero finite delta"):
        _settlement(signed_delta=0.0)

    non_comparable = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(target_entity_id=301, argument_coordinate=5, signed_delta=0.2),
        row_world_entity_ids=entity_ids,
        emitted_residuals=residuals,
    )
    assert non_comparable.reason == "no_matching_emission" and non_comparable.matched_index == -1


def test_ambiguous_multi_match_fails_closed() -> None:
    cands = SubjectVMActionCandidateBatch(
        schema="se-subject-vm-action-candidate-v1",
        rows=np.asarray([0, 0], dtype=np.int32),
        action_ids=np.asarray([6, 6], dtype=np.int16),
        entity_reference_slots=np.asarray([1, 1], dtype=np.int16),
        argument_coordinates=np.asarray([[0], [0]], dtype=np.int16),
        cognition_ordinals=np.ones(2, dtype=np.int32),
    )
    result = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(),
        row_world_entity_ids=np.asarray([201, 201], dtype=np.uint64),
        emitted_residuals=np.asarray([-0.3, 0.3], dtype=np.float32),
    )
    assert result.reason == "ambiguous_binding_matches" and result.matched_index == -1


def test_reciprocal_recoding_flips_evidence_with_objective_sign() -> None:
    cands = _candidates()
    entity_ids = np.asarray([201, 301], dtype=np.uint64)
    # Reciprocal recoding swaps the objective supply/demand roles: the same
    # settled delta magnitude flips sign, and the evidence follows the sign.
    residuals = np.asarray([-0.3, 0.7], dtype=np.float32)
    a = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(signed_delta=+0.4),
        row_world_entity_ids=entity_ids,
        emitted_residuals=residuals,
    )
    b = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(signed_delta=-0.4),
        row_world_entity_ids=entity_ids,
        emitted_residuals=residuals,
    )
    assert a.score == -b.score


def test_end_to_end_write_through_snapshot_support() -> None:
    rows = np.asarray([0], dtype=np.int32)
    before_node = np.zeros((2, 4), dtype=np.float32)
    after_node = before_node.copy()
    after_node[0, 2] = 0.5  # net support on node 2 of row 0
    snapshots = build_emission_credit_snapshot(
        tick=3,
        rows=rows,
        cognition_ordinals=np.ones(1, dtype=np.int32),
        before_node_eligibility=before_node,
        after_node_eligibility=after_node,
        before_node_eligibility_fast=before_node.copy(),
        after_node_eligibility_fast=after_node.copy(),
        before_edge_eligibility_gate=np.zeros((2, 2), dtype=np.float32),
        after_edge_eligibility_gate=np.zeros((2, 2), dtype=np.float32),
        structural_token_ports_rows=[[9]],
        row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    )

    storage_node = np.zeros((2, 4), dtype=np.float32)
    from se.subject_vm import apply_matched_settlement_credit

    storage_node_fast = np.zeros((2, 4), dtype=np.float32)

    class _Storage:  # minimal carrier view for apply
        node_eligibility_value = storage_node
        node_eligibility_fast_value = storage_node_fast

        class cfg:  # apply_emission_credit enforces the eligibility clip contract
            class eligibility:
                clip = 8.0

    cands = _candidates()
    result = bind_settlement_to_emission(
        candidates=cands,
        settlement=_settlement(signed_delta=-0.4),
        row_world_entity_ids=np.asarray([201, 301], dtype=np.uint64),
        emitted_residuals=np.asarray([-0.3, 0.7], dtype=np.float32),
    )
    apply_matched_settlement_credit(
        _Storage(),
        snapshots=snapshots,
        candidates=cands,
        result=result,
        emitted_residuals=np.asarray([-0.3, 0.7], dtype=np.float32),
        settled_signed_delta=-0.4,
    )
    # score +1 distributed on captured net support only (row0 node2)
    assert storage_node[0, 2] == pytest.approx(0.5)
    assert storage_node_fast[0, 2] == pytest.approx(0.5)
    assert storage_node.sum() == pytest.approx(0.5)


def test_invalid_settlement_fact_rejected() -> None:
    with pytest.raises(ValueError):
        SubjectVMSettlementFact(row=-1, target_entity_id=0, argument_coordinate=-1, signed_delta=0.0)
