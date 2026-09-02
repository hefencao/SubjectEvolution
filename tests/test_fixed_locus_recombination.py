from __future__ import annotations

import numpy as np
import pytest

from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
    recombine_scalar_loci,
    validate_fixed_locus_recombination_config,
)


def _enabled() -> FixedLocusRecombinationConfig:
    return FixedLocusRecombinationConfig(
        schema=FIXED_LOCUS_RECOMBINATION_SCHEMA,
        enabled=True,
    )


def test_fixed_locus_recombination_is_default_off_and_has_no_rate_parameter() -> None:
    disabled = FixedLocusRecombinationConfig()
    validate_fixed_locus_recombination_config(disabled)
    assert disabled.enabled is False
    assert set(disabled.__dataclass_fields__) == {"schema", "enabled"}
    with pytest.raises(RuntimeError, match="disabled"):
        recombine_scalar_loci(
            cfg=disabled,
            parent_a_alleles=np.arange(8, dtype=np.float32),
            parent_b_alleles=np.arange(8, dtype=np.float32) + 100.0,
            parent_a_entity_id=11,
            parent_a_subject_id=101,
            parent_b_entity_id=12,
            parent_b_subject_id=102,
            run_seed=7,
            child_entity_id=21,
            child_subject_id=201,
        )


def test_scalar_recombination_is_exact_parental_and_caller_swap_symmetric() -> None:
    first = np.arange(32, dtype=np.float32)
    second = np.arange(32, dtype=np.float32) + 1000.0
    kwargs = dict(cfg=_enabled(), run_seed=73, child_entity_id=9001, child_subject_id=9901)
    ab = recombine_scalar_loci(
        **kwargs,
        parent_a_alleles=first,
        parent_b_alleles=second,
        parent_a_entity_id=101,
        parent_a_subject_id=501,
        parent_b_entity_id=202,
        parent_b_subject_id=602,
    )
    ba = recombine_scalar_loci(
        **kwargs,
        parent_a_alleles=second,
        parent_b_alleles=first,
        parent_a_entity_id=202,
        parent_a_subject_id=602,
        parent_b_entity_id=101,
        parent_b_subject_id=501,
    )
    np.testing.assert_array_equal(ab.origin_parent_index, ba.origin_parent_index)
    np.testing.assert_array_equal(ab.child_alleles, ba.child_alleles)
    assert ab.parentage.parents == ba.parentage.parents
    assert set(np.unique(ab.origin_parent_index).tolist()) == {0, 1}
    canonical = (first, second)
    for locus, origin in enumerate(ab.origin_parent_index.tolist()):
        assert ab.child_alleles[locus] == canonical[int(origin)][locus]


def test_identical_scalar_parent_alleles_produce_exact_child() -> None:
    alleles = np.linspace(-1.0, 1.0, 48, dtype=np.float32)
    result = recombine_scalar_loci(
        cfg=_enabled(),
        parent_a_alleles=alleles,
        parent_b_alleles=alleles.copy(),
        parent_a_entity_id=100,
        parent_a_subject_id=500,
        parent_b_entity_id=200,
        parent_b_subject_id=600,
        run_seed=19,
        child_entity_id=300,
        child_subject_id=700,
    )
    np.testing.assert_array_equal(result.child_alleles, alleles)


def test_parent_owner_pairing_is_part_of_recombination_identity() -> None:
    first = np.arange(128, dtype=np.int32)
    second = first + 10_000
    common = dict(
        cfg=_enabled(),
        parent_a_alleles=first,
        parent_b_alleles=second,
        run_seed=101,
        child_entity_id=90_101,
        child_subject_id=99_101,
    )
    paired = recombine_scalar_loci(
        **common,
        parent_a_entity_id=11,
        parent_a_subject_id=501,
        parent_b_entity_id=22,
        parent_b_subject_id=602,
    )
    crossed = recombine_scalar_loci(
        **common,
        parent_a_entity_id=11,
        parent_a_subject_id=602,
        parent_b_entity_id=22,
        parent_b_subject_id=501,
    )
    assert paired.parentage.parents != crossed.parentage.parents
    assert not np.array_equal(paired.origin_parent_index, crossed.origin_parent_index)
