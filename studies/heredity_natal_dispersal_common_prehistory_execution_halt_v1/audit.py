from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v1')
LOG_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v1_logs')
TARGET = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/target.json'
RUNNER = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/run_panel.py'
TARGET_CANONICAL = '9f9d71b3f220dafcaf8b85cbb47365b834d80783a775d307d60c26a1b98c9bea'
TARGET_FILE_SHA = '0c70a634ca62f35b7025fe8abb5414ce685007e1cd5b1950c2aba574eacd3cb7'
SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-execution-halt-v1'
CLASSIFICATION = 'FORMAL_414XXX_HALTED_FROZEN_RUNNER_BRANCH_HORIZON_CONFIG_COMPARISON_DEFECT_NO_RERUN'
NEXT = 'REVIEW_NATAL_DISPERSAL_COMMON_PREHISTORY_RUNNER_HORIZON_REPAIR_SOURCE_FIRST'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _running_children() -> list[str]:
    out = subprocess.check_output(['ps', '-eo', 'comm=,args='], text=True)
    rows = []
    for raw in out.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        comm, _, args = stripped.partition(' ')
        if comm.startswith('python') and 'heredity_natal_dispersal_common_prehistory_causal_panel_v1/run_panel.py run-seed' in args:
            rows.append(args.strip())
    return rows


def audit() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    unsigned_target = {k: v for k, v in target.items() if k != 'canonical_sha256'}
    if target.get('canonical_sha256') != TARGET_CANONICAL or canonical(unsigned_target) != TARGET_CANONICAL or sha(TARGET) != TARGET_FILE_SHA:
        raise ValueError('frozen target identity drift')
    if not RESULT_ROOT.is_dir() or not LOG_ROOT.is_dir():
        raise ValueError('formal roots missing after launch')

    partial_dirs = sorted(p.name for p in RESULT_ROOT.glob('_partial_seed_*') if p.is_dir())
    final_dirs = sorted(p.name for p in RESULT_ROOT.glob('seed_*') if p.is_dir())
    expected_partial = [f'_partial_seed_{seed}' for seed in range(414101, 414117)]
    if partial_dirs != expected_partial:
        raise ValueError(f'unexpected partial source set: {partial_dirs}')
    if final_dirs:
        raise ValueError(f'unexpected final source after halt: {final_dirs}')

    stderr_files = sorted(LOG_ROOT.glob('seed_*.stderr.log'))
    stdout_files = sorted(LOG_ROOT.glob('seed_*.stdout.log'))
    nonempty_stderr = [p for p in stderr_files if p.stat().st_size > 0]
    if [p.name for p in nonempty_stderr] != ['seed_414114.stderr.log']:
        raise ValueError('unexpected stderr failure surface')
    failure_text = nonempty_stderr[0].read_text()
    required = (
        'RuntimeError: same-enabled branch config drift',
        'seed=args.seed',
    )
    if any(token not in failure_text for token in required):
        raise ValueError('failure traceback drift')
    runner_text = RUNNER.read_text()
    check = "if t.cfg != c.cfg or t.cfg != cfg:"
    if check not in runner_text:
        raise ValueError('frozen runner config check drift')
    restore = "Simulation.from_checkpoint(rolling, partial / 'T', backend='cpu', until_tick=final_tick)"
    if restore not in runner_text:
        raise ValueError('frozen runner horizon-override restore call drift')
    checkpointing = (PROJECT / 'src/se/runtime/checkpointing.py').read_text()
    if 'run_overrides["ticks"] = target' not in checkpointing:
        raise ValueError('checkpoint restore horizon override owner drift')

    running = _running_children()
    if running:
        raise RuntimeError(f'formal child still running: {running}')

    seed_result_files = sorted(RESULT_ROOT.glob('_partial_seed_*/seed_result.json'))
    execution = RESULT_ROOT / 'execution.json'
    assessment = RESULT_ROOT / 'assessment.json'
    artifact_manifest = RESULT_ROOT / 'artifact_manifest.json'
    unsigned = {
        'schema': SCHEMA,
        'classification': CLASSIFICATION,
        'frozen_target': {
            'canonical_sha256': TARGET_CANONICAL,
            'file_sha256': TARGET_FILE_SHA,
            'source_count': 32,
            'seed_family': '414101..414132',
        },
        'formal_invocation': {
            'requested_max_workers': 16,
            'formal_panel_invocation_count': 1,
            'orchestrator_exit_code': 1,
            'first_reported_failure_seed': 414114,
            'first_reported_failure_child_rc': 1,
            'automatic_rerun_resume_overwrite': False,
        },
        'mechanical_state_after_halt': {
            'partial_source_count': len(partial_dirs),
            'partial_sources': [int(name.rsplit('_', 1)[1]) for name in partial_dirs],
            'final_source_count': len(final_dirs),
            'seed_result_files_in_partials': [str(p.relative_to(RESULT_ROOT)) for p in seed_result_files],
            'stdout_log_count': len(stdout_files),
            'stderr_log_count': len(stderr_files),
            'nonempty_stderr_count': len(nonempty_stderr),
            'nonempty_stderr_files': [p.name for p in nonempty_stderr],
            'running_run_seed_process_count': 0,
            'execution_json_exists': execution.exists(),
            'assessment_json_exists': assessment.exists(),
            'artifact_manifest_exists': artifact_manifest.exists(),
        },
        'failure_identity': {
            'stderr_file': str(nonempty_stderr[0]),
            'stderr_sha256': sha(nonempty_stderr[0]),
            'runner_file_sha256': sha(RUNNER),
            'exception': 'RuntimeError: same-enabled branch config drift',
            'frozen_check': check,
            'restore_with_until_tick': True,
            'checkpoint_restore_owner': 'Simulation.from_checkpoint overrides cfg.run.ticks to until_tick',
            'diagnosis': 'T and C restored branches are intended to be equal to each other, but their run.ticks is source-specific final_tick. Comparing either restored branch config to the original fixed-horizon cfg without masking run.ticks is invalid.',
            'scientific_outcome_required_for_diagnosis': False,
        },
        'scientific_boundary': {
            'D_mix_values_read_for_execution_steering': False,
            'scientific_assessment_performed': False,
            'selection_qualification': False,
            'V7_authorized': False,
            '414xxx_rerun_authorized': False,
            '414xxx_replacement_or_resume_authorized': False,
        },
        'next_component': NEXT,
        'claim_boundary': 'This is formal execution-halt evidence only. No completed 414xxx source, panel execution manifest, or scientific assessment exists. The family is consumed and must not be rerun. Any repaired experiment requires a separate source-first repair/preflight and fresh preregistration/family.',
    }
    return {**unsigned, 'audit_canonical_sha256': canonical(unsigned)}


def main() -> None:
    report = audit()
    out = Path(__file__).with_name('report.json')
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'classification': report['classification'],
        'partial': report['mechanical_state_after_halt']['partial_source_count'],
        'final': report['mechanical_state_after_halt']['final_source_count'],
        'failure_seed': report['formal_invocation']['first_reported_failure_seed'],
        'assessment': report['mechanical_state_after_halt']['assessment_json_exists'],
        'canonical_sha256': report['audit_canonical_sha256'],
    }))


if __name__ == '__main__':
    main()
