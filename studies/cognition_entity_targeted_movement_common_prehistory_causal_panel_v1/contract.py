from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any, Iterable

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
STUDY_ID = 'COGNITION_ENTITY_TARGETED_MOVEMENT_COMMON_PREHISTORY_CAUSAL_PANEL_V1'
TARGET_SCHEMA = 'subjectevolution-entity-targeted-movement-common-prehistory-causal-target-v1'
SEED_RESULT_SCHEMA = 'subjectevolution-entity-targeted-movement-common-prehistory-causal-seed-result-v1'
EXECUTION_SCHEMA = 'subjectevolution-entity-targeted-movement-common-prehistory-causal-execution-v1'
ASSESSMENT_SCHEMA = 'subjectevolution-entity-targeted-movement-common-prehistory-causal-assessment-v1'
ARTIFACT_MANIFEST_SCHEMA = 'subjectevolution-entity-targeted-movement-common-prehistory-causal-artifact-manifest-v1'

SEEDS = tuple(range(419101, 419133))
EXPOSURE_WINDOW_STEPS = 1024
POST_LANDMARK_FOLLOWUP_STEPS = 1024
PRIMARY_CONTACT_FOLLOWUP_STEPS = 256
OBSERVER_CHECKPOINTS = (64, 128, 256, 512, 1024)
MINIMUM_EFFECTIVE_STEERING_EXPOSURE_SOURCES = 8
REQUIRED_POSITIVE_ALL_SOURCE_COUNT = 24
POSITIVE_SOURCE_FRACTION_REQUIRED = 0.75
MAXIMUM_TOTAL_WORLD_STEPS = 98_368
TRANSACTION_SCHEMA = 'local-reciprocal-joint-birth-v1'
ENABLED_NATAL_SCHEMA = 'inherited-energy-costed-isotropic-natal-dispersal-v1'
NATAL_MAX_DISTANCE = 4.0
NATAL_ENERGY_PER_DISTANCE = 0.01 / 0.35
ENABLED_MOVEMENT_SCHEMA = 'current-observed-entity-targeted-move-social-v1'
PRIMARY_ENDPOINT = 'landmark_target_pair_one_cell_contact_fraction_followup_1_256'
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1')
LOG_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1_logs')

