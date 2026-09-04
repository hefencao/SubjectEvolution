import json
from pathlib import Path

from review import build_review, canonical_sha256

HERE = Path(__file__).resolve().parent


def test_tracked_review_rebuilds_exactly():
    tracked = json.loads((HERE / 'review.json').read_text())
    assert build_review() == tracked
    unsigned = dict(tracked)
    digest = unsigned.pop('canonical_sha256')
    assert canonical_sha256(unsigned) == digest


def test_current_abi_decomposition_and_flat_prior_are_exact():
    d = build_review()
    a = d['current_abi']
    assert a['input_width'] == 462
    assert a['top_level_widths'] == {'base': 16, 'entity-reference': 30, 'objective-item': 404, 'relation-reference': 12}
    assert a['objective_item_subfamily_widths'] == {
        'candidate-action': 32,
        'candidate-argument': 288,
        'core-item': 16,
        'parent-address': 16,
        'relation-context': 4,
        'source-recall-match': 16,
        'target-address': 20,
        'world-feedback': 12,
    }
    assert a['objective_item_subfamily_widths']['candidate-argument'] / a['input_width'] > 0.62
    assert a['disabled_conditional_probability'] == 1 / 463


def test_width_coupling_cannot_be_repaired_by_field_rate_only():
    d = build_review()['flat_sampler_coupling']
    assert d['current_to_historical_choice_ratio'] > 7.8
    assert d['field_probability_needed_to_restore_historical_per_coordinate_exposure_if_owner_fixed'] > 1.0
    assert d['field_probability_restore_is_valid_probability'] is False
    assert d['trace_to_input_disable_probability_ratio'] > 18.0


def test_only_schema_factorized_class_advances_to_mechanical_preflight():
    d = build_review()
    c = d['candidate_assessment']
    assert c['legacy_flat_uniform']['verdict'] == 'BASELINE_ONLY'
    assert c['scale_or_rate_only']['verdict'] == 'REJECT_AS_DIRECT_REPAIR'
    assert c['task_or_feature_importance_weighting']['verdict'] == 'REJECT'
    assert c['nglk_host_linkage']['verdict'] == 'NOT_A_COORDINATE_REPAIR'
    assert c['duplication_or_retarget_only']['verdict'] == 'SECONDARY_NOT_SUFFICIENT'
    assert c['schema_factorized_address_proposal']['verdict'] == 'ADMIT_MECHANICAL_PREFLIGHT_ONLY'
    assert d['mechanism_verdict']['general_representation_evolvability_gap_supported'] is True
    assert d['mechanism_verdict']['exact_sampler_engineering_authorized'] is False
