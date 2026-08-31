from __future__ import annotations

import ast
import json
from pathlib import Path
import sys

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))

import assess
import bank
import contract
import run_probe


def test_commit_derived_seed_families_are_exact_unique_and_fresh_shape() -> None:
    assert contract.REVIEW_COMMIT_FULL == "0c38f12b4f9af8845cbd944294349e4c400f4f4e"
    assert contract.STANDING_SEEDS == contract.derived_standing_seeds() == (1933233881, 1479905375)
    assert contract.ECOLOGY_SEEDS == contract.derived_ecology_seeds() == (
        590518939, 2001654133, 2139589432, 848685031
    )
    values = contract.STANDING_SEEDS + contract.ECOLOGY_SEEDS
    assert len(values) == len(set(values)) == 6
    assert all(0 <= value <= 0x7FFFFFFF for value in values)


def test_bounded_factorial_geometry_and_record_identity_are_frozen() -> None:
    p = contract.Parameters(); p.validate()
    assert (p.founders, p.pairs, p.max_entities) == (64, 32, 192)
    assert (p.cycles, p.experience_density_multiplier, p.objects_per_cycle) == (64, 2, 32)
    assert (p.base_standing_generations, p.intrinsic_generations) == (3, 1)
    rows = contract.record_identities()
    assert len(rows) == len(set(rows)) == 8
    assert {row[2] for row in rows} == {"matched-preintrinsic-template", "intrinsic-period-bias"}


def test_bank_builder_is_direct_runtime_only_and_frozen_bank_passes_source_health() -> None:
    tree = ast.parse((STUDY / "bank.py").read_text(encoding="utf-8"))
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imports.append(node.module or "")
        elif isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
    assert not any(name.endswith("runtime.sim") for name in imports)
    info = contract.verify_bank()
    assert info["verified"] and info["panel_count"] == 2 and info["variant_count"] == 64
    data = json.loads(contract.VARIANT_BANK.read_text(encoding="utf-8"))
    assert data["construction"]["simulation_runs"] == data["construction"]["simulation_step_calls"] == 0
    assert data["construction"]["world_state_used"] is False
    assert data["construction"]["structure_selection_by_result"] is False
    p = contract.Parameters()
    for panel in data["panels"]:
        health = panel["source_health"]
        assert health["panel_pass"] is True
        assert health["unique_intrinsic_delta_signature_count"] >= p.minimum_unique_intrinsic_delta_signatures
        assert health["learning_capable_base_label_count"] >= p.minimum_learning_capable_base_labels
        assert health["node_period_mutations"] == health["node_bias_mutations"] == p.pairs
        assert health["forbidden_topology_mutations_zero"] is True
        assert health["feedback_mutation_zero"] is health["plasticity_mutation_zero"] is True


def test_intrinsic_birth_config_mutates_only_period_and_bias() -> None:
    p = contract.Parameters()
    cfg = bank._intrinsic_subject_vm(p)
    topo = cfg.topology_evolution
    assert topo.mutation_probability == 1.0
    assert topo.node_period_probability == topo.node_bias_probability == 1.0
    assert topo.max_activation_period == 4
    assert (topo.bias_mutation_std, topo.bias_min, topo.bias_max) == (0.25, -1.0, 1.0)
    assert topo.node_expression_probability == topo.node_operator_probability == topo.node_phase_probability == 0.0
    assert topo.node_input_probability == topo.node_output_probability == topo.node_modulation_probability == 0.0
    assert topo.node_retention_probability == 0.0
    assert topo.edge_expression_probability == topo.edge_routing_probability == topo.edge_parameter_probability == 0.0
    assert cfg.feedback_ingress.evolution.mutation_probability == 0.0
    assert cfg.feedback_plasticity.evolution.enabled is False


