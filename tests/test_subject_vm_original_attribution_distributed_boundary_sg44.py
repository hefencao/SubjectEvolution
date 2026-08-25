import hashlib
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
    text=Path('docs/alignment/ATTRIBUTION_PREDICTION_STAGE_BOUNDARY.md').read_text(encoding='utf-8')
    assert '显式 prediction layer 与 attribution 是不同的研究阶段' in text
    assert '资格不得从 attribution 自动跨越到 prediction、generalization 或 topology' in text


def test_sg44_formal_runner_is_direct_full_rerun_and_no_pipe() -> None:
    source=Path('studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/run_formal_fresh_processes.py').read_text(encoding='utf-8')
    assert 'requires an empty output-root' in source
    assert 'stderr=logh' in source
    assert 'stderr=subprocess.PIPE' not in source
    assert 'tempfile.mkdtemp' in source


def test_sg44_frozen_formal_evidence_keeps_source_fixture_and_claim_identity() -> None:
    target_path=Path('protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json')
    target=json.loads(target_path.read_text(encoding='utf-8'))
    report=json.loads(Path('studies/d1z_subject_vm_original_attribution_distributed_boundary_sg44_v1/formal/formal_report.json').read_text(encoding='utf-8'))
    bindings=target['bindings']
    frozen_paths={
        'sg44_source_sha256': Path('src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py'),
        'sg38_source_sha256': Path('src/se/experiments/subject_vm_original_thought_attribution_sg38.py'),
        'sg38_formal_report_sha256': Path('studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_report.json'),
        'sg43_semantic_review_sha256': Path('studies/d1z_subject_vm_original_attribution_zero_target_counterevidence_sg43_v1/development/SEMANTIC_REVIEW.md'),
    }
    for key,path in frozen_paths.items():
        assert bindings[key] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert report['target_sha256'] == hashlib.sha256(target_path.read_bytes()).hexdigest()
    assert report['record_count'] == 160
    assert report['source_count'] == 8
    assert report['qualified_source_count'] == 7
    # The active alignment owner is intentionally stable and result-free; the frozen claim remains in its result owner.
    assert len(bindings['stage_authority_sha256']) == 64
    stage=Path('docs/alignment/THOUGHT_ATTRIBUTION_MAINLINE.md').read_text(encoding='utf-8')
    result=Path('docs/results/SG44_DISTRIBUTED_THOUGHTEVENT_ATTRIBUTION_FORMAL.md').read_text(encoding='utf-8')
    assert '本文件只有在跨迭代解释边界真正改变时才修改' in stage
    assert '现有 Subject Graph 在不增加新网络层时，已资格 bounded distributed ThoughtEvent attribution' in result
    assert '7/8 source' in result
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
