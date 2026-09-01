"""Frozen contract for modern SubjectVM × F1 standing-bootstrap structural supply."""
from __future__ import annotations

from dataclasses import asdict
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.subject_vm import SubjectVMRuntime
from se.subjects.graph import CandidateSubjectGraph

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-MODERN-F1-CARRIER-PRESERVING-STANDING-BOOTSTRAP-SUPPLY-V1"
PREREG_EXPERIMENT_ID = "PREREGISTER_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_AUDIT"
EXECUTION_EXPERIMENT_ID = "EXECUTE_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_AUDIT"
TARGET_SCHEMA = "se-subject-vm-modern-f1-standing-bootstrap-supply-target-v1"
RESULT_SCHEMA = "se-subject-vm-modern-f1-standing-bootstrap-supply-result-v1"
SOURCES = (178101, 178105, 178109, 178113, 178117, 178121, 178125, 178129)
FOUNDERS_PER_SOURCE = 512
REPLACEMENT_GENERATIONS = 3
FINAL_FOUNDER_COUNT = len(SOURCES) * FOUNDERS_PER_SOURCE
FIXED_BIRTHS = FINAL_FOUNDER_COUNT * REPLACEMENT_GENERATIONS
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1")


def _load(name: str, rel: str) -> Any:
    p = PROJECT / rel
    spec = importlib.util.spec_from_file_location(name, p)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {rel}")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


