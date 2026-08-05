from __future__ import annotations
import json
from pathlib import Path
from se.analysis.subject_vm_thought_event_t5_graph_transformation import assess
from se.cfg import load_config
from se.experiments.subject_vm_thought_event_t5_graph_transformation import ThoughtEventT5Parameters, run_thought_event_t5_study

def test_t5_base_config_has_required_graph_capacity_and_declared_only_recall() -> None:
    cfg=load_config('configs/mvp_short_subject_vm_thought_event_t5_graph_transformation.json')
    assert cfg.subject_vm.thought_event_enabled
    assert not cfg.subject_vm.thought_event_recall_enabled
    assert sum(region.node_capacity for region in cfg.subject_vm.regions) >= 11
    assert sum(region.edge_capacity for region in cfg.subject_vm.regions) >= 2

def test_t5_three_seed_smoke_reconstructs_graph_and_rejects_fixed_scalar(tmp_path: Path) -> None:
    root=tmp_path/'study'
    report=run_thought_event_t5_study('configs/mvp_short_subject_vm_thought_event_t5_graph_transformation.json',output_dir=root,overwrite=True,parameters=ThoughtEventT5Parameters(seeds=(12801,12802,12803),backend='cpu'))
    assert report['runtime_learning_mechanism_change'] is False
    result=assess(root/'study_report.json',output=tmp_path/'assessment.json',summary_output=tmp_path/'summary.md')
    assert result['passed'] is True
    assert result['transformation']['graph_mediated_parent_child_transformation_observed'] is True
    assert result['mechanism_contract']['fixed_scalar_recurrence_rejected_at_1e_5'] is True
    assert result['transformation']['cross_coordinate_composition_observed'] is False
    assert result['qualification']['formed_chain_of_thought_claim_authorized'] is False

def test_t5_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload=json.loads(Path('tests/fixtures/thought_event_t5_graph_transformation.json').read_text(encoding='utf-8'))
    assert payload['seeds'] == list(range(12801,12810))
    assert payload['status'] == 'qualified-fixed-graph-mediated-nonlinear-transformation-still-single-coordinate'
    assert payload['transformation']['graph_mediated_parent_child_transformation_observed'] is True
    assert payload['transformation']['cross_coordinate_composition_observed'] is False
    assert payload['qualification']['formal_nine_seed_panel'] is True
    assert payload['qualification']['formed_chain_of_thought_claim_authorized'] is False
    assert payload['qualification']['next_cross_coordinate_or_multi_source_audit_authorized'] is True
