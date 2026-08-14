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
    verify_target,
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



def test_sg30_formal_target_is_frozen_and_source_bound() -> None:
    target = Path("protocols/targets/subject_vm_controlled_value_temporal_attribution_sg30_v1.json")
    p, identity = verify_target(target)
    assert len(p.seeds) == 8
    assert p.required_source_count == 7
    assert p.causal_gain_floor == 0.20
    assert p.attribution_margin_floor == 0.15
    assert p.causal_edge_alignment_floor == 0.25
    assert p.noncausal_gain_abs_ceiling == 0.20
    assert p.control_gain_abs_ceiling == 0.15
    assert identity["target_schema"] == "se-subject-vm-controlled-value-temporal-attribution-sg30-target-v1"


def test_sg30_frozen_formal_result_preserves_qualified_boundary() -> None:
    import json

    path = Path(
        "studies/d1z_subject_vm_controlled_value_temporal_attribution_sg30_v1/formal/sg30_formal_assessment.json"
    )
    assessment = json.loads(path.read_text(encoding="utf-8"))
    assert assessment["status"] == "QUALIFIED-CONTROLLED-VALUE-GRAPH-NATIVE-TEMPORAL-ATTRIBUTION"
    assert assessment["qualified"] is True
    assert assessment["qualified_source_count"] == 7
    assert assessment["required_source_count"] == 7
    assert assessment["source_count"] == 8
    failed = [source for source in assessment["sources"] if not source["qualified"]]
    assert [source["seed"] for source in failed] == [1095288289]
    assert all(
        recoding["first_feedback_prehistory_exact_between_causal_worlds"]
        for source in assessment["sources"]
        for recoding in source["recodings"].values()
    )
    worlds = [
        world
        for source in assessment["sources"]
        for recoding in source["recodings"].values()
        for world in recoding["worlds"].values()
    ]
    assert sum(int(world["qualified"]) for world in worlds) == 31
    assert all(world["zero_recall_causal_gain"] == 0.0 for world in worlds)
    assert all(world["write_cut_causal_gain"] == 0.0 for world in worlds)
