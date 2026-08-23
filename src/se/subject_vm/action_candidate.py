"""Pre-mask action candidates and objective residual evaluation (R3).

The candidate ABI stores only addresses, coordinates and provenance: Action
identity, R2 entity reference slots, bounded Objective-Fact argument
coordinates and cognition-ordinal provenance.  Evaluation is pure arithmetic
over caller-supplied objective supply/demand facts; it never ranks
candidates, never interprets signs as value, and never writes runtime state.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

SUBJECT_VM_ACTION_CANDIDATE_SCHEMA = "se-subject-vm-action-candidate-v1"


@dataclass(frozen=True)
class SubjectVMActionCandidateBatch:
    """Row-aligned parameterized intents awaiting pre-mask evaluation."""

    schema: str
    rows: np.ndarray
    action_ids: np.ndarray
    entity_reference_slots: np.ndarray
    argument_coordinates: np.ndarray
    cognition_ordinals: np.ndarray
    # Stable target identity is a structural sidecar.  ``None`` keeps legacy
    # study fixtures source-compatible, but production graph routes must fill
    # it from the operation's resolved working-set reference rather than
    # reconstructing it from a dense owner row.
    entity_reference_entity_ids: np.ndarray | None = None
    # Optional bounded Objective-Fact argument values aligned with
    # ``argument_coordinates``.  Legacy fixture constructors may omit this
    # field; production graph routes materialize the finite graph-token value
    # at the selected argument port.
    argument_values: np.ndarray | None = None
    # Exact ObjectiveItem identity used as structural parent provenance for a
    # continuation candidate.  It is never converted to a neural feature and
    # does not imply that the item is a winner or a semantic Goal.
    objective_item_parent_ids: np.ndarray | None = None
    # Explicit relation provenance from the graph operation.  These are
    # structural sidecars only; this route never infers a relation or chooses
    # an endpoint.
    relation_reference_slots: np.ndarray | None = None
    relation_reference_event_ids: np.ndarray | None = None
    relation_source_entity_ids: np.ndarray | None = None
    relation_target_entity_ids: np.ndarray | None = None
    relation_source_subject_ids: np.ndarray | None = None
    relation_target_subject_ids: np.ndarray | None = None

    @property
    def objective_item_reference_ids(self) -> np.ndarray:
        """Compatibility alias for the exact parent item address."""

        normalized = self.normalized()
        return np.asarray(normalized.objective_item_parent_ids, dtype=np.uint64).copy()

    def normalized(self) -> "SubjectVMActionCandidateBatch":
        rows = np.asarray(self.rows, dtype=np.int32)
        action_ids = np.asarray(self.action_ids, dtype=np.int16)
        slots = np.asarray(self.entity_reference_slots, dtype=np.int16)
        args = np.asarray(self.argument_coordinates, dtype=np.int16)
        ordinals = np.asarray(self.cognition_ordinals, dtype=np.int32)
        count = int(rows.size)
        entity_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.entity_reference_entity_ids is None
            else np.asarray(self.entity_reference_entity_ids, dtype=np.uint64)
        )
        argument_values = (
            np.zeros(args.shape, dtype=np.float32)
            if self.argument_values is None
            else np.asarray(self.argument_values, dtype=np.float32)
        )
        objective_item_parent_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.objective_item_parent_ids is None
            else np.asarray(self.objective_item_parent_ids, dtype=np.uint64)
        )
        relation_slots = (
            np.full(count, -1, dtype=np.int16)
            if self.relation_reference_slots is None
            else np.asarray(self.relation_reference_slots, dtype=np.int16)
        )
        relation_event_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_reference_event_ids is None
            else np.asarray(self.relation_reference_event_ids, dtype=np.uint64)
        )
        relation_source_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_source_entity_ids is None
            else np.asarray(self.relation_source_entity_ids, dtype=np.uint64)
        )
        relation_target_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_target_entity_ids is None
            else np.asarray(self.relation_target_entity_ids, dtype=np.uint64)
        )
        relation_source_subject_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_source_subject_ids is None
            else np.asarray(self.relation_source_subject_ids, dtype=np.uint64)
        )
        relation_target_subject_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_target_subject_ids is None
            else np.asarray(self.relation_target_subject_ids, dtype=np.uint64)
        )
        if self.schema != SUBJECT_VM_ACTION_CANDIDATE_SCHEMA:
            raise ValueError("unsupported subject_vm action candidate schema")
        if rows.ndim != 1 or np.unique(rows).size != count:
            raise ValueError("action candidate rows must be unique and one-dimensional")
        if np.any(rows < 0):
            raise ValueError("action candidate rows must be non-negative")
        if action_ids.shape != (count,) or np.any(action_ids < 0):
            raise ValueError("action candidate action ids must align and be non-negative")
        if slots.shape != (count,) or np.any(slots < -1):
            raise ValueError("action candidate entity slots must align and be >= -1")
        if args.ndim != 2 or args.shape[0] != count:
            raise ValueError("action candidate argument coordinates must be (rows, max_args)")
        if np.any(args < -1):
            raise ValueError("empty action candidate arguments require -1 padding")
        if ordinals.shape != (count,):
            raise ValueError("action candidate cognition ordinals must align")
        if entity_ids.shape != (count,):
            raise ValueError("action candidate entity reference ids must align")
        if argument_values.shape != args.shape:
            raise ValueError("action candidate argument values must align with coordinates")
        if objective_item_parent_ids.shape != (count,):
            raise ValueError("action candidate ObjectiveItem parent ids must align")
        if any(
            value.shape != (count,)
            for value in (
                relation_slots,
                relation_event_ids,
                relation_source_ids,
                relation_target_ids,
                relation_source_subject_ids,
                relation_target_subject_ids,
            )
        ):
            raise ValueError("action candidate relation provenance must align")
        relation_selected = relation_slots >= 0
        if np.any(relation_slots < -1):
            raise ValueError("action candidate relation reference slots are invalid")
        if np.any((relation_event_ids != 0) != relation_selected) or np.any(
            (relation_source_ids != 0) != relation_selected
        ) or np.any((relation_target_ids != 0) != relation_selected) or np.any(
            (relation_source_subject_ids != 0) != relation_selected
        ) or np.any((relation_target_subject_ids != 0) != relation_selected):
            raise ValueError("action candidate relation provenance is incomplete")
        if np.any(relation_selected & (relation_source_ids == relation_target_ids)):
            raise ValueError("action candidate relation endpoints must differ")
        if np.any(~np.isfinite(argument_values)):
            raise ValueError("action candidate argument values must be finite")
        if np.any(argument_values[args < 0] != 0.0):
            raise ValueError("padded action candidate arguments must have zero values")
        if np.any((slots >= 0) & (entity_ids == 0)) and self.entity_reference_entity_ids is not None:
            raise ValueError("bound action candidate entity references require stable ids")
        if np.any((slots < 0) & (entity_ids != 0)):
            raise ValueError("unbound action candidate cannot carry a stable entity id")
        return SubjectVMActionCandidateBatch(
            schema=self.schema,
            rows=rows.copy(),
            action_ids=action_ids.copy(),
            entity_reference_slots=slots.copy(),
            argument_coordinates=args.copy(),
            cognition_ordinals=ordinals.copy(),
            entity_reference_entity_ids=entity_ids.copy(),
            argument_values=argument_values.copy(),
            objective_item_parent_ids=objective_item_parent_ids.copy(),
            relation_reference_slots=relation_slots.copy(),
            relation_reference_event_ids=relation_event_ids.copy(),
            relation_source_entity_ids=relation_source_ids.copy(),
            relation_target_entity_ids=relation_target_ids.copy(),
            relation_source_subject_ids=relation_source_subject_ids.copy(),
            relation_target_subject_ids=relation_target_subject_ids.copy(),
        )


@dataclass(frozen=True)
class SubjectVMCandidateResidualBatch:
    """Objective pre-mask evaluation result; signs are facts, not utility."""

    schema: str
    rows: np.ndarray
    present: np.ndarray
    feasible: np.ndarray
    residuals: np.ndarray
    identity_bound: np.ndarray
    action_ids: np.ndarray
    entity_reference_slots: np.ndarray
    cognition_ordinals: np.ndarray
    entity_reference_entity_ids: np.ndarray | None = None
    argument_coordinates: np.ndarray | None = None
    argument_values: np.ndarray | None = None
    # Structural provenance copied from the ordinary candidate route.  A
    # non-zero value means this candidate was emitted by an exact retained
    # ObjectiveItem continuation; it is used only as the next item's parent.
    objective_item_parent_ids: np.ndarray | None = None
    relation_reference_slots: np.ndarray | None = None
    relation_reference_event_ids: np.ndarray | None = None
    relation_source_entity_ids: np.ndarray | None = None
    relation_target_entity_ids: np.ndarray | None = None
    relation_source_subject_ids: np.ndarray | None = None
    relation_target_subject_ids: np.ndarray | None = None

    @property
    def objective_item_reference_ids(self) -> np.ndarray:
        """Compatibility alias for the exact parent item address."""

        normalized = self.normalized()
        return np.asarray(normalized.objective_item_parent_ids, dtype=np.uint64).copy()

    def normalized(self) -> "SubjectVMCandidateResidualBatch":
        present = np.asarray(self.present, dtype=bool)
        count = int(present.size)
        feasible = np.asarray(self.feasible, dtype=bool)
        residuals = np.asarray(self.residuals, dtype=np.float32)
        if self.schema != SUBJECT_VM_ACTION_CANDIDATE_SCHEMA:
            raise ValueError("unsupported subject_vm candidate residual schema")
        if feasible.shape != (count,) or residuals.shape != (count,):
            raise ValueError("candidate residual arrays must align with rows")
        if not np.all(np.isfinite(residuals)):
            raise ValueError("candidate residuals must be finite")
        identity_bound = np.asarray(self.identity_bound, dtype=bool)
        entity_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.entity_reference_entity_ids is None
            else np.asarray(self.entity_reference_entity_ids, dtype=np.uint64)
        )
        argument_coordinates = (
            np.full((count, 1), -1, dtype=np.int16)
            if self.argument_coordinates is None
            else np.asarray(self.argument_coordinates, dtype=np.int16)
        )
        argument_values = (
            np.zeros(argument_coordinates.shape, dtype=np.float32)
            if self.argument_values is None
            else np.asarray(self.argument_values, dtype=np.float32)
        )
        objective_item_parent_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.objective_item_parent_ids is None
            else np.asarray(self.objective_item_parent_ids, dtype=np.uint64)
        )
        relation_slots = (
            np.full(count, -1, dtype=np.int16)
            if self.relation_reference_slots is None
            else np.asarray(self.relation_reference_slots, dtype=np.int16)
        )
        relation_event_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_reference_event_ids is None
            else np.asarray(self.relation_reference_event_ids, dtype=np.uint64)
        )
        relation_source_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_source_entity_ids is None
            else np.asarray(self.relation_source_entity_ids, dtype=np.uint64)
        )
        relation_target_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_target_entity_ids is None
            else np.asarray(self.relation_target_entity_ids, dtype=np.uint64)
        )
        relation_source_subject_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_source_subject_ids is None
            else np.asarray(self.relation_source_subject_ids, dtype=np.uint64)
        )
        relation_target_subject_ids = (
            np.zeros(count, dtype=np.uint64)
            if self.relation_target_subject_ids is None
            else np.asarray(self.relation_target_subject_ids, dtype=np.uint64)
        )
        if entity_ids.shape != (count,):
            raise ValueError("candidate residual entity reference ids must align")
        if argument_coordinates.ndim != 2 or argument_coordinates.shape[0] != count:
            raise ValueError("candidate residual argument coordinates must align")
        if argument_values.shape != argument_coordinates.shape:
            raise ValueError("candidate residual argument values must align")
        if objective_item_parent_ids.shape != (count,):
            raise ValueError("candidate residual ObjectiveItem parent ids must align")
        if any(
            value.shape != (count,)
            for value in (
                relation_slots,
                relation_event_ids,
                relation_source_ids,
                relation_target_ids,
                relation_source_subject_ids,
                relation_target_subject_ids,
            )
        ):
            raise ValueError("candidate residual relation provenance must align")
        relation_selected = relation_slots >= 0
        if np.any(relation_slots < -1):
            raise ValueError("candidate residual relation reference slots are invalid")
        if np.any((relation_event_ids != 0) != relation_selected) or np.any(
            (relation_source_ids != 0) != relation_selected
        ) or np.any((relation_target_ids != 0) != relation_selected) or np.any(
            (relation_source_subject_ids != 0) != relation_selected
        ) or np.any((relation_target_subject_ids != 0) != relation_selected):
            raise ValueError("candidate residual relation provenance is incomplete")
        if np.any(relation_selected & (relation_source_ids == relation_target_ids)):
            raise ValueError("candidate residual relation endpoints must differ")
        if np.any(~np.isfinite(argument_values)):
            raise ValueError("candidate residual argument values must be finite")
        if np.any(argument_values[argument_coordinates < 0] != 0.0):
            raise ValueError("padded candidate residual arguments must have zero values")
        return SubjectVMCandidateResidualBatch(
            schema=self.schema,
            rows=np.asarray(self.rows, dtype=np.int32).copy(),
            present=present.copy(),
            feasible=feasible.copy(),
            residuals=residuals.copy(),
            identity_bound=identity_bound.copy(),
            action_ids=np.asarray(self.action_ids, dtype=np.int16).copy(),
            entity_reference_slots=np.asarray(
                self.entity_reference_slots, dtype=np.int16
            ).copy(),
            cognition_ordinals=np.asarray(self.cognition_ordinals, dtype=np.int32).copy(),
            entity_reference_entity_ids=entity_ids.copy(),
            argument_coordinates=argument_coordinates.copy(),
            argument_values=argument_values.copy(),
            objective_item_parent_ids=objective_item_parent_ids.copy(),
            relation_reference_slots=relation_slots.copy(),
            relation_reference_event_ids=relation_event_ids.copy(),
            relation_source_entity_ids=relation_source_ids.copy(),
            relation_target_entity_ids=relation_target_ids.copy(),
            relation_source_subject_ids=relation_source_subject_ids.copy(),
            relation_target_subject_ids=relation_target_subject_ids.copy(),
        )

    def feedback_values(self) -> np.ndarray:
        """Return [present, feasible, residual, identity_bound] per row."""

        values = np.stack(
            (
                self.present.astype(np.float32),
                self.feasible.astype(np.float32),
                self.residuals.astype(np.float32),
                self.identity_bound.astype(np.float32),
            ),
            axis=1,
        )
        if not np.all(np.isfinite(values)):
            raise ValueError("candidate residual feedback values must be finite")
        return values.astype(np.float32, copy=False)


def project_candidate_relation_sidecars(
    normalized: Any,
    candidate_by_row: dict[int, int],
    intent_by_row: dict[int, int],
    route: np.ndarray,
    count: int,
) -> dict[str, np.ndarray]:
    """Project relation sidecars from sparse candidate rows to intent rows."""

    fields = (
        ("relation_reference_slots", np.int16, -1),
        ("relation_reference_event_ids", np.uint64, 0),
        ("relation_source_entity_ids", np.uint64, 0),
        ("relation_target_entity_ids", np.uint64, 0),
        ("relation_source_subject_ids", np.uint64, 0),
        ("relation_target_subject_ids", np.uint64, 0),
    )
    outputs = {
        name: np.full(count, fill, dtype=dtype)
        for name, dtype, fill in fields
    }
    sources = tuple(
        np.asarray(getattr(normalized, name), dtype=dtype)
        for name, dtype, _ in fields
    )
    for row, candidate_index in candidate_by_row.items():
        intent_index = intent_by_row.get(int(row))
        if intent_index is None or not bool(route[intent_index]):
            continue
        for (name, _dtype, _fill), source in zip(fields, sources):
            outputs[name][intent_index] = source[candidate_index]
    return outputs


def evaluate_action_candidates(
    candidates: SubjectVMActionCandidateBatch,
    *,
    supply: np.ndarray,
    demand: np.ndarray,
) -> SubjectVMCandidateResidualBatch:
    """Evaluate one candidate per row from objective supply/demand facts.

    ``supply`` and ``demand`` are caller-assembled objective quantities in a
    shared normalized unit (for example energy ratio versus reproduction
    requirement ratio, or an observed partner fact versus a requested amount).
    The residual is ``supply - demand``; feasibility is ``residual >= 0``.
    """

    normalized = candidates.normalized()
    count = int(normalized.rows.size)
    supply_values = np.asarray(supply, dtype=np.float64)
    demand_values = np.asarray(demand, dtype=np.float64)
    if supply_values.shape != (count,) or demand_values.shape != (count,):
        raise ValueError("candidate evaluation supply/demand must align with rows")
    if np.any(~np.isfinite(supply_values)) or np.any(~np.isfinite(demand_values)):
        raise ValueError("candidate evaluation inputs must be finite")
    residuals = (supply_values - demand_values).astype(np.float32)
    feasible = residuals >= 0.0
    identity_bound = normalized.entity_reference_slots >= 0
    present = np.ones(count, dtype=bool)
    return SubjectVMCandidateResidualBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=normalized.rows.copy(),
        present=present,
        feasible=feasible,
        residuals=residuals,
        identity_bound=identity_bound,
        action_ids=normalized.action_ids.copy(),
        entity_reference_slots=normalized.entity_reference_slots.copy(),
        cognition_ordinals=normalized.cognition_ordinals.copy(),
        entity_reference_entity_ids=normalized.entity_reference_entity_ids.copy(),
        argument_coordinates=normalized.argument_coordinates.copy(),
        argument_values=normalized.argument_values.copy(),
        objective_item_parent_ids=normalized.objective_item_parent_ids.copy(),
        relation_reference_slots=normalized.relation_reference_slots.copy(),
        relation_reference_event_ids=normalized.relation_reference_event_ids.copy(),
        relation_source_entity_ids=normalized.relation_source_entity_ids.copy(),
        relation_target_entity_ids=normalized.relation_target_entity_ids.copy(),
        relation_source_subject_ids=normalized.relation_source_subject_ids.copy(),
        relation_target_subject_ids=normalized.relation_target_subject_ids.copy(),
    )


SUBJECT_VM_CANDIDATE_ROUTE_ACTION_PORT_COUNT = 8


@dataclass
class SubjectVMCandidateRouteAccounting:
    """Fail-closed counters for the graph-to-candidate production route."""

    rows_seen: int = 0
    emitted_candidates: int = 0
    silent_rows: int = 0
    ambiguous_action_rows: int = 0
    ambiguous_argument_rows: int = 0
    objective_item_continuation_rows: int = 0
    objective_item_continuation_drops: int = 0
    objective_item_target_conflicts: int = 0


def derive_action_candidates(
    *,
    operation_tokens: np.ndarray,
    emitted: np.ndarray,
    action_ports: tuple[int, ...],
    argument_ports: tuple[int, ...],
    rows: np.ndarray | None = None,
    cognition_ordinals: np.ndarray | None = None,
    entity_reference_slots: np.ndarray | None = None,
    entity_reference_entity_ids: np.ndarray | None = None,
    objective_item_parent_ids: np.ndarray | None = None,
    objective_item_reference_ids: np.ndarray | None = None,
    objective_item_target_entity_ids: np.ndarray | None = None,
    objective_item_reference_invalid: np.ndarray | None = None,
    relation_reference_slots: np.ndarray | None = None,
    relation_reference_event_ids: np.ndarray | None = None,
    relation_source_entity_ids: np.ndarray | None = None,
    relation_target_entity_ids: np.ndarray | None = None,
    relation_source_subject_ids: np.ndarray | None = None,
    relation_target_subject_ids: np.ndarray | None = None,
) -> tuple[SubjectVMActionCandidateBatch | None, SubjectVMCandidateRouteAccounting]:
    """Derive one candidate per emitted row from pure token structure.

    Action identity requires exactly-one positive action port; the argument
    group requires exactly-one positive port or all-zero (no arguments).
    Multi-positive rows are dropped and counted; nothing is ever ranked.
    """

    accounting = SubjectVMCandidateRouteAccounting()
    tokens = np.asarray(operation_tokens, dtype=np.float32)
    emitted_mask = np.asarray(emitted, dtype=bool)
    ordinals = (
        np.zeros(tokens.shape[0], dtype=np.int32)
        if cognition_ordinals is None
        else np.asarray(cognition_ordinals, dtype=np.int32)
    )
    operation_rows = (
        np.arange(tokens.shape[0], dtype=np.int32)
        if rows is None
        else np.asarray(rows, dtype=np.int32)
    )
    if tokens.ndim != 2:
        raise ValueError("candidate route operation tokens must be two-dimensional")
    if emitted_mask.shape != (tokens.shape[0],):
        raise ValueError("candidate route emitted mask must align with rows")
    if operation_rows.shape != (tokens.shape[0],):
        raise ValueError("candidate route operation rows must align with tokens")
    if np.any(operation_rows < 0) or np.unique(operation_rows).size != operation_rows.size:
        raise ValueError("candidate route operation rows must be unique and non-negative")
    if ordinals.shape != (tokens.shape[0],):
        raise ValueError("candidate route cognition ordinals must align")
    if cognition_ordinals is not None and np.any(ordinals <= 0):
        raise ValueError("candidate route cognition ordinals must be positive")
    if objective_item_parent_ids is not None and objective_item_reference_ids is not None:
        if not np.array_equal(
            np.asarray(objective_item_parent_ids, dtype=np.uint64),
            np.asarray(objective_item_reference_ids, dtype=np.uint64),
        ):
            raise ValueError("candidate route ObjectiveItem parent/reference ids disagree")
    parent_source = (
        objective_item_parent_ids
        if objective_item_parent_ids is not None
        else objective_item_reference_ids
    )
    parent_ids = (
        np.zeros(tokens.shape[0], dtype=np.uint64)
        if parent_source is None
        else np.asarray(parent_source, dtype=np.uint64)
    )
    target_ids = (
        np.zeros(tokens.shape[0], dtype=np.uint64)
        if objective_item_target_entity_ids is None
        else np.asarray(objective_item_target_entity_ids, dtype=np.uint64)
    )
    if parent_ids.shape != (tokens.shape[0],) or target_ids.shape != (tokens.shape[0],):
        raise ValueError("candidate route ObjectiveItem sidecars must align")
    invalid_item_refs = (
        np.zeros(tokens.shape[0], dtype=bool)
        if objective_item_reference_invalid is None
        else np.asarray(objective_item_reference_invalid, dtype=bool)
    )
    if invalid_item_refs.shape != (tokens.shape[0],):
        raise ValueError("candidate route invalid ObjectiveItem sidecars must align")
    if entity_reference_slots is not None:
        entity_slots_values = np.asarray(entity_reference_slots, dtype=np.int16)
        if entity_slots_values.shape != (tokens.shape[0],):
            raise ValueError("candidate route entity reference slots must align")
    else:
        entity_slots_values = None
    if entity_reference_entity_ids is not None:
        entity_id_values = np.asarray(entity_reference_entity_ids, dtype=np.uint64)
        if entity_id_values.shape != (tokens.shape[0],):
            raise ValueError("candidate route entity reference ids must align")
    else:
        entity_id_values = None
    relation_slots_values = (
        np.full(tokens.shape[0], -1, dtype=np.int16)
        if relation_reference_slots is None
        else np.asarray(relation_reference_slots, dtype=np.int16)
    )
    relation_event_values = (
        np.zeros(tokens.shape[0], dtype=np.uint64)
        if relation_reference_event_ids is None
        else np.asarray(relation_reference_event_ids, dtype=np.uint64)
    )
    relation_source_values = (
        np.zeros(tokens.shape[0], dtype=np.uint64)
        if relation_source_entity_ids is None
        else np.asarray(relation_source_entity_ids, dtype=np.uint64)
    )
    relation_target_values = (
        np.zeros(tokens.shape[0], dtype=np.uint64)
        if relation_target_entity_ids is None
        else np.asarray(relation_target_entity_ids, dtype=np.uint64)
    )
    relation_source_subject_values = (
        np.zeros(tokens.shape[0], dtype=np.uint64)
        if relation_source_subject_ids is None
        else np.asarray(relation_source_subject_ids, dtype=np.uint64)
    )
    relation_target_subject_values = (
        np.zeros(tokens.shape[0], dtype=np.uint64)
        if relation_target_subject_ids is None
        else np.asarray(relation_target_subject_ids, dtype=np.uint64)
    )
    if any(
        value.shape != (tokens.shape[0],)
        for value in (
            relation_slots_values,
            relation_event_values,
            relation_source_values,
            relation_target_values,
            relation_source_subject_values,
            relation_target_subject_values,
        )
    ):
        raise ValueError("candidate route relation provenance must align")
    relation_selected_values = relation_slots_values >= 0
    if np.any(relation_slots_values < -1):
        raise ValueError("candidate route relation reference slots are invalid")
    if np.any((relation_event_values != 0) != relation_selected_values) or np.any(
        (relation_source_values != 0) != relation_selected_values
    ) or np.any((relation_target_values != 0) != relation_selected_values) or np.any(
        (relation_source_subject_values != 0) != relation_selected_values
    ) or np.any((relation_target_subject_values != 0) != relation_selected_values):
        raise ValueError("candidate route relation provenance is incomplete")
    if np.any(
        relation_selected_values & (relation_source_values == relation_target_values)
    ):
        raise ValueError("candidate route relation endpoints must differ")
    if len(tuple(action_ports)) != SUBJECT_VM_CANDIDATE_ROUTE_ACTION_PORT_COUNT:
        raise ValueError("candidate route requires exactly eight action token ports")
    if len(tuple(argument_ports)) == 0:
        raise ValueError("candidate route requires a non-empty argument port group")
    width = tokens.shape[1]
    for port in (*action_ports, *argument_ports):
        if not 0 <= int(port) < width:
            raise ValueError("candidate route port outside token width")

    action_ports_arr = np.asarray(action_ports, dtype=np.int32)
    argument_ports_arr = np.asarray(argument_ports, dtype=np.int32)
    rows_out: list[int] = []
    actions_out: list[int] = []
    args_out: list[list[int]] = []
    slots_out: list[int] = []
    entities_out: list[int] = []
    ordinals_out: list[int] = []
    argument_values_out: list[list[float]] = []
    parent_ids_out: list[int] = []
    relation_slots_out: list[int] = []
    relation_event_ids_out: list[int] = []
    relation_source_ids_out: list[int] = []
    relation_target_ids_out: list[int] = []
    relation_source_subject_ids_out: list[int] = []
    relation_target_subject_ids_out: list[int] = []

    for index in range(tokens.shape[0]):
        accounting.rows_seen += 1
        if not bool(emitted_mask[index]):
            continue
        if bool(invalid_item_refs[index]):
            accounting.objective_item_continuation_drops += 1
            continue
        row_tokens = tokens[index]
        positive_actions = np.flatnonzero(row_tokens[action_ports_arr] > 0.0)
        positive_args = np.flatnonzero(row_tokens[argument_ports_arr] > 0.0)
        if positive_actions.size == 0:
            accounting.silent_rows += 1
            continue
        if positive_actions.size > 1:
            accounting.ambiguous_action_rows += 1
            continue
        if positive_args.size > 1:
            accounting.ambiguous_argument_rows += 1
            continue
        parent_id = int(parent_ids[index])
        target_id = int(target_ids[index])
        if parent_id != 0:
            accounting.objective_item_continuation_rows += 1
            bound_slot = -1 if entity_slots_values is None else int(entity_slots_values[index])
            bound_entity = 0 if entity_id_values is None else int(entity_id_values[index])
            if target_id != 0 and (bound_slot < 0 or bound_entity == 0):
                # An item target that cannot be resolved through the live
                # working-set address is not rebound from a dense row.
                accounting.objective_item_continuation_drops += 1
                continue
            if target_id != 0 and bound_entity != target_id:
                accounting.objective_item_target_conflicts += 1
                accounting.objective_item_continuation_drops += 1
                continue
        # Preserve the stable world row carried by the operation.  Using the
        # position within a non-contiguous active-row batch would rebind a
        # candidate to another entity after birth/death compaction.
        rows_out.append(int(operation_rows[index]))
        actions_out.append(int(positive_actions[0]))
        ordinals_out.append(int(ordinals[index]))
        # Argument value is the Objective-Fact coordinate: the index within the
        # declared argument port enumeration, never the raw token coordinate.
        args_out.append([int(positive_args[0])] if positive_args.size == 1 else [-1])
        argument_values_out.append(
            [float(row_tokens[argument_ports_arr[positive_args[0]]])]
            if positive_args.size == 1
            else [0.0]
        )
        parent_ids_out.append(parent_id)
        relation_slots_out.append(int(relation_slots_values[index]))
        relation_event_ids_out.append(int(relation_event_values[index]))
        relation_source_ids_out.append(int(relation_source_values[index]))
        relation_target_ids_out.append(int(relation_target_values[index]))
        relation_source_subject_ids_out.append(int(relation_source_subject_values[index]))
        relation_target_subject_ids_out.append(int(relation_target_subject_values[index]))
        if entity_slots_values is not None:
            slots_out.append(int(entity_slots_values[index]))
        else:
            slots_out.append(-1)
        if entity_id_values is not None:
            entities_out.append(int(entity_id_values[index]))
        else:
            entities_out.append(0)
        accounting.emitted_candidates += 1

    if not rows_out:
        return None, accounting

    max_args = max(len(a) for a in args_out)
    padded = np.full((len(rows_out), max_args), -1, dtype=np.int16)
    padded_values = np.zeros((len(rows_out), max_args), dtype=np.float32)
    for i, a in enumerate(args_out):
        padded[i, : len(a)] = a
        padded_values[i, : len(argument_values_out[i])] = argument_values_out[i]
    batch = SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray(rows_out, dtype=np.int32),
        action_ids=np.asarray(actions_out, dtype=np.int16),
        entity_reference_slots=np.asarray(slots_out, dtype=np.int16),
        argument_coordinates=padded,
        cognition_ordinals=np.asarray(ordinals_out, dtype=np.int32),
        entity_reference_entity_ids=np.asarray(entities_out, dtype=np.uint64),
        argument_values=padded_values,
        objective_item_parent_ids=np.asarray(parent_ids_out, dtype=np.uint64),
        relation_reference_slots=np.asarray(relation_slots_out, dtype=np.int16),
        relation_reference_event_ids=np.asarray(relation_event_ids_out, dtype=np.uint64),
        relation_source_entity_ids=np.asarray(relation_source_ids_out, dtype=np.uint64),
        relation_target_entity_ids=np.asarray(relation_target_ids_out, dtype=np.uint64),
        relation_source_subject_ids=np.asarray(
            relation_source_subject_ids_out, dtype=np.uint64
        ),
        relation_target_subject_ids=np.asarray(
            relation_target_subject_ids_out, dtype=np.uint64
        ),
    ).normalized()
    return batch, accounting


__all__ = [
    "SUBJECT_VM_CANDIDATE_ROUTE_ACTION_PORT_COUNT",
    "SubjectVMCandidateRouteAccounting",
    "derive_action_candidates",
    "SUBJECT_VM_ACTION_CANDIDATE_SCHEMA",
    "SubjectVMActionCandidateBatch",
    "SubjectVMCandidateResidualBatch",
    "evaluate_action_candidates",
]
