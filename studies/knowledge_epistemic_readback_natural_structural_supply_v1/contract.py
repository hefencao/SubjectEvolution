"""Fresh ordinary-ecological repeated-birth epistemic readback structural supply contract."""
from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path
from typing import Any, Sequence
import hashlib
import importlib.util
import json

import numpy as np

from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
)
from se.subject_vm.config import validate_subject_vm_config
from se.subject_vm.epistemic_readback import SubjectVMEpistemicReadbackAccounting
from se.subject_vm.feedback_ingress import SubjectVMFeedbackIngressAccounting
from se.subject_vm.feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from se.subject_vm.lifecycle import inherit_birth_rows
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.topology_evolution import SubjectVMTopologyEvolutionAccounting

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-KNOWLEDGE-NATURAL-EPISTEMIC-READBACK-STRUCTURAL-SUPPLY-V1"
PREREG_EXPERIMENT_ID = "PREREGISTER_POST_86D_NATURAL_EPISTEMIC_READBACK_STRUCTURAL_SUPPLY"
EXECUTE_EXPERIMENT_ID = "EXECUTE_POST_86D_NATURAL_EPISTEMIC_READBACK_STRUCTURAL_SUPPLY"
TARGET_SCHEMA = "se-natural-epistemic-readback-structural-supply-target-v1"
RESULT_SCHEMA = "se-natural-epistemic-readback-structural-supply-result-v1"
PANEL_SEEDS = {"P1": tuple(range(650101, 650133)), "P2": tuple(range(650133, 650165))}
FOUNDER_ROWS = 24
TRAJECTORIES_PER_FOUNDER = 4
REPLACEMENT_GENERATIONS = 3
FOUNDER_COUNT = sum(len(v) for v in PANEL_SEEDS.values()) * FOUNDER_ROWS
TRAJECTORY_COUNT = FOUNDER_COUNT * TRAJECTORIES_PER_FOUNDER
FIXED_BIRTHS = TRAJECTORY_COUNT * REPLACEMENT_GENERATIONS
DESCENDANT_ENTITY_BASE = 650200001
DESCENDANT_SUBJECT_BASE = 650300001
DOWNSTREAM_SOURCE_SUPPORT_FLOOR_PER_PANEL = 8
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_structural_supply_v1')


def _load(name: str, rel: str):
    path = PROJECT / rel
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {rel}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


