"""Frozen candidate-screen contract for static-preconditioned source-recall mediation."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    SubjectVMRuntime,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
)
from se.subject_vm.feedback_ingress import subject_vm_feedback_event_width
from se.subject_vm.feedback_plasticity import _fact_causal_modulation_nodes
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-V1"
PREREG_EXPERIMENT_ID = "PREREGISTER_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_DIAGNOSTIC"
SCREEN_EXPERIMENT_ID = "EXECUTE_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITION_SCREEN"
TARGET_SCHEMA = "se-subject-vm-source-recall-static-preconditioned-natural-mediation-candidate-target-v1"
SCREEN_SCHEMA = "se-subject-vm-source-recall-static-preconditioned-natural-mediation-screen-v1"
CLASSIFIER_SCHEMA = "static-source-recall-causal-writer-future-readback-v1"
INITIAL_ENTITIES = 24
PANEL_SEEDS = {
    "P1": tuple(range(146101, 146133)),
    "P2": tuple(range(146133, 146165)),
}
MAX_SELECTED_PER_PANEL = 8
STATIC_SCREEN_RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1_static_screen"
)


def _load(name: str, relative: str):
    path = PROJECT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {relative}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NAT = _load(
    "static_precondition_natural_graph_owner",
    "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
)
OBJ = _load(
    "static_precondition_objective_item_owner",
    "studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def subject_vm_config():
    """Rebuild the exact v0.413/v0.416 neutral source-recall input substrate."""
    base = OBJ.subject_vm_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
        objective_item_reference_token_ports=(6, 7, 19, 21),
    )
    cfg = replace(base, activation=activation)
    if int(cfg.thought_event.recall.multi_evidence_max_results) != 2:
        raise RuntimeError("static precondition screen requires historical natural K=2")
    if cfg.topology_evolution.enabled or cfg.feedback_ingress.evolution.enabled or cfg.feedback_plasticity.evolution.enabled:
        raise RuntimeError("static precondition screen requires relevant birth evolution disabled")
    return cfg


def effective_match_port_indices(activation: Any) -> tuple[int, ...]:
    names = subject_vm_input_port_names(activation)
    indices = tuple(
        i for i, name in enumerate(names)
        if "-source-recall-position-" in name
        and ("position-0-" in name or "position-1-" in name)
    )
    if len(indices) != 8:
        raise ValueError(f"expected 8 configured-effective match ports, got {len(indices)}")
    return indices


def _valid_endpoint(storage: Any, row: int, node: int) -> bool:
    return 0 <= int(node) < int(storage.node_capacity) and bool(storage.node_expressed[int(row), int(node)])


def _same_tick_forward_edges(storage: Any, row: int) -> list[tuple[int, int, int]]:
    result: list[tuple[int, int, int]] = []
    r = int(row)
    for edge in np.flatnonzero(np.asarray(storage.edge_expressed[r], dtype=bool)).tolist():
        source = int(storage.edge_source[r, edge]); target = int(storage.edge_target[r, edge])
        if not _valid_endpoint(storage, r, source) or not _valid_endpoint(storage, r, target):
            continue
        if int(storage.edge_phase_mask[r, edge] & ACTIVATION_PHASE_MASK) == 0:
            continue
        if int(storage.edge_delay[r, edge]) != 0:
            continue
        if float(storage.edge_bandwidth[r, edge]) <= 0.0 or float(storage.edge_forward_gate[r, edge]) == 0.0:
            continue
        if int(storage.node_activation_phase[r, source]) >= int(storage.node_activation_phase[r, target]):
            continue
        result.append((int(edge), source, target))
    return result


def match_reader_nodes(storage: Any, row: int) -> np.ndarray:
    effective = set(effective_match_port_indices(storage.cfg.activation))
    r = int(row)
    expressed = np.asarray(storage.node_expressed[r], dtype=bool)
    ports = np.asarray(storage.node_input_port[r])
    gates = np.asarray(storage.node_input_gate[r])
    mask = expressed & (gates != 0.0) & np.asarray([int(p) in effective for p in ports], dtype=bool)
    return np.flatnonzero(mask).astype(np.int32)


def relation_reachable_nodes(storage: Any, row: int) -> np.ndarray:
    reachable = np.zeros(int(storage.node_capacity), dtype=bool)
    reachable[match_reader_nodes(storage, row)] = True
    edges = _same_tick_forward_edges(storage, row)
    changed = True
    while changed:
        changed = False
        for _edge, source, target in edges:
            if reachable[source] and not reachable[target]:
                reachable[target] = True; changed = True
    return reachable


def relation_conditionable_loci(storage: Any, row: int) -> tuple[np.ndarray, np.ndarray]:
    r = int(row)
    reachable = relation_reachable_nodes(storage, r)
    node_mask = (
        np.asarray(storage.node_expressed[r], dtype=bool)
        & reachable
        & ((np.asarray(storage.node_plasticity_flags[r]) & LOCAL_ELIGIBILITY_FLAG) != 0)
        & (np.asarray(storage.node_eligibility_gate[r]) != 0.0)
    )
    edge_indices: list[int] = []
    for edge, source, _target in _same_tick_forward_edges(storage, r):
        if not reachable[source]:
            continue
        if int(storage.plasticity_flags[r, edge] & LOCAL_ELIGIBILITY_FLAG) == 0:
            continue
        if float(storage.edge_eligibility_gate[r, edge]) == 0.0:
            continue
        edge_indices.append(int(edge))
    return np.flatnonzero(node_mask).astype(np.int32), np.asarray(edge_indices, dtype=np.int32)


def fact_causal_modulation_potential(storage: Any, row: int) -> bool:
    r = int(row)
    feedback = np.ones(subject_vm_feedback_event_width(storage.cfg.feedback_ingress), dtype=np.float32)
    causal = _fact_causal_modulation_nodes(storage, row=r, feedback_row=feedback)
    return bool(
        np.any(np.asarray(causal, dtype=bool) & (np.asarray(storage.node_modulation_gate[r]) != 0.0))
    )


def ordinary_output_nodes(storage: Any, row: int) -> np.ndarray:
    r = int(row)
    return np.flatnonzero(
        np.asarray(storage.node_expressed[r], dtype=bool)
        & (np.asarray(storage.node_output_port[r]) >= 0)
        & (np.asarray(storage.node_output_gate[r]) != 0.0)
    ).astype(np.int32)


def future_policy_reachable_nodes(storage: Any, row: int) -> np.ndarray:
    """Nodes whose future perturbation can structurally reach an ordinary output.

    Zero-delay edges require valid same-activation phase order.  One-tick delayed
    edges read previous[source] on a later activation and therefore remain valid
    independent of source/target phase ordering.  Longer delays are unsupported
    by the current runtime and are not admitted here.
    """
    r = int(row)
    reachable = np.zeros(int(storage.node_capacity), dtype=bool)
    reachable[ordinary_output_nodes(storage, r)] = True
    edges: list[tuple[int, int]] = []
    for edge in np.flatnonzero(np.asarray(storage.edge_expressed[r], dtype=bool)).tolist():
        source = int(storage.edge_source[r, edge]); target = int(storage.edge_target[r, edge])
        if not _valid_endpoint(storage, r, source) or not _valid_endpoint(storage, r, target):
            continue
        if int(storage.edge_phase_mask[r, edge] & ACTIVATION_PHASE_MASK) == 0:
            continue
        if float(storage.edge_bandwidth[r, edge]) <= 0.0 or float(storage.edge_forward_gate[r, edge]) == 0.0:
            continue
        delay = int(storage.edge_delay[r, edge])
        if delay == 0:
            if int(storage.node_activation_phase[r, source]) >= int(storage.node_activation_phase[r, target]):
                continue
        elif delay != 1:
            continue
        edges.append((source, target))
    changed = True
    while changed:
        changed = False
        for source, target in edges:
            if reachable[target] and not reachable[source]:
                reachable[source] = True; changed = True
    return reachable


def structural_hash(storage: Any, row: int) -> str:
    h = hashlib.sha256()
    for name in storage.structural_array_names():
        arr = np.ascontiguousarray(getattr(storage, name)[int(row)])
        h.update(name.encode()); h.update(str(arr.dtype).encode()); h.update(str(arr.shape).encode()); h.update(arr.tobytes())
    return h.hexdigest()


def classifier_record(storage: Any, row: int) -> dict[str, Any]:
    r = int(row)
    readers = match_reader_nodes(storage, r)
    node_loci, edge_loci = relation_conditionable_loci(storage, r)
    fact_mod = fact_causal_modulation_potential(storage, r)
    future = future_policy_reachable_nodes(storage, r)
    future_node_loci = [int(n) for n in node_loci.tolist() if future[int(n)]]
    future_edge_loci = [
        int(e) for e in edge_loci.tolist()
        if future[int(storage.edge_target[r, int(e)])]
    ]
    primary = bool(readers.size and (node_loci.size or edge_loci.size) and fact_mod)
    positive = bool(primary and (future_node_loci or future_edge_loci))
    return {
        "schema": CLASSIFIER_SCHEMA,
        "structural_arrays_only": True,
        "world_or_fitness_outcome_used": False,
        "birth_mutation_enabled": False,
        "match_reader_node_indices": [int(x) for x in readers.tolist()],
        "relation_conditionable_node_loci": [int(x) for x in node_loci.tolist()],
        "relation_conditionable_edge_loci": [int(x) for x in edge_loci.tolist()],
        "fact_causal_modulation_potential": bool(fact_mod),
        "primary_causal_writer_coaffordance": primary,
        "future_policy_reachable_node_loci": future_node_loci,
        "future_policy_reachable_edge_loci": future_edge_loci,
        "static_preconditioned_positive": positive,
    }


def candidate_runtime(seed: int) -> SubjectVMRuntime:
    cfg = subject_vm_config()
    rows = np.arange(INITIAL_ENTITIES, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=INITIAL_ENTITIES,
        active_rows=rows,
        entity_ids=np.arange(1, INITIAL_ENTITIES + 1, dtype=np.uint64),
        subject_ids=np.arange(1000000000, 1000000000 + INITIAL_ENTITIES * 2, 2, dtype=np.uint64),
    )
    NAT.randomize_graph_structure(runtime, rows, seed=int(seed))
    return runtime


def screen_panel(panel: str) -> dict[str, Any]:
    if panel not in PANEL_SEEDS:
        raise KeyError(panel)
    positives: list[dict[str, Any]] = []
    reader_rows = primary_rows = future_rows = 0
    for seed in PANEL_SEEDS[panel]:
        runtime = candidate_runtime(int(seed)); storage = runtime.storage
        if storage is None:
            raise RuntimeError("candidate runtime lacks storage")
        for row in range(INITIAL_ENTITIES):
            rec = classifier_record(storage, row)
            reader_rows += int(bool(rec["match_reader_node_indices"]))
            primary_rows += int(rec["primary_causal_writer_coaffordance"])
            future_rows += int(bool(rec["future_policy_reachable_node_loci"] or rec["future_policy_reachable_edge_loci"]))
            if not rec["static_preconditioned_positive"]:
                continue
            positives.append({
                "panel":panel,
                "candidate_seed":int(seed),
                "source_row":int(row),
                "structural_sha256":structural_hash(storage,row),
                "classifier":rec,
            })
    selected = select_descriptors(positives)
    return {
        "seed_count":len(PANEL_SEEDS[panel]),
        "structure_count":len(PANEL_SEEDS[panel]) * INITIAL_ENTITIES,
        "match_reader_row_count":reader_rows,
        "primary_causal_writer_row_count":primary_rows,
        "future_reachable_locus_row_count":future_rows,
        "static_preconditioned_positive_count":len(positives),
        "static_preconditioned_unique_structure_count":len({x["structural_sha256"] for x in positives}),
        "selected_count":len(selected),
        "positive_descriptors":positives,
        "selected_descriptors":selected,
    }


def select_descriptors(descriptors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Outcome-blind deterministic cap; zero positives is valid and never widened."""
    ordered = sorted(
        (dict(x) for x in descriptors),
        key=lambda x: (int(x["candidate_seed"]), int(x["source_row"]), str(x["structural_sha256"])),
    )
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in ordered:
        digest = str(item["structural_sha256"])
        if digest in seen:
            continue
        seen.add(digest); result.append(item)
        if len(result) >= MAX_SELECTED_PER_PANEL:
            break
    return result


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1"
    return (
        "docs/迭代/v0.419_source_recall_match_static_preconditioned_natural_mediation候选预注册.md",
        f"{base}/README.md",
        f"{base}/fresh_seed_audit.json",
        f"{base}/contract.py",
        f"{base}/run_static_screen.py",
        f"{base}/test_contract.py",
        "docs/迭代/v0.418_source_recall_match_causal_writer_future_readback_source-first审查.md",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/feedback_plasticity.py",
    )


