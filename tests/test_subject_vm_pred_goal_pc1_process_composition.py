from __future__ import annotations
import importlib.util, sys
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]/'studies'/'d1z_subject_vm_goal_process_composition_pgpc1_v1'
SPEC=importlib.util.spec_from_file_location('pred_goal_pc1_contract_test',HERE/'contract.py')
assert SPEC is not None and SPEC.loader is not None
contract=importlib.util.module_from_spec(SPEC); sys.modules[SPEC.name]=contract; SPEC.loader.exec_module(contract)


def test_pred_goal_pc1_parameters_are_frozen() -> None:
    contract.Parameters().validate()
    assert contract.DEVELOPMENT_SEEDS == tuple(range(74301,74309))
    assert contract.DIAGNOSTIC_SEEDS == tuple(range(74291,74301))


def test_pred_goal_pc1_process_credit_composes_goal_reentry() -> None:
    record=contract.run_record(seed=74291)
    assert record['assessment']['status']=='SUPPORTED'
    for rec in contract.RECODINGS:
        e=record['recodings'][rec]['process-credit']['evaluation']
        assert e['deferred_request_rate']==1.0
        assert e['reactive_request_rate']==0.0
        assert e['deferred_mae']<=contract.Parameters().deferred_mae_ceiling
        assert e['reactive_mae']<=contract.Parameters().reactive_mae_ceiling
        assert e['deferred_cut_mae']>=contract.Parameters().deferred_cut_mae_floor
        assert e['deferred_exact_goal_selection_rate']==1.0


def test_pred_goal_pc1_controls_are_not_equivalent() -> None:
    record=contract.run_record(seed=74292)
    for rec in contract.RECODINGS:
        by=record['recodings'][rec]
        assert by['shuffled-process']['evaluation']['deferred_mae']>=contract.Parameters().control_deferred_mae_floor
        assert by['process-cut']['evaluation']['deferred_mae']>=contract.Parameters().control_deferred_mae_floor
        terminal=by['terminal-only']['evaluation']
        assert terminal['deferred_mae']>=contract.Parameters().control_deferred_mae_floor or terminal['reactive_request_rate']>0.0 or terminal['reactive_mae']>contract.Parameters().reactive_mae_ceiling


def test_pred_goal_pc1_cli_wrappers_import_contract() -> None:
    import os, subprocess, sys
    env=os.environ.copy(); env['PYTHONPATH']=str(Path(__file__).resolve().parents[1]/'src')
    for name in ('run_development.py','independent_assessment.py'):
        result=subprocess.run([sys.executable,str(HERE/name),'--help'],env=env,capture_output=True,text=True,timeout=20)
        assert result.returncode==0, result.stderr
