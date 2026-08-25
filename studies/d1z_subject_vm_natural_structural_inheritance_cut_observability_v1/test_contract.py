from __future__ import annotations

from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import PANEL_SEEDS, assess_pair, assemble_panel  # noqa: E402


def _arm(*, seed: int, condition: str = "intact", changed_count: int = 0, difference: bool = False) -> dict[str, object]:
    cut = condition == "structural_inheritance_cut"
    return {
        "seed": seed,
        "condition": condition,
        "graph_initializer_sha256": "same",
        "initial_state_sha256": "state",
        "lifecycle_safe_execution": True,
        "structural_parent_copy_all": not cut,
        "structural_cut_changed_count": changed_count if cut else 0,
        "structural_cut_exercised": cut,
        "newborn_acquired_delta_zero_all": True,
        "parent_child_identity_all": True,
        "max_generation": 2,
        "final_lineage_alive": {"1": 2 if difference and not cut else 1},
        "accepted_births_by_lineage": {"1": 1 if difference and not cut else 0},
        "deaths": 2 if difference and not cut else 1,
    }


def test_any_changed_birth_is_effective() -> None:
    pair = assess_pair(
        _arm(seed=91501, difference=True),
        _arm(seed=91501, condition="structural_inheritance_cut", changed_count=1, difference=True),
    )
    assert pair["cut_structural_difference_checked"] is True
    assert pair["structural_cut_changed_count"] == 1
    assert pair["natural_inherited_structure_cross_generation_consequence_identified"] is True


def test_zero_changed_birth_is_not_effective() -> None:
    pair = assess_pair(
        _arm(seed=91502),
        _arm(seed=91502, condition="structural_inheritance_cut", changed_count=0),
    )
    assert pair["cut_structural_difference_checked"] is False
    assert pair["natural_inherited_structure_cross_generation_consequence_identified"] is False


def test_pair_rejects_initial_identity_mismatch() -> None:
    with pytest.raises(ValueError, match="initial graph hash"):
        bad = _arm(seed=91503, condition="structural_inheritance_cut", changed_count=1)
        bad["graph_initializer_sha256"] = "different"
        assess_pair(_arm(seed=91503), bad)


def test_assemble_panel_requires_frozen_seed_panel() -> None:
    pairs = [
        {
            "seed": seed,
            "lifecycle_safe_execution": True,
            "cross_generation_opportunity_observed": True,
            "intact_structural_parent_copy_checked": True,
            "cut_structural_difference_checked": True,
            "structural_inheritance_cut_exercised": True,
            "paired_cross_generation_outcome_difference_observed": seed == PANEL_SEEDS[0],
            "natural_inherited_structure_cross_generation_consequence_identified": seed == PANEL_SEEDS[0],
        }
        for seed in PANEL_SEEDS
    ]
    report = assemble_panel(pairs)
    assert report["status"] == "STRUCTURAL_INHERITANCE_CONSEQUENCE_IDENTIFIED_IN_NATURAL_SUBSET"
    assert report["cut_effective_source_count"] == len(PANEL_SEEDS)
    assert report["lifecycle_selection_qualification"] is False