COMPOSE = _load(
    "v0449_modern_f1_composition",
    "studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/contract.py",
)
V2 = _load(
    "v0449_static_classifier",
    "studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def standing_config():
    return COMPOSE.composed_subject_vm_config("standing")


def founder_identities(count: int = FOUNDERS_PER_SOURCE) -> tuple[np.ndarray, np.ndarray]:
    """Reproduce ordinary initial entity/body-subject identity without Simulation."""
    if int(count) < 1:
        raise ValueError("founder count must be positive")
    entity_ids = np.arange(1, int(count) + 1, dtype=np.uint64)
    lineages = entity_ids.copy()
    graph = CandidateSubjectGraph(int(count))
    rows = np.arange(int(count), dtype=np.int32)
    body_subjects, _ = graph.register_bodies(rows, lineages, tick=0)
    return entity_ids, body_subjects


def generation_child_identities(source: int, generation: int, count: int = FOUNDERS_PER_SOURCE) -> tuple[np.ndarray, np.ndarray]:
    if int(source) not in SOURCES or int(generation) not in (1, 2, 3):
        raise ValueError("identity outside frozen source/generation contract")
    base = np.uint64((int(source) + int(generation)) * 1_000_000)
    ordinal = np.arange(1, int(count) + 1, dtype=np.uint64)
    return base + ordinal, base + np.uint64(500_000) + ordinal


def structural_hash(storage: Any, row: int) -> str:
    h = hashlib.sha256()
    for name in storage.structural_array_names():
        arr = np.ascontiguousarray(getattr(storage, name)[int(row)])
        h.update(name.encode()); h.update(str(arr.dtype).encode()); h.update(str(arr.shape).encode()); h.update(arr.tobytes())
    return h.hexdigest()


def classifier(storage: Any, row: int) -> dict[str, Any]:
    return V2.classifier_record(storage, int(row))


def action_carrier_exact(storage: Any, rows: np.ndarray) -> bool:
    """F1 hard carrier invariant: eight expressed nodes, Actions 0..7 exactly once.

    Edge-expression mutation is disabled, but existing edge-routing validation may
    neutralize an invalid routed edge.  That is ordinary F1 topology semantics and
    is recorded as a sidecar rather than promoted to a new hard invariant here.
    """
    for row in np.asarray(rows, dtype=np.int32).tolist():
        expressed = np.asarray(storage.node_expressed[row], dtype=bool)
        ports = sorted(int(v) for v in np.asarray(storage.node_output_port[row])[expressed].tolist() if int(v) >= 0)
        if ports != list(range(8)) or int(np.count_nonzero(expressed)) != 8:
            return False
    return True


def run_source(source: int, *, count: int = FOUNDERS_PER_SOURCE) -> dict[str, Any]:
    """Execute one frozen zero-world standing lineage panel."""
    if int(source) not in SOURCES and int(source) != 5201:
        raise ValueError("source outside frozen panel or historical mechanics seed")
    cfg = standing_config()
    n = int(count)
    parent = np.arange(n, dtype=np.int32)
    child = np.arange(n, 2 * n, dtype=np.int32)
    entity_ids = np.zeros(2 * n, dtype=np.uint64)
    subject_ids = np.zeros(2 * n, dtype=np.uint64)
    pe, ps = founder_identities(n)
    entity_ids[parent] = pe; subject_ids[parent] = ps
    rt = SubjectVMRuntime.initialize(cfg, entity_capacity=2 * n, active_rows=parent, entity_ids=entity_ids, subject_ids=subject_ids)
    prime_role_free_mixing_standing_variation(rt, parent, seed=int(source))
    if rt.storage is None or not action_carrier_exact(rt.storage, parent):
        raise RuntimeError("registered F1 carrier invariant failed before standing births")
    generation_records: list[dict[str, Any]] = []
    identity_digest_rows: list[tuple[Any, ...]] = []
    for generation in range(1, REPLACEMENT_GENERATIONS + 1):
        if int(source) in SOURCES:
            ce, cs = generation_child_identities(int(source), generation, n)
        else:
            base = np.uint64((int(source) + generation) * 1_000_000)
            ordinal = np.arange(1, n + 1, dtype=np.uint64)
            ce, cs = base + ordinal, base + np.uint64(500_000) + ordinal
        entity_ids[child] = ce; subject_ids[child] = cs
        rt.inherit_births(parent, child, entity_ids, subject_ids)
        st = rt.storage
        assert st is not None
        if not action_carrier_exact(st, child):
            raise RuntimeError("carrier invariant changed under standing mutation")
        counts = {"query_positive": 0, "downstream_positive": 0, "joint_positive": 0}
        for ordinal, row in enumerate(child.tolist()):
            rec = classifier(st, row)
            q = bool(rec["query_production_affordance"])
            d = bool(rec["v1_downstream_static_preconditioned_positive"])
            j = bool(rec["static_preconditioned_positive_v2"])
            counts["query_positive"] += int(q); counts["downstream_positive"] += int(d); counts["joint_positive"] += int(j)
            identity_digest_rows.append((generation, ordinal, int(ce[ordinal]), int(cs[ordinal]), structural_hash(st, row), q, d, j))
        edge_counts = np.count_nonzero(np.asarray(st.edge_expressed[child], dtype=bool), axis=1)
        generation_records.append({
            "generation": generation, **counts, "carrier_exact_count": n,
            "expressed_edge_count_min": int(edge_counts.min()),
            "expressed_edge_count_max": int(edge_counts.max()),
            "subjects_with_fewer_than_8_edges": int(np.count_nonzero(edge_counts < 8)),
        })
        rt.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent] = 0; subject_ids[parent] = 0
        parent, child = child, parent
    return {
        "source": int(source), "founders": n, "replacement_generations": REPLACEMENT_GENERATIONS,
        "fixed_births": n * REPLACEMENT_GENERATIONS, "generation_records": generation_records,
        "final_generation": generation_records[-1], "identity_structure_classifier_digest": canonical_sha256(identity_digest_rows),
        "topology_accounting": asdict(rt.topology_evolution_accounting),
        "feedback_ingress_accounting": asdict(rt.feedback_ingress_accounting),
        "feedback_plasticity_accounting": asdict(rt.feedback_plasticity_accounting),
        "simulation_runs": 0, "selection_parent_choice": False,
    }


