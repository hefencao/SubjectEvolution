from __future__ import annotations

from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import (  # noqa: E402
    BASE_IDENTIFIED_SOURCE_COUNT,
    BASE_TARGET_SHA256,
    CONDITIONS,
    PANEL_SEEDS,
    PANEL_TICKS,
    THOUGHT_EVENT_CAPACITY,
    THOUGHT_EVENT_RETENTION_TICKS,
    assemble_panel,
    assess_pair,
    build_target,
    canonical_sha256,
    verify_target,
)


def _audit(*, cut: bool, update: int = 1, action_id: int = 3) -> dict[str, object]:
    return {
        "cumulative_updated_nodes": 0 if cut else update,
        "cumulative_updated_edges": 0,
        "cumulative_applied_l1_delta": 0.0 if cut else float(update),
        "active_entity_ids": [1, 2],
        "candidate_signature": [{"action_id": action_id}],
    }


def _record(
    *,
    seed: int,
    graph: str = "same",
    cut: bool = False,
    divergence: bool = False,
) -> dict[str, object]:
    records = []
    for tick in range(PANEL_TICKS):
        audit = _audit(cut=cut)
        if divergence and not cut and tick == PANEL_TICKS - 1:
            audit = _audit(cut=cut, action_id=5)
        records.append({"lifetime_audit": audit})
    return {
        "schema": "arm",
        "seed": seed,
        "condition": "feedback_plasticity_cut" if cut else "intact",
        "graph_initializer_sha256": graph,
        "lifecycle_safe_execution": True,
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "tick_records": records,
    }


def test_pair_requires_cut_zero_write_update_and_divergence() -> None:
    pair = assess_pair(
        _record(seed=91701, divergence=True),
        _record(seed=91701, cut=True),
    )
    assert pair["cut_zero_feedback_plasticity_writes"] is True
    assert pair["intact_natural_update_observed"] is True
    assert pair["trajectory_divergence_observed"] is True
    assert pair["ordinary_plasticity_causal_cut_replicated"] is True
    assert pair["natural_lifetime_learning_qualification"] is False


def test_pair_without_divergence_is_not_identified() -> None:
    pair = assess_pair(_record(seed=91702), _record(seed=91702, cut=True))
    assert pair["intact_natural_update_observed"] is True
    assert pair["trajectory_divergence_observed"] is False
    assert pair["ordinary_plasticity_causal_cut_replicated"] is False


def test_pair_rejects_identity_and_coverage_gaps() -> None:
    with pytest.raises(ValueError, match="initial graph hash"):
        assess_pair(_record(seed=91703, graph="a"), _record(seed=91703, graph="b", cut=True))
    short = _record(seed=91704)
    short["tick_records"] = short["tick_records"][:-1]
    with pytest.raises(ValueError, match="tick coverage"):
        assess_pair(short, _record(seed=91704, cut=True))


def test_pair_rejects_lifecycle_preflight_mismatch() -> None:
    broken = _record(seed=91705)
    broken["thought_event_capacity_per_subject"] = 12
    with pytest.raises(ValueError, match="lifecycle preflight mismatch"):
        assess_pair(broken, _record(seed=91705, cut=True))


def test_assemble_panel_reports_descriptive_reference_only() -> None:
    pairs = []
    for seed in PANEL_SEEDS:
        identified = seed == PANEL_SEEDS[0]
        pair = assess_pair(
            _record(seed=seed, divergence=identified),
            _record(seed=seed, cut=True),
        )
        pairs.append(pair)
    report = assemble_panel(pairs)
    assert report["status"] == "CAUSAL_CUT_DIVERGENCE_REPLICATED_IN_FRESH_SUBSET"
    assert report["causal_cut_replicated_source_count"] == 1
    assert report["lifecycle_safe_execution_source_count"] == len(PANEL_SEEDS)
    assert report["thought_event_capacity_per_subject"] == THOUGHT_EVENT_CAPACITY
    assert report["thought_event_retention_ticks"] == THOUGHT_EVENT_RETENTION_TICKS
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
    assert tuple(info["conditions"]) == CONDITIONS
