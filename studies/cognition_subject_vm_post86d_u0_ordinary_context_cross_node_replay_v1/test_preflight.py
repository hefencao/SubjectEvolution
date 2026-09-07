import hashlib
import json
from pathlib import Path

from studies.cognition_subject_vm_post86d_u0_ordinary_context_cross_node_replay_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_ordinary_context_cross_node_replay_exact() -> None:
    value, blob = build_preflight()
    assert value == json.loads((HERE / 'preflight.json').read_text())
    assert hashlib.sha256(blob).hexdigest() == value['context']['sha256']
    assert blob == (HERE / 'ordinary_contexts.npz').read_bytes()
    assert value['source_fact_passed'] == value['source_fact_total'] == 16
    assert value['preflight_contract_passed'] == value['preflight_contract_total'] == 28
    assert value['context']['sequence_count'] == 66
    assert value['context']['row_contexts'] == 13679
    assert value['replay']['pair_count'] == 5
    assert value['replay']['pair_sequence_denominator'] == 330
    assert value['replay']['source_positive_pair_sequences'] == 266
    assert value['replay']['input_effect_positive_pair_sequences'] == 266
    assert value['replay']['input_via_edge_positive_pair_sequences'] == 266
    assert value['next_component'] == 'REVIEW_GENERIC_SUBJECT_VM_POST86D_U0_ORDINARY_CONTEXT_CROSS_NODE_REPLAY_RESULT_SOURCE_FIRST'
