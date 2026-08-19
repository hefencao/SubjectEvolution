from pathlib import Path
import importlib.util
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
CONTRACT=ROOT/'studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/contract.py'
spec=importlib.util.spec_from_file_location('attr_lq1f_contract',CONTRACT); mod=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(mod)

def test_lq1f_formal_contract_is_fresh_and_unchanged_from_supported_development_gates() -> None:
    payload=mod.target_payload()
    assert payload['evidence_class']=='FORMAL'
    assert payload['formal_seeds']==list(range(73801,73809))
    assert payload['required_supported_sources']==7
    assert payload['parameters']=={
        'training_episodes':96,'paired_probe_draws':24,'max_microsteps':1,
        'causal_combined_alignment_floor':0.25,'pair_action_fraction_floor':0.98,
    }
    prior=payload['prior_development']
    assert prior['supported_source_count']==7 and prior['source_count']==8
    assert prior['failed_source']==73702
    assert prior['gate_changes_after_development'] is False
    assert set(payload['formal_seeds']).isdisjoint(set(payload['excluded_prior_seeds']))

def test_lq1f_target_verifies_and_binds_development_evidence() -> None:
    target=ROOT/'studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/target.json'
    report=mod.verify_target(project=ROOT,target=target)
    assert report['status']=='VERIFIED'
    payload=json.loads(target.read_text())
    assert payload['prior_development']['target_sha256']=='f5f067dcdc3ddbe76cd50b97abb1b25ac738922d0e0f71ce2143a9e40d7036c8'
    assert payload['prior_development']['development_report_sha256']=='8445a16c9812ca95243214a152e0b1ed11616c09d29e6effe43b15dbdf66479f'
    assert payload['formal_evidence'] is True


def test_lq1f_formal_runner_rejects_nonempty_output_root(tmp_path: Path) -> None:
    occupied=tmp_path/'occupied'; occupied.mkdir(); (occupied/'partial.json').write_text('{}\n',encoding='utf-8')
    script=ROOT/'studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/run_formal.py'
    target=ROOT/'studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/target.json'
    completed=subprocess.run(
        [sys.executable,str(script),'--project',str(ROOT),'--target',str(target),'--output-root',str(occupied),'--max-workers','1'],
        cwd=ROOT,env={**__import__('os').environ,'PYTHONPATH':str(ROOT/'src')},capture_output=True,text=True,
    )
    assert completed.returncode != 0
    assert 'partial resume/overwrite is forbidden' in completed.stderr
