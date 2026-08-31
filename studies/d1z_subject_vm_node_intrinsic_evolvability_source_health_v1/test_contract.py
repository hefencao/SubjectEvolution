from __future__ import annotations

import ast
import json
from pathlib import Path
import sys

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))

import contract
import run_probe


def test_commit_derived_seed_panel_is_fixed_and_unique() -> None:
    assert contract.MECHANISM_COMMIT_FULL.startswith("34d7563f")
    assert contract.SEEDS == contract.derived_seeds()
    assert len(contract.SEEDS) == len(set(contract.SEEDS)) == 3
    assert all(0 <= x <= 0x7FFFFFFF for x in contract.SEEDS)


def test_parameters_and_claim_boundary_are_role_neutral() -> None:
    p = contract.Parameters(); p.validate()
    assert (p.lineages, p.replacement_generations) == (16, 4)
    assert p.max_activation_period == 4
    assert (p.bias_min, p.bias_max) == (-1.0, 1.0)


def test_runner_has_no_simulation_or_fitness_import() -> None:
    tree = ast.parse((STUDY / "run_probe.py").read_text())
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom): imported.append(node.module or "")
        elif isinstance(node, ast.Import): imported.extend(x.name for x in node.names)
    assert not any(name.endswith("runtime.sim") or name.endswith("simulation") for name in imported)
    text = (STUDY / "run_probe.py").read_text().lower()
    assert "fitness_selection" not in text
    assert "reward" not in text


def test_intrinsic_only_config_enables_only_intrinsic_fields() -> None:
    p = contract.Parameters()
    cfg = run_probe._subject_config(p, arm="intrinsic-period-bias-only").topology_evolution
    assert cfg.mutation_probability == 1.0
    assert cfg.node_period_probability == cfg.node_bias_probability == 1.0
    assert cfg.node_expression_probability == cfg.node_operator_probability == 0.0
    assert cfg.node_retention_probability == cfg.edge_expression_probability == 0.0


def test_coexistence_config_includes_existing_generic_and_retention_mutation() -> None:
    p = contract.Parameters()
    cfg = run_probe._subject_config(p, arm="intrinsic-plus-generic-topology-retention-coexistence").topology_evolution
    assert cfg.node_period_probability == cfg.node_bias_probability == 1.0
    assert cfg.node_expression_probability == cfg.node_retention_probability == p.generic_field_probability
    assert cfg.edge_expression_probability == cfg.edge_parameter_probability == p.generic_field_probability


def test_synthetic_one_birth_is_bounded_role_recode_exact_and_resets_learned_delta() -> None:
    p = contract.Parameters(lineages=1, replacement_generations=1, seeds=contract.SEEDS)
    a, ar, _, ae, asub = run_probe._initialize(p, seed=17, arm="intrinsic-period-bias-only", output_port=1)
    b, br, _, be, bsub = run_probe._initialize(p, seed=17, arm="intrinsic-period-bias-only", output_port=7)
    for runtime, rows, entity_ids, subject_ids in ((a, ar, ae, asub), (b, br, be, bsub)):
        storage = runtime.storage; assert storage is not None
        child = np.array([1], dtype=np.int32)
        entity_ids[child] = np.uint64(170001); subject_ids[child] = np.uint64(1700001)
        runtime.inherit_births(rows[:1], child, entity_ids, subject_ids)
    sa = a.storage; sb = b.storage; assert sa is not None and sb is not None
    assert np.array_equal(sa.node_activation_period[1], sb.node_activation_period[1])
    assert np.array_equal(sa.node_bias[1], sb.node_bias[1])
    mask = sa.node_expressed[1]
    assert np.all((sa.node_activation_period[1][mask] >= 1) & (sa.node_activation_period[1][mask] <= p.max_activation_period))
    assert np.all((sa.node_bias[1][mask] >= p.bias_min) & (sa.node_bias[1][mask] <= p.bias_max))
    assert np.all(sa.node_learned_bias_delta[1] == 0.0)


def test_synthetic_mutated_variant_heredity_probe_uses_legal_acquired_state_and_resets_it() -> None:
    p = contract.Parameters(lineages=1, replacement_generations=1, seeds=contract.SEEDS)
    out = run_probe._mutated_variant_heredity_probe(p, seed=23)
    assert out == {"structural_exact": True, "newborn_learned_delta_zero": True}


def test_default_off_identity_probe_is_true() -> None:
    assert run_probe._default_off_identity_exact(contract.Parameters()) is True


def test_target_build_is_deterministic_and_source_identity_unique_after_authority_exists() -> None:
    if not (PROJECT / "docs/迭代/v0.402_generic_node_intrinsic_period_bias_source_health资格预注册.md").exists():
        return
    a = contract.build_target(project=PROJECT); b = contract.build_target(project=PROJECT)
    assert a == b
    assert a["preregistration_simulation_runs"] == 0
    paths = [x["path"] for x in a["source_identity"]]
    assert len(paths) == len(set(paths))
    assert a["execution_contract"]["simulation_class_forbidden"] is True
    assert a["execution_contract"]["fitness_selection_enabled"] is False


def test_frozen_target_if_present_verifies_and_forbids_v7() -> None:
    target = STUDY / "target.json"
    if not target.exists():
        return
    out = contract.verify_target(project=PROJECT, target=target)
    assert out["verified"] and out["source_identity_count"] >= 10
    data = json.loads(target.read_text())
    assert data["not_authorized_even_if_qualified"][0] == "Selection V7"
    assert data["qualification_gate"]["stable_identity_output_port_recoding_intrinsic_trajectory_exact"] is True
