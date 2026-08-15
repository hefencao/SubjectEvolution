import json
from pathlib import Path

from se.experiments.subject_vm_original_attribution_distributed_boundary_sg44 import (
    FormalCriteria,
    build_observer,
)


def test_sg44_observer_recovers_distributed_reweight_without_rewriting_sg38() -> None:
    d=build_observer()
    assert d['status']=='OBSERVER-DISTRIBUTED-REWEIGHTING-SUPPORTED-IN-FROZEN-SG38'
    assert d['historical_sg38_qualified_source_count_unchanged']==0
    assert d['source_count']==8
    assert d['recoding_pair_count']==16
    assert d['positive_edge_reweight_pair_count']==16
    assert d['positive_physical_reweight_pair_count']==16
    assert d['distributed_boundary_supported_source_count']==8
    assert d['minimum_edge_reweight']>0.0
    assert d['minimum_physical_reweight']>0.0
    assert d['claim_boundary']['secondary_credit_required_to_be_zero'] is False
    assert d['claim_boundary']['sg38_historical_verdict_rewritten'] is False


def test_sg44_keeps_causal_floors_but_removes_exclusivity_requirement() -> None:
    c=FormalCriteria(); c.validate()
    assert c.causal_physical_gain_floor==0.20
    assert c.causal_edge_alignment_floor==0.25
    source=Path('src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py').read_text(encoding='utf-8')
    assert 'noncausal_gain_abs_ceiling' not in source
    assert 'attribution_margin_floor' not in source
    assert 'edge_reweight_exposure_to_defense' in source
    assert 'physical_reweight_exposure_to_defense' in source


def test_sg44_stage_authority_defers_prediction_layer() -> None:
    text=Path('docs/迭代/v0.193_归因能力边界与预测泛化阶段分层.md').read_text(encoding='utf-8')
    assert '显式 prediction layer 暂不进入 ATTR-01' in text
    assert '泛化学习 + 拓扑结构' in text


def test_sg44_formal_runner_is_direct_full_rerun_and_no_pipe() -> None:
    source=Path('studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/run_formal_fresh_processes.py').read_text(encoding='utf-8')
    assert 'requires an empty output-root' in source
    assert 'stderr=logh' in source
    assert 'stderr=subprocess.PIPE' not in source
    assert 'tempfile.mkdtemp' in source


def test_sg44_frozen_formal_target_verifies_and_keeps_network_unchanged() -> None:
    from se.experiments.subject_vm_original_attribution_distributed_boundary_sg44 import verify_formal_target
    result=verify_formal_target(target_path=Path('protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json'),project_root=Path('.'))
    assert result['passed'] is True
    assert result['formal_seed_count']==8
    assert result['expected_record_count']==160
    target=json.loads(Path('protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json').read_text(encoding='utf-8'))
    assert target['claim_boundary']['prediction_layer_added'] is False
    assert target['claim_boundary']['secondary_credit_required_to_be_zero'] is False


def test_sg44_frozen_formal_qualifies_bounded_distributed_attribution():
    import json
    from pathlib import Path
    assessment=json.loads(Path('studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/formal/formal_assessment.json').read_text(encoding='utf-8'))
    assert assessment['status']=='QUALIFIED-BOUNDED-DISTRIBUTED-THOUGHTEVENT-ATTRIBUTION'
    assert assessment['qualified'] is True
    assert assessment['qualified_source_count']==7
    assert assessment['required_source_count']==7
    assert assessment['claim_boundary']['prediction_layer_added'] is False
    assert assessment['claim_boundary']['secondary_credit_required_to_be_zero'] is False
