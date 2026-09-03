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
STUDY_ID = 'HEREDITY_NATAL_DISPERSAL_COMMON_PREHISTORY_CAUSAL_PANEL_V2'
TARGET_SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-causal-target-v2'
SEED_RESULT_SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-causal-seed-result-v2'
EXECUTION_SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-causal-execution-v2'
ASSESSMENT_SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-causal-assessment-v2'
ARTIFACT_MANIFEST_SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-causal-artifact-manifest-v2'
SEEDS = tuple(range(418101, 418133))
EXPOSURE_WINDOW_STEPS = 1024
POST_LANDMARK_FOLLOWUP_STEPS = 1024
OBSERVER_CHECKPOINTS = (256, 512, 1024)
MINIMUM_EFFECTIVE_BIRTH_EXPOSURE_SOURCES = 8
REQUIRED_POSITIVE_ALL_SOURCE_COUNT = 24
POSITIVE_SOURCE_FRACTION_REQUIRED = 0.75
MAXIMUM_TOTAL_WORLD_STEPS = 98_368
TRANSACTION_SCHEMA = 'local-reciprocal-joint-birth-v1'
ENABLED_NATAL_SCHEMA = 'inherited-energy-costed-isotropic-natal-dispersal-v1'
NATAL_MAX_DISTANCE = 4.0
NATAL_ENERGY_PER_DISTANCE = 0.01 / 0.35
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v2')
FRESH_AUDIT_FILE_SHA256 = 'dd9e2a11fa5ac4666edd4e9175fe42f0200ff40cdb97b2e7a6343e8e88e46942'
DESIGN_CONTRACT_FILE_SHA256 = '5c3f33b22bf1656f0ec852f55282b330fee8bcd2e4c302cbb977bcb5634e63c3'
PREEXEC_CANONICAL_SHA256 = 'd332c17dc003a9653c95af6a49f9df6ac844fa73f0a889292f7b91cbafd3348c'
PREEXEC_FILE_SHA256 = '40e843bd773b761943d9e411f31433ad3b7a6dac29db3c2aa8b787e0917732d7'
V0512_REVIEW_CANONICAL_SHA256 = '395e8bd1b99bcd3526f4b878b05afb2d66eed71c73d9f856cb2baed2d29e952f'
V0512_REVIEW_FILE_SHA256 = 'b52657686fb82f07bfb54f46e8b97b538a1cdf7a46fd07f8ce411e53bee37a43'
V0513_PREFLIGHT_CANONICAL_SHA256 = '443727055c964db7b82119531f3374706e2a56e06a02a7fbad499c1f5f6c89b7'
V0513_PREFLIGHT_FILE_SHA256 = 'abe18296e9ab86089adb6104ac03398cf01706af59e2b4318be13505423b1b1a'
V0513_CUT_FILE_SHA256 = '0a6d61e24019a8948cc003c85ecc8c548269668e529abb4f60ca6b5ab7e689df'
V0516_REPAIR_REVIEW_CANONICAL_SHA256 = '065312dace35f3efff26e320da5155262e3506b4c9992aac5a9d0d41c7e080c1'
V0516_REPAIR_REVIEW_FILE_SHA256 = 'caf046d23dc9ca68dd74d431ae789cb1d9b2d97473105624cad05286b10257ea'
V0517_REPAIR_PREFLIGHT_CANONICAL_SHA256 = '683e7388f492c25acfbe2caae4cf43d8271ea20d097a8d96b7c6243dee341560'
V0517_REPAIR_PREFLIGHT_FILE_SHA256 = '5f207514e7fa7b82aa3cbc9fadce2737492575253c0cc65a6420fd33b679ab92'
V0515_HALT_CANONICAL_SHA256 = 'adcd5d45608f3c218d0113242d117e39ee373ccdb8cea78c79394b6e40f10a24'
V0515_HALT_FILE_SHA256 = '86edba644f411ecdaa8e171593af3924d032ab59c581549030ce7a4cedc083ec'
PRIMARY_ENDPOINT = 'alive_different_structural_class_neighbor_fraction_within_one_cell_at_landmark_plus_1024'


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
    median = float(statistics.median(vals))
    if effective_exposure_source_count < MINIMUM_EFFECTIVE_BIRTH_EXPOSURE_SOURCES:
        status = 'INSUFFICIENT_EFFECTIVE_BIRTH_EXPOSURE_SUPPORT_NO_SPATIAL_MIXING_SIGN_CLAIM'
        evaluated = False
        qualified = False
    else:
        evaluated = True
        qualified = positive >= REQUIRED_POSITIVE_ALL_SOURCE_COUNT and median > 0.0
        status = (
            'DEVELOPMENT_GRADE_POSITIVE_NATAL_DISPERSAL_LOCAL_STRUCTURAL_MIXING_EFFECT'
            if qualified else
            'COMMON_EXPOSURE_SUPPORTED_POSITIVE_NATAL_DISPERSAL_LOCAL_STRUCTURAL_MIXING_EFFECT_NOT_QUALIFIED'
        )
    return {
        'status': status,
        'all_source_count': len(vals),
        'effective_birth_exposure_source_count': int(effective_exposure_source_count),
        'minimum_effective_birth_exposure_sources': MINIMUM_EFFECTIVE_BIRTH_EXPOSURE_SOURCES,
        'direction_evaluated': evaluated,
        'positive_all_source_D_mix_count': int(positive),
        'required_positive_all_source_D_mix_count': REQUIRED_POSITIVE_ALL_SOURCE_COUNT,
        'all_source_D_mix_median': median,
        'positive_median_required': True,
        'effect_size_floor': None,
        'development_grade_positive_local_structural_mixing_effect': qualified,
        'selection_qualification': False,
        'V7_authorized': False,
    }


