from __future__ import annotations

from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import (  # noqa: E402
    BASE_IDENTIFIED_SOURCE_COUNT,
    BASE_TARGET_SHA256,
    PANEL_SEEDS,
    assemble_panel,
    assess_pair,
    build_target,
    canonical_sha256,
    verify_target,
)


def _arm(*, seed: int, graph: str = "same", state: str = "state", cut: bool = False, difference: bool = False) -> dict[str, object]:
    return {
        "schema": "arm",
        "seed": seed,
        "condition": "feedback_plasticity_cut" if cut else "intact",
        "graph_initializer_sha256": graph,
        "initial_state_sha256": state,
        "lifecycle_safe_execution": True,
        "updated_nodes": 0 if cut else 1,
        "updated_edges": 0,
        "applied_l1_delta": 0.0 if cut else 1.0,
        "deaths": 2 if difference and not cut else 3,
        "max_generation": 2,
        "structural_inheritance_all": True,
        "newborn_acquired_delta_zero_all": True,
        "parent_child_identity_all": True,
        "final_lineage_alive": {"1": 2 if difference and not cut else 1},
        "accepted_births_by_lineage": {"1": 1 if difference and not cut else 0},
    }


def test_pair_requires_cut_zero_write_and_cross_generation_outcome() -> None:
    pair = assess_pair(
        _arm(seed=91601, difference=True),
        _arm(seed=91601, cut=True, difference=True),
    )
    assert pair["cut_zero_feedback_plasticity_writes"] is True
    assert pair["intact_natural_update_observed"] is True
    assert pair["cross_generation_opportunity_observed"] is True
    assert pair["ordinary_plasticity_cross_generation_consequence_replicated"] is True
    assert pair["lifecycle_selection_qualification"] is False


def test_pair_does_not_promote_update_without_lineage_outcome_difference() -> None:
    pair = assess_pair(
        _arm(seed=91602),
        _arm(seed=91602, cut=True),
    )
    assert pair["intact_natural_update_observed"] is True
    assert pair["paired_cross_generation_outcome_difference_observed"] is False
    assert pair["ordinary_plasticity_cross_generation_consequence_replicated"] is False


def test_pair_rejects_initial_identity_mismatch() -> None:
    with pytest.raises(ValueError, match="initial graph hash"):
        assess_pair(_arm(seed=91603, graph="a"), _arm(seed=91603, graph="b", cut=True))


def test_pair_rejects_condition_order_and_lifecycle_gap() -> None:
    with pytest.raises(ValueError, match="condition order"):
        assess_pair(_arm(seed=91604), _arm(seed=91604))
    broken = dict(_arm(seed=91605))
    broken["lifecycle_safe_execution"] = False
    with pytest.raises(ValueError, match="lifecycle execution"):
        assess_pair(broken, _arm(seed=91605, cut=True))


def test_assemble_panel_requires_frozen_seed_panel() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        pairs.append({
            "seed": seed,
            "lifecycle_safe_execution": True,
            "cut_zero_feedback_plasticity_writes": True,
            "cross_generation_opportunity_observed": True,
            "intact_natural_update_observed": True,
            "paired_cross_generation_outcome_difference_observed": seed == PANEL_SEEDS[0],
            "ordinary_plasticity_cross_generation_consequence_replicated": seed == PANEL_SEEDS[0],
        })
    report = assemble_panel(pairs)
    assert report["status"] == "ORDINARY_PLASTICITY_CROSS_GENERATION_CONSEQUENCE_OBSERVED_IN_FRESH_SUBSET"
    assert report["ordinary_plasticity_cross_generation_consequence_replicated_source_count"] == 1
    reference = report["replication_reference_descriptive_only"]
    assert reference["base_target_sha256"] == BASE_TARGET_SHA256
    assert reference["base_identified_source_count"] == BASE_IDENTIFIED_SOURCE_COUNT
    assert reference["comparison_kind"].startswith("descriptive")
    assert report["lifecycle_selection_qualification"] is False


def test_target_roundtrip_and_freeze_identity(tmp_path: Path) -> None:
    target_path = tmp_path / "target.json"
    target_path.write_text(__import__("json").dumps(build_target(), ensure_ascii=False), encoding="utf-8")
    info = verify_target(project=ROOT, target=target_path)
    payload = __import__("json").loads(target_path.read_text(encoding="utf-8"))
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    assert info["target_sha256"] == canonical_sha256(unsigned)
