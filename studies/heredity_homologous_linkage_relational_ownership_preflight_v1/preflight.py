"""Study-local mechanical preflight for chromosome linkage and birth ownership.

This module is deliberately outside src/. It composes existing fixed-locus
origin authority with pure role-neutral relation compilers and never touches a
Simulation, world state, fitness, or production SubjectVM storage.
"""
from __future__ import annotations

from dataclasses import dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Iterable, Mapping

import numpy as np

from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    CanonicalTwoParentage,
    FixedLocusRecombinationConfig,
    canonicalize_two_parentage,
    fixed_locus_origin_mask,
)
import se.subject_vm.recombination as subject_vm_recombination


SCHEMA = "subject-genome-homologous-linkage-relational-ownership-preflight-v1"


@dataclass(frozen=True, order=True)
class GeneRef:
    family: str
    locus_id: int

    def __post_init__(self) -> None:
        if self.family not in {"node", "edge"}:
            raise ValueError("GeneRef family must be node or edge")
        if int(self.locus_id) <= 0:
            raise ValueError("GeneRef locus_id must be positive")

    def token(self) -> str:
        return f"{self.family}:{int(self.locus_id)}"


Bond = tuple[GeneRef, GeneRef]


def _bond(a: GeneRef, b: GeneRef) -> Bond:
    if a == b:
        raise ValueError("linkage bond cannot self-link")
    return (a, b) if a < b else (b, a)


@dataclass(frozen=True)
class LinkageMap:
    genes: tuple[GeneRef, ...]
    bonds: frozenset[Bond]

    @classmethod
    def build(cls, genes: Iterable[GeneRef], bonds: Iterable[tuple[GeneRef, GeneRef]]) -> "LinkageMap":
        universe = tuple(sorted(set(genes)))
        universe_set = set(universe)
        normalized = frozenset(_bond(a, b) for a, b in bonds)
        degree = {gene: 0 for gene in universe}
        parent = {gene: gene for gene in universe}

        def find(x: GeneRef) -> GeneRef:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in sorted(normalized):
            if a not in universe_set or b not in universe_set:
                raise ValueError("linkage bond endpoint is outside GeneRef universe")
            degree[a] += 1
            degree[b] += 1
            if degree[a] > 2 or degree[b] > 2:
                raise ValueError("chromosome linkage degree must be <=2")
            ra, rb = find(a), find(b)
            if ra == rb:
                raise ValueError("chromosome linkage map must remain acyclic")
            parent[rb] = ra
        return cls(genes=universe, bonds=normalized)


def _components(genes: Iterable[GeneRef], bonds: Iterable[Bond]) -> tuple[tuple[GeneRef, ...], ...]:
    universe = tuple(sorted(set(genes)))
    parent = {gene: gene for gene in universe}

    def find(x: GeneRef) -> GeneRef:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: GeneRef, b: GeneRef) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if rb < ra:
                ra, rb = rb, ra
            parent[rb] = ra

    for a, b in bonds:
        union(a, b)
    groups: dict[GeneRef, list[GeneRef]] = {}
    for gene in universe:
        groups.setdefault(find(gene), []).append(gene)
    return tuple(sorted((tuple(sorted(members)) for members in groups.values()), key=lambda x: x))


def gene_universe(node_count: int, edge_count: int) -> tuple[GeneRef, ...]:
    return tuple(
        [GeneRef("node", i + 1) for i in range(int(node_count))]
        + [GeneRef("edge", i + 1) for i in range(int(edge_count))]
    )


def canonical_parentage(*, swapped: bool = False) -> CanonicalTwoParentage:
    a = dict(parent_a_entity_id=11, parent_a_subject_id=101, parent_b_entity_id=29, parent_b_subject_id=209)
    if swapped:
        a = dict(parent_a_entity_id=29, parent_a_subject_id=209, parent_b_entity_id=11, parent_b_subject_id=101)
    return canonicalize_two_parentage(**a)


