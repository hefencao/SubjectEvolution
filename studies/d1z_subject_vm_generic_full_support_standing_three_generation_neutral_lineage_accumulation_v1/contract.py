"""Frozen three-generation neutral standing lineage accumulation audit."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.feedback_ingress import SubjectVMFeedbackIngressAccounting
from se.subject_vm.feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from se.subject_vm.lifecycle import inherit_birth_rows
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.topology_evolution import SubjectVMTopologyEvolutionAccounting

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-GENERIC-FULL-SUPPORT-STANDING-THREE-GENERATION-NEUTRAL-LINEAGE-ACCUMULATION-V1"
PREREG_EXPERIMENT_ID = "PREREGISTER_FRESH_GENERIC_FULL_SUPPORT_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_ACCUMULATION_AUDIT"
EXECUTE_EXPERIMENT_ID = "EXECUTE_FRESH_GENERIC_FULL_SUPPORT_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_ACCUMULATION_AUDIT"
TARGET_SCHEMA = "se-subject-vm-generic-full-support-standing-three-generation-neutral-lineage-target-v1"
RESULT_SCHEMA = "se-subject-vm-generic-full-support-standing-three-generation-neutral-lineage-result-v1"
PANEL_SEEDS = {"P1": tuple(range(170101, 170133)), "P2": tuple(range(170133, 170165))}
FOUNDER_ROWS = 24
REPLACEMENT_GENERATIONS = 3
LINEAGES = sum(len(v) for v in PANEL_SEEDS.values()) * FOUNDER_ROWS
FIXED_BIRTHS = LINEAGES * REPLACEMENT_GENERATIONS
DESCENDANT_ENTITY_BASE = 170200001
DESCENDANT_SUBJECT_BASE = 170300001
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1")


def _load(name: str, rel: str):
    path = PROJECT / rel
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {rel}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BASE = _load(
    "v0435_existing_anchor_profile_owner",
    "studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/contract.py",
)
V2 = BASE.V2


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


def standing_subject_vm_config():
    """Reuse v0.432 standing-full-support byte-semantic config owner."""
    return BASE.profile_subject_vm_config("standing-full-support")


def founder_ordinal(seed: int, row: int) -> int:
    if not 170101 <= int(seed) <= 170164 or not 0 <= int(row) < FOUNDER_ROWS:
        raise ValueError("founder identity out of frozen range")
    return (int(seed) - 170101) * FOUNDER_ROWS + int(row)


def descendant_identity(seed: int, row: int, generation: int) -> tuple[int, int, int]:
    if not 1 <= int(generation) <= REPLACEMENT_GENERATIONS:
        raise ValueError("generation out of frozen range")
    index = founder_ordinal(seed, row) * REPLACEMENT_GENERATIONS + (int(generation) - 1)
    return DESCENDANT_ENTITY_BASE + index, DESCENDANT_SUBJECT_BASE + index, index


def structural_hash(storage: Any, row: int) -> str:
    return V2.structural_hash(storage, int(row))


def classifier(storage: Any, row: int) -> dict[str, Any]:
    return V2.classifier_record(storage, int(row))


def axis_summary(record: dict[str, Any]) -> dict[str, bool]:
    return {
        "query": bool(record["query_production_affordance"]),
        "reader": bool(record["match_reader_node_indices"]),
        "locus": bool(record["relation_conditionable_node_loci"] or record["relation_conditionable_edge_loci"]),
        "fact": bool(record["fact_causal_modulation_potential"]),
        "future": bool(record["future_policy_reachable_node_loci"] or record["future_policy_reachable_edge_loci"]),
        "downstream": bool(record["v1_downstream_static_preconditioned_positive"]),
        "joint": bool(record["static_preconditioned_positive_v2"]),
    }


def _materialize_parent(source: Any, row: int) -> SubjectVMStorage:
    out = SubjectVMStorage(standing_subject_vm_config(), 2)
    pe = int(source.owner_entity_id[int(row)])
    ps = int(source.owner_subject_id[int(row)])
    out.initialize_rows(
        np.asarray([0], np.int32),
        np.asarray([pe], np.uint64),
        np.asarray([ps], np.uint64),
    )
    for name in out.structural_array_names():
        getattr(out, name)[0] = getattr(source, name)[int(row)]
    out.validate_internal()
    return out


def mutate_once(source: Any, *, source_row: int, seed: int, founder_row: int, generation: int) -> tuple[SubjectVMStorage, int, dict[str, Any]]:
    st = _materialize_parent(source, source_row)
    entity_id, subject_id, global_index = descendant_identity(seed, founder_row, generation)
    topology = SubjectVMTopologyEvolutionAccounting()
    ingress = SubjectVMFeedbackIngressAccounting()
    plasticity = SubjectVMFeedbackPlasticityAccounting()
    inherit_birth_rows(
        st,
        parent_rows=np.asarray([0], np.int32),
        child_rows=np.asarray([1], np.int32),
        child_entity_ids=np.asarray([entity_id], np.uint64),
        child_subject_ids=np.asarray([subject_id], np.uint64),
        topology_evolution_accounting=topology,
        feedback_ingress_accounting=ingress,
        feedback_plasticity_accounting=plasticity,
    )
    st.validate_internal()
    c = classifier(st, 1)
    record = {
        "generation": int(generation),
        "descendant_global_index": int(global_index),
        "entity_id": int(entity_id),
        "subject_id": int(subject_id),
        "structural_sha256": structural_hash(st, 1),
        "axes": axis_summary(c),
        "classifier": c,
        "topology_accounting": asdict(topology),
        "feedback_ingress_accounting": asdict(ingress),
        "feedback_plasticity_accounting": asdict(plasticity),
    }
    return st, 1, record


def evolve_lineage(source: Any, *, source_row: int, seed: int, founder_row: int) -> dict[str, Any]:
    founder_c = classifier(source, source_row)
    founder_axes = axis_summary(founder_c)
    founder_hash = structural_hash(source, source_row)
    generations: list[dict[str, Any]] = []
    current = source
    current_row = int(source_row)
    for generation in range(1, REPLACEMENT_GENERATIONS + 1):
        current, current_row, record = mutate_once(
            current,
            source_row=current_row,
            seed=int(seed),
            founder_row=int(founder_row),
            generation=generation,
        )
        generations.append(record)
    first_joint = next((int(r["generation"]) for r in generations if r["axes"]["joint"]), None)
    return {
        "founder_seed": int(seed),
        "founder_row": int(founder_row),
        "founder_structural_sha256": founder_hash,
        "founder_axes": founder_axes,
        "founder_classifier": founder_c,
        "generations": generations,
        "first_descendant_joint_generation": first_joint,
        "all_generations_executed": len(generations) == REPLACEMENT_GENERATIONS,
    }


def _owner_mutated(record: dict[str, Any], owner: str) -> bool:
    return bool(int(record[f"{owner}_accounting"]["mutated_births"]))


def audit_panel(panel: str) -> dict[str, Any]:
    if panel not in PANEL_SEEDS:
        raise KeyError(panel)
    founder_counts = {
        "founder_structures": 0,
        "founder_query_positive": 0,
        "founder_downstream_positive": 0,
        "founder_joint_positive": 0,
        "eligible_de_novo_founder_lineages": 0,
    }
    generation_counts = {
        str(g): {
            "descendant_structures": 0,
            "query_positive": 0,
            "downstream_positive": 0,
            "joint_positive": 0,
            "founder_query_lineage_query_positive": 0,
            "founder_query_lineage_reader": 0,
            "founder_query_lineage_locus": 0,
            "founder_query_lineage_fact": 0,
            "founder_query_lineage_future": 0,
            "founder_query_lineage_downstream": 0,
            "founder_query_lineage_joint": 0,
            "topology_mutated_births": 0,
            "feedback_ingress_mutated_births": 0,
            "feedback_plasticity_mutated_births": 0,
            "all_three_owner_mutated_births": 0,
        }
        for g in range(1, REPLACEMENT_GENERATIONS + 1)
    }
    first_joint_generation = {"1": 0, "2": 0, "3": 0, "none": 0}
    lineage_records: list[dict[str, Any]] = []
    first_joint_descriptors: list[dict[str, Any]] = []
    identity_rows: list[Any] = []
    for seed in PANEL_SEEDS[panel]:
        rt = V2.candidate_runtime(int(seed))
        src = rt.storage
        if src is None:
            raise RuntimeError("candidate runtime lacks storage")
        for row in range(FOUNDER_ROWS):
            lineage = evolve_lineage(src, source_row=row, seed=int(seed), founder_row=row)
            founder = lineage["founder_axes"]
            founder_counts["founder_structures"] += 1
            founder_counts["founder_query_positive"] += int(founder["query"])
            founder_counts["founder_downstream_positive"] += int(founder["downstream"])
            founder_counts["founder_joint_positive"] += int(founder["joint"])
            eligible = bool(founder["query"] and not founder["downstream"])
            founder_counts["eligible_de_novo_founder_lineages"] += int(eligible)
            for rec in lineage["generations"]:
                g = generation_counts[str(rec["generation"])]
                axes = rec["axes"]
                g["descendant_structures"] += 1
                g["query_positive"] += int(axes["query"])
                g["downstream_positive"] += int(axes["downstream"])
                g["joint_positive"] += int(axes["joint"])
                for owner in ("topology", "feedback_ingress", "feedback_plasticity"):
                    g[f"{owner}_mutated_births"] += int(_owner_mutated(rec, owner))
                g["all_three_owner_mutated_births"] += int(
                    all(_owner_mutated(rec, owner) for owner in ("topology", "feedback_ingress", "feedback_plasticity"))
                )
                if founder["query"]:
                    g["founder_query_lineage_query_positive"] += int(axes["query"])
                    for axis in ("reader", "locus", "fact", "future", "downstream", "joint"):
                        g[f"founder_query_lineage_{axis}"] += int(axes[axis])
                identity_rows.append(
                    (
                        int(seed), int(row), int(rec["generation"]), lineage["founder_structural_sha256"],
                        int(rec["entity_id"]), int(rec["subject_id"]), rec["structural_sha256"],
                        bool(founder["query"]), bool(founder["downstream"]), bool(axes["query"]), bool(axes["downstream"]), bool(axes["joint"]),
                    )
                )
            fj = lineage["first_descendant_joint_generation"]
            key = str(fj) if eligible and fj is not None else "none"
            if eligible:
                first_joint_generation[key] += 1
                if fj is not None:
                    first = lineage["generations"][fj - 1]
                    first_joint_descriptors.append(
                        {
                            "panel": panel,
                            "founder_seed": int(seed),
                            "founder_row": int(row),
                            "founder_structural_sha256": lineage["founder_structural_sha256"],
                            "founder_axes": founder,
                            "first_joint_generation": int(fj),
                            "joint_descendant_entity_id": int(first["entity_id"]),
                            "joint_descendant_subject_id": int(first["subject_id"]),
                            "joint_descendant_structural_sha256": first["structural_sha256"],
                            "generation_axes": [r["axes"] for r in lineage["generations"]],
                        }
                    )
            lineage_records.append(lineage)
    return {
        "schema": RESULT_SCHEMA,
        "panel": panel,
        "fixed_founder_structures": len(PANEL_SEEDS[panel]) * FOUNDER_ROWS,
        "fixed_births": len(PANEL_SEEDS[panel]) * FOUNDER_ROWS * REPLACEMENT_GENERATIONS,
        "replacement_generations": REPLACEMENT_GENERATIONS,
        "founder_counts": founder_counts,
        "generation_counts": generation_counts,
        "eligible_founder_first_joint_generation": first_joint_generation,
        "first_joint_descriptors": first_joint_descriptors,
        "lineages": lineage_records,
        "identity_structure_digest": canonical_sha256(identity_rows),
        "all_lineages_all_generations_executed": True,
        "founder_query_or_downstream_not_used_for_execution": True,
        "one_to_one_only_child_parentage": True,
        "fitness_or_selection_parent_choice": False,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "world_or_fitness_outcome_used": False,
    }


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1"
    return (
        "docs/迭代/v0.435_generic_full_support_standing_three_generation_neutral_lineage_accumulation预注册.md",
        f"{base}/README.md",
        f"{base}/fresh_identity_audit.json",
        f"{base}/study.json",
        f"{base}/contract.py",
        f"{base}/run_static_audit.py",
        f"{base}/test_contract.py",
        "docs/迭代/v0.434_existing_anchor_zero_joint_composition_gap_source-first审查.md",
        "studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/posthoc_composition_gap_attribution.json",
        "studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/result_summary.json",
        "studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/target.json",
        "studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/contract.py",
        "studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py",
        "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/storage.py",
        "tests/test_subject_vm_birth_mutation_stream_namespace.py",
        "pyproject.toml",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads((STUDY / "fresh_identity_audit.json").read_text())
    cfg = standing_subject_vm_config()
    top = cfg.topology_evolution
    ingress = cfg.feedback_ingress.evolution
    plasticity = cfg.feedback_plasticity.evolution
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_GENERIC_FULL_SUPPORT_INTENSITY_ANCHOR_ZERO_JOINT_COMPOSITION_GAP",
        "runtime_baseline_version": "0.269.0",
        "runtime_schema": "se-subject-vm-runtime-v26",
        "question": "Can the unchanged standing-full-support generic birth profile accumulate a query+downstream structural joint across three inherited one-to-one births without any Selection parent choice?",
        "fresh_identity_audit": audit,
        "founder_panels": {k: list(v) for k, v in PANEL_SEEDS.items()},
        "founder_rows_per_seed": FOUNDER_ROWS,
        "lineage_count": LINEAGES,
        "replacement_generations": REPLACEMENT_GENERATIONS,
        "total_fixed_births": FIXED_BIRTHS,
        "descendant_entity_id_range": [DESCENDANT_ENTITY_BASE, DESCENDANT_ENTITY_BASE + FIXED_BIRTHS - 1],
        "descendant_subject_id_range": [DESCENDANT_SUBJECT_BASE, DESCENDANT_SUBJECT_BASE + FIXED_BIRTHS - 1],
        "standing_profile": {
            "source": "v0.432 standing-full-support",
            "owner_birth_probability": float(top.mutation_probability),
            "topology_field_probability": float(top.node_input_probability),
            "feedback_ingress_field_probability": float(ingress.port_mutation_probability),
            "node_eligibility_probability": float(plasticity.node_eligibility_probability),
            "edge_eligibility_probability": float(plasticity.edge_eligibility_probability),
            "eligibility_disable_probability": float(plasticity.disable_probability),
            "gate_mutation_std": float(top.gate_mutation_std),
            "gate_min": float(top.gate_min),
            "gate_max": float(top.gate_max),
            "feedback_plasticity_namespace": "FPLA",
            "exact_v0432_config_reuse": True,
        },
        "horizon_authority": {
            "replacement_generations": 3,
            "source": "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
            "selected_from_v0433_or_v0434_outcome": False,
        },
        "lineage_contract": {
            "one_child_per_founder_per_generation": True,
            "next_generation_parent_is_previous_generation_only_child": True,
            "all_founder_lineages_execute_all_generations": True,
            "founder_query_status_used_for_execution": False,
            "founder_downstream_status_used_for_execution": False,
            "fitness_or_selection_parent_choice": False,
            "world_outcome_used_for_parent_choice": False,
        },
        "estimands": {
            "primary": "among founders with query+ and downstream-, first descendant generation in {1,2,3} reaching query+downstream+ joint",
            "generation_sidecars": ["query", "reader", "locus", "fact", "future", "downstream", "joint"],
            "minimum_positive_required": 0,
            "no_pool_widening": True,
            "no_horizon_extension": True,
            "no_near_miss_branching": True,
        },
        "execution_contract": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": True,
            "run_only_after_clean_prereg_commit": True,
            "lineage_count": LINEAGES,
            "fixed_births": FIXED_BIRTHS,
        },
        "claim_boundary": "Static mutation/inheritance accumulation supply only. A positive shows structural reachability through neutral inherited births, not fitness enrichment or Selection. A zero does not authorize extending generations, widening founders, or adding source-specific mutation.",
        "trace_projection_mutation_admitted": False,
        "source_recall_specific_mutation_admitted": False,
        "correlated_motif_mutation_admitted": False,
        "latent_ownership_admitted": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [
            {"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()
        ],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    data = json.loads(target.read_text())
    canonical = data.get("canonical_sha256")
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("target canonical drift")
    if data["founder_panels"] != {k: list(v) for k, v in PANEL_SEEDS.items()}:
        raise ValueError("founder panel drift")
    if int(data["lineage_count"]) != LINEAGES or int(data["total_fixed_births"]) != FIXED_BIRTHS:
        raise ValueError("lineage/birth budget drift")
    if int(data["replacement_generations"]) != REPLACEMENT_GENERATIONS:
        raise ValueError("generation horizon drift")
    for item in data["source_identity"]:
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"source drift: {item['path']}")
    return {
        "target_sha256": canonical,
        "source_count": len(data["source_identity"]),
        "lineage_count": LINEAGES,
        "fixed_births": FIXED_BIRTHS,
        "replacement_generations": REPLACEMENT_GENERATIONS,
    }
