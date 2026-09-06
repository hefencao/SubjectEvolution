from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

import numpy as np

from se.differentiation.physiology import (
    fixed_budget_resource_conversion_enabled,
    fixed_budget_resource_storage_enabled,
    spatial_processing_enabled,
    storage_constrained_intake_enabled,
)
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
FRESH65700 = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1')
FRESH656 = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_flow_panel_v1')
V0710 = Path('studies/knowledge_first_newborn_reserve_formation_temporal_decomposition_review_v1/review.json')
V0707 = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1_assessment/assessment.json')
V0695 = Path('studies/knowledge_first_newborn_energy_flow_panel_v1_assessment/assessment.json')

V0710_SHA = 'ba412ab45c35665ab1c4bf98017e689ca9acf6367b7929cde3da467f142597d2'
V0707_SHA = 'dedd5fabee315d8c1db15090041f9793f7e67a0db1b4d7e4f90f39d5a5101126'
V0695_SHA = 'dfa3f93e0922f7e1c575c2b878791f236eaa3b509b4b1951cfff7698d9d720a7'

SOURCE_FILES = {
    'resource_metabolism': Path('src/se/runtime/resource_metabolism.py'),
    'harvest_commit': Path('src/se/runtime/harvest_commit.py'),
    'share_settlement': Path('src/se/runtime/share_settlement.py'),
    'subject_object_interaction': Path('src/se/runtime/subject_object_interaction.py'),
    'niches': Path('src/se/env/niches.py'),
    'physiology': Path('src/se/differentiation/physiology.py'),
}
EXPECTED_SOURCE_SHA = {
    'resource_metabolism': '4bd7ff2e74b6279f0804d247e7355acb6b1d32bc688bcf489e04624085900005',
    'harvest_commit': '0d3adddc0fe0d228ff3ce69cf220486aa654e37002463905485e9d910acf2fc4',
    'share_settlement': 'e98f7df1f8d9e04772244c43d55d64bcef20823cb19e61feb0f70e12298be0dd',
    'subject_object_interaction': '29ce8c132a347d7455ebd8bb3d00fa2dd839ac4fa1ac70d9b42b25c889756f18',
    'niches': '05f1571fb8cae0f4b7176c03da7c90952ac0bb9129f9afac62d56c3458bee12f',
    'physiology': '61893bfd1b2f89330f3fbb2dcc035629ca2639ccce15e205c14efd3c417b6644',
}

CLASS = 'ENERGY_ACQUISITION_CADENCE_SPLITS_STORE_INGRESS_AFFINITY_AND_CONVERSION_EXISTING_FROZEN_RAW_INSUFFICIENT_DEVELOPMENT_OBSERVER_PREFLIGHT_NEXT'
NEXT = 'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_OBSERVER'


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def corr(xs: list[float], ys: list[float]) -> float:
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return float(num / den)


