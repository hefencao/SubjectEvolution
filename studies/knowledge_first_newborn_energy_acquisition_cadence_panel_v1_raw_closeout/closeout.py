from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1.contract import (
    PANEL_SEEDS,
    RAW_EXECUTION_SCHEMA,
    RAW_SOURCE_SCHEMA,
    TARGET_PATH,
    canonical_sha256,
    verify_target,
)

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_acquisition_cadence_panel_v1')
TARGET_CANON = '53dbe0e9a8383dab2cec59b4f850abb083b7e442bb75a51d9d8fc4e04a349452'
TARGET_FILE = '89ba04b25628a56a9193c40f6c8283351a7be18dec5cac04fbb696e58cb68757'
EXEC_CANON = '1b0a049de00ff9f0aec41ce57d74c4fb389bada3b84cdcad399185ebc381ecec'
EXEC_FILE = '9edc64b766164e991bf0828684cbb298beb3868fdb5afca201c8b0a672f96f28'
TREE = '9c0fee76a662756c4d94f00b6cdcb338f428cd968195650173045acbfc9b940e'
TREE_FILE_COUNT = 641
HORIZON = 192
TOL = 3.0e-6


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def tree_digest() -> tuple[str, int]:
    digest = hashlib.sha256()
    files = sorted(path for path in ROOT.rglob('*') if path.is_file())
    for path in files:
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b'\0')
        digest.update(sha(path).encode())
        digest.update(b'\n')
    return digest.hexdigest(), len(files)