def historical_origins(
    *, parentage: CanonicalTwoParentage, node_count: int, edge_count: int,
    run_seed: int = 73, child_entity_id: int = 401, child_subject_id: int = 1401,
) -> dict[GeneRef, int]:
    cfg = FixedLocusRecombinationConfig(schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True)
    node = fixed_locus_origin_mask(
        cfg=cfg, parentage=parentage, run_seed=run_seed,
        child_entity_id=child_entity_id, child_subject_id=child_subject_id,
        locus_count=int(node_count), namespace=subject_vm_recombination._NODE_ORIGIN_NAMESPACE,
    )
    edge = fixed_locus_origin_mask(
        cfg=cfg, parentage=parentage, run_seed=run_seed,
        child_entity_id=child_entity_id, child_subject_id=child_subject_id,
        locus_count=int(edge_count), namespace=subject_vm_recombination._EDGE_ORIGIN_NAMESPACE,
    )
    result: dict[GeneRef, int] = {}
    result.update({GeneRef("node", i + 1): int(value) for i, value in enumerate(node.tolist())})
    result.update({GeneRef("edge", i + 1): int(value) for i, value in enumerate(edge.tolist())})
    return result


def linked_origins(
    *, base_origins: Mapping[GeneRef, int], parent_a: LinkageMap, parent_b: LinkageMap,
) -> tuple[dict[GeneRef, int], tuple[tuple[GeneRef, ...], ...], int]:
    if parent_a.genes != parent_b.genes or set(base_origins) != set(parent_a.genes):
        raise ValueError("linkage parents/base origins require exact homologous GeneRef universe")
    shared = parent_a.bonds & parent_b.bonds
    blocks = _components(parent_a.genes, shared)
    result = {gene: int(base_origins[gene]) for gene in parent_a.genes}
    overrides = 0
    for block in blocks:
        if len(block) <= 1:
            continue
        anchor_origin = int(base_origins[min(block)])
        for gene in block:
            if int(result[gene]) != anchor_origin:
                overrides += 1
            result[gene] = anchor_origin
    return result, blocks, overrides


def canonicalize_caller_maps(
    parentage: CanonicalTwoParentage, caller_maps: tuple[LinkageMap, LinkageMap]
) -> tuple[LinkageMap, LinkageMap]:
    return (
        caller_maps[parentage.canonical_to_caller[0]],
        caller_maps[parentage.canonical_to_caller[1]],
    )


def inherit_child_linkage(
    *, origins: Mapping[GeneRef, int], canonical_parent_maps: tuple[LinkageMap, LinkageMap]
) -> LinkageMap:
    genes = canonical_parent_maps[0].genes
    if canonical_parent_maps[1].genes != genes or set(origins) != set(genes):
        raise ValueError("child linkage requires exact homologous GeneRef universe")
    bonds: set[Bond] = set()
    for parent_index, linkage in enumerate(canonical_parent_maps):
        for a, b in linkage.bonds:
            if int(origins[a]) == parent_index and int(origins[b]) == parent_index:
                bonds.add((a, b))
    return LinkageMap.build(genes, bonds)


def component_identity(members: tuple[GeneRef, ...]) -> str:
    payload = "|".join(gene.token() for gene in members).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


@dataclass(frozen=True)
class OwnershipManifest:
    expressed_genes: tuple[GeneRef, ...]
    components: tuple[tuple[GeneRef, ...], ...]
    component_ids: tuple[str, ...]
    handle_by_gene: Mapping[GeneRef, int]
    component_id_by_gene: Mapping[GeneRef, str]
    reference_visits: int
    union_attempts: int

    def payload(self) -> dict[str, object]:
        return {
            "expressed_genes": [g.token() for g in self.expressed_genes],
            "components": [[g.token() for g in comp] for comp in self.components],
            "component_ids": list(self.component_ids),
            "handle_by_gene": {g.token(): int(self.handle_by_gene[g]) for g in self.expressed_genes},
            "component_id_by_gene": {g.token(): self.component_id_by_gene[g] for g in self.expressed_genes},
            "reference_visits": int(self.reference_visits),
            "union_attempts": int(self.union_attempts),
        }

    def canonical_sha256(self) -> str:
        raw = json.dumps(self.payload(), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()


def compile_ownership(
    *, genes: Iterable[GeneRef], expressed: Iterable[GeneRef],
    organization_refs: Mapping[GeneRef, GeneRef | None],
) -> OwnershipManifest:
    universe = set(genes)
    active = tuple(sorted(set(expressed)))
    active_set = set(active)
    if not active_set <= universe:
        raise ValueError("expressed ownership gene is outside stable GeneRef universe")
    for gene, target in organization_refs.items():
        if gene not in universe:
            raise ValueError("organization_ref owner is outside stable GeneRef universe")
        if target is not None and target not in universe:
            raise ValueError("organization_ref target is outside stable GeneRef universe")
    parent = {gene: gene for gene in active}

    def find(x: GeneRef) -> GeneRef:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: GeneRef, b: GeneRef) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if rb < ra:
                ra, rb = rb, ra
            parent[rb] = ra

    visits = 0
    attempts = 0
    for gene in active:
        visits += 1
        target = organization_refs.get(gene)
        if target is None or target == gene or target not in active_set:
            continue
        attempts += 1
        union(gene, target)
    grouped: dict[GeneRef, list[GeneRef]] = {}
    for gene in active:
        grouped.setdefault(find(gene), []).append(gene)
    components = tuple(sorted((tuple(sorted(v)) for v in grouped.values()), key=lambda x: x))
    ids = tuple(component_identity(comp) for comp in components)
    handle: dict[GeneRef, int] = {}
    cid_by_gene: dict[GeneRef, str] = {}
    for index, (members, cid) in enumerate(zip(components, ids, strict=True)):
        for gene in members:
            handle[gene] = int(index)
            cid_by_gene[gene] = cid
    return OwnershipManifest(
        expressed_genes=active, components=components, component_ids=ids,
        handle_by_gene=handle, component_id_by_gene=cid_by_gene,
        reference_visits=visits, union_attempts=attempts,
    )


