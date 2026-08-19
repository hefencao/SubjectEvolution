from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def canonical(payload: dict[str, object]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    ).hexdigest()


def assess(record: dict[str, object]) -> dict[str, bool]:
    params = record['parameters']
    assert isinstance(params, dict)
    n = int(params['subjects'])
    tick = int(record['activation_tick'])
    match = np.asarray(record['expected_matching_event_ids'], dtype=np.uint64)
    target = np.asarray(record['expected_target_event_ids'], dtype=np.uint64)
    intact = record['intact']; solver = record['solver']; disabled = record['disabled']
    cut = record['evidence_cut']; budget = record['budget']
    assert isinstance(intact, dict) and isinstance(solver, dict) and isinstance(disabled, dict)
    assert isinstance(cut, dict) and isinstance(budget, dict)

    def ids(arm: dict[str, object], key: str) -> np.ndarray:
        return np.asarray(arm[key], dtype=np.uint64)

    return {
        'intact_initial_selects_matching': np.array_equal(ids(intact, 'initial_selected_event_ids'), match),
        'intact_internal_selects_target': (
            len(intact['selected_event_ids_by_step']) == 1
            and np.array_equal(np.asarray(intact['selected_event_ids_by_step'][0], dtype=np.uint64), target)
            and np.array_equal(ids(intact, 'final_selected_event_ids'), target)
        ),
        'same_world_tick_two_activation_cycle': int(intact['tick_after']) == tick and int(intact['activation_delta']) == 2,
        'one_internal_step_and_early_stop': int(intact['executed_microsteps']) == 1 and bool(intact['stopped_no_request']) and not bool(intact['budget_exhausted']),
        'internal_learning_writes_zero': int(intact['internal_eligibility_write_steps']) == 0 and int(intact['internal_feedback_plasticity_steps']) == 0,
        'final_only_pending_metadata': bool(intact['pending_final_thought_tokens']),
        'disabled_preserves_initial_but_no_same_tick_consume': (
            np.array_equal(ids(disabled, 'initial_selected_event_ids'), match)
            and int(disabled['executed_microsteps']) == 0
            and np.array_equal(ids(disabled, 'final_selected_event_ids'), match)
            and bool(disabled['final_request_present'])
            and all(disabled['final_requested'])
        ),
        'branch_provenance_exact': (
            intact['initial_selected_event_ids'] == solver['initial_selected_event_ids']
            and intact['selected_event_ids_by_step'] == solver['selected_event_ids_by_step']
            and intact['executed_microsteps'] == solver['executed_microsteps']
        ),
        'evidence_cut_blocks_internal_request': (
            np.array_equal(ids(cut, 'initial_selected_event_ids'), match)
            and int(cut['executed_microsteps']) == 0
            and int(cut['activation_delta']) == 1
        ),
        'selection_accounting_exact': int(intact['selected_event_delta']) == 2 * n and int(disabled['selected_event_delta']) == n,
        'budget_is_bounded_and_fallback_ready': int(budget['executed_microsteps']) == 1 and bool(budget['budget_exhausted']) and bool(budget.get('qc0_fallback_request_ready')),
        'wall_time_observed_nonnegative': float(intact['wall_seconds']) >= 0.0 and float(disabled['wall_seconds']) >= 0.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--raw-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    target = json.loads(args.target.read_text())
    target_sha = target['canonical_sha256']
    results: dict[str, object] = {}
    all_ok = True
    for seed in target['development_seeds']:
        record = json.loads((args.raw_root / f'seed_{seed}.json').read_text())
        digest = record.pop('record_sha256')
        sha_ok = canonical(record) == digest
        target_ok = record.get('target_sha256') == target_sha
        gates = assess(record)
        ok = bool(sha_ok and target_ok and all(gates.values()))
        results[str(seed)] = {
            'supported': ok,
            'record_sha256_valid': sha_ok,
            'target_identity_valid': target_ok,
            'gates': {k: bool(v) for k, v in gates.items()},
        }
        all_ok &= ok
    output = {
        'schema': 'se-subject-vm-pred-ms0-independent-assessment-v1',
        'target_sha256': target_sha,
        'source_count': len(results),
        'supported_source_count': sum(int(v['supported']) for v in results.values()),
        'all_gates': bool(all_ok),
        'results': results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(output, ensure_ascii=False))


if __name__ == '__main__':
    main()
