from __future__ import annotations

from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import PANEL_SEEDS, assess_pair, assemble_panel  # noqa: E402


def _arm(*, seed: int, graph: str = "same", state: str = "state", cut: bool = False, difference: bool = False) -> dict[str, object]:
    return {
        "seed": seed,
        "graph_initializer_sha256": graph,
        "initial_state_sha256": state,
        "updated_nodes": 0 if cut else 1,
        "updated_edges": 0,
        "applied_l1_delta": 0.0 if cut else 1.0,
        "max_generation": 2,
        "structural_inheritance_all": True,
        "newborn_acquired_delta_zero_all": True,
        "final_lineage_alive": {"1": 2 if difference and not cut else 1},
        "accepted_births_by_lineage": {"1": 1 if difference and not cut else 0},
    }


def test_pair_requires_cut_zero_write_and_cross_generation_outcome() -> None:
    pair = assess_pair(
        _arm(seed=91301, difference=True),
        _arm(seed=91301, cut=True, difference=True),
    )
    assert pair["cut_zero_feedback_plasticity_writes"] is True
    assert pair["intact_natural_update_observed"] is True
    assert pair["cross_generation_opportunity_observed"] is True
    assert pair["ordinary_plasticity_cross_generation_consequence_identified"] is True
    assert pair["lifecycle_selection_qualification"] is False


def test_pair_does_not_promote_update_without_lineage_outcome_difference() -> None:
    pair = assess_pair(
        _arm(seed=91302),
        _arm(seed=91302, cut=True),
    )
    assert pair["intact_natural_update_observed"] is True
    assert pair["paired_cross_generation_outcome_difference_observed"] is False
    assert pair["ordinary_plasticity_cross_generation_consequence_identified"] is False


def test_pair_rejects_initial_identity_mismatch() -> None:
    with pytest.raises(ValueError, match="initial graph hash"):
        assess_pair(_arm(seed=91303, graph="a"), _arm(seed=91303, graph="b", cut=True))


def test_assemble_panel_requires_frozen_seed_panel() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        pairs.append({
            "seed": seed,
            "cross_generation_opportunity_observed": True,
            "intact_natural_update_observed": True,
            "paired_cross_generation_outcome_difference_observed": seed == PANEL_SEEDS[0],
            "ordinary_plasticity_cross_generation_consequence_identified": seed == PANEL_SEEDS[0],
        })
    report = assemble_panel(pairs)
    assert report["status"] == "CROSS_GENERATION_CONSEQUENCE_IDENTIFIED_IN_NATURAL_SUBSET"
    assert report["lifecycle_selection_qualification"] is False
