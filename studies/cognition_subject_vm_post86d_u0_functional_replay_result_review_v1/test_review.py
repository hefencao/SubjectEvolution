import json
from pathlib import Path

from studies.cognition_subject_vm_post86d_u0_functional_replay_result_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_functional_replay_result_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / 'review.json').read_text())
    assert value['source_fact_passed'] == value['source_fact_total'] == 14
    assert value['review_contract_passed'] == value['review_contract_total'] == 26
    assert len(value['ordinary_cross_pairs']) == 5
    assert value['ordinary_delay_counts'] == {'0': 1, '1': 4}
    assert value['context_authority']['seed'] == 7970001
    assert value['context_authority']['ticks'] == 256
    assert value['context_authority']['stored_values'] == 'COUNTS_ONLY_REQUIRES_NEW_RECORDER'
    assert value['route_review']['all5_ordinary_cross_pair_context_sequence_replay'].startswith('SELECT_')
    assert value['next_component'] == 'PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_U0_ORDINARY_CONTEXT_CROSS_NODE_REPLAY'