FRESH_AUDIT_FILE_SHA256 = 'f41ed252df258e75a3b452441e3e250b2fcebe06bf02562cd15929646672db94'
DESIGN_CONTRACT_FILE_SHA256 = '561aa0562add1d77db38c1a097a0c85351a6a5d22ed93520ec71336bb71ee4ba'
CUT_FILE_SHA256 = '05a9731b4bb1c638d6dfaccc3121b9e2851524f03277c3cc91ba278ef776df9b'
OBSERVER_FILE_SHA256 = '6b8909d8fc461158c57a68c0bb6250cf4dd64a02be2fbff58340d33a5ae7587f'
V0527_REVIEW_CANONICAL_SHA256 = 'fee30afd60527ea723b7d33cb0dfd470f84829494fbfd01e99488bc05f8c7139'
V0527_REVIEW_FILE_SHA256 = '5dbd0c535b1970e2fd4253ab9e39e0b58703b37b0a1b4ea6bf1d45c905caa6ba'
V0528_PREFLIGHT_CANONICAL_SHA256 = '18144c702a66271ce9cf72d79b8ba5cb79d77f558095a82c0c1e6aea825f409b'
V0528_PREFLIGHT_FILE_SHA256 = '4a6d040bd34213ab5324d0355c625a2883e92b2563c7aea74fb4f98ca652358c'
# Filled only after the non-panel full-runner pre-execution gate is byte-stable.
PREEXEC_CANONICAL_SHA256 = '0526b697468f655c0d834380c268052c2c9fa0941f0b419d3e7e80938edf6ba0'
PREEXEC_FILE_SHA256 = '821d11142ed9598654be2a12fe162d0f4fb3b5fcace4acc196ab5f6aa0fa591a'


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify_primary(values: Iterable[float], *, effective_exposure_source_count: int) -> dict[str, Any]:
    vals = [float(v) for v in values]
    if len(vals) != len(SEEDS) or any(not math.isfinite(v) for v in vals):
        raise ValueError('primary must contain all 32 finite source deltas')
    if not (0 <= effective_exposure_source_count <= len(SEEDS)):
        raise ValueError('effective exposure count outside panel')
    positive = sum(v > 0.0 for v in vals)
    zero = sum(v == 0.0 for v in vals)
    negative = len(vals) - positive - zero
    median = float(statistics.median(vals))
    mean = float(statistics.fmean(vals))
    if effective_exposure_source_count < MINIMUM_EFFECTIVE_STEERING_EXPOSURE_SOURCES:
        status = 'INSUFFICIENT_EFFECTIVE_STEERING_EXPOSURE_SUPPORT_NO_CONTACT_PERSISTENCE_SIGN_CLAIM'
        evaluated = False
        qualified = False
    else:
        evaluated = True
        qualified = positive >= REQUIRED_POSITIVE_ALL_SOURCE_COUNT and median > 0.0
        status = (
            'DEVELOPMENT_GRADE_POSITIVE_ENTITY_TARGETED_MOVEMENT_CONTACT_PERSISTENCE_EFFECT'
            if qualified else
            'COMMON_EXPOSURE_SUPPORTED_POSITIVE_ENTITY_TARGETED_MOVEMENT_CONTACT_PERSISTENCE_EFFECT_NOT_QUALIFIED'
        )
    return {
        'status': status,
        'all_source_count': len(vals),
        'effective_steering_exposure_source_count': int(effective_exposure_source_count),
        'minimum_effective_steering_exposure_sources': MINIMUM_EFFECTIVE_STEERING_EXPOSURE_SOURCES,
        'direction_evaluated': evaluated,
        'positive_all_source_primary_count': int(positive),
        'zero_all_source_primary_count': int(zero),
        'negative_all_source_primary_count': int(negative),
        'required_positive_all_source_count': REQUIRED_POSITIVE_ALL_SOURCE_COUNT,
        'all_source_primary_median': median,
        'all_source_primary_mean': mean,
        'positive_median_required': True,
        'effect_size_floor': None,
        'development_grade_positive_contact_persistence_effect': qualified,
        'selection_qualification': False,
        'V7_authorized': False,
    }


def _source_paths() -> tuple[str, ...]:
    f = 'studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1'
    return (
        'docs/迭代/v0.527_current-observed_entity_targeted_move_social_activation_estimand_v2_source-first审查.md',
        'docs/迭代/v0.528_current-observed_entity_targeted_move_social_bearing-expression-cut_common-prehistory机械预检.md',
        'docs/迭代/v0.529_current-observed_entity_targeted_move_social_common-prehistory_causal_panel预注册.md',
        'studies/cognition_entity_targeted_movement_activation_estimand_review_v2/review.json',
        'studies/cognition_entity_targeted_movement_bearing_expression_cut_preflight_v1/preflight.json',
        f'{f}/README.md', f'{f}/LOCAL_RUN_COMMANDS.md', f'{f}/study.json',
        f'{f}/fresh_seed_audit.json', f'{f}/design_contract.json', f'{f}/cut.py', f'{f}/observer.py',
        f'{f}/contract.py', f'{f}/run_panel.py', f'{f}/independent_assessment.py',
        f'{f}/preexec_integration.py', f'{f}/preexec_integration.json', f'{f}/test_contract.py',
        'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2/runner_core.py',
        'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/observer.py',
        'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
        'configs/mvp_small.json',
        'src/se/cfg.py', 'src/se/config_identity.py', 'src/se/checkpointing.py', 'src/se/execution.py',
        'src/se/intents.py', 'src/se/policy.py', 'src/se/random_api.py',
        'src/se/runtime/birth_runtime.py', 'src/se/runtime/entity_targeted_movement.py',
        'src/se/runtime/natal_dispersal.py', 'src/se/runtime/reproduction.py',
        'src/se/runtime/reproduction_pairing.py', 'src/se/runtime/reproduction_transaction.py',
        'src/se/runtime/sim.py', 'src/se/runtime/state.py', 'src/se/subject_vm/storage.py',
    )


def _load_json_identity(path: Path, *, file_sha: str, canonical_key: str, canonical_sha: str) -> dict[str, Any]:
    if file_sha256(path) != file_sha:
        raise ValueError(f'file identity drift: {path}')
    data = json.loads(path.read_text())
    if data.get(canonical_key) != canonical_sha:
        raise ValueError(f'canonical identity drift: {path}')
    return data


