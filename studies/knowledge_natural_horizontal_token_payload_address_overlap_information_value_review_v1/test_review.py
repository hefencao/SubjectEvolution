import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_information_value_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_overlap_information_value_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / 'review.json').read_text())
    assert value['source_fact_passed'] == value['source_fact_total'] == 15
    assert value['review_contract_passed'] == value['review_contract_total'] == 15
    assert value['architecture_options']['H_fresh32_joint_overlap'].startswith('SELECT')
    assert value['sample_size_review']['sources'] == 32
    assert value['sample_size_review']['maximum_world_steps'] == 6144
    assert value['sample_size_review']['probability_at_least8_token_sources_n32_at_lower_wilson'] > 0.999
    assert value['frozen_estimands']['primary_overlap_classification']['ZERO'].startswith('quantized_payload_address_overlap')
    assert value['pipeline_requirements']['candidate_fresh_identity_not_selected_before_pipeline_preflight'] is True
    assert value['candidate_fresh_identity_selected'] is False
    assert value['simulation_runs'] == 0
    assert value['new_mechanism_admitted'] is False