def _source_paths() -> tuple[str, ...]:
    f = 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2'
    return (
        'docs/迭代/v0.512_inherited_natal_dispersal_scientific_activation_estimand_source-first审查.md',
        'docs/迭代/v0.513_inherited_natal_dispersal_expression_cut_common_prehistory机械预检.md',
        'docs/迭代/v0.515_inherited_natal_dispersal_common_prehistory_raw_execution_halted.md',
        'docs/迭代/v0.516_inherited_natal_dispersal_common_prehistory_runner_horizon_repair_source-first审查.md',
        'docs/迭代/v0.517_inherited_natal_dispersal_common_prehistory_runner_horizon_repair机械预检.md',
        'docs/迭代/v0.518_inherited_natal_dispersal_common_prehistory_causal_panel_v2预注册.md',
        'studies/heredity_natal_dispersal_scientific_activation_estimand_review_v1/review.json',
        'studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/report.json',
        'studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/cut.py',
        'studies/heredity_natal_dispersal_common_prehistory_execution_halt_v1/report.json',
        'studies/heredity_natal_dispersal_common_prehistory_runner_horizon_repair_review_v1/review.json',
        'studies/heredity_natal_dispersal_common_prehistory_runner_horizon_repair_preflight_v1/report.json',
        f'{f}/README.md', f'{f}/LOCAL_RUN_COMMANDS.md', f'{f}/study.json',
        f'{f}/fresh_seed_audit.json', f'{f}/design_contract.json',
        f'{f}/preexec_integration.py', f'{f}/preexec_integration.json',
        f'{f}/observer.py', f'{f}/contract.py', f'{f}/run_panel.py',
        f'{f}/independent_assessment.py', f'{f}/test_contract.py',
        'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2/runner_core.py',
        'studies/heredity_joint_reproduction_ancestry_endpoint_scope_runner_v3/endpoint_observer.py',
        'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
        'configs/mvp_small.json',
        'src/se/cfg.py', 'src/se/config_identity.py', 'src/se/checkpointing.py',
        'src/se/evolution/lifecycle.py', 'src/se/evolution/progress.py', 'src/se/execution.py',
        'src/se/intents.py', 'src/se/policy.py', 'src/se/random_api.py',
        'src/se/runtime/birth_ancestry.py', 'src/se/runtime/birth_heredity.py',
        'src/se/runtime/birth_runtime.py', 'src/se/runtime/checkpointing.py',
        'src/se/runtime/natal_dispersal.py', 'src/se/runtime/reproduction.py',
        'src/se/runtime/reproduction_pairing.py', 'src/se/runtime/reproduction_transaction.py',
        'src/se/runtime/sim.py', 'src/se/runtime/state.py', 'src/se/subject_vm/storage.py',
    )