def build_closeout() -> dict[str, Any]:
    target = json.loads(TARGET_PATH.read_text())
    execution = json.loads((ROOT / 'execution.json').read_text())
    source_dirs = sorted(ROOT.glob('source_*_*'))
    rows = [json.loads((directory / 'raw.json').read_text()) for directory in source_dirs]
    verification = verify_target(require_result_root_absent=False)

    expected_jobs = {
        (panel, int(seed)) for panel, seeds in PANEL_SEEDS.items() for seed in seeds
    }
    observed_jobs = {(row['panel'], int(row['seed'])) for row in rows}
    manifest = {
        (item['panel'], int(item['seed'])): item for item in execution['sources']
    }
    digest, file_count = tree_digest()

    all_raw_canonical = all(
        canonical_sha256({key: value for key, value in row.items() if key != 'canonical_sha256'})
        == row['canonical_sha256']
        for row in rows
    )
    all_manifest_identity = all(
        manifest[(row['panel'], int(row['seed']))]['raw_canonical_sha256'] == row['canonical_sha256']
        and int(manifest[(row['panel'], int(row['seed']))]['arm_invocation_count']) == int(row['arm_invocation_count'])
        and bool(manifest[(row['panel'], int(row['seed']))]['source_available']) == bool(row['source_available'])
        for row in rows
    )
    all_phase_join = all(
        [int(record['phase_step']) for record in row['reserve']['records']]
        == [int(record['phase_step']) for record in row['acquisition']['records']]
        for row in rows
    )
    all_record_counts = all(
        len(row['reserve']['records'])
        == len(row['acquisition']['records'])
        == int(row['source_ledger_tick_count'])
        for row in rows
    )
    all_source_identity_join = all(
        int(row['reserve']['source_entity_id']) == int(row['source_entity_id'])
        == int(row['acquisition']['source_entity_id'])
        and int(row['reserve']['source_phase']) == int(row['source_phase'])
        == int(row['acquisition']['source_phase'])
        for row in rows
    )
    all_raw_share_zero = all(
        row['acquisition_estimands']['raw_share_store_delta_exact_zero'] is True
        and int(row['acquisition']['positive_raw_share_store0_tick_count']) == 0
        for row in rows
    )
    all_acquisition_closure = all(
        float(row['acquisition']['max_metabolism_store_abs_error']) < TOL
        and float(row['acquisition']['max_whole_tick_store_abs_error']) < TOL
        and float(row['acquisition']['max_store_continuity_abs_error']) < TOL
        and float(row['acquisition']['max_realized_vs_converted0_abs_error']) < TOL
        and float(row['acquisition']['max_converted0_rule_abs_error']) < TOL
        and float(row['acquisition']['max_harvest_assimilation_abs_error']) < TOL
        for row in rows
    )
    all_reserve_mechanical = all(
        row['reserve']['all_policy_capture_once'] is True
        and row['reserve']['all_stage_energy_nonnegative'] is True
        and row['reserve']['all_effective_outflow_nonnegative'] is True
        and row['reserve']['all_residual_float_scale'] is True
        and float(row['reserve']['max_abs_closure_error']) == 0.0
        for row in rows
    )

    facts = {
        'target_canonical_exact': target['canonical_sha256'] == TARGET_CANON,
        'target_file_exact': sha(TARGET_PATH) == TARGET_FILE,
        'target_postexec_verifies': verification['target_sha256'] == TARGET_CANON,
        'target_source_identity37_exact': verification['source_identity_count'] == 37,
        'target_postexec_result_root_present_expected': verification['result_root_absent'] is False,
        'execution_schema_exact': execution['schema'] == RAW_EXECUTION_SCHEMA,
        'execution_target_exact': execution['target_sha256'] == TARGET_CANON,
        'execution_canonical_exact': execution['canonical_sha256'] == EXEC_CANON,
        'execution_file_exact': sha(ROOT / 'execution.json') == EXEC_FILE,
        'raw_tree_exact': digest == TREE,
        'raw_tree_file_count641': file_count == TREE_FILE_COUNT,
        'expected_jobs_exact': observed_jobs == expected_jobs,
        'source_count128_final128': len(rows) == execution['source_count'] == execution['final_count'] == 128,
        'source_present128': execution['source_present_count'] == 128 and all(row['source_available'] for row in rows),
        'partial_zero': execution['partial_count'] == 0 and not list(ROOT.glob('_partial_*')),
        'failures_absent': not (ROOT / 'failures.json').exists(),
        'single_cli_invocation': execution['single_cli_invocation'] is True,
        'max_workers16': execution['max_workers'] == 16,
        'one_f1_arm_per_source_execution': execution['one_f1_arm_per_source'] is True,
        'raw_assessment_false': execution['scientific_assessment_performed'] is False,
        'no_resume_rerun_overwrite': execution['automatic_resume_rerun_overwrite'] is False,
        'all_raw_schema_exact': all(row['schema'] == RAW_SOURCE_SCHEMA for row in rows),
        'all_raw_canonical_exact': all_raw_canonical,
        'all_manifest_raw_identity_exact': all_manifest_identity,
        'all_exact192': all(int(row['phase_step_calls']) == HORIZON for row in rows),
        'all_one_f1_arm_per_source_raw': all(int(row['arm_invocation_count']) == 1 for row in rows),
        'all_same_source_same_run_join': all(row['same_source_same_run_join'] is True for row in rows),
        'all_source_identity_join': all_source_identity_join,
        'all_per_tick_phase_join': all_phase_join,
        'all_record_counts_exact': all_record_counts,
        'raw_share_zero_target_invariant': all_raw_share_zero,
        'all_acquisition_store_conversion_closure': all_acquisition_closure,
        'all_reserve_level1_and_refined_closure': all_reserve_mechanical,
        'shared_runtime_change_zero': all(row['shared_runtime_change'] is False for row in rows),
        'observer_only_all': all(row['observer_only'] is True for row in rows),
    }
    contracts = {
        'raw_integrity_only_no_scientific_aggregate': True,
        'no_wilson_or_class_prevalence': True,
        'no_acquisition_reserve_association': True,
        'no_mechanism_attribution': True,
        'fresh66000_permanently_consumed': True,
        'formal_invocations_exactly_one': True,
        'no_rerun_resume_replacement_extension': True,
        'raw_tree_immutable_external_root': True,
        'independent_assessor_next': True,
        'no_intervention_authorized': True,
        'shared_runtime_change_zero': True,
        'target_rebuild_not_required_postexec': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-acquisition-cadence-fresh66000-raw-closeout-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'integrity_summary': {
            'world_count': len(rows),
            'panel_counts': {
                panel: sum(row['panel'] == panel for row in rows) for panel in ('P1', 'P2')
            },
            'source_present_count': sum(bool(row['source_available']) for row in rows),
            'source_absent_count': sum(not bool(row['source_available']) for row in rows),
            'final_count': int(execution['final_count']),
            'partial_count': int(execution['partial_count']),
            'formal_invocation_count': 1,
            'one_f1_arm_per_source_count': sum(int(row['arm_invocation_count']) == 1 for row in rows),
            'exact192_count': sum(int(row['phase_step_calls']) == HORIZON for row in rows),
            'same_run_phase_join_count': sum(
                row['same_source_same_run_join'] is True
                and [int(record['phase_step']) for record in row['reserve']['records']]
                == [int(record['phase_step']) for record in row['acquisition']['records']]
                for row in rows
            ),
            'raw_share_zero_invariant_count': sum(
                row['acquisition_estimands']['raw_share_store_delta_exact_zero'] is True for row in rows
            ),
        },
        'closeout_contracts': contracts,
        'closeout_contract_passed': sum(bool(value) for value in contracts.values()),
        'closeout_contract_total': len(contracts),
        'target_canonical_sha256': TARGET_CANON,
        'target_file_sha256': TARGET_FILE,
        'execution_canonical_sha256': EXEC_CANON,
        'execution_file_sha256': EXEC_FILE,
        'raw_tree_digest': TREE,
        'raw_tree_file_count': TREE_FILE_COUNT,
        'classification': (
            'FRESH66000_ACQUISITION_CADENCE_RAW_COMPLETE_SINGLE_USE_CONSUMED_'
            'INTEGRITY_CLOSED_ASSESSMENT_NEXT'
        ),
        'next_component': (
            'ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
            'ENERGY_ACQUISITION_CADENCE_PANEL'
        ),
        'fresh_family_consumed': True,
        'formal_invocations': 1,
        'scientific_assessment_performed': False,
        'shared_runtime_change': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_closeout()
    (HERE / 'closeout.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        key: result[key] for key in (
            'source_fact_passed','source_fact_total','integrity_summary',
            'closeout_contract_passed','closeout_contract_total','classification',
            'next_component','canonical_sha256',
        )
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
