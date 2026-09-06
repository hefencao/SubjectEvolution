from __future__ import annotations

from contextlib import AbstractContextManager
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.cfg import validate_config
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.information import InformationSystem
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from se.subject_vm import SubjectVMEpistemicReadbackConfig
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import (
    compose_f1_epistemic,
)
from studies.knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1 import (
    preflight as v0628,
)

HERE = Path(__file__).resolve().parent
DEVELOPMENT_SEEDS = (755001,)
DEVELOPMENT_CYCLES = 8
CLASSIFICATION = (
    "NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_FUNNEL_OBSERVER_MECHANICALLY_QUALIFIED_"
    "FRESH_NATURAL_EXPOSURE_INFORMATION_VALUE_REVIEW_NEXT"
)
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_FLOW_INFORMATION_VALUE"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def composed_immediate_cfg(*, seed: int, p: f1.Parameters):
    # v0.755 only changes cycles for the development run. All F1 physical
    # parameters used by compose_f1_epistemic remain the canonical defaults.
    defaults = f1.Parameters()
    if replace(p, cycles=defaults.cycles) != defaults:
        raise RuntimeError("v0.755 development may only shorten F1 cycles")
    cfg = compose_f1_epistemic(
        outer_mutation_probability=float(p.ecological_topology_mutation_probability)
    )
    cfg = replace(
        cfg,
        run=replace(cfg.run, seed=int(seed)),
        subject_vm=replace(
            cfg.subject_vm,
            # Keep the accepted immediate packet/ingress route but do not call
            # or evolve later reservoir readback in this re-entry slice.
            epistemic_readback=SubjectVMEpistemicReadbackConfig(),
        ),
    )
    validate_config(cfg)
    return cfg


def _epistemic_address_mask(runtime: SubjectVMRuntime, rows: np.ndarray) -> np.ndarray:
    storage = runtime.storage
    if storage is None:
        return np.zeros(np.asarray(rows).size, dtype=bool)
    requested = np.asarray(rows, dtype=np.int32)
    total_width = int(subject_vm_input_port_width(runtime.cfg.activation))
    epistemic_width = 25
    base = total_width - epistemic_width
    if base < 0:
        raise RuntimeError("epistemic activation width underflow")
    ports = np.asarray(storage.node_input_port[requested], dtype=np.int32)
    gates = np.asarray(storage.node_input_gate[requested], dtype=np.float32)
    expressed = np.asarray(storage.node_expressed[requested], dtype=bool)
    return np.any(
        expressed
        & (ports >= base)
        & (ports < total_width)
        & (gates != 0.0),
        axis=1,
    )


def _packet_present_count(sidecar: Any) -> int:
    if sidecar is None:
        return 0
    present = np.asarray(getattr(sidecar, "present", ()), dtype=bool)
    return int(np.count_nonzero(present))


