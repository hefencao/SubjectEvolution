"""SG-31: ordinary birth-mutation candidate space for context-conditioned value.

This study is a selection-free source-health / evolvability audit.  A neutral
founder receives only two low-semantic carriers already authorized by the
unified Subject Graph architecture: raw ``body-energy-ratio`` and the same
value-neutral ``resolution_energy_cost`` Objective-Fact.  The carrier nodes and
one linear readout node are fixed scaffolding; all value ownership starts at
zero.  Existing SG-06A generic edge-parameter and node-modulation birth
mutation are the *only* source of non-zero interpretation parameters.

No world outcome, Action identity, correct sign, threshold, reward, observer
selector, or lifecycle fitness is read by mutation.  The observer evaluates the
same Objective-Fact over a preregisterable continuous context grid and asks
whether ordinary standing variation can produce both static interpretations
and genuine sign-crossing interpretations.  Context-edge and fact-edge cuts
are observer-only causal decompositions and never write back to the subject.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action
from ..subject_vm import OP_LINEAR, SubjectVMObjectiveEventBatch, SubjectVMRuntime, build_objective_input_ports
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMThoughtEventConfig,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from .subject_vm_short_paired_study import _canonical_sha256, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import Parameters as G0Parameters, _clear_graph, _subject_vm_config

STUDY_SCHEMA = "se-subject-vm-context-value-candidate-space-sg31-study-v1"
SEED_SCHEMA = "se-subject-vm-context-value-candidate-space-sg31-seed-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (31001, 31002)

BODY_ENERGY_RATIO_PORT = 1
REPRODUCTION_FACT_INDEX = len(OBJECTIVE_EVENT_DELTA_NAMES) + 8
REPRODUCTION_FACT_PORT = 8 + REPRODUCTION_FACT_INDEX
CONTEXT_NODE = 8
FACT_NODE = 9
READOUT_NODE = 10
CONTEXT_EDGE = 3
FACT_EDGE = 4
EPS = 1.0e-8


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    lineages: int = 64
    replacement_generations: int = 8
    context_grid: tuple[float, ...] = (0.1, 0.3, 0.5, 0.7, 0.9)
    objective_fact_value: float = 1.0
    mutation_probability: float = 0.75
    field_mutation_probability: float = 0.65
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    bandwidth_mutation_std: float = 0.25
    bandwidth_min: float = 0.25
    bandwidth_max: float = 2.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-31 seeds must be nonempty and unique")
        if (self.lineages, self.replacement_generations) != (64, 8):
            raise ValueError("SG-31 standing-variation panel changed")
        if self.context_grid != (0.1, 0.3, 0.5, 0.7, 0.9):
            raise ValueError("SG-31 raw context observer grid changed")
        if self.objective_fact_value != 1.0:
            raise ValueError("SG-31 Objective-Fact probe changed")
        if (self.mutation_probability, self.field_mutation_probability) != (0.75, 0.65):
            raise ValueError("SG-31 must reuse SG-06A mutation exposure")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("SG-31 must reuse SG-06A gate mutation scale")
        if (self.bandwidth_mutation_std, self.bandwidth_min, self.bandwidth_max) != (0.25, 0.25, 2.0):
            raise ValueError("SG-31 must reuse SG-06A bandwidth mutation scale")


def _subject_vm(base: Any, p: Parameters, *, mutate: bool) -> Any:
    svm = _subject_vm_config(base, G0Parameters(seeds=(int(p.seeds[0]),)), "intact")
    field = p.field_mutation_probability if mutate else 0.0
    topology = SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=p.mutation_probability if mutate else 0.0,
        # Carrier routing is fixed in this bounded candidate-space audit.  Only
        # already-generic graph weights / graph-owned readout ownership vary.
        node_modulation_probability=field,
        edge_parameter_probability=field,
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
        bandwidth_mutation_std=p.bandwidth_mutation_std,
        bandwidth_min=p.bandwidth_min,
        bandwidth_max=p.bandwidth_max,
        max_activation_phase=1,
        max_expressed_nodes=3,
        max_expressed_edges=2,
        birth_mutation_base_cost_units=0,
        birth_mutation_per_field_cost_units=0,
    )
    svm = replace(
        svm,
        thought_event=SubjectVMThoughtEventConfig(),
        feedback_plasticity=replace(
            svm.feedback_plasticity,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
        ),
        topology_evolution=topology,
    )
    validate_subject_vm_config(svm)
    return svm


def _configure_neutral_scaffold(runtime: SubjectVMRuntime, rows: np.ndarray) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity <= READOUT_NODE or storage.edge_capacity <= FACT_EDGE:
        raise ValueError("SG-31 requires existing G0 graph capacity")
    rows = np.asarray(rows, dtype=np.int32)
    _clear_graph(storage, rows)

    # Raw ordinary context carrier.  No threshold, basis split, or value sign.
    storage.node_expressed[rows, CONTEXT_NODE] = True
    storage.node_operator_id[rows, CONTEXT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, CONTEXT_NODE] = np.uint16(0)
    storage.node_input_port[rows, CONTEXT_NODE] = np.int16(BODY_ENERGY_RATIO_PORT)
    storage.node_input_gate[rows, CONTEXT_NODE] = np.float32(1.0)

    # Same Objective-Fact carrier for every phenotype; fact itself is not value.
    storage.node_expressed[rows, FACT_NODE] = True
    storage.node_operator_id[rows, FACT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, FACT_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, FACT_NODE] = np.int16(REPRODUCTION_FACT_PORT)
    storage.node_feedback_gate[rows, FACT_NODE] = np.float32(1.0)

    storage.node_expressed[rows, READOUT_NODE] = True
    storage.node_operator_id[rows, READOUT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, READOUT_NODE] = np.uint16(1)

    for edge, source in ((CONTEXT_EDGE, CONTEXT_NODE), (FACT_EDGE, FACT_NODE)):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(READOUT_NODE)
        storage.edge_forward_gate[rows, edge] = np.float32(0.0)
        storage.edge_bandwidth[rows, edge] = np.float32(1.0)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)

    # All value ownership is neutral at founder time, including the fact root.
    storage.node_modulation_gate[rows, :] = np.float32(0.0)
    storage.validate_internal()


def _objective_inputs(ratios: np.ndarray) -> np.ndarray:
    ratios = np.asarray(ratios, dtype=np.float32)
    n = ratios.size
    return build_objective_input_ports(
        energy=ratios * np.float32(100.0),
        max_energy=100.0,
        integrity=np.ones(n, dtype=np.float32),
        fertility=np.ones(n, dtype=np.float32),
        local_resources=np.zeros((n, 4), dtype=np.float32),
        resource_capacity=(1.0, 1.0, 1.0, 1.0),
        signals=np.zeros((n, 3), dtype=np.float32),
        uncertainty=np.zeros((n, 1), dtype=np.float32),
        retained_policy_state=np.zeros((n, 4), dtype=np.float32),
    )


def _objective_batch(runtime: SubjectVMRuntime, rows: np.ndarray, *, tick: int, fact_value: float) -> SubjectVMObjectiveEventBatch:
    storage = runtime.storage
    assert storage is not None
    rows = np.asarray(rows, dtype=np.int32)
    n = rows.size
    event_ids = np.asarray(
        [int(storage.owner_entity_id[row]) * 1000 + int(tick) for row in rows.tolist()],
        dtype=np.uint64,
    )
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=rows,
        event_ids=event_ids,
        entity_ids=storage.owner_entity_id[rows].copy(),
        subject_ids=storage.owner_subject_id[rows].copy(),
        action_ids=np.full(n, np.int16(int(Action.REST)), dtype=np.int16),
        target_subject_ids=np.zeros(n, dtype=np.uint64),
        success=np.ones(n, dtype=bool),
        failure_reason=np.zeros(n, dtype=np.uint8),
        sampled_probability=np.ones(n, dtype=np.float32),
        objective_delta=np.zeros((n, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=np.zeros((n, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((n, 4), dtype=np.float32),
        resolution_energy_cost=np.full(n, np.float32(fact_value), dtype=np.float32),
    )


def _probe_modulation(
    runtime: SubjectVMRuntime,
    rows: np.ndarray,
    ratios: np.ndarray,
    *,
    fact_value: float,
    context_edge_cut: bool = False,
    fact_edge_cut: bool = False,
) -> np.ndarray:
    probe = runtime.clone()
    storage = probe.storage
    assert storage is not None
    rows = np.asarray(rows, dtype=np.int32)
    if context_edge_cut:
        storage.edge_forward_gate[rows, CONTEXT_EDGE] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[rows, CONTEXT_EDGE] = np.float32(0.0)
    if fact_edge_cut:
        storage.edge_forward_gate[rows, FACT_EDGE] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[rows, FACT_EDGE] = np.float32(0.0)
    storage.node_state[rows] = np.float32(0.0)
    probe.commit_objective_events(_objective_batch(probe, rows, tick=100, fact_value=fact_value))
    result = probe.activate(rows=rows, input_values=_objective_inputs(ratios), tick=101, output_width=len(Action))
    if result.feedback_plasticity is None:
        raise RuntimeError("SG-31 expected graph-owned feedback modulation batch")
    return np.asarray(result.feedback_plasticity.modulation, dtype=np.float64)


def _analytic_modulation_matrix(
    runtime: SubjectVMRuntime,
    rows: np.ndarray,
    p: Parameters,
    *,
    context_edge_cut: bool = False,
    fact_edge_cut: bool = False,
) -> np.ndarray:
    """Evaluate the fixed SG-31 scaffold exactly as production activation does."""
    storage = runtime.storage
    assert storage is not None
    rows = np.asarray(rows, dtype=np.int32)
    context_inputs = _objective_inputs(np.asarray(p.context_grid, dtype=np.float32))[:, BODY_ENERGY_RATIO_PORT]
    matrix = np.zeros((rows.size, context_inputs.size), dtype=np.float32)
    activation_clip = float(storage.cfg.activation.activation_clip)
    modulation_clip = float(storage.cfg.feedback_plasticity.modulation_clip)

    for out_index, row in enumerate(rows.tolist()):
        raw_context_gate = float(
            storage.edge_forward_gate[row, CONTEXT_EDGE]
            + storage.edge_learned_forward_gate_delta[row, CONTEXT_EDGE]
        )
        raw_fact_gate = float(
            storage.edge_forward_gate[row, FACT_EDGE]
            + storage.edge_learned_forward_gate_delta[row, FACT_EDGE]
        )
        context_gate = 0.0 if context_edge_cut else raw_context_gate
        fact_gate = 0.0 if fact_edge_cut else raw_fact_gate
        context_bandwidth = float(storage.edge_bandwidth[row, CONTEXT_EDGE])
        fact_bandwidth = float(storage.edge_bandwidth[row, FACT_EDGE])

        fact_accumulator = float(
            storage.node_bias[row, FACT_NODE] + storage.node_learned_bias_delta[row, FACT_NODE]
        )
        fact_accumulator += float(storage.node_feedback_gate[row, FACT_NODE]) * float(np.float32(p.objective_fact_value))
        fact_state = np.float32(np.clip(fact_accumulator, -activation_clip, activation_clip))
        fact_modulation = float(storage.node_modulation_gate[row, FACT_NODE])
        readout_modulation = float(storage.node_modulation_gate[row, READOUT_NODE])
        include_readout = fact_gate != 0.0

        for context_index, input_value in enumerate(context_inputs.tolist()):
            context_accumulator = float(
                storage.node_bias[row, CONTEXT_NODE]
                + storage.node_learned_bias_delta[row, CONTEXT_NODE]
            )
            context_accumulator += float(storage.node_input_gate[row, CONTEXT_NODE]) * float(input_value)
            context_state = np.float32(np.clip(context_accumulator, -activation_clip, activation_clip))

            readout_accumulator = float(
                storage.node_bias[row, READOUT_NODE]
                + storage.node_learned_bias_delta[row, READOUT_NODE]
            )
            context_contribution = float(context_state) * context_gate
            readout_accumulator += float(np.clip(context_contribution, -context_bandwidth, context_bandwidth))
            fact_contribution = float(fact_state) * fact_gate
            readout_accumulator += float(np.clip(fact_contribution, -fact_bandwidth, fact_bandwidth))
            readout_state = np.float32(np.clip(readout_accumulator, -activation_clip, activation_clip))

            denominator = abs(fact_modulation) if fact_modulation != 0.0 else 0.0
            numerator = fact_modulation * float(fact_state) if fact_modulation != 0.0 else 0.0
            if include_readout and readout_modulation != 0.0:
                denominator += abs(readout_modulation)
                numerator += readout_modulation * float(readout_state)
            if denominator <= 0.0:
                modulation = 0.0
            else:
                modulation = float(np.clip(numerator / denominator, -modulation_clip, modulation_clip))
            matrix[out_index, context_index] = np.float32(modulation)
    return matrix


def _phenotype_panel(runtime: SubjectVMRuntime, rows: np.ndarray, p: Parameters) -> dict[str, Any]:
    rows = np.asarray(rows, dtype=np.int32)
    matrix = _analytic_modulation_matrix(runtime, rows, p)
    context_cut_matrix = _analytic_modulation_matrix(runtime, rows, p, context_edge_cut=True)
    fact_cut_matrix = _analytic_modulation_matrix(runtime, rows, p, fact_edge_cut=True)
    minimum = np.min(matrix, axis=1)
    maximum = np.max(matrix, axis=1)
    crossing = (minimum < -EPS) & (maximum > EPS)
    increasing_cross = crossing & (matrix[:, -1] > matrix[:, 0])
    decreasing_cross = crossing & (matrix[:, -1] < matrix[:, 0])
    static_positive = np.all(matrix > EPS, axis=1)
    static_negative = np.all(matrix < -EPS, axis=1)
    neutral = np.all(np.abs(matrix) <= EPS, axis=1)
    context_cut_span = np.max(context_cut_matrix, axis=1) - np.min(context_cut_matrix, axis=1)
    fact_cut_span = np.max(fact_cut_matrix, axis=1) - np.min(fact_cut_matrix, axis=1)
    storage = runtime.storage
    assert storage is not None
    return {
        "context_grid": list(p.context_grid),
        "neutral_count": int(np.count_nonzero(neutral)),
        "static_positive_count": int(np.count_nonzero(static_positive)),
        "static_negative_count": int(np.count_nonzero(static_negative)),
        "sign_crossing_count": int(np.count_nonzero(crossing)),
        "increasing_sign_crossing_count": int(np.count_nonzero(increasing_cross)),
        "decreasing_sign_crossing_count": int(np.count_nonzero(decreasing_cross)),
        "context_cut_span_abs_max": float(np.max(np.abs(context_cut_span), initial=0.0)),
        "fact_cut_span_abs_max": float(np.max(np.abs(fact_cut_span), initial=0.0)),
        "modulation_abs_max": float(np.max(np.abs(matrix), initial=0.0)),
        "context_edge_nonzero_count": int(np.count_nonzero(np.abs(storage.edge_forward_gate[rows, CONTEXT_EDGE]) > EPS)),
        "fact_edge_nonzero_count": int(np.count_nonzero(np.abs(storage.edge_forward_gate[rows, FACT_EDGE]) > EPS)),
        "readout_modulation_nonzero_count": int(np.count_nonzero(np.abs(storage.node_modulation_gate[rows, READOUT_NODE]) > EPS)),
        "fact_root_modulation_nonzero_count": int(np.count_nonzero(np.abs(storage.node_modulation_gate[rows, FACT_NODE]) > EPS)),
        "matrix_sha256": hashlib.sha256(np.asarray(matrix, dtype=np.float32).tobytes(order="C")).hexdigest(),
    }


def _structural_sha(runtime: SubjectVMRuntime, rows: np.ndarray) -> str:
    storage = runtime.storage
    assert storage is not None
    digest = hashlib.sha256()
    for name in sorted(storage.structural_array_names()):
        digest.update(name.encode("utf-8"))
        digest.update(np.asarray(getattr(storage, name)[rows]).tobytes(order="C"))
    return digest.hexdigest()


def _run_seed(seed: int, p: Parameters, *, mutate: bool) -> dict[str, Any]:
    base = load_config(BASE_CONFIG)
    seeded = replace(p, seeds=(int(seed),))
    svm = _subject_vm(base, seeded, mutate=mutate)
    capacity = p.lineages * 2
    block_a = np.arange(p.lineages, dtype=np.int32)
    block_b = np.arange(p.lineages, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=capacity,
        active_rows=block_a,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_neutral_scaffold(runtime, block_a)
    founder_panel = _phenotype_panel(runtime, block_a, p)
    if founder_panel["modulation_abs_max"] != 0.0:
        raise AssertionError("SG-31 founder interpretation must be exactly neutral")

    parent_rows = block_a
    child_rows = block_b
    generations: list[dict[str, Any]] = []
    for generation in range(1, p.replacement_generations + 1):
        entity_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 100000 + generation * 1000)
        )
        subject_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 1000000 + generation * 1000)
        )
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        panel = _phenotype_panel(runtime, child_rows, p)
        generations.append({"generation": generation, "phenotype": panel})
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = np.uint64(0)
        subject_ids[parent_rows] = np.uint64(0)
        parent_rows, child_rows = child_rows, parent_rows

    final_panel = _phenotype_panel(runtime, parent_rows, p)
    clone = runtime.clone()
    snapshot = runtime.snapshot_state()
    restored = SubjectVMRuntime.restore(
        svm,
        entity_capacity=capacity,
        payload=snapshot,
        alive=entity_ids != 0,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    clone_exact = _structural_sha(runtime, parent_rows) == _structural_sha(clone, parent_rows)
    checkpoint_exact = _structural_sha(runtime, parent_rows) == _structural_sha(restored, parent_rows)
    return {
        "schema": SEED_SCHEMA,
        "seed": int(seed),
        "mutation_enabled": bool(mutate),
        "fixed_replacement_no_fitness_selection": True,
        "founder_value_ownership_zero": True,
        "carrier_scaffold_fixed": True,
        "body_context_threshold_or_basis_helper_used": False,
        "correct_sign_used": False,
        "correct_action_used": False,
        "observer_output_enters_subject_path": False,
        "founder": founder_panel,
        "generations": generations,
        "final": final_panel,
        "topology_accounting": asdict(runtime.topology_evolution_accounting),
        "clone_exact": bool(clone_exact),
        "checkpoint_exact": bool(checkpoint_exact),
        "final_structure_sha256": _structural_sha(runtime, parent_rows),
    }


def _seed_job(job: tuple[int, Parameters, bool]) -> dict[str, Any]:
    seed, p, mutate = job
    return _run_seed(int(seed), p, mutate=bool(mutate))


def _formal_source_bundle_job(job: tuple[int, Parameters]) -> dict[str, Any]:
    seed, p = job
    variation = _run_seed(int(seed), p, mutate=True)
    control = _run_seed(int(seed), p, mutate=False)
    repeat = _run_seed(int(seed), p, mutate=True)
    repeat_exact = bool(
        variation["final_structure_sha256"] == repeat["final_structure_sha256"]
        and variation["final"]["matrix_sha256"] == repeat["final"]["matrix_sha256"]
        and variation["topology_accounting"] == repeat["topology_accounting"]
    )
    return {
        "seed": int(seed),
        "zero-mutation-control": control,
        "ordinary-standing-variation": variation,
        "repeatability_exact": repeat_exact,
    }


def run_development(*, output: str | Path, max_workers: int, overwrite: bool = False) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    if not 1 <= int(max_workers) <= len(p.seeds):
        raise ValueError("SG-31 max_workers must be within development source count")
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        import shutil
        shutil.rmtree(root)
    root.mkdir(parents=True)
    jobs = [(int(seed), p, True) for seed in p.seeds]
    if int(max_workers) == 1:
        variation = [_seed_job(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=int(max_workers), mp_context=mp.get_context("spawn")) as pool:
            variation = list(pool.map(_seed_job, jobs))
    controls = [_run_seed(int(seed), p, mutate=False) for seed in p.seeds]
    repeats = [_run_seed(int(seed), p, mutate=True) for seed in p.seeds]
    sources = []
    for seed, var, control, repeat in zip(p.seeds, variation, controls, repeats, strict=True):
        repeat_exact = bool(
            var["final_structure_sha256"] == repeat["final_structure_sha256"]
            and var["final"]["matrix_sha256"] == repeat["final"]["matrix_sha256"]
            and var["topology_accounting"] == repeat["topology_accounting"]
        )
        sources.append({
            "seed": int(seed),
            "zero-mutation-control": control,
            "ordinary-standing-variation": var,
            "repeatability_exact": repeat_exact,
        })
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "formal": False,
        "parameters": asdict(p),
        "sources": sources,
        "shared_runtime_changed": False,
        "candidate_space_scope": "fixed low-semantic context/fact carrier scaffold; ordinary generic edge-parameter + node-modulation birth mutation only; no lifecycle selection",
        "evolved_context_value_qualified": False,
        "selection_claim_authorized": False,
        "execution": {"max_workers": int(max_workers)},
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "sg31_development_report.json", report)
    return report



def _sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _all_cut_spans_zero(record: dict[str, Any]) -> bool:
    panels = [record["founder"], *(entry["phenotype"] for entry in record["generations"]), record["final"]]
    return all(
        float(panel["context_cut_span_abs_max"]) <= 1.0e-12
        and float(panel["fact_cut_span_abs_max"]) <= 1.0e-12
        for panel in panels
    )


def _assess_source(source: dict[str, Any], qualification: dict[str, Any]) -> dict[str, Any]:
    variation = source["ordinary-standing-variation"]
    control = source["zero-mutation-control"]
    accounting = variation["topology_accounting"]
    forbidden_mutation_fields = (
        "node_expression_mutations",
        "node_operator_mutations",
        "node_phase_mutations",
        "node_input_mutations",
        "node_output_mutations",
        "node_retention_mutations",
        "edge_expression_mutations",
        "edge_routing_mutations",
    )
    generation_panels = [entry["phenotype"] for entry in variation["generations"]]
    increasing_exposures = int(sum(int(panel["increasing_sign_crossing_count"]) for panel in generation_panels))
    decreasing_exposures = int(sum(int(panel["decreasing_sign_crossing_count"]) for panel in generation_panels))
    crossing_exposures = int(sum(int(panel["sign_crossing_count"]) for panel in generation_panels))
    static_positive_exposures = int(sum(int(panel["static_positive_count"]) for panel in generation_panels))
    static_negative_exposures = int(sum(int(panel["static_negative_count"]) for panel in generation_panels))
    zero_control_ok = bool(
        int(control["founder"]["neutral_count"]) == int(qualification["expected_lineages"])
        and int(control["final"]["neutral_count"]) == int(qualification["expected_lineages"])
        and float(control["final"]["modulation_abs_max"]) <= 1.0e-12
        and int(control["topology_accounting"]["edge_parameter_mutations"]) == 0
        and int(control["topology_accounting"]["node_modulation_mutations"]) == 0
    )
    mutation_owner_ok = bool(
        int(accounting["edge_parameter_mutations"]) > 0
        and int(accounting["node_modulation_mutations"]) > 0
        and all(int(accounting[name]) == 0 for name in forbidden_mutation_fields)
    )
    helper_audit_ok = bool(
        variation["founder_value_ownership_zero"]
        and variation["carrier_scaffold_fixed"]
        and not variation["body_context_threshold_or_basis_helper_used"]
        and not variation["correct_sign_used"]
        and not variation["correct_action_used"]
        and not variation["observer_output_enters_subject_path"]
        and variation["fixed_replacement_no_fitness_selection"]
    )
    orientation_ok = bool(
        increasing_exposures >= int(qualification["minimum_increasing_crossing_exposures"])
        and decreasing_exposures >= int(qualification["minimum_decreasing_crossing_exposures"])
        and crossing_exposures >= int(qualification["minimum_total_crossing_exposures"])
    )
    passed = bool(
        zero_control_ok
        and mutation_owner_ok
        and helper_audit_ok
        and source["repeatability_exact"]
        and variation["clone_exact"]
        and variation["checkpoint_exact"]
        and _all_cut_spans_zero(variation)
        and orientation_ok
    )
    return {
        "seed": int(source["seed"]),
        "passed": passed,
        "zero_mutation_control_ok": zero_control_ok,
        "ordinary_mutation_owner_ok": mutation_owner_ok,
        "helper_shortcut_audit_ok": helper_audit_ok,
        "repeatability_exact": bool(source["repeatability_exact"]),
        "clone_exact": bool(variation["clone_exact"]),
        "checkpoint_exact": bool(variation["checkpoint_exact"]),
        "context_fact_cut_spans_zero": bool(_all_cut_spans_zero(variation)),
        "increasing_crossing_exposures": increasing_exposures,
        "decreasing_crossing_exposures": decreasing_exposures,
        "total_crossing_exposures": crossing_exposures,
        "static_positive_exposures": static_positive_exposures,
        "static_negative_exposures": static_negative_exposures,
        "final_sign_crossing_count": int(variation["final"]["sign_crossing_count"]),
        "final_increasing_sign_crossing_count": int(variation["final"]["increasing_sign_crossing_count"]),
        "final_decreasing_sign_crossing_count": int(variation["final"]["decreasing_sign_crossing_count"]),
        "edge_parameter_mutations": int(accounting["edge_parameter_mutations"]),
        "node_modulation_mutations": int(accounting["node_modulation_mutations"]),
    }


def _parameters_from_target(target_path: str | Path) -> tuple[Parameters, dict[str, Any]]:
    target_path = Path(target_path).resolve()
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != "se-subject-vm-context-value-candidate-space-sg31-target-v1":
        raise ValueError("SG-31 target schema mismatch")
    source_path = Path(__file__).resolve()
    config_path = Path(BASE_CONFIG).resolve()
    if target.get("experiment_source_sha256") != _sha256_file(source_path):
        raise ValueError("SG-31 target experiment source identity mismatch")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-31 target config identity mismatch")
    parameters = dict(target["parameters"])
    parameters["seeds"] = tuple(int(v) for v in target["formal_seeds"] )
    parameters["context_grid"] = tuple(float(v) for v in parameters["context_grid"])
    p = Parameters(**parameters)
    p.validate()
    return p, target


def run_formal(*, target: str | Path, output: str | Path, max_workers: int, overwrite: bool = False) -> dict[str, Any]:
    p, target_payload = _parameters_from_target(target)
    if not 1 <= int(max_workers) <= len(p.seeds):
        raise ValueError("SG-31 max_workers must be within formal source count")
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        import shutil
        shutil.rmtree(root)
    root.mkdir(parents=True)
    jobs = [(int(seed), p) for seed in p.seeds]
    if int(max_workers) == 1:
        sources = [_formal_source_bundle_job(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=int(max_workers), mp_context=mp.get_context("spawn")) as pool:
            sources = list(pool.map(_formal_source_bundle_job, jobs))
    qualification = dict(target_payload["qualification"])
    source_assessments = [_assess_source(source, qualification) for source in sources]
    qualified_sources = int(sum(1 for source in source_assessments if source["passed"]))
    qualified = qualified_sources >= int(qualification["minimum_qualified_sources"])
    status = (
        "QUALIFIED-ORDINARY-CONTEXT-VALUE-CANDIDATE-SPACE-REACHABILITY"
        if qualified
        else "NOT-QUALIFIED-ORDINARY-CONTEXT-VALUE-CANDIDATE-SPACE-REACHABILITY"
    )
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "formal": True,
        "parameters": asdict(p),
        "target_file": Path(target).name,
        "target_sha256": _sha256_file(target),
        "sources": sources,
        "assessment": {
            "status": status,
            "qualified": qualified,
            "qualified_sources": qualified_sources,
            "total_sources": len(source_assessments),
            "qualification": qualification,
            "sources": source_assessments,
            "claim_scope": "ordinary generic graph-mutation candidate-space reachability only; no fitness selection and no evolved value qualification",
            "evolved_context_value_qualified": False,
            "selection_claim_authorized": False,
        },
        "shared_runtime_changed": False,
        "candidate_space_scope": "fixed low-semantic context/fact carrier scaffold; ordinary generic edge-parameter + node-modulation birth mutation only; no lifecycle selection",
        "evolved_context_value_qualified": False,
        "selection_claim_authorized": False,
        "execution": {"max_workers": int(max_workers)},
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "sg31_formal_report.json", report)
    _write_json(root / "sg31_formal_assessment.json", report["assessment"] | {
        "study_sha256": report["study_sha256"],
        "target_sha256": report["target_sha256"],
    })
    return report

def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    development = sub.add_parser("development")
    development.add_argument("--output", required=True)
    development.add_argument("--max-workers", type=int, required=True)
    development.add_argument("--overwrite", action="store_true")
    formal = sub.add_parser("formal")
    formal.add_argument("--target", required=True)
    formal.add_argument("--output", required=True)
    formal.add_argument("--max-workers", type=int, required=True)
    formal.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.command == "development":
        report = run_development(output=args.output, max_workers=int(args.max_workers), overwrite=bool(args.overwrite))
        summary = {
            "study_sha256": report["study_sha256"],
            "sources": [
                {
                    "seed": source["seed"],
                    "crossing": source["ordinary-standing-variation"]["final"]["sign_crossing_count"],
                    "increasing": source["ordinary-standing-variation"]["final"]["increasing_sign_crossing_count"],
                    "decreasing": source["ordinary-standing-variation"]["final"]["decreasing_sign_crossing_count"],
                    "static_positive": source["ordinary-standing-variation"]["final"]["static_positive_count"],
                    "static_negative": source["ordinary-standing-variation"]["final"]["static_negative_count"],
                    "repeatability_exact": source["repeatability_exact"],
                }
                for source in report["sources"]
            ],
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    elif args.command == "formal":
        report = run_formal(
            target=args.target,
            output=args.output,
            max_workers=int(args.max_workers),
            overwrite=bool(args.overwrite),
        )
        print(json.dumps(report["assessment"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
