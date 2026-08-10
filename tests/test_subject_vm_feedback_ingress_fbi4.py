from pathlib import Path

from se.experiments import subject_vm_feedback_ingress_fbi4_correspondence_selection as fbi4
from se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover import _base_config

ROOT=Path(__file__).resolve().parents[1]

def test_fbi4_frozen_target():
    p=fbi4.Parameters(); p.validate()
    assert len(fbi4.SEEDS)==8 and len(set(fbi4.SEEDS))==8
    assert fbi4.SEEDS == fbi4._derived_seeds()
    assert fbi4.ARMS[0]!=fbi4.ARMS[1]
    assert fbi4.verify_target(ROOT/'protocols/targets/subject_vm_feedback_ingress_fbi4_correspondence_selection_v1.json')['passed']

def test_fbi4_contribution_rate_uses_actual_activated_rows():
    assert fbi4._contribution_rate(12, 48) == 0.25
    assert fbi4._contribution_rate(12, 24) == 0.5
    assert fbi4._contribution_rate(0, 0) == 0.0

def test_fbi4_source_reuses_zero_path_neutrality(tmp_path):
    merged=tmp_path/'merged.json'
    base=_base_config(
        ROOT/'studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json',
        ROOT/'configs/mvp_small.json',
        merged,
        fbi4._i3p(),
    )
    source=fbi4._source(base,fbi4.SEEDS[0],tmp_path/'seed',fbi4.Parameters())
    assert all(source['source_neutrality'].values())
    assert source['scaffold']['founder_feedback_paths_total'] == 0
    assert Path(source['checkpoint']).exists()
