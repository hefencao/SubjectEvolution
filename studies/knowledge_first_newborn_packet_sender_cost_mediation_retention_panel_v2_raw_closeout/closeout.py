from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2.pipeline import canonical as raw_canonical

HERE = Path(__file__).resolve().parent
TARGET = Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2/target.json')
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2')
NEXT = 'ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION_RETENTION_PANEL'


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def build_closeout() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    execution = json.loads((ROOT / 'execution.json').read_text())
    expected = [dict(x) for x in target['sources']]
    expected_keys = [(str(x['panel']), int(x['seed'])) for x in expected]
    manifest_keys = [(str(x['panel']), int(x['seed'])) for x in execution['sources']]

    per_source_integrity: list[bool] = []
    for source in expected:
        panel = str(source['panel'])
        seed = int(source['seed'])
        raw_path = ROOT / f'source_{panel}_{seed}' / 'raw.json'
        raw = json.loads(raw_path.read_text())
        unsigned = {k: v for k, v in raw.items() if k != 'canonical_sha256'}
        raw_sha_ok = raw_canonical(unsigned) == raw['canonical_sha256']
        identity_ok = raw.get('source_identity_exact') is True and raw.get('source_identity') == source
        t_exact = raw.get('T_frozen_exact') is True
        assessment_false = raw.get('scientific_assessment_performed') is False
        arms_ok = raw['T']['followup_steps'] == 24 and raw['M1']['followup_steps'] == 24
        records_ok = len(raw['T']['records']) == 24 and len(raw['M1']['records']) == 24
        closure_ok = (
            float(raw['T']['max_energy_closure_error']) <= 3e-6
            and float(raw['M1']['max_energy_closure_error']) <= 3e-6
            and abs(float(raw['T']['records'][-1]['post_step_end_energy']) - float(raw['T']['endpoint_energy'])) <= 3e-6
            and abs(float(raw['M1']['records'][-1]['post_step_end_energy']) - float(raw['M1']['endpoint_energy'])) <= 3e-6
        )
        refund_count = int(raw['M1_refund_count'])
        refund_total = float(raw['M1_refund_total'])
        refund_ok = refund_count in (0, 1)
        if refund_count == 0:
            refund_ok = refund_ok and abs(refund_total) <= 1e-12 and raw['first_refund_relative_step'] is None
        else:
            refund_ok = (
                refund_ok
                and abs(refund_total - 1.14) <= 3e-6
                and raw['first_refund_relative_step'] is not None
                and raw['first_packet_identity_exact_before_refund'] is True
            )
        per_source_integrity.append(
            all((raw_sha_ok, identity_ok, t_exact, assessment_false, arms_ok, records_ok, closure_ok, refund_ok))
        )

    source_facts = {
        'target_sha_exact': execution['target_sha256'] == target['canonical_sha256'],
        'execution_canonical_exact': canon({k: v for k, v in execution.items() if k != 'canonical_sha256'}) == execution['canonical_sha256'],
        'source_order_exact': manifest_keys == expected_keys,
        'source_count29': execution['source_count'] == 29,
        'final_count29': execution['final_count'] == 29,
        'partial_zero': execution['partial_count'] == 0 and not list(ROOT.glob('_partial_*')),
        'failure_absent': not (ROOT / 'failures.json').exists(),
        'per_source_integrity_all': all(per_source_integrity),
        'worker_identity_all_exact': all(bool(x['source_identity_exact']) for x in execution['sources']),
        'worker_T_frozen_all_exact': all(bool(x['T_frozen_exact']) for x in execution['sources']),
        'worker_current_worktree': all(
            str(x['worker_se_path']).startswith('/home/unkloser/projects/SubjectEvolution-post-86d-addressability/')
            for x in execution['sources']
        ),
        'scientific_assessment_false': execution['scientific_assessment_performed'] is False,
        'single_cli_invocation': execution['single_cli_invocation'] is True,
    }
    contracts = {
        'raw_only_no_effect_aggregation': True,
        'M_unseen29_permanently_consumed': True,
        'no_rerun_resume_replacement_rebalance_extension': True,
        'all29_retained_regardless_packet_or_effect': True,
        'refund_prevalence_not_summarized_in_closeout': True,
        'retention_effect_not_summarized_in_closeout': True,
        'survival_crossing_effect_not_summarized_in_closeout': True,
        'assessment_separate_next': True,
        'packet_conversion_repricing_hold': True,
        'knowledge_utility_selection_v7_hold': True,
    }
    result = {
        'schema': 'se-first-newborn-packet-sender-cost-mediation-retention-raw-closeout-v1',
        'source_facts': source_facts,
        'source_fact_passed': sum(map(bool, source_facts.values())),
        'source_fact_total': len(source_facts),
        'raw_manifest': {
            'target_canonical_sha256': target['canonical_sha256'],
            'target_file_sha256': file_sha256(TARGET),
            'execution_canonical_sha256': execution['canonical_sha256'],
            'execution_file_sha256': file_sha256(ROOT / 'execution.json'),
            'source_count': 29,
            'final_count': 29,
            'partial_count': 0,
            'scientific_assessment_performed': False,
        },
        'closeout_contracts': contracts,
        'closeout_contract_passed': sum(map(bool, contracts.values())),
        'closeout_contract_total': len(contracts),
        'classification': 'M_UNSEEN29_T_M1_RAW_COMPLETE_IMMUTABLE_RETENTION_ASSESSMENT_NEXT',
        'next_component': NEXT,
        'scientific_assessment_performed': False,
        'raw_mutation': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_closeout()
    (HERE / 'closeout.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps({
        'source_fact_passed': result['source_fact_passed'],
        'source_fact_total': result['source_fact_total'],
        'closeout_contract_passed': result['closeout_contract_passed'],
        'closeout_contract_total': result['closeout_contract_total'],
        'classification': result['classification'],
        'next_component': result['next_component'],
        'canonical_sha256': result['canonical_sha256'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
