from __future__ import annotations

import json
from pathlib import Path

from se.analysis.subject_vm_thought_event_t6_cross_coordinate_composition import assess
from se.cfg import load_config
from se.experiments.subject_vm_thought_event_t6_cross_coordinate_composition import (
    ThoughtEventT6Parameters,
    run_thought_event_t6_study,
)


def test_t6_base_config_has_required_capacity_and_declared_only_recall() -> None:
    cfg = load_config(
        "configs/mvp_short_subject_vm_thought_event_t6_cross_coordinate_composition.json"
    )
    assert cfg.subject_vm.thought_event_enabled
    assert not cfg.subject_vm.thought_event_recall_enabled
    assert sum(region.node_capacity for region in cfg.subject_vm.regions) >= 13
    assert sum(region.edge_capacity for region in cfg.subject_vm.regions) >= 3


def test_t6_three_seed_smoke_requires_history_and_current_sources(tmp_path: Path) -> None:
    root = tmp_path / "study"
    report = run_thought_event_t6_study(
        "configs/mvp_short_subject_vm_thought_event_t6_cross_coordinate_composition.json",
        output_dir=root,
        overwrite=True,
        parameters=ThoughtEventT6Parameters(
            seeds=(12901, 12902, 12903),
            backend="cpu",
        ),
    )
    assert report["runtime_learning_mechanism_change"] is False
    result = assess(
        root / "study_report.json",
        output=tmp_path / "assessment.json",
        summary_output=tmp_path / "summary.md",
    )
    assert result["passed"] is True
    assert result["composition"]["cross_coordinate_composition_observed"] is True
    assert result["composition"]["historical_and_current_source_composition_observed"] is True
    assert result["composition"]["multiple_historical_parent_composition_observed"] is False
    assert result["mechanism_contract"]["joint_child_requires_both_registered_sources"] is True
    assert result["qualification"]["formed_chain_of_thought_claim_authorized"] is False


def test_t6_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload = json.loads(
        Path("tests/fixtures/thought_event_t6_cross_coordinate_composition.json").read_text(
            encoding="utf-8"
        )
    )
    assert payload["seeds"] == list(range(12901, 12910))
    assert payload["status"] == (
        "qualified-cross-coordinate-history-current-graph-composition-still-single-parent"
    )
    assert payload["composition"]["cross_coordinate_composition_observed"] is True
    assert payload["composition"]["multiple_historical_parent_composition_observed"] is False
    assert payload["qualification"]["formal_nine_seed_panel"] is True
    assert payload["qualification"]["formed_chain_of_thought_claim_authorized"] is False
    assert payload["qualification"]["next_multigeneration_recomposition_audit_authorized"] is True
