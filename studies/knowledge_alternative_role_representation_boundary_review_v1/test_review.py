import json

from studies.knowledge_alternative_role_representation_boundary_review_v1.review import (
    OUT,
    build_review,
    canonical_sha256,
    validate,
)


def test_frozen_review_artifact() -> None:
    built = build_review()
    validate(built)
    frozen = json.loads(OUT.read_text())
    assert frozen == built
    body = dict(frozen)
    expected = body.pop("canonical_sha256")
    assert canonical_sha256(body) == expected
    assert frozen["capacity"]["E_axis_literal_basis_minimum"] <= frozen["capacity"]["max_expressed_nodes"]
    assert frozen["capacity"]["F_axis_literal_basis_minimum"] <= frozen["capacity"]["max_expressed_nodes"]
    assert frozen["capacity"]["same_source_dual_axis_literal_basis_minimum"] > frozen["capacity"]["max_expressed_nodes"]