def build_review() -> dict[str, Any]:
    v0710 = json.loads(V0710.read_text())
    v0707 = json.loads(V0707.read_text())
    v0695 = json.loads(V0695.read_text())
    cfg = cfg_for(5204, f1.Parameters())

    raw657 = [json.loads(p.read_text()) for p in sorted(FRESH65700.glob('source_*_*/raw.json'))]
    raw656 = [json.loads(p.read_text()) for p in sorted(FRESH656.glob('source_*_*/raw.json'))]
    run_dirs = []
    for source_dir in sorted(p for p in FRESH65700.glob('source_*_*') if p.is_dir()):
        runs = list((source_dir / 'f1').glob('*'))
        if len(runs) == 1:
            run_dirs.append(runs[0])

    required_missing657 = {
        'source_action_counts': 'action_counts',
        'source_harvest_attempt_count': 'harvest_attempt_count',
        'source_harvest_success_count': 'harvest_success_count',
        'source_harvest_resource_delta': 'harvest_resource_delta_sum',
        'source_resource_store': 'max_resource_store',
        'source_genotype': 'source_genotype',
        'source_resource_affinity': 'source_resource_affinity',
        'source_conversion_capacity': 'source_conversion_capacity',
    }
    missing657 = {
        name: all(field not in row for row in raw657)
        for name, field in required_missing657.items()
    }

    h0 = [float(r['harvest_resource_delta_sum'][0]) for r in raw656]
    realized = [float(r['realized_harvested_energy']) for r in raw656]
    fresh656_support = {
        'source_count': len(raw656),
        'harvest_attempt_any_count': sum(int(r['harvest_attempt_count']) > 0 for r in raw656),
        'harvest_success_any_count': sum(int(r['harvest_success_count']) > 0 for r in raw656),
        'harvest_attempt_total': sum(int(r['harvest_attempt_count']) for r in raw656),
        'harvest_success_total': sum(int(r['harvest_success_count']) for r in raw656),
        'harvest_channel0_any_count': sum(value > 1e-9 for value in h0),
        'realized_energy_any_count': sum(value > 1e-9 for value in realized),
        'realized_without_source_harvest_channel0_count': sum(
            harvest <= 1e-9 and energy > 1e-9 for harvest, energy in zip(h0, realized, strict=True)
        ),
        'realized_without_source_harvest_channel0_seeds': [
            int(r['seed']) for r, harvest, energy in zip(raw656, h0, realized, strict=True)
            if harvest <= 1e-9 and energy > 1e-9
        ],
        'harvest_channel0_realized_energy_pearson': corr(h0, realized),
        'terminal_store0_positive_count': sum(float(r['terminal_resource_store'][0]) > 1e-6 for r in raw656),
    }

    p = cfg.physiology
    e = cfg.environment
    ent = cfg.entities
    base_conversion = float(p.resource_conversion_per_tick[0])
    base_store = float(p.resource_store_base_capacity[0])
    conversion_factor_bounds = [0.5, 1.5]
    store_factor_bounds = [0.5, 1.5]
    source_facts = {
        'v0710_exact': v0710['canonical_sha256'] == V0710_SHA,
        'v0707_exact': v0707['canonical_sha256'] == V0707_SHA,
        'v0695_exact': v0695['canonical_sha256'] == V0695_SHA,
        'production_source_sha_exact': all(file_sha(SOURCE_FILES[key]) == sha for key, sha in EXPECTED_SOURCE_SHA.items()),
        'fresh65700_raw_count_64': len(raw657) == 64,
        'fresh656_raw_count_64': len(raw656) == 64,
        'fresh65700_required_source_fields_absent': all(missing657.values()),
        'fresh65700_run_dir_count_64': len(run_dirs) == 64,
        'fresh65700_metrics_empty_64': sum((run / 'metrics.csv').stat().st_size == 0 for run in run_dirs) == 64,
        'fresh65700_knowledge_events_empty_64': sum((run / 'knowledge_events.jsonl').stat().st_size == 0 for run in run_dirs) == 64,
        'fresh65700_evolution_progress_population_single_row_64': sum(
            sum(1 for _ in (run / 'evolution_progress.jsonl').open()) == 1 for run in run_dirs
        ) == 64,
        'delayed_resource_metabolism_enabled': p.schema == 'transport-metabolism-messenger-tissue-resource-v5',
        'storage_constrained_intake_enabled': storage_constrained_intake_enabled(cfg),
        'spatial_processing_disabled': not spatial_processing_enabled(cfg),
        'processing_energy_zero_all_channels': tuple(p.resource_processing_energy_per_unit) == (0.0, 0.0, 0.0, 0.0),
        'independent_channel_conversion': p.resource_conversion_network_schema == 'independent-channel-effects-v1',
        'fixed_budget_conversion_disabled': not fixed_budget_resource_conversion_enabled(cfg),
        'fixed_budget_storage_disabled': not fixed_budget_resource_storage_enabled(cfg),
        'channel0_only_energy_effect': tuple(tuple(row) for row in e.resource_effect_matrix)[0][0] == 1.0 and all(
            float(e.resource_effect_matrix[index][0]) == 0.0 for index in (1, 2, 3)
        ),
        'positive_conversion_capacity_theoretical': base_conversion > 0.0,
        'fresh656_harvest_resolution_universal': fresh656_support['harvest_attempt_any_count'] == fresh656_support['harvest_success_any_count'] == 64 and fresh656_support['harvest_attempt_total'] == fresh656_support['harvest_success_total'] == 751,
        'fresh656_nonharvest_store_ingress_empirically_required': fresh656_support['realized_without_source_harvest_channel0_count'] == 4,
    }

    production_path = {
        'tick_order': [
            'settle_resource_metabolism_before_step',
            'policy/intent/resolution',
            'object interaction/custody',
            'HARVEST commit to raw store',
            'raw SHARE settlement',
            'remaining world/operating costs',
        ],
        'energy_realization_rule_current_f1': 'At step start, channel0 store is converted under inherited per-channel conversion capacity; processing support is disabled and processing energy cost is zero; channel0 converted amount maps 1:1 to potential energy before max-energy clipping.',
        'harvest_assimilation_rule': 'HARVEST gathered raw is multiplied by inherited normalized resource affinity before bounded storage.',
        'resource_store_positive_ingress_owners': [
            'HARVEST assimilated raw via commit_assimilated_harvest/store_assimilated_resources',
            'raw-resource SHARE receiver transfer via commit_shares',
            'object-to-subject material transfer via subject_object_interaction settlement',
        ],
        'resource_store_negative_or_consuming_owners': [
            'metabolism conversion',
            'store decay',
            'raw-resource SHARE sender transfer',
            'subject-to-object material deposit',
            'death cleanup/loss after source death',
        ],
        'base_channel0_conversion_per_tick': base_conversion,
        'theoretical_channel0_conversion_capacity_range': [base_conversion * conversion_factor_bounds[0], base_conversion * conversion_factor_bounds[1]],
        'base_channel0_store_capacity': base_store,
        'theoretical_channel0_store_capacity_range': [base_store * store_factor_bounds[0], base_store * store_factor_bounds[1]],
        'resource_affinity_schema': ent.resource_affinity_schema,
        'resource_affinity_strength': float(ent.resource_affinity_strength),
        'resource_affinity_min_efficiency': float(ent.resource_affinity_min_efficiency),
        'resource_affinity_max_efficiency': float(ent.resource_affinity_max_efficiency),
        'store_decay_per_tick': float(p.resource_store_decay_per_tick[0]),
    }

    frozen_observability = {
        'fresh65700': {
            'has_per_tick_realized_energy_cadence': True,
            'has_source_harvest_action_resolution': False,
            'has_source_raw_channel_ingress': False,
            'has_source_store_state': False,
            'has_source_affinity': False,
            'has_source_conversion_capacity': False,
            'same_source_ingress_conversion_join_possible': False,
        },
        'fresh656': {
            'has_lifetime_source_harvest_action_resolution': True,
            'has_lifetime_source_harvest_raw_channel_sums': True,
            'has_lifetime_realized_energy': True,
            'has_max_and_terminal_store': True,
            'has_per_tick_cadence': False,
            'same_family_as_fresh65700_classes': False,
        },
        'conclusion': 'No existing frozen artifact can join fresh65700 reserve class to source-specific per-tick store ingress, affinity and conversion capacity. A new observer is required for that decomposition; a new fresh panel is not yet required.',
    }

    minimal_observer = {
        'scope': 'study-local observer only; development5204/5205 mechanical preflight first',
        'source_identity': ['stable entity_id', 'source birth phase'],
        'static_source_fields': ['resource_affinity[4]', 'resource_store_capacity[4]', 'resource_conversion_capacity[4]'],
        'per_tick_pre_metabolism': ['resource_store_before[4]', 'energy_before'],
        'per_tick_metabolism': ['converted_by_entity[4]', 'decayed_by_entity[4]', 'energy_after', 'realized_energy_delta'],
        'per_tick_harvest': ['HARVEST selected', 'resolution success/failure', 'raw resource_delta[4]', 'harvest-only store delta[4]'],
        'per_tick_other_store_ingress': ['raw SHARE net store delta[4]', 'object interaction net store delta[4]'],
        'per_tick_end': ['resource_store_end[4]'],
        'required_closure': 'post-metabolism store + isolated HARVEST/share/object net deltas must equal end store, and end store must become next alive tick pre-metabolism store within float tolerance',
        'shared_runtime_change_required': False,
    }

    contracts = {
        'zero_simulation': True,
        'no_raw_mutation': True,
        'no_new_fresh': True,
        'harvest_is_not_immediate_energy_current_f1': True,
        'processing_energy_rejection_excluded_by_config': all(float(x) == 0.0 for x in p.resource_processing_energy_per_unit),
        'spatial_processing_excluded_by_config': not spatial_processing_enabled(cfg),
        'channel0_is_only_direct_resource_energy_channel': source_facts['channel0_only_energy_effect'],
        'conversion_capacity_has_inherited_threefold_theoretical_span': np.allclose(production_path['theoretical_channel0_conversion_capacity_range'], [0.02, 0.06]),
        'store_capacity_has_inherited_threefold_theoretical_span': np.allclose(production_path['theoretical_channel0_store_capacity_range'], [0.6, 1.8]),
        'affinity_is_inherited_and_pre_store': ent.resource_affinity_schema == 'normalized-four-resource-affinity-v1',
        'harvest_resolution_not_general_absence_in_fresh656': fresh656_support['harvest_success_any_count'] == 64,
        'nonharvest_store_ingress_observed_in_fresh656': fresh656_support['realized_without_source_harvest_channel0_count'] == 4,
        'fresh65700_same_source_decomposition_irrecoverable': not frozen_observability['fresh65700']['same_source_ingress_conversion_join_possible'],
        'fresh656_cannot_substitute_for_fresh65700_class_join': not frozen_observability['fresh656']['same_family_as_fresh65700_classes'],
        'minimal_observer_uses_existing_production_seams': True,
        'minimal_observer_shared_runtime_change_zero': not minimal_observer['shared_runtime_change_required'],
        'development_preflight_before_fresh': True,
        'central_cost_decomposition_remains_parked': True,
        'parameter_intervention_not_authorized': True,
        'environment_intervention_not_authorized': True,
    }

    result = {
        'schema': 'se-first-newborn-energy-acquisition-cadence-identifiability-review-v1',
        'source_identity_sha256': {key: file_sha(path) for key, path in SOURCE_FILES.items()},
        'source_facts': source_facts,
        'source_fact_passed': sum(bool(value) for value in source_facts.values()),
        'source_fact_total': len(source_facts),
        'production_path': production_path,
        'fresh656_support': fresh656_support,
        'fresh65700_missing_source_fields': missing657,
        'frozen_observability': frozen_observability,
        'minimal_observer': minimal_observer,
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(value) for value in contracts.values()),
        'review_contract_total': len(contracts),
        'interpretation_boundary': {
            'cadence_bottleneck': 'v0.710 realized-energy cadence cannot be reduced to HARVEST frequency: current production mediates energy through raw ingress, inherited affinity, bounded store and inherited conversion capacity.',
            'fresh656_support': 'Independent fresh656 shows HARVEST resolution is broadly available and strongly correlates with realized energy, but four sources realize energy without own HARVEST channel0, proving other store ingress matters.',
            'frozen_limit': 'fresh65700 lacks the source-specific action/store/genotype fields needed to assign its class differences to ingress versus affinity versus conversion.',
            'admission': 'Admit only a development mechanical preflight of a study-local observer; do not allocate fresh worlds or tune costs/environment.',
        },
        'classification': CLASS,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'new_fresh_authorized': False,
        'intervention_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    keys = (
        'source_fact_passed', 'source_fact_total', 'production_path', 'fresh656_support',
        'frozen_observability', 'minimal_observer', 'review_contract_passed',
        'review_contract_total', 'classification', 'next_component', 'canonical_sha256',
    )
    print(json.dumps({key: result[key] for key in keys}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
