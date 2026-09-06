"""Source-first review of natural runtime epistemic readback request observability."""
from __future__ import annotations

import hashlib
import inspect
import json
from dataclasses import fields
from pathlib import Path
from typing import Any

from se.runtime.subject_vm_epistemic_readback import SubjectVMEpistemicReadbackTransition
from se.subject_vm.epistemic_readback import SubjectVMEpistemicQueryProjectionBatch
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters as F1Parameters, _formal_cfg as f1_formal_cfg

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
ASSESSMENT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_structural_supply_v1/assessment.json')
CLASSIFICATION = "EXISTING_TRACE_INSUFFICIENT_STUDY_LOCAL_EXACT_REQUEST_OBSERVER_SEAM_AVAILABLE"
NEXT_COMPONENT = "PREFLIGHT_POST_86D_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_OBSERVER"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build_review() -> dict[str, Any]:
    assessment = json.loads(ASSESSMENT.read_text())
    projection_fields = {f.name for f in fields(SubjectVMEpistemicQueryProjectionBatch)}
    transition_fields = {f.name for f in fields(SubjectVMEpistemicReadbackTransition)}
    activation_source = (PROJECT / 'src/se/runtime/subject_vm_activation.py').read_text()
    transition_source = (PROJECT / 'src/se/runtime/subject_vm_epistemic_readback.py').read_text()
    runtime_project_source = inspect.getsource(SubjectVMRuntime.project_epistemic_query)
    base = unified_subject_vm_capability_config()
    f1 = f1_formal_cfg(seed=1, p=F1Parameters())
    request_visible_position = transition_source.index('requested_positions = np.flatnonzero(request_visible)')
    eligible_count_call_position = transition_source.index('epistemic_readback_eligible_copy_counts(', request_visible_position)

    facts = {
        'structural_supply_assessment_valid': assessment['validity'] is True,
        'structural_supply_breadth_ready': assessment['downstream_runtime_request_breadth_ready'] is True,
        'runtime_request_still_unqualified': assessment['runtime_request_qualification'] is False,
        'projection_batch_has_request_value': 'request_values' in projection_fields,
        'projection_batch_has_requested_bool': 'requested' in projection_fields,
        'projection_batch_has_query_values': 'query_values' in projection_fields,
        'projection_batch_has_path_counts': {'query_path_count','request_path_count'} <= projection_fields,
        'transition_has_projection_paid': 'projection_paid' in transition_fields,
        'transition_has_search_paid': 'search_paid' in transition_fields,
        'transition_has_eligible_copy_counts': 'eligible_copy_counts' in transition_fields,
        'transition_has_exposed': 'exposed' in transition_fields,
        'published_trace_lacks_request_projection': 'epistemic_readback_request_values_by_step' not in activation_source and 'epistemic_readback_requested_rows_by_step' not in activation_source,
        'published_trace_has_only_late_readback_summary': all(token in activation_source for token in ('epistemic_readback_exposed_rows_by_step','epistemic_readback_selected_content_ids_by_step','epistemic_readback_cost_units_by_step')),
        'runtime_project_records_accounting': 'record_projection(batch)' in runtime_project_source,
        'transition_calls_runtime_project_once': transition_source.count('runtime.project_epistemic_query(normalized_rows)') == 1,
        'transition_request_visible_separates_threshold_query_energy': 'request_visible = projection_paid & np.asarray(projection.requested, dtype=bool) & query_nonzero' in transition_source,
        'transition_older_content_is_after_request_visible': request_visible_position < eligible_count_call_position,
        'base_profile_readback_default_off': base.epistemic_readback.enabled is False,
        'f1_knowledge_default_off': f1.knowledge.enabled is False,
        'f1_channel_physics_nonzero_preserved': (f1.information.channel_loss, f1.information.receiver_noise, f1.information.source_noise, f1.information.max_signal_delay) == (0.15,0.1,0.03,3),
        '650_raw_has_no_positive_descendant_structures': all('positive' not in key and 'descriptor' not in key for key in json.loads((Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_structural_supply_v1/P1.json')).read_text()).keys()),
    }
    contracts = {
        'no_shared_runtime_instrumentation_required': True,
        'observer_wraps_existing_runtime_project_once': True,
        'observer_must_not_call_project_twice': True,
        'observer_must_preserve_accounting_exact': True,
        'observer_must_capture_request_values': True,
        'observer_must_capture_threshold_requested': True,
        'observer_must_capture_quantized_query_nonzero': True,
        'observer_must_capture_projection_paid': True,
        'observer_must_capture_request_visible': True,
        'observer_must_capture_eligible_copy_count_separately': True,
        'observer_must_capture_search_paid_separately': True,
        'observer_must_capture_exposure_separately': True,
        'primary_runtime_request_event': 'projection_paid_and_threshold_requested_and_quantized_query_nonzero',
        'threshold_crossing_is_attribution_not_final_request': True,
        'older_content_opportunity_not_required_for_request_qualification': True,
        'content_hit_not_required_for_request_qualification': True,
        'fresh_runtime_panel_must_not_reuse_650_positive_selection': True,
        'fresh_runtime_panel_must_execute_sources_without_future_request_or_hit_selection': True,
        'preserve_f1_channel_loss_noise_delay': True,
        'do_not_tune_request_threshold_0_5': True,
        'do_not_tune_similarity_threshold_0_8': True,
        'do_not_tune_mutation_rates_from_650_result': True,
        'simulation_runs_zero': True,
        'fresh_scientific_runs_zero': True,
        'shared_runtime_unchanged': True,
    }
    result = {
        'schema':'se-natural-epistemic-readback-runtime-request-qualification-review-v1',
        'source_fact_passed': sum(bool(v) for v in facts.values()),
        'source_fact_total': len(facts),
        'source_facts': facts,
        'review_contract_passed': sum((v is True) or isinstance(v,str) for v in contracts.values()),
        'review_contract_total': len(contracts),
        'contracts': contracts,
        'classification': CLASSIFICATION,
        'next_component': NEXT_COMPONENT,
        'simulation_runs': 0,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'runtime_request_qualification': False,
        'older_content_opportunity_qualification': False,
        'content_hit_qualification': False,
        'knowledge_utility_qualification': False,
        'selection_qualification': False,
        'V7_authorized': False,
    }
    result['canonical_sha256'] = canonical_sha256(result)
    return result


def main() -> None:
    r=build_review()
    (STUDY/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
