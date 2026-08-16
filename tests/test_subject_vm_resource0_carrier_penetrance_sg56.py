from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

from se.experiments import subject_vm_resource0_carrier_penetrance_sg56 as sg56


def test_sg56_contract_changes_only_horizon_from_sg14() -> None:
    payload = sg56.target_payload()
    assert payload['base_sg14_horizon_ticks'] == 240
    assert payload['horizon_ticks'] == 960
    assert payload['checkpoint_ticks'] == [240, 480, 720, 960]
    assert payload['development_success_threshold'] is None
    audit = payload['route_audit']
    assert audit['sg55_formal_replaced'] is False
    assert audit['sg14_world_changed'] is False
    assert audit['sg14_mutation_changed'] is False
    assert audit['sg14_learning_changed'] is False
    assert audit['sg14_selection_changed'] is False
    assert audit['donor_panel_present'] is False
    assert audit['physical_attribution_fixture_present'] is False


def test_distribution_reports_population_prevalence_without_filtering_zero() -> None:
    row = sg56._distribution([2.0, -1.0, 0.0, 0.0])
    assert row['positive'] == 1
    assert row['negative'] == 1
    assert row['zero'] == 2
    assert row['carrier_prevalence'] == 0.5
    assert row['positive_prevalence'] == 0.25
    assert row['negative_prevalence'] == 0.25


def test_target_is_frozen_and_verifiable() -> None:
    project = Path('.').resolve()
    target = project / 'studies/d1z_subject_vm_resource0_carrier_penetrance_sg56_v1/target.json'
    payload = json.loads(target.read_text(encoding='utf-8'))
    result = sg56.verify_target(project=project, target=target)
    assert result['status'] == 'VERIFIED'
    assert result['target_sha256'] == payload['canonical_sha256']
    assert len(payload['development_seeds']) == 4
    assert payload['expected_records'] == 8


def test_empty_runner_status_is_zero_of_eight(tmp_path: Path) -> None:
    project = Path('.').resolve()
    runner = project / 'studies/d1z_subject_vm_resource0_carrier_penetrance_sg56_v1/run_development_resumable_processes.py'
    proc = subprocess.run(
        [sys.executable, str(runner), 'status', '--project', str(project), '--output-root', str(tmp_path / 'out')],
        cwd=project,
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert payload['complete_records'] == 0
    assert payload['expected_records'] == 8
