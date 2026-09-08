import json
from studies.knowledge_compositional_donor_representation_boundary_review_v1.review import OUT,canonical_sha256,validate_review

def test_frozen_review_artifact()->None:
    v=json.loads(OUT.read_text()); body=dict(v); expected=body.pop('canonical_sha256'); assert canonical_sha256(body)==expected; validate_review(v)
    assert v['selected_route']=='CONDITIONAL_EF_DONOR_REPRESENTATION'