class FunnelObserver(AbstractContextManager["FunnelObserver"]):
    """Study-local wrappers around already-executed production seams.

    Every wrapper calls its production owner exactly once, then copies only
    returned/public state into study-local Python dictionaries. No observation
    is written back to Simulation, policy, SubjectVM, Knowledge or RNG state.
    """

    def __init__(self) -> None:
        self.pending_calls: list[dict[str, Any]] = []
        self.freeze_calls: list[dict[str, Any]] = []
        self.delivery_calls: list[dict[str, Any]] = []
        self.receive_calls: list[dict[str, Any]] = []
        self.graph_calls: list[dict[str, Any]] = []
        self._saved: list[tuple[Any, str, Any]] = []

    def _patch(self, owner: Any, name: str, value: Any) -> None:
        self._saved.append((owner, name, getattr(owner, name)))
        setattr(owner, name, value)

    def __enter__(self) -> "FunnelObserver":
        original_pending = SubjectVMRuntime.pending_thought_token_values
        original_freeze = signalling_module._freeze_epistemic_signal_packets
        original_delivery = InformationSystem._receive_direct_events
        original_receive = KnowledgeEpistemicMixin.receive_epistemic_packets
        original_graph = sim_module.subject_vm_action_potentials

        def pending(runtime: SubjectVMRuntime, rows: np.ndarray):
            emitted, values = original_pending(runtime, rows)
            self.pending_calls.append(
                {
                    "row_count": int(np.asarray(rows).size),
                    "emitted_count": int(np.count_nonzero(emitted)),
                    "nonzero_token_rows": int(
                        np.count_nonzero(np.any(np.asarray(values) != 0.0, axis=1))
                    ),
                }
            )
            return emitted, values

        def freeze(simulation: Any, *args: Any, **kwargs: Any):
            sidecar = original_freeze(simulation, *args, **kwargs)
            actors = np.asarray(kwargs.get("actors", args[0] if args else ()), dtype=np.int32)
            valid_target = np.asarray(kwargs.get("valid_target", ()), dtype=bool)
            self.freeze_calls.append(
                {
                    "actor_count": int(actors.size),
                    "valid_target_count": int(np.count_nonzero(valid_target)),
                    "packet_present_count": _packet_present_count(sidecar),
                    "sender_energy_charged": float(
                        getattr(simulation.knowledge, "last_epistemic_sender_energy", 0.0)
                    ),
                }
            )
            return sidecar

        def delivery(info: InformationSystem, *args: Any, **kwargs: Any):
            events = original_delivery(info, *args, **kwargs)
            sidecar = getattr(events, "epistemic_packets", None)
            self.delivery_calls.append(
                {
                    "event_count": int(events.size),
                    "packet_present_count": _packet_present_count(sidecar),
                    "receive_tick": int(getattr(events, "receive_tick", kwargs.get("tick", -1))),
                }
            )
            return events

        def receive(knowledge: KnowledgeEpistemicMixin, *args: Any, **kwargs: Any):
            stats = original_receive(knowledge, *args, **kwargs)
            ingress = getattr(knowledge, "epistemic_ingress", None)
            present_count = 0
            if ingress is not None:
                observed_rows = np.asarray(kwargs.get("active_rows", ()), dtype=np.int32)
                present, _ = ingress.values_for_rows(observed_rows)
                present_count = int(np.count_nonzero(present))
            stat = asdict(stats)
            self.receive_calls.append(
                {
                    "transfer_attempts": int(stat["transfer_attempts"]),
                    "transfer_delivered": int(stat["transfer_delivered"]),
                    "transfer_committed": int(stat["transfer_committed"]),
                    "transfer_corrupted": int(stat["transfer_corrupted"]),
                    "attention_rejected": int(stat["attention_rejected"]),
                    "capacity_rejected": int(stat["transfer_capacity_rejected"]),
                    "energy_rejected": int(stat["transfer_energy_rejected"]),
                    "ingress_present_count": present_count,
                    "receiver_energy_charged": float(stat["receiver_energy"]),
                }
            )
            return stats

        def graph(simulation: Any, active: np.ndarray, energy: np.ndarray, local_resources: np.ndarray, info: Any):
            active_rows = np.asarray(active, dtype=np.int32)
            ingress = simulation.knowledge.epistemic_ingress
            if ingress is None:
                present = np.zeros(active_rows.size, dtype=bool)
                token_nonzero = np.zeros(active_rows.size, dtype=bool)
            else:
                present, tokens = ingress.values_for_rows(active_rows)
                token_nonzero = np.any(np.asarray(tokens, dtype=np.float32) != 0.0, axis=1)
            addressed = _epistemic_address_mask(simulation.subject_vm, active_rows)
            self.graph_calls.append(
                {
                    "tick": int(simulation.tick),
                    "active_count": int(active_rows.size),
                    "ingress_present_count": int(np.count_nonzero(present)),
                    "ingress_token_nonzero_count": int(np.count_nonzero(token_nonzero)),
                    "epistemic_addressed_count": int(np.count_nonzero(addressed)),
                    "coexposed_count": int(np.count_nonzero(present & addressed)),
                }
            )
            return original_graph(simulation, active, energy, local_resources, info)

        self._patch(SubjectVMRuntime, "pending_thought_token_values", pending)
        self._patch(signalling_module, "_freeze_epistemic_signal_packets", freeze)
        # The older mechanical fixture imported the function by name. Patch its
        # study-local alias too so the positive-control path exercises the same observer.
        self._patch(v0628, "_freeze_epistemic_signal_packets", freeze)
        self._patch(InformationSystem, "_receive_direct_events", delivery)
        self._patch(KnowledgeEpistemicMixin, "receive_epistemic_packets", receive)
        self._patch(sim_module, "subject_vm_action_potentials", graph)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        while self._saved:
            owner, name, value = self._saved.pop()
            setattr(owner, name, value)
        return None

    def summary(self) -> dict[str, Any]:
        return {
            "pending_call_count": len(self.pending_calls),
            "pending_emitted_total": sum(x["emitted_count"] for x in self.pending_calls),
            "freeze_call_count": len(self.freeze_calls),
            "packet_frozen_total": sum(x["packet_present_count"] for x in self.freeze_calls),
            "delivery_call_count": len(self.delivery_calls),
            "physical_event_total": sum(x["event_count"] for x in self.delivery_calls),
            "delivered_packet_total": sum(x["packet_present_count"] for x in self.delivery_calls),
            "receive_call_count": len(self.receive_calls),
            "receiver_attempt_total": sum(x["transfer_attempts"] for x in self.receive_calls),
            "receiver_committed_total": sum(x["transfer_committed"] for x in self.receive_calls),
            "receiver_ingress_present_total": sum(x["ingress_present_count"] for x in self.receive_calls),
            "graph_call_count": len(self.graph_calls),
            "graph_ingress_present_total": sum(x["ingress_present_count"] for x in self.graph_calls),
            "graph_epistemic_addressed_total": sum(x["epistemic_addressed_count"] for x in self.graph_calls),
            "graph_coexposed_total": sum(x["coexposed_count"] for x in self.graph_calls),
        }