def _verify_parent_contracts() -> None:
    review = PROJECT / 'studies/cognition_entity_targeted_movement_activation_estimand_review_v2/review.json'
    preflight = PROJECT / 'studies/cognition_entity_targeted_movement_bearing_expression_cut_preflight_v1/preflight.json'
    _load_json_identity(review, file_sha=V0527_REVIEW_FILE_SHA256, canonical_key='review_canonical_sha256', canonical_sha=V0527_REVIEW_CANONICAL_SHA256)
    _load_json_identity(preflight, file_sha=V0528_PREFLIGHT_FILE_SHA256, canonical_key='canonical_sha256', canonical_sha=V0528_PREFLIGHT_CANONICAL_SHA256)
    for name, expected in (
        ('fresh_seed_audit.json', FRESH_AUDIT_FILE_SHA256),
        ('design_contract.json', DESIGN_CONTRACT_FILE_SHA256),
        ('cut.py', CUT_FILE_SHA256),
        ('observer.py', OBSERVER_FILE_SHA256),
    ):
        if file_sha256(STUDY / name) != expected:
            raise ValueError(f'{name} drift')
    preexec = STUDY / 'preexec_integration.json'
    if PREEXEC_CANONICAL_SHA256 != '__PREFREEZE__':
        _load_json_identity(preexec, file_sha=PREEXEC_FILE_SHA256, canonical_key='canonical_sha256', canonical_sha=PREEXEC_CANONICAL_SHA256)


def _load_audit() -> dict[str, Any]:
    data = json.loads((STUDY / 'fresh_seed_audit.json').read_text())
    if data.get('status') != 'PASS' or data.get('selected_family') != '419xxx':
        raise ValueError('fresh audit family/status drift')
    if data.get('candidate_seeds') != list(SEEDS) or data.get('candidate_seed_count') != len(SEEDS):
        raise ValueError('fresh audit panel drift')
    if data.get('git_independent_selected_family_hits') != 0 or data.get('external_bounded_selected_family_hits') != 0:
        raise ValueError('fresh audit collision drift')
    if data.get('candidate_outcome_data_read_for_selection') is not False or data.get('simulation_step_calls_during_audit') != 0:
        raise ValueError('fresh audit outcome/execution boundary drift')
    return data


