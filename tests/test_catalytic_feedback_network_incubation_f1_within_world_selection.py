from dataclasses import replace
from pathlib import Path

import numpy as np

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _formal_cfg
from se.experiments import catalytic_feedback_network_incubation_f1_within_world_selection as sw
from se.runtime.sim import Simulation


def _parameters(cycles: int = 8) -> Parameters:
    p = replace(
        Parameters(),
        cycles=cycles,
        founders=64,
        max_entities=192,
        objects_per_cycle=32,
        material_per_channel_per_object=0.0125,
        experience_density_multiplier=2,
    )
    p.validate()
    return p


def _simulation(tmp_path: Path, seed: int = sw.DEVELOPMENT_SEEDS[0]) -> tuple[Simulation, Parameters]:
    p = _parameters()
    sim = Simulation(_formal_cfg(seed=seed, p=p), tmp_path / "runtime", backend="cpu")
    return sim, p


def test_exact_matched_founders_are_balanced_and_subject_vm_dynamic_state_is_zero(tmp_path: Path) -> None:
    sim, p = _simulation(tmp_path)
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    audit, lineage_to_cohort, pairs = sw._pair_founders(sim, rows, seed=sw.DEVELOPMENT_SEEDS[0], p=p)

    assert audit["pairs"] == 32
    assert audit["intact_lineages"] == 32
    assert audit["write_cut_lineages"] == 32
    assert audit["entity_state_exact_within_pair"] is True
    assert audit["subject_vm_structure_exact_within_pair"] is True
    assert audit["subject_vm_dynamic_state_zero"] is True
    assert audit["static_policy_shortcut_nonzero_gene_count"] == 0
    assert len(lineage_to_cohort) == 64
    assert all({pair["donor_cohort"], pair["mate_cohort"]} == set(sw.COHORTS) for pair in pairs)


def test_cut_clear_mutates_authoritative_storage_and_preserves_intact_rows(tmp_path: Path) -> None:
    sim, p = _simulation(tmp_path)
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    _, lineage_to_cohort, _ = sw._pair_founders(sim, rows, seed=sw.DEVELOPMENT_SEEDS[0], p=p)
    intact = sw._rows_for_cohort(sim, lineage_to_cohort, sw.COHORTS[0])
    cut = sw._rows_for_cohort(sim, lineage_to_cohort, sw.COHORTS[1])
    storage = sim.subject_vm.storage
    assert storage is not None

    storage.node_learned_bias_delta[intact[0], 0] = np.float32(0.25)
    storage.edge_learned_forward_gate_delta[intact[0], 0] = np.float32(-0.125)
    storage.node_learned_bias_delta[cut[0], 0] = np.float32(0.5)
    storage.edge_learned_forward_gate_delta[cut[0], 0] = np.float32(-0.25)

    result = sw._clear_cut_acquired_write(sim, lineage_to_cohort)

    assert result["reverted_l1"] == 0.75
    assert result["post_clear_max_abs"] == 0.0
    assert storage.node_learned_bias_delta[cut[0], 0] == 0.0
    assert storage.edge_learned_forward_gate_delta[cut[0], 0] == 0.0
    assert storage.node_learned_bias_delta[intact[0], 0] == np.float32(0.25)
    assert storage.edge_learned_forward_gate_delta[intact[0], 0] == np.float32(-0.125)


def test_small_shared_world_run_exercises_both_treatments(tmp_path: Path) -> None:
    result = sw._run_world(
        seed=sw.DEVELOPMENT_SEEDS[0],
        output_root=tmp_path / "world",
        p=_parameters(),
    )
    assert all(result["hard_mechanism_gate"].values())
    assert result["initial_cohorts"]["intact"]["alive"] == 32
    assert result["initial_cohorts"]["write-cut"]["alive"] == 32
    assert result["treatment_audit"]["cut_clear_reverted_l1"] > 0.0
    assert result["treatment_audit"]["cut_final_acquired_l1"] == 0.0
    assert result["treatment_audit"]["intact_plasticity_cost_units"] > 0
    assert result["treatment_audit"]["write_cut_plasticity_cost_units"] > 0
    assert result["treatment_audit"]["intact_policy_marked_causal_edges"] > 0
    assert result["treatment_audit"]["write_cut_policy_marked_causal_edges"] > 0


def test_cycle_boundary_checkpoint_resume_is_exact(tmp_path: Path) -> None:
    p = _parameters(cycles=16)
    identity = {"target_sha256": "test-target", "source_execution_sha256": "test-source"}
    progress = tmp_path / "progress.json"
    first = sw._run_world(
        seed=sw.DEVELOPMENT_SEEDS[0],
        output_root=tmp_path / "first",
        p=p,
        progress_path=progress,
        progress_identity=identity,
        checkpoint_interval_cycles=8,
    )
    resumed = sw._run_world(
        seed=sw.DEVELOPMENT_SEEDS[0],
        output_root=tmp_path / "resumed",
        p=p,
        progress_path=progress,
        progress_identity=identity,
        checkpoint_interval_cycles=8,
    )
    for key in (
        "selection_contrast",
        "pair_outcomes",
        "role_schedule_fingerprint",
        "cohort_accounting",
        "final_cohorts",
    ):
        assert resumed[key] == first[key]
