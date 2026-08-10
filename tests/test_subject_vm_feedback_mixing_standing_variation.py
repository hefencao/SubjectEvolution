from __future__ import annotations

from pathlib import Path

import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_feedback_mixing_standing_variation import (
    Parameters,
    _subject_vm_config,
    feedback_relation_motifs,
    prime_role_free_mixing_standing_variation,
    verify_target,
)
from se.subject_vm import SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SubjectVMRuntime


TARGET = Path("protocols/targets/subject_vm_feedback_mixing_standing_variation_v1.json")


def _runtime(seed: int = 619543988) -> tuple[SubjectVMRuntime, np.ndarray]:
    p = Parameters()
    cfg = _subject_vm_config(p, feedback_mutate=False)
    rows = np.arange(8, dtype=np.int32)
    ids = np.arange(1, 9, dtype=np.uint64) + np.uint64(seed * 100000)
    runtime = SubjectVMRuntime.initialize(cfg, entity_capacity=16, active_rows=rows, entity_ids=np.pad(ids, (0, 8)), subject_ids=np.pad(ids + np.uint64(1000000), (0, 8)))
    prime_role_free_mixing_standing_variation(runtime, rows, seed=seed)
    return runtime, rows


def test_target_is_frozen_no_selection_standing_variation() -> None:
    result = verify_target(TARGET)
    assert result["verified"] is True
    assert result["seeds"] == [619543988, 915933161, 1444090020]


def test_bootstrap_is_zero_contribution_balanced_and_role_free() -> None:
    runtime, rows = _runtime()
    storage = runtime.storage
    assert storage is not None
    assert np.all(np.sum(storage.node_expressed[rows], axis=1) == 8)
    assert np.all(np.sum(storage.edge_expressed[rows], axis=1) == 8)
    assert np.all(storage.node_feedback_port[rows] == -1)
    assert np.all(storage.node_input_port[rows] == -1)
    assert np.all(storage.node_recall_port[rows] == -1)
    assert np.all(storage.node_signal_port[rows] == -1)
    assert np.all(storage.node_target_port[rows] == -1)
    for row in rows.tolist():
        assert sorted(int(v) for v in storage.node_output_port[row].tolist()) == list(range(8))
    result = runtime.activate(rows=rows, input_values=np.zeros((rows.size, 16), dtype=np.float32), tick=0, output_width=8)
    assert np.array_equal(result.action_potentials, np.zeros_like(result.action_potentials))


def test_bootstrap_topology_can_mix_action_and_fact_families_without_encoding_coordinates() -> None:
    runtime, rows = _runtime()
    storage = runtime.storage
    assert storage is not None
    row = int(rows[0])
    storage.node_feedback_port[row, 0] = np.int16(0)
    storage.node_feedback_gate[row, 0] = np.float32(1.0)
    storage.node_feedback_port[row, 4] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    storage.node_feedback_gate[row, 4] = np.float32(1.0)
    motifs = feedback_relation_motifs(runtime, np.asarray([row], dtype=np.int32))
    assert motifs["subjects_with_action_feedback_path"] == 1
    assert motifs["subjects_with_fact_feedback_path"] == 1
    assert motifs["subjects_with_joint_action_fact_readout_ancestry"] == 1
    assert motifs["joint_action_fact_output_count"] == 8
