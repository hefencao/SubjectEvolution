from dataclasses import replace
from pathlib import Path

from se.cfg import load_config
from se.experiments.subject_vm_controlled_value_temporal_attribution_sg30 import (
    ARMS,
    BASE_CONFIG,
    DEVELOPMENT_SEEDS,
    Parameters,
    _cue_pair,
    _run_record,
    _source_assessment,
)


def test_sg30_cue_pair_is_exact_balanced_cross_product() -> None:
    import numpy as np

    entity_ids = np.arange(1, 33, dtype=np.uint64)
    a, b = _cue_pair(DEVELOPMENT_SEEDS[0], 0, entity_ids)
    cells = {(x, y): int(np.count_nonzero((a == x) & (b == y))) for x in (-1.0, 1.0) for y in (-1.0, 1.0)}
    assert set(cells.values()) == {8}


def test_sg30_causal_world_bit_does_not_enter_pre_feedback_history() -> None:
    base = load_config(Path(BASE_CONFIG))
    # Focused test uses one episode; the registered study keeps 48.  This tests
    # the causal-world isolation invariant without rerunning the whole panel.
    p = Parameters(seeds=(DEVELOPMENT_SEEDS[0],), training_episodes=1)
    a = _run_record(
        base, seed=p.seeds[0], recoding="move-pair", causal_stage="stage-a",
        arm="intact", p=p,
    )
    b = _run_record(
        base, seed=p.seeds[0], recoding="move-pair", causal_stage="stage-b",
        arm="intact", p=p,
    )
    assert a["first_pre_outcome_history_sha256"] == b["first_pre_outcome_history_sha256"]
    for record in (a, b):
        assert record["causal_stage_enters_subject_path"] is False
        assert record["subject_path_uses_a7_or_causal_resolver"] is False
        assert record["subject_path_uses_candidate_or_current_field"] is False
        assert record["subject_path_uses_correct_action_write"] is False


def _synthetic_record(*, causal_gain: float = 0.2, noncausal_gain: float = 0.0, edge: float = 0.2, history: str = "same") -> dict:
    return {
        "first_pre_outcome_history_sha256": history,
        "pair_action_exposure_fraction": 1.0,
        "terminal_recall_rows": {"stage-a": 32, "stage-b": 32},
        "expected_terminal_recall_rows_per_stage": 32,
        "causal_gain": causal_gain,
        "noncausal_gain": noncausal_gain,
        "attribution_margin": causal_gain - noncausal_gain,
        "causal_edge_alignment": edge,
        "noncausal_edge_alignment": 0.0,
    }


def test_sg30_development_assessment_is_nonformal() -> None:
    p = replace(Parameters(), seeds=(DEVELOPMENT_SEEDS[0],), training_episodes=1)
    records = {}
    for recoding in ("move-pair", "state-pair"):
        for stage in ("stage-a", "stage-b"):
            records[f"{recoding}|intact|{stage}"] = _synthetic_record()
            records[f"{recoding}|feedback-holder-shuffle|{stage}"] = _synthetic_record(causal_gain=0.0, edge=0.0)
            records[f"{recoding}|zero-recall-content|{stage}"] = _synthetic_record(causal_gain=0.0, edge=0.0)
            records[f"{recoding}|plasticity-write-cut|{stage}"] = _synthetic_record(causal_gain=0.0, edge=0.0)
    assessment = _source_assessment(p.seeds[0], records, p)
    assert assessment["seed"] == p.seeds[0]
    assert set(assessment["recodings"]) == {"move-pair", "state-pair"}
    assert all(set(item["worlds"]) == {"stage-a", "stage-b"} for item in assessment["recodings"].values())

