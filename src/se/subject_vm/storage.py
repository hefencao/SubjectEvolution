"""Fixed-capacity storage for the partitioned unified Subject Graph VM."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from .config import (
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    subject_vm_feedback_event_width,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_STAGE3B2_SCHEMA,
    SUBJECT_VM_STAGE3B3_SCHEMA,
    SUBJECT_VM_STAGE3C1_SCHEMA,
    SUBJECT_VM_STAGE3C2_SCHEMA,
    SUBJECT_VM_STAGE3C3_SCHEMA,
    SUBJECT_VM_STAGE3C4_SCHEMA,
    SUBJECT_VM_STAGE3C5_SCHEMA,
    SubjectVMConfig,
    subject_vm_input_port_width,
    subject_vm_recall_input_width,
)

STORAGE_SCHEMA_V1 = "se-subject-vm-inert-storage-v1"
STORAGE_SCHEMA_V2 = "se-subject-vm-storage-v2"
STORAGE_SCHEMA_V3 = "se-subject-vm-storage-v3"
STORAGE_SCHEMA_V4 = "se-subject-vm-storage-v4"
STORAGE_SCHEMA_V5 = "se-subject-vm-storage-v5"
STORAGE_SCHEMA_V6 = "se-subject-vm-storage-v6"
STORAGE_SCHEMA_V7 = "se-subject-vm-storage-v7"
STORAGE_SCHEMA_V8 = "se-subject-vm-storage-v8"
STORAGE_SCHEMA_V9 = "se-subject-vm-storage-v9"
STORAGE_SCHEMA_V10 = "se-subject-vm-storage-v10"
STORAGE_SCHEMA_V11 = "se-subject-vm-storage-v11"
STORAGE_SCHEMA_V12 = "se-subject-vm-storage-v12"
STORAGE_SCHEMA_V13 = "se-subject-vm-storage-v13"
STORAGE_SCHEMA_V14 = "se-subject-vm-storage-v14"
STORAGE_SCHEMA_V15 = "se-subject-vm-storage-v15"
STORAGE_SCHEMA = "se-subject-vm-storage-v16"
ACTIVATION_PHASE_MASK = np.uint8(1)
LOCAL_ELIGIBILITY_FLAG = np.uint8(1)
SUPPORTED_PLASTICITY_FLAGS = np.uint8(LOCAL_ELIGIBILITY_FLAG)
SUPPORTED_OPERATOR_IDS = frozenset({0, 1, 2, 3})


@dataclass(frozen=True)
class SubjectVMRegionUsage:
    region: str
    node_capacity: int
    expressed_nodes: int
    edge_capacity: int
    expressed_edges: int
    retained_state_values: int
    cross_region_edges: int


class SubjectVMStorage:
    """Host-authoritative fixed-shape graph storage.

    Capacity is allocated only when the feature is explicitly enabled.  Node
    and edge expression gates begin false.  Stage 1 never executes them; Stage
    2 may execute only the role-neutral fields defined here.
    """

    def __init__(self, cfg: SubjectVMConfig, entity_capacity: int) -> None:
        if not cfg.enabled:
            raise ValueError("SubjectVMStorage cannot be allocated while disabled")
        self.cfg = cfg
        self.entity_capacity = int(entity_capacity)
        self.node_capacity = int(cfg.total_node_capacity)
        self.edge_capacity = int(cfg.total_edge_capacity)
        self.state_width = int(cfg.node_state_width)
        if self.entity_capacity <= 0:
            raise ValueError("subject_vm entity capacity must be positive")

        e, n, d = self.entity_capacity, self.node_capacity, self.state_width
        m = self.edge_capacity
        self.occupied = np.zeros(e, dtype=bool)
        self.owner_entity_id = np.zeros(e, dtype=np.uint64)
        self.owner_subject_id = np.zeros(e, dtype=np.uint64)

        self.node_id = np.zeros((e, n), dtype=np.uint32)
        self.node_expressed = np.zeros((e, n), dtype=bool)
        self.node_region = np.zeros((e, n), dtype=np.uint8)
        self.node_operator_id = np.zeros((e, n), dtype=np.uint16)
        self.node_state = np.zeros((e, n, d), dtype=np.float32)
        self.node_activation_period = np.zeros((e, n), dtype=np.uint16)
        self.node_activation_phase = np.zeros((e, n), dtype=np.uint16)
        self.node_bias = np.zeros((e, n), dtype=np.float32)
        # Lifetime plasticity is phenotype state, not inherited graph structure.
        # Keeping it separate prevents acquired parameter updates from leaking
        # into offspring through structural inheritance.
        self.node_learned_bias_delta = np.zeros((e, n), dtype=np.float32)
        self.node_retention = np.zeros((e, n), dtype=np.float32)
        self.node_input_port = np.full((e, n), -1, dtype=np.int16)
        self.node_input_gate = np.zeros((e, n), dtype=np.float32)
        self.node_output_port = np.full((e, n), -1, dtype=np.int16)
        self.node_output_gate = np.zeros((e, n), dtype=np.float32)
        # Heritable graph-owned feedback-modulation readout weight. Zero means
        # the node participates in ordinary computation but does not own the
        # explicit modulation readout.
        self.node_modulation_gate = np.zeros((e, n), dtype=np.float32)
        structured_width = (
            SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH
            if cfg.structured_operation_field_readout.enabled
            else 0
        )
        self.node_structured_operation_field_readout_coeff = np.zeros(
            (e, n, structured_width), dtype=np.float32
        )
        self.node_trace_port = np.full((e, n), -1, dtype=np.int16)
        self.node_trace_gate = np.zeros((e, n), dtype=np.float32)
        self.node_signal_port = np.full((e, n), -1, dtype=np.int16)
        self.node_signal_gate = np.zeros((e, n), dtype=np.float32)
        self.node_epistemic_query_port = np.full((e, n), -1, dtype=np.int16)
        self.node_epistemic_query_gate = np.zeros((e, n), dtype=np.float32)
        self.node_epistemic_request_gate = np.zeros((e, n), dtype=np.float32)
        self.node_target_port = np.full((e, n), -1, dtype=np.int16)
        self.node_target_gate = np.zeros((e, n), dtype=np.float32)
        # P1 explicit neutral Objective-Fact prediction readout identity.
        self.node_prediction_port = np.full((e, n), -1, dtype=np.int16)
        self.node_prediction_gate = np.zeros((e, n), dtype=np.float32)
        self.node_recall_port = np.full((e, n), -1, dtype=np.int16)
        self.node_recall_gate = np.zeros((e, n), dtype=np.float32)
        self.node_feedback_port = np.full((e, n), -1, dtype=np.int16)
        self.node_feedback_gate = np.zeros((e, n), dtype=np.float32)
        self.feedback_valid = np.zeros(e, dtype=bool)
        self.feedback_event_id = np.zeros(e, dtype=np.uint64)
        self.feedback_event_tick = np.full(e, -1, dtype=np.int64)
        self.feedback_action_id = np.full(e, -1, dtype=np.int16)
        self.feedback_fact = np.zeros((e, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
        self.node_eligibility_gate = np.zeros((e, n), dtype=np.float32)
        self.node_eligibility_value = np.zeros((e, n), dtype=np.float32)
        self.node_eligibility_fast_value = np.zeros((e, n), dtype=np.float32)
        self.node_eligibility_temporal_mix = np.zeros((e, n), dtype=np.float32)
        self.node_eligibility_age = np.zeros((e, n), dtype=np.uint16)
        # Dynamic sampled-policy causal eligibility.  This is committed only
        # after the ordinary categorical Action sample and is never inherited.
        self.node_policy_eligibility_value = np.zeros((e, n), dtype=np.float32)
        self.node_policy_eligibility_fast_value = np.zeros((e, n), dtype=np.float32)
        self.node_policy_eligibility_age = np.zeros((e, n), dtype=np.uint16)
        self.node_plasticity_flags = np.zeros((e, n), dtype=np.uint8)

        self.edge_id = np.zeros((e, m), dtype=np.uint32)
        self.edge_expressed = np.zeros((e, m), dtype=bool)
        self.edge_region = np.zeros((e, m), dtype=np.uint8)
        self.edge_source = np.full((e, m), -1, dtype=np.int32)
        self.edge_target = np.full((e, m), -1, dtype=np.int32)
        self.edge_forward_gate = np.zeros((e, m), dtype=np.float32)
        self.edge_learned_forward_gate_delta = np.zeros((e, m), dtype=np.float32)
        self.edge_delay = np.zeros((e, m), dtype=np.uint16)
        self.edge_bandwidth = np.zeros((e, m), dtype=np.float32)
        self.edge_phase_mask = np.zeros((e, m), dtype=np.uint8)
        self.edge_eligibility_gate = np.zeros((e, m), dtype=np.float32)
        self.edge_eligibility_temporal_mix = np.zeros((e, m), dtype=np.float32)
        # Dynamic sampled-policy causal ancestry eligibility for mutable edge
        # forward-gate parameters.  Like node policy eligibility, this is
        # post-sample phenotype state and is never inherited.
        self.edge_policy_eligibility_value = np.zeros((e, m), dtype=np.float32)
        self.edge_policy_eligibility_fast_value = np.zeros((e, m), dtype=np.float32)
        self.edge_policy_eligibility_age = np.zeros((e, m), dtype=np.uint16)

        # Stage 3B-1 may write only short-lived local eligibility.
        self.eligibility_value = np.zeros((e, m), dtype=np.float32)
        self.eligibility_fast_value = np.zeros((e, m), dtype=np.float32)
        self.eligibility_age = np.zeros((e, m), dtype=np.uint16)
        self.plasticity_flags = np.zeros((e, m), dtype=np.uint8)
        self.eligibility_last_tick = np.full(e, -1, dtype=np.int64)

        self._node_region_template = np.empty(n, dtype=np.uint8)
        self._node_period_template = np.empty(n, dtype=np.uint16)
        self._edge_region_template = np.empty(m, dtype=np.uint8)
        node_cursor = 0
        edge_cursor = 0
        for region_index, region in enumerate(cfg.regions):
            next_node = node_cursor + int(region.node_capacity)
            self._node_region_template[node_cursor:next_node] = region_index
            self._node_period_template[node_cursor:next_node] = int(
                region.update_period
            )
            node_cursor = next_node
            next_edge = edge_cursor + int(region.edge_capacity)
            self._edge_region_template[edge_cursor:next_edge] = region_index
            edge_cursor = next_edge
        self._node_id_template = np.arange(1, n + 1, dtype=np.uint32)
        self._edge_id_template = np.arange(1, m + 1, dtype=np.uint32)

    def _rows(self, rows: np.ndarray | list[int] | tuple[int, ...]) -> np.ndarray:
        normalized = np.asarray(rows, dtype=np.int32)
        if normalized.ndim != 1:
            raise ValueError("subject_vm rows must be one-dimensional")
        if normalized.size and (
            np.any(normalized < 0)
            or np.any(normalized >= self.entity_capacity)
            or np.unique(normalized).size != normalized.size
        ):
            raise ValueError("subject_vm rows must be unique in-capacity indices")
        return normalized

    def initialize_rows(
        self,
        rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> None:
        rows = self._rows(rows)
        entity_ids = np.asarray(entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(subject_ids, dtype=np.uint64)
        if entity_ids.shape != rows.shape or subject_ids.shape != rows.shape:
            raise ValueError("subject_vm owner arrays must match row shape")
        if rows.size == 0:
            return
        if np.any(entity_ids == 0) or np.any(subject_ids == 0):
            raise ValueError("subject_vm owners require positive stable IDs")
        self.clear_rows(rows)
        self.occupied[rows] = True
        self.owner_entity_id[rows] = entity_ids
        self.owner_subject_id[rows] = subject_ids
        self.node_id[rows] = self._node_id_template
        self.node_region[rows] = self._node_region_template
        self.node_activation_period[rows] = self._node_period_template
        if self.edge_capacity:
            self.edge_id[rows] = self._edge_id_template
            self.edge_region[rows] = self._edge_region_template

    def clear_rows(self, rows: np.ndarray) -> None:
        rows = self._rows(rows)
        if rows.size == 0:
            return
        self.occupied[rows] = False
        self.owner_entity_id[rows] = 0
        self.owner_subject_id[rows] = 0
        self.node_id[rows] = 0
        self.node_expressed[rows] = False
        self.node_region[rows] = 0
        self.node_operator_id[rows] = 0
        self.node_state[rows] = 0.0
        self.node_activation_period[rows] = 0
        self.node_activation_phase[rows] = 0
        self.node_bias[rows] = 0.0
        self.node_learned_bias_delta[rows] = 0.0
        self.node_retention[rows] = 0.0
        self.node_input_port[rows] = -1
        self.node_input_gate[rows] = 0.0
        self.node_output_port[rows] = -1
        self.node_output_gate[rows] = 0.0
        self.node_modulation_gate[rows] = 0.0
        self.node_structured_operation_field_readout_coeff[rows] = 0.0
        self.node_trace_port[rows] = -1
        self.node_trace_gate[rows] = 0.0
        self.node_signal_port[rows] = -1
        self.node_signal_gate[rows] = 0.0
        self.node_epistemic_query_port[rows] = -1
        self.node_epistemic_query_gate[rows] = 0.0
        self.node_epistemic_request_gate[rows] = 0.0
        self.node_target_port[rows] = -1
        self.node_target_gate[rows] = 0.0
        self.node_prediction_port[rows] = -1
        self.node_prediction_gate[rows] = 0.0
        self.node_recall_port[rows] = -1
        self.node_recall_gate[rows] = 0.0
        self.node_feedback_port[rows] = -1
        self.node_feedback_gate[rows] = 0.0
        self.feedback_valid[rows] = False
        self.feedback_event_id[rows] = 0
        self.feedback_event_tick[rows] = -1
        self.feedback_action_id[rows] = -1
        self.feedback_fact[rows] = 0.0
        self.node_eligibility_gate[rows] = 0.0
        self.node_eligibility_value[rows] = 0.0
        self.node_eligibility_fast_value[rows] = 0.0
        self.node_eligibility_temporal_mix[rows] = 0.0
        self.node_eligibility_age[rows] = 0
        self.node_policy_eligibility_value[rows] = 0.0
        self.node_policy_eligibility_fast_value[rows] = 0.0
        self.node_policy_eligibility_age[rows] = 0
        self.node_plasticity_flags[rows] = 0
        self.eligibility_last_tick[rows] = -1
        if self.edge_capacity:
            self.edge_id[rows] = 0
            self.edge_expressed[rows] = False
            self.edge_region[rows] = 0
            self.edge_source[rows] = -1
            self.edge_target[rows] = -1
            self.edge_forward_gate[rows] = 0.0
            self.edge_learned_forward_gate_delta[rows] = 0.0
            self.edge_delay[rows] = 0
            self.edge_bandwidth[rows] = 0.0
            self.edge_phase_mask[rows] = 0
            self.edge_eligibility_gate[rows] = 0.0
            self.edge_eligibility_temporal_mix[rows] = 0.0
            self.edge_policy_eligibility_value[rows] = 0.0
            self.edge_policy_eligibility_fast_value[rows] = 0.0
            self.edge_policy_eligibility_age[rows] = 0
            self.eligibility_value[rows] = 0.0
            self.eligibility_fast_value[rows] = 0.0
            self.eligibility_age[rows] = 0
            self.plasticity_flags[rows] = 0

    def inherit_structure(
        self,
        parent_rows: np.ndarray,
        child_rows: np.ndarray,
        child_entity_ids: np.ndarray,
        child_subject_ids: np.ndarray,
    ) -> None:
        parents = self._rows(parent_rows)
        children = self._rows(child_rows)
        if parents.shape != children.shape:
            raise ValueError("subject_vm parent and child rows must match")
        if parents.size == 0:
            return
        if np.any(~self.occupied[parents]):
            raise ValueError("subject_vm cannot inherit from an unoccupied parent")
        self.initialize_rows(children, child_entity_ids, child_subject_ids)
        # Structural inheritance only. Dynamic state and eligibility reset.
        for name in self.structural_array_names():
            getattr(self, name)[children] = getattr(self, name)[parents]

    def move_rows(self, source_rows: np.ndarray, destination_rows: np.ndarray) -> None:
        """Compaction hook preserving complete row state and stable owners."""
        sources = self._rows(source_rows)
        destinations = self._rows(destination_rows)
        if sources.shape != destinations.shape:
            raise ValueError("subject_vm compaction row arrays must match")
        if sources.size == 0:
            return
        if np.intersect1d(sources, destinations).size:
            raise ValueError("subject_vm compaction source/destination rows must differ")
        if np.any(~self.occupied[sources]) or np.any(self.occupied[destinations]):
            raise ValueError(
                "subject_vm compaction requires occupied sources and empty destinations"
            )
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            array[destinations] = array[sources]
        self.clear_rows(sources)

    @staticmethod
    def node_structural_array_names() -> tuple[str, ...]:
        """Heritable whole-node allele fields in stable locus order."""
        return (
            "node_expressed",
            "node_region",
            "node_operator_id",
            "node_activation_period",
            "node_activation_phase",
            "node_bias",
            "node_retention",
            "node_input_port",
            "node_input_gate",
            "node_output_port",
            "node_output_gate",
            "node_modulation_gate",
            "node_structured_operation_field_readout_coeff",
            "node_trace_port",
            "node_trace_gate",
            "node_signal_port",
            "node_signal_gate",
            "node_epistemic_query_port",
            "node_epistemic_query_gate",
            "node_epistemic_request_gate",
            "node_target_port",
            "node_target_gate",
            "node_prediction_port",
            "node_prediction_gate",
            "node_recall_port",
            "node_recall_gate",
            "node_feedback_port",
            "node_feedback_gate",
            "node_eligibility_gate",
            "node_eligibility_temporal_mix",
            "node_plasticity_flags",
        )

    @staticmethod
    def edge_structural_array_names() -> tuple[str, ...]:
        """Heritable whole-edge allele fields in stable locus order."""
        return (
            "edge_expressed",
            "edge_region",
            "edge_source",
            "edge_target",
            "edge_forward_gate",
            "edge_delay",
            "edge_bandwidth",
            "edge_phase_mask",
            "edge_eligibility_gate",
            "edge_eligibility_temporal_mix",
            "plasticity_flags",
        )

    @classmethod
    def structural_array_names(cls) -> tuple[str, ...]:
        # Preserve the historical single-parent inheritance order exactly.
        return cls.node_structural_array_names() + cls.edge_structural_array_names()

    @staticmethod
    def stage1_snapshot_array_names() -> tuple[str, ...]:
        return (
            "occupied",
            "owner_entity_id",
            "owner_subject_id",
            "node_id",
            "node_expressed",
            "node_region",
            "node_operator_id",
            "node_state",
            "node_activation_period",
            "node_activation_phase",
            "edge_id",
            "edge_expressed",
            "edge_region",
            "edge_source",
            "edge_target",
            "edge_forward_gate",
            "edge_delay",
            "edge_bandwidth",
            "edge_phase_mask",
            "eligibility_value",
            "eligibility_age",
            "plasticity_flags",
        )

    @classmethod
    def stage2_snapshot_array_names(cls) -> tuple[str, ...]:
        return cls.stage1_snapshot_array_names()[:10] + (
            "node_bias",
            "node_retention",
            "node_input_port",
            "node_input_gate",
            "node_output_port",
            "node_output_gate",
        ) + cls.stage1_snapshot_array_names()[10:]

    @classmethod
    def stage3_snapshot_array_names(cls) -> tuple[str, ...]:
        names = cls.stage2_snapshot_array_names()
        insertion = names.index("edge_id")
        return names[:insertion] + (
            "node_trace_port",
            "node_trace_gate",
        ) + names[insertion:]

    @classmethod
    def stage4_snapshot_array_names(cls) -> tuple[str, ...]:
        names = cls.stage3_snapshot_array_names()
        insertion = names.index("edge_id")
        return names[:insertion] + (
            "node_eligibility_gate",
            "node_eligibility_value",
            "node_eligibility_age",
            "node_plasticity_flags",
        ) + names[insertion:] + (
            "edge_eligibility_gate",
            "eligibility_last_tick",
        )

    @classmethod
    def stage5_snapshot_array_names(cls) -> tuple[str, ...]:
        names = cls.stage4_snapshot_array_names()
        insertion = names.index("node_eligibility_gate")
        return names[:insertion] + (
            "node_recall_port",
            "node_recall_gate",
        ) + names[insertion:]

    @classmethod
    def stage6_snapshot_array_names(cls) -> tuple[str, ...]:
        names = cls.stage5_snapshot_array_names()
        insertion = names.index("node_recall_port")
        return names[:insertion] + (
            "node_signal_port",
            "node_signal_gate",
        ) + names[insertion:]

    @classmethod
    def stage7_snapshot_array_names(cls) -> tuple[str, ...]:
        names = cls.stage6_snapshot_array_names()
        insertion = names.index("node_recall_port")
        return names[:insertion] + (
            "node_target_port",
            "node_target_gate",
        ) + names[insertion:]

    @classmethod
    def snapshot_array_names(cls) -> tuple[str, ...]:
        names = cls.stage7_snapshot_array_names()
        insertion = names.index("node_recall_port")
        return names[:insertion] + (
            "node_modulation_gate",
            "node_structured_operation_field_readout_coeff",
            "node_epistemic_query_port",
            "node_epistemic_query_gate",
            "node_epistemic_request_gate",
            "node_prediction_port",
            "node_prediction_gate",
            "node_learned_bias_delta",
            "node_feedback_port",
            "node_feedback_gate",
            "feedback_valid",
            "feedback_event_id",
            "feedback_event_tick",
            "feedback_action_id",
            "feedback_fact",
            "edge_learned_forward_gate_delta",
            "node_eligibility_fast_value",
            "node_eligibility_temporal_mix",
            "node_policy_eligibility_value",
            "node_policy_eligibility_fast_value",
            "node_policy_eligibility_age",
            "eligibility_fast_value",
            "edge_eligibility_temporal_mix",
            "edge_policy_eligibility_value",
            "edge_policy_eligibility_fast_value",
            "edge_policy_eligibility_age",
        ) + names[insertion:]

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": STORAGE_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "node_capacity": self.node_capacity,
            "edge_capacity": self.edge_capacity,
            "state_width": self.state_width,
            "arrays": {
                name: getattr(self, name).copy()
                for name in self.snapshot_array_names()
            },
        }

    @classmethod
    def from_snapshot(
        cls,
        cfg: SubjectVMConfig,
        entity_capacity: int,
        payload: dict[str, Any],
    ) -> "SubjectVMStorage":
        schema = payload.get("schema")
        if schema not in {
            STORAGE_SCHEMA, STORAGE_SCHEMA_V15, STORAGE_SCHEMA_V14, STORAGE_SCHEMA_V13, STORAGE_SCHEMA_V12, STORAGE_SCHEMA_V11, STORAGE_SCHEMA_V10, STORAGE_SCHEMA_V9, STORAGE_SCHEMA_V8, STORAGE_SCHEMA_V7, STORAGE_SCHEMA_V6, STORAGE_SCHEMA_V5, STORAGE_SCHEMA_V4, STORAGE_SCHEMA_V3, STORAGE_SCHEMA_V2, STORAGE_SCHEMA_V1
        }:
            raise ValueError("unsupported subject_vm storage snapshot schema")
        if schema == STORAGE_SCHEMA_V1 and cfg.activation_enabled:
            raise ValueError("active subject_vm cannot restore a Stage-1 storage payload")
        if (
            schema != STORAGE_SCHEMA
            and cfg.structured_operation_field_readout.enabled
        ):
            raise ValueError(
                "enabled structured operation field readout requires a v16 checkpoint carrying hereditary coefficients"
            )
        result = cls(cfg, entity_capacity)
        expected = (
            result.entity_capacity,
            result.node_capacity,
            result.edge_capacity,
            result.state_width,
        )
        actual = (
            int(payload.get("entity_capacity", -1)),
            int(payload.get("node_capacity", -1)),
            int(payload.get("edge_capacity", -1)),
            int(payload.get("state_width", -1)),
        )
        if actual != expected:
            raise ValueError("subject_vm checkpoint capacity does not match configuration")
        arrays = payload.get("arrays")
        if not isinstance(arrays, dict):
            raise ValueError("subject_vm checkpoint arrays are missing")
        if schema == STORAGE_SCHEMA_V1:
            names = result.stage1_snapshot_array_names()
        elif schema == STORAGE_SCHEMA_V2:
            names = result.stage2_snapshot_array_names()
        elif schema == STORAGE_SCHEMA_V3:
            names = result.stage3_snapshot_array_names()
        elif schema == STORAGE_SCHEMA_V4:
            names = result.stage4_snapshot_array_names()
        elif schema == STORAGE_SCHEMA_V5:
            names = result.stage5_snapshot_array_names()
        elif schema == STORAGE_SCHEMA_V6:
            names = result.stage6_snapshot_array_names()
        elif schema == STORAGE_SCHEMA_V7:
            names = result.stage7_snapshot_array_names()
        elif schema == STORAGE_SCHEMA_V8:
            # v8 predates the separation of inherited graph parameters from
            # lifetime-learned phenotype deltas. Restoring it therefore starts
            # with zero acquired deltas while preserving all structural fields.
            names = result.snapshot_array_names()
            names = tuple(name for name in names if name not in {
                "node_learned_bias_delta", "edge_learned_forward_gate_delta",
                "node_eligibility_fast_value", "node_eligibility_temporal_mix",
                "eligibility_fast_value", "edge_eligibility_temporal_mix",
            })
        elif schema == STORAGE_SCHEMA_V9:
            names = tuple(name for name in result.snapshot_array_names() if name not in {
                "node_eligibility_fast_value", "node_eligibility_temporal_mix",
                "eligibility_fast_value", "edge_eligibility_temporal_mix",
                "node_policy_eligibility_value", "node_policy_eligibility_fast_value",
                "node_policy_eligibility_age",
            })
        elif schema == STORAGE_SCHEMA_V10:
            names = tuple(name for name in result.snapshot_array_names() if name not in {
                "node_policy_eligibility_value", "node_policy_eligibility_fast_value",
                "node_policy_eligibility_age",
                "edge_policy_eligibility_value", "edge_policy_eligibility_fast_value",
                "edge_policy_eligibility_age",
            })
        elif schema == STORAGE_SCHEMA_V11:
            names = tuple(name for name in result.snapshot_array_names() if name not in {
                "edge_policy_eligibility_value", "edge_policy_eligibility_fast_value",
                "edge_policy_eligibility_age",
            })
        elif schema == STORAGE_SCHEMA_V15:
            names = tuple(
                name
                for name in result.snapshot_array_names()
                if name != "node_structured_operation_field_readout_coeff"
            )
        elif schema == STORAGE_SCHEMA_V13:
            names = tuple(name for name in result.snapshot_array_names() if name not in {
                "node_prediction_port", "node_prediction_gate",
                "node_epistemic_query_port", "node_epistemic_query_gate", "node_epistemic_request_gate",
            })
        elif schema == STORAGE_SCHEMA_V14:
            names = tuple(name for name in result.snapshot_array_names() if name not in {
                "node_epistemic_query_port", "node_epistemic_query_gate", "node_epistemic_request_gate",
            })
        else:
            names = result.snapshot_array_names()
        if schema not in {STORAGE_SCHEMA, STORAGE_SCHEMA_V15, STORAGE_SCHEMA_V14, STORAGE_SCHEMA_V13}:
            names = tuple(name for name in names if name != "node_modulation_gate")
        if schema not in {STORAGE_SCHEMA, STORAGE_SCHEMA_V15, STORAGE_SCHEMA_V14}:
            names = tuple(name for name in names if name not in {"node_prediction_port", "node_prediction_gate"})
        if schema != STORAGE_SCHEMA:
            names = tuple(
                name
                for name in names
                if name != "node_structured_operation_field_readout_coeff"
            )
        for name in names:
            if name not in arrays:
                raise ValueError(f"subject_vm checkpoint is missing array {name}")
            expected_array = getattr(result, name)
            restored = np.asarray(arrays[name], dtype=expected_array.dtype)
            if restored.shape != expected_array.shape:
                raise ValueError(f"subject_vm checkpoint shape mismatch for {name}")
            setattr(result, name, restored.copy())
        if cfg.thought_event_recall_enabled and cfg.thought_event.recall.structure_evolution.enabled:
            result.neutralize_invalid_recall_structure()
        result.validate_internal()
        return result

    def neutralize_invalid_recall_structure(
        self, rows: np.ndarray | None = None
    ) -> dict[str, int]:
        """Deterministically neutralize invalid T9 recall references.

        Neutralization is deliberately local and value-free: invalid ingress
        paths are disabled, excess paths retain the lowest node index, and
        invalid expressed edges are disabled.  No replacement semantic role is
        invented.
        """
        if rows is None:
            normalized = np.flatnonzero(self.occupied).astype(np.int32)
        else:
            normalized = self._rows(rows)
        report = {
            "neutralized_recall_paths": 0,
            "neutralized_edges": 0,
            "excess_recall_paths": 0,
        }
        if normalized.size == 0:
            return report
        recall_cfg = self.cfg.thought_event.recall
        evolution_cfg = recall_cfg.structure_evolution
        gate_min = float(evolution_cfg.gate_min) if evolution_cfg.enabled else -64.0
        gate_max = float(evolution_cfg.gate_max) if evolution_cfg.enabled else 64.0
        for row in normalized.tolist():
            for node in range(self.node_capacity):
                port = int(self.node_recall_port[row, node])
                gate = float(self.node_recall_gate[row, node])
                valid = (
                    bool(self.node_expressed[row, node])
                    and 0 <= port < int(subject_vm_recall_input_width(
                        token_width=self.cfg.trace.token_width,
                        recall=self.cfg.thought_event.recall,
                    ))
                    and np.isfinite(gate)
                    and gate_min <= gate <= gate_max
                )
                if port >= 0 and not valid:
                    self.node_recall_port[row, node] = np.int16(-1)
                    self.node_recall_gate[row, node] = np.float32(0.0)
                    report["neutralized_recall_paths"] += 1
                elif port < 0 and gate != 0.0:
                    self.node_recall_port[row, node] = np.int16(-1)
                    self.node_recall_gate[row, node] = np.float32(0.0)
                    report["neutralized_recall_paths"] += 1
            active = np.flatnonzero(
                self.node_expressed[row] & (self.node_recall_port[row] >= 0)
            )
            limit = int(recall_cfg.max_ingress_paths)
            if active.size > limit:
                keep = set(active[:limit].tolist())
                for node in active.tolist():
                    if node in keep:
                        continue
                    self.node_recall_port[row, node] = np.int16(-1)
                    self.node_recall_gate[row, node] = np.float32(0.0)
                    report["neutralized_recall_paths"] += 1
                    report["excess_recall_paths"] += 1

            for edge in np.flatnonzero(self.edge_expressed[row]).tolist():
                source = int(self.edge_source[row, edge])
                target = int(self.edge_target[row, edge])
                valid = (
                    0 <= source < self.node_capacity
                    and 0 <= target < self.node_capacity
                    and bool(self.node_expressed[row, source])
                    and bool(self.node_expressed[row, target])
                )
                if valid and int(self.edge_delay[row, edge]) == 0:
                    valid = int(self.node_activation_phase[row, source]) < int(
                        self.node_activation_phase[row, target]
                    )
                if not valid:
                    self.edge_expressed[row, edge] = False
                    self.edge_source[row, edge] = np.int32(-1)
                    self.edge_target[row, edge] = np.int32(-1)
                    self.edge_forward_gate[row, edge] = np.float32(0.0)
                    self.edge_delay[row, edge] = np.uint16(0)
                    self.edge_bandwidth[row, edge] = np.float32(0.0)
                    self.edge_phase_mask[row, edge] = np.uint8(0)
                    self.edge_eligibility_gate[row, edge] = np.float32(0.0)
                    report["neutralized_edges"] += 1
        return report

    def _validate_stage2_nodes(self) -> None:
        expressed = self.node_expressed
        if not np.any(expressed):
            return
        operators = self.node_operator_id[expressed]
        if any(int(value) not in SUPPORTED_OPERATOR_IDS for value in operators):
            raise ValueError("expressed Stage-2 subject_vm node has unsupported operator")
        periods = self.node_activation_period[expressed]
        if np.any(periods == 0):
            raise ValueError("expressed Stage-2 subject_vm node requires a period")
        for name in (
            "node_bias",
            "node_learned_bias_delta",
            "node_retention",
            "node_input_gate",
            "node_output_gate",
            "node_modulation_gate",
            "node_trace_gate",
            "node_recall_gate",
            "node_feedback_gate",
            "node_signal_gate",
            "node_target_gate",
            "node_eligibility_gate",
        ):
            if np.any(~np.isfinite(getattr(self, name)[expressed])):
                raise ValueError(f"subject_vm {name} must be finite")
        retention = self.node_retention[expressed]
        if np.any((retention < 0.0) | (retention > 1.0)):
            raise ValueError("subject_vm node retention must be in [0, 1]")
        input_port = self.node_input_port[expressed]
        output_port = self.node_output_port[expressed]
        if np.any(input_port < -1) or np.any(
            input_port >= subject_vm_input_port_width(self.cfg.activation)
        ):
            raise ValueError("subject_vm input port is outside the approved schema")
        if np.any(output_port < -1) or np.any(output_port >= 8):
            raise ValueError("subject_vm output port is outside the approved schema")
        target_port = self.node_target_port[expressed]
        if self.cfg.signal_target_projection.enabled:
            if np.any(target_port < -1) or np.any(target_port >= self.cfg.signal_target_projection.target_width):
                raise ValueError("subject_vm target projection port is outside the configured slot width")
        elif np.any(target_port != -1) or np.any(self.node_target_gate[expressed] != 0.0):
            raise ValueError("disabled subject_vm target projection requires inactive node target ports")
        trace_port = self.node_trace_port[expressed]
        if self.cfg.schema in {
            SUBJECT_VM_STAGE3_SCHEMA,
            SUBJECT_VM_STAGE3B_SCHEMA,
            SUBJECT_VM_STAGE3B2_SCHEMA,
    SUBJECT_VM_STAGE3B3_SCHEMA,
    SUBJECT_VM_STAGE3C1_SCHEMA,
    SUBJECT_VM_STAGE3C2_SCHEMA,
    SUBJECT_VM_STAGE3C3_SCHEMA,
    SUBJECT_VM_STAGE3C4_SCHEMA,
    SUBJECT_VM_STAGE3C5_SCHEMA,
        }:
            if np.any(trace_port < -1) or np.any(trace_port >= self.cfg.trace.token_width):
                raise ValueError("subject_vm trace port is outside the approved token width")
        elif np.any(trace_port != -1) or np.any(self.node_trace_gate[expressed] != 0.0):
            raise ValueError("Stage-1/2 subject_vm cannot express trace-token readouts")
        recall_port = self.node_recall_port[expressed]
        recall_gate = self.node_recall_gate[expressed]
        if self.cfg.thought_event_recall_enabled:
            recall_width = subject_vm_recall_input_width(
                token_width=self.cfg.trace.token_width,
                recall=self.cfg.thought_event.recall,
            )
            if np.any(recall_port < -1) or np.any(recall_port >= recall_width):
                raise ValueError("subject_vm recall port is outside the approved token width")
            if np.any((recall_port == -1) & (recall_gate != 0.0)):
                raise ValueError("subject_vm disabled node recall port requires zero gate")
            for row in np.flatnonzero(self.occupied).tolist():
                active_paths = self.node_expressed[row] & (self.node_recall_port[row] >= 0)
                if int(np.count_nonzero(active_paths)) > int(
                    self.cfg.thought_event.recall.max_ingress_paths
                ):
                    raise ValueError("subject_vm recall ingress path count exceeds config")
        elif np.any(self.node_recall_port != -1) or np.any(self.node_recall_gate != 0.0):
            raise ValueError("subject_vm cannot contain recall ingress while recall is disabled")
        feedback_port = self.node_feedback_port[expressed]
        feedback_gate = self.node_feedback_gate[expressed]
        if self.cfg.feedback_ingress.enabled:
            feedback_width = subject_vm_feedback_event_width(self.cfg.feedback_ingress)
            if np.any(feedback_port < -1) or np.any(feedback_port >= feedback_width):
                raise ValueError("subject_vm feedback port is outside the feedback event width")
            if np.any((feedback_port == -1) & (feedback_gate != 0.0)):
                raise ValueError("subject_vm disabled node feedback port requires zero gate")
            for row in np.flatnonzero(self.occupied).tolist():
                active_paths = self.node_expressed[row] & (self.node_feedback_port[row] >= 0)
                if int(np.count_nonzero(active_paths)) > int(self.cfg.feedback_ingress.max_ingress_paths):
                    raise ValueError("subject_vm feedback ingress path count exceeds config")
        elif np.any(self.node_feedback_port != -1) or np.any(self.node_feedback_gate != 0.0):
            raise ValueError("subject_vm cannot contain feedback ingress while feedback is disabled")

    def _validate_feedback_learned_deltas(self) -> None:
        node_delta = np.asarray(self.node_learned_bias_delta, dtype=np.float32)
        edge_delta = np.asarray(self.edge_learned_forward_gate_delta, dtype=np.float32)
        if np.any(~np.isfinite(node_delta)) or np.any(~np.isfinite(edge_delta)):
            raise ValueError("subject_vm learned deltas must be finite")

        prediction_active = (
            self.node_expressed
            & (self.node_prediction_port >= 0)
            & (self.node_prediction_gate != 0.0)
        )
        if self.cfg.prediction.enabled:
            if np.any(
                np.abs(node_delta[prediction_active])
                > float(self.cfg.prediction.learned_delta_clip) + 1e-6
            ):
                raise ValueError("subject_vm prediction learned node delta exceeds prediction bound")
        elif np.any(prediction_active):
            raise ValueError("disabled subject_vm prediction cannot own learned prediction state")

        prediction_edge_active = np.zeros_like(edge_delta, dtype=bool)
        if self.cfg.prediction.enabled and self.cfg.prediction.edge_write_enabled:
            for row in np.flatnonzero(self.occupied).tolist():
                for edge in np.flatnonzero(self.edge_expressed[row]).tolist():
                    target = int(self.edge_target[row, edge])
                    if (
                        0 <= target < self.node_capacity
                        and bool(prediction_active[row, target])
                        # OP_LINEAR == 0; storage cannot import activation without a cycle.
                        and int(self.node_operator_id[row, target]) == 0
                        and int(self.edge_delay[row, edge]) == 0
                        and int(self.edge_phase_mask[row, edge] & ACTIVATION_PHASE_MASK) != 0
                    ):
                        prediction_edge_active[row, edge] = True
            if np.any(
                np.abs(edge_delta[prediction_edge_active])
                > float(self.cfg.prediction.edge_learned_delta_clip) + 1e-6
            ):
                raise ValueError("subject_vm prediction learned edge delta exceeds prediction bound")

        if not self.cfg.feedback_plasticity.enabled:
            if np.any(edge_delta[~prediction_edge_active] != 0.0):
                raise ValueError(
                    "learned edge deltas without feedback plasticity must belong to active prediction ancestry"
                )
            if np.any(node_delta[~prediction_active] != 0.0):
                raise ValueError(
                    "learned node deltas without feedback plasticity must belong to active prediction readouts"
                )
            return

        cfg = self.cfg.feedback_plasticity
        effective_bias = self.node_bias + node_delta
        effective_gate = self.edge_forward_gate + edge_delta
        if np.any(
            np.abs(effective_bias[self.node_expressed])
            > float(cfg.node_bias_bound) + 1e-6
        ):
            raise ValueError(
                "subject_vm learned node bias exceeds feedback-plasticity bound"
            )
        if np.any(
            np.abs(effective_gate[self.edge_expressed])
            > float(cfg.edge_forward_gate_bound) + 1e-6
        ):
            raise ValueError(
                "subject_vm learned edge gate exceeds feedback-plasticity bound"
            )

    def _validate_signal_projection(self) -> None:
        cfg = self.cfg.signal_projection
        if not cfg.enabled:
            if np.any(self.node_signal_port != -1) or np.any(self.node_signal_gate != 0.0):
                raise ValueError("subject_vm cannot contain signal projection paths while disabled")
            return
        ports = self.node_signal_port
        gates = self.node_signal_gate
        if np.any(~np.isfinite(gates)):
            raise ValueError("subject_vm signal projection gates must be finite")
        active = ports >= 0
        if np.any(active & ~self.node_expressed):
            raise ValueError("subject_vm signal projection requires expressed nodes")
        if np.any(ports[active] >= int(cfg.carrier_width)):
            raise ValueError("subject_vm signal projection port exceeds carrier width")
        if np.any((~active) & (gates != 0.0)):
            raise ValueError("disabled signal projection path must have zero gate")
        for row in np.flatnonzero(self.occupied).tolist():
            count = int(np.count_nonzero(active[row]))
            if count > int(cfg.max_active_paths):
                raise ValueError("subject_vm signal projection active path count exceeds config")

    def _validate_stage2_edges(self) -> None:
        expressed = self.edge_expressed
        if not np.any(expressed):
            return
        rows, edges = np.nonzero(expressed)
        source = self.edge_source[rows, edges]
        target = self.edge_target[rows, edges]
        if np.any(~self.node_expressed[rows, source]) or np.any(
            ~self.node_expressed[rows, target]
        ):
            raise ValueError("expressed Stage-2 edge requires expressed endpoint nodes")
        if np.any(self.edge_delay[rows, edges] > 1):
            raise ValueError("Stage-2 subject_vm supports only zero/one-tick edge delay")
        if np.any(self.edge_phase_mask[rows, edges] & ~ACTIVATION_PHASE_MASK):
            raise ValueError("Stage-2 subject_vm edge has an unsupported phase bit")
        if np.any(~np.isfinite(self.edge_forward_gate[rows, edges])) or np.any(
            ~np.isfinite(self.edge_bandwidth[rows, edges])
        ) or np.any(~np.isfinite(self.edge_eligibility_gate[rows, edges])):
            raise ValueError("subject_vm edge gate and bandwidth must be finite")
        if np.any(self.edge_bandwidth[rows, edges] < 0.0):
            raise ValueError("subject_vm edge bandwidth cannot be negative")
        zero_delay = self.edge_delay[rows, edges] == 0
        if np.any(
            self.node_activation_phase[rows[zero_delay], source[zero_delay]]
            >= self.node_activation_phase[rows[zero_delay], target[zero_delay]]
        ):
            raise ValueError(
                "zero-delay Stage-2 edges require strictly increasing activation phase"
            )

    def _validate_local_eligibility(self) -> None:
        cfg = self.cfg.eligibility
        for name in (
            "node_eligibility_gate",
            "node_eligibility_value",
            "node_eligibility_fast_value",
            "node_eligibility_temporal_mix",
            "node_policy_eligibility_value",
            "node_policy_eligibility_fast_value",
            "edge_policy_eligibility_value",
            "edge_policy_eligibility_fast_value",
            "edge_eligibility_gate",
            "eligibility_value",
            "eligibility_fast_value",
            "edge_eligibility_temporal_mix",
        ):
            if np.any(~np.isfinite(getattr(self, name))):
                raise ValueError(f"subject_vm {name} must be finite")
        if np.any(np.abs(self.node_eligibility_value) > cfg.clip) or np.any(
            np.abs(self.eligibility_value) > cfg.clip
        ) or np.any(np.abs(self.node_eligibility_fast_value) > cfg.clip) or np.any(
            np.abs(self.eligibility_fast_value) > cfg.clip
        ) or np.any(np.abs(self.node_policy_eligibility_value) > cfg.clip) or np.any(
            np.abs(self.node_policy_eligibility_fast_value) > cfg.clip
        ) or np.any(np.abs(self.edge_policy_eligibility_value) > cfg.clip) or np.any(
            np.abs(self.edge_policy_eligibility_fast_value) > cfg.clip
        ):
            raise ValueError("subject_vm local eligibility exceeds configured clip")
        if cfg.temporal_basis_schema == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA:
            if np.any(np.abs(self.node_eligibility_temporal_mix) > cfg.temporal_mix_clip) or np.any(
                np.abs(self.edge_eligibility_temporal_mix) > cfg.temporal_mix_clip
            ):
                raise ValueError("subject_vm eligibility temporal mix exceeds configured clip")
        elif np.any(self.node_eligibility_fast_value) or np.any(self.eligibility_fast_value) or np.any(
            self.node_eligibility_temporal_mix
        ) or np.any(self.edge_eligibility_temporal_mix) or np.any(
            self.node_policy_eligibility_fast_value
        ) or np.any(self.edge_policy_eligibility_fast_value):
            raise ValueError("scalar subject_vm eligibility cannot carry temporal basis state")
        if (
            cfg.policy_decision_schema == SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA
            and (
                np.any(self.node_policy_eligibility_value)
                or np.any(self.node_policy_eligibility_fast_value)
                or np.any(self.node_policy_eligibility_age)
                or np.any(self.edge_policy_eligibility_value)
                or np.any(self.edge_policy_eligibility_fast_value)
                or np.any(self.edge_policy_eligibility_age)
            )
        ):
            raise ValueError(
                "disabled policy-decision eligibility cannot carry dynamic state"
            )
        if np.any(self.node_eligibility_age > cfg.max_age_ticks) or np.any(
            self.eligibility_age > cfg.max_age_ticks
        ) or np.any(self.node_policy_eligibility_age > cfg.max_age_ticks) or np.any(
            self.edge_policy_eligibility_age > cfg.max_age_ticks
        ):
            raise ValueError("subject_vm local eligibility age exceeds configured horizon")
        if np.any(self.node_plasticity_flags & ~SUPPORTED_PLASTICITY_FLAGS) or np.any(
            self.plasticity_flags & ~SUPPORTED_PLASTICITY_FLAGS
        ):
            raise ValueError("subject_vm local eligibility has unsupported flags")
        node_active = (self.node_eligibility_value != 0.0) | (self.node_eligibility_fast_value != 0.0)
        policy_node_active = (self.node_policy_eligibility_value != 0.0) | (
            self.node_policy_eligibility_fast_value != 0.0
        )
        policy_edge_active = (self.edge_policy_eligibility_value != 0.0) | (
            self.edge_policy_eligibility_fast_value != 0.0
        )
        edge_active = (self.eligibility_value != 0.0) | (self.eligibility_fast_value != 0.0)
        if np.any(node_active & ~self.node_expressed) or np.any(
            node_active
            & ((self.node_plasticity_flags & LOCAL_ELIGIBILITY_FLAG) == 0)
        ):
            raise ValueError("node eligibility requires an expressed flagged node")
        if np.any(policy_node_active & ~self.node_expressed) or np.any(
            policy_node_active
            & ((self.node_plasticity_flags & LOCAL_ELIGIBILITY_FLAG) == 0)
        ):
            raise ValueError("policy-decision eligibility requires an expressed flagged node")
        if cfg.policy_decision_schema == SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA:
            if np.any(policy_node_active & (self.node_output_port < 0)):
                raise ValueError("output-only policy-decision eligibility requires an Action-output node")
            if np.any(policy_edge_active):
                raise ValueError("output-only policy-decision eligibility cannot carry edge state")
        if np.any(policy_edge_active & ~self.edge_expressed) or np.any(
            policy_edge_active & ((self.plasticity_flags & LOCAL_ELIGIBILITY_FLAG) == 0)
        ):
            raise ValueError("policy-decision edge eligibility requires an expressed flagged edge")
        if np.any(edge_active & ~self.edge_expressed) or np.any(
            edge_active & ((self.plasticity_flags & LOCAL_ELIGIBILITY_FLAG) == 0)
        ):
            raise ValueError("edge eligibility requires an expressed flagged edge")
        zero_nodes = (self.node_eligibility_value == 0.0) & (self.node_eligibility_fast_value == 0.0)
        zero_policy_nodes = (self.node_policy_eligibility_value == 0.0) & (
            self.node_policy_eligibility_fast_value == 0.0
        )
        zero_edges = (self.eligibility_value == 0.0) & (self.eligibility_fast_value == 0.0)
        zero_policy_edges = (self.edge_policy_eligibility_value == 0.0) & (
            self.edge_policy_eligibility_fast_value == 0.0
        )
        if np.any(self.node_eligibility_age[zero_nodes] != 0) or np.any(
            self.eligibility_age[zero_edges] != 0
        ) or np.any(self.node_policy_eligibility_age[zero_policy_nodes] != 0) or np.any(
            self.edge_policy_eligibility_age[zero_policy_edges] != 0
        ):
            raise ValueError("zero local eligibility must have zero age")
        occupied_ticks = self.eligibility_last_tick[self.occupied]
        empty_ticks = self.eligibility_last_tick[~self.occupied]
        if np.any(occupied_ticks < -1) or np.any(empty_ticks != -1):
            raise ValueError("subject_vm local eligibility tick ownership is invalid")

    def _validate_epistemic_readback_projection(self) -> None:
        ports = np.asarray(self.node_epistemic_query_port, dtype=np.int16)
        query_gates = np.asarray(self.node_epistemic_query_gate, dtype=np.float32)
        request_gates = np.asarray(self.node_epistemic_request_gate, dtype=np.float32)
        if np.any(~np.isfinite(query_gates)) or np.any(~np.isfinite(request_gates)):
            raise ValueError("subject_vm epistemic readback gates must be finite")
        if self.cfg.epistemic_readback.enabled:
            if np.any((ports < -1) | (ports >= int(self.cfg.epistemic_readback.query_width))):
                raise ValueError("subject_vm epistemic query port is outside packet width")
            if np.any((ports < 0) & (query_gates != 0.0)):
                raise ValueError("disabled epistemic query path requires zero query gate")
            if np.any((ports >= 0) & ~self.node_expressed):
                raise ValueError("unexpressed node cannot own epistemic query port")
            if np.any((request_gates != 0.0) & ~self.node_expressed):
                raise ValueError("unexpressed node cannot own epistemic request gate")
            query_count = np.sum(self.node_expressed & (ports >= 0), axis=1)
            request_count = np.sum(self.node_expressed & (request_gates != 0.0), axis=1)
            if np.any(query_count > int(self.cfg.epistemic_readback.max_query_paths)):
                raise ValueError("subject_vm epistemic query active path count exceeds config")
            if np.any(request_count > int(self.cfg.epistemic_readback.max_request_paths)):
                raise ValueError("subject_vm epistemic request active path count exceeds config")
        elif (
            np.any(ports != -1)
            or np.any(query_gates != 0.0)
            or np.any(request_gates != 0.0)
        ):
            raise ValueError("disabled subject_vm epistemic readback cannot retain readout structure")


    def _validate_prediction_projection(self) -> None:
        ports = np.asarray(self.node_prediction_port, dtype=np.int16)
        gates = np.asarray(self.node_prediction_gate, dtype=np.float32)
        if np.any(~np.isfinite(gates)):
            raise ValueError("subject_vm prediction gates must be finite")
        active = self.node_expressed & (ports >= 0)
        if self.cfg.prediction.enabled:
            if np.any((ports < 0) & (gates != 0.0)):
                raise ValueError("disabled subject_vm prediction path requires zero gate")
            if np.any(active & (ports >= SUBJECT_VM_MODULATION_FACT_WIDTH)):
                raise ValueError("subject_vm prediction port is outside Objective-Fact width")
            if np.any((ports >= 0) & ~self.node_expressed):
                raise ValueError("unexpressed subject_vm node cannot own prediction port")
            if np.any(active & (self.node_output_port >= 0)):
                raise ValueError("P1 prediction readout node cannot directly own Action output")
            if np.any(active & (self.node_modulation_gate != 0.0)):
                raise ValueError("P1 prediction readout node cannot also own value modulation")
            counts = np.sum(active & (gates != 0.0), axis=1)
            if np.any(counts > int(self.cfg.prediction.max_active_paths)):
                raise ValueError("subject_vm prediction active path count exceeds config")
        elif np.any(ports != -1) or np.any(gates != 0.0):
            raise ValueError("disabled subject_vm prediction cannot retain prediction readout structure")

    def validate_internal(self) -> None:
        expected_structured_width = (
            SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH
            if self.cfg.structured_operation_field_readout.enabled
            else 0
        )
        if self.node_structured_operation_field_readout_coeff.shape != (
            self.entity_capacity,
            self.node_capacity,
            expected_structured_width,
        ):
            raise ValueError("subject_vm structured operation field coefficient shape drifted")
        if np.any(~np.isfinite(self.node_structured_operation_field_readout_coeff)):
            raise ValueError("subject_vm structured operation field coefficients must be finite")
        occupied = self.occupied
        if np.any(self.owner_entity_id[occupied] == 0) or np.any(
            self.owner_subject_id[occupied] == 0
        ):
            raise ValueError("occupied subject_vm rows require stable owners")
        if np.any(self.owner_entity_id[~occupied] != 0) or np.any(
            self.owner_subject_id[~occupied] != 0
        ):
            raise ValueError("empty subject_vm rows cannot retain owners")
        if self.node_capacity:
            valid_regions = self.node_region[occupied] < len(self.cfg.regions)
            if not np.all(valid_regions):
                raise ValueError("subject_vm node region is outside configured partitions")
        expressed_edges = self.edge_expressed
        if np.any(expressed_edges):
            source = self.edge_source[expressed_edges]
            target = self.edge_target[expressed_edges]
            if np.any(source < 0) or np.any(source >= self.node_capacity):
                raise ValueError("expressed subject_vm edge source is invalid")
            if np.any(target < 0) or np.any(target >= self.node_capacity):
                raise ValueError("expressed subject_vm edge target is invalid")
        if self.cfg.topology_evolution.enabled:
            occupied_rows = np.flatnonzero(occupied)
            if occupied_rows.size:
                node_counts = np.count_nonzero(self.node_expressed[occupied_rows], axis=1)
                edge_counts = np.count_nonzero(self.edge_expressed[occupied_rows], axis=1)
                if np.any(node_counts > int(self.cfg.topology_evolution.max_expressed_nodes)):
                    raise ValueError("subject_vm expressed node count exceeds topology bound")
                if np.any(edge_counts > int(self.cfg.topology_evolution.max_expressed_edges)):
                    raise ValueError("subject_vm expressed edge count exceeds topology bound")
        if self.cfg.eligibility_enabled:
            self._validate_local_eligibility()
        elif (
            np.any(self.node_eligibility_value)
            or np.any(self.node_eligibility_age)
            or np.any(self.node_policy_eligibility_value)
            or np.any(self.node_policy_eligibility_fast_value)
            or np.any(self.node_policy_eligibility_age)
            or np.any(self.edge_policy_eligibility_value)
            or np.any(self.edge_policy_eligibility_fast_value)
            or np.any(self.edge_policy_eligibility_age)
            or np.any(self.node_eligibility_gate)
            or np.any(self.node_plasticity_flags)
            or np.any(self.eligibility_value)
            or np.any(self.eligibility_age)
            or np.any(self.edge_eligibility_gate)
            or np.any(self.eligibility_last_tick != -1)
        ):
            raise ValueError(
                "Stage-1/2/3A subject_vm cannot contain local eligibility state"
            )
        if self.cfg.schema not in {
            SUBJECT_VM_STAGE3_SCHEMA,
            SUBJECT_VM_STAGE3B_SCHEMA,
            SUBJECT_VM_STAGE3B2_SCHEMA,
    SUBJECT_VM_STAGE3B3_SCHEMA,
    SUBJECT_VM_STAGE3C1_SCHEMA,
    SUBJECT_VM_STAGE3C2_SCHEMA,
    SUBJECT_VM_STAGE3C3_SCHEMA,
    SUBJECT_VM_STAGE3C4_SCHEMA,
    SUBJECT_VM_STAGE3C5_SCHEMA,
        } and (
            np.any(self.node_trace_port != -1) or np.any(self.node_trace_gate != 0.0)
        ):
            raise ValueError("Stage-1/2 subject_vm cannot contain token readouts")
        valid_feedback = np.asarray(self.feedback_valid, dtype=bool)
        if np.any(valid_feedback & ~occupied):
            raise ValueError("empty subject_vm row cannot retain feedback state")
        if np.any(~np.isfinite(self.feedback_fact)):
            raise ValueError("subject_vm feedback facts must be finite")
        if np.any(valid_feedback):
            if np.any(self.feedback_event_id[valid_feedback] == 0):
                raise ValueError("valid subject_vm feedback requires a nonzero event ID")
            if np.any(self.feedback_event_tick[valid_feedback] < 0):
                raise ValueError("valid subject_vm feedback requires a nonnegative event tick")
            action = self.feedback_action_id[valid_feedback]
            if np.any(action < 0) or np.any(action >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
                raise ValueError("valid subject_vm feedback action is outside the Action width")
        invalid_feedback = ~valid_feedback
        if (
            np.any(self.feedback_event_id[invalid_feedback] != 0)
            or np.any(self.feedback_event_tick[invalid_feedback] != -1)
            or np.any(self.feedback_action_id[invalid_feedback] != -1)
            or np.any(self.feedback_fact[invalid_feedback] != 0.0)
        ):
            raise ValueError("invalid subject_vm feedback carrier must be exactly empty")
        if not self.cfg.feedback_ingress.enabled and np.any(valid_feedback):
            raise ValueError("disabled subject_vm feedback ingress cannot retain feedback state")
        self._validate_signal_projection()
        self._validate_epistemic_readback_projection()
        self._validate_prediction_projection()
        self._validate_feedback_learned_deltas()
        if self.cfg.activation_enabled:
            self._validate_stage2_nodes()
            self._validate_stage2_edges()

    def validate_owners(
        self,
        alive: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> None:
        alive = np.asarray(alive, dtype=bool)
        entity_ids = np.asarray(entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(subject_ids, dtype=np.uint64)
        if alive.shape != (self.entity_capacity,):
            raise ValueError("subject_vm owner validation capacity mismatch")
        if not np.array_equal(self.occupied, alive):
            raise ValueError("subject_vm occupancy must match entity occupancy")
        rows = np.flatnonzero(alive)
        if not np.array_equal(self.owner_entity_id[rows], entity_ids[rows]):
            raise ValueError("subject_vm entity ownership is stale")
        if not np.array_equal(self.owner_subject_id[rows], subject_ids[rows]):
            raise ValueError("subject_vm subject ownership is stale")
        self.validate_internal()

    def has_expressed_graph(self, rows: np.ndarray) -> bool:
        normalized = self._rows(rows)
        if normalized.size == 0:
            return False
        return bool(
            np.any(self.node_expressed[normalized])
            or np.any(self.edge_expressed[normalized])
        )

    def region_usage(self) -> tuple[SubjectVMRegionUsage, ...]:
        usage: list[SubjectVMRegionUsage] = []
        for region_index, region in enumerate(self.cfg.regions):
            node_mask = self.occupied[:, None] & (self.node_region == region_index)
            edge_mask = self.occupied[:, None] & (self.edge_region == region_index)
            expressed_nodes = node_mask & self.node_expressed
            expressed_edges = edge_mask & self.edge_expressed
            retained = int(np.count_nonzero(self.node_state[expressed_nodes]))
            cross = 0
            rows, edges = np.nonzero(expressed_edges)
            if rows.size:
                sources = self.edge_source[rows, edges]
                targets = self.edge_target[rows, edges]
                cross = int(
                    np.count_nonzero(
                        self.node_region[rows, sources]
                        != self.node_region[rows, targets]
                    )
                )
            occupied_count = int(self.occupied.sum())
            usage.append(
                SubjectVMRegionUsage(
                    region=region.name,
                    node_capacity=occupied_count * int(region.node_capacity),
                    expressed_nodes=int(expressed_nodes.sum()),
                    edge_capacity=occupied_count * int(region.edge_capacity),
                    expressed_edges=int(expressed_edges.sum()),
                    retained_state_values=retained,
                    cross_region_edges=cross,
                )
            )
        return tuple(usage)

    def clone(self) -> "SubjectVMStorage":
        return type(self).from_snapshot(
            self.cfg, self.entity_capacity, self.snapshot_state()
        )


__all__ = [
    "ACTIVATION_PHASE_MASK",
    "LOCAL_ELIGIBILITY_FLAG",
    "STORAGE_SCHEMA",
    "STORAGE_SCHEMA_V1",
    "STORAGE_SCHEMA_V2",
    "STORAGE_SCHEMA_V3",
    "STORAGE_SCHEMA_V4",
    "STORAGE_SCHEMA_V5",
    "STORAGE_SCHEMA_V6",
    "STORAGE_SCHEMA_V7",
    "STORAGE_SCHEMA_V8",
    "STORAGE_SCHEMA_V9",
    "STORAGE_SCHEMA_V10",
    "STORAGE_SCHEMA_V11",
    "STORAGE_SCHEMA_V12",
    "STORAGE_SCHEMA_V13",
    "STORAGE_SCHEMA_V14",
    "STORAGE_SCHEMA_V15",
    "SUPPORTED_OPERATOR_IDS",
    "SubjectVMRegionUsage",
    "SubjectVMStorage",
]
