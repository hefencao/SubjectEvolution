"""Frozen structural-only contract for source-recall match causal writer co-affordance."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime, subject_vm_input_port_names
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-CAUSAL-WRITER-COAFFORDANCE-AUDIT"
PREREG_EXPERIMENT_ID = "PREREGISTER_SOURCE_RECALL_MATCH_STATIC_CAUSAL_WRITER_COAFFORDANCE_AUDIT"
EXECUTION_EXPERIMENT_ID = "EXECUTE_SOURCE_RECALL_MATCH_STATIC_CAUSAL_WRITER_COAFFORDANCE_AUDIT"
TARGET_SCHEMA = "se-subject-vm-source-recall-match-static-causal-writer-coaffordance-target-v1"
RESULT_SCHEMA = "se-subject-vm-source-recall-match-static-causal-writer-coaffordance-result-v1"
CLASSIFIER_SCHEMA = "static-source-recall-causal-writer-coaffordance-v1"
INITIAL_ENTITIES = 24
FRESH_SEEDS = {
    "P1": tuple(range(138101, 138133)),
    "P2": tuple(range(138133, 138165)),
}
RESULT_ROOT = "/home/unkloser/projects/SubjectEvolution-results/subject_vm_source_recall_match_static_causal_writer_coaffordance_v1"


def _load(name: str, relative: str):
    path = PROJECT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {relative}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NATURAL = _load(
    "source_recall_static_natural_owner",
    "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/run_panel.py",
)
V1 = _load(
    "source_recall_static_writer_v1_owner",
    "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py",
)
V2 = _load(
    "source_recall_static_policy_v2_owner",
    "studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py",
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
    return 0 <= int(node) < int(storage.node_capacity) and bool(storage.node_expressed[row, node])


def _same_tick_forward_edges(storage: Any, row: int) -> list[tuple[int, int, int]]:
    edges: list[tuple[int, int, int]] = []
    for edge in np.flatnonzero(np.asarray(storage.edge_expressed[row], dtype=bool)).tolist():
        source = int(storage.edge_source[row, edge]); target = int(storage.edge_target[row, edge])
        if not _valid_endpoint(storage, row, source) or not _valid_endpoint(storage, row, target):
            continue
        if int(storage.edge_phase_mask[row, edge] & ACTIVATION_PHASE_MASK) == 0:
            continue
        if int(storage.edge_delay[row, edge]) != 0:
            continue
        if float(storage.edge_bandwidth[row, edge]) <= 0.0:
            continue
        if float(storage.edge_forward_gate[row, edge]) == 0.0:
            continue
        if int(storage.node_activation_phase[row, source]) >= int(storage.node_activation_phase[row, target]):
            continue
        edges.append((int(edge), source, target))
    return edges


def match_reader_nodes(storage: Any, row: int) -> np.ndarray:
    effective = set(effective_match_port_indices(storage.cfg.activation))
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    ports = np.asarray(storage.node_input_port[row])
    gates = np.asarray(storage.node_input_gate[row])
    mask = expressed & (gates != 0.0) & np.asarray([int(p) in effective for p in ports], dtype=bool)
    return np.flatnonzero(mask).astype(np.int32)


def relation_reachable_nodes(storage: Any, row: int) -> np.ndarray:
    reachable = np.zeros(int(storage.node_capacity), dtype=bool)
    readers = match_reader_nodes(storage, row)
    reachable[readers] = True
    edges = _same_tick_forward_edges(storage, row)
    changed = True
    while changed:
        changed = False
        for _, source, target in edges:
            if bool(reachable[source]) and not bool(reachable[target]):
                reachable[target] = True
                changed = True
    return reachable


def relation_conditionable_loci(storage: Any, row: int) -> dict[str, Any]:
    reachable = relation_reachable_nodes(storage, row)
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    eligible_nodes = (
        expressed
        & reachable
        & ((np.asarray(storage.node_plasticity_flags[row]) & LOCAL_ELIGIBILITY_FLAG) != 0)
        & (np.asarray(storage.node_eligibility_gate[row]) != 0.0)
    )
    edge_indices: list[int] = []
    for edge, source, _target in _same_tick_forward_edges(storage, row):
        if not bool(reachable[source]):
            continue
        if int(storage.plasticity_flags[row, edge] & LOCAL_ELIGIBILITY_FLAG) == 0:
            continue
        if float(storage.edge_eligibility_gate[row, edge]) == 0.0:
            continue
        edge_indices.append(int(edge))
    return {
        "reachable_node_mask": reachable,
        "eligible_node_indices": np.flatnonzero(eligible_nodes).astype(np.int32),
        "eligible_edge_indices": np.asarray(edge_indices, dtype=np.int32),
    }


def static_causal_writer_coaffordance_record(storage: Any, row: int) -> dict[str, Any]:
    readers = match_reader_nodes(storage, row)
    loci = relation_conditionable_loci(storage, row)
    node_loci = np.asarray(loci["eligible_node_indices"], dtype=np.int32)
    edge_loci = np.asarray(loci["eligible_edge_indices"], dtype=np.int32)
    v1 = V1.static_affordance_record(storage, int(row))
    policy_reachable = V2.policy_causal_reachable_nodes(storage, int(row))
    policy_node_loci = [int(node) for node in node_loci.tolist() if bool(policy_reachable[int(node)])]
    policy_edge_loci = [
        int(edge) for edge in edge_loci.tolist()
        if bool(policy_reachable[int(storage.edge_target[int(row), int(edge)])])
    ]
    relation_conditionable = bool(node_loci.size or edge_loci.size)
    fact_mod = bool(v1["fact_causal_modulation_potential"])
    return {
        "schema": CLASSIFIER_SCHEMA,
        "structural_arrays_only": True,
        "world_or_fitness_outcome_used": False,
        "birth_mutation_enabled": False,
        "match_reader_node_count": int(readers.size),
        "relation_reachable_node_count": int(np.count_nonzero(loci["reachable_node_mask"])),
        "relation_conditionable_node_locus_count": int(node_loci.size),
        "relation_conditionable_edge_locus_count": int(edge_loci.size),
        "relation_conditionable_locus_present": relation_conditionable,
        "fact_causal_modulation_potential": fact_mod,
        "static_causal_writer_coaffordance": bool(readers.size and relation_conditionable and fact_mod),
        "relation_conditionable_policy_node_locus_count": int(len(policy_node_loci)),
        "relation_conditionable_policy_edge_locus_count": int(len(policy_edge_loci)),
        "static_causal_policy_writer_coaffordance": bool(
            readers.size and fact_mod and (policy_node_loci or policy_edge_loci)
        ),
    }


def structural_hash(storage: Any, row: int) -> str:
    h = hashlib.sha256()
    for name in storage.structural_array_names():
        arr = np.ascontiguousarray(getattr(storage, name)[int(row)])
        h.update(name.encode()); h.update(str(arr.dtype).encode()); h.update(str(arr.shape).encode()); h.update(arr.tobytes())
    return h.hexdigest()


def candidate_runtime(seed: int) -> SubjectVMRuntime:
    cfg = NATURAL.subject_vm_config()
    if cfg.topology_evolution.enabled or cfg.feedback_ingress.evolution.enabled or cfg.feedback_plasticity.evolution.enabled:
        raise RuntimeError("static causal co-affordance audit requires all relevant birth mutation owners disabled")
    rows = np.arange(INITIAL_ENTITIES, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=INITIAL_ENTITIES,
        active_rows=rows,
        entity_ids=np.arange(1, INITIAL_ENTITIES + 1, dtype=np.uint64),
        subject_ids=np.arange(1000000000, 1000000000 + INITIAL_ENTITIES * 2, 2, dtype=np.uint64),
    )
    NATURAL.NAT.randomize_graph_structure(runtime, rows, seed=int(seed))
    return runtime


def candidate_supply(seeds: tuple[int, ...]) -> dict[str, Any]:
    causal: list[dict[str, Any]] = []
    policy: list[dict[str, Any]] = []
    reader_rows = 0
    conditionable_rows = 0
    fact_mod_rows = 0
    for seed in seeds:
        runtime = candidate_runtime(int(seed)); storage = runtime.storage
        if storage is None: raise RuntimeError("static audit runtime lacks storage")
        for row in range(INITIAL_ENTITIES):
            rec = static_causal_writer_coaffordance_record(storage, row)
            reader_rows += int(rec["match_reader_node_count"] > 0)
            conditionable_rows += int(rec["relation_conditionable_locus_present"])
            fact_mod_rows += int(rec["fact_causal_modulation_potential"])
            desc = {"candidate_seed":int(seed),"source_row":int(row),"structural_sha256":structural_hash(storage,row)}
            if rec["static_causal_writer_coaffordance"]: causal.append({**desc,"classifier":rec})
            if rec["static_causal_policy_writer_coaffordance"]: policy.append({**desc,"classifier":rec})
    return {
        "seed_count":len(seeds),"structure_count":len(seeds)*INITIAL_ENTITIES,
        "match_reader_row_count":reader_rows,"relation_conditionable_row_count":conditionable_rows,"fact_causal_modulation_row_count":fact_mod_rows,
        "static_causal_writer_coaffordance_count":len(causal),
        "static_causal_writer_unique_structure_count":len({x["structural_sha256"] for x in causal}),
        "static_causal_policy_writer_coaffordance_count":len(policy),
        "static_causal_policy_writer_unique_structure_count":len({x["structural_sha256"] for x in policy}),
        "causal_descriptors":causal,"policy_descriptors":policy,
    }


def target_source_paths() -> tuple[str, ...]:
    base="studies/d1z_subject_vm_source_recall_match_static_causal_writer_coaffordance_v1"
    return (
        "docs/迭代/v0.416_source_recall_match_static_causal_writer_coaffordance资格预注册.md",
        f"{base}/README.md", f"{base}/fresh_seed_audit.json", f"{base}/contract.py", f"{base}/run_audit.py", f"{base}/test_contract.py",
        "docs/迭代/v0.415_source_recall_match_active_use_writer_coexposure_source-first审查.md",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/run_panel.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py",
        "studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/contract.py",
        "src/se/subject_vm/storage.py", "src/se/subject_vm/activation.py", "src/se/subject_vm/feedback_plasticity.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit=json.loads((STUDY/"fresh_seed_audit.json").read_text(encoding="utf-8"))
    unsigned={
        "schema":TARGET_SCHEMA,"study_id":STUDY_ID,"evidence_class":"PREREGISTRATION",
        "parent_experiment_id":"REVIEW_SOURCE_RECALL_MATCH_ACTIVE_USE_WRITER_COEXPOSURE_AFTER_NATURAL_PANEL",
        "runtime_baseline_version":"0.268.0",
        "question":"Across two fresh mutation-off neutral founder pools, how often does a configured-effective source-recall match reader have same-activation structural causal reachability to a local eligible mutable locus in an owner that also has ordinary fact-causal modulation/write affordance?",
        "fresh_seed_audit":audit,
        "panels":{k:list(v) for k,v in FRESH_SEEDS.items()},
        "structures_per_seed":INITIAL_ENTITIES,
        "classifier":{
            "schema":CLASSIFIER_SCHEMA,"structural_arrays_only":True,"world_or_fitness_outcome_used":False,"birth_mutation_enabled":False,
            "effective_match_positions":[0,1],"effective_match_port_count":8,
            "reader_requirement":"expressed node + configured-effective match input port + nonzero input gate",
            "relation_causal_path":"reader node itself plus expressed activation-enabled zero-delay positive-bandwidth nonzero-forward-gate edges with increasing activation phase",
            "relation_conditionable_node_locus":"relation-reachable expressed node with LOCAL_ELIGIBILITY_FLAG and nonzero node_eligibility_gate",
            "relation_conditionable_edge_locus":"same-tick edge whose source is relation-reachable and which has LOCAL_ELIGIBILITY_FLAG and nonzero edge_eligibility_gate",
            "writer_requirement":"historical static-policy-learning-affordance-v1 fact_causal_modulation_potential",
            "primary":"reader present && relation-conditionable locus present && fact-causal modulation potential",
            "policy_sidecar":"primary locus also has historical v2 structural potential to reach ordinary policy output",
            "activation_period_distribution_not_conditioned_on":True,
            "no_relation_frequency_or_world_timing_used":True,
        },
        "assessment":{
            "all_fixed_candidates_retained":True,"no_positive_structure_selection":True,"no_prevalence_threshold":True,"no_pool_widening":True,
            "panel_recurrence_descriptive":"report whether each independent panel contains at least one unique primary-positive structure; no capability/Selection qualification follows",
        },
        "execution_contract":{
            "simulation_runs":0,"simulation_step_calls":0,"single_use_result_root":RESULT_ROOT,"result_root_absent_at_freeze":True,
            "independent_static_execution_after_clean_prereg_commit":True,"rerun_or_pool_extension":False,
        },
        "mutation_boundary":{
            "topology_evolution":False,"feedback_ingress_evolution":False,"feedback_plasticity_evolution":False,
            "combined_mutation_supply_not_tested":True,"random_stream_namespace_audit_required_before_future_combined_mutation_claim":True,
        },
        "selection_qualification":False,"V7_authorized":False,"correlated_motif_mutation_admitted":False,"latent_ownership_admitted":False,
        "source_identity":[{"path":p,"sha256":file_sha256(project/p)} for p in target_source_paths()],
        "claim_boundary":"Fresh zero-Simulation structural supply only. Does not test natural relation timing, realized Learning, mutation search, fitness, Selection, positive value of static affordance, correlated motif necessity, latent ownership or catalytic qualification.",
    }
    return {**unsigned,"canonical_sha256":canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload=json.loads(target.read_text(encoding="utf-8")); canonical=payload.get("canonical_sha256")
    unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    if payload.get("schema")!=TARGET_SCHEMA or canonical_sha256(unsigned)!=canonical: raise ValueError("static causal co-affordance target identity mismatch")
    if payload.get("panels")!={k:list(v) for k,v in FRESH_SEEDS.items()}: raise ValueError("static causal co-affordance panel drift")
    for item in payload.get("source_identity",[]):
        p=project/item["path"]
        if not p.is_file() or file_sha256(p)!=item["sha256"]: raise ValueError(f"source identity mismatch: {item['path']}")
    return {"target_sha256":canonical,"panels":payload["panels"]}
