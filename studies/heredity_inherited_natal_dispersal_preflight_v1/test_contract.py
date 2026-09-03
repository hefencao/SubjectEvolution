from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

import run_preflight as R


def _report() -> dict:
    return json.loads((STUDY / "report.json").read_text())


def test_report_rebuild_is_canonical_and_byte_exact() -> None:
    before = hashlib.sha256((STUDY / "report.json").read_bytes()).hexdigest()
    built = R.build()
    assert built == _report()
    unsigned = {k: v for k, v in built.items() if k != "report_canonical_sha256"}
    assert R.canonical(unsigned) == built["report_canonical_sha256"]
    assert hashlib.sha256((STUDY / "report.json").read_bytes()).hexdigest() == before


def test_disabled_contract_is_exact_and_rng_silent() -> None:
    d = _report()["disabled_exactness"]
    assert d["base_genome_size"] == d["disabled_genome_size"]
    assert d["disabled_gene_index"] is None
    assert d["disabled_enabled_rng_calls"] == 0
    assert d["entity_state_commit_birth_count"] == 1
    for key in (
        "periodic_x_byte_exact", "periodic_y_byte_exact",
        "nonperiodic_x_byte_exact", "nonperiodic_y_byte_exact",
        "disabled_final_x_exact_base", "disabled_final_y_exact_base",
        "disabled_energy_exact",
        "entity_state_commit_x_byte_exact", "entity_state_commit_y_byte_exact",
    ):
        assert d[key] is True


def test_append_locus_and_two_parent_inheritance_are_clean() -> None:
    r = _report()
    o = r["append_only_offset_contract"]
    h = r["inheritance_contract"]
    assert o["candidate_gene_index"] == o["base_genome_size"]
    assert o["enabled_genome_size"] == o["base_genome_size"] + 1
    assert o["candidate_is_append_only_tail"] is True
    assert h["single_parent_full_vector_exact"] is True
    assert h["two_parent_caller_order_full_vector_exact"] is True
    assert h["two_parent_each_locus_from_one_parent"] is True
    assert h["two_parent_tail_from_one_parent"] is True


def test_enabled_rng_cost_boundary_and_batch_contracts_pass() -> None:
    e = _report()["enabled_mechanical_contract"]
    for key in (
        "requested_distance_exact_mapping",
        "energy_debit_non_decreasing_with_fixture_allele",
        "positive_distance_has_positive_debit",
        "debit_matches_realized_distance_cost",
        "energy_after_matches_debit",
        "batch_reorder_exact",
        "energy_limited_never_overspends",
        "periodic_boundary_in_range",
        "periodic_realized_equals_affordable",
        "nonperiodic_boundary_in_range",
        "nonperiodic_realized_not_above_affordable",
        "isotropy_sanity_abs_mean_below_0_03",
    ):
        assert e[key] is True
    assert e["direction_namespace"]["phase"] == 72
    assert e["direction_namespace"]["stream"] == "REPRODUCTION"


def test_generic_locus_reuses_existing_init_and_mutation_owners() -> None:
    g = _report()["generic_locus_lifecycle_contract"]
    assert g["dedicated_founder_bootstrap_required"] is False
    assert g["dedicated_mutation_rate_required"] is False
    assert g["new_mutable_rng_state_required"] is False


def test_birth_mutation_order_is_explicit_and_nonretroactive() -> None:
    b = _report()["birth_timing_contract"]
    assert b["candidate_expression_owner"] == "transmitted/recombined appended allele before same-birth mutation"
    assert b["same_birth_mutation_controls_current_natal_placement"] is False
    assert b["same_birth_mutation_controls_future_inheritance"] is True
    assert b["runtime_reorder_required"] is False


def test_claim_boundary_routes_only_to_engineering() -> None:
    r = _report()
    assert r["mechanical_pass"] is True
    assert r["engineering_implementation_authorized"] is True
    assert r["fresh_scientific_activation_authorized"] is False
    assert r["next_component"] == "ENGINEER_DEFAULT_OFF_INHERITED_ENERGY_COSTED_NATAL_DISPERSAL_OWNER"
    assert r["execution_boundary"]["shared_runtime_changes"] == 0
    assert r["execution_boundary"]["fresh_scientific_simulation_runs"] == 0
    assert r["execution_boundary"]["selection_qualification"] is False
    assert r["execution_boundary"]["V7_authorized"] is False
