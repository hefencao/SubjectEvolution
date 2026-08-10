from __future__ import annotations

from pathlib import Path

from se.experiments.catalytic_attribution_a8_consequence_content import (
    DEVELOPMENT_TICK_OFFSETS,
    Parameters,
    _source,
)


def test_cat_a8_development_source_preserves_direction_without_valence(tmp_path: Path) -> None:
    result = _source(
        source_index=0,
        seed=8991,
        tick_offset=DEVELOPMENT_TICK_OFFSETS[0],
        runtime_root=tmp_path,
        p=Parameters(),
    )
    assert result['source_qualified'] is True, result['gates']
    assert all(result['gates'].values())
    pairs = [pair for pair in result['pairs'] if pair['transfer'].get('success') and pair['deposit'].get('success')]
    assert pairs
    assert all(pair['transfer']['legacy_carrier'] == pair['deposit']['legacy_carrier'] for pair in pairs)
    assert all(pair['transfer']['signed_carrier'][0][1] < 0 < pair['deposit']['signed_carrier'][0][1] for pair in pairs)
