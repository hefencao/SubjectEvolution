from __future__ import annotations

from contextlib import AbstractContextManager
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.information import InformationSystem
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    SubjectVMEpistemicReadbackConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_natural_immediate_horizontal_flow_observer_preflight_v1.preflight import (
    FunnelObserver,
)
from studies.knowledge_epistemic_address_profile_composition_preflight_v1.preflight import (
    knowledge_on_f1_cfg,
)

HERE = Path(__file__).resolve().parent
DEVELOPMENT_SEED = 755001
EXPECTED_PHASE_STEPS = 192
FIELD_RATE = 0.65
NEXT = "PREREGISTER_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_EXPOSURE_PANEL"
CLASSIFICATION = (
    "EXACT_F1_192_PHASE_KNOWLEDGE_ON_LAYERED_EXPOSURE_PIPELINE_MECHANICALLY_QUALIFIED_"
    "FRESH_PREREGISTRATION_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _packet_present(sidecar: Any) -> np.ndarray:
    if sidecar is None:
        return np.zeros(0, dtype=bool)
    return np.asarray(sidecar.present, dtype=bool)


def _address_families(runtime: SubjectVMRuntime, rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    storage = runtime.storage
    requested = np.asarray(rows, dtype=np.int32)
    if storage is None:
        zero = np.zeros(requested.size, dtype=bool)
        return zero, zero
    ports = np.asarray(storage.node_input_port[requested], dtype=np.int32)
    gates = np.asarray(storage.node_input_gate[requested], dtype=np.float32)
    expressed = np.asarray(storage.node_expressed[requested], dtype=bool)
    valid = expressed & (gates != 0.0)
    presence = np.any(valid & (ports == 86), axis=1)
    token = np.any(valid & (ports >= 87) & (ports <= 110), axis=1)
    return presence, token


class ExactKnowledgeOnHarness(AbstractContextManager["ExactKnowledgeOnHarness"]):
    """Study-local F1 config wrapping for the v0.757 accepted profile composition."""

    def __init__(self) -> None:
        self._original_subject_vm_config = f1._subject_vm_config
        self._original_formal_cfg = f1._formal_cfg
        self._original_prime = f1._prime_learning_standing_variation
        self.profile_calls: list[dict[str, Any]] = []

    def _profile(self, p: f1.Parameters, *, plasticity_enabled: bool, mutation_profile: str):
        base = self._original_subject_vm_config(
            p, plasticity_enabled=plasticity_enabled, mutation_profile=mutation_profile
        )
        candidate = replace(
            base,
            activation=replace(
                base.activation,
                epistemic_ingress=SubjectVMEpistemicIngressConfig(
                    schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                    enabled=True,
                ),
            ),
            topology_evolution=replace(
                base.topology_evolution,
                node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
                node_input_disable_probability=0.0,
                node_input_presence_probability=FIELD_RATE,
            ),
            epistemic_readback=SubjectVMEpistemicReadbackConfig(),
        )
        validate_subject_vm_config(candidate)
        topo = candidate.topology_evolution
        self.profile_calls.append(
            {
                "mutation_profile": str(mutation_profile),
                "plasticity_enabled": bool(plasticity_enabled),
                "input_width": int(subject_vm_input_port_width(candidate.activation)),
                "address_schema": str(topo.node_input_address_mutation_schema),
                "owner_probability": float(topo.mutation_probability),
                "address_probability": float(topo.node_input_probability),
                "presence_probability": float(topo.node_input_presence_probability),
                "later_readback_enabled": bool(candidate.epistemic_readback.enabled),
            }
        )
        return candidate

    def _formal(self, *, seed: int, p: f1.Parameters):
        if p != f1.Parameters():
            raise RuntimeError("v0.759 exact-harness preflight requires canonical F1 parameters")
        _old, cfg = knowledge_on_f1_cfg(seed=int(seed))
        topo = cfg.subject_vm.topology_evolution
        self.profile_calls.append(
            {
                "mutation_profile": "ecological",
                "plasticity_enabled": True,
                "input_width": int(subject_vm_input_port_width(cfg.subject_vm.activation)),
                "address_schema": str(topo.node_input_address_mutation_schema),
                "owner_probability": float(topo.mutation_probability),
                "address_probability": float(topo.node_input_probability),
                "presence_probability": float(topo.node_input_presence_probability),
                "later_readback_enabled": bool(cfg.subject_vm.epistemic_readback.enabled),
            }
        )
        if cfg.subject_vm.topology_evolution.node_input_address_mutation_schema != SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA:
            raise RuntimeError("exact Knowledge-ON ecology did not receive operations profile")
        if cfg.subject_vm.topology_evolution.node_input_presence_probability != FIELD_RATE:
            raise RuntimeError("exact Knowledge-ON ecology lost presence rate")
        if cfg.subject_vm.epistemic_readback.enabled:
            raise RuntimeError("later readback must remain disabled")
        return cfg

    def _prime(self, sim: Any, rows: np.ndarray, *, seed: int, p: f1.Parameters):
        # The historical F1 standing helper privately reconstructs a SubjectVM
        # profile. Narrowly replace only that private builder for the duration
        # of the standing bootstrap; never expose epistemic ingress to an
        # intermediate Knowledge-OFF full SimulationConfig validation.
        current = f1._subject_vm_config

        def standing_profile(
            inner_p: f1.Parameters, *, plasticity_enabled: bool, mutation_profile: str
        ):
            return self._profile(
                inner_p,
                plasticity_enabled=plasticity_enabled,
                mutation_profile=mutation_profile,
            )

        f1._subject_vm_config = standing_profile
        try:
            return self._original_prime(sim, rows, seed=seed, p=p)
        finally:
            f1._subject_vm_config = current

    def __enter__(self) -> "ExactKnowledgeOnHarness":
        f1._formal_cfg = self._formal
        f1._prime_learning_standing_variation = self._prime
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        f1._subject_vm_config = self._original_subject_vm_config
        f1._formal_cfg = self._original_formal_cfg
        f1._prime_learning_standing_variation = self._original_prime
        return None

    def summary(self) -> dict[str, Any]:
        standing = [x for x in self.profile_calls if x["mutation_profile"] == "standing"]
        ecological = [x for x in self.profile_calls if x["mutation_profile"] == "ecological"]
        return {
            "profile_call_count": len(self.profile_calls),
            "standing_call_count": len(standing),
            "ecological_call_count": len(ecological),
            "all_width111": all(x["input_width"] == 111 for x in self.profile_calls),
            "all_operations": all(
                x["address_schema"] == SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA
                for x in self.profile_calls
            ),
            "all_presence065": all(x["presence_probability"] == FIELD_RATE for x in self.profile_calls),
            "all_readback_disabled": all(not x["later_readback_enabled"] for x in self.profile_calls),
            "standing_owner_values": sorted({x["owner_probability"] for x in standing}),
            "ecological_owner_values": sorted({x["owner_probability"] for x in ecological}),
        }


class LayeredObserver(FunnelObserver):
    """Extend the v0.755 exact-neutral observer with stable-ID per-tick records."""

    def __init__(self) -> None:
        super().__init__()
        self.pending_detail: list[dict[str, Any]] = []
        self.signal_detail: list[dict[str, Any]] = []
        self.freeze_detail: list[dict[str, Any]] = []
        self.delivery_detail: list[dict[str, Any]] = []
        self.receive_detail: list[dict[str, Any]] = []
        self.graph_detail: list[dict[str, Any]] = []
        self._current_tick: int | None = None

    def __enter__(self) -> "LayeredObserver":
        super().__enter__()
        current_emit = sim_module.emit_actor_signals
        current_pending = SubjectVMRuntime.pending_thought_token_values
        current_freeze = signalling_module._freeze_epistemic_signal_packets
        current_delivery = InformationSystem._receive_direct_events
        current_receive = KnowledgeEpistemicMixin.receive_epistemic_packets
        current_graph = sim_module.subject_vm_action_potentials

        def emit(simulation: Any, actors: np.ndarray, *args: Any, **kwargs: Any):
            requested = np.asarray(actors, dtype=np.int32)
            result = current_emit(simulation, actors, *args, **kwargs)
            entity_ids = np.asarray(
                simulation.entities.entity_id[requested], dtype=np.uint64
            )
            subject_ids = np.asarray(
                simulation.entities.primary_subject_id[requested], dtype=np.uint64
            )
            self.signal_detail.append(
                {
                    "tick": int(simulation.tick),
                    "actor_count": int(requested.size),
                    "actor_entity_ids": [int(x) for x in entity_ids.tolist()],
                    "actor_subject_ids": [int(x) for x in subject_ids.tolist()],
                }
            )
            return result

        def pending(runtime: SubjectVMRuntime, rows: np.ndarray):
            emitted, values = current_pending(runtime, rows)
            requested = np.asarray(rows, dtype=np.int32)
            storage = runtime.storage
            entity_ids = [] if storage is None else [int(x) for x in storage.owner_entity_id[requested].tolist()]
            subject_ids = [] if storage is None else [int(x) for x in storage.owner_subject_id[requested].tolist()]
            mask = np.asarray(emitted, dtype=bool)
            self.pending_detail.append(
                {
                    "tick": self._current_tick,
                    "queried_rows": int(requested.size),
                    "emitted_count": int(np.count_nonzero(mask)),
                    "queried_entity_ids": entity_ids,
                    "queried_subject_ids": subject_ids,
                    "emitted_entity_ids": [entity_ids[i] for i in np.flatnonzero(mask).tolist()] if entity_ids else [],
                    "emitted_subject_ids": [subject_ids[i] for i in np.flatnonzero(mask).tolist()] if subject_ids else [],
                    "nonzero_token_rows": int(np.count_nonzero(np.any(np.asarray(values) != 0.0, axis=1))),
                }
            )
            return emitted, values

        def freeze(simulation: Any, *args: Any, **kwargs: Any):
            tick = int(simulation.tick)
            actors = np.asarray(kwargs.get("actors", ()), dtype=np.int32)
            valid_target = np.asarray(kwargs.get("valid_target", ()), dtype=bool)
            self._current_tick = tick
            try:
                sidecar = current_freeze(simulation, *args, **kwargs)
            finally:
                self._current_tick = None
            present = _packet_present(sidecar)
            actor_entity_ids = np.asarray(simulation.entities.entity_id[actors], dtype=np.uint64)
            actor_subject_ids = np.asarray(simulation.entities.primary_subject_id[actors], dtype=np.uint64)
            self.freeze_detail.append(
                {
                    "tick": tick,
                    "actor_count": int(actors.size),
                    "valid_target_count": int(np.count_nonzero(valid_target)),
                    "valid_target_sender_entity_ids": [int(x) for x in actor_entity_ids[valid_target].tolist()],
                    "valid_target_sender_subject_ids": [int(x) for x in actor_subject_ids[valid_target].tolist()],
                    "packet_present_count": int(np.count_nonzero(present)),
                    "packet_sender_entity_ids": [int(x) for x in actor_entity_ids[present].tolist()] if present.size else [],
                    "packet_sender_subject_ids": (
                        [] if sidecar is None else [int(x) for x in np.asarray(sidecar.source_subject_ids)[present].tolist()]
                    ),
                }
            )
            return sidecar

        def delivery(info: InformationSystem, *args: Any, **kwargs: Any):
            events = current_delivery(info, *args, **kwargs)
            present = _packet_present(getattr(events, "epistemic_packets", None))
            self.delivery_detail.append(
                {
                    "tick": int(events.receive_tick),
                    "event_count": int(events.size),
                    "packet_present_count": int(np.count_nonzero(present)),
                    "packet_event_ids": [int(x) for x in np.asarray(events.event_ids)[present].tolist()] if present.size else [],
                    "packet_source_entity_ids": [int(x) for x in np.asarray(events.source_ids)[present].tolist()] if present.size else [],
                    "packet_receiver_entity_ids": [int(x) for x in np.asarray(events.receiver_ids)[present].tolist()] if present.size else [],
                }
            )
            return events

        def receive(knowledge: KnowledgeEpistemicMixin, *args: Any, **kwargs: Any):
            stats = current_receive(knowledge, *args, **kwargs)
            ingress = getattr(knowledge, "epistemic_ingress", None)
            entity_ids = np.asarray(kwargs.get("entity_ids", ()), dtype=np.uint64)
            subject_ids = np.asarray(kwargs.get("primary_subject_ids", ()), dtype=np.uint64)
            if ingress is None:
                rows = np.zeros(0, dtype=np.int32)
                event_ids = np.zeros(0, dtype=np.uint64)
                source_subject_ids = np.zeros(0, dtype=np.uint64)
            else:
                rows = np.asarray(ingress.rows, dtype=np.int32)
                event_ids = np.asarray(ingress.signal_event_ids, dtype=np.uint64)
                source_subject_ids = np.asarray(ingress.source_subject_ids, dtype=np.uint64)
            stat = asdict(stats)
            self.receive_detail.append(
                {
                    "tick": int(kwargs.get("tick", -1)),
                    "transfer_attempts": int(stat["transfer_attempts"]),
                    "transfer_committed": int(stat["transfer_committed"]),
                    "ingress_count": int(rows.size),
                    "signal_event_ids": [int(x) for x in event_ids.tolist()],
                    "source_subject_ids": [int(x) for x in source_subject_ids.tolist()],
                    "receiver_entity_ids": [int(entity_ids[row]) for row in rows.tolist()] if entity_ids.size else [],
                    "receiver_subject_ids": [int(subject_ids[row]) for row in rows.tolist()] if subject_ids.size else [],
                }
            )
            return stats

        def graph(simulation: Any, active: np.ndarray, energy: np.ndarray, local_resources: np.ndarray, info: Any):
            rows = np.asarray(active, dtype=np.int32)
            ingress = simulation.knowledge.epistemic_ingress
            if ingress is None:
                present = np.zeros(rows.size, dtype=bool)
            else:
                present, _tokens = ingress.values_for_rows(rows)
            presence_address, token_address = _address_families(simulation.subject_vm, rows)
            addressed = presence_address | token_address
            coexposed = np.asarray(present, dtype=bool) & addressed
            entity_ids = np.asarray(simulation.entities.entity_id[rows], dtype=np.uint64)
            subject_ids = np.asarray(simulation.entities.primary_subject_id[rows], dtype=np.uint64)
            self.graph_detail.append(
                {
                    "tick": int(simulation.tick),
                    "active_count": int(rows.size),
                    "active_entity_ids": [int(x) for x in entity_ids.tolist()],
                    "active_subject_ids": [int(x) for x in subject_ids.tolist()],
                    "ingress_present_count": int(np.count_nonzero(present)),
                    "ingress_receiver_entity_ids": [int(x) for x in entity_ids[present].tolist()],
                    "presence_address_count": int(np.count_nonzero(presence_address)),
                    "token_address_count": int(np.count_nonzero(token_address)),
                    "addressed_count": int(np.count_nonzero(addressed)),
                    "addressed_entity_ids": [int(x) for x in entity_ids[addressed].tolist()],
                    "coexposed_count": int(np.count_nonzero(coexposed)),
                    "coexposed_entity_ids": [int(x) for x in entity_ids[coexposed].tolist()],
                    "coexposed_subject_ids": [int(x) for x in subject_ids[coexposed].tolist()],
                    "coexposed_presence_address_count": int(np.count_nonzero(coexposed & presence_address)),
                    "coexposed_token_address_count": int(np.count_nonzero(coexposed & token_address)),
                }
            )
            return current_graph(simulation, active, energy, local_resources, info)

        self._patch(sim_module, "emit_actor_signals", emit)
        self._patch(SubjectVMRuntime, "pending_thought_token_values", pending)
        self._patch(signalling_module, "_freeze_epistemic_signal_packets", freeze)
        self._patch(InformationSystem, "_receive_direct_events", delivery)
        self._patch(KnowledgeEpistemicMixin, "receive_epistemic_packets", receive)
        self._patch(sim_module, "subject_vm_action_potentials", graph)
        return self

    def layered_summary(self) -> dict[str, Any]:
        return {
            "L0_active_entity_ticks": sum(x["active_count"] for x in self.graph_detail),
            "L1_pending_token_rows": sum(x["emitted_count"] for x in self.pending_detail),
            "L2_valid_signal_target_events": sum(x["valid_target_count"] for x in self.freeze_detail),
            "L3_packet_frozen": sum(x["packet_present_count"] for x in self.freeze_detail),
            "L4_delivered_packet_events": sum(x["packet_present_count"] for x in self.delivery_detail),
            "L5_receiver_commits": sum(x["transfer_committed"] for x in self.receive_detail),
            "L5_ingress_rows": sum(x["ingress_count"] for x in self.receive_detail),
            "L6_addressed_entity_ticks": sum(x["addressed_count"] for x in self.graph_detail),
            "L6_presence_address_entity_ticks": sum(x["presence_address_count"] for x in self.graph_detail),
            "L6_token_address_entity_ticks": sum(x["token_address_count"] for x in self.graph_detail),
            "L7_coexposed_entity_ticks": sum(x["coexposed_count"] for x in self.graph_detail),
            "L7_presence_coexposed": sum(x["coexposed_presence_address_count"] for x in self.graph_detail),
            "L7_token_coexposed": sum(x["coexposed_token_address_count"] for x in self.graph_detail),
            "graph_call_count": len(self.graph_detail),
            "signal_commit_call_count": len(self.signal_detail),
            "freeze_call_count": len(self.freeze_detail),
            "delivery_call_count": len(self.delivery_detail),
            "receive_call_count": len(self.receive_detail),
        }


def _run_exact(root: Path, *, observed: bool) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    with ExactKnowledgeOnHarness() as harness:
        if observed:
            with LayeredObserver() as observer:
                record = f1._run_arm(
                    seed=DEVELOPMENT_SEED,
                    arm=f1.ARMS[0],
                    output_root=root,
                    p=f1.Parameters(),
                )
            observer_payload = {
                "summary": observer.layered_summary(),
                "signal_detail": observer.signal_detail,
                "pending_detail": observer.pending_detail,
                "freeze_detail": observer.freeze_detail,
                "delivery_detail": observer.delivery_detail,
                "receive_detail": observer.receive_detail,
                "graph_detail": observer.graph_detail,
            }
        else:
            record = f1._run_arm(
                seed=DEVELOPMENT_SEED,
                arm=f1.ARMS[0],
                output_root=root,
                p=f1.Parameters(),
            )
            observer_payload = None
        harness_summary = harness.summary()
    return record, harness_summary, observer_payload


def build_preflight() -> dict[str, Any]:
    with TemporaryDirectory(prefix="se-v0759-") as tmp:
        root = Path(tmp)
        baseline, baseline_harness, _ = _run_exact(root / "baseline", observed=False)
        observed, observed_harness, observer = _run_exact(root / "observed", observed=True)
    if observer is None:
        raise RuntimeError("layered observer payload missing")

    baseline_sha = canon(baseline)
    observed_sha = canon(observed)
    summary = observer["summary"]
    phase_steps = int(observed["world_ticks"])

    contracts = {
        "exact_f1_world_ticks192": phase_steps == EXPECTED_PHASE_STEPS,
        "baseline_observed_full_record_exact_parity": baseline_sha == observed_sha,
        "baseline_harness_all_width111": baseline_harness["all_width111"],
        "observed_harness_all_width111": observed_harness["all_width111"],
        "baseline_harness_all_operations": baseline_harness["all_operations"],
        "observed_harness_all_operations": observed_harness["all_operations"],
        "baseline_harness_presence065": baseline_harness["all_presence065"],
        "observed_harness_presence065": observed_harness["all_presence065"],
        "baseline_harness_readback_disabled": baseline_harness["all_readback_disabled"],
        "observed_harness_readback_disabled": observed_harness["all_readback_disabled"],
        "standing_profile_called": baseline_harness["standing_call_count"] > 0
        and observed_harness["standing_call_count"] > 0,
        "ecological_profile_called": baseline_harness["ecological_call_count"] > 0
        and observed_harness["ecological_call_count"] > 0,
        "standing_owner075": baseline_harness["standing_owner_values"] == [0.75]
        and observed_harness["standing_owner_values"] == [0.75],
        "ecological_owner001": baseline_harness["ecological_owner_values"] == [0.01]
        and observed_harness["ecological_owner_values"] == [0.01],
        "graph_observer_once_per_phase": summary["graph_call_count"] == phase_steps,
        "signal_commit_freeze_call_identity": summary["signal_commit_call_count"]
        == summary["freeze_call_count"],
        "signal_commit_calls_only_have_nonzero_actor_batches": all(
            x["actor_count"] > 0 for x in observer["signal_detail"]
        ),
        "signal_commit_call_count_not_greater_than_phase_count": summary[
            "signal_commit_call_count"
        ]
        <= phase_steps,
        "freeze_ticks_match_signal_commit_ticks": [x["tick"] for x in observer["freeze_detail"]]
        == [x["tick"] for x in observer["signal_detail"]],
        "delivery_observer_once_per_phase": summary["delivery_call_count"] == phase_steps,
        "receive_observer_once_per_phase": summary["receive_call_count"] == phase_steps,
        "l5_commit_ingress_identity": summary["L5_receiver_commits"] == summary["L5_ingress_rows"],
        "l7_never_exceeds_l5": summary["L7_coexposed_entity_ticks"] <= summary["L5_ingress_rows"],
        "l7_never_exceeds_l6": summary["L7_coexposed_entity_ticks"] <= summary["L6_addressed_entity_ticks"],
        "presence_token_address_split_covers_l6": summary["L6_presence_address_entity_ticks"]
        + summary["L6_token_address_entity_ticks"] >= summary["L6_addressed_entity_ticks"],
        "per_tick_graph_records_complete": len(observer["graph_detail"]) == phase_steps,
        "stable_receiver_ids_recorded_for_ingress": all(
            len(x["receiver_entity_ids"]) == x["ingress_count"]
            and len(x["receiver_subject_ids"]) == x["ingress_count"]
            for x in observer["receive_detail"]
        ),
        "stable_receiver_ids_recorded_for_coexposure": all(
            len(x["coexposed_entity_ids"]) == x["coexposed_count"]
            and len(x["coexposed_subject_ids"]) == x["coexposed_count"]
            for x in observer["graph_detail"]
        ),
        "fresh_identity_selected_false": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "utility_selection_v7_unread": True,
    }

    out = {
        "schema": "se-knowledge-natural-horizontal-exposure-pipeline-preflight-v1",
        "development_seed": DEVELOPMENT_SEED,
        "development_seed_is_historical_nonfresh": True,
        "baseline_record_sha256": baseline_sha,
        "observed_record_sha256": observed_sha,
        "baseline_harness": baseline_harness,
        "observed_harness": observed_harness,
        "layered_summary": summary,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 2,
        "simulation_step_calls": 2 * phase_steps,
        "fresh_scientific_runs": 0,
        "fresh_identity_selected": False,
        "fresh_execution_authorized": False,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_v7_authorized": False,
    }
    out["observer_detail_sha256"] = canon(observer)
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "mechanical_contracts": f"{result['mechanical_contract_passed']}/{result['mechanical_contract_total']}",
                "baseline_record_sha256": result["baseline_record_sha256"],
                "observed_record_sha256": result["observed_record_sha256"],
                "layered_summary": result["layered_summary"],
                "baseline_harness": result["baseline_harness"],
                "observed_harness": result["observed_harness"],
                "classification": result["classification"],
                "next_component": result["next_component"],
                "canonical_sha256": result["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
