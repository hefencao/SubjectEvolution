from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
AUDIT = HERE / 'fresh_identity_audit.json'
V0721 = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_information_value_review_v1/review.json')
V0722 = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1/preflight.json')
V0722_SOURCE = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1/preflight.py')
V0722_CORE = Path('studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1/core.py')
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')

V0721_CANON = 'df2490aad4a0d24313e61de1a5c00cb012bc56bfae0b5e7d8965c4882207f8bb'
V0722_CANON = '3edc81c194ecbbdebb7109d685e8ebba59487e3ee8c286316e9f50521aa57b48'
P1 = tuple(range(66100101, 66100133))
P2 = tuple(range(66100201, 66100233))
CLASSIFICATION = (
    'CAUSAL_ESTIMAND_RETAINED_TARGET_FREEZE_BLOCKED_FORMAL_ORCHESTRATION_'
    'PROCESSPOOL_DEVELOPMENT_PREFLIGHT_NEXT'
)
NEXT = (
    'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_'
    'CONVERSION_CAP_CAUSAL_PANEL_FORMAL_PIPELINE'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_review() -> dict[str, Any]:
    audit = json.loads(AUDIT.read_text())
    v0721 = json.loads(V0721.read_text())
    v0722 = json.loads(V0722.read_text())
    preflight_source = V0722_SOURCE.read_text()
    core_source = V0722_CORE.read_text()
    p = f1.Parameters()
    boundary_cfg = {str(seed): cfg_for(seed, p) for seed in (P1[0], P1[-1], P2[0], P2[-1])}

    source_facts = {
        'v0721_exact': v0721['canonical_sha256'] == V0721_CANON,
        'v0722_exact': v0722['canonical_sha256'] == V0722_CANON,
        'dynamic_regime_selected': v0721['selected_estimator'] == 'first_production_saturation_dynamic_regime',
        'planning_fixed64_64_24': (
            v0721['planning_design']['pre_source_search_world_steps'] == 64
            and v0721['planning_design']['post_birth_first_saturation_search_steps'] == 64
            and v0721['planning_design']['paired_post_exposure_followup_steps'] == 24
        ),
        'v0722_mechanics_complete': v0722['mechanical_contract_passed'] == v0722['mechanical_contract_total'] == 33,
        'v0722_phase_driver_exact_to128': (
            v0722['phase_driver_parity']['all_exact'] is True
            and v0722['phase_driver_parity']['ticks'][-1] == 128
        ),
        'v0722_noexposure_categories_covered': {row['category'] for row in v0722['natural_zero_cases'].values()} == {
            'SOURCE_DIED_BEFORE_EXPOSURE', 'NO_SATURATION_WITHIN_FIXED64'
        },
        'v0722_controlled_branch_exercised': v0722['controlled_exposure_pipeline']['exposure_found'] is True,
        'v0722_atomic_persistence_exercised': v0722['persistence_preflight']['single_use_semantics'] is True,
        'v0722_no_processpool_executor': 'ProcessPoolExecutor' not in preflight_source and 'ProcessPoolExecutor' not in core_source,
        'v0722_has_no_future_formal_run_sources': 'def run_sources(' not in preflight_source and 'def run_sources(' not in core_source,
        'fresh66100_audit_clean': all(int(audit[key]) == 0 for key in (
            'current_canonical_worktree_exact_integer_token_hits',
            'other_persistent_worktree_exact_integer_token_hits',
            'external_results_exact_integer_token_hits',
            'git_history_exact_integer_token_hits',
            'filename_exact_token_hits',
        )),
        'fresh66100_result_root_absent': audit['result_root_absent'] is True and not RESULT_ROOT.exists(),
        'fresh66100_seed_count64': len(P1) + len(P2) == 64,
        'candidate_cfg_boundaries_construct': all(
            int(cfg.run.seed) == int(seed)
            and float(cfg.entities.reproduction_threshold) == 1.8
            and cfg.social.share_schema == 'energy-only-v1'
            and float(cfg.social.resource_share_amount) == 0.0
            for seed, cfg in ((int(k), v) for k, v in boundary_cfg.items())
        ),
    }

    review_contracts = {
        'zero_simulation_review': True,
        'candidate_simulation_count_zero': True,
        'keep_selected_causal_question': True,
        'keep_first_saturation_dynamic_regime': True,
        'keep_fixed64_64_24_design': True,
        'keep_noexposure_mechanism_exact_zero': True,
        'keep_realized_exposure_minimum_gate_none': True,
        'reserve_clean66100_identity_without_execution': True,
        'do_not_freeze_target_before_formal_orchestration_preflight': True,
        'do_not_authorize_run_panel': True,
        'require_one_exact_execute_seed_function_shared_by_development_and_formal': True,
        'require_development5204_5205_formal_shell_path': True,
        'require_processpool_two_worker_exercise': True,
        'require_atomic_partial_to_final_in_formal_shell': True,
        'require_typed_noexposure_roundtrip_in_formal_shell': True,
        'require_future_exposed_branch_path_mechanical_exercise': True,
        'controlled_fixture_effect_remains_mechanical_only': True,
        'no_outcome_based_seed_change': True,
        'no_production_parameter_change': True,
        'no_environment_cost_readback_reproduction_change': True,
        'no_selection_or_v7_claim': True,
        'shared_runtime_change_zero': True,
    }

    result = {
        'schema': 'se-first-newborn-energy-conversion-cap-causal-panel-preregistration-review-v1',
        'source_facts': source_facts,
        'source_fact_passed': sum(bool(v) for v in source_facts.values()),
        'source_fact_total': len(source_facts),
        'retained_scientific_question': (
            'Among first-newborn sources that naturally reach pre-treatment channel0 store saturation, '
            'what is the paired 24-step effect of removing only the source-local metabolism conversion cap '
            'on maximum policy-visible reserve, with no-exposure sources contributing mechanism-exact zero?'
        ),
        'retained_design': {
            'panels': {'P1': [P1[0], P1[-1]], 'P2': [P2[0], P2[-1]]},
            'worlds': 64,
            'pre_source_search': 64,
            'post_birth_exposure_search': 64,
            'paired_followup': 24,
            'primary_all_source': 'paired delta max policy-visible energy; no-exposure exact zero',
            'primary_exposed_conditional': 'same paired delta among naturally exposed sources',
            'secondary': 'paired policy-requirement crossing within fixed24',
            'realized_exposure_minimum_gate': None,
            'no_seed_replacement_or_extension': True,
        },
        'fresh_identity': {
            'status': 'RESERVED_PRE_DESIGN_CLEAN_NOT_TARGET_FROZEN',
            'family': audit['candidate_family'],
            'panel_1_seed_range': audit['panel_1_seed_range'],
            'panel_2_seed_range': audit['panel_2_seed_range'],
            'audit_file_sha256': sha(AUDIT),
            'candidate_jobs_executed': 0,
            'result_root_absent': not RESULT_ROOT.exists(),
        },
        'apparatus_gap': {
            'classification': 'FORMAL_ORCHESTRATION_NOT_YET_DEVELOPMENT_EXERCISED',
            'what_is_qualified': [
                'post-repair F1 phase driver continuation through tick128',
                'first-newborn source selection and typed no-exposure semantics',
                'first-saturation pre-treatment trigger',
                'source-local conversion-cap cut and fixed24 paired branch',
                'study-local atomic seed persistence primitive',
            ],
            'what_is_not_yet_qualified': [
                'the exact future formal execute_seed orchestration as one callable',
                'ProcessPoolExecutor worker import/serialization path',
                'formal per-source partial-to-final rename through the future run_sources shell',
                'formal execution manifest assembly from worker returns',
            ],
            'risk_if_target_frozen_now': (
                'The first full exercise of newly composed formal orchestration would occur on single-use fresh66100, '
                'repeating the class of apparatus risk that previously consumed a fresh family without scientific evidence.'
            ),
        },
        'decision': (
            'BLOCK_TARGET_FREEZE_KEEP_CAUSAL_DESIGN_RESERVE_FRESH66100_AND_INSERT_DEVELOPMENT_FORMAL_PIPELINE_PREFLIGHT'
        ),
        'review_contracts': review_contracts,
        'review_contract_passed': sum(bool(v) for v in review_contracts.values()),
        'review_contract_total': len(review_contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'simulation_runs': 0,
        'candidate_simulation_runs': 0,
        'target_frozen': False,
        'formal_panel_authorized': False,
        'intervention_authorized': False,
        'shared_runtime_change': False,
        'selection_qualified': False,
        'V7_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / 'review.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8'
    )
    print(json.dumps({
        'source_fact_passed': result['source_fact_passed'],
        'source_fact_total': result['source_fact_total'],
        'review_contract_passed': result['review_contract_passed'],
        'review_contract_total': result['review_contract_total'],
        'decision': result['decision'],
        'next_component': result['next_component'],
        'canonical_sha256': result['canonical_sha256'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
