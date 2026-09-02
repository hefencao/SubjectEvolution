"""Role-neutral fixed-locus two-parent hereditary recombination primitives.

This module deliberately stops before world reproduction.  It owns only
canonical parent identity, deterministic 0.5 parental-origin draws, and exact
scalar-locus composition.  SubjectVM graph composition lives in
``se.subject_vm.recombination`` so graph validity remains owned by SubjectVM.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


FIXED_LOCUS_RECOMBINATION_DISABLED_SCHEMA = "disabled"
FIXED_LOCUS_RECOMBINATION_SCHEMA = "generic-fixed-locus-two-parent-recombination-v1"

_MASK64 = (1 << 64) - 1
_MIX_A = 0x9E3779B97F4A7C15
_MIX_B = 0xBF58476D1CE4E5B9
_MIX_C = 0x94D049BB133111EB
_RECOMBINATION_NAMESPACE = 0x5245434F4D423031  # "RECOMB01"
_GENOTYPE_ORIGIN_NAMESPACE = 0x47454E4F54595045  # "GENOTYPE"
_ENTITY_GENOTYPE_ORIGIN_NAMESPACE = 0x454E5447454E4F52  # "ENTGENOR"


@dataclass(frozen=True)
class FixedLocusRecombinationConfig:
    """Default-off E1 component gate.

    The first bridge intentionally has no crossover-rate parameter: every
    fixed hereditary locus uses an exact, role-neutral 0.5 parental-origin
    draw.  Tunable linkage/crossover geometry requires a later admission.
    """

    schema: str = FIXED_LOCUS_RECOMBINATION_DISABLED_SCHEMA
    enabled: bool = False


@dataclass(frozen=True, order=True)
class GeneticParentIdentity:
    entity_id: int
    subject_id: int

    def __post_init__(self) -> None:
        if int(self.entity_id) <= 0 or int(self.subject_id) <= 0:
            raise ValueError("genetic parent identity requires positive stable IDs")


@dataclass(frozen=True)
class CanonicalTwoParentage:
    """Caller-order-independent two-parent identity and source mapping."""

    parents: tuple[GeneticParentIdentity, GeneticParentIdentity]
    canonical_to_caller: tuple[int, int]

    def __post_init__(self) -> None:
        if len(self.parents) != 2 or len(self.canonical_to_caller) != 2:
            raise ValueError("canonical two-parentage requires exactly two parents")
        if self.parents[0] == self.parents[1]:
            raise ValueError("two-parent recombination requires distinct parent identities")
        if self.parents[0] > self.parents[1]:
            raise ValueError("canonical parents must be stable-ID ordered")
        if tuple(sorted(self.canonical_to_caller)) != (0, 1):
            raise ValueError("canonical caller mapping must be a permutation of (0, 1)")


@dataclass(frozen=True)
class FixedLocusScalarRecombination:
    schema: str
    parentage: CanonicalTwoParentage
    origin_parent_index: np.ndarray
    child_alleles: np.ndarray


def validate_fixed_locus_recombination_config(
    cfg: FixedLocusRecombinationConfig,
) -> None:
    if cfg.enabled:
        if cfg.schema != FIXED_LOCUS_RECOMBINATION_SCHEMA:
            raise ValueError("enabled fixed-locus recombination requires approved schema")
        return
    if cfg != FixedLocusRecombinationConfig():
        raise ValueError("disabled fixed-locus recombination requires exact defaults")


def canonicalize_two_parentage(
    *,
    parent_a_entity_id: int,
    parent_a_subject_id: int,
    parent_b_entity_id: int,
    parent_b_subject_id: int,
) -> CanonicalTwoParentage:
    caller = (
        GeneticParentIdentity(int(parent_a_entity_id), int(parent_a_subject_id)),
        GeneticParentIdentity(int(parent_b_entity_id), int(parent_b_subject_id)),
    )
    if caller[0] == caller[1]:
        raise ValueError("two-parent recombination cannot alias one genetic parent")
    order = tuple(sorted(range(2), key=lambda index: caller[index]))
    return CanonicalTwoParentage(
        parents=(caller[order[0]], caller[order[1]]),
        canonical_to_caller=(int(order[0]), int(order[1])),
    )


def _mix64(value: int) -> int:
    x = (int(value) + _MIX_A) & _MASK64
    x = ((x ^ (x >> 30)) * _MIX_B) & _MASK64
    x = ((x ^ (x >> 27)) * _MIX_C) & _MASK64
    return (x ^ (x >> 31)) & _MASK64


def _identity_word(
    *,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
) -> int:
    if int(child_entity_id) <= 0 or int(child_subject_id) <= 0:
        raise ValueError("recombinant child identity requires positive stable IDs")
    return _mix64(
        int(run_seed)
        ^ _mix64(int(child_entity_id))
        ^ _mix64(int(child_subject_id) << 1)
        ^ _mix64(_RECOMBINATION_NAMESPACE)
    )


def fixed_locus_origin_mask(
    *,
    cfg: FixedLocusRecombinationConfig,
    parentage: CanonicalTwoParentage,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
    locus_count: int,
    namespace: int,
) -> np.ndarray:
    """Return canonical-parent indices (0/1) for role-neutral fixed loci."""
    validate_fixed_locus_recombination_config(cfg)
    if not cfg.enabled:
        raise RuntimeError("fixed-locus recombination is disabled")
    count = int(locus_count)
    if count < 0:
        raise ValueError("fixed-locus count must be non-negative")
    base = _identity_word(
        run_seed=run_seed,
        child_entity_id=child_entity_id,
        child_subject_id=child_subject_id,
    )
    for parent in parentage.parents:
        # Hash each stable owner pair as one identity before combining the
        # canonical parent set.  Hashing entity/subject multisets separately
        # would alias crossed owner pairings with the same marginal IDs.
        paired_identity = _mix64(
            _mix64(int(parent.entity_id))
            ^ _mix64(int(parent.subject_id) << 1)
            ^ _mix64(0x504152454E545041)  # "PARENTPA"
        )
        base ^= paired_identity
    domain = _mix64(int(namespace))
    result = np.empty(count, dtype=np.uint8)
    for locus in range(count):
        word = _mix64(base ^ domain ^ _mix64(locus + 1))
        result[locus] = np.uint8(word & 1)
    return result


def fixed_locus_priority(
    *,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
    stable_locus_id: int,
    namespace: int,
) -> int:
    """Content-free child-local priority for mechanical compatibility cuts."""
    if int(stable_locus_id) <= 0:
        raise ValueError("fixed-locus priority requires a positive stable locus ID")
    base = _identity_word(
        run_seed=run_seed,
        child_entity_id=child_entity_id,
        child_subject_id=child_subject_id,
    )
    return _mix64(base ^ _mix64(int(namespace)) ^ _mix64(int(stable_locus_id)))


def canonical_parent_pair_mutation_seed(
    *,
    parentage: CanonicalTwoParentage,
    child_entity_id: int,
    child_subject_id: int,
) -> int:
    """Stable caller-order-independent seed word for post-recombination mutation."""
    base = _identity_word(
        run_seed=0,
        child_entity_id=child_entity_id,
        child_subject_id=child_subject_id,
    )
    for parent in parentage.parents:
        paired = _mix64(int(parent.entity_id) ^ _mix64(int(parent.subject_id) << 1))
        base ^= _mix64(paired)
    return _mix64(base ^ _mix64(0x5457504D55544154))  # "TWPMUTAT"


def entity_genotype_origin_mask(
    *,
    cfg: FixedLocusRecombinationConfig,
    parentage: CanonicalTwoParentage,
    run_seed: int,
    child_entity_id: int,
    locus_count: int,
) -> np.ndarray:
    """Return canonical-parent origins for entity-owned genotype loci.

    Entity genotype exists before a newborn BODY subject is allocated, so this
    namespace deliberately keys only on the globally stable child entity ID
    plus the canonical complete parent pair.  SubjectVM recombination keeps the
    stricter entity+subject identity surface.
    """
    validate_fixed_locus_recombination_config(cfg)
    if not cfg.enabled:
        raise RuntimeError("fixed-locus recombination is disabled")
    count = int(locus_count)
    if count < 0:
        raise ValueError("fixed-locus count must be non-negative")
    child_id = int(child_entity_id)
    if child_id <= 0:
        raise ValueError("recombinant child entity identity must be positive")
    base = _mix64(
        int(run_seed)
        ^ _mix64(child_id)
        ^ _mix64(_RECOMBINATION_NAMESPACE)
        ^ _mix64(_ENTITY_GENOTYPE_ORIGIN_NAMESPACE)
    )
    for parent in parentage.parents:
        paired = _mix64(int(parent.entity_id) ^ _mix64(int(parent.subject_id) << 1))
        base ^= _mix64(paired)
    result = np.empty(count, dtype=np.uint8)
    domain = _mix64(_GENOTYPE_ORIGIN_NAMESPACE)
    for locus in range(count):
        result[locus] = np.uint8(_mix64(base ^ domain ^ _mix64(locus + 1)) & 1)
    return result


def recombine_entity_scalar_loci(
    *,
    cfg: FixedLocusRecombinationConfig,
    parent_a_alleles: np.ndarray,
    parent_b_alleles: np.ndarray,
    parent_a_entity_id: int,
    parent_a_subject_id: int,
    parent_b_entity_id: int,
    parent_b_subject_id: int,
    run_seed: int,
    child_entity_id: int,
) -> FixedLocusScalarRecombination:
    """Compose entity-owned scalar genotype before BODY-subject allocation."""
    validate_fixed_locus_recombination_config(cfg)
    if not cfg.enabled:
        raise RuntimeError("fixed-locus recombination is disabled")
    parent_a = np.asarray(parent_a_alleles)
    parent_b = np.asarray(parent_b_alleles)
    if parent_a.ndim != 1 or parent_b.ndim != 1 or parent_a.shape != parent_b.shape:
        raise ValueError("fixed-locus scalar parents must be equal-shape one-dimensional arrays")
    if parent_a.dtype != parent_b.dtype:
        raise ValueError("fixed-locus scalar parents must use the same dtype")
    parentage = canonicalize_two_parentage(
        parent_a_entity_id=parent_a_entity_id,
        parent_a_subject_id=parent_a_subject_id,
        parent_b_entity_id=parent_b_entity_id,
        parent_b_subject_id=parent_b_subject_id,
    )
    caller = (parent_a, parent_b)
    canonical = (
        caller[parentage.canonical_to_caller[0]],
        caller[parentage.canonical_to_caller[1]],
    )
    origins = entity_genotype_origin_mask(
        cfg=cfg,
        parentage=parentage,
        run_seed=run_seed,
        child_entity_id=child_entity_id,
        locus_count=int(parent_a.size),
    )
    child = np.empty_like(parent_a)
    from_second = origins.astype(bool)
    child[~from_second] = canonical[0][~from_second]
    child[from_second] = canonical[1][from_second]
    return FixedLocusScalarRecombination(
        schema=FIXED_LOCUS_RECOMBINATION_SCHEMA,
        parentage=parentage,
        origin_parent_index=origins.copy(),
        child_alleles=child,
    )


def recombine_scalar_loci(
    *,
    cfg: FixedLocusRecombinationConfig,
    parent_a_alleles: np.ndarray,
    parent_b_alleles: np.ndarray,
    parent_a_entity_id: int,
    parent_a_subject_id: int,
    parent_b_entity_id: int,
    parent_b_subject_id: int,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
) -> FixedLocusScalarRecombination:
    """Compose one exact parental scalar allele at each fixed genotype locus."""
    validate_fixed_locus_recombination_config(cfg)
    if not cfg.enabled:
        raise RuntimeError("fixed-locus recombination is disabled")
    parent_a = np.asarray(parent_a_alleles)
    parent_b = np.asarray(parent_b_alleles)
    if parent_a.ndim != 1 or parent_b.ndim != 1 or parent_a.shape != parent_b.shape:
        raise ValueError("fixed-locus scalar parents must be equal-shape one-dimensional arrays")
    if parent_a.dtype != parent_b.dtype:
        raise ValueError("fixed-locus scalar parents must use the same dtype")
    parentage = canonicalize_two_parentage(
        parent_a_entity_id=parent_a_entity_id,
        parent_a_subject_id=parent_a_subject_id,
        parent_b_entity_id=parent_b_entity_id,
        parent_b_subject_id=parent_b_subject_id,
    )
    caller = (parent_a, parent_b)
    canonical = (
        caller[parentage.canonical_to_caller[0]],
        caller[parentage.canonical_to_caller[1]],
    )
    origins = fixed_locus_origin_mask(
        cfg=cfg,
        parentage=parentage,
        run_seed=run_seed,
        child_entity_id=child_entity_id,
        child_subject_id=child_subject_id,
        locus_count=int(parent_a.size),
        namespace=_GENOTYPE_ORIGIN_NAMESPACE,
    )
    child = np.empty_like(parent_a)
    from_second = origins.astype(bool)
    child[~from_second] = canonical[0][~from_second]
    child[from_second] = canonical[1][from_second]
    return FixedLocusScalarRecombination(
        schema=FIXED_LOCUS_RECOMBINATION_SCHEMA,
        parentage=parentage,
        origin_parent_index=origins.copy(),
        child_alleles=child,
    )


__all__ = [
    "FIXED_LOCUS_RECOMBINATION_DISABLED_SCHEMA",
    "FIXED_LOCUS_RECOMBINATION_SCHEMA",
    "CanonicalTwoParentage",
    "FixedLocusRecombinationConfig",
    "FixedLocusScalarRecombination",
    "GeneticParentIdentity",
    "canonicalize_two_parentage",
    "recombine_entity_scalar_loci",
    "entity_genotype_origin_mask",
    "canonical_parent_pair_mutation_seed",
    "fixed_locus_origin_mask",
    "fixed_locus_priority",
    "recombine_scalar_loci",
    "validate_fixed_locus_recombination_config",
]
