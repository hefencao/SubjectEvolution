from __future__ import annotations

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import (  # noqa: E402
    PANEL_SEEDS,
    PANEL_TICKS,
    assemble_panel,
    assess_pair,
)


def _report(
    *,
    seed: int,
    graph_hash: str,
    updates: int,
    cut_updates: int,
    divergent_ticks: tuple[int, ...],
) -> dict[str, object]:
    records = []
    for tick in range(PANEL_TICKS):
        records.append(
            {
                "lifetime_audit": {
                    "cumulative_updated_nodes": updates
                    if tick == PANEL_TICKS - 1
                    else 0,
                    "cumulative_updated_edges": 0,
                    "cumulative_applied_l1_delta": 1.0
                    if updates and tick == PANEL_TICKS - 1
                    else 0.0,
                    "active_entity_ids": [1],
                    "candidate_signature": (
                        [{"proposer_entity_id": 1}]
                        if tick not in divergent_ticks
                        else [{"proposer_entity_id": 2}]
                    ),
                }
            }
        )
    if cut_updates:
        records[-1]["lifetime_audit"]["cumulative_updated_nodes"] = cut_updates
        records[-1]["lifetime_audit"]["cumulative_applied_l1_delta"] = 1.0
    return {
        "seed": seed,
        "graph_initializer_sha256": graph_hash,
        "tick_records": records,
    }


def test_assess_pair_requires_intact_write_and_paired_divergence() -> None:
    pair = assess_pair(
        _report(
            seed=91201,
            graph_hash="same",
            updates=2,
            cut_updates=0,
            divergent_ticks=(9,),
        ),
        _report(
            seed=91201,
            graph_hash="same",
            updates=0,
            cut_updates=0,
            divergent_ticks=(),
        ),
    )
    assert pair["cut_zero_feedback_plasticity_writes"] is True
    assert pair["intact_natural_update_observed"] is True
    assert pair["trajectory_divergence_observed"] is True
    assert pair["natural_ordinary_plasticity_causal_cut_identified"] is True


def test_assess_pair_does_not_call_updates_learning_without_trajectory_change() -> None:
    pair = assess_pair(
        _report(
            seed=91202,
            graph_hash="same",
            updates=2,
            cut_updates=0,
            divergent_ticks=(),
        ),
        _report(
            seed=91202,
            graph_hash="same",
            updates=0,
            cut_updates=0,
            divergent_ticks=(),
        ),
    )
    assert pair["intact_natural_update_observed"] is True
    assert pair["trajectory_divergence_observed"] is False
    assert pair["natural_ordinary_plasticity_causal_cut_identified"] is False


def test_assess_pair_rejects_initial_graph_mismatch() -> None:
    with pytest.raises(ValueError, match="initial graph hash"):
        assess_pair(
            _report(
                seed=91203,
                graph_hash="a",
                updates=1,
                cut_updates=0,
                divergent_ticks=(1,),
            ),
            _report(
                seed=91203,
                graph_hash="b",
                updates=0,
                cut_updates=0,
                divergent_ticks=(),
            ),
        )


def test_assemble_panel_requires_the_frozen_seed_panel() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        pairs.append(
            {
                "seed": seed,
                "same_initial_graph": True,
                "cut_zero_feedback_plasticity_writes": True,
                "intact_natural_update_observed": seed == PANEL_SEEDS[0],
                "trajectory_divergence_observed": seed == PANEL_SEEDS[0],
                "natural_ordinary_plasticity_causal_cut_identified": seed
                == PANEL_SEEDS[0],
            }
        )
    report = assemble_panel(pairs)
    assert report["status"] == "CAUSAL_CUT_IDENTIFIED_IN_NATURAL_SUBSET"
    assert report["natural_lifetime_learning"] is False