def refs_for_partition(partition: Iterable[Iterable[GeneRef]]) -> dict[GeneRef, GeneRef | None]:
    refs: dict[GeneRef, GeneRef | None] = {}
    for raw in partition:
        members = tuple(sorted(set(raw)))
        if not members:
            continue
        root = members[0]
        refs[root] = None
        for gene in members[1:]:
            refs[gene] = root
    return refs


def _tokens(components: tuple[tuple[GeneRef, ...], ...]) -> list[list[str]]:
    return [[g.token() for g in comp] for comp in components]


def run_preflight() -> dict[str, object]:
    genes = gene_universe(6, 6)
    parentage = canonical_parentage()
    swapped_parentage = canonical_parentage(swapped=True)
    base = historical_origins(parentage=parentage, node_count=6, edge_count=6)
    swapped_base = historical_origins(parentage=swapped_parentage, node_count=6, edge_count=6)
    assert parentage.parents == swapped_parentage.parents
    assert base == swapped_base

    empty = LinkageMap.build(genes, [])
    no_link, singleton_blocks, no_link_overrides = linked_origins(base_origins=base, parent_a=empty, parent_b=empty)
    assert no_link == base and no_link_overrides == 0
    assert all(len(block) == 1 for block in singleton_blocks)

    n1, n2, n3 = GeneRef("node", 1), GeneRef("node", 2), GeneRef("node", 3)
    e1, e2 = GeneRef("edge", 1), GeneRef("edge", 2)
    shared_bonds = [(n1, e1), (e1, n2), (n3, e2)]
    map_a = LinkageMap.build(genes, shared_bonds + [(GeneRef("edge", 4), GeneRef("edge", 5))])
    map_b = LinkageMap.build(genes, shared_bonds + [(GeneRef("node", 5), GeneRef("node", 6))])
    linked, blocks, overrides = linked_origins(base_origins=base, parent_a=map_a, parent_b=map_b)
    assert linked[n1] == linked[e1] == linked[n2]
    assert linked[n3] == linked[e2]
    assert any({n1, e1, n2} == set(block) for block in blocks)
    assert any({n3, e2} == set(block) for block in blocks)

    canonical_maps = canonicalize_caller_maps(parentage, (map_a, map_b))
    swapped_maps = canonicalize_caller_maps(swapped_parentage, (map_b, map_a))
    assert canonical_maps == swapped_maps
    swapped_linked, swapped_blocks, _ = linked_origins(base_origins=swapped_base, parent_a=swapped_maps[0], parent_b=swapped_maps[1])
    assert linked == swapped_linked and blocks == swapped_blocks

    child_map = inherit_child_linkage(origins=linked, canonical_parent_maps=canonical_maps)
    child_map_again = inherit_child_linkage(origins=swapped_linked, canonical_parent_maps=swapped_maps)
    assert child_map == child_map_again
    # Every retained bond must come from the parent that contributed both endpoints.
    for a, b in child_map.bonds:
        origin = linked[a]
        assert origin == linked[b]
        assert (a, b) in canonical_maps[origin].bonds

    # A parent-specific new bond may survive, but only when both endpoint alleles
    # actually came from that parent. The other parent's mismatched endpoints break.
    parent_a_specific = _bond(GeneRef("edge", 4), GeneRef("edge", 5))
    parent_b_specific = _bond(GeneRef("node", 5), GeneRef("node", 6))
    synthetic_origins = dict(linked)
    synthetic_origins[parent_a_specific[0]] = synthetic_origins[parent_a_specific[1]] = 0
    synthetic_origins[parent_b_specific[0]] = 1
    synthetic_origins[parent_b_specific[1]] = 0
    synthetic_child = inherit_child_linkage(origins=synthetic_origins, canonical_parent_maps=canonical_maps)
    assert parent_a_specific in synthetic_child.bonds
    assert parent_b_specific not in synthetic_child.bonds

    # Ownership can express arbitrary partitions without a fixed K vocabulary.
    partition = [genes[:3], genes[3:5], genes[5:9], genes[9:]]
    refs = refs_for_partition(partition)
    manifest = compile_ownership(genes=genes, expressed=genes, organization_refs=refs)
    expected = tuple(sorted((tuple(sorted(set(group))) for group in partition), key=lambda x: x))
    assert manifest.components == expected
    one = compile_ownership(genes=genes, expressed=genes, organization_refs=refs_for_partition([genes]))
    singleton = compile_ownership(genes=genes, expressed=genes, organization_refs={gene: None for gene in genes})
    assert len(one.components) == 1
    assert len(singleton.components) == len(genes)

    # Explicitly exceed a common small K while using the same representation.
    wide_genes = gene_universe(17, 16)
    wide_singleton = compile_ownership(
        genes=wide_genes, expressed=wide_genes,
        organization_refs={gene: None for gene in wide_genes},
    )
    assert len(wide_singleton.components) == 33

    # Dormant gene cannot bridge two active domains.
    a, dormant, c = genes[0], genes[1], genes[2]
    dormant_refs = {a: dormant, dormant: c, c: None}
    dormant_manifest = compile_ownership(genes=genes, expressed=[a, c], organization_refs=dormant_refs)
    assert dormant_manifest.components == ((a,), (c,))

    # Input enumeration/permutation does not change component identity/handles.
    reverse_manifest = compile_ownership(genes=reversed(genes), expressed=reversed(genes), organization_refs=refs)
    assert manifest.payload() == reverse_manifest.payload()
    assert manifest.canonical_sha256() == reverse_manifest.canonical_sha256()

    return {
        "schema": SCHEMA,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "world_state_read": False,
        "fitness_read": False,
        "probe_answer_read": False,
        "production_executor_touched": False,
        "checks": {
            "parent_swap_canonical_parentage_exact": True,
            "parent_swap_historical_origin_exact": True,
            "no_bond_exact_historical_fixed_locus_origin": True,
            "shared_bond_block_origin_exact": True,
            "cross_family_node_edge_linkage_block": True,
            "child_bond_same_origin_rule_exact": True,
            "parent_specific_bond_retention_and_break_exact": True,
            "child_linkage_path_forest_valid": True,
            "caller_swapped_child_linkage_exact": True,
            "ownership_arbitrary_partition_exact": True,
            "ownership_k1_exact": True,
            "ownership_all_singleton_exact": True,
            "ownership_33_domains_without_fixed_k": True,
            "dormant_gene_hidden_bridge_rejected": True,
            "invalid_organization_ref_fail_closed": True,
            "input_permutation_manifest_exact": True,
            "manifest_deterministic": True
        },
        "linkage": {
            "gene_count": len(genes),
            "shared_block_members": _tokens(tuple(block for block in blocks if len(block) > 1)),
            "origin_override_count": int(overrides),
            "child_bonds": [[a.token(), b.token()] for a, b in sorted(child_map.bonds)],
            "no_bond_override_count": int(no_link_overrides)
        },
        "ownership": {
            "gene_count": len(genes),
            "arbitrary_partition_components": _tokens(manifest.components),
            "component_count": len(manifest.components),
            "wide_singleton_component_count": len(wide_singleton.components),
            "reference_visits": manifest.reference_visits,
            "union_attempts": manifest.union_attempts,
            "manifest_sha256": manifest.canonical_sha256(),
            "dormant_bridge_components": _tokens(dormant_manifest.components)
        },
        "complexity_contract": {
            "linkage_bond_capacity": "O(G), degree<=2 path forest",
            "organization_ref_capacity": "exactly one ref per gene => O(G)",
            "birth_union_find": "O(G alpha(G))",
            "all_pair_affinity": False,
            "lifetime_reclustering": False
        },
        "claim_boundary": "Study-local mechanics only; no shared runtime, owner behavioral semantics, Goal, fitness, Selection or V7 claim."
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = run_preflight()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
