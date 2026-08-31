"""Outcome-free construction of the frozen v0.405 standing-structure bank.

This module uses SubjectVMRuntime only.  It never constructs Simulation and never
reads world state, Action outcomes, fitness, survival or reproduction.
"""
from __future__ import annotations

from dataclasses import asdict, replace
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))

from contract import (  # noqa: E402
    BANK_SCHEMA,
    REVIEW_COMMIT_FULL,
    STANDING_SEEDS,
    VARIANT_BANK,
    Parameters,
    canonical_sha256,
)
from se.experiments import catalytic_feedback_network_incubation_f1 as f1  # noqa: E402
from se.experiments.subject_vm_feedback_mixing_standing_variation import (  # noqa: E402
    prime_role_free_mixing_standing_variation,
)
from se.subject_vm.config import validate_subject_vm_config  # noqa: E402
from se.subject_vm.runtime import SubjectVMRuntime  # noqa: E402
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG  # noqa: E402

_INTRINSIC_ARRAYS = {"node_activation_period", "node_bias"}


def _encode_array(value: np.ndarray) -> dict[str, Any]:
    arr = np.ascontiguousarray(value)
    return {
        "dtype": arr.dtype.str,
        "shape": list(arr.shape),
        "data_b64": base64.b64encode(arr.tobytes()).decode("ascii"),
    }


def _decode_array(payload: dict[str, Any]) -> np.ndarray:
    dtype = np.dtype(str(payload["dtype"]))
    shape = tuple(int(v) for v in payload["shape"])
    raw = base64.b64decode(str(payload["data_b64"]).encode("ascii"))
    return np.frombuffer(raw, dtype=dtype).reshape(shape).copy()


def structure_payload(storage: Any, row: int) -> dict[str, Any]:
    return {
        name: _encode_array(np.asarray(getattr(storage, name)[int(row)]))
        for name in storage.structural_array_names()
    }


def structure_sha256(payload: dict[str, Any]) -> str:
    return canonical_sha256(payload)


def install_structure(storage: Any, row: int, payload: dict[str, Any]) -> None:
    names = tuple(storage.structural_array_names())
    if set(payload) != set(names):
        raise ValueError("standing structure payload field set drift")
    for name in names:
        value = _decode_array(payload[name])
        destination = getattr(storage, name)
        if destination[int(row)].shape != value.shape:
            raise ValueError(f"standing structure shape drift: {name}")
        destination[int(row)] = value


def _intrinsic_subject_vm(p: Parameters):
    fp = f1.Parameters()
    base = f1._subject_vm_config(fp, plasticity_enabled=True, mutation_profile="none")
    topo = replace(
        base.topology_evolution,
        enabled=True,
        mutation_probability=1.0,
        node_expression_probability=0.0,
        node_operator_probability=0.0,
        node_phase_probability=0.0,
        node_period_probability=p.intrinsic_field_probability,
        node_bias_probability=p.intrinsic_field_probability,
        bias_mutation_std=p.bias_mutation_std,
        bias_min=p.bias_min,
        bias_max=p.bias_max,
        node_input_probability=0.0,
        node_output_probability=0.0,
        node_modulation_probability=0.0,
        node_retention_probability=0.0,
        edge_expression_probability=0.0,
        edge_routing_probability=0.0,
        edge_parameter_probability=0.0,
        max_activation_period=p.max_activation_period,
    )
    cfg = replace(base, topology_evolution=topo)
    validate_subject_vm_config(cfg)
    return cfg


def _base_subject_vm():
    cfg = f1._subject_vm_config(f1.Parameters(), plasticity_enabled=True, mutation_profile="standing")
    validate_subject_vm_config(cfg)
    return cfg


def _ids(panel_seed: int, *, generation: int, count: int, family_offset: int = 0) -> tuple[np.ndarray, np.ndarray]:
    base_entity = np.uint64(int(panel_seed) * 100_000 + int(family_offset) + int(generation) * 1_000)
    base_subject = np.uint64(int(panel_seed) * 1_000_000 + int(family_offset) * 10 + int(generation) * 1_000)
    entity = base_entity + np.arange(1, count + 1, dtype=np.uint64)
    subject = base_subject + np.arange(1, count + 1, dtype=np.uint64)
    return entity, subject


