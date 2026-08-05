from __future__ import annotations

import json
from pathlib import Path

from se.analysis.subject_vm_thought_event_t7_multigeneration_recomposition import assess
from se.cfg import load_config
from se.experiments.subject_vm_thought_event_t7_multigeneration_recomposition import (
    ThoughtEventT7Parameters,
    run_thought_event_t7_study,
)


def test_t7_base_config_has_required_capacity_and_declared_only_recall() -> None:
    cfg = load_config(
        "configs/mvp_short_subject_vm_thought_event_t7_multigeneration_recomposition.json"
    )
    assert cfg.subject_vm.thought_event_enabled
    assert not cfg.subject_vm.thought_event_recall_enabled
    assert sum(region.node_capacity for region in cfg.subject_vm.regions) >= 17
    assert sum(region.edge_capacity for region in cfg.subject_vm.regions) >= 5


def test_t7_three_seed_smoke_requires_real_composed_parent_and_new_input(
    tmp_path: Path,
) -> None:
    root = tmp_path / "study"
    report = run_thought_event_t7_study(
        "configs/mvp_short_subject_vm_thought_event_t7_multigeneration_recomposition.json",
        output_dir=root,
        overwrite=True,
        parameters=ThoughtEventT7Parameters(
            seeds=(13001, 13002, 13003),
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
    assert result["recomposition"]["two_generation_recomposition_observed"] is True
    assert result["recomposition"]["composed_child_became_real_next_generation_parent"] is True
    assert result["lineage"]["maximum_depth"] == 2
    assert result["lineage"]["multiple_parent_event_ids_per_child"] is False
    assert result["qualification"]["formed_chain_of_thought_claim_authorized"] is False


def test_t7_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload = json.loads(
        Path("tests/fixtures/thought_event_t7_multigeneration_recomposition.json").read_text(
            encoding="utf-8"
        )
    )
    assert payload["seeds"] == list(range(13001, 13010))
    assert payload["status"] == (
        "qualified-two-generation-history-current-recomposition-still-single-parent-per-generation"
    )
    assert payload["recomposition"]["two_generation_recomposition_observed"] is True
    assert payload["lineage"]["maximum_depth"] == 2
    assert payload["qualification"]["formal_nine_seed_panel"] is True
    assert payload["qualification"]["formed_chain_of_thought_claim_authorized"] is False
    assert payload["qualification"]["next_open_ended_chain_dynamics_audit_authorized"] is True
