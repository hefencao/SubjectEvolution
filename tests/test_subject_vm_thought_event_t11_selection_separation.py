from __future__ import annotations
import json
from pathlib import Path
from se.analysis.subject_vm_thought_event_t11_selection_separation import assess
from se.experiments.subject_vm_thought_event_t11_selection_separation import ThoughtEventT11Parameters, run_t11_study

CONFIG='configs/mvp_short_subject_vm_thought_event_t11_selection_separation.json'

def test_t11_three_seed_smoke_separates_downstream_response_and_cost_failure(tmp_path: Path) -> None:
    report=run_t11_study(CONFIG,output_dir=tmp_path/'study',parameters=ThoughtEventT11Parameters(seeds=(13401,13402,13403)),overwrite=True)
    result=assess(tmp_path/'study/study_report.json',output=tmp_path/'assessment.json',summary_output=tmp_path/'summary.md')
    assert report['shared_source_contract']['all_arms_restore_exact_same_snapshot'] is True
    assert result['passed'] is True
    assert result['selection_separation']['experimental_downstream_selection_response_observed'] is True
    assert result['cost_axis']['cost_variant_seed_count'] == 0
    assert result['cost_axis']['cost_conditioned_arm_matches_neutral_on_constant_cost_sources'] is True
    assert result['qualification']['natural_selection_claim_authorized'] is False


def test_t11_same_seed_is_deterministic(tmp_path: Path) -> None:
    p=ThoughtEventT11Parameters(seeds=(13401,13402,13403))
    a=run_t11_study(CONFIG,output_dir=tmp_path/'a',parameters=p,overwrite=True)
    b=run_t11_study(CONFIG,output_dir=tmp_path/'b',parameters=p,overwrite=True)
    assert a['study_sha256']==b['study_sha256']


def test_t11_formal_fixture_freezes_nine_seed_boundary() -> None:
    payload=json.loads(Path('tests/fixtures/thought_event_t11_selection_separation.json').read_text(encoding='utf-8'))
    assert payload['seeds']==list(range(13401,13410))
    assert payload['passed'] is True
    assert payload['selection_separation']['experimental_downstream_selection_response_observed'] is True
    assert payload['cost_axis']['cost_mediated_selection_test_informative'] is False
    assert payload['qualification']['natural_selection_claim_authorized'] is False