def _dynamic_zero(storage: Any, rows: np.ndarray) -> bool:
    names = (
        "node_state",
        "node_learned_bias_delta",
        "node_eligibility_value",
        "node_eligibility_fast_value",
        "node_policy_eligibility_value",
        "node_policy_eligibility_fast_value",
        "edge_learned_forward_gate_delta",
        "eligibility_value",
        "eligibility_fast_value",
        "edge_policy_eligibility_value",
        "edge_policy_eligibility_fast_value",
    )
    return all(not np.any(np.asarray(getattr(storage, name)[rows])) for name in names)


def _learning_capable(storage: Any, row: int) -> bool:
    nodes = np.asarray(storage.node_expressed[row], dtype=bool)
    edges = np.asarray(storage.edge_expressed[row], dtype=bool)
    feedback = bool(np.any(nodes & (np.asarray(storage.node_feedback_port[row]) >= 0)))
    node_plasticity = bool(
        np.any(nodes & ((np.asarray(storage.node_plasticity_flags[row]) & LOCAL_ELIGIBILITY_FLAG) != 0))
    )
    edge_plasticity = bool(
        np.any(edges & ((np.asarray(storage.plasticity_flags[row]) & LOCAL_ELIGIBILITY_FLAG) != 0))
    )
    return bool(feedback and (node_plasticity or edge_plasticity))


def _all_actions_once(storage: Any, row: int) -> bool:
    nodes = np.asarray(storage.node_expressed[row], dtype=bool)
    ports = [int(v) for v in np.asarray(storage.node_output_port[row])[nodes].tolist() if int(v) >= 0]
    return sorted(ports) == list(range(8))


def _intrinsic_delta_signature(base_payload: dict[str, Any], intrinsic_payload: dict[str, Any]) -> str:
    word = {
        name: {"base": base_payload[name], "intrinsic": intrinsic_payload[name]}
        for name in sorted(_INTRINSIC_ARRAYS)
    }
    return canonical_sha256(word)


def _forbidden_exact(base_payload: dict[str, Any], intrinsic_payload: dict[str, Any]) -> bool:
    for name in base_payload:
        if name in _INTRINSIC_ARRAYS:
            continue
        if base_payload[name] != intrinsic_payload[name]:
            return False
    return True


def _bounds(storage: Any, rows: np.ndarray, p: Parameters) -> dict[str, Any]:
    expressed = np.asarray(storage.node_expressed[rows], dtype=bool)
    periods = np.asarray(storage.node_activation_period[rows])[expressed]
    biases = np.asarray(storage.node_bias[rows], dtype=np.float64)[expressed]
    return {
        "period_min": int(np.min(periods, initial=1)),
        "period_max": int(np.max(periods, initial=1)),
        "bias_min": float(np.min(biases, initial=0.0)),
        "bias_max": float(np.max(biases, initial=0.0)),
        "period_bounds_ok": bool(np.all((periods >= 1) & (periods <= p.max_activation_period))),
        "bias_bounds_ok": bool(
            np.all((biases >= p.bias_min - 1e-7) & (biases <= p.bias_max + 1e-7))
        ),
    }