def test_ecology_config_disables_all_structural_evolution_and_policy_mutation() -> None:
    p = contract.Parameters()
    fp = run_probe._f1_parameters(p)
    for seed in contract.ECOLOGY_SEEDS:
        audit = run_probe._config_audit(seed=int(seed), p=fp)
        assert audit and all(audit.values())


def test_result_blind_placement_is_arm_independent_and_replicate_distinct() -> None:
    p = contract.Parameters()
    for panel_index, seeds in enumerate(contract.PANEL_ECOLOGY):
        first = run_probe.placement_labels(panel_index=panel_index, ecology_seed=int(seeds[0]), count=p.pairs)
        second = run_probe.placement_labels(panel_index=panel_index, ecology_seed=int(seeds[1]), count=p.pairs)
        assert sorted(first) == sorted(second) == list(range(p.pairs))
        assert first != second
        # structure arm never enters the placement function, so template and intrinsic share placement exactly.
        assert first == run_probe.placement_labels(panel_index=panel_index, ecology_seed=int(seeds[0]), count=p.pairs)


def test_spearman_and_frozen_permutation_gate_accept_repeatable_and_reject_reversal() -> None:
    p = contract.Parameters()
    first = np.arange(p.pairs, dtype=np.float64)
    repeated = first.copy()
    reversed_values = first[::-1].copy()
    good = assess._permutation_p(
        first, repeated, standing_seed=contract.STANDING_SEEDS[0], permutation_count=p.permutation_count
    )
    bad = assess._permutation_p(
        first, reversed_values, standing_seed=contract.STANDING_SEEDS[0], permutation_count=p.permutation_count
    )
    assert good["spearman_rho"] == 1.0
    assert good["permutation_p"] <= p.permutation_p_max
    assert bad["spearman_rho"] == -1.0
    assert bad["permutation_p"] > p.permutation_p_max


def test_null_permutations_are_outcome_free_and_have_broad_unique_support() -> None:
    p = contract.Parameters()
    perms = {
        assess.null_permutation(
            standing_seed=contract.STANDING_SEEDS[0], permutation_index=i, count=p.pairs
        )
        for i in range(256)
    }
    assert len(perms) == 256
    assert all(sorted(row) == list(range(p.pairs)) for row in perms)


def test_assessor_is_raw_only_and_never_imports_simulation_or_f1() -> None:
    tree = ast.parse((STUDY / "assess.py").read_text(encoding="utf-8"))
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imports.append(node.module or "")
        elif isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
    assert not any(name.startswith("se.") for name in imports)
    text = (STUDY / "assess.py").read_text(encoding="utf-8")
    assert "selection_qualification\": False" in text
    assert "V7_authorized\": False" in text


def test_target_build_is_deterministic_after_authority_and_bank_exist() -> None:
    authority = PROJECT / "docs/迭代/v0.405_generic_node_intrinsic_plasticity_selection_alignment资格预注册.md"
    if not authority.exists():
        return
    a = contract.build_target(project=PROJECT)
    b = contract.build_target(project=PROJECT)
    assert a == b
    assert a["preregistration_simulation_runs"] == 0
    assert a["mechanical_preflight"]["formal_ecology_records_executed_before_target_freeze"] == 0
    assert len(a["record_identities"]) == 8
    assert a["qualification_gate"]["both_panels_must_independently_pass"] is True
    assert a["not_authorized_even_if_qualified"][0] == "Selection V7"
    paths = [item["path"] for item in a["source_identity"]]
    assert len(paths) == len(set(paths))


def test_frozen_target_if_present_verifies_and_keeps_selection_false() -> None:
    if not contract.TARGET.exists():
        return
    out = contract.verify_target(project=PROJECT, target=contract.TARGET)
    assert out["verified"] and out["record_count"] == 8
    data = json.loads(contract.TARGET.read_text(encoding="utf-8"))
    assert data["claim_boundary"].startswith("Can qualify only repeatable variant-specific interaction")
    assert data["factorial_estimand"]["directional_fitness_claim"] is False
