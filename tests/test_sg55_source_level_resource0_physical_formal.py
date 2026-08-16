from pathlib import Path

import numpy as np
import pytest

from se.experiments import subject_vm_sg14_evolved_value_physical_integration_formal_sg55 as sg55


def _dist(*, count: int, positive: int, negative: int, mean: float, positive_fraction_nonzero: float):
    return {
        "count": count,
        "positive": positive,
        "negative": negative,
        "zero": count - positive - negative,
        "mean": mean,
        "positive_fraction_nonzero": positive_fraction_nonzero,
    }


def test_formal_seeds_are_fresh_unique_and_source_is_only_replication_unit():
    assert len(sg55.FORMAL_SEEDS) == 8
    assert len(set(sg55.FORMAL_SEEDS)) == 8
    audit = sg55.route_audit()
    assert audit["replication_unit"] == "fresh SG-14 selection source"
    assert audit["donor_is_independent_replication_unit"] is False
    assert audit["donor_level_votes_for_formal_qualification"] is False
    assert audit["physical_source_aggregate_includes_all_donors"] is True
    assert audit["physical_source_aggregate_is_signed"] is True


def test_target_payload_has_source_level_counts_and_no_development_effect_floor(monkeypatch, tmp_path: Path):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    payload = sg55.target_payload()
    assert payload["expected_selection_records"] == 8
    assert payload["expected_donor_physical_records"] == 1024
    assert payload["expected_control_physical_records"] == 64
    assert payload["expected_physical_records"] == 1088
    assert payload["criteria"]["required_source_count"] == 7
    assert payload["resource0_exact_selection_gate"]["numeric_effect_size_floor"] is None
    assert payload["physical_source_gate"]["donor_level_votes_for_qualification"] is False


def test_exact_resource0_gate_is_direction_only_and_compares_fresh_write_cut():
    intact = {
        "neutral_parent_resource0_mutation_supply": _dist(count=10, positive=4, negative=6, mean=-1.0, positive_fraction_nonzero=0.4),
        "final_population_resource0_readout": _dist(count=20, positive=8, negative=2, mean=1.5, positive_fraction_nonzero=0.8),
    }
    cut = {
        "neutral_parent_resource0_mutation_supply": _dist(count=10, positive=5, negative=5, mean=0.0, positive_fraction_nonzero=0.5),
        "final_population_resource0_readout": _dist(count=20, positive=5, negative=5, mean=0.2, positive_fraction_nonzero=0.5),
    }
    gate = sg55._resource0_exact_gate(intact_exact=intact, write_cut_exact=cut)
    assert all(gate.values())

    cut_better = dict(cut)
    cut_better["final_population_resource0_readout"] = _dist(count=20, positive=9, negative=1, mean=2.0, positive_fraction_nonzero=0.9)
    failed = sg55._resource0_exact_gate(intact_exact=intact, write_cut_exact=cut_better)
    assert failed["intact_final_resource0_mean_gt_write_cut"] is False
    assert failed["intact_enrichment_gt_write_cut_enrichment"] is False


def test_blind_panel_signed_mean_keeps_zero_and_negative_donors():
    values = [1.0, 1.0, 0.0, 0.0, 0.0, 0.0, -0.5, 0.0]
    assert sg55._blind_panel_signed_mean(values) == pytest.approx(0.1875)
    with pytest.raises(ValueError):
        sg55._blind_panel_signed_mean([1.0, 0.0])


def test_route_claim_is_compositional_not_full_graph_or_graded_value():
    audit = sg55.route_audit()
    assert audit["transferred_state"] == "resource0 hereditary node_modulation_gate scalar only"
    assert audit["full_evolved_graph_transferred"] is False
    assert "sign-carrier compositional integration" in audit["claim_scope"]
    assert "graded value magnitude" in audit["claim_scope"]


def test_negative_resource0_scalar_is_not_sign_corrected(tmp_path: Path):
    _, injection = sg55.sg54._physical_base(
        physical_seed=1234567,
        world="exposure-causal",
        recoding="rest-contained",
        integration_arm="evolved-intact",
        donor_gate=-0.37,
        runtime_dir=tmp_path / "physical",
    )
    assert injection["mapping_exact"] is True
    assert np.float32(injection["installed_modulation_gate"]) == np.float32(-0.37)
    assert injection["fresh_acquired_node_l1"] == 0.0
    assert injection["fresh_acquired_edge_l1"] == 0.0


def test_frozen_target_verifies_after_preregistration_exists():
    root = Path(__file__).resolve().parents[1]
    target = root / "studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/target.json"
    if not target.is_file():
        pytest.skip("SG-55 target is generated only after all target-bound sources are frozen")
    result = sg55.verify_target(project=root, target=target)
    assert result["status"] == "VERIFIED"
    assert result["target_sha256"] == "bf0748d71034c497d1149f67c0782daf369154550932848992ecad219ce5f86f"
    assert result["source_count"] >= 10
