import json
from pathlib import Path


def test_sg42_frozen_development_stops_exponent_search() -> None:
    report=json.loads(Path('studies/d1z_subject_vm_original_attribution_stochastic_exponent_sg42_v1/development/sg42_development_report.json').read_text(encoding='utf-8'))
    assert report['record_count'] == 32
    by={row['scheme']:row for row in report['summaries']}
    half=by['inverse-sqrt-feedback-count']
    three=by['inverse-three-quarter-feedback-count']
    one=by['inverse-feedback-count']
    assert three['mean_absolute_noncausal_edge_alignment'] < half['mean_absolute_noncausal_edge_alignment']
    assert three['mean_absolute_noncausal_physical_gain'] < half['mean_absolute_noncausal_physical_gain']
    assert three['causal_edge_floor_pass_count'] == 0
    assert one['causal_edge_floor_pass_count'] == 0
    assert three['pre_delayed_write_exact_count'] == 8
