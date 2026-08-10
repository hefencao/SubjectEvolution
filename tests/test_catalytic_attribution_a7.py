from __future__ import annotations

from pathlib import Path

from se.experiments.catalytic_attribution_a7_reception_binding import (
    DEVELOPMENT_TICK_OFFSETS,
    Parameters,
    _source,
)


def test_cat_a7_development_source_closes_same_tick_future_steal(tmp_path: Path) -> None:
    result = _source(
        source_index=0,
        seed=7991,
        tick_offset=DEVELOPMENT_TICK_OFFSETS[0],
        runtime_root=tmp_path,
        p=Parameters(),
    )
    assert result["source_qualified"] is True, result["gates"]
    assert all(result["gates"].values())
    post = [
        row for row in result["records"]
        if row["arm"] == "post-consequence-same-tick-supersession"
        and row["evaluator_conditioning_event_id"] != 0
    ]
    assert post
    assert all(row["naive_current_candidate_event_id"] == row["post_effect_event_id"] for row in post)
    assert all(row["selected_candidate_event_id"] == row["source_event_id"] for row in post)
    assert all(row["selected_candidate_event_id"] != row["post_effect_event_id"] for row in post)
