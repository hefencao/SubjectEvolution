from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = _load("contract")
R = _load("run_panel")
from se.runtime.birth_ancestry import BirthAncestryEventBatch


def test_fresh_panel_is_exact_outcome_independent_and_zero_execution() -> None:
    audit = json.loads((HERE / "fresh_seed_audit.json").read_text(encoding="utf-8"))
    assert C.SEEDS == tuple(range(406101, 406133))
    assert audit["candidate_seeds"] == list(C.SEEDS)
    assert audit["selected_family"] == "406xxx"
    assert audit["all_candidate_seeds_unused"] is True and audit["collisions"] == []
    assert audit["historical_science_used_for_seed_selection"] is False
    assert audit["simulation_runs_during_audit"] == 0
    assert audit["simulation_step_calls_during_audit"] == 0
    assert audit["fresh_supply_reads_during_audit"] == 0


def test_budget_and_direction_thresholds_are_frozen() -> None:
    assert C.EXPOSURE_WINDOW_STEPS == C.POST_LANDMARK_FOLLOWUP_STEPS == 1024
    assert C.MAXIMUM_TOTAL_WORLD_STEPS == 98368
    assert C.MINIMUM_COMMON_EXPOSURE_SOURCES == 8
    assert C.POSITIVE_SOURCE_FRACTION_REQUIRED == 0.75
    assert {n: C.required_positive_sources(n) for n in (8, 12, 16, 24, 32)} == {
        8: 6, 12: 9, 16: 12, 24: 18, 32: 24,
    }


def test_support_is_separate_from_effect_direction_and_has_no_effect_floor() -> None:
    insufficient = C.classify_primary_deltas([1.0] * 7)
    assert insufficient["status"] == "INSUFFICIENT_COMMON_EXPOSURE_SUPPORT_NO_EFFECT_SIGN_CLAIM"
    assert insufficient["direction_evaluated"] is False
    positive = C.classify_primary_deltas([1.0] * 6 + [-1.0] * 2)
    assert positive["status"] == "DEVELOPMENT_GRADE_POSITIVE_DESCENDANT_ANCESTRY_EFFECT"
    assert positive["development_grade_positive_effect"] is True
    assert positive["effect_size_floor"] is None
    failed = C.classify_primary_deltas([1.0] * 5 + [-1.0] * 3)
    assert failed["status"] == "COMMON_EXPOSURE_SUPPORTED_POSITIVE_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED"
    for result in (insufficient, positive, failed):
        assert result["selection_qualification"] is result["V7_authorized"] is False


def test_study_local_ancestry_credit_uses_single_copy_and_two_parent_average() -> None:
    credits = {1: 1.0, 2: 0.0}
    events = BirthAncestryEventBatch(
        tick=4,
        child_entity_ids=np.asarray([3, 4], dtype=np.uint64),
        child_subject_ids=np.asarray([30, 40], dtype=np.uint64),
        genetic_parent_count=np.asarray([1, 2], dtype=np.uint8),
        genetic_parent_entity_ids=np.asarray([[1, 0], [1, 2]], dtype=np.uint64),
        genetic_parent_subject_ids=np.asarray([[10, 0], [10, 20]], dtype=np.uint64),
    )
    mass, pairs = R._apply_ancestry_events(credits, events)
    assert credits[3] == 1.0 and credits[4] == 0.5
    assert mass == 1.5 and pairs == 1


def test_runner_source_preserves_common_prehistory_and_raw_only_boundary() -> None:
    text = (HERE / "run_panel.py").read_text(encoding="utf-8")
    required = (
        "apply_reproduction_genetic_exchange",
        "schema=PAIRING_ENABLED_SCHEMA",
        "return requests",
        "tick_start.sechk",
        "source.save_full_checkpoint(rolling)",
        "disabled landmark replay is not exact to discarded scout step",
        "materialize_birth_ancestry_events",
        "scientific_assessment_performed\": False",
        "automatic rerun",
    )
    assert all(token in text for token in required)
    assert "lineage_id[" not in text and ".lineage_id" not in text
    assert "mate_preference" not in text and "pairing_radius" not in text


def test_independent_assessor_is_single_use_and_never_qualifies_selection_or_v7() -> None:
    text = (HERE / "independent_assessment.py").read_text(encoding="utf-8")
    assert "classify_primary_deltas" in text
    assert "independent assessment is single-use" in text
    assert '"selection_qualification": False' in text
    assert '"V7_authorized": False' in text
    assert "INSUFFICIENT_COMMON_EXPOSURE" not in text  # classification remains single-owned by contract.py


def test_frozen_target_verifies_and_preregistration_remains_zero_world() -> None:
    target = HERE / "target.json"
    assert target.is_file()
    info = C.verify_target(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    assert info["source_count"] == 32
    assert payload["mechanical_preflight"] == {
        "preregistration_simulation_runs": 0,
        "preregistration_simulation_step_calls": 0,
        "formal_result_root_absent": True,
        "shared_runtime_change": False,
    }
    assert payload["execution_contract"]["single_use_result_root"] is True
    assert payload["selection_qualification"] is payload["V7_authorized"] is False