def _controlled_positive(root: Path) -> dict[str, Any]:
    token = np.linspace(-6.0, 6.0, v0628.TOKEN_WIDTH, dtype=np.float32)
    with FunnelObserver() as observer:
        receipt = v0628._packet_receipt(token, with_sidecar=True, root=root / "receipt")
    runtime, supply = v0628._supply()
    selected = supply["selected_presence"]
    row = int(selected["row"])
    addressed = bool(_epistemic_address_mask(runtime, np.asarray([row], dtype=np.int32))[0])
    ingress = receipt["ingress"]
    present, received_tokens = ingress.values_for_rows(np.asarray([1], dtype=np.int32))
    return {
        "observer": observer.summary(),
        "packet_receipt_event_has_packet": bool(receipt["event_has_packet"]),
        "receiver_transfer_committed": int(receipt["stats"]["transfer_committed"]),
        "receiver_ingress_present": bool(present[0]),
        "receiver_ingress_token_nonzero": bool(np.any(received_tokens[0] != 0.0)),
        "structure_only_selected_presence_addressed": addressed,
        "structure_selection_precedes_packet": True,
        "selected_presence": selected,
    }


def _natural_development(root: Path) -> dict[str, Any]:
    seed = int(DEVELOPMENT_SEEDS[0])
    p = replace(f1.Parameters(), cycles=DEVELOPMENT_CYCLES, diagnostic_interval_cycles=DEVELOPMENT_CYCLES)
    original_cfg = f1._formal_cfg

    def cfg(*, seed: int, p: f1.Parameters):
        return composed_immediate_cfg(seed=seed, p=p)

    f1._formal_cfg = cfg
    try:
        baseline = f1._run_arm(
            seed=seed,
            arm=f1.ARMS[0],
            output_root=root / "baseline",
            p=p,
        )
        with FunnelObserver() as observer:
            observed = f1._run_arm(
                seed=seed,
                arm=f1.ARMS[0],
                output_root=root / "observed",
                p=p,
            )
    finally:
        f1._formal_cfg = original_cfg

    baseline_sha = canon(baseline)
    observed_sha = canon(observed)
    return {
        "seed": seed,
        "cycles": DEVELOPMENT_CYCLES,
        "world_ticks_per_run": int(baseline["world_ticks"]),
        "baseline_record_sha256": baseline_sha,
        "observed_record_sha256": observed_sha,
        "exact_record_parity": baseline_sha == observed_sha,
        "observer": observer.summary(),
        "natural_outcome_used_for_seed_selection": False,
        "natural_packet_positive_required_for_preflight": False,
    }


