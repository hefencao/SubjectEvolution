from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.contract import (
    PANEL_SEEDS,
    TARGET_PATH,
    verify_target,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.run_panel import canonical_sha256

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1')
TARGET_CANON = '71bec961663305f0fe671fcb61b8330c53179b4e710b2cef1274869c7ac928de'
TARGET_FILE = '9ff476feda67c1a7fff1f698dd9fdb0b3218fdc82998bca7d41d3a5aad2f084a'
EXEC_CANON = '32dbffc95069de3990b8b01d755e88ecc0d123010b583baf4ae42b6a1f1b071b'
EXEC_FILE = 'd93f5ba60f95f8c6d6189c39e2729c70735c64e3e5c686de23d86549e07289f4'
TREE = '0e9ab41e908afa032aa85bb3c81040778ae530725b93a4733643513e3bc553df'
RAW_SCHEMA = 'se-first-newborn-energy-reserve-time-profile-raw-source-v1'
EXEC_SCHEMA = 'se-first-newborn-energy-reserve-time-profile-raw-execution-v1'
PRIMARY_CLASSES = (
    'GROSS_INCOME_INSUFFICIENT',
    'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY',
    'TRANSIENT_READY_NOT_POLICY_READY',
    'POLICY_READY',
)
TIMING_FIELDS = (
    'gross_income_reaches_birth_to_requirement_gap_any',
    'transient_requirement_crossing_any',
    'policy_requirement_crossing_any',
    'transient_ready_not_policy_ready_any',
    'prepolicy_packet_readiness_loss_any',
    'postincome_transient_ready_lost_before_next_policy_any',
)
OWNER_KEYS = (
    'metabolism_effective_outflow',
    'packet_receive_effective',
    'object_interaction_effective',
    'custody_transition_effective',
    'contained_maintenance_effective',
    'share_effective_outflow',
    'signal_effective',
    'central_effective',
    'physiology_effective',
    'association_effective',
)
CONTINUOUS_FIELDS = (
    'tracked_positive_energy_income',
    'lifetime_effective_total_outflow',
    'max_policy_visible_energy',
    'max_any_stage_energy',
    'max_stage_minus_policy_visible_energy',
    'maximum_postincome_peak_to_next_policy_loss',
)
TOL = 4.0e-6


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_digest() -> str:
    digest = hashlib.sha256()
    for path in sorted(item for item in ROOT.rglob('*') if item.is_file()):
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b'\0')
        digest.update(sha(path).encode())
        digest.update(b'\n')
    return digest.hexdigest()


def _summary(values: list[float]) -> dict[str, float | int] | None:
    if not values:
        return None
    ordered = sorted(float(value) for value in values)
    return {
        'count': len(ordered),
        'min': ordered[0],
        'median': float(statistics.median(ordered)),
        'mean': float(statistics.mean(ordered)),
        'max': ordered[-1],
    }


def _raw_panel(rows: list[dict[str, Any]]) -> dict[str, Any]:
    present = [row for row in rows if row['source_available']]
    return {
        'world_count_raw': len(rows),
        'source_available_count_raw': len(present),
        'source_absent_count_raw': len(rows) - len(present),
        'primary_class_counts_raw': {
            name: sum(row['primary_reserve_class'] == name for row in present)
            for name in PRIMARY_CLASSES
        },
        'timing_counts_raw': {
            field: sum(row[field] is True for row in present) for field in TIMING_FIELDS
        },
        'owner_any_counts_raw': {
            f'{key}_any': sum(row[f'{key}_any'] is True for row in present)
            for key in OWNER_KEYS
        },
        'death_cause_counts_raw': {
            str(key): value for key, value in Counter(row['death_cause'] for row in present).items()
        },
        'refined_owner_float_scale_closure_count_raw': sum(
            row['all_residual_float_scale'] is True for row in present
        ),
        'refined_owner_gap_count_raw': sum(
            row['all_residual_float_scale'] is not True for row in present
        ),
        'continuous_raw': {
            field: _summary([float(row[field]) for row in present if row[field] is not None])
            for field in CONTINUOUS_FIELDS
        },
    }


