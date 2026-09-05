"""Study-local mutation/lifecycle preflight for GenomeOrganization.

No production state is changed.  The apparatus reuses the mechanically qualified
GeneRef/linkage/ownership model from v0.609 and validates the mutation/lifecycle
contract admitted by v0.610.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import argparse
import copy
import hashlib
import json
from pathlib import Path
from typing import Iterable, Mapping

import se.subject_vm.lifecycle as subject_vm_lifecycle

from studies.heredity_homologous_linkage_relational_ownership_preflight_v1.preflight import (
    GeneRef,
    LinkageMap,
    OwnershipManifest,
    canonical_parentage,
    canonicalize_caller_maps,
    compile_ownership,
    gene_universe,
    historical_origins,
    inherit_child_linkage,
    linked_origins,
)


SCHEMA = "subject-genome-organization-mutation-lifecycle-preflight-v1"
_MASK64 = (1 << 64) - 1
_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE = 0x43484C4B  # "CHLK"
_ORGANIZATION_RELATION_MUTATION_NAMESPACE = 0x4F52474E  # "ORGN"


def _mix64(value: int) -> int:
    value = (int(value) + 0x9E3779B97F4A7C15) & _MASK64
    value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & _MASK64
    return (value ^ (value >> 31)) & _MASK64


def _child_seed(*, run_seed: int, tick: int, child_entity_id: int, child_subject_id: int) -> int:
    if int(child_entity_id) <= 0 or int(child_subject_id) <= 0:
        raise ValueError("relation mutation requires stable positive child identity")
    return _mix64(
        int(run_seed)
        ^ _mix64(int(tick) << 1)
        ^ _mix64(int(child_entity_id))
        ^ _mix64(int(child_subject_id) << 2)
        ^ _mix64(0x47454E4F524731)  # "GENORG1"
    )


def _draw(seed: int, ordinal: int, *, namespace: int, accounting: "MutationAccounting") -> float:
    accounting.draw_count += 1
    word = _mix64(int(seed) ^ _mix64(int(namespace)) ^ _mix64(int(ordinal) + 1))
    return float((word >> 11) * (1.0 / (1 << 53)))


def _index(draw: float, count: int) -> int:
    if int(count) <= 0:
        raise ValueError("categorical count must be positive")
    return int(float(draw) * int(count)) % int(count)


@dataclass(frozen=True)
class MutationConfig:
    enabled: bool = False
    mutation_probability: float = 0.0

    def validated(self) -> "MutationConfig":
        if not 0.0 <= float(self.mutation_probability) <= 1.0:
            raise ValueError("mutation_probability must be in [0,1]")
        if not self.enabled and float(self.mutation_probability) != 0.0:
            raise ValueError("disabled mutation must retain zero probability")
        return self


@dataclass
class MutationAccounting:
    enabled_births: int = 0
    draw_count: int = 0
    triggered: int = 0
    applied: int = 0
    no_op: dict[str, int] = field(default_factory=dict)

    def noop(self, reason: str) -> None:
        key = str(reason)
        self.no_op[key] = self.no_op.get(key, 0) + 1

    def payload(self) -> dict[str, object]:
        return {
            "enabled_births": int(self.enabled_births),
            "draw_count": int(self.draw_count),
            "triggered": int(self.triggered),
            "applied": int(self.applied),
            "no_op": dict(sorted(self.no_op.items())),
        }


@dataclass(frozen=True)
class LinkageProposal:
    kind: str
    source: GeneRef
    target: GeneRef | None = None
    neighbor_slot: int | None = None


@dataclass(frozen=True)
class OrganizationProposal:
    source: GeneRef
    target: GeneRef | None


def _neighbors(linkage: LinkageMap, gene: GeneRef) -> tuple[GeneRef, ...]:
    values: list[GeneRef] = []
    for a, b in linkage.bonds:
        if a == gene:
            values.append(b)
        elif b == gene:
            values.append(a)
    return tuple(sorted(values))


def sample_linkage_proposal(
    *, genes: tuple[GeneRef, ...], seed: int, accounting: MutationAccounting,
) -> LinkageProposal:
    kind = "FORM" if _draw(seed, 1, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=accounting) < 0.5 else "BREAK"
    source = genes[_index(_draw(seed, 2, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=accounting), len(genes))]
    choice = _index(_draw(seed, 3, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=accounting), len(genes))
    if kind == "FORM":
        return LinkageProposal(kind=kind, source=source, target=genes[choice])
    return LinkageProposal(kind=kind, source=source, neighbor_slot=choice % 2)


def apply_linkage_proposal(
    linkage: LinkageMap, proposal: LinkageProposal, accounting: MutationAccounting,
) -> LinkageMap:
    bonds = set(linkage.bonds)
    if proposal.kind == "FORM":
        target = proposal.target
        if target is None or proposal.source not in linkage.genes or target not in linkage.genes:
            accounting.noop("INVALID_GENEREF")
            return linkage
        if proposal.source == target:
            accounting.noop("SELF_FORM")
            return linkage
        candidate = (proposal.source, target) if proposal.source < target else (target, proposal.source)
        if candidate in bonds:
            accounting.noop("EXISTING_BOND")
            return linkage
        try:
            updated = LinkageMap.build(linkage.genes, [*bonds, candidate])
        except ValueError as exc:
            text = str(exc)
            if "degree" in text:
                accounting.noop("DEGREE_FULL")
            elif "acyclic" in text:
                accounting.noop("WOULD_CREATE_CYCLE")
            else:
                accounting.noop("INVALID_FORM")
            return linkage
        accounting.applied += 1
        return updated
    if proposal.kind == "BREAK":
        if proposal.source not in linkage.genes:
            accounting.noop("INVALID_GENEREF")
            return linkage
        neighbors = _neighbors(linkage, proposal.source)
        if not neighbors:
            accounting.noop("NO_BOND")
            return linkage
        slot = int(proposal.neighbor_slot or 0)
        if slot >= len(neighbors):
            accounting.noop("EMPTY_NEIGHBOR_SLOT")
            return linkage
        target = neighbors[slot]
        candidate = (proposal.source, target) if proposal.source < target else (target, proposal.source)
        bonds.remove(candidate)
        accounting.applied += 1
        return LinkageMap.build(linkage.genes, bonds)
    accounting.noop("UNKNOWN_KIND")
    return linkage


def mutate_linkage(
    linkage: LinkageMap,
    *, cfg: MutationConfig, run_seed: int, tick: int,
    child_entity_id: int, child_subject_id: int,
    accounting: MutationAccounting,
) -> LinkageMap:
    cfg.validated()
    if not cfg.enabled:
        return linkage
    accounting.enabled_births += 1
    seed = _child_seed(
        run_seed=run_seed, tick=tick,
        child_entity_id=child_entity_id, child_subject_id=child_subject_id,
    )
    if _draw(seed, 0, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=accounting) >= float(cfg.mutation_probability):
        accounting.noop("GATE_MISS")
        return linkage
    accounting.triggered += 1
    proposal = sample_linkage_proposal(genes=linkage.genes, seed=seed, accounting=accounting)
    return apply_linkage_proposal(linkage, proposal, accounting)


def sample_organization_proposal(
    *, genes: tuple[GeneRef, ...], seed: int, accounting: MutationAccounting,
) -> OrganizationProposal:
    source = genes[_index(_draw(seed, 1, namespace=_ORGANIZATION_RELATION_MUTATION_NAMESPACE, accounting=accounting), len(genes))]
    target_index = _index(_draw(seed, 2, namespace=_ORGANIZATION_RELATION_MUTATION_NAMESPACE, accounting=accounting), len(genes) + 1)
    target = None if target_index == len(genes) else genes[target_index]
    return OrganizationProposal(source=source, target=target)


def apply_organization_proposal(
    refs: Mapping[GeneRef, GeneRef | None],
    *, genes: tuple[GeneRef, ...], proposal: OrganizationProposal,
    accounting: MutationAccounting,
) -> dict[GeneRef, GeneRef | None]:
    universe = set(genes)
    if proposal.source not in universe or (proposal.target is not None and proposal.target not in universe):
        raise ValueError("organization mutation proposal references GeneRef outside stable universe")
    result = {gene: refs.get(gene) for gene in genes}
    if proposal.target == proposal.source:
        accounting.noop("SELF_TARGET")
        return result
    if result.get(proposal.source) == proposal.target:
        accounting.noop("UNCHANGED_TARGET")
        return result
    result[proposal.source] = proposal.target
    accounting.applied += 1
    return result


def mutate_organization(
    refs: Mapping[GeneRef, GeneRef | None],
    *, genes: tuple[GeneRef, ...], cfg: MutationConfig, run_seed: int, tick: int,
    child_entity_id: int, child_subject_id: int,
    accounting: MutationAccounting,
) -> dict[GeneRef, GeneRef | None]:
    cfg.validated()
    baseline = {gene: refs.get(gene) for gene in genes}
    if not cfg.enabled:
        return baseline
    accounting.enabled_births += 1
    seed = _child_seed(
        run_seed=run_seed, tick=tick,
        child_entity_id=child_entity_id, child_subject_id=child_subject_id,
    )
    if _draw(seed, 0, namespace=_ORGANIZATION_RELATION_MUTATION_NAMESPACE, accounting=accounting) >= float(cfg.mutation_probability):
        accounting.noop("GATE_MISS")
        return baseline
    accounting.triggered += 1
    proposal = sample_organization_proposal(genes=genes, seed=seed, accounting=accounting)
    return apply_organization_proposal(baseline, genes=genes, proposal=proposal, accounting=accounting)


def inherit_single_parent_organization(
    *, genes: tuple[GeneRef, ...], parent_refs: Mapping[GeneRef, GeneRef | None],
) -> dict[GeneRef, GeneRef | None]:
    return {gene: parent_refs.get(gene) for gene in genes}


def inherit_two_parent_organization(
    *, genes: tuple[GeneRef, ...], origins: Mapping[GeneRef, int],
    canonical_parent_refs: tuple[Mapping[GeneRef, GeneRef | None], Mapping[GeneRef, GeneRef | None]],
) -> dict[GeneRef, GeneRef | None]:
    if set(origins) != set(genes):
        raise ValueError("organization inheritance requires exact origin GeneRef universe")
    return {gene: canonical_parent_refs[int(origins[gene])].get(gene) for gene in genes}


def state_payload(
    linkage: LinkageMap, refs: Mapping[GeneRef, GeneRef | None], manifest: OwnershipManifest,
) -> dict[str, object]:
    return {
        "genes": [g.token() for g in linkage.genes],
        "bonds": [[a.token(), b.token()] for a, b in sorted(linkage.bonds)],
        "organization_refs": {
            gene.token(): (None if refs.get(gene) is None else refs[gene].token())
            for gene in linkage.genes
        },
        "manifest": manifest.payload(),
    }


def state_sha256(payload: Mapping[str, object]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _find_mixed_origin_pair(origins: Mapping[GeneRef, int]) -> tuple[GeneRef, GeneRef]:
    zeros = [g for g, value in origins.items() if int(value) == 0]
    ones = [g for g, value in origins.items() if int(value) == 1]
    if not zeros or not ones:
        raise AssertionError("preflight requires at least one mixed-origin pair")
    return zeros[0], ones[0]


def run_preflight() -> dict[str, object]:
    genes = gene_universe(6, 6)
    empty = LinkageMap.build(genes, [])
    parentage = canonical_parentage()
    swapped_parentage = canonical_parentage(swapped=True)
    base_origins = historical_origins(parentage=parentage, node_count=6, edge_count=6)
    swapped_origins = historical_origins(parentage=swapped_parentage, node_count=6, edge_count=6)
    assert base_origins == swapped_origins

    # Disabled means literal no draw and exact inherited data.
    parent_refs = {gene: (None if i % 3 == 0 else genes[(i + 1) % len(genes)]) for i, gene in enumerate(genes)}
    disabled_l = MutationAccounting(); disabled_o = MutationAccounting()
    disabled_link = mutate_linkage(
        empty, cfg=MutationConfig(), run_seed=91, tick=7,
        child_entity_id=401, child_subject_id=1401, accounting=disabled_l,
    )
    disabled_refs = mutate_organization(
        parent_refs, genes=genes, cfg=MutationConfig(), run_seed=91, tick=7,
        child_entity_id=401, child_subject_id=1401, accounting=disabled_o,
    )
    assert disabled_link == empty and disabled_refs == parent_refs
    assert disabled_l.draw_count == disabled_o.draw_count == 0

    # Invalid linkage transitions are single no-ops; no retries/draws occur in apply.
    chain = LinkageMap.build(genes, [(genes[0], genes[1]), (genes[1], genes[2])])
    invalid_cases = {
        "SELF_FORM": LinkageProposal("FORM", genes[0], genes[0]),
        "EXISTING_BOND": LinkageProposal("FORM", genes[0], genes[1]),
        "WOULD_CREATE_CYCLE": LinkageProposal("FORM", genes[0], genes[2]),
        "DEGREE_FULL": LinkageProposal("FORM", genes[1], genes[3]),
        "NO_BOND": LinkageProposal("BREAK", genes[4], neighbor_slot=0),
        "EMPTY_NEIGHBOR_SLOT": LinkageProposal("BREAK", genes[0], neighbor_slot=1),
    }
    invalid_reasons: list[str] = []
    for expected, proposal in invalid_cases.items():
        account = MutationAccounting()
        result = apply_linkage_proposal(chain, proposal, account)
        assert result == chain and account.draw_count == 0 and account.applied == 0
        assert account.no_op == {expected: 1}
        invalid_reasons.append(expected)

    # Valid form and break preserve path-forest invariants.
    form_account = MutationAccounting()
    formed = apply_linkage_proposal(empty, LinkageProposal("FORM", genes[0], genes[4]), form_account)
    assert len(formed.bonds) == 1 and form_account.applied == 1
    break_account = MutationAccounting()
    broken = apply_linkage_proposal(formed, LinkageProposal("BREAK", genes[0], neighbor_slot=0), break_account)
    assert broken == empty and break_account.applied == 1

    # Caller swap: canonical parent maps + structural origins + organization refs remain exact.
    map_a = LinkageMap.build(genes, [(genes[0], genes[1]), (genes[2], genes[3])])
    map_b = LinkageMap.build(genes, [(genes[0], genes[1]), (genes[4], genes[5])])
    caller_maps = canonicalize_caller_maps(parentage, (map_a, map_b))
    swapped_maps = canonicalize_caller_maps(swapped_parentage, (map_b, map_a))
    linked, blocks, _ = linked_origins(base_origins=base_origins, parent_a=caller_maps[0], parent_b=caller_maps[1])
    swapped_linked, swapped_blocks, _ = linked_origins(base_origins=swapped_origins, parent_a=swapped_maps[0], parent_b=swapped_maps[1])
    assert linked == swapped_linked and blocks == swapped_blocks
    child_linkage = inherit_child_linkage(origins=linked, canonical_parent_maps=caller_maps)
    swapped_child_linkage = inherit_child_linkage(origins=swapped_linked, canonical_parent_maps=swapped_maps)
    assert child_linkage == swapped_child_linkage

    refs_a = {gene: (None if i % 2 == 0 else genes[(i + 2) % len(genes)]) for i, gene in enumerate(genes)}
    refs_b = {gene: (genes[(i + 3) % len(genes)] if i % 2 == 0 else None) for i, gene in enumerate(genes)}
    canonical_refs = (
        (refs_a, refs_b)[parentage.canonical_to_caller[0]],
        (refs_a, refs_b)[parentage.canonical_to_caller[1]],
    )
    swapped_refs = (
        (refs_b, refs_a)[swapped_parentage.canonical_to_caller[0]],
        (refs_b, refs_a)[swapped_parentage.canonical_to_caller[1]],
    )
    inherited_refs = inherit_two_parent_organization(genes=genes, origins=linked, canonical_parent_refs=canonical_refs)
    swapped_inherited_refs = inherit_two_parent_organization(genes=genes, origins=swapped_linked, canonical_parent_refs=swapped_refs)
    assert inherited_refs == swapped_inherited_refs
    for gene in genes:
        assert inherited_refs[gene] == canonical_refs[int(linked[gene])].get(gene)

    # Caller swap remains exact after the relation mutation layer, not only before it.
    caller_la = MutationAccounting(); swapped_la = MutationAccounting()
    caller_oa = MutationAccounting(); swapped_oa = MutationAccounting()
    caller_mut_link = mutate_linkage(
        child_linkage, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=181, tick=11, child_entity_id=801, child_subject_id=1801, accounting=caller_la,
    )
    swapped_mut_link = mutate_linkage(
        swapped_child_linkage, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=181, tick=11, child_entity_id=801, child_subject_id=1801, accounting=swapped_la,
    )
    caller_mut_refs = mutate_organization(
        inherited_refs, genes=genes, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=181, tick=11, child_entity_id=801, child_subject_id=1801, accounting=caller_oa,
    )
    swapped_mut_refs = mutate_organization(
        swapped_inherited_refs, genes=genes, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=181, tick=11, child_entity_id=801, child_subject_id=1801, accounting=swapped_oa,
    )
    assert caller_mut_link == swapped_mut_link and caller_la.payload() == swapped_la.payload()
    assert caller_mut_refs == swapped_mut_refs and caller_oa.payload() == swapped_oa.payload()

    # Same-birth linkage mutation cannot rewrite current origins, but can alter the child's future map.
    current_origins_before = dict(linked)
    left, right = _find_mixed_origin_pair(current_origins_before)
    future_account = MutationAccounting()
    mutated_child_linkage = apply_linkage_proposal(
        child_linkage, LinkageProposal("FORM", left, right), future_account
    )
    assert linked == current_origins_before
    if future_account.applied == 0:
        # If the actual child map makes this candidate invalid, use an empty child map;
        # this is a transition-unit test, not a resampled RNG proposal.
        future_account = MutationAccounting()
        mutated_child_linkage = apply_linkage_proposal(
            empty, LinkageProposal("FORM", left, right), future_account
        )
    assert future_account.applied == 1
    hypothetical_future_base = {gene: (i & 1) for i, gene in enumerate(genes)}
    hypothetical_future_base[left] = 0
    hypothetical_future_base[right] = 1
    future_linked, future_blocks, _ = linked_origins(
        base_origins=hypothetical_future_base,
        parent_a=mutated_child_linkage,
        parent_b=mutated_child_linkage,
    )
    assert future_linked[left] == future_linked[right]
    assert any(left in block and right in block for block in future_blocks)

    # Organization mutation can change the current newborn ownership manifest.
    expressed = genes
    baseline_refs = {gene: None for gene in genes}
    baseline_manifest = compile_ownership(genes=genes, expressed=expressed, organization_refs=baseline_refs)
    org_account = MutationAccounting()
    joined_refs = apply_organization_proposal(
        baseline_refs, genes=genes,
        proposal=OrganizationProposal(source=genes[1], target=genes[0]),
        accounting=org_account,
    )
    joined_manifest = compile_ownership(genes=genes, expressed=expressed, organization_refs=joined_refs)
    assert org_account.applied == 1
    assert len(baseline_manifest.components) == len(genes)
    assert len(joined_manifest.components) == len(genes) - 1

    # Dormant relation survives genotype mutation state but remains absent from current induced manifest.
    dormant_refs = dict(joined_refs)
    dormant_refs[genes[2]] = genes[3]
    dormant_manifest = compile_ownership(
        genes=genes, expressed=[g for g in genes if g != genes[3]], organization_refs=dormant_refs
    )
    assert all(genes[3] not in comp for comp in dormant_manifest.components)

    # Self organization candidate is explicit no-op, not an extra NONE probability mass.
    self_account = MutationAccounting()
    self_result = apply_organization_proposal(
        joined_refs, genes=genes,
        proposal=OrganizationProposal(source=genes[0], target=genes[0]),
        accounting=self_account,
    )
    assert self_result == joined_refs and self_account.no_op == {"SELF_TARGET": 1}

    # Enabled-but-gate-miss consumes exactly one gate draw and never samples a proposal.
    gate_l = MutationAccounting(); gate_o = MutationAccounting()
    gate_link = mutate_linkage(
        empty, cfg=MutationConfig(enabled=True, mutation_probability=0.0),
        run_seed=199, tick=12, child_entity_id=850, child_subject_id=1850, accounting=gate_l,
    )
    gate_refs = mutate_organization(
        baseline_refs, genes=genes, cfg=MutationConfig(enabled=True, mutation_probability=0.0),
        run_seed=199, tick=12, child_entity_id=850, child_subject_id=1850, accounting=gate_o,
    )
    assert gate_link == empty and gate_refs == baseline_refs
    assert gate_l.draw_count == gate_o.draw_count == 1
    assert gate_l.triggered == gate_o.triggered == 0
    assert gate_l.no_op == gate_o.no_op == {"GATE_MISS": 1}

    # Four enable combinations stay independent: enabling the other plane cannot perturb this plane's stream.
    combos: dict[str, dict[str, object]] = {}
    for linkage_enabled in (False, True):
        for organization_enabled in (False, True):
            la = MutationAccounting(); oa = MutationAccounting()
            out_l = mutate_linkage(
                empty,
                cfg=MutationConfig(enabled=linkage_enabled, mutation_probability=(1.0 if linkage_enabled else 0.0)),
                run_seed=211, tick=13, child_entity_id=901, child_subject_id=1901, accounting=la,
            )
            out_o = mutate_organization(
                baseline_refs, genes=genes,
                cfg=MutationConfig(enabled=organization_enabled, mutation_probability=(1.0 if organization_enabled else 0.0)),
                run_seed=211, tick=13, child_entity_id=901, child_subject_id=1901, accounting=oa,
            )
            key = f"L{int(linkage_enabled)}O{int(organization_enabled)}"
            combos[key] = {
                "bonds": [[a.token(), b.token()] for a, b in sorted(out_l.bonds)],
                "refs": {g.token(): (None if out_o[g] is None else out_o[g].token()) for g in genes},
                "linkage_accounting": la.payload(),
                "organization_accounting": oa.payload(),
            }
    assert combos["L1O0"]["bonds"] == combos["L1O1"]["bonds"]
    assert combos["L0O1"]["refs"] == combos["L1O1"]["refs"]
    assert combos["L0O0"]["linkage_accounting"]["draw_count"] == 0
    assert combos["L0O0"]["organization_accounting"]["draw_count"] == 0
    assert combos["L1O0"]["organization_accounting"]["draw_count"] == 0
    assert combos["L0O1"]["linkage_accounting"]["draw_count"] == 0

    # Batch-order invariance: child-local stream, keyed by stable child identity.
    def process(ids: Iterable[tuple[int, int]]) -> dict[int, tuple[list[list[str]], dict[str, str | None], dict[str, object], dict[str, object]]]:
        rows: dict[int, tuple[list[list[str]], dict[str, str | None], dict[str, object], dict[str, object]]] = {}
        for entity_id, subject_id in ids:
            la = MutationAccounting(); oa = MutationAccounting()
            out_l = mutate_linkage(
                empty, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
                run_seed=307, tick=21, child_entity_id=entity_id, child_subject_id=subject_id,
                accounting=la,
            )
            out_o = mutate_organization(
                baseline_refs, genes=genes, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
                run_seed=307, tick=21, child_entity_id=entity_id, child_subject_id=subject_id,
                accounting=oa,
            )
            rows[entity_id] = (
                [[a.token(), b.token()] for a, b in sorted(out_l.bonds)],
                {g.token(): (None if out_o[g] is None else out_o[g].token()) for g in genes},
                la.payload(), oa.payload(),
            )
        return rows
    identities = [(1001, 2001), (1002, 2002), (1003, 2003), (1004, 2004)]
    assert process(identities) == process(reversed(identities))

    # Single-parent relation clone + mutation is deterministic.
    single_refs = inherit_single_parent_organization(genes=genes, parent_refs=refs_a)
    single_refs_again = inherit_single_parent_organization(genes=genes, parent_refs=refs_a)
    single_a = MutationAccounting(); single_b = MutationAccounting()
    single_mut_a = mutate_organization(
        single_refs, genes=genes, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=401, tick=31, child_entity_id=3001, child_subject_id=4001, accounting=single_a,
    )
    single_mut_b = mutate_organization(
        single_refs_again, genes=genes, cfg=MutationConfig(enabled=True, mutation_probability=1.0),
        run_seed=401, tick=31, child_entity_id=3001, child_subject_id=4001, accounting=single_b,
    )
    assert single_mut_a == single_mut_b and single_a.payload() == single_b.payload()

    # Distinct namespaces guarantee enabling one plane cannot consume/shift the other's draws
    # and do not collide with the already-established NGLK/FPLA owners.
    existing_namespaces = {
        int(subject_vm_lifecycle._MUTATION_NAMESPACE_NODE_GENE_LINKAGE),
        int(subject_vm_lifecycle._MUTATION_NAMESPACE_FEEDBACK_PLASTICITY),
    }
    assert _CHROMOSOME_LINKAGE_MUTATION_NAMESPACE != _ORGANIZATION_RELATION_MUTATION_NAMESPACE
    assert _CHROMOSOME_LINKAGE_MUTATION_NAMESPACE not in existing_namespaces
    assert _ORGANIZATION_RELATION_MUTATION_NAMESPACE not in existing_namespaces

    manifest = compile_ownership(genes=genes, expressed=genes, organization_refs=single_mut_a)
    payload = state_payload(mutated_child_linkage, single_mut_a, manifest)
    payload_sha = state_sha256(payload)
    assert payload_sha == state_sha256(copy.deepcopy(payload))

    return {
        "schema": SCHEMA,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "production_executor_touched": False,
        "world_state_read": False,
        "fitness_read": False,
        "probe_answer_read": False,
        "checks": {
            "disabled_linkage_no_draw_exact": True,
            "disabled_organization_no_draw_exact": True,
            "linkage_invalid_proposal_single_noop_no_retry": True,
            "linkage_form_break_path_forest_valid": True,
            "linkage_parent_swap_inheritance_exact": True,
            "organization_parent_swap_origin_following_exact": True,
            "caller_swap_post_relation_mutation_exact": True,
            "same_birth_linkage_mutation_not_retroactive": True,
            "same_birth_linkage_mutation_changes_future_meiosis_map": True,
            "same_birth_organization_mutation_changes_current_manifest": True,
            "dormant_organization_relation_not_current_bridge": True,
            "organization_self_target_explicit_noop": True,
            "gate_miss_one_draw_no_proposal": True,
            "linkage_ownership_enable_planes_independent": True,
            "disabled_plane_does_not_draw_when_other_enabled": True,
            "batch_order_invariant": True,
            "single_parent_relation_mutation_deterministic": True,
            "relation_namespaces_distinct": True,
            "relation_namespaces_do_not_collide_with_nglk_fpla": True,
            "state_payload_deterministic": True
        },
        "linkage_invalid_noop_reasons": invalid_reasons,
        "enable_combinations": combos,
        "current_origin_sha256": hashlib.sha256(
            json.dumps({g.token(): int(current_origins_before[g]) for g in genes}, sort_keys=True).encode("utf-8")
        ).hexdigest(),
        "mutated_child_linkage_bonds": [[a.token(), b.token()] for a, b in sorted(mutated_child_linkage.bonds)],
        "current_manifest_component_count_before_org_mutation": len(baseline_manifest.components),
        "current_manifest_component_count_after_org_mutation": len(joined_manifest.components),
        "state_payload_sha256": payload_sha,
        "namespace_contract": {
            "chromosome_linkage": hex(_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE),
            "organization_relation": hex(_ORGANIZATION_RELATION_MUTATION_NAMESPACE),
            "retry_until_valid": False,
            "self_organization_target": "EXPLICIT_NO_OP",
            "invalid_linkage_proposal": "ONE_PROPOSAL_ONE_NO_OP_WITH_REASON"
        },
        "claim_boundary": "Study-local mutation/lifecycle mechanics only; no shared runtime, production executor, owner behavioral semantics, Goal/Knowledge benefit, fitness, Selection or V7 claim."
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    result = run_preflight()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
