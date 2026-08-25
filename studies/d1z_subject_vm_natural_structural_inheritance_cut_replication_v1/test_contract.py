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


def _arm(
    *,
    seed: int,
    graph: str = "same",
    state: str = "state",
    cut: bool = False,
    difference: bool = False,
    changed_births: int = 3,
) -> dict[str, object]:
    return {
        "schema": "arm",
        "seed": seed,
        "condition": "structural_inheritance_cut" if cut else "intact",
        "graph_initializer_sha256": graph,
        "initial_state_sha256": state,
        "lifecycle_safe_execution": True,
        "deaths": 2 if difference and not cut else 3,
        "max_generation": 2,
        "structural_parent_copy_all": not cut,
        "structural_cut_changed_count": changed_births if cut else 0,
        "structural_cut_exercised": bool(cut),
        "newborn_acquired_delta_zero_all": True,
        "parent_child_identity_all": True,
        "final_lineage_alive": {"1": 2 if difference and not cut else 1},
        "accepted_births_by_lineage": {"1": 1 if difference and not cut else 0},
    }


def test_pair_requires_copy_effective_cut_and_outcome_difference() -> None:
    pair = assess_pair(
        _arm(seed=91801, difference=True),
        _arm(seed=91801, cut=True, difference=True),
    )
    assert pair["intact_structural_parent_copy_checked"] is True
    assert pair["cut_structural_difference_checked"] is True
    assert pair["cross_generation_opportunity_observed"] is True
    assert pair["natural_inherited_structure_cross_generation_consequence_replicated"] is True
    assert pair["lifecycle_selection_qualification"] is False


def test_pair_without_outcome_difference_is_not_identified() -> None:
    pair = assess_pair(_arm(seed=91802), _arm(seed=91802, cut=True))
    assert pair["cut_structural_difference_checked"] is True
    assert pair["paired_cross_generation_outcome_difference_observed"] is False
    assert pair["natural_inherited_structure_cross_generation_consequence_replicated"] is False


def test_pair_zero_changed_births_is_not_effective() -> None:
    pair = assess_pair(
        _arm(seed=91803, difference=True),
        _arm(seed=91803, cut=True, difference=True, changed_births=0),
    )
    assert pair["structural_cut_changed_count"] == 0
    assert pair["cut_structural_difference_checked"] is False
    assert pair["natural_inherited_structure_cross_generation_consequence_replicated"] is False


def test_pair_rejects_identity_and_lifecycle_gaps() -> None:
    with pytest.raises(ValueError, match="initial graph hash"):
        assess_pair(_arm(seed=91804, graph="a"), _arm(seed=91804, graph="b", cut=True))
    broken = dict(_arm(seed=91805))
    broken["lifecycle_safe_execution"] = False
    with pytest.raises(ValueError, match="lifecycle execution"):
        assess_pair(broken, _arm(seed=91805, cut=True))


def test_assemble_panel_reports_descriptive_reference_only() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        identified = seed == PANEL_SEEDS[0]
        pair = assess_pair(
            _arm(seed=seed, difference=identified),
            _arm(seed=seed, cut=True, difference=identified),
        )
        pairs.append(pair)
    report = assemble_panel(pairs)
    assert report["status"] == "STRUCTURAL_INHERITANCE_CONSEQUENCE_REPLICATED_IN_FRESH_SUBSET"
    assert report["natural_inherited_structure_cross_generation_consequence_replicated_source_count"] == 1
    reference = report["replication_reference_descriptive_only"]
    assert reference["base_target_sha256"] == BASE_TARGET_SHA256
    assert reference["base_identified_source_count"] == BASE_IDENTIFIED_SOURCE_COUNT
    assert reference["comparison_kind"].startswith("descriptive")
    assert report["catalytic_qualification"] is False


def test_target_roundtrip_and_freeze_identity(tmp_path: Path) -> None:
    target_path = tmp_path / "target.json"
    target_path.write_text(__import__("json").dumps(build_target(), ensure_ascii=False), encoding="utf-8")
    info = verify_target(project=ROOT, target=target_path)
    payload = __import__("json").loads(target_path.read_text(encoding="utf-8"))
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    assert info["target_sha256"] == canonical_sha256(unsigned)
