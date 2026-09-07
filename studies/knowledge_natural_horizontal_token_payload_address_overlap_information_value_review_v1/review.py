from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
V0773 = PROJECT / 'studies/knowledge_natural_horizontal_token_payload_address_overlap_observer_preflight_v1/preflight.json'
V0771 = PROJECT / 'studies/knowledge_natural_horizontal_token_content_effect_panel_v1/assessment.json'
V0762 = PROJECT / 'studies/knowledge_natural_horizontal_exposure_panel_v1/assessment.json'
OUT = HERE / 'review.json'
EXPECTED_V0773 = '4fd7d465b0b03c3171306601ae317269777799ac6dc12780fe2e3c5a67a62ef7'
EXPECTED_V0771 = '2496def9c12a319d84b6501e0b547efb6e6bc4d4fbd5972371dfb988597eabca'
EXPECTED_V0762 = '9a1f8b5094e12b2765318f4b8171bd127adf396372d5ecbf042e3d8b38e8bc41'
BREADTH_FLOOR = 8
SOURCE_COUNT = 32
PHASE_STEPS = 192
NEXT = 'PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_OVERLAP_PANEL_PIPELINE'
CLASSIFICATION = (
    'FRESH32_EXACT192_JOINT_SENDER_QUANTIZATION_RECEIVER_ADDRESS_OVERLAP_'
    'INFORMATION_VALUE_POSITIVE_PIPELINE_PREFLIGHT_NEXT'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def wilson95(success: int, total: int) -> list[float]:
    z = 1.959963984540054
    p = success / total
    den = 1.0 + z * z / total
    center = (p + z * z / (2 * total)) / den
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def probability_at_least(n: int, p: float, k: int) -> float:
    return float(sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def build_review() -> dict[str, Any]:
    v773 = json.loads(V0773.read_text())
    v771 = json.loads(V0771.read_text())
    v762 = json.loads(V0762.read_text())
    dev = v773['natural_summary']

    token_prior_760 = v762['family_support']['L7_token_coexposure'] / 32.0
    token_prior_769 = v771['source_gate']['support'] / 32.0
    lower_prior = min(token_prior_760, token_prior_769)
    lower_wilson = min(wilson95(23, 32)[0], wilson95(24, 32)[0])

    source_facts = {
        'v0773_exact': v773['canonical_sha256'] == EXPECTED_V0773,
        'v0773_contracts30_of30': v773['mechanical_contract_passed'] == v773['mechanical_contract_total'] == 30,
        'v0773_exact192_neutral': v773['development_record_sha256'] == v773['expected_v0759_record_sha256'],
        'v0773_sender_nonzero_exists_naturally': dev['sender_float_nonzero_packet_count'] == 18 and dev['frozen_packet_count'] == 36,
        'v0773_quantization_is_real_loss_owner': (
            dev['quantization_lost_nonzero_coordinate_count'] == 10
            and dev['sender_nonzero_but_frozen_fully_zero_packet_count'] == 5
        ),
        'v0773_post_quantized_nonzero_survives_to_ingress': (
            dev['delivered_quantized_nonzero_packet_count'] == 4
            and dev['ingress_quantized_nonzero_packet_count'] == 4
        ),
        'v0773_development_has_no_token_address_ingress': dev['graph_records_with_token_address'] == 0,
        'v0771_exact': v771['canonical_sha256'] == EXPECTED_V0771,
        'v0771_fresh76900_token_source24_of32': v771['source_gate']['support'] == 24 and v771['source_gate']['denominator'] == 32,
        'v0771_fresh76900_content_active_zero45': v771['diagnostics']['content_active_event_count'] == 0 and v771['diagnostics']['token_source_event_count'] == 45,
        'v0771_frozen_raw_lacks_joint_masks': v771['interpretation_boundary']['nonzero_token_content_transfer_sensitivity_identified'] is False,
        'v0762_exact': v762['canonical_sha256'] == EXPECTED_V0762,
        'v0762_fresh760_token_coexposure23_of32': v762['family_support']['L7_token_coexposure'] == 23,
        'v0762_fresh760_token_coexposure_events37': v762['extra_event_totals']['L7_token_coexposed'] == 37,
        'two_independent_fresh_families_show_broad_token_address_source': min(23, 24) >= BREADTH_FLOOR,
    }

    options = {
        'A_reuse_fresh76900_only': 'REJECT_FULL24_SENDER_QUANTIZED_PAYLOAD_MASKS_IRRECOVERABLE',
        'B_multiply_historical_content_rate_by_fresh_address_rate': 'REJECT_DIFFERENT_COHORTS_AND_NO_INDEPENDENCE_AUTHORITY',
        'C_reuse_fresh760_only': 'REJECT_TOKEN_COEXPOSURE_PRESENT_BUT_PAYLOAD_SUPPORT_NOT_PERSISTED',
        'D_quantization_parameter_intervention_now': 'REJECT_JOINT_CAUSAL_IMPORTANCE_NOT_IDENTIFIED_AND_ADDRESS_OVERLAP_UNKNOWN',
        'E_address_rate_or_preplant_intervention_now': 'REJECT_TOKEN_ADDRESS_SOURCE_ALREADY_BROAD_AND_COORDINATE_OVERLAP_UNKNOWN',
        'F_fresh16_joint_overlap': 'REJECT_LOWER_PRECISION_AND_BREAKS_EXISTING_ALL32_BREADTH_COMPARABILITY_FOR_SMALL_SAVING',
        'G_fresh24_joint_overlap': 'NOT_SELECTED_BREAKS_EXISTING_ALL32_BREADTH_COMPARABILITY',
        'H_fresh32_joint_overlap': 'SELECT_LOWEST_DEBT_WITH_DIRECT_COMPATIBILITY_TO_EXISTING_8_OF32_AND_ZERO_SPARSE_BROAD_SCALE',
        'I_new_effect_panel_again': 'REJECT_EFFECT_ZERO_ALREADY_FORMAL_AND_UPSTREAM_JOINT_DOSE_IS_MISSING_AUTHORITY',
    }

    sample_size = {
        'planning_only_not_preregistration': True,
        'sources': SOURCE_COUNT,
        'world_steps_per_source': PHASE_STEPS,
        'maximum_world_steps': SOURCE_COUNT * PHASE_STEPS,
        'max_workers_planned': 16,
        'independent_unit': 'FULL_EXACT_F1_SEED_TRAJECTORY',
        'breadth_floor': BREADTH_FLOOR,
        'fresh760_token_source_rate': token_prior_760,
        'fresh76900_token_source_rate': token_prior_769,
        'planning_anchor_lower_observed_rate': lower_prior,
        'planning_anchor_lower_wilson95': lower_wilson,
        'probability_at_least8_token_sources_n16_at_lower_observed': probability_at_least(16, lower_prior, 8),
        'probability_at_least8_token_sources_n24_at_lower_observed': probability_at_least(24, lower_prior, 8),
        'probability_at_least8_token_sources_n32_at_lower_observed': probability_at_least(32, lower_prior, 8),
        'probability_at_least8_token_sources_n32_at_lower_wilson': probability_at_least(32, lower_wilson, 8),
        'zero_of16_wilson95_upper': wilson95(0, 16)[1],
        'zero_of24_wilson95_upper': wilson95(0, 24)[1],
        'zero_of32_wilson95_upper': wilson95(0, 32)[1],
        'reason': (
            'Fresh760 and fresh76900 independently put token-address source support at23/32 and24/32. '
            'A32-source exact192 panel preserves the existing all32 breadth scale and gives >99.98% planning probability '
            'of at least8 token sources even at the lower Wilson bound of the two prior panels; a zero joint-overlap result '
            'would retain the familiar10.72% Wilson upper bound. The saved cost of n16/n24 is not worth changing the '
            'interpretation scale when the missing authority is one decisive joint mask measurement.'
        ),
    }

    frozen_estimands = {
        'source_denominator': 'all32 exact192 world-seed trajectories; event multiplicity is correlated support only',
        'source_gate': 'seed has at least one receiver ingress event with expressed nonzero-gated token-address coordinate; >=8/32 required before overlap breadth interpretation',
        'primary_seed_level_sequence': [
            'token_address_ingress_any',
            'same_packet_sender_float_nonzero_any',
            'same_packet_sender_float_address_overlap_any',
            'same_packet_quantized_payload_nonzero_any',
            'same_packet_quantized_payload_address_overlap_any',
        ],
        'primary_overlap_classification': {
            'ZERO': 'quantized_payload_address_overlap seed support = 0/32 after source gate passes',
            'SPARSE': 'support = 1..7/32 after source gate passes',
            'BROAD': 'support >=8/32 after source gate passes',
            'INVALID': 'source gate <8/32 or frozen identity/config/observer/accounting contract fails',
        },
        'causal_localization_counts': [
            'sender_float_full24_zero_at_token_address_ingress',
            'sender_float_nonzero_but_sender_float_address_overlap_zero',
            'sender_float_address_overlap_positive_but_quantized_address_overlap_zero',
            'quantized_address_overlap_positive',
        ],
        'quantization_support': [
            'sender_float_nonzero_coordinate_count',
            'quantized_nonzero_coordinate_count',
            'quantization_lost_nonzero_coordinate_count',
            'sender_nonzero_packet_fully_zero_after_quantization_count',
        ],
        'post_quantization_integrity': [
            'frozen_to_delivery_mask_exact',
            'delivery_to_ingress_mask_exact',
            'ingress_to_graph_mask_exact',
        ],
        'no_effect_replay_primary': True,
        'no_semantic_content_interpretation': True,
    }

    pipeline_requirements = {
        'reuse_v0773_overlap_observer_core': True,
        'actual_process_isolated_worker_before_target_freeze': True,
        'raw_schema_persists_seed_level_and_bounded_event_joint_masks': True,
        'raw_runner_performs_no_overlap_breadth_classification': True,
        'source_absence_and_zero_overlap_typed_separately': True,
        'right_censor_not_applicable_to_same_tick_overlap_but_fixed192_source_absence_typed': True,
        'single_use_external_result_root': True,
        'candidate_fresh_identity_not_selected_before_pipeline_preflight': True,
        'no_seed_replacement_or_horizon_extension': True,
        'no_quantization_trace_address_mutation_packet_parameter_change': True,
    }

    contracts = {
        'zero_simulation_review': True,
        'fresh760_never_rerun': True,
        'fresh76900_never_rerun': True,
        'no_cross_cohort_rate_multiplication': True,
        'joint_mask_authority_is_irrecoverable_from_existing_fresh_raw': True,
        'new_joint_measurement_information_positive': True,
        'fixed32_selected_for_comparable_breadth_scale': True,
        'exact192_unchanged': True,
        'source_gate_precedes_overlap_classification': True,
        'zero_overlap_valid_after_source_gate': True,
        'event_multiplicity_not_independent_n': True,
        'pipeline_preflight_before_fresh_identity': True,
        'no_intervention_admitted': True,
        'shared_runtime_change_zero': True,
        'utility_fitness_selection_v7_hold': True,
    }

    out: dict[str, Any] = {
        'schema': 'se-knowledge-natural-horizontal-token-payload-address-overlap-information-value-review-v1',
        'source_facts': source_facts,
        'source_fact_passed': sum(map(bool, source_facts.values())),
        'source_fact_total': len(source_facts),
        'architecture_options': options,
        'sample_size_review': sample_size,
        'frozen_estimands': frozen_estimands,
        'pipeline_requirements': pipeline_requirements,
        'review_contracts': contracts,
        'review_contract_passed': sum(map(bool, contracts.values())),
        'review_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'candidate_fresh_identity_selected': False,
        'shared_runtime_change': False,
        'new_mechanism_admitted': False,
        'fresh_joint_overlap_prevalence_qualified': False,
        'quantization_intervention_authorized': False,
        'address_intervention_authorized': False,
        'utility_qualified': False,
        'fitness_effect_qualified': False,
        'selection_qualification': False,
        'V7_authorized': False,
    }
    out['canonical_sha256'] = canon(out)
    return out


def main() -> None:
    out = build_review()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps({
        'source_facts': f"{out['source_fact_passed']}/{out['source_fact_total']}",
        'contracts': f"{out['review_contract_passed']}/{out['review_contract_total']}",
        'architecture_options': out['architecture_options'],
        'sample_size_review': out['sample_size_review'],
        'classification': out['classification'],
        'next_component': out['next_component'],
        'canonical_sha256': out['canonical_sha256'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
