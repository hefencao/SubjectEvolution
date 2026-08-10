from __future__ import annotations

from pathlib import Path
import json

import numpy as np

from se.experiments.subject_vm_feedback_mixing_interaction_selection import (
    ARMS,
    MIXING_STUDY_SHA,
    Parameters,
    _base_config,
    _derived_seeds,
    _endpoint_rows,
    _prepare_source,
    _subject_vm_config,
    verify_target,
)
from se.runtime.sim import Simulation


TARGET = Path("protocols/targets/subject_vm_feedback_mixing_interaction_selection_v1.json")
TURNOVER = Path("studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json")
SUBJECT_BASE = Path("configs/mvp_small.json")


def test_fbm1_target_and_seed_derivation_are_frozen() -> None:
    p = Parameters(); p.validate()
    assert p.seeds == _derived_seeds()
    assert len(set(p.seeds)) == 8
    assert len(MIXING_STUDY_SHA) == 64
    result = verify_target(TARGET)
    assert result["passed"] is True
    assert all(result["checks"].values())
    assert ARMS == ("intact-feedback-correspondence", "shuffled-consequence-correspondence")


def test_fbm1_source_and_branch_config_keep_topology_fixed() -> None:
    p = Parameters()
    source = _subject_vm_config(p, feedback_mutate=False, physical=False)
    branch = _subject_vm_config(p, feedback_mutate=True, physical=True)

    assert source.topology_evolution.enabled is True
    assert source.topology_evolution.mutation_probability == 0.0
    assert source.topology_evolution.physical_cost.enabled is False
    assert source.feedback_ingress.evolution.mutation_probability == 0.0
    assert source.feedback_ingress.physical_cost.enabled is False

    assert branch.topology_evolution.enabled is True
    assert branch.topology_evolution.mutation_probability == 0.0
    assert branch.topology_evolution.physical_cost.enabled is True
    assert branch.feedback_ingress.evolution.mutation_probability == 0.55
    assert branch.feedback_ingress.evolution.port_mutation_probability == 0.50
    assert branch.feedback_ingress.evolution.gate_mutation_probability == 0.50
    assert branch.feedback_ingress.physical_cost.enabled is True


def test_fbm1_shared_source_is_zero_feedback_and_behavior_neutral(tmp_path: Path) -> None:
    p = Parameters()
    merged = tmp_path / "merged.json"
    base = _base_config(TURNOVER, SUBJECT_BASE, merged, p)
    source = _prepare_source(base, seed=p.seeds[0], output=tmp_path / "seed", p=p)
    assert all(source["source_neutrality"].values())
    assert source["scaffold"]["founder_feedback_paths_total"] == 0
    assert source["scaffold"]["founder_generic_input_paths_total"] == 0
    assert source["scaffold"]["expressed_nodes_per_founder"] == 8
    assert source["scaffold"]["expressed_edges_per_founder"] == 8


def test_fbm1_endpoint_sampling_depends_only_on_entity_identity(tmp_path: Path) -> None:
    p = Parameters()
    merged = tmp_path / "merged.json"
    base = _base_config(TURNOVER, SUBJECT_BASE, merged, p)
    cfg = base
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    rows1 = _endpoint_rows(sim, seed=p.seeds[0], count=32)
    chosen_ids = sim.entities.entity_id[rows1].copy()

    # Alter feedback structure and mutable node state without changing entity IDs;
    # the endpoint sample must remain exactly the same.
    storage = sim.subject_vm.storage
    assert storage is not None
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    storage.node_state[alive] = np.float32(3.0)
    storage.node_feedback_gate[alive] = np.float32(1.25)
    rows2 = _endpoint_rows(sim, seed=p.seeds[0], count=32)
    assert np.array_equal(sim.entities.entity_id[rows2], chosen_ids)


def test_fbm1_verify_target_rejects_scientific_parameter_drift(tmp_path: Path) -> None:
    payload = json.loads(TARGET.read_text(encoding="utf-8"))
    payload["chronic_structure"]["feedback_mutation_probability"] = 0.56
    drifted = tmp_path / "drifted.json"
    drifted.write_text(json.dumps(payload), encoding="utf-8")
    result = verify_target(drifted)
    assert result["passed"] is False
    assert result["checks"]["feedback_mutation_probability"] is False
