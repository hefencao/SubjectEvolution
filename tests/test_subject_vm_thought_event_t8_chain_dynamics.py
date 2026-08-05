from __future__ import annotations

import json
from pathlib import Path

from se.analysis.subject_vm_thought_event_t8_chain_dynamics import assess
from se.cfg import load_config
from se.experiments.subject_vm_thought_event_t8_chain_dynamics import (
    ThoughtEventT8Parameters,
    run_thought_event_t8_study,
)


def test_t8_base_config_has_required_capacity_and_declared_only_recall() -> None:
    cfg = load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    assert cfg.subject_vm.thought_event_enabled
    assert not cfg.subject_vm.thought_event_recall_enabled
    assert sum(region.node_capacity for region in cfg.subject_vm.regions) >= 13
    assert sum(region.edge_capacity for region in cfg.subject_vm.regions) >= 3


def test_t8_three_seed_smoke_separates_decay_and_attractor_dynamics(tmp_path: Path) -> None:
    root = tmp_path / "study"
    report = run_thought_event_t8_study(
        "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json",
        output_dir=root,
        overwrite=True,
        parameters=ThoughtEventT8Parameters(seeds=(13101, 13102, 13103), backend="cpu"),
    )
    assert report["runtime_learning_mechanism_change"] is False
    result = assess(root / "study_report.json", output=tmp_path / "assessment.json", summary_output=tmp_path / "summary.md")
    assert result["passed"] is True
    assert result["dynamics"]["generation_count_after_root"] == 8
    assert result["dynamics"]["contractive_gate_decays_toward_zero"] is True
    assert result["dynamics"]["amplifying_gate_approaches_bounded_nonzero_attractor"] is True
    assert result["lineage"]["maximum_depth"] == 8
    assert result["qualification"]["open_ended_chain_of_thought_claim_authorized"] is False


def test_t8_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload = json.loads(Path("tests/fixtures/thought_event_t8_chain_dynamics.json").read_text(encoding="utf-8"))
    assert payload["seeds"] == list(range(13101, 13110))
    assert payload["status"] == "qualified-bounded-eight-generation-recurrence-with-gate-dependent-dynamics-still-mechanical-single-parent"
    assert payload["dynamics"]["generation_count_after_root"] == 8
    assert payload["lineage"]["maximum_depth"] == 8
    assert payload["qualification"]["formal_nine_seed_panel"] is True
    assert payload["qualification"]["open_ended_chain_of_thought_claim_authorized"] is False
    assert payload["qualification"]["next_evolvable_recall_structure_stage_authorized"] is True
