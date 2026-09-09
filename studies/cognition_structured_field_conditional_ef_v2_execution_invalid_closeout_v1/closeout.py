from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v2 import contract

ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/cognition_structured_field_conditional_ef_donor_representation_v2')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'closeout.json'
EXPECTED_HEAD = '51d7540557c11a33930a9424c56b7f11fa74dead'
EXPECTED_TARGET = '310b9af94a147844a2f8abfe0ba82e69f4eb5db50e7ff2adea617bb7a6a36035'
EXPECTED_RUNNER = '6705d68bd622af5d502206efa0af276e39bddb35298f542b01f49e2468ace9c6'
EXPECTED_ASSESSOR = '0579b8e23827b021fa62e6ae24748ea47467932a83746d38dc53b76ab3352cb5'
NEXT = 'REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_HELDOUT_IDENTITY_LIFECYCLE_AFTER_V2_INVALID_SOURCE_FIRST'


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _raw_meta() -> list[dict[str, Any]]:
    result = []
    for path in sorted((ROOT / 'raw').glob('*.json')):
        value = json.loads(path.read_text(encoding='utf-8'))
        result.append({
            'name': path.name,
            'task': value['task'],
            'source_ordinal': int(value['source_ordinal']),
            'task_seed': int(value['task_seed']),
            'training_records': len(value['training_records']),
            'pretraining_readout': len(value['pretraining_readout']),
            'posttraining_readout': len(value['posttraining_readout']),
            'logical_task_step_calls': int(value['logical_task_step_calls']),
            'sha256': sha(path),
        })
    return result


def _expected_pre(task: str) -> int:
    return 1 if task == 'E' else 4


