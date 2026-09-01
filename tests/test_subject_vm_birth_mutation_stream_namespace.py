from __future__ import annotations

import numpy as np

from se.subject_vm import lifecycle


def test_feedback_plasticity_namespace_preserves_legacy_namespace_zero_and_is_deterministic() -> None:
    seed = lifecycle._identity_seed(
        parent_entity_id=11,
        child_entity_id=12,
        child_subject_id=102,
    )
    legacy = [lifecycle._draw(seed, stream) for stream in (100, 101, 102, 103, 106, 107, 108)]
    explicit_zero = [
        lifecycle._draw(seed, stream, namespace=0)
        for stream in (100, 101, 102, 103, 106, 107, 108)
    ]
    np.testing.assert_array_equal(legacy, explicit_zero)

    namespace = lifecycle._MUTATION_NAMESPACE_FEEDBACK_PLASTICITY
    namespaced_a = [
        lifecycle._draw(seed, stream, namespace=namespace)
        for stream in (100, 101, 102, 103, 106, 107, 108)
    ]
    namespaced_b = [
        lifecycle._draw(seed, stream, namespace=namespace)
        for stream in (100, 101, 102, 103, 106, 107, 108)
    ]
    np.testing.assert_array_equal(namespaced_a, namespaced_b)
    assert lifecycle._mutation_namespace_seed(seed, 0) == seed
    assert lifecycle._mutation_namespace_seed(seed, namespace) != seed
    assert namespaced_a != legacy


def test_feedback_plasticity_signed_substreams_are_separated_from_legacy_topology_keyspace() -> None:
    seed = lifecycle._identity_seed(
        parent_entity_id=101,
        child_entity_id=202,
        child_subject_id=303,
    )
    namespace = lifecycle._MUTATION_NAMESPACE_FEEDBACK_PLASTICITY
    # 104 is used by both historical topology edge-gate mutation and feedback-
    # plasticity node eligibility gate mutation.  Namespace separation must
    # therefore cover the _signed_unit expansion, not only direct _draw calls.
    legacy = lifecycle._signed_unit(seed, 104)
    namespaced = lifecycle._signed_unit(seed, 104, namespace=namespace)
    assert namespaced == lifecycle._signed_unit(seed, 104, namespace=namespace)
    assert namespaced != legacy
