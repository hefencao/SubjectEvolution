from __future__ import annotations
import json
from pathlib import Path
from se.analysis.subject_vm_thought_event_t4_delayed_utility import assess
from se.cfg import load_config
from se.experiments.subject_vm_thought_event_t4_delayed_utility import ThoughtEventT4Parameters, run_thought_event_t4_study

def test_t4_base_config_keeps_recall_arm_declared_only() -> None:
    cfg=load_config('configs/mvp_short_subject_vm_thought_event_t4_delayed_utility.json')
    assert cfg.subject_vm.thought_event_enabled
    assert not cfg.subject_vm.thought_event_recall_enabled

def test_t4_three_seed_smoke_recovers_hidden_cue_and_detects_echo(tmp_path: Path) -> None:
    root=tmp_path/'study'
    report=run_thought_event_t4_study('configs/mvp_short_subject_vm_thought_event_t4_delayed_utility.json',output_dir=root,overwrite=True,parameters=ThoughtEventT4Parameters(seeds=(12701,12702,12703),backend='cpu'))
    assert report['controlled_probe']['environment_or_reward_change'] is False
    result=assess(root/'study_report.json',output=tmp_path/'assessment.json',summary_output=tmp_path/'summary.md')
    assert result['passed'] is True
    assert result['delayed_information']['representational_recovery_qualified'] is True
    assert result['delayed_information']['ecological_or_behavioral_utility_qualified'] is False
    assert result['lineage_echo']['dominant_root_descendant_fraction'] == 1.0
    assert result['lineage_echo']['cross_coordinate_processing_observed'] is False
    assert result['qualification']['thought_chain_claim_authorized'] is False

def test_t4_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload=json.loads(Path('tests/fixtures/thought_event_t4_delayed_utility.json').read_text(encoding='utf-8'))
    assert payload['seeds'] == list(range(12701,12710))
    assert payload['status'] == 'qualified-content-specific-delayed-recovery-with-mechanical-lineage-echo'
    assert payload['delayed_information']['representational_recovery_qualified'] is True
    assert payload['qualification']['formal_nine_seed_panel'] is True
    assert payload['qualification']['ecological_utility_claim_authorized'] is False
    assert payload['qualification']['next_graph_transformation_audit_authorized'] is True
    assert payload['lineage_echo']['dominant_root_descendant_fraction'] == 1.0