def build_target(project: Path = PROJECT) -> dict[str, Any]:
    if PREEXEC_CANONICAL_SHA256 == '__PREFREEZE__' or PREEXEC_FILE_SHA256 == '__PREFREEZE__':
        raise RuntimeError('preexec identity not frozen')
    audit = _load_audit()
    _verify_parent_contracts()
    if RESULT_ROOT.exists() or LOG_ROOT.exists():
        raise FileExistsError('formal result/log root exists before prereg freeze')
    design = json.loads((STUDY / 'design_contract.json').read_text())
    unsigned = {
        'schema': TARGET_SCHEMA,
        'study_id': STUDY_ID,
        'evidence_class': 'PREREGISTRATION',
        'parent_experiment_id': 'PREFLIGHT_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_BEARING_EXPRESSION_CUT_COMMON_PREHISTORY',
        'runtime_version': '0.280.0',
        'source_panel': {'seeds': list(SEEDS), 'source_count': len(SEEDS), 'fresh_seed_audit': audit, 'outcome_independent': True},
        'baseline_context': {
            'config': 'configs/mvp_small.json',
            'world_override': {'initial_entities': 24, 'max_entities': 64},
            'grid': [64, 64], 'periodic': True,
            'standing_graph_bootstrap_same_all_arms': True,
            'reproduction_transaction_schema': TRANSACTION_SCHEMA,
            'natal_dispersal_schema': ENABLED_NATAL_SCHEMA,
            'natal_dispersal_max_distance_world_units': NATAL_MAX_DISTANCE,
            'natal_dispersal_energy_per_distance': NATAL_ENERGY_PER_DISTANCE,
            'entity_targeted_movement_schema': ENABLED_MOVEMENT_SCHEMA,
            'movement_locality_reproduction_mutation_joint_economics_retuned': False,
        },
        'common_prehistory_contract': {
            'exposure_window_steps': EXPOSURE_WINDOW_STEPS,
            'same_enabled_config_all_arms': True,
            'bearing_expression_cut_active': True,
            'prospective_anchor': 'first tick with >=1 natural production would-be-applied entity-targeted MOVE_SOCIAL row whose production target bearing differs from ordinary pre-mediation direction',
            'rolling_tick_start_checkpoint': True,
            'anchor_reads_structural_genotype_lineage_fitness_mate_correctness_future_outcome': False,
            'no_exposure_by_fixed_window_primary_delta': 0.0,
            'replacement_after_no_exposure': False, 'adaptive_extension': False, 'run_until_k_exposures': False,
        },
        'branch_contract': {
            'arms': {'T': 'production entity-targeted bearing expression', 'C': 'continue study-local bearing-only expression cut'},
            'same_tick_start_checkpoint': True, 'same_enabled_runtime_config': True,
            'landmark_step_reexecuted_both_arms': True,
            'post_landmark_followup_steps_excluding_landmark': POST_LANDMARK_FOLLOWUP_STEPS,
            'observer_checkpoints_after_landmark': list(OBSERVER_CHECKPOINTS),
            'primary_contact_followup_steps': PRIMARY_CONTACT_FOLLOWUP_STEPS,
            'cut_owner': f'{STUDY.relative_to(PROJECT)}/cut.py::bearing_expression_cut',
            'treatment_owner': 'se.runtime.entity_targeted_movement.mediate_current_observed_entity_targeted_move_social',
            'production_candidate_action_target_detection_same_at_landmark': True,
            'worker_count_scientific_identity': False,
            'replay_config_validity': 'T.cfg == C.cfg == checkpoint source config after exactly declared run.ticks <- final_tick override',
            'wrong_horizon_and_model_semantic_drift_fail_closed': True,
        },
        'primary_estimand': {
            'name': 'D_contact256', 'endpoint': PRIMARY_ENDPOINT, 'formula': 'T - C',
            'all_predeclared_sources': True, 'no_exposure_source_delta': 0.0,
            'landmark_pairs': 'all unique directed carrier_entity_id,target_entity_id pairs in the prospective steering-changed anchor audit',
            'numerator': 'pair-ticks over followup 1..256 with owner and target alive and periodic Chebyshev cell distance <=1',
            'denominator': 'landmark directed pair count * 256 fixed ticks',
            'dead_or_missing_pair_tick': 0.0,
            'post_treatment_survival_conditioning': False,
            'structural_class_used': False,
            'meaning': 'causal persistence of natural current-observed target contact after bearing expression',
        },
        'support_and_direction_contract': {
            'minimum_effective_steering_exposure_sources': MINIMUM_EFFECTIVE_STEERING_EXPOSURE_SOURCES,
            'support_gate_pre_treatment_only': True,
            'direction_values': 'all 32 predeclared primary deltas',
            'positive_source_fraction_required': POSITIVE_SOURCE_FRACTION_REQUIRED,
            'required_positive_all_source_count': REQUIRED_POSITIVE_ALL_SOURCE_COUNT,
            'positive_median_all_source_required': True,
            'effect_size_floor': None,
            'secondary_cannot_rescue_primary': True,
            'selection_qualification': False, 'V7_authorized': False,
        },
        'secondary_estimands': design['secondary_layers'],
        'validity_and_stop_contract': {
            'no_seed_replacement': True, 'no_window_extension': True, 'no_run_until_k': True,
            'no_hidden_structural_genotype_lineage_fitness_mate_selector': True,
            'anchor_audit_exact_source_T_C_required': True,
            'runtime_exception_or_partial_source': 'HALT_PANEL_NO_AUTOMATIC_RERUN',
            'malformed_identity_or_observer_binding': 'FAIL_CLOSED',
            'expected_replay_config_exact_required': True,
            'allowed_replay_override_set': ['run.ticks <- final_tick'],
            'wrong_horizon_or_model_semantic_drift': 'FAIL_CLOSED',
            'scientific_assessment_independent_raw_only': True,
        },
        'execution_contract': {
            'result_root': str(RESULT_ROOT), 'log_root': str(LOG_ROOT),
            'result_root_absent_at_freeze': True, 'log_root_absent_at_freeze': True,
            'single_use_result_root': True, 'single_use_log_root': True, 'source_process_isolation': True,
            'max_workers_allowed': [0, 16], 'worker_count_scientific_identity': False,
            'first_child_failure_terminates_active_children': True,
            'partial_prefix': '_partial_seed_', 'final_source_prefix': 'seed_',
            'runner_scientific_assessment': False, 'independent_raw_only_assessment': True, 'assessment_single_use': True,
            'exposure_window_steps': EXPOSURE_WINDOW_STEPS,
            'post_landmark_followup_steps_excluding_landmark': POST_LANDMARK_FOLLOWUP_STEPS,
            'branch_steps_per_exposed_source': 2 * (1 + POST_LANDMARK_FOLLOWUP_STEPS),
            'maximum_total_world_steps': MAXIMUM_TOTAL_WORLD_STEPS,
            'automatic_rerun_resume_overwrite_after_failure': False,
        },
        'preexecution_validation': {
            'full_runner_preexec_canonical_sha256': PREEXEC_CANONICAL_SHA256,
            'full_runner_preexec_file_sha256': PREEXEC_FILE_SHA256,
            'mechanical_seed': 5290001, 'mechanical_seed_is_panel_seed': False,
            'fresh_scientific_panel_steps': 0,
            'expected_replay_config_exact': True, 'wrong_horizon_rejected': True,
            'model_semantic_drift_rejected': True, 'control_exact_common_scout_replay': True,
        },
        'preregistration_execution': {
            'fresh_scientific_runs': 0, 'fresh_scientific_step_calls': 0,
            'future_result_root_writes': 0, 'formal_assessment_performed': False,
            'shared_runtime_change': False, 'fresh_execution_authorized_in_this_unit': False,
        },
        'claim_boundary': 'A future single-use fresh panel may qualify only a development-grade causal increase in the preregistered natural target-pair contact-persistence endpoint. Heterotypic contact, reproduction and ecology are secondary and cannot rescue a failed primary. No Selection or V7 claim follows automatically.',
        'selection_qualification': False, 'V7_authorized': False,
        'source_identity': [{'path': path, 'sha256': file_sha256(project / path)} for path in _source_paths()],
    }
    return {**unsigned, 'canonical_sha256': canonical_sha256(unsigned)}


