from pathlib import Path
from se.experiments.subject_vm_original_attribution_zero_target_counterevidence_sg43 import (
    DEVELOPMENT_SEEDS, TRAINING_EPISODES, SCHEMES,
)


def test_sg43_preregistered_contract_is_parameter_free_and_proxy_free() -> None:
    assert DEVELOPMENT_SEEDS == (43101,43102)
    assert TRAINING_EPISODES == 192
    assert SCHEMES == ("fixed-step","inverse-sqrt-feedback-count","zero-target-eligibility-counterevidence")
    source=Path('src/se/experiments/subject_vm_original_attribution_zero_target_counterevidence_sg43.py').read_text(encoding='utf-8')
    assert '1.0-eta*np.square(eligibility)' in source
    assert 'causal_identity_observed":False' in source
    assert 'action_identity_observed":False' in source
    assert 'loss_field_observed":False' in source
    assert 'shared_runtime_changed":False' in source


def test_sg43_does_not_mutate_shared_plasticity_source() -> None:
    source=Path('src/se/experiments/subject_vm_original_attribution_zero_target_counterevidence_sg43.py').read_text(encoding='utf-8')
    assert 'feedback_plasticity.py' not in source
    assert 'edge_learned_forward_gate_delta' in source


def test_sg43_local_runner_has_no_resume_or_stderr_pipe() -> None:
    source=Path('studies/d1z_subject_vm_original_attribution_zero_target_counterevidence_sg43_v1/run_development_fresh_processes.py').read_text(encoding='utf-8')
    assert 'requires an empty output-root' in source
    assert 'stderr=log_handle' in source
    assert 'stderr=subprocess.PIPE' not in source
    assert 'tempfile.mkdtemp' in source


def test_sg43_frozen_development_is_legacy_exclusivity_diagnostic_only() -> None:
    import json
    report = json.loads(Path(
        'studies/d1z_subject_vm_original_attribution_zero_target_counterevidence_sg43_v1/development/development_report.json'
    ).read_text(encoding='utf-8'))
    assert report['record_count'] == 24
    assert report['formal_authorization_preregistered_condition_met'] is True
    review = Path(
        'studies/d1z_subject_vm_original_attribution_zero_target_counterevidence_sg43_v1/development/SEMANTIC_REVIEW.md'
    ).read_text(encoding='utf-8')
    assert 'authorization **暂停**' in review
    assert '不授权 SG-43 formal' in review
    stage = Path('docs/alignment/ATTRIBUTION_PREDICTION_STAGE_BOUNDARY.md').read_text(encoding='utf-8')
    assert '归因研究的稳定目标不是把网络改成某个 benchmark 的最优形态' in stage
    assert '显式 prediction layer 与 attribution 是不同的研究阶段' in stage
    assert 'secondary cause 非零不自动等于串扰' in stage