def build_candidate_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads((STUDY / "fresh_seed_audit.json").read_text(encoding="utf-8"))
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_SOURCE_RECALL_MATCH_CAUSAL_WRITER_FUTURE_READBACK_REACHABILITY_AFTER_STATIC_AUDIT",
        "runtime_baseline_version": "0.268.0",
        "question": "Within a fixed fresh outcome-blind founder budget, which structures satisfy existing match-reader→eligible-writer plus ordinary feedback modulation and delayed/recurrent future-output reachability, before any ordinary-world mediation run is frozen?",
        "fresh_seed_audit": audit,
        "candidate_panels": {k:list(v) for k,v in PANEL_SEEDS.items()},
        "structures_per_seed": INITIAL_ENTITIES,
        "structures_per_panel": len(PANEL_SEEDS["P1"]) * INITIAL_ENTITIES,
        "total_fixed_structures": sum(len(v) for v in PANEL_SEEDS.values()) * INITIAL_ENTITIES,
        "candidate_budget_origin": "exactly reuse v0.416 preregistered 32-seed-per-panel × 24-row budget; not adapted from v0.417 positive prevalence",
        "classifier": {
            "schema": CLASSIFIER_SCHEMA,
            "structural_arrays_only": True,
            "world_or_fitness_outcome_used": False,
            "birth_mutation_enabled": False,
            "effective_match_positions": [0,1],
            "primary": "configured-effective match reader has same-activation causal reach to local eligible node/edge locus AND same owner has ordinary fact-causal modulation potential",
            "future_readback": "at least one relation-conditionable learned locus can structurally reach an ordinary output using existing valid d0 phase-ordered edges and/or d1 previous-state edges",
            "activation_period_or_realized_relation_timing_used": False,
            "correct_action_goal_value_fitness_used": False,
        },
        "selection_rule": {
            "order": ["candidate_seed","source_row","structural_sha256"],
            "deduplicate_structural_sha256": True,
            "max_selected_per_panel": MAX_SELECTED_PER_PANEL,
            "minimum_selected_per_panel": 0,
            "no_pool_widening": True,
            "zero_or_under_cap_is_retained": True,
            "cap_origin": "pre-supply operational cohort cap of 8 per panel, matching established fresh-cohort execution scale rather than v0.417 positive count",
            "static_positive_is_positive_fitness_trait": False,
        },
        "future_natural_mediation_contract": {
            "not_executed_in_this_unit": True,
            "ordinary_world_required": True,
            "paired_conditions": ["intact","source_recall_match_neural_cut"],
            "layers": [
                "exact designated reader coordinate nonzero while reader due",
                "designated relation-conditionable locus eligibility divergence",
                "later ordinary feedback persistent write on same stable owner/locus",
                "strict-later learned-state graph/output readback after pre-read alignment",
            ],
            "no_opportunity_is_censor_not_replacement": True,
            "no_horizon_extension_after_result": True,
        },
        "execution_contract": {
            "simulation_runs":0,
            "simulation_step_calls":0,
            "candidate_screen_only":True,
            "single_use_static_screen_root":str(STATIC_SCREEN_RESULT_ROOT),
            "result_root_absent_at_freeze":True,
            "screen_only_after_clean_prereg_commit":True,
            "screen_rerun_or_pool_extension":False,
        },
        "mutation_boundary": {
            "topology_evolution":False,
            "feedback_ingress_evolution":False,
            "feedback_plasticity_evolution":False,
            "combined_mutation_supply_tested":False,
            "random_stream_namespace_audit_required_before_combined_mutation_claim":True,
        },
        "new_mechanism":False,
        "selection_qualification":False,
        "V7_authorized":False,
        "correlated_motif_mutation_admitted":False,
        "latent_ownership_admitted":False,
        "source_identity":[{"path":p,"sha256":file_sha256(project/p)} for p in target_source_paths()],
        "claim_boundary":"Candidate-screen preregistration only. No fresh structural supply has been read by the target builder; no world run, natural prevalence, realized Learning, fitness, Selection, mechanism admission or catalytic qualification is established.",
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_candidate_target(*, project: Path = PROJECT, target: Path | None = None) -> dict[str, Any]:
    path = target or (STUDY / "candidate_target.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    canonical = payload.get("canonical_sha256")
    unsigned = {k:v for k,v in payload.items() if k != "canonical_sha256"}
    if payload.get("schema") != TARGET_SCHEMA or canonical_sha256(unsigned) != canonical:
        raise ValueError("candidate target identity mismatch")
    if payload.get("candidate_panels") != {k:list(v) for k,v in PANEL_SEEDS.items()}:
        raise ValueError("candidate panel drift")
    if payload.get("selection_rule",{}).get("max_selected_per_panel") != MAX_SELECTED_PER_PANEL:
        raise ValueError("selection cap drift")
    for item in payload.get("source_identity",[]):
        p = project / item["path"]
        if not p.is_file() or file_sha256(p) != item["sha256"]:
            raise ValueError(f"source identity mismatch: {item['path']}")
    return {"target_sha256":canonical,"candidate_panels":payload["candidate_panels"]}