def _load_audit() -> dict[str, Any]:
    path = STUDY / 'fresh_seed_audit.json'
    if file_sha256(path) != FRESH_AUDIT_FILE_SHA256:
        raise ValueError('fresh audit file drift')
    data = json.loads(path.read_text())
    if data.get('status') != 'PASS' or data.get('selected_family') != '418xxx':
        raise ValueError('fresh audit status/family drift')
    if data.get('candidate_seeds') != list(SEEDS) or data.get('collisions') != []:
        raise ValueError('fresh panel identity drift')
    if data.get('git_independent_selected_family_hits') != 0 or data.get('external_bounded_selected_family_hits') != 0:
        raise ValueError('fresh audit collision drift')
    if data.get('candidate_outcome_data_read_for_selection') is not False:
        raise ValueError('fresh audit outcome boundary drift')
    return data


def _verify_parent_contracts() -> None:
    review = PROJECT / 'studies/heredity_natal_dispersal_scientific_activation_estimand_review_v1/review.json'
    preflight = PROJECT / 'studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/report.json'
    cut = PROJECT / 'studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/cut.py'
    preexec = STUDY / 'preexec_integration.json'
    design = STUDY / 'design_contract.json'
    if file_sha256(review) != V0512_REVIEW_FILE_SHA256 or json.loads(review.read_text()).get('review_canonical_sha256') != V0512_REVIEW_CANONICAL_SHA256:
        raise ValueError('v0.512 review drift')
    if file_sha256(preflight) != V0513_PREFLIGHT_FILE_SHA256 or json.loads(preflight.read_text()).get('canonical_sha256') != V0513_PREFLIGHT_CANONICAL_SHA256:
        raise ValueError('v0.513 preflight drift')
    if file_sha256(cut) != V0513_CUT_FILE_SHA256:
        raise ValueError('v0.513 cut source drift')
    repair_review = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_runner_horizon_repair_review_v1/review.json'
    repair_preflight = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_runner_horizon_repair_preflight_v1/report.json'
    halt = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_execution_halt_v1/report.json'
    if file_sha256(repair_review) != V0516_REPAIR_REVIEW_FILE_SHA256 or json.loads(repair_review.read_text()).get('review_canonical_sha256') != V0516_REPAIR_REVIEW_CANONICAL_SHA256:
        raise ValueError('v0.516 repair review drift')
    if file_sha256(repair_preflight) != V0517_REPAIR_PREFLIGHT_FILE_SHA256 or json.loads(repair_preflight.read_text()).get('report_canonical_sha256') != V0517_REPAIR_PREFLIGHT_CANONICAL_SHA256:
        raise ValueError('v0.517 repair preflight drift')
    if file_sha256(halt) != V0515_HALT_FILE_SHA256 or json.loads(halt.read_text()).get('audit_canonical_sha256') != V0515_HALT_CANONICAL_SHA256:
        raise ValueError('v0.515 halt evidence drift')
    if file_sha256(preexec) != PREEXEC_FILE_SHA256 or json.loads(preexec.read_text()).get('canonical_sha256') != PREEXEC_CANONICAL_SHA256:
        raise ValueError('full-runner preexec drift')
    if file_sha256(design) != DESIGN_CONTRACT_FILE_SHA256:
        raise ValueError('design contract drift')