def verify_target(target: Path, project: Path = PROJECT) -> dict[str, Any]:
    data = json.loads(target.read_text())
    digest = data.get('canonical_sha256')
    unsigned = {k: v for k, v in data.items() if k != 'canonical_sha256'}
    if data.get('schema') != TARGET_SCHEMA or data.get('study_id') != STUDY_ID or canonical_sha256(unsigned) != digest:
        raise ValueError('target schema/canonical mismatch')
    if data['source_panel']['seeds'] != list(SEEDS) or data['source_panel']['source_count'] != len(SEEDS):
        raise ValueError('target source panel drift')
    if data['primary_estimand']['endpoint'] != PRIMARY_ENDPOINT or data['primary_estimand']['all_predeclared_sources'] is not True:
        raise ValueError('primary estimand drift')
    if data['support_and_direction_contract']['required_positive_all_source_count'] != REQUIRED_POSITIVE_ALL_SOURCE_COUNT:
        raise ValueError('direction gate drift')
    if data['execution_contract']['maximum_total_world_steps'] != MAXIMUM_TOTAL_WORLD_STEPS:
        raise ValueError('world-step budget drift')
    if data['execution_contract']['result_root'] != str(RESULT_ROOT) or data['execution_contract']['log_root'] != str(LOG_ROOT):
        raise ValueError('result/log root drift')
    for row in data['source_identity']:
        if file_sha256(project / row['path']) != row['sha256']:
            raise ValueError(f"source identity drift: {row['path']}")
    return {'target_sha256': str(digest), 'target_file_sha256': file_sha256(target), 'source_identity_count': len(data['source_identity'])}


def _write_target(path: Path) -> dict[str, Any]:
    if path.exists():
        raise FileExistsError('target is immutable; existing target cannot be overwritten')
    data = build_target()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    return verify_target(path)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    w = sub.add_parser('write-target'); w.add_argument('--target', type=Path, default=STUDY / 'target.json')
    v = sub.add_parser('verify-target'); v.add_argument('--target', type=Path, default=STUDY / 'target.json')
    args = ap.parse_args()
    result = _write_target(args.target.resolve()) if args.cmd == 'write-target' else verify_target(args.target.resolve())
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
