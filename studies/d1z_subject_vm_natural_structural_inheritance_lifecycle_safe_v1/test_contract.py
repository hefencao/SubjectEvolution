from __future__ import annotations

from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import (  # noqa: E402
    PANEL_SEEDS,
    THOUGHT_EVENT_CAPACITY,
    assess_pair,
    assemble_panel,
)


def _arm(
    *,
    seed: int,
    graph: str = "same",
    state: str = "state",
    condition: str = "intact",
    difference: bool = False,
) -> dict[str, object]:
    cut = condition == "structural_inheritance_cut"
    return {
        "seed": seed,
        "condition": condition,
        "graph_initializer_sha256": graph,
        "initial_state_sha256": state,
        "lifecycle_safe_execution": True,
        "structural_parent_copy_all": not cut,
        "structural_cut_all_changed": cut,
        "structural_cut_exercised": cut,
        "newborn_acquired_delta_zero_all": True,
        "parent_child_identity_all": True,
        "max_generation": 2,
        "final_lineage_alive": {"1": 2 if difference and not cut else 1},
        "accepted_births_by_lineage": {"1": 1 if difference and not cut else 0},
        "deaths": 2 if difference and not cut else 1,
    }


def test_pair_requires_lifecycle_safe_cut_identity_and_outcome_difference() -> None:
    pair = assess_pair(
        _arm(seed=91501, difference=True),
        _arm(seed=91501, condition="structural_inheritance_cut", difference=True),
    )
    assert pair["lifecycle_safe_execution"] is True
    assert pair["cut_structural_difference_checked"] is True
    assert pair["natural_inherited_structure_cross_generation_consequence_identified"] is True
    assert pair["fitness_qualification"] is False
    assert pair["lifecycle_selection_qualification"] is False


def test_pair_does_not_promote_outcome_free_cut() -> None:
    pair = assess_pair(
        _arm(seed=91502),
        _arm(seed=91502, condition="structural_inheritance_cut"),
    )
    assert pair["paired_cross_generation_outcome_difference_observed"] is False
    assert pair["natural_inherited_structure_cross_generation_consequence_identified"] is False


def test_pair_rejects_initial_identity_mismatch() -> None:
    with pytest.raises(ValueError, match="initial graph hash"):
        assess_pair(
            _arm(seed=91503, graph="a"),
            _arm(seed=91503, graph="b", condition="structural_inheritance_cut"),
        )


def test_assemble_panel_requires_frozen_seed_panel() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        pairs.append(
            {
                "seed": seed,
                "lifecycle_safe_execution": True,
                "cross_generation_opportunity_observed": True,
                "intact_structural_parent_copy_checked": True,
                "structural_inheritance_cut_exercised": True,
                "paired_cross_generation_outcome_difference_observed": seed == PANEL_SEEDS[0],
                "natural_inherited_structure_cross_generation_consequence_identified": seed == PANEL_SEEDS[0],
            }
        )
    report = assemble_panel(pairs)
    assert report["status"] == "STRUCTURAL_INHERITANCE_CONSEQUENCE_IDENTIFIED_IN_NATURAL_SUBSET"
    assert report["lifecycle_safe_execution_source_count"] == len(PANEL_SEEDS)
    assert report["thought_event_capacity_per_subject"] == THOUGHT_EVENT_CAPACITY
    assert report["lifecycle_selection_qualification"] is False
