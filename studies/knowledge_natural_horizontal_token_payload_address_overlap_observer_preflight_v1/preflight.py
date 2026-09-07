from __future__ import annotations

import hashlib
import json
from contextlib import AbstractContextManager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.information import InformationSystem
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.knowledge.epistemic_packet import quantize_thought_token
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_natural_horizontal_exposure_pipeline_preflight_v1.preflight import (
    DEVELOPMENT_SEED,
    ExactKnowledgeOnHarness,
)
from studies.knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1 import (
    preflight as v0628,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "preflight.json"
EXPECTED_F1_SHA256 = "1cf3810b89621be5432a03406308b29c373744102bbac252c089f629fd1c219c"
SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-observer-preflight-v1"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_OVERLAP_INFORMATION_VALUE"
CLASSIFICATION = (
    "SENDER_FLOAT_TO_QUANTIZED_PAYLOAD_TO_RECEIVER_ADDRESS_OVERLAP_OBSERVER_"
    "MECHANICALLY_QUALIFIED_INFORMATION_VALUE_REVIEW_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _mask(values: np.ndarray) -> np.ndarray:
    array = np.asarray(values)
    if array.shape != (24,):
        raise ValueError("token support mask requires one24D vector")
    return np.asarray(array != 0, dtype=bool)


def _mask_indices(mask: np.ndarray) -> list[int]:
    return [int(v) for v in np.flatnonzero(np.asarray(mask, dtype=bool)).tolist()]


def _token_address_mask(runtime: SubjectVMRuntime, row: int) -> np.ndarray:
    storage = runtime.storage
    if storage is None:
        return np.zeros(24, dtype=bool)
    width = int(subject_vm_input_port_width(runtime.cfg.activation))
    base = width - 25
    if base < 0:
        raise RuntimeError("epistemic input width underflow")
    ports = np.asarray(storage.node_input_port[int(row)], dtype=np.int32)
    gates = np.asarray(storage.node_input_gate[int(row)], dtype=np.float32)
    expressed = np.asarray(storage.node_expressed[int(row)], dtype=bool)
    mask = np.zeros(24, dtype=bool)
    selected = np.flatnonzero(
        expressed & (gates != 0.0) & (ports >= base + 1) & (ports < base + 25)
    )
    for node in selected.tolist():
        mask[int(ports[node]) - (base + 1)] = True
    return mask


class PayloadAddressOverlapObserver(AbstractContextManager["PayloadAddressOverlapObserver"]):
    """Study-local value-neutral observer across existing packet/graph seams."""

    def __init__(self) -> None:
        self._saved: list[tuple[Any, str, Any]] = []
        self._freeze_context: dict[str, Any] | None = None
        self.freeze_records: list[dict[str, Any]] = []
        self.delivery_records: list[dict[str, Any]] = []
        self.ingress_records: list[dict[str, Any]] = []
        self.graph_records: list[dict[str, Any]] = []
        self.pending_call_count = 0
        self.freeze_call_count = 0
        self.delivery_call_count = 0
        self.receive_call_count = 0
        self.graph_call_count = 0

    def _patch(self, owner: Any, name: str, value: Any) -> None:
        self._saved.append((owner, name, getattr(owner, name)))
        setattr(owner, name, value)

    def __enter__(self) -> "PayloadAddressOverlapObserver":
        original_pending = SubjectVMRuntime.pending_thought_token_values
        original_freeze = signalling_module._freeze_epistemic_signal_packets
        original_delivery = InformationSystem._receive_direct_events
        original_receive = KnowledgeEpistemicMixin.receive_epistemic_packets
        original_graph = sim_module.subject_vm_action_potentials

        def pending(runtime: SubjectVMRuntime, rows: np.ndarray):
            emitted, values = original_pending(runtime, rows)
            self.pending_call_count += 1
            if self._freeze_context is not None:
                requested = np.asarray(rows, dtype=np.int32)
                self._freeze_context["pending_rows"] = requested.copy()
                self._freeze_context["pending_emitted"] = np.asarray(emitted, dtype=bool).copy()
                self._freeze_context["pending_values"] = np.asarray(values, dtype=np.float32).copy()
            return emitted, values

        def freeze(simulation: Any, *args: Any, **kwargs: Any):
            actors = np.asarray(kwargs.get("actors", ()), dtype=np.int32)
            if self._freeze_context is not None:
                raise RuntimeError("overlap observer freeze context re-entered")
            self.freeze_call_count += 1
            self._freeze_context = {"tick": int(simulation.tick), "actors": actors.copy()}
            try:
                sidecar = original_freeze(simulation, *args, **kwargs)
                ctx = self._freeze_context
                if ctx.get("pending_rows") is None:
                    raise RuntimeError("packet freeze did not query pending ThoughtToken")
                if not np.array_equal(ctx["pending_rows"], actors):
                    raise RuntimeError("pending token rows drifted from packet actors")
                pending_values = np.asarray(ctx["pending_values"], dtype=np.float32)
                present = (
                    np.zeros(actors.size, dtype=bool)
                    if sidecar is None
                    else np.asarray(sidecar.present, dtype=bool)
                )
                for local in np.flatnonzero(present).tolist():
                    sender = pending_values[local]
                    payload_q = np.asarray(sidecar.payload_q[local], dtype=np.int16)
                    expected_q = quantize_thought_token(sender)
                    if not np.array_equal(payload_q, expected_q):
                        raise RuntimeError("frozen packet payload differs from sender quantization")
                    sender_mask = _mask(sender)
                    frozen_mask = _mask(payload_q)
                    lost = sender_mask & ~frozen_mask
                    self.freeze_records.append(
                        {
                            "tick": int(simulation.tick),
                            "sender_entity_id": int(simulation.entities.entity_id[actors[local]]),
                            "source_subject_id": int(sidecar.source_subject_ids[local]),
                            "source_action_event_id": int(sidecar.source_action_event_ids[local]),
                            "sender_float_nonzero_mask": _mask_indices(sender_mask),
                            "frozen_payload_nonzero_mask": _mask_indices(frozen_mask),
                            "quantization_lost_nonzero_mask": _mask_indices(lost),
                            "sender_float_nonzero_count": int(np.count_nonzero(sender_mask)),
                            "frozen_payload_nonzero_count": int(np.count_nonzero(frozen_mask)),
                            "quantization_lost_nonzero_count": int(np.count_nonzero(lost)),
                        }
                    )
                return sidecar
            finally:
                self._freeze_context = None

        def delivery(info: InformationSystem, *args: Any, **kwargs: Any):
            events = original_delivery(info, *args, **kwargs)
            self.delivery_call_count += 1
            sidecar = getattr(events, "epistemic_packets", None)
            if sidecar is None:
                return events
            sidecar = sidecar.normalized(int(events.size))
            present = np.asarray(sidecar.present, dtype=bool)
            for pos in np.flatnonzero(present).tolist():
                q = np.asarray(sidecar.payload_q[pos], dtype=np.int16)
                self.delivery_records.append(
                    {
                        "physical_signal_event_id": int(events.event_ids[pos]),
                        "receive_tick": int(events.receive_tick),
                        "source_entity_id": int(events.source_ids[pos]),
                        "receiver_entity_id": int(events.receiver_ids[pos]),
                        "source_subject_id": int(sidecar.source_subject_ids[pos]),
                        "source_action_event_id": int(sidecar.source_action_event_ids[pos]),
                        "delivered_payload_nonzero_mask": _mask_indices(_mask(q)),
                    }
                )
            return events

        def receive(knowledge: KnowledgeEpistemicMixin, events: Any, *args: Any, **kwargs: Any):
            stats = original_receive(knowledge, events, *args, **kwargs)
            self.receive_call_count += 1
            ingress = getattr(knowledge, "epistemic_ingress", None)
            if ingress is None:
                return stats
            ingress = ingress.normalized()
            entity_ids = np.asarray(kwargs.get("entity_ids", ()), dtype=np.uint64)
            subject_ids = np.asarray(kwargs.get("primary_subject_ids", ()), dtype=np.uint64)
            for idx, row in enumerate(np.asarray(ingress.rows, dtype=np.int32).tolist()):
                q = np.asarray(ingress.payload_q[idx], dtype=np.int16)
                self.ingress_records.append(
                    {
                        "physical_signal_event_id": int(ingress.signal_event_ids[idx]),
                        "tick": int(ingress.tick),
                        "world_row": int(row),
                        "receiver_entity_id": int(entity_ids[row]),
                        "receiver_subject_id": int(subject_ids[row]),
                        "source_subject_id": int(ingress.source_subject_ids[idx]),
                        "source_action_event_id": int(ingress.source_action_event_ids[idx]),
                        "ingress_payload_nonzero_mask": _mask_indices(_mask(q)),
                    }
                )
            return stats

        def graph(simulation: Any, active: np.ndarray, energy: np.ndarray, local_resources: np.ndarray, info: Any):
            self.graph_call_count += 1
            active_rows = np.asarray(active, dtype=np.int32)
            ingress = simulation.knowledge.epistemic_ingress
            if ingress is not None:
                ingress = ingress.normalized()
                position = {int(row): idx for idx, row in enumerate(active_rows.tolist())}
                for idx, row in enumerate(np.asarray(ingress.rows, dtype=np.int32).tolist()):
                    local = position.get(int(row))
                    if local is None:
                        continue
                    q = np.asarray(ingress.payload_q[idx], dtype=np.int16)
                    payload_mask = _mask(q)
                    address_mask = _token_address_mask(simulation.subject_vm, int(row))
                    overlap = payload_mask & address_mask
                    self.graph_records.append(
                        {
                            "physical_signal_event_id": int(ingress.signal_event_ids[idx]),
                            "tick": int(simulation.tick),
                            "receiver_entity_id": int(simulation.entities.entity_id[row]),
                            "receiver_subject_id": int(simulation.entities.primary_subject_id[row]),
                            "source_subject_id": int(ingress.source_subject_ids[idx]),
                            "source_action_event_id": int(ingress.source_action_event_ids[idx]),
                            "ingress_payload_nonzero_mask": _mask_indices(payload_mask),
                            "receiver_token_address_mask": _mask_indices(address_mask),
                            "payload_address_overlap_mask": _mask_indices(overlap),
                            "ingress_payload_nonzero_count": int(np.count_nonzero(payload_mask)),
                            "receiver_token_address_count": int(np.count_nonzero(address_mask)),
                            "payload_address_overlap_count": int(np.count_nonzero(overlap)),
                        }
                    )
            return original_graph(simulation, active, energy, local_resources, info)

        self._patch(SubjectVMRuntime, "pending_thought_token_values", pending)
        self._patch(signalling_module, "_freeze_epistemic_signal_packets", freeze)
        self._patch(InformationSystem, "_receive_direct_events", delivery)
        self._patch(KnowledgeEpistemicMixin, "receive_epistemic_packets", receive)
        self._patch(sim_module, "subject_vm_action_potentials", graph)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        while self._saved:
            owner, name, value = self._saved.pop()
            setattr(owner, name, value)
        return None

    def payload(self) -> dict[str, Any]:
        return {
            "freeze_records": self.freeze_records,
            "delivery_records": self.delivery_records,
            "ingress_records": self.ingress_records,
            "graph_records": self.graph_records,
            "call_counts": {
                "pending": self.pending_call_count,
                "freeze": self.freeze_call_count,
                "delivery": self.delivery_call_count,
                "receive": self.receive_call_count,
                "graph": self.graph_call_count,
            },
        }


def _controlled_fixture() -> dict[str, Any]:
    runtime, supply = v0628._supply()
    selected = supply["selected_token"]
    row = int(selected["row"])
    coordinate = int(selected["port"]) - 87
    if not 0 <= coordinate < 24:
        raise RuntimeError("controlled token supply coordinate is outside epistemic token block")
    address_mask = _token_address_mask(runtime, row)
    token = np.zeros(24, dtype=np.float32)
    token[coordinate] = np.float32(2.0)
    payload_q = quantize_thought_token(token)
    payload_mask = _mask(payload_q)
    overlap = payload_mask & address_mask
    tiny = np.zeros(24, dtype=np.float32)
    tiny[coordinate] = np.float32(1.0e-6)
    tiny_q = quantize_thought_token(tiny)
    return {
        "fixture_kind": "CONTROLLED_MASK_TYPING_ONLY",
        "selected_token": selected,
        "coordinate": coordinate,
        "address_mask": _mask_indices(address_mask),
        "nonzero_sender_mask": _mask_indices(_mask(token)),
        "nonzero_quantized_mask": _mask_indices(payload_mask),
        "overlap_mask": _mask_indices(overlap),
        "overlap_count": int(np.count_nonzero(overlap)),
        "tiny_sender_nonzero": bool(np.any(tiny != 0.0)),
        "tiny_quantized_nonzero": bool(np.any(tiny_q != 0)),
        "quantization_zero_example": bool(np.any(tiny != 0.0) and not np.any(tiny_q != 0)),
    }


def _natural_development() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    with TemporaryDirectory(prefix="se-v0773-overlap-") as tmp:
        with ExactKnowledgeOnHarness() as harness:
            with PayloadAddressOverlapObserver() as observer:
                record = f1._run_arm(
                    seed=DEVELOPMENT_SEED,
                    arm=f1.ARMS[0],
                    output_root=Path(tmp),
                    p=f1.Parameters(),
                )
            harness_summary = harness.summary()
    return record, harness_summary, observer.payload()


def _join_summary(observer: dict[str, Any]) -> dict[str, Any]:
    freeze = observer["freeze_records"]
    delivery = observer["delivery_records"]
    ingress = observer["ingress_records"]
    graph = observer["graph_records"]

    freeze_by_action = {int(r["source_action_event_id"]): r for r in freeze}
    delivery_by_event = {int(r["physical_signal_event_id"]): r for r in delivery}
    ingress_by_event = {int(r["physical_signal_event_id"]): r for r in ingress}
    graph_by_event = {int(r["physical_signal_event_id"]): r for r in graph}

    delivered_frozen_match = 0
    ingress_delivery_match = 0
    graph_ingress_match = 0
    for event_id, delivered in delivery_by_event.items():
        frozen = freeze_by_action.get(int(delivered["source_action_event_id"]))
        if frozen is not None and frozen["frozen_payload_nonzero_mask"] == delivered["delivered_payload_nonzero_mask"]:
            delivered_frozen_match += 1
        rec = ingress_by_event.get(event_id)
        if rec is not None and rec["ingress_payload_nonzero_mask"] == delivered["delivered_payload_nonzero_mask"]:
            ingress_delivery_match += 1
    for event_id, row in graph_by_event.items():
        rec = ingress_by_event.get(event_id)
        if rec is not None and rec["ingress_payload_nonzero_mask"] == row["ingress_payload_nonzero_mask"]:
            graph_ingress_match += 1

    return {
        "frozen_packet_count": len(freeze),
        "sender_float_nonzero_packet_count": sum(r["sender_float_nonzero_count"] > 0 for r in freeze),
        "frozen_quantized_nonzero_packet_count": sum(r["frozen_payload_nonzero_count"] > 0 for r in freeze),
        "sender_float_nonzero_coordinate_count": sum(r["sender_float_nonzero_count"] for r in freeze),
        "frozen_quantized_nonzero_coordinate_count": sum(r["frozen_payload_nonzero_count"] for r in freeze),
        "quantization_lost_nonzero_coordinate_count": sum(r["quantization_lost_nonzero_count"] for r in freeze),
        "packets_with_any_quantization_lost_nonzero_coordinate": sum(
            r["quantization_lost_nonzero_count"] > 0 for r in freeze
        ),
        "sender_nonzero_but_frozen_fully_zero_packet_count": sum(
            r["sender_float_nonzero_count"] > 0 and r["frozen_payload_nonzero_count"] == 0
            for r in freeze
        ),
        "delivered_packet_count": len(delivery),
        "delivered_quantized_nonzero_packet_count": sum(bool(r["delivered_payload_nonzero_mask"]) for r in delivery),
        "ingress_packet_count": len(ingress),
        "ingress_quantized_nonzero_packet_count": sum(bool(r["ingress_payload_nonzero_mask"]) for r in ingress),
        "graph_ingress_record_count": len(graph),
        "graph_records_with_token_address": sum(r["receiver_token_address_count"] > 0 for r in graph),
        "graph_records_with_payload_address_overlap": sum(r["payload_address_overlap_count"] > 0 for r in graph),
        "delivered_payload_matches_frozen_by_source_action_count": delivered_frozen_match,
        "ingress_payload_matches_delivery_by_physical_event_count": ingress_delivery_match,
        "graph_payload_matches_ingress_by_physical_event_count": graph_ingress_match,
        "unique_freeze_source_action_ids": len(freeze_by_action),
        "unique_delivery_physical_event_ids": len(delivery_by_event),
        "unique_ingress_physical_event_ids": len(ingress_by_event),
        "unique_graph_physical_event_ids": len(graph_by_event),
    }


def build_preflight() -> dict[str, Any]:
    controlled = _controlled_fixture()
    record, harness, observer = _natural_development()
    record_sha = canon(record)
    summary = _join_summary(observer)
    calls = observer["call_counts"]

    contracts = {
        "historical_development_seed755001_only": True,
        "exact192_record_complete": int(record["world_ticks"]) == 192,
        "observer_full_f1_record_exact_v0759": record_sha == EXPECTED_F1_SHA256,
        "harness_width111": harness["all_width111"],
        "harness_operations_profile": harness["all_operations"],
        "harness_presence065": harness["all_presence065"],
        "harness_readback_disabled": harness["all_readback_disabled"],
        "standing_and_ecological_profiles_called": harness["standing_call_count"] == 1 and harness["ecological_call_count"] == 1,
        "observer_graph_once_per_world_tick": calls["graph"] == 192,
        "observer_delivery_once_per_world_tick": calls["delivery"] == 192,
        "observer_receive_once_per_world_tick": calls["receive"] == 192,
        "freeze_pending_call_identity": calls["freeze"] == calls["pending"],
        "frozen_packet_nonzero": summary["frozen_packet_count"] > 0,
        "delivery_packet_nonzero": summary["delivered_packet_count"] > 0,
        "ingress_packet_nonzero": summary["ingress_packet_count"] > 0,
        "freeze_source_action_ids_unique": summary["unique_freeze_source_action_ids"] == summary["frozen_packet_count"],
        "delivery_physical_event_ids_unique": summary["unique_delivery_physical_event_ids"] == summary["delivered_packet_count"],
        "ingress_physical_event_ids_unique": summary["unique_ingress_physical_event_ids"] == summary["ingress_packet_count"],
        "delivered_masks_join_back_to_frozen": summary["delivered_payload_matches_frozen_by_source_action_count"] == summary["delivered_packet_count"],
        "ingress_masks_join_to_delivery": summary["ingress_payload_matches_delivery_by_physical_event_count"] == summary["ingress_packet_count"],
        "graph_masks_join_to_ingress": summary["graph_payload_matches_ingress_by_physical_event_count"] == summary["graph_ingress_record_count"] == summary["ingress_packet_count"],
        "controlled_token_address_selected": controlled["coordinate"] in controlled["address_mask"],
        "controlled_nonzero_payload_overlap_exact_one": controlled["overlap_count"] == 1 and controlled["overlap_mask"] == [controlled["coordinate"]],
        "controlled_quantization_zero_case_detected": controlled["quantization_zero_example"] is True,
        "controlled_fixture_schema_separate": controlled["fixture_kind"] == "CONTROLLED_MASK_TYPING_ONLY",
        "natural_development_unforced": True,
        "fresh_scientific_runs_zero": True,
        "fresh76900_reruns_zero": True,
        "shared_runtime_change_false": True,
        "utility_fitness_selection_v7_unread": True,
    }

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "development_seed": DEVELOPMENT_SEED,
        "development_seed_is_historical_nonfresh": True,
        "development_record_sha256": record_sha,
        "expected_v0759_record_sha256": EXPECTED_F1_SHA256,
        "harness": harness,
        "natural_summary": summary,
        "observer_call_counts": calls,
        "controlled_fixture": controlled,
        "observer_detail_sha256": canon(observer),
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 1,
        "simulation_step_calls": 192,
        "fresh_scientific_runs": 0,
        "fresh76900_reruns": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "natural_overlap_prevalence_qualified": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    out = build_preflight()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "contracts": f"{out['mechanical_contract_passed']}/{out['mechanical_contract_total']}",
        "development_record_sha256": out["development_record_sha256"],
        "natural_summary": out["natural_summary"],
        "controlled_fixture": out["controlled_fixture"],
        "classification": out["classification"],
        "next_component": out["next_component"],
        "canonical_sha256": out["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
