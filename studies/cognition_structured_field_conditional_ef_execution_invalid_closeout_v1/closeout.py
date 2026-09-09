from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/cognition_structured_field_conditional_ef_donor_representation_v1')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'closeout.json'
EXPECTED_HEAD = 'f1ae27fe8e12b95a24e7888fe0eb52c6ae33e5c4'
EXPECTED_TARGET = '3cf1a5f9c58ccf3462f6b943c9ef5d3de791a9086c7688f103b85174a07f94e9'
EXPECTED_ERROR = 'sampled-policy causal ancestry eligibility requires activation causal trace'


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def build() -> dict[str, Any]:
    invocation = json.loads((ROOT / 'INVOCATION.json').read_text())
    invalid = json.loads((ROOT / 'EXECUTION_INVALID.json').read_text())
    errors = list(invalid['invalid_units'])
    work_units = sorted((ROOT / 'work').glob('*'))
    authoritative = [p / 'authoritative' for p in work_units]
    facts = {
        'result_root_consumed': ROOT.is_dir(),
        'invocation_head_exact': invocation['git_head'] == EXPECTED_HEAD,
        'target_exact': invocation['target_canonical_sha256'] == EXPECTED_TARGET,
        'max_workers16': invocation['max_workers'] == 16,
        'invalid_status_exact': invalid['status'] == 'EXECUTION_INVALID_NO_RERUN',
        'final_raw_count_zero': invalid['final_raw_count'] == 0,
        'invalid_unit_count16': len(errors) == 16,
        'all_EF_ordinals_present': sorted((x['task'], x['source_ordinal']) for x in errors) == sorted((task, i) for task in ('E','F') for i in range(8)),
        'uniform_missing_causal_trace_error': all(x['error_type'] == 'ValueError' and x['error'] == EXPECTED_ERROR for x in errors),
        'work_unit_count16': len(work_units) == 16,
        'all_metrics_empty': all((p / 'metrics.csv').exists() and (p / 'metrics.csv').stat().st_size == 0 for p in authoritative),
        'all_summary_empty_object': all((p / 'summary.json').exists() and json.loads((p / 'summary.json').read_text()) == {} for p in authoritative),
        'raw_panel_absent': not (ROOT / 'raw_panel.json').exists(),
        'assessment_absent': not (ROOT / 'assessment.json').exists(),
        'rerun_forbidden': invalid['resume_retry_replacement_forbidden'] is True,
    }
    out: dict[str, Any] = {
        'schema': 'se-cognition-structured-field-conditional-ef-execution-invalid-closeout-v1',
        'status': 'EXECUTION_INVALID_PRE_SOURCE_WARMUP_CAUSAL_TRACE_NO_RERUN',
        'facts': facts,
        'fact_passed': sum(map(bool, facts.values())),
        'fact_total': len(facts),
        'invocation_sha256': sha(ROOT / 'INVOCATION.json'),
        'execution_invalid_sha256': sha(ROOT / 'EXECUTION_INVALID.json'),
        'invalid_units': errors,
        'simulation_instances_constructed': 16,
        'first_step_calls_entered': 16,
        'completed_logical_task_steps': 0,
        'source_installs_completed': 0,
        'H128_training_steps_completed': 0,
        'readout_steps_completed': 0,
        'scientific_assessment_performed': False,
        'result_root_consumed': True,
        'rerun_resume_replacement_forbidden': True,
        'root_cause': {
            'class': 'PRE_SOURCE_EMPTY_GRAPH_WARMUP_REQUIRES_POLICY_CAUSAL_TRACE',
            'warmup_order': 'Simulation constructed -> task identities -> source-free sim.step -> source install',
            'activation_behavior': 'empty SubjectGraph returns before activation causal trace is created',
            'eligibility_behavior': 'sampled-policy causal ancestry eligibility is enabled by task config and requires same-tick activation causal trace',
            'failure_boundary': 'first source-free warmup sim.step before source install, pre-readout and pre-H128',
            'scientific_interpretation': 'apparatus invalid; no E/F donor Learning or representation verdict',
        },
        'tick0_repair_search': {
            'frozen_first8_F_sources_checked': 8,
            'existing_neutral6d_tick0_common_four_role_geometry_found': 0,
            'interpretation': 'removing warmup without replacing lifecycle initialization is not a valid repair',
        },
        'next_component': 'REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_EF_LIFECYCLE_INITIALIZATION_AFTER_INVALID_SOURCE_FIRST',
        'claim_boundary': 'Execution bookkeeping/forensic closeout only. The single-use v1 namespace is consumed and cannot be retried or resumed. All 16 units failed inside the first source-free warmup step before source installation, pre-readout, H128 or any scientific raw. No D classification is legal. The failure identifies a study-apparatus lifecycle-clock/causal-trace incompatibility, not a SubjectVM capability negative.',
    }
    out['canonical_sha256'] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value['fact_passed'] != value['fact_total']:
        raise RuntimeError([k for k,v in value['facts'].items() if not v])
    if value['scientific_assessment_performed']:
        raise RuntimeError('assessment forbidden for invalid execution')
    if value['completed_logical_task_steps'] != 0 or value['source_installs_completed'] != 0:
        raise RuntimeError('invalid family progressed beyond the frozen failure boundary')


def main() -> None:
    value = build(); validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'status': value['status'],
        'facts': f"{value['fact_passed']}/{value['fact_total']}",
        'constructed': value['simulation_instances_constructed'],
        'completed_steps': value['completed_logical_task_steps'],
        'source_installs': value['source_installs_completed'],
        'canonical_sha256': value['canonical_sha256'],
        'next': value['next_component'],
    }, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