def _build_panel(panel_index: int, panel_seed: int, p: Parameters) -> dict[str, Any]:
    count = p.pairs
    a = np.arange(count, dtype=np.int32)
    b = np.arange(count, count * 2, dtype=np.int32)

    # Stage A: ordinary F1 outcome-free broad standing variation.  This is a
    # matched precursor, not the treatment variable.  It supplies the already-
    # established generic feedback/plasticity learning substrate.
    entity_ids = np.zeros(count * 2, dtype=np.uint64)
    subject_ids = np.zeros(count * 2, dtype=np.uint64)
    entity_ids[a], subject_ids[a] = _ids(panel_seed, generation=0, count=count)
    broad = SubjectVMRuntime.initialize(
        _base_subject_vm(),
        entity_capacity=count * 2,
        active_rows=a,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    prime_role_free_mixing_standing_variation(broad, a, seed=int(panel_seed))
    parent, child = a, b
    generation_accounting: list[dict[str, Any]] = []
    for generation in range(1, p.base_standing_generations + 1):
        entity_ids[child], subject_ids[child] = _ids(panel_seed, generation=generation, count=count)
        before_topology = asdict(broad.topology_evolution_accounting)
        before_feedback = asdict(broad.feedback_ingress_accounting)
        before_plasticity = asdict(broad.feedback_plasticity_accounting)
        broad.inherit_births(parent, child, entity_ids, subject_ids)
        after_topology = asdict(broad.topology_evolution_accounting)
        after_feedback = asdict(broad.feedback_ingress_accounting)
        after_plasticity = asdict(broad.feedback_plasticity_accounting)
        generation_accounting.append(
            {
                "generation": generation,
                "topology_delta": {k: int(after_topology[k]) - int(before_topology[k]) for k in after_topology},
                "feedback_delta": {k: int(after_feedback[k]) - int(before_feedback[k]) for k in after_feedback},
                "plasticity_delta": {k: int(after_plasticity[k]) - int(before_plasticity[k]) for k in after_plasticity},
            }
        )
        broad.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent] = 0
        subject_ids[parent] = 0
        parent, child = child, parent
    broad_storage = broad.storage
    assert broad_storage is not None
    if not _dynamic_zero(broad_storage, parent):
        raise RuntimeError("broad standing precursor acquired dynamic state")

    base_payloads = [structure_payload(broad_storage, int(row)) for row in parent.tolist()]
    base_hashes = [structure_sha256(payload) for payload in base_payloads]
    learning_capable = [_learning_capable(broad_storage, int(row)) for row in parent.tolist()]
    actions_once = [_all_actions_once(broad_storage, int(row)) for row in parent.tolist()]

    # Stage B: exact matched one-birth intrinsic descendants.  Every structural
    # field except activation period and base bias must remain byte-identical.
    intrinsic_cfg = _intrinsic_subject_vm(p)
    ie = np.zeros(count * 2, dtype=np.uint64)
    isu = np.zeros(count * 2, dtype=np.uint64)
    ie[a], isu[a] = _ids(panel_seed, generation=0, count=count, family_offset=50_000)
    intrinsic = SubjectVMRuntime.initialize(
        intrinsic_cfg,
        entity_capacity=count * 2,
        active_rows=a,
        entity_ids=ie,
        subject_ids=isu,
    )
    istorage = intrinsic.storage
    assert istorage is not None
    for index, row in enumerate(a.tolist()):
        install_structure(istorage, int(row), base_payloads[index])
    istorage.validate_internal()
    ie[b], isu[b] = _ids(panel_seed, generation=1, count=count, family_offset=50_000)
    intrinsic.inherit_births(a, b, ie, isu)
    if not _dynamic_zero(istorage, b):
        raise RuntimeError("intrinsic standing descendant acquired dynamic state")

    intrinsic_payloads = [structure_payload(istorage, int(row)) for row in b.tolist()]
    intrinsic_hashes = [structure_sha256(payload) for payload in intrinsic_payloads]
    forbidden_exact = [
        _forbidden_exact(base_payloads[i], intrinsic_payloads[i]) for i in range(count)
    ]
    delta_signatures = [
        _intrinsic_delta_signature(base_payloads[i], intrinsic_payloads[i]) for i in range(count)
    ]
    bounds = _bounds(istorage, b, p)
    accounting = asdict(intrinsic.topology_evolution_accounting)
    feedback_accounting = asdict(intrinsic.feedback_ingress_accounting)
    plasticity_accounting = asdict(intrinsic.feedback_plasticity_accounting)
    forbidden_mutation_fields = (
        "node_expression_mutations",
        "node_operator_mutations",
        "node_phase_mutations",
        "node_input_mutations",
        "node_output_mutations",
        "node_modulation_mutations",
        "node_retention_mutations",
        "edge_expression_mutations",
        "edge_routing_mutations",
        "edge_parameter_mutations",
    )
    source_health = {
        "variant_count": count,
        "unique_base_structure_count": len(set(base_hashes)),
        "unique_intrinsic_structure_count": len(set(intrinsic_hashes)),
        "unique_intrinsic_delta_signature_count": len(set(delta_signatures)),
        "learning_capable_base_label_count": int(sum(learning_capable)),
        "all_action_outputs_once": bool(all(actions_once)),
        "all_nonintrinsic_structural_fields_exact": bool(all(forbidden_exact)),
        "all_intrinsic_descendants_dynamic_zero": _dynamic_zero(istorage, b),
        "period_bounds_ok": bool(bounds["period_bounds_ok"]),
        "bias_bounds_ok": bool(bounds["bias_bounds_ok"]),
        "node_period_mutations": int(accounting["node_period_mutations"]),
        "node_bias_mutations": int(accounting["node_bias_mutations"]),
        "forbidden_topology_mutations_zero": bool(
            all(int(accounting[name]) == 0 for name in forbidden_mutation_fields)
        ),
        "feedback_mutation_zero": int(feedback_accounting["mutated_births"]) == 0,
        "plasticity_mutation_zero": int(plasticity_accounting["mutated_births"]) == 0,
    }
    source_health["panel_pass"] = bool(
        source_health["unique_intrinsic_delta_signature_count"]
        >= p.minimum_unique_intrinsic_delta_signatures
        and source_health["learning_capable_base_label_count"]
        >= p.minimum_learning_capable_base_labels
        and source_health["all_action_outputs_once"]
        and source_health["all_nonintrinsic_structural_fields_exact"]
        and source_health["all_intrinsic_descendants_dynamic_zero"]
        and source_health["period_bounds_ok"]
        and source_health["bias_bounds_ok"]
        and source_health["node_period_mutations"] > 0
        and source_health["node_bias_mutations"] > 0
        and source_health["forbidden_topology_mutations_zero"]
        and source_health["feedback_mutation_zero"]
        and source_health["plasticity_mutation_zero"]
    )

    variants = []
    for label in range(count):
        variants.append(
            {
                "label": label,
                "base_structure_sha256": base_hashes[label],
                "intrinsic_structure_sha256": intrinsic_hashes[label],
                "intrinsic_delta_signature_sha256": delta_signatures[label],
                "base_learning_capable_structural": bool(learning_capable[label]),
                "base": base_payloads[label],
                "intrinsic": intrinsic_payloads[label],
            }
        )
    return {
        "panel_index": int(panel_index),
        "standing_seed": int(panel_seed),
        "base_generation_accounting": generation_accounting,
        "intrinsic_topology_accounting": accounting,
        "intrinsic_feedback_accounting": feedback_accounting,
        "intrinsic_plasticity_accounting": plasticity_accounting,
        "intrinsic_bounds": bounds,
        "source_health": source_health,
        "variants": variants,
    }


