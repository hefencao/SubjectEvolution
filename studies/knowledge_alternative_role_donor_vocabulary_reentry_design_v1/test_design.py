import json

from studies.knowledge_alternative_role_donor_vocabulary_reentry_design_v1.design import (
    OUT,
    build_design,
    canonical_sha256,
    validate,
)


def test_frozen_design_artifact() -> None:
    built = build_design()
    validate(built)
    frozen = json.loads(OUT.read_text())
    assert frozen == built
    body = dict(frozen)
    expected = body.pop("canonical_sha256")
    assert canonical_sha256(body) == expected
    assert frozen["frozen_shallow_hereditary_role_supply"][-1]["multi_raw_role"] == 0
    assert frozen["frozen_shallow_hereditary_role_supply"][-1]["multi_entity_role"] == 0
