import json
from studies.knowledge_compositional_donor_native_write_future_causal_readback_review_v1.review import OUT, canonical_sha256, validate_review

def test_frozen_review_artifact() -> None:
    value=json.loads(OUT.read_text())
    body=dict(value); expected=body.pop('canonical_sha256')
    assert canonical_sha256(body)==expected
    validate_review(value)
    assert len(value['native_write_descendants'])==8
    assert value['write_l1_min']>0.0