def build_bank(*, output: Path = VARIANT_BANK) -> dict[str, Any]:
    p = Parameters(); p.validate()
    panels = [
        _build_panel(index, int(seed), p) for index, seed in enumerate(STANDING_SEEDS)
    ]
    health = {
        "panel_pass": [bool(panel["source_health"]["panel_pass"]) for panel in panels],
    }
    health["all_panels_pass"] = bool(all(health["panel_pass"]))
    unsigned = {
        "schema": BANK_SCHEMA,
        "review_commit": REVIEW_COMMIT_FULL,
        "standing_seeds": list(STANDING_SEEDS),
        "parameters": {key: getattr(p, key) for key in p.__dataclass_fields__},
        "construction": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "world_state_used": False,
            "action_outcome_used": False,
            "fitness_or_survival_used": False,
            "base_precursor": "ordinary F1 three-generation outcome-free broad standing variation",
            "intrinsic_descendant": "one exact birth with only node activation-period/base-bias mutation enabled",
            "structure_selection_by_result": False,
            "all_32_labels_retained_per_panel": True,
        },
        "source_health": health,
        "panels": panels,
    }
    data = {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}
    output.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=VARIANT_BANK)
    args = parser.parse_args()
    data = build_bank(output=args.output)
    print(json.dumps({
        "canonical_sha256": data["canonical_sha256"],
        "source_health": data["source_health"],
        "panels": [panel["source_health"] for panel in data["panels"]],
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
