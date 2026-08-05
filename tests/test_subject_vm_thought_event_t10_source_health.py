from __future__ import annotations
import json
from pathlib import Path
from se.analysis.subject_vm_thought_event_t10_source_health import assess
from se.experiments.subject_vm_thought_event_t10_source_health import ThoughtEventT10Parameters, run_t10_study

def test_t10_three_seed_smoke_qualifies_controlled_source_health(tmp_path: Path) -> None:
    report=run_t10_study('configs/mvp_short_subject_vm_thought_event_t10_source_health.json',output_dir=tmp_path/'study',parameters=ThoughtEventT10Parameters(seeds=(13301,13302,13303)),overwrite=True)
    result=assess(tmp_path/'study/study_report.json',output=tmp_path/'assessment.json',summary_output=tmp_path/'summary.md')
    assert report['interpretation_boundary']['ecological_fitness_or_selection_test'] is False
    assert result['passed'] is True
    assert result['status']=='qualified-controlled-source-health-with-multigeneration-hereditary-variation'
    assert result['source_health_contract']['stable_population_through_four_replacements']
    assert result['source_health_contract']['inherited_variants_persist_without_remutation']
    assert result['source_health_contract']['selection_enabled'] is False
    assert result['qualification']['natural_selection_claim_authorized'] is False

def test_t10_same_seed_is_deterministic(tmp_path: Path) -> None:
    p=ThoughtEventT10Parameters(seeds=(13301,13302,13303))
    a=run_t10_study('configs/mvp_short_subject_vm_thought_event_t10_source_health.json',output_dir=tmp_path/'a',parameters=p,overwrite=True)
    b=run_t10_study('configs/mvp_short_subject_vm_thought_event_t10_source_health.json',output_dir=tmp_path/'b',parameters=p,overwrite=True)
    assert a['study_sha256']==b['study_sha256']

def test_t10_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload=json.loads(Path('tests/fixtures/thought_event_t10_source_health.json').read_text(encoding='utf-8'))
    assert payload['seeds']==list(range(13301,13310))
    assert payload['passed'] is True
    assert payload['source_health_contract']['selection_enabled'] is False
    assert payload['qualification']['multi_head_authorized'] is False