def build_target(project: Path = PROJECT) -> dict[str, Any]:
    audit = _load_audit()
    _verify_parent_contracts()
    if RESULT_ROOT.exists():
        raise FileExistsError('formal result root exists before prereg freeze')
    unsigned = {
        'schema': TARGET_SCHEMA,
        'study_id': STUDY_ID,
        'evidence_class': 'PREREGISTRATION',
        'parent_experiment_id': 'PREFLIGHT_NATAL_DISPERSAL_COMMON_PREHISTORY_RUNNER_HORIZON_REPAIR',
        'runtime_version': '0.278.0',
        'source_panel': {
            'seeds': list(SEEDS), 'source_count': len(SEEDS), 'fresh_seed_audit': audit,
            'outcome_independent': True,
        },
        'baseline_context': {
            'config': 'configs/mvp_small.json',
            'world_override': {'initial_entities': 24, 'max_entities': 64},
            'grid': [64, 64], 'periodic': True,
            'subject_vm_source': 'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
            'thought_event_capacity_per_subject': 64, 'thought_event_retention_ticks': 48,
            'standing_graph_bootstrap_same_all_arms': True,
            'reproduction_transaction_schema': TRANSACTION_SCHEMA,
            'natal_dispersal_schema': ENABLED_NATAL_SCHEMA,
            'natal_dispersal_max_distance_world_units': NATAL_MAX_DISTANCE,
            'natal_dispersal_energy_per_distance': NATAL_ENERGY_PER_DISTANCE,
            'adult_locomotion_maturity_pairing_radius_density_mutation_joint_economics_retuned': False,
        },
        'common_prehistory_contract': {
            'exposure_window_steps': EXPOSURE_WINDOW_STEPS,
            'same_enabled_config_all_arms': True,
            'expression_cut_active': True,
            'prospective_exposure_definition': 'first tick with >=1 accepted physical birth under common prehistory',
            'rolling_tick_start_checkpoint': True,
            'anchor_reads_tail_structure_lineage_ancestry_fitness_future_outcome': False,
            'no_exposure_by_fixed_window_all_treatment_deltas': 0.0,
            'replacement_after_no_exposure': False,
            'adaptive_extension': False,
            'run_until_k_exposures': False,
        },
        'branch_contract': {
            'arms': {'T': 'release production natal settlement', 'C': 'continue expression cut'},
            'same_tick_start_checkpoint': True,
            'same_enabled_runtime_config': True,
            'landmark_step_reexecuted_both_arms': True,
            'post_landmark_followup_steps_excluding_landmark': POST_LANDMARK_FOLLOWUP_STEPS,
            'observer_checkpoints_after_landmark': list(OBSERVER_CHECKPOINTS),
            'cut_owner': 'studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/cut.py::natal_dispersal_expression_cut',
            'treatment_owner': 'se.runtime.natal_dispersal.settle_natal_dispersal',
            'tail_genotype_mutation_recombination_same_both_arms': True,
            'birth_allocation_parentage_joint_transaction_same_at_landmark': True,
            'worker_count_scientific_identity': False,
            'replay_config_validity': 'T.cfg == C.cfg == checkpoint source config after exactly declared run.ticks <- final_tick override',
            'wrong_horizon_and_model_semantic_drift_fail_closed': True,
        },
        'primary_estimand': {
            'name': 'D_mix',
            'endpoint': PRIMARY_ENDPOINT,
            'formula': 'T - C',
            'endpoint_time': 'landmark + 1024 additional steps',
            'all_predeclared_sources': True,
            'no_exposure_source_delta': 0.0,
            'structural_class_observer_only': True,
            'meaning': 'causal increase in local access to a different SubjectVM structural class',
        },
        'support_and_direction_contract': {
            'minimum_effective_birth_exposure_sources': MINIMUM_EFFECTIVE_BIRTH_EXPOSURE_SOURCES,
            'support_gate_pre_treatment_only': True,
            'post_treatment_realized_dispersal_not_censor_or_gate': True,
            'direction_values': 'all 32 predeclared D_mix values',
            'positive_source_fraction_required': POSITIVE_SOURCE_FRACTION_REQUIRED,
            'required_positive_all_source_count': REQUIRED_POSITIVE_ALL_SOURCE_COUNT,
            'positive_median_all_source_D_mix_required': True,
            'effect_size_floor': None,
            'selection_qualification': False,
            'V7_authorized': False,
        },
        'secondary_estimands': json.loads((STUDY / 'design_contract.json').read_text()) | {},
        'ancestry_observer_contract': {
            'materializer': 'se.runtime.birth_ancestry via endpoint observer',
            'landmark_parent_cohort': 'all distinct acting parents of first accepted physical-birth tick',
            'defined_pre_treatment': True,
            'single_parent_rule': 'child_credit = parent_credit',
            'two_parent_rule': 'child_credit = 0.5*A + 0.5*B',
            'exclude_original_parent_entity_ids_from_living_descendant_mass': True,
            'legacy_lineage_id_used': False,
        },
        'validity_and_stop_contract': {
            'no_seed_replacement': True, 'no_window_extension': True, 'no_run_until_k': True,
            'no_hidden_structural_genotype_lineage_fitness_selector': True,
            'runtime_exception_or_partial_source': 'HALT_PANEL_NO_AUTOMATIC_RERUN',
            'malformed_identity_or_observer_binding': 'FAIL_CLOSED',
            'expected_replay_config_exact_required': True,
            'allowed_replay_override_set': ['run.ticks <- final_tick'],
            'wrong_horizon_or_model_semantic_drift': 'FAIL_CLOSED',
            'scientific_assessment_independent_raw_only': True,
        },
        'execution_contract': {
            'result_root': str(RESULT_ROOT), 'result_root_absent_at_freeze': True,
            'single_use_result_root': True, 'source_process_isolation': True,
            'max_workers_allowed': [0, 16], 'worker_count_scientific_identity': False,
            'first_child_failure_terminates_active_children': True,
            'partial_prefix': '_partial_seed_', 'final_source_prefix': 'seed_',
            'runner_scientific_assessment': False, 'independent_raw_only_assessment': True,
            'assessment_single_use': True,
            'exposure_window_steps': EXPOSURE_WINDOW_STEPS,
            'post_landmark_followup_steps_excluding_landmark': POST_LANDMARK_FOLLOWUP_STEPS,
            'branch_steps_per_exposed_source': 2 * (1 + POST_LANDMARK_FOLLOWUP_STEPS),
            'maximum_total_world_steps': MAXIMUM_TOTAL_WORLD_STEPS,
            'automatic_rerun_resume_overwrite_after_failure': False,
        },
        'preexecution_validation': {
            'full_runner_preexec_canonical_sha256': PREEXEC_CANONICAL_SHA256,
            'full_runner_preexec_file_sha256': PREEXEC_FILE_SHA256,
            'mechanical_seed': 17,
            'mechanical_seed_is_panel_seed': False,
            'mechanical_simulation_instances': 4,
            'mechanical_world_step_calls': 14,
            'fresh_scientific_panel_steps': 0,
            'expected_replay_config_exact': True,
            'wrong_horizon_rejected': True,
            'model_semantic_drift_rejected': True,
        },
        'preregistration_execution': {
            'fresh_scientific_runs': 0, 'fresh_scientific_step_calls': 0,
            'future_result_root_writes': 0, 'formal_assessment_performed': False,
            'shared_runtime_change': False, 'fresh_execution_authorized_in_this_unit': False,
        },
        'claim_boundary': 'A future single-use fresh panel may qualify only a development-grade causal increase in the preregistered local structural-mixing endpoint. Expression support, ecology, joint-reproduction and ancestry are separately reported secondary layers. No Selection or V7 claim follows automatically.',
        'selection_qualification': False,
        'V7_authorized': False,
        'source_identity': [{'path': path, 'sha256': file_sha256(project / path)} for path in _source_paths()],
    }
    # Keep the nested design contract for audit, but do not let its own source panel or budget override target-owned fields.
    return {**unsigned, 'canonical_sha256': canonical_sha256(unsigned)}