V0443 = _load(
    "v0643_v0443_budget_authority",
    "studies/d1z_subject_vm_generic_full_support_ecological_repeated_birth_neutral_supply_v1/contract.py",
)
V0642 = _load(
    "v0643_v0642_activation_preflight",
    "studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.py",
)
BASE = V0443.BASE
V2 = V0443.V2


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def ecological_readback_subject_vm_config():
    cfg = BASE.profile_subject_vm_config("ecological-full-support")
    p = V0642.F1Parameters()
    cfg = replace(
        cfg,
        activation=replace(
            cfg.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
        epistemic_readback=V0642._readback_config(
            outer_mutation_probability=float(p.ecological_topology_mutation_probability)
        ),
    )
    validate_subject_vm_config(cfg)
    if not (
        cfg.topology_evolution.mutation_probability
        == cfg.feedback_ingress.evolution.mutation_probability
        == cfg.feedback_plasticity.evolution.mutation_probability
        == cfg.epistemic_readback.evolution.mutation_probability
        == 0.01
    ):
        raise RuntimeError("ecological owner probability drift")
    return cfg


def founder_ordinal(seed: int, row: int) -> int:
    if not 650101 <= int(seed) <= 650164 or not 0 <= int(row) < FOUNDER_ROWS:
        raise ValueError("founder identity out of frozen range")
    return (int(seed) - 650101) * FOUNDER_ROWS + int(row)


def trajectory_ordinal(seed: int, row: int, branch: int) -> int:
    if not 0 <= int(branch) < TRAJECTORIES_PER_FOUNDER:
        raise ValueError("branch out of range")
    return founder_ordinal(seed, row) * TRAJECTORIES_PER_FOUNDER + int(branch)


def descendant_identity(seed: int, row: int, branch: int, generation: int) -> tuple[int, int, int]:
    if not 1 <= int(generation) <= REPLACEMENT_GENERATIONS:
        raise ValueError("generation out of range")
    index = trajectory_ordinal(seed, row, branch) * REPLACEMENT_GENERATIONS + (int(generation) - 1)
    return DESCENDANT_ENTITY_BASE + index, DESCENDANT_SUBJECT_BASE + index, index


def structural_hash(storage: SubjectVMStorage, row: int) -> str:
    payload = []
    for name in storage.structural_array_names():
        payload.append((name, np.asarray(getattr(storage, name)[int(row)]).tolist()))
    return canonical_sha256(payload)


def readback_classifier(storage: SubjectVMStorage, row: int) -> dict[str, Any]:
    r = int(row)
    expressed = np.asarray(storage.node_expressed[r], dtype=bool)
    query_mask = expressed & (storage.node_epistemic_query_port[r] >= 0) & (storage.node_epistemic_query_gate[r] != 0.0)
    request_mask = expressed & (storage.node_epistemic_request_gate[r] != 0.0)
    return {
        "query_path_count": int(np.count_nonzero(query_mask)),
        "request_path_count": int(np.count_nonzero(request_mask)),
        "query_positive": bool(np.any(query_mask)),
        "request_positive": bool(np.any(request_mask)),
        "joint_query_request_positive": bool(np.any(query_mask) and np.any(request_mask)),
    }


def materialize_parent(source: SubjectVMStorage, row: int, *, entity_id: int, subject_id: int) -> SubjectVMStorage:
    out = SubjectVMStorage(ecological_readback_subject_vm_config(), 2)
    out.initialize_rows(
        np.asarray([0], np.int32),
        np.asarray([entity_id], np.uint64),
        np.asarray([subject_id], np.uint64),
    )
    for name in out.structural_array_names():
        getattr(out, name)[0] = getattr(source, name)[int(row)]
    # New readback fields are inherited from current storage authority; historical
    # founders have disabled defaults until ordinary ecological mutation changes them.
    out.validate_internal()
    return out


def evolve_with_identity_sequence(
    source: SubjectVMStorage,
    *,
    source_row: int,
    identities: Sequence[tuple[int, int]],
) -> dict[str, Any]:
    if len(identities) != REPLACEMENT_GENERATIONS:
        raise ValueError("identity sequence length drift")
    pe = int(source.owner_entity_id[int(source_row)])
    ps = int(source.owner_subject_id[int(source_row)])
    st = materialize_parent(source, int(source_row), entity_id=pe, subject_id=ps)
    generations = []
    parent_row, child_row = 0, 1
    for generation, (entity_id, subject_id) in enumerate(identities, 1):
        ta = SubjectVMTopologyEvolutionAccounting()
        ia = SubjectVMFeedbackIngressAccounting()
        pa = SubjectVMFeedbackPlasticityAccounting()
        ra = SubjectVMEpistemicReadbackAccounting()
        inherit_birth_rows(
            st,
            parent_rows=np.asarray([parent_row], np.int32),
            child_rows=np.asarray([child_row], np.int32),
            child_entity_ids=np.asarray([entity_id], np.uint64),
            child_subject_ids=np.asarray([subject_id], np.uint64),
            topology_evolution_accounting=ta,
            feedback_ingress_accounting=ia,
            feedback_plasticity_accounting=pa,
            epistemic_readback_accounting=ra,
        )
        rec = readback_classifier(st, child_row)
        generations.append({
            "generation": int(generation),
            "entity_id": int(entity_id),
            "subject_id": int(subject_id),
            "structural_sha256": structural_hash(st, child_row),
            "readback": rec,
            "topology_accounting": asdict(ta),
            "feedback_ingress_accounting": asdict(ia),
            "feedback_plasticity_accounting": asdict(pa),
            "epistemic_readback_accounting": asdict(ra),
        })
        next_st = SubjectVMStorage(ecological_readback_subject_vm_config(), 2)
        next_st.initialize_rows(
            np.asarray([0], np.int32),
            np.asarray([entity_id], np.uint64),
            np.asarray([subject_id], np.uint64),
        )
        for name in next_st.structural_array_names():
            getattr(next_st, name)[0] = getattr(st, name)[child_row]
        next_st.validate_internal()
        st = next_st
        parent_row, child_row = 0, 1
    return {"generations": generations, "all_generations_executed": True}


def evolve_trajectory(source: SubjectVMStorage, *, source_row: int, seed: int, row: int, branch: int) -> dict[str, Any]:
    identities = [
        descendant_identity(seed, row, branch, generation)[:2]
        for generation in range(1, REPLACEMENT_GENERATIONS + 1)
    ]
    return evolve_with_identity_sequence(source, source_row=source_row, identities=identities)


def audit_panel(panel: str) -> dict[str, Any]:
    if panel not in PANEL_SEEDS:
        raise KeyError(panel)
    source_records = []
    generation_counts = {
        str(g): {"descendants": 0, "query_positive": 0, "request_positive": 0, "joint_positive": 0, "readback_mutated_births": 0}
        for g in range(1, REPLACEMENT_GENERATIONS + 1)
    }
    first_joint = {"1": 0, "2": 0, "3": 0, "none": 0}
    total_joint_descendants = 0
    for seed in PANEL_SEEDS[panel]:
        runtime = V2.candidate_runtime(int(seed))
        source = runtime.storage
        if source is None:
            raise RuntimeError("candidate runtime lacks storage")
        seed_joint = 0
        seed_trajectories = 0
        for row in range(FOUNDER_ROWS):
            for branch in range(TRAJECTORIES_PER_FOUNDER):
                seed_trajectories += 1
                evo = evolve_trajectory(source, source_row=row, seed=int(seed), row=row, branch=branch)
                first = None
                for record in evo["generations"]:
                    g = str(record["generation"])
                    r = record["readback"]
                    generation_counts[g]["descendants"] += 1
                    generation_counts[g]["query_positive"] += int(r["query_positive"])
                    generation_counts[g]["request_positive"] += int(r["request_positive"])
                    generation_counts[g]["joint_positive"] += int(r["joint_query_request_positive"])
                    generation_counts[g]["readback_mutated_births"] += int(record["epistemic_readback_accounting"]["mutated_births"])
                    total_joint_descendants += int(r["joint_query_request_positive"])
                    seed_joint += int(r["joint_query_request_positive"])
                    if first is None and r["joint_query_request_positive"]:
                        first = int(record["generation"])
                first_joint[str(first) if first is not None else "none"] += 1
        source_records.append({
            "seed": int(seed),
            "trajectory_count": int(seed_trajectories),
            "joint_descendant_count": int(seed_joint),
            "source_support": bool(seed_joint > 0),
        })
    support = sum(int(x["source_support"]) for x in source_records)
    return {
        "schema": RESULT_SCHEMA,
        "panel": panel,
        "independent_source_count": len(PANEL_SEEDS[panel]),
        "source_support_count": int(support),
        "source_support_fraction": float(support / len(PANEL_SEEDS[panel])),
        "downstream_readiness_floor": DOWNSTREAM_SOURCE_SUPPORT_FLOOR_PER_PANEL,
        "downstream_runtime_request_panel_ready": bool(support >= DOWNSTREAM_SOURCE_SUPPORT_FLOOR_PER_PANEL),
        "generation_counts": generation_counts,
        "first_joint_generation_counts": first_joint,
        "total_joint_descendants": int(total_joint_descendants),
        "source_records": source_records,
        "all_trajectories_executed": True,
        "world_or_fitness_outcome_used": False,
        "selection_parent_choice_used": False,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
    }


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.642_post_86d_natural_epistemic_readback_activation_composition机械预检.md",
        "studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.py",
        "studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.json",
        "docs/迭代/v0.641_post_86d_natural_epistemic_readback_qualification_boundary_source-first审查.md",
        "studies/d1z_subject_vm_generic_full_support_ecological_repeated_birth_neutral_supply_v1/contract.py",
        "docs/迭代/v0.443_generic_full_support_ecological_repeated_birth_neutral_supply预注册.md",
        "studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/contract.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/epistemic_readback.py",
        "pyproject.toml",
        "studies/knowledge_epistemic_readback_natural_structural_supply_v1/fresh_identity_audit.json",
        "studies/knowledge_epistemic_readback_natural_structural_supply_v1/contract.py",
        "studies/knowledge_epistemic_readback_natural_structural_supply_v1/run_static_audit.py",
        "studies/knowledge_epistemic_readback_natural_structural_supply_v1/README.md",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads((STUDY / "fresh_identity_audit.json").read_text(encoding="utf-8"))
    cfg = ecological_readback_subject_vm_config()
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "PREFLIGHT_POST_86D_NATURAL_EPISTEMIC_READBACK_ACTIVATION_COMPOSITION",
        "runtime_version": "0.288.0",
        "question": "Under the existing generic ordinary-ecological full-support birth mutation profile plus accepted readback evolution, does a fresh fixed neutral repeated-birth panel produce nonzero heritable query+request structural supply before runtime request/hit/utility or Selection?",
        "fresh_identity_audit": audit,
        "panels": {k: list(v) for k, v in PANEL_SEEDS.items()},
        "independent_source_unit": "seed",
        "independent_source_count": sum(len(v) for v in PANEL_SEEDS.values()),
        "founder_rows_per_seed": FOUNDER_ROWS,
        "fresh_founder_count": FOUNDER_COUNT,
        "trajectories_per_founder": TRAJECTORIES_PER_FOUNDER,
        "trajectory_count": TRAJECTORY_COUNT,
        "replacement_generations": REPLACEMENT_GENERATIONS,
        "total_fixed_births": FIXED_BIRTHS,
        "ecological_profile": {
            "existing_generic_scale_reused": True,
            "topology_owner_birth_probability": float(cfg.topology_evolution.mutation_probability),
            "feedback_ingress_owner_birth_probability": float(cfg.feedback_ingress.evolution.mutation_probability),
            "feedback_plasticity_owner_birth_probability": float(cfg.feedback_plasticity.evolution.mutation_probability),
            "epistemic_readback_owner_birth_probability": float(cfg.epistemic_readback.evolution.mutation_probability),
            "readback_field_probability": float(cfg.epistemic_readback.evolution.port_mutation_probability),
            "readback_gate_mutation_std": float(cfg.epistemic_readback.evolution.gate_mutation_std),
            "readback_gate_min": float(cfg.epistemic_readback.evolution.gate_min),
            "readback_gate_max": float(cfg.epistemic_readback.evolution.gate_max),
            "outcome_or_fitness_read_by_mutation": False,
        },
        "budget_authority": {
            "exact_v0443_neutral_repeated_birth_budget_reuse": True,
            "trajectory_count": TRAJECTORY_COUNT,
            "trajectories_per_founder": TRAJECTORIES_PER_FOUNDER,
            "replacement_generations": REPLACEMENT_GENERATIONS,
            "selected_from_v0642_mechanical_positive_rate": False,
            "selected_from_fresh_outcome": False,
        },
        "lineage_contract": {
            "four_independent_trajectories_per_founder": True,
            "one_child_per_trajectory_per_generation": True,
            "next_generation_parent_is_previous_generation_only_child": True,
            "all_trajectories_execute_all_generations": True,
            "founder_or_descendant_readback_status_used_for_execution": False,
            "fitness_or_selection_parent_choice": False,
            "world_outcome_used_for_parent_choice": False,
            "dynamic_or_learned_state_carried_between_static_generations": False,
        },
        "estimands": {
            "primary_structural_axes": ["query_positive", "request_positive", "joint_query_request_positive"],
            "generation_counts": [1, 2, 3],
            "first_joint_generation_counts": ["1", "2", "3", "none"],
            "source_support_by_seed": True,
            "minimum_positive_required_for_valid_execution": 0,
            "downstream_runtime_request_readiness_floor_per_32_source_panel": DOWNSTREAM_SOURCE_SUPPORT_FLOOR_PER_PANEL,
            "readiness_floor_authority": "reuse existing 32-source causal-panel minimum support breadth; not v0.642 4096-grid positive rate",
            "no_pool_widening": True,
            "no_horizon_extension": True,
            "no_seed_replacement": True,
            "zero_result_is_not_impossible_supply": True,
        },
        "execution_contract": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "fresh_supply_runs_before_clean_prereg_commit": 0,
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
            "run_only_after_clean_prereg_commit": True,
            "fixed_births": FIXED_BIRTHS,
        },
        "claim_boundary": "Fresh ordinary ecological structural-supply qualification only. Positive joint structure does not prove runtime request, older-content opportunity, hit, information effect, net utility, fitness enrichment, Selection or V7. Zero cannot authorize widening or rate tuning.",
        "runtime_request_qualification": False,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [
            {"path": rel, "sha256": file_sha256(project / rel)} for rel in target_source_paths()
        ],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    data = json.loads(target.read_text(encoding="utf-8"))
    canonical = data.get("canonical_sha256")
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("target canonical drift")
    if data["panels"] != {k: list(v) for k, v in PANEL_SEEDS.items()}:
        raise ValueError("panel drift")
    if int(data["trajectory_count"]) != TRAJECTORY_COUNT or int(data["total_fixed_births"]) != FIXED_BIRTHS:
        raise ValueError("budget drift")
    if int(data["estimands"]["minimum_positive_required_for_valid_execution"]) != 0:
        raise ValueError("structural supply execution must not require a positive")
    if int(data["estimands"]["downstream_runtime_request_readiness_floor_per_32_source_panel"]) != 8:
        raise ValueError("downstream support floor drift")
    if not bool(data["execution_contract"]["result_root_absent_at_freeze"]):
        raise ValueError("result root was not absent at freeze")
    for item in data["source_identity"]:
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"source drift: {item['path']}")
    return {
        "target_sha256": canonical,
        "independent_sources": int(data["independent_source_count"]),
        "trajectories": int(data["trajectory_count"]),
        "fixed_births": int(data["total_fixed_births"]),
        "source_count": len(data["source_identity"]),
    }
