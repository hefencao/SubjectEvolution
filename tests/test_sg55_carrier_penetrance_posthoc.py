from __future__ import annotations

import importlib.util
from pathlib import Path


def _analysis_module():
    path = Path('studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/posthoc_carrier_penetrance.py')
    spec = importlib.util.spec_from_file_location('sg55_carrier_penetrance_posthoc', path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_all_zero_sample_probability_is_hypergeometric_and_bounded() -> None:
    m = _analysis_module()
    p = m._all_zero_sample_probability(population=53, zero=51, sample_size=8)
    assert 0.71 < p < 0.72
    assert m._all_zero_sample_probability(population=8, zero=0, sample_size=8) == 0.0


def test_frozen_sg55_result_and_posthoc_boundary_are_preserved() -> None:
    import json

    root = Path('studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/final')
    assessment = json.loads((root / 'sg55_formal_assessment.json').read_text(encoding='utf-8'))
    diagnosis = json.loads((root / 'sg55_carrier_penetrance_posthoc.json').read_text(encoding='utf-8'))
    assert assessment['qualified'] is False
    assert assessment['qualified_source_count'] == 5
    assert assessment['required_source_count'] == 7
    assert diagnosis['formal_verdict_replaced'] is False
    assert diagnosis['diagnosis_boundary']['founder_dilution_alone_explains_failures'] is False
    assert all(all(v for v in source['rerun_identity'].values()) for source in diagnosis['sources'])