def verify_target(target: Path, project: Path = PROJECT) -> dict[str, Any]:
    data = json.loads(target.read_text())
    digest = data.get('canonical_sha256')
    unsigned = {k: v for k, v in data.items() if k != 'canonical_sha256'}
    if data.get('schema') != TARGET_SCHEMA or data.get('study_id') != STUDY_ID or canonical_sha256(unsigned) != digest:
        raise ValueError('target schema/canonical mismatch')
    if data['source_panel']['seeds'] != list(SEEDS) or data['source_panel']['source_count'] != len(SEEDS):
        raise ValueError('target source panel drift')
    if data['primary_estimand']['name'] != 'D_mix' or data['primary_estimand']['all_predeclared_sources'] is not True:
        raise ValueError('primary estimand drift')
    if data['support_and_direction_contract']['required_positive_all_source_count'] != REQUIRED_POSITIVE_ALL_SOURCE_COUNT:
        raise ValueError('direction gate drift')
    if data['execution_contract']['maximum_total_world_steps'] != MAXIMUM_TOTAL_WORLD_STEPS:
        raise ValueError('world-step budget drift')
    if data['execution_contract']['result_root'] != str(RESULT_ROOT) or data['execution_contract']['result_root_absent_at_freeze'] is not True:
        raise ValueError('result root freeze drift')
    for row in data['source_identity']:
        if file_sha256(project / row['path']) != row['sha256']:
            raise ValueError(f"source identity drift: {row['path']}")
    return {
        'target_sha256': str(digest), 'target_file_sha256': file_sha256(target),
        'source_count': len(SEEDS), 'source_identity_count': len(data['source_identity']),
    }


def write_target(path: Path) -> dict[str, Any]:
    if path.exists():
        raise FileExistsError('target already exists; immutable freeze forbids overwrite')
    if RESULT_ROOT.exists():
        raise FileExistsError('formal result root exists before target freeze')
    data = build_target()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    return verify_target(path)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    w = sub.add_parser('write-target'); w.add_argument('--target', type=Path, default=STUDY / 'target.json')
    v = sub.add_parser('verify-target'); v.add_argument('--target', type=Path, default=STUDY / 'target.json')
    args = ap.parse_args()
    print(json.dumps(write_target(args.target) if args.cmd == 'write-target' else verify_target(args.target), ensure_ascii=False))


if __name__ == '__main__':
    main()
