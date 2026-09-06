from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from statistics import median
from typing import Any

from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm import activation as activation_module
from se.subject_vm import epistemic_readback as readback_module
from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2_assessment.assessor import ASSESSMENT_PATH

HERE = Path(__file__).resolve().parent
RAW_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_runtime_request_panel_v2')
STRUCTURAL_ASSESSMENT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_structural_supply_v1/assessment.json')
CLASSIFICATION = (
    'SOURCE_BREADTH_NOT_MUTATION_IDENTIFIABLE_WITHOUT_BIRTH_OPPORTUNITY_NORMALIZATION_'
    'AND_ZERO_REQUEST_NOT_THRESHOLD_IDENTIFIABLE_WITHOUT_PATH_STATE_ATTRIBUTION'
)
NEXT_COMPONENT = 'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ATTRIBUTION_OBSERVER'


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _tick120_births() -> list[int]:
    values: list[int] = []
    for source_dir in sorted(RAW_ROOT.glob('source_*')):
        raw = json.loads((source_dir / 'raw.json').read_text())
        if raw['source_available']:
            continue
        progress = source_dir / 'f1' / f"{raw['seed']}_intact-lifetime-plasticity" / 'evolution_progress.jsonl'
        records = [json.loads(line) for line in progress.read_text().splitlines() if line.strip()]
        record = next(item for item in records if int(item.get('tick', -1)) == 120)
        values.append(int(record['births_window']))
    return values


def build_review() -> dict[str, Any]:
    assessment = json.loads(ASSESSMENT_PATH.read_text())
    structural = json.loads(STRUCTURAL_ASSESSMENT.read_text())
    births120 = _tick120_births()
    storage_inherit = inspect.getsource(SubjectVMStorage.inherit_structure)
    activation_source = inspect.getsource(activation_module.execute_activation)
    projection_source = inspect.getsource(readback_module.project_epistemic_query)
    core_source = (HERE.parent / 'knowledge_epistemic_readback_runtime_request_runner_apparatus_v2' / 'core.py').read_text()

    facts = {
        'v0663_assessment_valid': assessment['validity_passed'] == assessment['validity_total'] == 12,
        'v0663_source_gate_fails_both_panels': all(not assessment['panel_results'][panel]['source_availability_gate_passed'] for panel in ('P1','P2')),
        'v0663_available_sources_total_8': assessment['aggregate_source_available_count'] == 8,
        'v0663_conditional_request_zero': assessment['conditional_zero_request_observed'] is True,
        'v0663_all_available_projection_paid': sum(assessment['panel_results'][p]['available_source_projection_paid_any'] for p in ('P1','P2')) == 8,
        'v0663_all_available_query_quantized_zero': sum(assessment['panel_results'][p]['available_source_query_nonzero_any'] for p in ('P1','P2')) == 0,
        'v0645_fixed_births_18432': structural['fixed_births_assessed'] == 18432,
        'v0645_fixed_births_per_seed_288': structural['fixed_births_assessed'] // structural['aggregate_independent_source_count'] == 288,
        'v0645_support_wide': structural['panel_results']['P1']['source_support_count'] == 25 and structural['panel_results']['P2']['source_support_count'] == 20,
        'fresh_source_absent_tick120_progress_count_56': len(births120) == 56,
        'fresh_source_absent_tick120_births_median_13': median(births120) == 13,
        'fresh_source_absent_tick120_births_range_5_21': min(births120) == 5 and max(births120) == 21,
        'raw_source_schema_omits_total_birth_opportunity': 'total_births' not in core_source and 'birth_count' not in core_source,
        'subject_vm_birth_inheritance_resets_dynamic_state': 'Dynamic state and eligibility reset' in storage_inherit and 'initialize_rows(children' in storage_inherit,
        'activation_due_depends_on_period_phase': 'tick) % periods' in activation_source and 'node_activation_phase' in activation_source,
        'readback_projection_multiplies_node_state_by_query_gate': 'storage.node_state[row, node, 0]' in projection_source and 'node_epistemic_query_gate' in projection_source,
        'readback_request_multiplies_node_state_by_request_gate': 'node_epistemic_request_gate' in projection_source and 'storage.node_state[row, request_nodes, 0]' in projection_source,
        'source_definition_does_not_require_runtime_state_or_due': 'def _joint' in core_source and 'node_state' not in core_source.split('def _joint',1)[1].split('def execute_seed',1)[0] and 'activation_period' not in core_source.split('def _joint',1)[1].split('def execute_seed',1)[0],
    }
    contracts = {
        'do_not_reduce_source_floor': True,
        'do_not_extend_191_search_horizon_from_this_result': True,
        'do_not_increase_ordinary_mutation_probability': True,
        'do_not_lower_request_threshold': True,
        'do_not_change_similarity_threshold': True,
        'separate_birth_opportunity_from_per_birth_structural_incidence': True,
        'separate_structural_source_from_runtime_path_expression': True,
        'next_observer_records_total_births_through_first_191_steps': True,
        'next_observer_records_readback_inherited_and_mutated_birth_accounting': True,
        'next_observer_records_query_request_joint_newborn_counts': True,
        'next_observer_records_focus_query_path_nodes': True,
        'next_observer_records_focus_request_path_nodes': True,
        'next_observer_records_path_node_state': True,
        'next_observer_records_path_gate_and_contribution': True,
        'next_observer_records_activation_period_phase_and_due': True,
        'next_observer_distinguishes_not_due_from_due_zero_state': True,
        'next_observer_distinguishes_nonzero_state_cancellation_or_quantization': True,
        'development_only_existing_seeds': True,
        'no_shared_runtime_instrumentation_required': True,
        'no_fresh_rerun': True,
        'do_not_propose_new_owner_before_observer': True,
        'hit_utility_selection_v7_remain_hold': True,
    }
    result = {
        'schema':'se-natural-epistemic-readback-runtime-request-zero-attribution-review-v1',
        'source_facts':facts,
        'source_fact_passed':sum(bool(value) for value in facts.values()),
        'source_fact_total':len(facts),
        'review_contracts':contracts,
        'review_contract_passed':sum(bool(value) for value in contracts.values()),
        'review_contract_total':len(contracts),
        'tick120_source_absent_births':births120,
        'tick120_source_absent_births_median':median(births120),
        'tick120_source_absent_births_mean':sum(births120)/len(births120),
        'neutral_fixed_births_per_seed':288,
        'classification':CLASSIFICATION,
        'next_component':NEXT_COMPONENT,
        'fresh_scientific_runs':0,
        'shared_runtime_change':False,
        'runtime_request_qualification':False,
        'knowledge_utility_qualification':False,
        'selection_qualification':False,
        'V7_authorized':False,
    }
    result['canonical_sha256']=canonical_sha256(result)
    return result


def main() -> None:
    result=build_review()
    (HERE/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({key:result[key] for key in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','tick120_source_absent_births_median','tick120_source_absent_births_mean','classification','next_component','canonical_sha256')},indent=2))

if __name__=='__main__':main()
