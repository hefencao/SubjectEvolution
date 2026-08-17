import json
from pathlib import Path

import numpy as np

from se.experiments import subject_vm_prediction_selection_value_action_psv0 as sv0


def test_sv0_smoke_first_frozen_source_uses_whole_population_and_reciprocal_recoding():
    record = sv0._build_record(project=Path('.').resolve(), source_index=0, seed=999)
    assert record['population_count'] == 17
    assert record['positive_count'] == 5
    assert record['negative_count'] == 0
    assert record['zero_count'] == 12
    assert all(record['gates'].values())
    assert record['source_margins']['a0_plus']['intact_mean'] > 0.1
    assert record['source_margins']['a1_plus']['intact_mean'] < -0.1
    assert record['source_margins']['a0_plus']['sign_flip_mean'] < -0.1
    assert record['source_margins']['a1_plus']['sign_flip_mean'] > 0.1


def test_sv0_zero_negative_and_port_controls_are_not_cherrypicked():
    # Source 6 contains positive, negative and zero carriers and therefore tests
    # the whole-population / sign semantics boundary in one frozen source.
    record = sv0._build_record(project=Path('.').resolve(), source_index=6, seed=999)
    assert record['negative_count'] == 1
    assert record['zero_count'] == 18
    assert record['positive_count'] == 10
    assert all(record['gates'].values())
    negative = next(c for c in record['carriers'] if c['carrier_gate'] < 0)
    zero = next(c for c in record['carriers'] if c['carrier_gate'] == 0)
    assert negative['recodings']['a0_plus']['intact_margin'] < 0
    assert negative['recodings']['a1_plus']['intact_margin'] > 0
    assert zero['recodings']['a0_plus']['intact_margin'] == 0
    assert zero['recodings']['a1_plus']['intact_margin'] == 0
    for carrier in record['carriers']:
        for arm in carrier['recodings'].values():
            assert np.max(np.abs(arm['output_cut']['action_potentials'])) == 0
            assert arm['candidate_port_swap']['action_potentials'][sv0.ACTION_A] == arm['intact']['action_potentials'][sv0.ACTION_B]
            assert arm['candidate_port_swap']['action_potentials'][sv0.ACTION_B] == arm['intact']['action_potentials'][sv0.ACTION_A]


def test_sv0_target_roundtrip(tmp_path: Path):
    out = tmp_path / 'target.json'
    w = sv0.write_target(project=Path('.').resolve(), output=out)
    v = sv0.verify_target(project=Path('.').resolve(), target=out)
    assert w['target_sha256'] == v['target_sha256']
    doc = json.loads(out.read_text(encoding='utf-8'))
    assert len(doc['source_manifest']) == 8
    assert doc['source_manifest'][6]['negative_count'] == 1