def build() -> dict[str, Any]:
    invocation = json.loads((ROOT / 'INVOCATION.json').read_text(encoding='utf-8'))
    invalid = json.loads((ROOT / 'EXECUTION_INVALID.json').read_text(encoding='utf-8'))
    raws = _raw_meta()
    invalid_units = invalid['invalid_units']
    post_stage_records = []
    for item in invalid_units:
        stem = f"{item['task']}_{int(item['source_ordinal']):03d}_{int(item['task_seed'])}"
        unit = ROOT / 'work' / stem
        pre = sorted((unit / 'readout_pre').glob('*'))
        post = sorted((unit / 'readout_post').glob('*'))
        post_stage_records.append({
            'task': item['task'],
            'source_ordinal': int(item['source_ordinal']),
            'task_seed': int(item['task_seed']),
            'error_type': item['error_type'],
            'error': item['error'],
            'pre_branch_count': len([p for p in pre if p.is_dir()]),
            'post_branch_count': len([p for p in post if p.is_dir()]),
        })

    runner_source = (contract.HERE / 'run_panel.py').read_text(encoding='utf-8')
    training_pos = runner_source.index('for episode in range(contract.H):')
    horizon_pos = runner_source.index('if int(sim.tick) != contract.WARMUP_STEPS_PER_UNIT + contract.H:')
    learned_post_pos = runner_source.index('learned_post = smoke._learned_state(sim, donor_id)')
    post_pos = runner_source.index('post = _readout(sim, unit_root / "readout_post", unit=unit, phase="post")')
    post_after_h128 = training_pos < horizon_pos < learned_post_pos < post_pos

    final_e = sum(x['task'] == 'E' for x in raws)
    final_f = sum(x['task'] == 'F' for x in raws)
    invalid_e = sum(x['task'] == 'E' for x in invalid_units)
    invalid_f = sum(x['task'] == 'F' for x in invalid_units)
    finalized_steps = sum(x['logical_task_step_calls'] for x in raws)
    all_invalid_pre_complete = all(
        x['pre_branch_count'] == _expected_pre(x['task']) for x in post_stage_records
    )
    all_invalid_entered_post = all(x['post_branch_count'] >= 1 for x in post_stage_records)
    all_raw_h128 = all(x['training_records'] == 128 for x in raws)
    # Entering readout_post is only possible after the frozen runner's H128 loop,
    # horizon check and learned_post capture. This establishes H128 completion for
    # invalid units without interpreting any scientific outcome.
    all_16_h128_completed = bool(all_raw_h128 and all_invalid_entered_post and post_after_h128)

    error_classes = {
        'retained_identity_stale_or_remapped': sum('retained entity identity is stale or remapped' in x['error'] for x in invalid_units),
        'observation_stale_identity': sum('observation refers to a stale entity identity' in x['error'] for x in invalid_units),
        'reference_identity_surface_drift': sum('reference identity surface drifted' in x['error'] for x in invalid_units),
        'fixed_entity_not_uniquely_live': sum('is not uniquely live' in x['error'] for x in invalid_units),
    }

    facts = {
        'root_consumed': ROOT.is_dir(),
        'invocation_head_exact': invocation['git_head'] == EXPECTED_HEAD,
        'target_exact': invocation['target_canonical_sha256'] == EXPECTED_TARGET,
        'max_workers16': invocation['max_workers'] == 16,
        'runner_identity_exact': sha(contract.HERE / 'run_panel.py') == EXPECTED_RUNNER,
        'assessor_identity_exact': sha(contract.HERE / 'assessor.py') == EXPECTED_ASSESSOR,
        'invalid_status_exact': invalid['status'] == 'EXECUTION_INVALID_NO_RERUN',
        'rerun_forbidden': invalid['resume_retry_replacement_forbidden'] is True,
        'final_raw_count9': invalid['final_raw_count'] == len(raws) == 9,
        'final_E7_F2': final_e == 7 and final_f == 2,
        'invalid_count7_E1_F6': len(invalid_units) == 7 and invalid_e == 1 and invalid_f == 6,
        'all_final_raw_H128_complete': all_raw_h128,
        'all_invalid_pre_readout_complete': all_invalid_pre_complete,
        'all_invalid_entered_post_readout': all_invalid_entered_post,
        'runner_post_readout_strictly_after_H128': post_after_h128,
        'all16_authoritative_H128_completed': all_16_h128_completed,
        'raw_panel_absent': not (ROOT / 'raw_panel.json').exists(),
        'assessment_absent': not (ROOT / 'assessment.json').exists(),
        'finalized_raw_steps1197': finalized_steps == 1197,
        'failure_family_is_heldout_identity_lifecycle': sum(error_classes.values()) == len(invalid_units),
    }

    out = {
        'schema': 'se-cognition-structured-field-conditional-ef-v2-execution-invalid-closeout-v1',
        'status': 'EXECUTION_INVALID_POST_H128_HELDOUT_IDENTITY_LIFECYCLE_NO_RERUN',
        'facts': facts,
        'fact_passed': sum(map(bool, facts.values())),
        'fact_total': len(facts),
        'invocation_sha256': sha(ROOT / 'INVOCATION.json'),
        'execution_invalid_sha256': sha(ROOT / 'EXECUTION_INVALID.json'),
        'raw_files': raws,
        'invalid_units': post_stage_records,
        'error_classes': error_classes,
        'final_raw_count': len(raws),
        'final_E_count': final_e,
        'final_F_count': final_f,
        'invalid_unit_count': len(invalid_units),
        'all16_authoritative_H128_completed': all_16_h128_completed,
        'finalized_raw_logical_steps': finalized_steps,
        'planned_panel_logical_steps': contract.TOTAL_STEP_BUDGET,
        'raw_panel_complete': False,
        'scientific_assessment_performed': False,
        'partial_raw_D_classification_forbidden': True,
        'result_root_consumed': True,
        'rerun_resume_replacement_forbidden': True,
        'root_cause': {
            'class': 'POST_H128_HELDOUT_FIXED_IDENTITY_LIFECYCLE_NOT_PRESERVED',
            'failure_boundary': 'post-training heldout readout after all authoritative H128 loops completed',
            'mechanical_explanation': (
                'The split E/F training fixture protects donor and currently active training targets, '
                'but does not keep remote heldout stable identities alive across 128 authoritative ticks. '
                'Ordinary death/row reuse can therefore make the frozen heldout entity IDs stale, remapped '
                'or absent when post-training readout begins.'
            ),
            'scientific_interpretation': (
                'Execution invalid. This is not an E/F Learning negative and not a recurrence of the '
                'first-policy-step/same-tick lifecycle defect fixed in v0.975/v0.976.'
            ),
        },
        'next_component': NEXT,
        'closeout_simulation_runs': 0,
        'closeout_simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'claim_boundary': (
            'Execution bookkeeping/forensic closeout only. Nine complete raw units and seven post-H128 '
            'failures are retained but the full panel is invalid, so no D classification or donor competence '
            'claim is permitted. The v2 root/seeds are permanently consumed.'
        ),
    }
    out['canonical_sha256'] = contract.canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value['fact_passed'] != value['fact_total']:
        raise RuntimeError([k for k, ok in value['facts'].items() if not ok])
    if value['scientific_assessment_performed'] or value['raw_panel_complete']:
        raise RuntimeError('invalid partial panel must remain unassessed/incomplete')
    if not value['result_root_consumed'] or not value['rerun_resume_replacement_forbidden']:
        raise RuntimeError('consumed namespace contract drift')


def main() -> None:
    value = build()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'status': value['status'],
        'facts': f"{value['fact_passed']}/{value['fact_total']}",
        'final_raw': value['final_raw_count'],
        'all16_H128': value['all16_authoritative_H128_completed'],
        'finalized_steps': value['finalized_raw_logical_steps'],
        'canonical_sha256': value['canonical_sha256'],
        'next': value['next_component'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
