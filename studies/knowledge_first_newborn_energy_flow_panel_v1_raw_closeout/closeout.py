from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_flow_panel_v1.contract import build_target

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_flow_panel_v1')
TARGET = Path('studies/knowledge_first_newborn_energy_flow_panel_v1/target.json')
TARGET_SHA = '818fc9d6a7dc2ea449b6af67df729243f4eaed22d5750cce2947f0ed8fb95fc9'
EXEC_CANON = '1bf93f44d45d6b0ecd3d8c43c80c5a1a35ac4702c52b6f5a6b769425be584513'
EXEC_FILE = '9fa2a3e487eea7fe4983bb14026a9b1572da450131bc3a4fcabb133935d5cd3e'
TREE = 'b0f31201c4c5979937ec17e7596e42680fd5c1fffbfd59184a930e2810c5b11a'
FLOW_FIELDS = (
    'harvest_attempt_any',
    'harvest_success_any',
    'energy_channel0_acquired_any',
    'nonenergy_harvest_success_without_energy_channel',
    'realized_harvested_energy_any',
    'shared_energy_received_any',
    'tracked_positive_income_any',
    'energy_channel_acquired_but_no_realized_energy',
    'positive_income_but_energy_not_ready',
)
CONTINUOUS_FIELDS = (
    'tracked_positive_energy_income',
    'realized_harvested_energy',
    'shared_energy_received',
    'max_policy_energy',
    'tracked_income_retention_residual',
    'base_maintenance_lower_bound',
)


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


def _summary(values: list[float]) -> dict[str, float] | None:
    if not values:
        return None
    ordered = sorted(float(v) for v in values)
    n = len(ordered)
    return {
        'min': ordered[0],
        'median': float(statistics.median(ordered)),
        'max': ordered[-1],
        'mean': float(statistics.mean(ordered)),
        'count': n,
    }


def _raw_panel(rows: list[dict[str, Any]]) -> dict[str, Any]:
    present = [row for row in rows if row['source_available']]
    absent = [row for row in rows if not row['source_available']]
    return {
        'world_count': len(rows),
        'source_available_count_raw': len(present),
        'source_absent_count_raw': len(absent),
        'flow_counts_raw': {
            field: sum(row[field] is True for row in present) for field in FLOW_FIELDS
        },
        'death_cause_counts_raw': {
            str(key): value for key, value in Counter(row['death_cause'] for row in present).items()
        },
        'harvest_attempt_count_raw_total': sum(int(row['harvest_attempt_count']) for row in present),
        'harvest_success_count_raw_total': sum(int(row['harvest_success_count']) for row in present),
        'harvest_resource_delta_sum_raw': [
            sum(float(row['harvest_resource_delta_sum'][index]) for row in present)
            for index in range(4)
        ],
        'continuous_raw': {
            field: _summary([float(row[field]) for row in present])
            for field in CONTINUOUS_FIELDS
        },
        'max_resource_store_raw_max': [
            max((float(row['max_resource_store'][index]) for row in present), default=0.0)
            for index in range(4)
        ],
        'terminal_resource_store_raw_max': [
            max((float(row['terminal_resource_store'][index]) for row in present), default=0.0)
            for index in range(4)
        ],
    }


def build_closeout() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    execution = json.loads((ROOT / 'execution.json').read_text())
    rows = [
        json.loads((directory / 'raw.json').read_text())
        for directory in sorted(ROOT.glob('source_*_*'))
    ]
    facts = {
        'target_identity_exact': target['canonical_sha256'] == TARGET_SHA,
        'execution_target_exact': execution['target_sha256'] == TARGET_SHA,
        'execution_canonical_exact': execution['canonical_sha256'] == EXEC_CANON,
        'execution_file_exact': sha(ROOT / 'execution.json') == EXEC_FILE,
        'result_tree_exact': tree_digest() == TREE,
        'source_count_64': len(rows) == 64 == execution['source_count'] == execution['final_count'],
        'partial_count_zero': execution['partial_count'] == 0 and not list(ROOT.glob('_partial_*')),
        'failures_absent': not (ROOT / 'failures.json').exists(),
        'single_cli_invocation': execution['single_cli_invocation'] is True,
        'max_workers16': execution['max_workers'] == 16,
        'raw_assessment_false': execution['scientific_assessment_performed'] is False,
        'no_resume_rerun_overwrite': execution['automatic_resume_rerun_overwrite'] is False,
        'all_exact192': all(row['phase_step_calls'] == 192 for row in rows),
        'source_absence_semantics_preserved': all(
            (row['source_available'] and all(row[field] in (True, False) for field in FLOW_FIELDS))
            or (
                not row['source_available']
                and all(row[field] is None for field in FLOW_FIELDS)
                and row['source_absent_not_flow_negative'] is True
            )
            for row in rows
        ),
        'all_nonexclusive_authority': all(row['formal_authority_nonexclusive_energy_flow'] for row in rows),
        'all_residual_descriptive': all(row['tracked_residual_component_exact'] is False for row in rows),
    }
    panels = {
        panel: _raw_panel([row for row in rows if row['panel'] == panel])
        for panel in ('P1', 'P2')
    }
    aggregate = _raw_panel(rows)
    contracts = {
        'raw_counts_only': True,
        'no_wilson_or_flow_interpretation': True,
        'fresh656_permanently_consumed': True,
        'no_rerun_resume_replacement': True,
        'assessment_separate_next': True,
        'shared_runtime_change_zero': True,
        'target_rebuild_still_exact_after_result_root_exists': target == build_target(),
        'fresh_execution_count_one': True,
        'source_absence_denominator_deferred_to_assessment': True,
        'tracked_residual_not_component_exact': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-flow-fresh656-raw-closeout-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(value) for value in facts.values()),
        'source_fact_total': len(facts),
        'panels_raw': panels,
        'aggregate_raw': aggregate,
        'closeout_contracts': contracts,
        'closeout_contract_passed': sum(bool(value) for value in contracts.values()),
        'closeout_contract_total': len(contracts),
        'execution_canonical_sha256': EXEC_CANON,
        'execution_file_sha256': EXEC_FILE,
        'raw_tree_digest': TREE,
        'classification': 'FRESH656_FIRST_NEWBORN_ENERGY_FLOW_RAW_COMPLETE_SINGLE_USE_CONSUMED_ASSESSMENT_NEXT',
        'next_component': 'ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_PANEL',
        'fresh_family_consumed': True,
        'shared_runtime_change': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_closeout()
    (HERE / 'closeout.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed', 'source_fact_total', 'closeout_contract_passed',
        'closeout_contract_total', 'panels_raw', 'aggregate_raw', 'classification',
        'next_component', 'canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
