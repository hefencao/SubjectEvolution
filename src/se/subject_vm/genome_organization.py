"""Role-neutral heritable organization relations for SubjectVM fixed loci.

The authoritative state in this module is genotype-sidecar data, not graph
phenotype state.  C1 chromosome linkage changes parental-origin covariance at
birth; O1 organization relations compile deterministic, lifetime-immutable
owner metadata over the final expressed graph.  Owner handles are local derived
identities and never replace stable node/edge locus identity.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping
import copy
import hashlib

import numpy as np

from se.evolution.recombination import CanonicalTwoParentage
from .config import SubjectVMGenomeOrganizationConfig
from .storage import SubjectVMStorage


GENOME_ORGANIZATION_SNAPSHOT_SCHEMA = "se-subject-vm-genome-organization-v1"
_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE = 0x43484C4B  # "CHLK"
_ORGANIZATION_RELATION_MUTATION_NAMESPACE = 0x4F52474E  # "ORGN"
_GENOME_ORGANIZATION_MUTATION_NAMESPACE = 0x47454E4F524731  # "GENORG1"
_MASK64 = (1 << 64) - 1


def _mix64(value: int) -> int:
    value = (int(value) + 0x9E3779B97F4A7C15) & _MASK64
    value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & _MASK64
    return (value ^ (value >> 31)) & _MASK64


def _child_seed(*, run_seed: int, tick: int, entity_id: int, subject_id: int) -> int:
    if int(entity_id) <= 0 or int(subject_id) <= 0:
        raise ValueError("genome organization mutation requires stable positive child identity")
    return _mix64(
        int(run_seed)
        ^ _mix64(int(tick) << 1)
        ^ _mix64(int(entity_id))
        ^ _mix64(int(subject_id) << 2)
        ^ _mix64(_GENOME_ORGANIZATION_MUTATION_NAMESPACE)
    )


@dataclass
class RelationMutationAccounting:
    enabled_births: int = 0
    draw_count: int = 0
    triggered: int = 0
    applied: int = 0
    no_op: dict[str, int] = field(default_factory=dict)

    def record_noop(self, reason: str) -> None:
        key = str(reason)
        self.no_op[key] = int(self.no_op.get(key, 0)) + 1

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "enabled_births": int(self.enabled_births),
            "draw_count": int(self.draw_count),
            "triggered": int(self.triggered),
            "applied": int(self.applied),
            "no_op": {str(k): int(v) for k, v in sorted(self.no_op.items())},
        }

    @classmethod
    def from_snapshot(cls, payload: Mapping[str, Any] | None) -> "RelationMutationAccounting":
        raw = payload or {}
        no_op_raw = raw.get("no_op", {})
        if not isinstance(no_op_raw, Mapping):
            raise ValueError("genome organization mutation accounting no_op must be an object")
        return cls(
            enabled_births=int(raw.get("enabled_births", 0)),
            draw_count=int(raw.get("draw_count", 0)),
            triggered=int(raw.get("triggered", 0)),
            applied=int(raw.get("applied", 0)),
            no_op={str(k): int(v) for k, v in no_op_raw.items()},
        )


def _draw(seed: int, ordinal: int, *, namespace: int, accounting: RelationMutationAccounting) -> float:
    accounting.draw_count += 1
    word = _mix64(int(seed) ^ _mix64(int(namespace)) ^ _mix64(int(ordinal) + 1))
    return float((word >> 11) * (1.0 / (1 << 53)))


def _index(draw: float, count: int) -> int:
    if int(count) <= 0:
        raise ValueError("genome organization categorical count must be positive")
    return int(float(draw) * int(count)) % int(count)


@dataclass(frozen=True)
class GenomeOwnershipPlan:
    """Derived owner metadata for one occupied row.

    Component membership is stable within one compiled phenotype.  Dense
    handles are deliberately local and must not be compared across births.
    """

    gene_count: int
    node_count: int
    edge_count: int
    expressed_codes: tuple[int, ...]
    components: tuple[tuple[int, ...], ...]
    component_ids: tuple[str, ...]
    handle_by_code: np.ndarray
    node_owner_handle: np.ndarray
    edge_owner_handle: np.ndarray
    node_worklists: tuple[tuple[int, ...], ...]
    edge_worklists: tuple[tuple[int, ...], ...]

    def canonical_node_order(self, candidates: Iterable[int]) -> np.ndarray:
        wanted = {int(v) for v in candidates}
        scheduled: list[int] = []
        for bucket in self.node_worklists:
            scheduled.extend(node for node in bucket if int(node) in wanted)
        if len(scheduled) != len(wanted) or set(scheduled) != wanted:
            raise ValueError("owner plan does not cover the requested node set exactly")
        return np.asarray(sorted(scheduled), dtype=np.int32)

    def canonical_edge_order(self, candidates: Iterable[int]) -> np.ndarray:
        wanted = {int(v) for v in candidates}
        scheduled: list[int] = []
        for bucket in self.edge_worklists:
            scheduled.extend(edge for edge in bucket if int(edge) in wanted)
        if len(scheduled) != len(wanted) or set(scheduled) != wanted:
            raise ValueError("owner plan does not cover the requested edge set exactly")
        return np.asarray(sorted(scheduled), dtype=np.int32)


@dataclass(frozen=True)
class GenomeOrganizationOriginPlan:
    node_origin_parent_index: np.ndarray
    edge_origin_parent_index: np.ndarray
    shared_component_count: int
    origin_override_count: int


class SubjectVMGenomeOrganization:
    """Fixed-capacity authoritative genotype relations plus derived owner plans."""

    def __init__(
        self,
        cfg: SubjectVMGenomeOrganizationConfig,
        *,
        entity_capacity: int,
        node_capacity: int,
        edge_capacity: int,
        linkage_accounting: RelationMutationAccounting | None = None,
        ownership_accounting: RelationMutationAccounting | None = None,
    ) -> None:
        if not cfg.enabled:
            raise ValueError("GenomeOrganization sidecar cannot be allocated while disabled")
        self.cfg = cfg
        self.entity_capacity = int(entity_capacity)
        self.node_capacity = int(node_capacity)
        self.edge_capacity = int(edge_capacity)
        self.gene_count = self.node_capacity + self.edge_capacity
        if self.entity_capacity <= 0 or self.gene_count <= 0:
            raise ValueError("GenomeOrganization requires positive entity and gene capacity")
        shape = (self.entity_capacity, self.gene_count)
        self.link_neighbor_a = np.zeros(shape, dtype=np.uint32)
        self.link_neighbor_b = np.zeros(shape, dtype=np.uint32)
        self.organization_ref = np.zeros(shape, dtype=np.uint32)
        self.linkage_accounting = linkage_accounting or RelationMutationAccounting()
        self.ownership_accounting = ownership_accounting or RelationMutationAccounting()
        self._plans: list[GenomeOwnershipPlan | None] = [None] * self.entity_capacity

    @staticmethod
    def gene_code_for_node(node_index: int) -> int:
        value = int(node_index)
        if value < 0:
            raise ValueError("node index cannot be negative")
        return value + 1

    def gene_code_for_edge(self, edge_index: int) -> int:
        value = int(edge_index)
        if value < 0:
            raise ValueError("edge index cannot be negative")
        return self.node_capacity + value + 1

    def decode_gene_code(self, code: int) -> tuple[str, int] | None:
        value = int(code)
        if value == 0:
            return None
        if 1 <= value <= self.node_capacity:
            return ("node", value - 1)
        if self.node_capacity < value <= self.gene_count:
            return ("edge", value - self.node_capacity - 1)
        raise ValueError("GeneRefCode is outside the config-scoped stable universe")

    def _rows(self, rows: np.ndarray | Iterable[int]) -> np.ndarray:
        result = np.asarray(list(rows) if not isinstance(rows, np.ndarray) else rows, dtype=np.int32)
        if result.ndim != 1:
            raise ValueError("GenomeOrganization rows must be one-dimensional")
        if np.any(result < 0) or np.any(result >= self.entity_capacity):
            raise ValueError("GenomeOrganization row is outside entity capacity")
        if np.unique(result).size != result.size:
            raise ValueError("GenomeOrganization rows must be unique")
        return result

    def initialize_rows(self, rows: np.ndarray, storage: SubjectVMStorage) -> None:
        normalized = self._rows(rows)
        self.link_neighbor_a[normalized] = 0
        self.link_neighbor_b[normalized] = 0
        self.organization_ref[normalized] = 0
        self.rebuild_plans(normalized, storage)

    def clear_rows(self, rows: np.ndarray) -> None:
        normalized = self._rows(rows)
        self.link_neighbor_a[normalized] = 0
        self.link_neighbor_b[normalized] = 0
        self.organization_ref[normalized] = 0
        for row in normalized.tolist():
            self._plans[int(row)] = None

    def move_rows(
        self, source_rows: np.ndarray, destination_rows: np.ndarray, storage: SubjectVMStorage
    ) -> None:
        source = self._rows(source_rows)
        destination = self._rows(destination_rows)
        if source.shape != destination.shape:
            raise ValueError("GenomeOrganization compaction row arrays must match")
        if np.intersect1d(source, destination).size:
            raise ValueError("GenomeOrganization compaction source/destination rows must differ")
        self.link_neighbor_a[destination] = self.link_neighbor_a[source]
        self.link_neighbor_b[destination] = self.link_neighbor_b[source]
        self.organization_ref[destination] = self.organization_ref[source]
        self.clear_rows(source)
        self.rebuild_plans(destination, storage)

    def inherit_single_parent(self, parent_rows: np.ndarray, child_rows: np.ndarray) -> None:
        parents = self._rows(parent_rows)
        children = self._rows(child_rows)
        if parents.shape != children.shape:
            raise ValueError("GenomeOrganization parent and child rows must match")
        self.link_neighbor_a[children] = self.link_neighbor_a[parents]
        self.link_neighbor_b[children] = self.link_neighbor_b[parents]
        self.organization_ref[children] = self.organization_ref[parents]
        for row in children.tolist():
            self._plans[int(row)] = None

    def _bonds(self, row: int) -> frozenset[tuple[int, int]]:
        r = int(row)
        bonds: set[tuple[int, int]] = set()
        for index in range(self.gene_count):
            source = index + 1
            for target in (int(self.link_neighbor_a[r, index]), int(self.link_neighbor_b[r, index])):
                if target:
                    bonds.add((min(source, target), max(source, target)))
        return frozenset(bonds)

    @staticmethod
    def _components_from_bonds(gene_count: int, bonds: Iterable[tuple[int, int]]) -> tuple[tuple[int, ...], ...]:
        parent = list(range(int(gene_count) + 1))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)

        for a, b in bonds:
            union(int(a), int(b))
        grouped: dict[int, list[int]] = {}
        for code in range(1, int(gene_count) + 1):
            grouped.setdefault(find(code), []).append(code)
        return tuple(sorted((tuple(v) for v in grouped.values()), key=lambda x: x))

    def linked_origin_plan(
        self,
        *,
        parent_a_row: int,
        parent_b_row: int,
        parentage: CanonicalTwoParentage,
        node_origin_parent_index: np.ndarray,
        edge_origin_parent_index: np.ndarray,
    ) -> GenomeOrganizationOriginPlan:
        node = np.asarray(node_origin_parent_index, dtype=np.uint8).copy()
        edge = np.asarray(edge_origin_parent_index, dtype=np.uint8).copy()
        if node.shape != (self.node_capacity,) or edge.shape != (self.edge_capacity,):
            raise ValueError("GenomeOrganization origin masks do not match fixed-locus capacity")
        if np.any(node > 1) or np.any(edge > 1):
            raise ValueError("GenomeOrganization origin masks must contain canonical parent indices")
        if not self.cfg.linkage.enabled:
            return GenomeOrganizationOriginPlan(node, edge, 0, 0)
        caller_rows = (int(parent_a_row), int(parent_b_row))
        canonical_rows = (
            caller_rows[parentage.canonical_to_caller[0]],
            caller_rows[parentage.canonical_to_caller[1]],
        )
        shared = self._bonds(canonical_rows[0]) & self._bonds(canonical_rows[1])
        components = self._components_from_bonds(self.gene_count, shared)
        all_origins = np.concatenate([node, edge]).astype(np.uint8, copy=True)
        overrides = 0
        shared_components = 0
        for component in components:
            if len(component) <= 1:
                continue
            shared_components += 1
            anchor = int(all_origins[min(component) - 1])
            for code in component:
                idx = int(code) - 1
                if int(all_origins[idx]) != anchor:
                    overrides += 1
                all_origins[idx] = np.uint8(anchor)
        return GenomeOrganizationOriginPlan(
            all_origins[: self.node_capacity].copy(),
            all_origins[self.node_capacity :].copy(),
            shared_components,
            overrides,
        )

    def inherit_recombined(
        self,
        *,
        parent_a_row: int,
        parent_b_row: int,
        child_row: int,
        parentage: CanonicalTwoParentage,
        node_origin_parent_index: np.ndarray,
        edge_origin_parent_index: np.ndarray,
    ) -> None:
        child = int(child_row)
        if child < 0 or child >= self.entity_capacity:
            raise ValueError("GenomeOrganization child row is outside entity capacity")
        caller_rows = (int(parent_a_row), int(parent_b_row))
        canonical_rows = (
            caller_rows[parentage.canonical_to_caller[0]],
            caller_rows[parentage.canonical_to_caller[1]],
        )
        origins = np.concatenate(
            [
                np.asarray(node_origin_parent_index, dtype=np.uint8),
                np.asarray(edge_origin_parent_index, dtype=np.uint8),
            ]
        )
        if origins.shape != (self.gene_count,) or np.any(origins > 1):
            raise ValueError("GenomeOrganization recombinant origins are invalid")

        # O1 relation is an allele of its source GeneRef and follows that locus's
        # final parental origin.  The referenced target remains a stable GeneRefCode.
        for idx in range(self.gene_count):
            parent_row = canonical_rows[int(origins[idx])]
            self.organization_ref[child, idx] = self.organization_ref[parent_row, idx]

        # C1 child bonds survive only when one contributing parent owned the bond
        # and both endpoint alleles came from that same canonical parent.
        child_bonds: set[tuple[int, int]] = set()
        if self.cfg.linkage.enabled:
            for parent_index, parent_row in enumerate(canonical_rows):
                for a, b in self._bonds(parent_row):
                    if int(origins[a - 1]) == parent_index and int(origins[b - 1]) == parent_index:
                        child_bonds.add((a, b))
        self._write_bonds(child, child_bonds)
        self._plans[child] = None

    def _write_bonds(self, row: int, bonds: Iterable[tuple[int, int]]) -> None:
        neighbors: list[list[int]] = [[] for _ in range(self.gene_count)]
        for raw_a, raw_b in bonds:
            a, b = int(raw_a), int(raw_b)
            if not (1 <= a <= self.gene_count and 1 <= b <= self.gene_count) or a == b:
                raise ValueError("GenomeOrganization linkage bond has invalid GeneRefCode")
            if b not in neighbors[a - 1]:
                neighbors[a - 1].append(b)
            if a not in neighbors[b - 1]:
                neighbors[b - 1].append(a)
        for values in neighbors:
            if len(values) > 2:
                raise ValueError("GenomeOrganization linkage degree exceeds two")
            values.sort()
        self.link_neighbor_a[int(row)] = np.asarray(
            [values[0] if values else 0 for values in neighbors], dtype=np.uint32
        )
        self.link_neighbor_b[int(row)] = np.asarray(
            [values[1] if len(values) > 1 else 0 for values in neighbors], dtype=np.uint32
        )
        self._validate_linkage_row(int(row))

    def _validate_linkage_row(self, row: int) -> None:
        adjacency: dict[int, set[int]] = {code: set() for code in range(1, self.gene_count + 1)}
        for idx in range(self.gene_count):
            source = idx + 1
            a = int(self.link_neighbor_a[row, idx])
            b = int(self.link_neighbor_b[row, idx])
            if a and b and not a < b:
                raise ValueError("GenomeOrganization linkage neighbor slots must be canonical sorted")
            for target in (a, b):
                if target == 0:
                    continue
                if not 1 <= target <= self.gene_count or target == source:
                    raise ValueError("GenomeOrganization linkage target is invalid")
                adjacency[source].add(target)
        for source, targets in adjacency.items():
            if len(targets) > 2:
                raise ValueError("GenomeOrganization linkage degree exceeds two")
            for target in targets:
                if source not in adjacency[target]:
                    raise ValueError("GenomeOrganization linkage must be symmetric")
        seen: set[int] = set()
        for start in adjacency:
            if start in seen:
                continue
            stack: list[tuple[int, int]] = [(start, 0)]
            while stack:
                node, previous = stack.pop()
                if node in seen:
                    raise ValueError("GenomeOrganization linkage must be acyclic")
                seen.add(node)
                for target in adjacency[node]:
                    if target != previous:
                        stack.append((target, node))

    def _linkage_proposal(self, row: int, seed: int) -> tuple[str, int, int | None, int | None]:
        acc = self.linkage_accounting
        kind = "FORM" if _draw(seed, 1, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=acc) < 0.5 else "BREAK"
        source = _index(_draw(seed, 2, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=acc), self.gene_count) + 1
        choice = _index(_draw(seed, 3, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=acc), self.gene_count)
        if kind == "FORM":
            return kind, source, choice + 1, None
        return kind, source, None, choice % 2

    def _apply_linkage_proposal(
        self, row: int, proposal: tuple[str, int, int | None, int | None]
    ) -> None:
        kind, source, target, slot = proposal
        acc = self.linkage_accounting
        bonds = set(self._bonds(row))
        if kind == "FORM":
            assert target is not None
            if source == target:
                acc.record_noop("SELF_FORM"); return
            candidate = (min(source, target), max(source, target))
            if candidate in bonds:
                acc.record_noop("EXISTING_BOND"); return
            trial = set(bonds); trial.add(candidate)
            try:
                self._write_bonds(row, trial)
            except ValueError as exc:
                self._write_bonds(row, bonds)
                text = str(exc)
                acc.record_noop("DEGREE_FULL" if "degree" in text else "WOULD_CREATE_CYCLE" if "acyclic" in text else "INVALID_FORM")
                return
            acc.applied += 1; return
        if kind == "BREAK":
            assert slot is not None
            neighbors = [int(self.link_neighbor_a[row, source - 1]), int(self.link_neighbor_b[row, source - 1])]
            target = neighbors[int(slot)]
            if target == 0:
                acc.record_noop("EMPTY_NEIGHBOR_SLOT" if any(neighbors) else "NO_BOND"); return
            bonds.remove((min(source, target), max(source, target)))
            self._write_bonds(row, bonds)
            acc.applied += 1; return
        acc.record_noop("UNKNOWN_KIND")

    def _mutate_linkage_row(self, row: int, *, seed: int) -> None:
        plane = self.cfg.linkage
        if not plane.enabled or not plane.mutation.enabled:
            return
        acc = self.linkage_accounting
        acc.enabled_births += 1
        if _draw(seed, 0, namespace=_CHROMOSOME_LINKAGE_MUTATION_NAMESPACE, accounting=acc) >= float(plane.mutation.mutation_probability):
            acc.record_noop("GATE_MISS"); return
        acc.triggered += 1
        self._apply_linkage_proposal(row, self._linkage_proposal(row, seed))

    def _mutate_ownership_row(self, row: int, *, seed: int) -> None:
        plane = self.cfg.ownership
        if not plane.enabled or not plane.mutation.enabled:
            return
        acc = self.ownership_accounting
        acc.enabled_births += 1
        if _draw(seed, 0, namespace=_ORGANIZATION_RELATION_MUTATION_NAMESPACE, accounting=acc) >= float(plane.mutation.mutation_probability):
            acc.record_noop("GATE_MISS"); return
        acc.triggered += 1
        source_idx = _index(_draw(seed, 1, namespace=_ORGANIZATION_RELATION_MUTATION_NAMESPACE, accounting=acc), self.gene_count)
        target_index = _index(_draw(seed, 2, namespace=_ORGANIZATION_RELATION_MUTATION_NAMESPACE, accounting=acc), self.gene_count + 1)
        target = 0 if target_index == self.gene_count else target_index + 1
        if target == source_idx + 1:
            acc.record_noop("SELF_TARGET"); return
        self.organization_ref[row, source_idx] = np.uint32(target)
        acc.applied += 1

    def mutate_birth_rows(
        self,
        rows: np.ndarray,
        *,
        run_seed: int,
        tick: int,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> None:
        normalized = self._rows(rows)
        for row in normalized.tolist():
            seed = _child_seed(
                run_seed=int(run_seed), tick=int(tick),
                entity_id=int(entity_ids[row]), subject_id=int(subject_ids[row]),
            )
            self._mutate_linkage_row(int(row), seed=seed)
            self._mutate_ownership_row(int(row), seed=seed)
            self._plans[int(row)] = None

    def _compile_plan(self, row: int, storage: SubjectVMStorage) -> GenomeOwnershipPlan:
        expressed_codes: list[int] = []
        for node in np.flatnonzero(storage.node_expressed[row]).tolist():
            expressed_codes.append(self.gene_code_for_node(int(node)))
        for edge in np.flatnonzero(storage.edge_expressed[row]).tolist():
            expressed_codes.append(self.gene_code_for_edge(int(edge)))
        expressed = tuple(sorted(expressed_codes))
        active = set(expressed)
        parent = {code: code for code in expressed}

        def find(code: int) -> int:
            while parent[code] != code:
                parent[code] = parent[parent[code]]
                code = parent[code]
            return code

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)

        for source in expressed:
            target = int(self.organization_ref[row, source - 1])
            if target == 0 or target == source or target not in active:
                continue
            union(source, target)
        grouped: dict[int, list[int]] = {}
        for code in expressed:
            grouped.setdefault(find(code), []).append(code)
        components = tuple(sorted((tuple(sorted(v)) for v in grouped.values()), key=lambda x: x))
        component_ids = tuple(
            hashlib.sha256("|".join(str(code) for code in comp).encode("ascii")).hexdigest()
            for comp in components
        )
        handle_by_code = np.full(self.gene_count + 1, -1, dtype=np.int32)
        node_handle = np.full(self.node_capacity, -1, dtype=np.int32)
        edge_handle = np.full(self.edge_capacity, -1, dtype=np.int32)
        node_work: list[list[int]] = [[] for _ in components]
        edge_work: list[list[int]] = [[] for _ in components]
        for handle, component in enumerate(components):
            for code in component:
                handle_by_code[code] = np.int32(handle)
                decoded = self.decode_gene_code(code)
                assert decoded is not None
                kind, index = decoded
                if kind == "node":
                    node_handle[index] = np.int32(handle); node_work[handle].append(index)
                else:
                    edge_handle[index] = np.int32(handle); edge_work[handle].append(index)
        return GenomeOwnershipPlan(
            gene_count=self.gene_count, node_count=self.node_capacity, edge_count=self.edge_capacity,
            expressed_codes=expressed, components=components, component_ids=component_ids,
            handle_by_code=handle_by_code, node_owner_handle=node_handle, edge_owner_handle=edge_handle,
            node_worklists=tuple(tuple(sorted(v)) for v in node_work),
            edge_worklists=tuple(tuple(sorted(v)) for v in edge_work),
        )

    def rebuild_plans(self, rows: np.ndarray, storage: SubjectVMStorage) -> None:
        normalized = self._rows(rows)
        for row in normalized.tolist():
            self._plans[int(row)] = self._compile_plan(int(row), storage) if bool(storage.occupied[int(row)]) else None

    def plan_for_row(self, row: int) -> GenomeOwnershipPlan:
        value = self._plans[int(row)]
        if value is None:
            raise ValueError("GenomeOrganization owner plan is unavailable for row")
        return value

    def validate_against_storage(self, storage: SubjectVMStorage) -> None:
        if (
            storage.entity_capacity != self.entity_capacity
            or storage.node_capacity != self.node_capacity
            or storage.edge_capacity != self.edge_capacity
        ):
            raise ValueError("GenomeOrganization capacity differs from SubjectVM storage")
        for row in range(self.entity_capacity):
            active = bool(storage.occupied[row])
            nonzero = bool(
                np.any(self.link_neighbor_a[row])
                or np.any(self.link_neighbor_b[row])
                or np.any(self.organization_ref[row])
            )
            if not active:
                if nonzero:
                    raise ValueError("inactive SubjectVM row retains GenomeOrganization genotype")
                if self._plans[row] is not None:
                    raise ValueError("inactive SubjectVM row retains GenomeOrganization owner plan")
                continue
            self._validate_linkage_row(row)
            refs = self.organization_ref[row]
            if np.any(refs > np.uint32(self.gene_count)):
                raise ValueError("GenomeOrganization organization_ref is outside GeneRef universe")
            expected = self._compile_plan(row, storage)
            actual = self._plans[row]
            if actual is None or actual.components != expected.components or not np.array_equal(actual.handle_by_code, expected.handle_by_code):
                raise ValueError("GenomeOrganization derived owner plan is stale")

    def diagnostics(self) -> dict[str, Any]:
        active_plans = [plan for plan in self._plans if plan is not None]
        return {
            "schema": GENOME_ORGANIZATION_SNAPSHOT_SCHEMA,
            "gene_count": int(self.gene_count),
            "node_capacity": int(self.node_capacity),
            "edge_capacity": int(self.edge_capacity),
            "active_row_count": len(active_plans),
            "linkage_bond_count": int(
                sum(len(self._bonds(row)) for row, plan in enumerate(self._plans) if plan is not None)
            ),
            "owner_component_count": int(sum(len(plan.components) for plan in active_plans)),
            "linkage_accounting": self.linkage_accounting.snapshot_state(),
            "ownership_accounting": self.ownership_accounting.snapshot_state(),
            "derived_manifest_checkpointed": False,
            "dense_owner_handle_cross_generation_identity": False,
        }

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": GENOME_ORGANIZATION_SNAPSHOT_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "node_capacity": self.node_capacity,
            "edge_capacity": self.edge_capacity,
            "arrays": {
                "link_neighbor_a": self.link_neighbor_a.copy(),
                "link_neighbor_b": self.link_neighbor_b.copy(),
                "organization_ref": self.organization_ref.copy(),
            },
            "linkage_accounting": self.linkage_accounting.snapshot_state(),
            "ownership_accounting": self.ownership_accounting.snapshot_state(),
        }

    @classmethod
    def from_snapshot(
        cls,
        cfg: SubjectVMGenomeOrganizationConfig,
        *,
        entity_capacity: int,
        node_capacity: int,
        edge_capacity: int,
        payload: Mapping[str, Any],
        storage: SubjectVMStorage,
    ) -> "SubjectVMGenomeOrganization":
        if payload.get("schema") != GENOME_ORGANIZATION_SNAPSHOT_SCHEMA:
            raise ValueError("unsupported GenomeOrganization snapshot schema")
        expected = (int(entity_capacity), int(node_capacity), int(edge_capacity))
        actual = (
            int(payload.get("entity_capacity", -1)),
            int(payload.get("node_capacity", -1)),
            int(payload.get("edge_capacity", -1)),
        )
        if actual != expected:
            raise ValueError("GenomeOrganization snapshot capacity mismatch")
        result = cls(
            cfg,
            entity_capacity=entity_capacity,
            node_capacity=node_capacity,
            edge_capacity=edge_capacity,
            linkage_accounting=RelationMutationAccounting.from_snapshot(payload.get("linkage_accounting")),
            ownership_accounting=RelationMutationAccounting.from_snapshot(payload.get("ownership_accounting")),
        )
        arrays = payload.get("arrays")
        if not isinstance(arrays, Mapping):
            raise ValueError("GenomeOrganization snapshot arrays are missing")
        for name in ("link_neighbor_a", "link_neighbor_b", "organization_ref"):
            expected_array = getattr(result, name)
            if name not in arrays:
                raise ValueError(f"GenomeOrganization snapshot is missing {name}")
            restored = np.asarray(arrays[name], dtype=np.uint32)
            if restored.shape != expected_array.shape:
                raise ValueError(f"GenomeOrganization snapshot shape mismatch for {name}")
            setattr(result, name, restored.copy())
        occupied = np.flatnonzero(storage.occupied).astype(np.int32)
        result.rebuild_plans(occupied, storage)
        result.validate_against_storage(storage)
        return result

    def clone(self, *, storage: SubjectVMStorage) -> "SubjectVMGenomeOrganization":
        return type(self).from_snapshot(
            self.cfg,
            entity_capacity=self.entity_capacity,
            node_capacity=self.node_capacity,
            edge_capacity=self.edge_capacity,
            payload=copy.deepcopy(self.snapshot_state()),
            storage=storage,
        )


__all__ = [
    "GENOME_ORGANIZATION_SNAPSHOT_SCHEMA",
    "GenomeOrganizationOriginPlan",
    "GenomeOwnershipPlan",
    "RelationMutationAccounting",
    "SubjectVMGenomeOrganization",
]
