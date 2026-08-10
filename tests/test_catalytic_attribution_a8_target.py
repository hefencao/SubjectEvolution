from __future__ import annotations

from pathlib import Path

from se.experiments.catalytic_attribution_a8_consequence_content import verify_target


def test_cat_a8_target_is_frozen_and_valid() -> None:
    target = Path('protocols/targets/catalytic_attribution_a8_consequence_content_v1.json')
    result = verify_target(target)
    assert result['valid'] is True, result['checks']
