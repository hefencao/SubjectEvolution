from __future__ import annotations
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("review", HERE / "run_review.py")
M = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(M)


def test_zero_simulation_and_frozen_parent():
    r = M.build_review()
    assert r["simulation_runs"] == r["simulation_step_calls"] == r["fresh_sources_executed"] == r["result_root_writes"] == 0
    assert r["formal_reassessment_performed"] is False
    assert r["frozen_identity"]["parent_review_canonical_sha256"] == M.EXPECTED["parent_review_canonical"]


def test_local_choice_upper_bound_is_starved():
    a = M.build_review()["frozen_landmark_locality_audit"]
    assert a["landmark_parent_endpoint_count"] == 52
    assert a["radius1_living_neighbor_directed_count"] == 105
    assert a["radius1_structural_different_neighbor_directed_count"] == 2
    assert a["endpoints_without_radius1_structural_different_neighbor"] == 50
    assert a["sources_without_radius1_structural_different_neighbor"] == 25
    assert a["nearest_structural_different_cell_distance_median"] == 6.0


def test_existing_target_transport_is_generic_not_a_mate_selector():
    s = M.build_review()["production_observable_surface"]
    assert s["legacy_policy_partner_target_is_evolvable_selector"] is False
    assert s["subject_graph_parameterized_candidate_can_carry_stable_entity_target"] is True
    assert s["reproduction_resolver_currently_consumes_target_for_pairing"] is False
    assert s["hidden_genotype_lineage_fitness_consumed_by_pairing"] is False


def test_oracle_and_free_radius_rescues_rejected():
    o = M.build_review()["option_review"]
    assert o["direct_genotype_lineage_fitness_selector"]["status"].startswith("REJECT")
    assert o["legacy_fixed_first_sampled_partner_as_mate_choice"]["status"].startswith("REJECT")
    assert o["free_pairing_radius_expansion"]["status"].startswith("REJECT")
    assert o["passive_or_global_donor"]["status"].startswith("REJECT")


def test_targeted_reproduce_secondary_mixing_review_next():
    r = M.build_review()
    assert r["option_review"]["generic_mutual_entity_targeted_reproduce"]["status"] == "SECONDARY_CANDIDATE_NOT_NEXT"
    assert r["option_review"]["role_neutral_spatial_mixing_or_dispersal"]["status"] == "NEXT_SOURCE_FIRST_ADMISSION_REVIEW"
    assert r["decision"]["next_component"] == M.NEXT


def test_no_runtime_or_selection_admission():
    d = M.build_review()["decision"]
    assert d["runtime_mechanism_admitted"] is False
    assert d["ecology_change_authorized"] is False
    assert d["pairing_radius_change_authorized"] is False
    assert d["mutation_change_authorized"] is False
    assert d["selection_qualification"] is False
    assert d["V7_authorized"] is False
