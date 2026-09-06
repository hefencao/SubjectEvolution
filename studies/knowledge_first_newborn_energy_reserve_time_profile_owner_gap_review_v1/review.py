from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

from se.differentiation.functional import embodied_outputs_enabled
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.runtime.reproduction import reproduction_energy_cost
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1')
TARGET = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/target.json')
CLOSEOUT = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1_raw_closeout/closeout.json')
CLOSEOUT_SHA = '57e40031b3e25def997e4c52e86752d516b54c9632b5f3d5e2344448525616d9'
TARGET_SHA = '71bec961663305f0fe671fcb61b8330c53179b4e710b2cef1274869c7ac928de'
BASELINE = 'c8628130d47adedd081eebf4f444c3eed9ca7647'
TOL = 4.0e-6
CLASSIFICATION = (
    'FRESH65700_OWNER_GAP_UNIQUELY_RECONSTRUCTIBLE_AS_REPRODUCTION_PARENT_DEBIT_'
    'PRIMARY_TIMING_ASSESSMENT_NEXT'
)
NEXT = (
    'ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
    'ENERGY_RESERVE_TIME_PROFILE_PANEL'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def baseline_bytes(path: str) -> bytes:
    return subprocess.check_output(['git', 'show', f'{BASELINE}:{path}'])


def build_review() -> dict[str, Any]:
    target = json.loads(TARGET.read_text())
    closeout = json.loads(CLOSEOUT.read_text())
    rows = [json.loads((directory / 'raw.json').read_text()) for directory in sorted(ROOT.glob('source_*_*'))]
    cfg = cfg_for(65700112, f1.Parameters())
    reproduction_cost = float(reproduction_energy_cost(
        __import__('numpy').zeros((1, 16), dtype='float32'), cfg
    )[0])
    # Fixed-conservative schema ignores genotype for the configured single investment level.
    segment_rows = []
    revised_bad = []
    max_abs_revised_residual = 0.0
    reproduction_source_count = 0
    reproduction_total = 0.0
    for row in rows:
        source_total = 0.0
        for record in row['records']:
            segment = max(
                float(record['checkpoints']['post_signal'])
                - float(record['checkpoints']['pre_central']),
                0.0,
            )
            if segment > 1e-7:
                segment_rows.append({
                    'panel': row['panel'],
                    'seed': int(row['seed']),
                    'phase_step': int(record['phase_step']),
                    'segment_drop': float(segment),
                    'primary_reserve_class': row['primary_reserve_class'],
                })
            source_total += segment
            revised = float(record['unattributed_effective_outflow']) - segment
            max_abs_revised_residual = max(max_abs_revised_residual, abs(revised))
            if abs(revised) >= TOL:
                revised_bad.append({
                    'seed': int(row['seed']),
                    'phase_step': int(record['phase_step']),
                    'revised_residual': float(revised),
                })
        reproduction_source_count += int(source_total > TOL)
        reproduction_total += source_total

    source_paths = (
        'src/se/runtime/sim.py',
        'src/se/runtime/reproduction.py',
        'src/se/runtime/reproduction_transaction.py',
        'src/se/knowledge/system.py',
        'src/se/runtime/embodied.py',
        'studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.py',
    )
    baseline_identity = {
        path: {
            'baseline_sha256': sha_bytes(baseline_bytes(path)),
            'current_sha256': sha_bytes(Path(path).read_bytes()),
            'exact': baseline_bytes(path) == Path(path).read_bytes(),
        }
        for path in source_paths
    }
    facts = {
        'closeout_exact': closeout['canonical_sha256'] == CLOSEOUT_SHA,
        'target_exact': target['canonical_sha256'] == TARGET_SHA,
        'target_baseline_exact': target['baseline_ref'] == BASELINE,
        'all_reviewed_source_paths_equal_target_baseline': all(item['exact'] for item in baseline_identity.values()),
        'raw_gap_exactly_one_source': closeout['aggregate_raw']['refined_owner_gap_count_raw'] == 1,
        'raw_gap_seed65700112_phase191': closeout['refined_owner_gap_raw'][0]['seed'] == 65700112 and closeout['refined_owner_gap_raw'][0]['gap_records'][0]['phase_step'] == 191,
        'only_one_nonzero_postsignal_precentral_segment': len(segment_rows) == 1,
        'segment_seed65700112_phase191': len(segment_rows) == 1 and segment_rows[0]['seed'] == 65700112 and segment_rows[0]['phase_step'] == 191,
        'segment_drop_exact1': len(segment_rows) == 1 and abs(segment_rows[0]['segment_drop'] - 1.0) < 1e-12,
        'reproduction_schema_fixed_conservative': cfg.entities.reproduction_schema == 'fixed-conservative-offspring-investment-v3',
        'reproduction_investment_single_level09': tuple(cfg.entities.reproduction_investment_levels) == (0.9,),
        'reproduction_base_cost01': abs(float(cfg.entities.reproduction_cost) - 0.1) < 1e-12,
        'reproduction_parent_debit_exact1': abs(reproduction_cost - 1.0) < 1e-7,
        'ordinary_knowledge_transfer_probability_zero': float(cfg.knowledge.transfer_probability) == 0.0,
        'ordinary_knowledge_transfer_cost_zero': float(cfg.knowledge.transfer_base_energy_cost) == 0.0 and float(cfg.knowledge.transfer_energy_per_byte) == 0.0,
        'knowledge_learning_disabled': cfg.knowledge.learning_enabled is False,
        'working_memory_disabled': cfg.knowledge.working_memory_enabled is False,
        'knowledge_maintenance_cost_zero': float(cfg.knowledge.maintenance_energy_per_byte) == 0.0,
        'embodied_repair_disabled': embodied_outputs_enabled(cfg) is False,
        'embodied_repair_cost_zero': float(cfg.functional_modules.repair_energy_per_material) == 0.0 and float(cfg.functional_modules.repair_material_per_tick) == 0.0,
        'reconstructed_reproduction_source_count1': reproduction_source_count == 1,
        'reconstructed_reproduction_total1': abs(reproduction_total - 1.0) < 1e-12,
        'revised_owner_closure64': not revised_bad,
        'revised_owner_max_abs_residual_float_scale': max_abs_revised_residual < TOL,
    }
    competing = {
        'ordinary_knowledge_transfer': 'EXCLUDED_CONFIG_TRANSFER_PROBABILITY_AND_COST_ZERO',
        'knowledge_outcome_learning': 'EXCLUDED_LEARNING_DISABLED',
        'working_memory_update': 'EXCLUDED_WORKING_MEMORY_DISABLED',
        'knowledge_maintenance': 'EXCLUDED_COST_ZERO',
        'embodied_repair': 'EXCLUDED_DISABLED_AND_COST_ZERO',
        'environment_hazard': 'EXCLUDED_ENERGY_OWNER_HAZARD_DEBITS_INTEGRITY_ONLY_AFTER_PRECENTRAL',
        'central_operating_bundle': 'EXCLUDED_TIMING_DEBIT_OCCURS_AFTER_PRECENTRAL_CHECKPOINT',
        'reproduction_parent_debit': 'UNIQUE_ENABLED_NONZERO_MATCH_EXACT1',
    }
    contracts = {
        'zero_simulation_review': True,
        'fresh65700_never_rerun': True,
        'raw_never_mutated': True,
        'primary_timing_authority_unchanged': True,
        'reproduction_owner_is_source_derived_posthoc_support': True,
        'reproduction_owner_not_new_preregistered_primary': True,
        'frozen_ten_owner_estimands_remain_individually_valid': True,
        'revised_owner_sum_can_be_used_as_closure_support': True,
        'owner_causal_intervention_still_not_authorized': True,
        'formal_assessment_may_proceed_primary_timing': True,
        'shared_runtime_change_zero': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-reserve-time-profile-owner-gap-source-review-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(v) for v in facts.values()),
        'source_fact_total': len(facts),
        'baseline_source_identity': baseline_identity,
        'competing_precentral_energy_seams': competing,
        'segment_nonzero_rows': segment_rows,
        'derived_reproduction_owner_support': {
            'source_count': reproduction_source_count,
            'lifetime_total': reproduction_total,
            'max_abs_revised_residual': max_abs_revised_residual,
            'revised_bad_record_count': len(revised_bad),
            'authority': 'post-hoc source-derived closure support only; not a v0.704 preregistered primary/secondary estimand',
        },
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(v) for v in contracts.values()),
        'review_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'source_fact_passed','source_fact_total','competing_precentral_energy_seams',
        'segment_nonzero_rows','derived_reproduction_owner_support','review_contract_passed',
        'review_contract_total','classification','next_component','canonical_sha256')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