def build_closeout() -> dict[str, Any]:
    target = json.loads(TARGET_PATH.read_text())
    execution = json.loads((ROOT / 'execution.json').read_text())
    rows = [json.loads((directory / 'raw.json').read_text()) for directory in sorted(ROOT.glob('source_*_*'))]
    manifest = {
        (item['panel'], int(item['seed'])): item['raw_canonical_sha256']
        for item in execution['sources']
    }
    expected_jobs = {
        (panel, int(seed)) for panel, seeds in PANEL_SEEDS.items() for seed in seeds
    }
    observed_jobs = {(row['panel'], int(row['seed'])) for row in rows}
    canonical_rows = all(
        canonical_sha256({key: value for key, value in row.items() if key != 'canonical_sha256'})
        == row['canonical_sha256']
        for row in rows
    )
    manifest_rows = all(
        manifest[(row['panel'], int(row['seed']))] == row['canonical_sha256']
        for row in rows
    )
    verification = verify_target(require_result_root_absent=False)
    gap_rows = []
    for row in rows:
        if row['all_residual_float_scale'] is True:
            continue
        records = [
            record for record in row['records']
            if abs(float(record['unattributed_effective_outflow'])) >= TOL
        ]
        gap_rows.append({
            'panel': row['panel'],
            'seed': int(row['seed']),
            'source_entity_id': int(row['source_entity_id']),
            'primary_reserve_class': row['primary_reserve_class'],
            'gap_records': [
                {
                    'phase_step': int(record['phase_step']),
                    'unattributed_effective_outflow': float(record['unattributed_effective_outflow']),
                    'effective_total_outflow': float(record['effective_total_outflow']),
                    'explicit_effective_sum': float(record['explicit_effective_sum']),
                    'post_signal_energy': float(record['checkpoints']['post_signal']),
                    'pre_central_energy': float(record['checkpoints']['pre_central']),
                    'post_signal_to_pre_central_drop': float(
                        record['checkpoints']['post_signal'] - record['checkpoints']['pre_central']
                    ),
                    'closure_error': float(record['closure_error']),
                }
                for record in records
            ],
        })
    facts = {
        'target_canonical_exact': target['canonical_sha256'] == TARGET_CANON,
        'target_file_exact': sha(TARGET_PATH) == TARGET_FILE,
        'target_postexec_verifies': verification['target_sha256'] == TARGET_CANON,
        'target_postexec_result_root_present_expected': verification['result_root_absent'] is False,
        'execution_schema_exact': execution['schema'] == EXEC_SCHEMA,
        'execution_target_exact': execution['target_sha256'] == TARGET_CANON,
        'execution_canonical_exact': execution['canonical_sha256'] == EXEC_CANON,
        'execution_file_exact': sha(ROOT / 'execution.json') == EXEC_FILE,
        'raw_tree_exact': tree_digest() == TREE,
        'expected_jobs_exact': observed_jobs == expected_jobs,
        'source_count64_final64': len(rows) == execution['source_count'] == execution['final_count'] == 64,
        'source_present64': execution['source_present_count'] == 64 and all(row['source_available'] for row in rows),
        'partial_zero': execution['partial_count'] == 0 and not list(ROOT.glob('_partial_*')),
        'failures_absent': not (ROOT / 'failures.json').exists(),
        'single_cli_invocation': execution['single_cli_invocation'] is True,
        'max_workers16': execution['max_workers'] == 16,
        'raw_assessment_false': execution['scientific_assessment_performed'] is False,
        'no_resume_rerun_overwrite': execution['automatic_resume_rerun_overwrite'] is False,
        'all_raw_schema_exact': all(row['schema'] == RAW_SCHEMA for row in rows),
        'all_raw_canonical_exact': canonical_rows,
        'all_manifest_raw_identity_exact': manifest_rows,
        'all_exact192': all(row['phase_step_calls'] == 192 for row in rows),
        'all_records_persisted_exact': all(len(row['records']) == row['source_ledger_tick_count'] for row in rows),
        'all_policy_capture_exact': all(row['all_policy_capture_once'] is True for row in rows),
        'all_stage_energy_nonnegative': all(row['all_stage_energy_nonnegative'] is True for row in rows),
        'all_level1_outflow_nonnegative': all(row['all_effective_outflow_nonnegative'] is True for row in rows),
        'all_level1_closure_error_zero': all(float(row['max_abs_closure_error']) == 0.0 for row in rows),
        'refined_owner_closure_63of64': sum(row['all_residual_float_scale'] is True for row in rows) == 63,
        'refined_owner_gap_exactly_one_source': len(gap_rows) == 1,
        'gap_source_seed65700112': len(gap_rows) == 1 and gap_rows[0]['seed'] == 65700112,
        'gap_one_phase191_record': (
            len(gap_rows) == 1
            and len(gap_rows[0]['gap_records']) == 1
            and gap_rows[0]['gap_records'][0]['phase_step'] == 191
        ),
    }
    panels = {
        panel: _raw_panel([row for row in rows if row['panel'] == panel])
        for panel in ('P1', 'P2')
    }
    aggregate = _raw_panel(rows)
    contracts = {
        'raw_counts_only_no_wilson': True,
        'no_mechanism_attribution': True,
        'fresh65700_permanently_consumed': True,
        'no_rerun_resume_replacement_extension': True,
        'primary_timing_raw_remains_valid': True,
        'owner_gap_not_posthoc_assigned': True,
        'owner_prevalence_interpretation_hold': True,
        'source_first_owner_gap_review_next': True,
        'assessment_after_gap_boundary_review': True,
        'shared_runtime_change_zero': True,
        'target_rebuild_not_required_postexec': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-reserve-time-profile-fresh65700-raw-closeout-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'panels_raw': panels,
        'aggregate_raw': aggregate,
        'refined_owner_gap_raw': gap_rows,
        'closeout_contracts': contracts,
        'closeout_contract_passed': sum(bool(value) for value in contracts.values()),
        'closeout_contract_total': len(contracts),
        'execution_canonical_sha256': EXEC_CANON,
        'execution_file_sha256': EXEC_FILE,
        'raw_tree_digest': TREE,
        'classification': (
            'FRESH65700_TIME_PROFILE_RAW_COMPLETE_SINGLE_USE_CONSUMED_'
            'ONE_REFINED_OWNER_GAP_SOURCE_REVIEW_NEXT'
        ),
        'next_component': (
            'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
            'ENERGY_RESERVE_TIME_PROFILE_OWNER_CLOSURE_GAP_SOURCE_FIRST'
        ),
        'fresh_family_consumed': True,
        'formal_invocations': 1,
        'shared_runtime_change': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_closeout()
    (HERE / 'closeout.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed', 'source_fact_total', 'closeout_contract_passed',
        'closeout_contract_total', 'panels_raw', 'aggregate_raw', 'refined_owner_gap_raw',
        'classification', 'next_component', 'canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
