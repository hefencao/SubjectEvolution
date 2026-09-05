from __future__ import annotations

import pytest

from studies.heredity_homologous_linkage_relational_ownership_preflight_v1.preflight import (
    GeneRef,
    LinkageMap,
    gene_universe,
)
from studies.heredity_genome_organization_mutation_lifecycle_preflight_v1.preflight import (
    LinkageProposal,
    MutationAccounting,
    MutationConfig,
    OrganizationProposal,
    apply_linkage_proposal,
    apply_organization_proposal,
    mutate_linkage,
    mutate_organization,
    run_preflight,
)


def test_full_mutation_lifecycle_preflight() -> None:
    result = run_preflight()
    assert result["simulation_runs"] == result["simulation_step_calls"] == 0
    assert result["shared_runtime_change"] is False
    assert result["production_executor_touched"] is False
    assert all(result["checks"].values())
    assert len(result["checks"]) == 20
    assert result["namespace_contract"]["retry_until_valid"] is False


def test_disabled_mutation_rejects_nonzero_probability_before_any_draw() -> None:
    genes = gene_universe(2, 1)
    accounting = MutationAccounting()
    with pytest.raises(ValueError, match="disabled mutation"):
        mutate_linkage(
            LinkageMap.build(genes, []),
            cfg=MutationConfig(enabled=False, mutation_probability=0.5),
            run_seed=1, tick=1, child_entity_id=1, child_subject_id=2,
            accounting=accounting,
        )
    assert accounting.draw_count == 0


def test_invalid_linkage_generef_is_one_noop_not_retry() -> None:
    genes = gene_universe(2, 0)
    linkage = LinkageMap.build(genes, [])
    accounting = MutationAccounting()
    result = apply_linkage_proposal(
        linkage,
        LinkageProposal("FORM", genes[0], GeneRef("edge", 999)),
        accounting,
    )
    assert result == linkage
    assert accounting.draw_count == 0
    assert accounting.no_op == {"INVALID_GENEREF": 1}


def test_invalid_organization_generef_fails_closed() -> None:
    genes = gene_universe(2, 0)
    with pytest.raises(ValueError, match="outside stable universe"):
        apply_organization_proposal(
            {gene: None for gene in genes},
            genes=genes,
            proposal=OrganizationProposal(source=genes[0], target=GeneRef("edge", 999)),
            accounting=MutationAccounting(),
        )


def test_enabling_other_plane_does_not_change_mutation_stream() -> None:
    genes = gene_universe(4, 2)
    linkage = LinkageMap.build(genes, [])
    refs = {gene: None for gene in genes}
    la1, la2 = MutationAccounting(), MutationAccounting()
    oa1, oa2 = MutationAccounting(), MutationAccounting()
    l1 = mutate_linkage(
        linkage, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=77, tick=5, child_entity_id=301, child_subject_id=901, accounting=la1,
    )
    _ = mutate_organization(
        refs, genes=genes, cfg=MutationConfig(enabled=False, mutation_probability=0.0),
        run_seed=77, tick=5, child_entity_id=301, child_subject_id=901, accounting=oa1,
    )
    l2 = mutate_linkage(
        linkage, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=77, tick=5, child_entity_id=301, child_subject_id=901, accounting=la2,
    )
    _ = mutate_organization(
        refs, genes=genes, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=77, tick=5, child_entity_id=301, child_subject_id=901, accounting=oa2,
    )
    assert l1 == l2 and la1.payload() == la2.payload()
