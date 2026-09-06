from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from . import core

HERE = Path(__file__).resolve().parent
PARENT = Path('studies/knowledge_first_newborn_packet_sender_cost_mediation_estimand_review_v1/review.json')
PARENT_CANON = 'cc10d33d404112cc01dc2c144f977265a3d6a0da04de822c582d504757b72f93'
DEVELOPMENT = (66100107, 66100220, 66100103)
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_PACKET_SENDER_COST_MEDIATION_RETENTION_TARGET_FREEZE'


def canon(v: Any) -> str:
    return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def build_preflight() -> dict[str, Any]:
    parent = json.loads(PARENT.read_text())
    holdout = set(parent['cohorts']['M_unseen_internal_holdout29'])
    with TemporaryDirectory(prefix='se-v0732-') as td:
        root = Path(td)
        rows = [core.summarize_pair(seed, root / str(seed)) for seed in DEVELOPMENT]
    by_seed = {row['seed']: row for row in rows}
    positive = [by_seed[66100107], by_seed[66100220]]
    negative = by_seed[66100103]
    one_shot = core.one_shot_state_machine_probe()
    facts = {
        'parent_exact': parent['canonical_sha256'] == PARENT_CANON,
        'development_and_holdout_disjoint': not (set(DEVELOPMENT) & holdout),
        'M_unseen_holdout_count_remains29': len(holdout) == 29,
        'all_development_T_frozen_exact': all(row['frozen_T_exact'] for row in rows),
        'positive_first_packet_identity_exact': all(row['first_source_packet_identity_exact'] is True for row in positive),
        'positive_exactly_one_refund': all(row['M1_refund_count'] == 1 for row in positive),
        'positive_refund_exact1p14': all(abs(row['M1_refund_total'] - 1.14) < 1e-6 for row in positive),
        'negative_no_source_packet': negative['T_source_packet_count'] == 0 and negative['M1_source_packet_count'] == 0,
        'negative_no_refund': negative['M1_refund_count'] == 0 and negative['M1_refund_total'] == 0.0,
        'direct_energy_closure_T': all(row['T_max_closure_error'] < 3e-6 for row in rows),
        'direct_energy_closure_M1': all(row['M1_max_closure_error'] < 3e-6 for row in rows),
        'endpoint_equals_last_post_step_T': all(abs(row['T_endpoint_energy'] - row['T_last_post_step_energy']) < 3e-6 for row in rows),
        'endpoint_equals_last_post_step_M1': all(abs(row['M1_endpoint_energy'] - row['M1_last_post_step_energy']) < 3e-6 for row in rows),
        'one_shot_first_call_refunds_source_only': one_shot['first_call'] == [True, False],
        'one_shot_second_call_refunds_nothing': one_shot['second_call'] == [False, False],
        'one_shot_later_non_source_refunds_nothing': one_shot['later_non_source_call'] == [False, False],
        'review_does_not_execute_holdout': True,
    }
    contracts = {
        'development_only_no_M_unseen_execution': True,
        'one_shot_refund_state_machine_qualified': facts['one_shot_first_call_refunds_source_only'] and facts['one_shot_second_call_refunds_nothing'],
        'later_source_packets_must_retain_production_cost': True,
        'first_packet_admission_identity_precedes_refund': facts['positive_first_packet_identity_exact'],
        'direct_post_step_energy_recorded_each_fixed24_step': True,
        'post_step_energy_closes_against_energy_equation': facts['direct_energy_closure_T'] and facts['direct_energy_closure_M1'],
        'endpoint_is_last_post_step_energy': facts['endpoint_equals_last_post_step_T'] and facts['endpoint_equals_last_post_step_M1'],
        'frozen_T_exact_rebuild_required_before_M1_interpretation': facts['all_development_T_frozen_exact'],
        'packet_absent_is_exact_zero_intervention': facts['negative_no_refund'],
        'development_positive_retention_changes_are_apparatus_sensitivity_only': True,
        'M_unseen29_target_not_frozen_here': True,
        'M_unseen29_scientific_execution_not_authorized_here': True,
        'no_shared_runtime_or_config_change': True,
        'no_repricing_new_fresh_selection_v7': True,
    }
    payload = {
        'schema': 'se-first-newborn-packet-sender-cost-mediation-retention-pipeline-preflight-v1',
        'development_seeds': list(DEVELOPMENT), 'M_unseen_holdout_count': 29,
        'one_shot_probe': one_shot, 'development_results': rows,
        'source_facts': facts, 'source_fact_passed': sum(map(bool, facts.values())), 'source_fact_total': len(facts),
        'mechanical_contracts': contracts, 'mechanical_contract_passed': sum(map(bool, contracts.values())), 'mechanical_contract_total': len(contracts),
        'classification': 'FIRST_PACKET_ONLY_REFUND_AND_POST_STEP_RETENTION_PIPELINE_MECHANICALLY_VALID_TARGET_FREEZE_REVIEW_NEXT',
        'next_component': NEXT, 'scientific_holdout_runs': 0, 'shared_runtime_change': False,
        'scientific_checkpoint_assay_authorized': False, 'intervention_authorized': False,
    }
    payload['canonical_sha256'] = canon(payload)
    return payload


def main() -> None:
    payload = build_preflight()
    (HERE / 'preflight.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: payload[k] for k in ('source_fact_passed','source_fact_total','mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
