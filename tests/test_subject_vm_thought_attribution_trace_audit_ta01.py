from __future__ import annotations
import json
from pathlib import Path

from se.experiments import subject_vm_original_thought_attribution_sg38 as sg38
from se.experiments import subject_vm_thought_attribution_trace_audit_ta01 as ta

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'studies/d1z_subject_vm_thought_attribution_trace_audit_ta01_v1/target.json'

def test_target_verifies_and_uses_frozen_sg44_panel() -> None:
    out=ta.verify_target(project=ROOT,target=TARGET)
    assert out['status']=='VERIFIED'
    target=json.loads(TARGET.read_text())
    assert len(target['seeds'])==8
    assert target['trace_contract']['subject_path_changed'] is False
    assert target['trace_contract']['arbitrary_history_claim'] is False

def test_observer_trace_preserves_sg38_record_and_recovers_tick_credit(tmp_path:Path) -> None:
    target=json.loads(TARGET.read_text())
    seed=int(target['seeds'][0]); world='exposure-causal'; rec='rest-contained'
    traced=ta.run_trace_record(seed=seed,world=world,recoding=rec,runtime_dir=tmp_path/'traced',target=target)
    plain=sg38._run_record(seed=seed,world=world,recoding=rec,arm='intact',runtime_dir=tmp_path/'plain',p=sg38.Parameters(seeds=(seed,)))
    assert traced['raw_sg38_record']==plain
    assert len(traced['episodes'])==48
    for row in traced['episodes']:
        assert row['stages']['stage-a']['thought_tick'] <= row['feedback_event_tick']
        assert row['stages']['stage-b']['thought_tick'] <= row['feedback_event_tick']
        assert row['stages'][row['causal_stage']]['action_event_id']==row['raw_expected'] if 'raw_expected' in row else True
