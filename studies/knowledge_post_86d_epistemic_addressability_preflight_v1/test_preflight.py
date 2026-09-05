import math

from studies.knowledge_post_86d_epistemic_addressability_preflight_v1.preflight import (
    CLASSIFICATION,
    NEXT,
    build_preflight,
    candidate_descriptors,
)


def test_preflight_is_zero_simulation_and_all_source_facts_pass() -> None:
    result = build_preflight()
    assert result["classification"] == CLASSIFICATION
    assert result["next_p0"] == NEXT
    assert result["simulation_runs"] == 0
    assert result["simulation_step_calls"] == 0
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["new_mechanism"] is False
    assert result["source_fact_passed"] == result["source_fact_total"] == 5


def test_all_mechanical_contracts_pass() -> None:
    result = build_preflight()
    assert result["contract_passed"] == result["contract_total"] == 14
    assert all(result["contracts"].values())


def test_candidate_is_exact_111d_bijection_with_86d_prefix() -> None:
    descriptors = candidate_descriptors()
    assert len(descriptors) == 111
    assert [d.flat_port for d in descriptors] == list(range(111))
    assert len({d.path for d in descriptors}) == 111
    assert descriptors[86].path == ("epistemic", "evidence", "presence")
    assert descriptors[87].path == (
        "epistemic",
        "evidence",
        "thought-token",
        "coordinate-0",
    )
    assert descriptors[-1].path[-1] == "coordinate-23"


def test_root_and_epistemic_probability_geometry_match_design() -> None:
    geometry = build_preflight()["geometry"]
    assert geometry["root_children"] == [
        "base",
        "entity-reference",
        "epistemic",
        "objective-item",
        "relation-reference",
    ]
    assert math.isclose(geometry["old_leaf_common_ratio"], 0.8, abs_tol=1e-12)
    assert math.isclose(geometry["presence_mass"], 0.1, abs_tol=1e-12)
    assert math.isclose(geometry["thought_token_branch_mass"], 0.1, abs_tol=1e-12)
    assert math.isclose(geometry["token_coordinate_mass_24d"], 1 / 240, abs_tol=1e-12)


def test_synthetic_token_width_expansion_is_subtree_local() -> None:
    geometry = build_preflight()["geometry"]
    assert math.isclose(geometry["presence_mass_synthetic_48d"], 0.1, abs_tol=1e-12)
    assert math.isclose(
        geometry["thought_token_branch_mass_synthetic_48d"], 0.1, abs_tol=1e-12
    )
    assert math.isclose(geometry["token_coordinate_mass_48d"], 1 / 480, abs_tol=1e-12)


def test_draw_depth_is_structural_and_deterministic() -> None:
    geometry = build_preflight()["geometry"]
    assert geometry["presence_draw_depth"] == 3
    assert geometry["thought_token_draw_depth"] == 4


def test_preflight_does_not_claim_reservoir_or_science() -> None:
    result = build_preflight()
    assert result["next_p0"].startswith("REVIEW_")
    assert result["simulation_runs"] == 0
    assert result["fresh_scientific_runs"] == 0
