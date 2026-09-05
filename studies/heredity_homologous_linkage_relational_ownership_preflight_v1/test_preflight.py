from __future__ import annotations

import json
from pathlib import Path

import pytest

from preflight import (
    GeneRef,
    LinkageMap,
    compile_ownership,
    gene_universe,
    refs_for_partition,
    run_preflight,
)


def test_full_preflight_contract() -> None:
    result = run_preflight()
    assert result["simulation_runs"] == result["simulation_step_calls"] == 0
    assert result["shared_runtime_change"] is False
    assert all(result["checks"].values())
    assert result["ownership"]["wide_singleton_component_count"] == 33
    assert result["complexity_contract"]["all_pair_affinity"] is False
    assert result["complexity_contract"]["lifetime_reclustering"] is False


def test_linkage_map_rejects_cycle_and_degree_overflow() -> None:
    genes = gene_universe(4, 0)
    with pytest.raises(ValueError, match="acyclic"):
        LinkageMap.build(genes, [(genes[0], genes[1]), (genes[1], genes[2]), (genes[2], genes[0])])
    with pytest.raises(ValueError, match="degree"):
        LinkageMap.build(genes, [(genes[0], genes[1]), (genes[0], genes[2]), (genes[0], genes[3])])


def test_ownership_reference_to_unexpressed_gene_does_not_bridge() -> None:
    genes = gene_universe(3, 0)
    refs = {genes[0]: genes[1], genes[1]: genes[2], genes[2]: None}
    manifest = compile_ownership(genes=genes, expressed=[genes[0], genes[2]], organization_refs=refs)
    assert manifest.components == ((genes[0],), (genes[2],))


def test_one_reference_per_gene_can_encode_noncontiguous_cross_family_partition() -> None:
    genes = gene_universe(3, 3)
    partition = [
        [GeneRef("node", 1), GeneRef("edge", 3), GeneRef("node", 3)],
        [GeneRef("edge", 1), GeneRef("node", 2)],
        [GeneRef("edge", 2)],
    ]
    manifest = compile_ownership(
        genes=genes, expressed=genes, organization_refs=refs_for_partition(partition)
    )
    observed = {frozenset(component) for component in manifest.components}
    expected = {frozenset(component) for component in partition}
    assert observed == expected
    assert len(manifest.components) == 3


def test_ownership_reference_outside_gene_universe_fails_closed() -> None:
    genes = gene_universe(2, 0)
    with pytest.raises(ValueError, match="target is outside"):
        compile_ownership(
            genes=genes, expressed=genes,
            organization_refs={genes[0]: GeneRef("edge", 999)},
        )