def target_source_paths() -> tuple[str, ...]:
    b = "studies/d1z_subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1"
    return (
        "docs/迭代/v0.449_modern_f1_carrier_preserving_standing_bootstrap_supply预注册.md",
        f"{b}/README.md", f"{b}/study.json", f"{b}/fresh_identity_audit.json", f"{b}/contract.py", f"{b}/run_static_audit.py",
        "docs/迭代/v0.448_modern_subject_vm_f1_ecology_config_composition_source-first审查.md",
        "studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/contract.py",
        "studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/source_audit.json",
        "docs/迭代/v0.447_generic_node_trace_projection_birth_evolvability工程实现.md",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
        "studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py",
        "src/se/subject_vm/config.py", "src/se/subject_vm/lifecycle.py", "src/se/subject_vm/topology_evolution.py", "src/se/subjects/graph.py",
        "pyproject.toml",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads((STUDY / "fresh_identity_audit.json").read_text())
    cfg = standing_config(); top = cfg.topology_evolution; ing = cfg.feedback_ingress.evolution; pla = cfg.feedback_plasticity.evolution
    unsigned = {
        "schema": TARGET_SCHEMA, "study_id": STUDY_ID, "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_MODERN_SUBJECT_VM_CAPABILITY_F1_ECOLOGY_CONFIG_COMPOSITION",
        "runtime_version": "0.270.0", "sources": list(SOURCES), "founders_per_source": FOUNDERS_PER_SOURCE,
        "replacement_generations": REPLACEMENT_GENERATIONS, "final_founder_count": FINAL_FOUNDER_COUNT, "fixed_births": FIXED_BIRTHS,
        "fresh_identity_audit": audit,
        "budget_authority": {
            "source_count": 8, "founders_per_source": 512,
            "source": "SG-47/F1-v16 formal Selection scale plus F1 three-generation standing bootstrap",
            "selected_from_current_positive_rate": False, "selected_from_fresh_outcome": False,
        },
        "standing_profile": {
            "topology_owner_probability": top.mutation_probability,
            "node_operator_probability": top.node_operator_probability, "node_phase_probability": top.node_phase_probability,
            "node_input_probability": top.node_input_probability, "node_modulation_probability": top.node_modulation_probability,
            "node_trace_probability": top.node_trace_probability, "node_output_probability": top.node_output_probability,
            "node_expression_probability": top.node_expression_probability, "edge_expression_probability": top.edge_expression_probability,
            "edge_routing_probability": top.edge_routing_probability, "edge_parameter_probability": top.edge_parameter_probability,
            "feedback_ingress_owner_probability": ing.mutation_probability, "feedback_ingress_field_probability": ing.port_mutation_probability,
            "plasticity_owner_probability": pla.mutation_probability, "node_eligibility_probability": pla.node_eligibility_probability,
            "edge_eligibility_probability": pla.edge_eligibility_probability,
        },
        "classifier": {
            "schema": V2.CLASSIFIER_SCHEMA, "query_ports": list(V2.active_query_token_ports()),
            "primary_estimand": "generation-3 final static_preconditioned_positive_v2 count across all 4096 final founders",
            "generation_1_2_process_sidecar_only": True,
        },
        "execution_contract": {
            "simulation_runs": 0, "simulation_step_calls": 0, "fitness_or_selection_parent_choice": False,
            "all_sources_all_founders_all_three_generations": True, "run_until_positive": False, "pool_widening": False,
            "formal_result_root": str(RESULT_ROOT), "formal_result_root_must_be_absent_before_execution": True,
        },
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
    }
    unsigned["canonical_sha256"] = canonical_sha256(unsigned)
    return unsigned


def verify_target(target: dict[str, Any], *, project: Path = PROJECT) -> None:
    copy = dict(target); canonical = copy.pop("canonical_sha256")
    if canonical_sha256(copy) != canonical:
        raise ValueError("target canonical SHA mismatch")
    if target["sources"] != list(SOURCES) or target["fixed_births"] != FIXED_BIRTHS:
        raise ValueError("target budget drift")
    for item in target["source_identity"]:
        if file_sha256(project / item["path"]) != item["sha256"]:
            raise ValueError(f"target source drift: {item['path']}")
