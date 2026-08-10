from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import json

import numpy as np

from se.experiments.subject_vm_feedback_mixing_interaction_selection import (
    ARMS,
    MIXING_STUDY_SHA,
    STUDY_SCHEMA,
    Parameters,
    _canonical_sha256,
    _physical_cost_contract_audit,
    _base_config,
    _derived_seeds,
    _endpoint_rows,
    _prepare_source,
    _subject_vm_config,
    reassess_existing_report,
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


def test_fbm1_physical_cost_contract_uses_integer_quantization_not_float_epsilon() -> None:
    p = Parameters()
    units = 65_074_200
    expected = units * p.energy_per_cost_unit
    audit = _physical_cost_contract_audit(
        cost_units=units,
        physical_energy=expected - 5.5e-12,
        energy_per_cost_unit=p.energy_per_cost_unit,
        require_positive_units=True,
    )
    assert audit["contract_exact"] is True
    assert audit["canonicalized_cost_units"] == units
    assert abs(audit["binary_roundoff_energy"]) > 1.0e-12

    wrong = _physical_cost_contract_audit(
        cost_units=units,
        physical_energy=expected + 0.51 * p.energy_per_cost_unit,
        energy_per_cost_unit=p.energy_per_cost_unit,
        require_positive_units=True,
    )
    assert wrong["contract_exact"] is False
    assert wrong["canonicalized_cost_units"] == units + 1


def test_fbm1_reassess_existing_corrects_validity_without_rescuing_science(tmp_path: Path) -> None:
    p = Parameters()
    records = []
    for index, seed in enumerate(p.seeds):
        positive = index < 5
        intact_nondegenerate = index < 6
        intact_rms = 2.0e-8 if intact_nondegenerate else 5.0e-9
        shuffled_rms = 1.0e-8 if positive else 3.0e-8
        intact_fraction = 2.0e-6 if positive else 1.0e-6
        shuffled_fraction = 1.0e-6 if positive else 2.0e-6
        arms = {}
        for arm, rms, fraction in (
            (ARMS[0], intact_rms, intact_fraction),
            (ARMS[1], shuffled_rms, shuffled_fraction),
        ):
            topology_units = 1_000_000 + index
            feedback_units = 2_000 + index
            arms[arm] = {
                "valid": False,
                "physical_cost_contract_exact": False,
                "source_health_480_ready": True,
                "minimum_alive_met": True,
                "feedback_mutation_and_birth_turnover_exposed": True,
                "topology_mutation_absent": True,
                "topology_scaffold_exact": True,
                "manipulation_exact": True,
                "topology_accounting_delta": {
                    "maintenance_cost_units": topology_units,
                    "birth_mutation_cost_units": 0,
                    "physical_energy": topology_units * p.energy_per_cost_unit + 4.0e-12,
                },
                "feedback_accounting_delta": {
                    "activated_rows": 1000,
                    "selected_feedback_rows": 990,
                    "active_path_units": 700,
                    "counted_cost_units": feedback_units,
                    "physical_energy": feedback_units * p.energy_per_cost_unit + 2.0e-14,
                },
                "checkpoint_records": [
                    {
                        "tick": tick,
                        "alive": 2048 if tick == p.branch_ticks else 128 + tick // 2,
                        "subjects_with_action_feedback_fraction": 0.25,
                        "subjects_with_fact_feedback_fraction": 0.5,
                        "active_feedback_paths_total": 1500,
                    }
                    for tick in p.checkpoints
                ],
                "endpoint_structure_probe": {
                    "mean_action_conditioned_interaction_rms": rms,
                    "mean_interaction_fraction": fraction,
                    "subjects_above_nondegenerate_interaction_floor": 4 if rms > p.probe_nondegenerate_interaction_rms else 0,
                    "cut_controls_exact": True,
                },
            }
        records.append(
            {
                "seed": int(seed),
                "seed_valid": False,
                "arms": arms,
            }
        )
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": "0.193.0",
        "parameters": json.loads(json.dumps(asdict(p))),
        "arms": list(ARMS),
        "seed_records": records,
        "valid_source_count": 2,
        "positive_endpoint_interaction_rms_source_count": 2,
        "positive_endpoint_interaction_fraction_source_count": 2,
        "intact_nondegenerate_interaction_source_count": 2,
        "qualified": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    report_path = tmp_path / "study_report.json"
    report_path.write_text(json.dumps(report), encoding="utf-8")

    corrected = reassess_existing_report(report_path)
    assert corrected["trajectory_rerun"] is False
    assert corrected["validity_correction"]["corrected_valid_source_count"] == 8
    assert corrected["scientific_reassessment"]["positive_endpoint_interaction_rms_source_count"] == 5
    assert corrected["scientific_reassessment"]["positive_endpoint_interaction_fraction_source_count"] == 5
    assert corrected["scientific_reassessment"]["intact_nondegenerate_interaction_source_count"] == 6
    assert corrected["scientific_reassessment"]["qualified"] is False
    assert corrected["selection_pressure_audit"]["resource_contest_schema"] == "disabled"
    assert corrected["selection_pressure_audit"]["terminal_arms_within_two_of_ceiling"] == 16