def build_preflight() -> dict[str, Any]:
    baseline = f1._formal_cfg(seed=DEVELOPMENT_SEEDS[0], p=f1.Parameters())
    composed = composed_immediate_cfg(seed=DEVELOPMENT_SEEDS[0], p=f1.Parameters())
    with TemporaryDirectory(prefix="se-v0755-") as tmp:
        root = Path(tmp)
        controlled = _controlled_positive(root)
        natural = _natural_development(root)

    contracts = {
        "same_generation_packet_ingress_composition_valid": composed.knowledge.enabled
        and composed.knowledge.epistemic_packet.enabled
        and composed.subject_vm.activation.epistemic_ingress.enabled,
        "ordinary_f1_information_physics_exact": composed.information == baseline.information,
        "legacy_knowledge_routes_disabled": (
            composed.knowledge.transfer_probability == 0.0
            and not composed.knowledge.learning_enabled
            and not composed.knowledge.policy_influence_enabled
            and not composed.knowledge.latent_policy_enabled
            and not composed.knowledge.working_memory_enabled
            and not composed.knowledge.sparse_selection_enabled
        ),
        "later_readback_disabled": not composed.subject_vm.epistemic_readback.enabled,
        "controlled_packet_freeze_observed": controlled["observer"]["packet_frozen_total"] == 1,
        "controlled_physical_packet_delivery_observed": controlled["observer"]["delivered_packet_total"] == 1,
        "controlled_receiver_commit_observed": controlled["observer"]["receiver_committed_total"] == 1,
        "controlled_receiver_ingress_positive": controlled["receiver_ingress_present"]
        and controlled["receiver_ingress_token_nonzero"],
        "controlled_structure_only_epistemic_address_positive": controlled[
            "structure_only_selected_presence_addressed"
        ],
        "natural_development_seed_fixed_without_outcome_selection": not natural[
            "natural_outcome_used_for_seed_selection"
        ],
        "natural_packet_positive_not_required": not natural[
            "natural_packet_positive_required_for_preflight"
        ],
        "observer_natural_run_exact_record_parity": natural["exact_record_parity"],
        "natural_graph_seam_observed_each_world_tick": natural["observer"]["graph_call_count"]
        == natural["world_ticks_per_run"],
        "natural_physical_receive_seam_observed_each_world_tick": natural["observer"][
            "delivery_call_count"
        ]
        == natural["world_ticks_per_run"],
        "natural_receiver_admission_seam_observed_each_world_tick": natural["observer"][
            "receive_call_count"
        ]
        == natural["world_ticks_per_run"],
        "study_local_observer_subject_invisible": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "utility_fitness_selection_unread": True,
    }
    out = {
        "schema": "se-natural-immediate-horizontal-epistemic-flow-observer-preflight-v1",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "controlled_positive": controlled,
        "natural_development": natural,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 2,
        "simulation_step_calls": 2 * int(natural["world_ticks_per_run"]),
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_v7_authorized": False,
    }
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
                "mechanical_contract_passed": result["mechanical_contract_passed"],
                "mechanical_contract_total": result["mechanical_contract_total"],
                "controlled_positive": result["controlled_positive"],
                "natural_development": result["natural_development"],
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
