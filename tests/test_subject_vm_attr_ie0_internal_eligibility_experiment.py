from pathlib import Path
import json

from se.experiments import subject_vm_internal_cognitive_eligibility_attr_ie0 as exp


def test_attr_ie0_record_supports_frozen_two_depth_gates(tmp_path: Path) -> None:
    record=exp.run_record(project=Path('.'),seed=72501,target_sha256='diagnostic-only',output_root=tmp_path)
    assert record['assessment']['supported']
    assert len(record['assessment']['gates']) == 9
    assert all(record['assessment']['gates'].values())


def test_attr_ie0_target_payload_is_stop_first() -> None:
    payload=exp.target_payload()
    keys=list(payload)
    assert keys.index('stop_conditions') < keys.index('support_conditions') < keys.index('protocol') < keys.index('interpretation')
    assert payload['development_seeds'] == [72601,72602,72603,72604]
    assert payload['diagnostic_seed_family_excluded'] == '725xx'


def test_attr_ie0_cut_preserves_earlier_credit_and_removes_deeper_credit(tmp_path: Path) -> None:
    r=exp.run_record(project=Path('.'),seed=72502,target_sha256='diagnostic-only',output_root=tmp_path)
    intact=r['intact']; cut=r['internal_eligibility_cut']
    assert all(x != 0.0 for x in [row[0] for row in intact['learned_after_feedback']])
    assert [row[0] for row in intact['learned_after_feedback']] == [row[0] for row in cut['learned_after_feedback']]
    assert all(row[1] != 0.0 for row in intact['learned_after_feedback'])
    assert all(row[1] == 0.0 for row in cut['learned_after_feedback'])
