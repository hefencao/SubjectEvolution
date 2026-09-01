"""Generation-2 structural-reset counterfactual with formal parent identity preserved."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import lifecycle as lifecycle_owner
from se.subject_vm.feedback_ingress import SubjectVMFeedbackIngressAccounting
from se.subject_vm.feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from se.subject_vm.lifecycle import inherit_birth_rows
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.topology_evolution import SubjectVMTopologyEvolutionAccounting

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-GENERIC-FULL-SUPPORT-STANDING-GENERATION2-PARENT-IDENTITY-PRESERVED-STRUCTURAL-RESET-COUNTERFACTUAL-V1"
PREREG_EXPERIMENT_ID = "PREREGISTER_FROZEN_170XXX_GENERATION2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL"
EXECUTE_EXPERIMENT_ID = "EXECUTE_FROZEN_170XXX_GENERATION2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL"
TARGET_SCHEMA = "se-subject-vm-standing-generation2-parent-identity-preserved-structural-reset-counterfactual-target-v1"
RESULT_SCHEMA = "se-subject-vm-standing-generation2-parent-identity-preserved-structural-reset-counterfactual-result-v1"
FORMAL_RESULT = Path("/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/result.json")
FORMAL_RESULT_CANONICAL = "849bf2e58fa34d9ecffa4a0d7a539630fb850c2913b94adec263698ec414d5e5"
FORMAL_RESULT_FILE_SHA256 = "8a42de01e644387478127c89e5b7a6c780303c1e9fbdcb500a39e6b77d17fb3e"
INVALID_V0438_RESULT = Path("/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_standing_generation2_founder_reset_counterfactual_v1/result.json")
INVALID_V0438_RESULT_FILE_SHA256 = "197574ad8dbe9ac6b8f5dbeb57f5af4b995c29db06bb7b8f90b25e5b47c691d2"
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/subject_vm_generic_full_support_standing_generation2_parent_identity_preserved_structural_reset_counterfactual_v1")


def _load(name: str, rel: str):
    path = PROJECT / rel
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {rel}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BASE = _load(
    "v0440_three_generation_owner",
    "studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/contract.py",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def formal_result() -> dict[str, Any]:
    if not FORMAL_RESULT.is_file():
        raise RuntimeError("formal v0.436 result missing")
    if file_sha256(FORMAL_RESULT) != FORMAL_RESULT_FILE_SHA256:
        raise RuntimeError("formal v0.436 result file SHA drift")
    data = json.loads(FORMAL_RESULT.read_text())
    if data.get("canonical_sha256") != FORMAL_RESULT_CANONICAL:
        raise RuntimeError("formal v0.436 result canonical drift")
    return data


def formal_lineage_map() -> dict[tuple[int, int], dict[str, Any]]:
    result = formal_result()
    out: dict[tuple[int, int], dict[str, Any]] = {}
    for panel in result["panels"].values():
        for lineage in panel["lineages"]:
            key = (int(lineage["founder_seed"]), int(lineage["founder_row"]))
            if key in out:
                raise RuntimeError("duplicate formal lineage key")
            out[key] = lineage
    if len(out) != BASE.LINEAGES:
        raise RuntimeError("formal lineage count drift")
    return out


def identity_seed(*, parent_entity_id: int, child_entity_id: int, child_subject_id: int) -> int:
    return int(
        lifecycle_owner._identity_seed(
            parent_entity_id=int(parent_entity_id),
            child_entity_id=int(child_entity_id),
            child_subject_id=int(child_subject_id),
        )
    )


def formal_generation2_seed(lineage: dict[str, Any]) -> int:
    g1, g2 = lineage["generations"][0], lineage["generations"][1]
    return identity_seed(
        parent_entity_id=int(g1["entity_id"]),
        child_entity_id=int(g2["entity_id"]),
        child_subject_id=int(g2["subject_id"]),
    )


def expected_generation_identities(seed: int, founder_row: int) -> dict[str, tuple[int, int]]:
    g1e, g1s, _ = BASE.descendant_identity(seed, founder_row, 1)
    g2e, g2s, _ = BASE.descendant_identity(seed, founder_row, 2)
    return {"g1": (int(g1e), int(g1s)), "g2": (int(g2e), int(g2s))}


def materialize_structural_reset_parent(
    founder_source: Any,
    *,
    founder_row: int,
    formal_generation1_entity_id: int,
    formal_generation1_subject_id: int,
) -> SubjectVMStorage:
    """Restore founder structure but preserve formal generation-1 owner identity."""
    out = SubjectVMStorage(BASE.standing_subject_vm_config(), 2)
    out.initialize_rows(
        np.asarray([0], np.int32),
        np.asarray([formal_generation1_entity_id], np.uint64),
        np.asarray([formal_generation1_subject_id], np.uint64),
    )
    for name in out.structural_array_names():
        getattr(out, name)[0] = getattr(founder_source, name)[int(founder_row)]
    out.validate_internal()
    return out


def structural_reset_generation2(
    founder_source: Any,
    *,
    founder_source_row: int,
    seed: int,
    founder_row: int,
    formal_lineage: dict[str, Any],
) -> dict[str, Any]:
    ids = expected_generation_identities(seed, founder_row)
    g1, g2 = formal_lineage["generations"][0], formal_lineage["generations"][1]
    if (int(g1["entity_id"]), int(g1["subject_id"])) != ids["g1"]:
        raise RuntimeError("formal generation1 identity drift")
    if (int(g2["entity_id"]), int(g2["subject_id"])) != ids["g2"]:
        raise RuntimeError("formal generation2 identity drift")

    st = materialize_structural_reset_parent(
        founder_source,
        founder_row=int(founder_source_row),
        formal_generation1_entity_id=ids["g1"][0],
        formal_generation1_subject_id=ids["g1"][1],
    )
    reset_seed = identity_seed(
        parent_entity_id=int(st.owner_entity_id[0]),
        child_entity_id=ids["g2"][0],
        child_subject_id=ids["g2"][1],
    )
    formal_seed = formal_generation2_seed(formal_lineage)
    if reset_seed != formal_seed:
        raise RuntimeError("generation2 mutation identity seed mismatch")

    topology = SubjectVMTopologyEvolutionAccounting()
    ingress = SubjectVMFeedbackIngressAccounting()
    plasticity = SubjectVMFeedbackPlasticityAccounting()
    inherit_birth_rows(
        st,
        parent_rows=np.asarray([0], np.int32),
        child_rows=np.asarray([1], np.int32),
        child_entity_ids=np.asarray([ids["g2"][0]], np.uint64),
        child_subject_ids=np.asarray([ids["g2"][1]], np.uint64),
        topology_evolution_accounting=topology,
        feedback_ingress_accounting=ingress,
        feedback_plasticity_accounting=plasticity,
    )
    st.validate_internal()
    classifier = BASE.classifier(st, 1)
    return {
        "generation": 2,
        "entity_id": ids["g2"][0],
        "subject_id": ids["g2"][1],
        "formal_generation1_parent_entity_id": ids["g1"][0],
        "formal_generation1_parent_subject_id": ids["g1"][1],
        "identity_seed": int(reset_seed),
        "identity_seed_matches_formal_generation2": True,
        "structural_sha256": BASE.structural_hash(st, 1),
        "axes": BASE.axis_summary(classifier),
        "classifier": classifier,
        "topology_accounting": asdict(topology),
        "feedback_ingress_accounting": asdict(ingress),
        "feedback_plasticity_accounting": asdict(plasticity),
    }


def raw_owner_gate_draws(identity_seed_value: int) -> dict[str, float]:
    namespace = int(lifecycle_owner._MUTATION_NAMESPACE_FEEDBACK_PLASTICITY)
    return {
        "topology": float(lifecycle_owner._draw(identity_seed_value, 80)),
        "feedback_ingress": float(lifecycle_owner._draw(identity_seed_value, 60)),
        "feedback_plasticity": float(lifecycle_owner._draw(identity_seed_value, 100, namespace=namespace)),
    }


def audit_panel(panel: str) -> dict[str, Any]:
    if panel not in BASE.PANEL_SEEDS:
        raise KeyError(panel)
    formal = formal_lineage_map()
    eligible_transitions = {
        "inherited_joint_reset_joint": 0,
        "inherited_joint_reset_nonjoint": 0,
        "inherited_nonjoint_reset_joint": 0,
        "inherited_nonjoint_reset_nonjoint": 0,
    }
    all_transitions = {key: 0 for key in eligible_transitions}
    identity_seed_match_violations = 0
    formal_positive_records: list[dict[str, Any]] = []
    reset_positive_records: list[dict[str, Any]] = []
    digest_rows: list[Any] = []
    eligible = 0

    for seed in BASE.PANEL_SEEDS[panel]:
        runtime = BASE.V2.candidate_runtime(int(seed))
        founder_source = runtime.storage
        if founder_source is None:
            raise RuntimeError("candidate runtime lacks storage")
        for row in range(BASE.FOUNDER_ROWS):
            lineage = formal[(int(seed), int(row))]
            founder_hash = BASE.structural_hash(founder_source, row)
            if founder_hash != lineage["founder_structural_sha256"]:
                raise RuntimeError("formal founder structural hash drift")
            inherited = lineage["generations"][1]
            reset = structural_reset_generation2(
                founder_source,
                founder_source_row=row,
                seed=int(seed),
                founder_row=int(row),
                formal_lineage=lineage,
            )
            formal_seed = formal_generation2_seed(lineage)
            if int(reset["identity_seed"]) != int(formal_seed):
                identity_seed_match_violations += 1

            inherited_joint = bool(inherited["axes"]["joint"])
            reset_joint = bool(reset["axes"]["joint"])
            transition = (
                ("inherited_joint_" if inherited_joint else "inherited_nonjoint_")
                + ("reset_joint" if reset_joint else "reset_nonjoint")
            )
            all_transitions[transition] += 1
            founder_axes = lineage["founder_axes"]
            is_eligible = bool(founder_axes["query"] and not founder_axes["downstream"])
            if is_eligible:
                eligible += 1
                eligible_transitions[transition] += 1

            record = {
                "panel": panel,
                "founder_seed": int(seed),
                "founder_row": int(row),
                "eligible": is_eligible,
                "founder_structural_sha256": founder_hash,
                "formal_generation1_structural_sha256": lineage["generations"][0]["structural_sha256"],
                "formal_generation1_parent_entity_id": int(lineage["generations"][0]["entity_id"]),
                "formal_generation1_parent_subject_id": int(lineage["generations"][0]["subject_id"]),
                "generation2_entity_id": int(inherited["entity_id"]),
                "generation2_subject_id": int(inherited["subject_id"]),
                "formal_generation2_identity_seed": int(formal_seed),
                "reset_generation2_identity_seed": int(reset["identity_seed"]),
                "identity_seed_match": int(formal_seed) == int(reset["identity_seed"]),
                "owner_gate_draws": raw_owner_gate_draws(int(formal_seed)),
                "inherited_structural_sha256": inherited["structural_sha256"],
                "reset_structural_sha256": reset["structural_sha256"],
                "inherited_axes": inherited["axes"],
                "reset_axes": reset["axes"],
            }
            if inherited_joint:
                formal_positive_records.append(record)
            if reset_joint:
                reset_positive_records.append(record)
            digest_rows.append(
                (
                    int(seed), int(row), founder_hash,
                    record["formal_generation1_parent_entity_id"],
                    record["generation2_entity_id"], record["generation2_subject_id"],
                    int(formal_seed), reset["structural_sha256"], is_eligible,
                    inherited_joint, reset_joint,
                )
            )

    return {
        "schema": RESULT_SCHEMA,
        "panel": panel,
        "lineages": len(BASE.PANEL_SEEDS[panel]) * BASE.FOUNDER_ROWS,
        "eligible_founder_lineages": eligible,
        "eligible_transitions": eligible_transitions,
        "all_lineage_transitions": all_transitions,
        "formal_inherited_joint_records": formal_positive_records,
        "reset_joint_records": reset_positive_records,
        "identity_seed_match_violations": identity_seed_match_violations,
        "identity_seed_match_count": len(BASE.PANEL_SEEDS[panel]) * BASE.FOUNDER_ROWS - identity_seed_match_violations,
        "reset_structure_digest": canonical_sha256(digest_rows),
        "all_lineages_executed": True,
        "formal_inherited_arm_resampled": False,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
    }


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_generic_full_support_standing_generation2_parent_identity_preserved_structural_reset_counterfactual_v1"
    return (
        "docs/迭代/v0.440_generation2_parent_identity_preserved_structural_reset_counterfactual预注册.md",
        f"{base}/README.md",
        f"{base}/study.json",
        f"{base}/contract.py",
        f"{base}/run_static_counterfactual.py",
        "docs/迭代/v0.439_generation2_founder_reset_counterfactual_not_identifiable结果.md",
        "studies/d1z_subject_vm_generic_full_support_standing_generation2_founder_reset_counterfactual_v1/result_summary.json",
        "studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/result_summary.json",
        "studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/target.json",
        "studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/contract.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/storage.py",
        "tests/test_subject_vm_birth_mutation_stream_namespace.py",
        "pyproject.toml",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    formal = formal_result()
    if not INVALID_V0438_RESULT.is_file():
        raise RuntimeError("invalid v0.438 raw result missing")
    if file_sha256(INVALID_V0438_RESULT) != INVALID_V0438_RESULT_FILE_SHA256:
        raise RuntimeError("invalid v0.438 raw result file SHA drift")
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "EXECUTE_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL",
        "runtime_baseline_version": "0.269.0",
        "runtime_schema": "se-subject-vm-runtime-v26",
        "question": "For every frozen v0.436 generation-2 lineage, does removing only generation-1 structural inheritance while preserving the formal generation-1 parent identity and formal generation-2 child identity change the generation-2 joint outcome?",
        "formal_inherited_result": {
            "path": str(FORMAL_RESULT),
            "canonical_sha256": formal["canonical_sha256"],
            "file_sha256": file_sha256(FORMAL_RESULT),
            "source_commit": "5aa95ead",
            "lineage_count": formal["lineage_count"],
            "replacement_generations": formal["replacement_generations"],
        },
        "invalid_v0438_counterfactual": {
            "path": str(INVALID_V0438_RESULT),
            "file_sha256": INVALID_V0438_RESULT_FILE_SHA256,
            "scientific_result_reused": False,
            "invalidity": "parent entity identity changed the generation2 mutation seed",
        },
        "panels": {key: list(value) for key, value in BASE.PANEL_SEEDS.items()},
        "founder_rows_per_seed": BASE.FOUNDER_ROWS,
        "lineage_count": BASE.LINEAGES,
        "eligible_founder_lineage_count": 376,
        "counterfactual_reset_births": BASE.LINEAGES,
        "intervention_contract": {
            "founder_structural_arrays_restored": True,
            "formal_generation1_parent_entity_subject_identity_preserved": True,
            "formal_generation2_child_entity_subject_identity_preserved": True,
            "identity_seed_formula": "_identity_seed(parent_entity_id, child_entity_id, child_subject_id)",
            "identity_seed_equality_required_all_lineages": True,
            "formal_inherited_arm": "read existing v0.436 generation2 descendant; do not resample",
            "reset_arm": "original founder structural arrays carried under formal g1 owner identity, then ordinary standing-full-support g2 inheritance/mutation with formal g2 child identity",
            "dynamic_or_learned_state_carried_between_static_generations": False,
        },
        "primary_estimand": {
            "stratum": "formal founder query+ AND downstream- (376 frozen lineages)",
            "transitions": [
                "inherited_joint_reset_joint",
                "inherited_joint_reset_nonjoint",
                "inherited_nonjoint_reset_joint",
                "inherited_nonjoint_reset_nonjoint",
            ],
            "formal_positive_interpretation": "For a frozen inherited-positive lineage, reset-negative with exact identity seed supports a contribution of generation1 structural inheritance to that exact deterministic generation2 outcome; reset-positive refutes necessity of generation1 structural inheritance for that outcome.",
            "field_level_necessity_claim": False,
            "new_prevalence_claim": False,
        },
        "execution_contract": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "fresh_random_supply_runs": 0,
            "counterfactual_reset_births": BASE.LINEAGES,
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": True,
            "run_only_after_clean_prereg_commit": True,
            "no_pool_widening": True,
            "no_horizon_extension": True,
        },
        "claim_boundary": "Known-outcome mechanistic counterfactual on the full frozen v0.436 panel. It can identify the contribution of generation1 structural inheritance to exact frozen generation2 outcomes under an identical mutation seed, but does not create a fresh prevalence estimate, ecological rate, fitness enrichment, Selection, or V7 evidence.",
        "trace_retarget_mutation_admitted": False,
        "source_specific_mutation_admitted": False,
        "latent_ownership_admitted": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [
            {"path": rel, "sha256": file_sha256(project / rel)} for rel in target_source_paths()
        ],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    data = json.loads(target.read_text())
    canonical = data.get("canonical_sha256")
    unsigned = {key: value for key, value in data.items() if key != "canonical_sha256"}
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("target canonical drift")
    if data["formal_inherited_result"]["canonical_sha256"] != FORMAL_RESULT_CANONICAL:
        raise ValueError("formal result canonical drift")
    if data["formal_inherited_result"]["file_sha256"] != FORMAL_RESULT_FILE_SHA256:
        raise ValueError("formal result file identity drift")
    if file_sha256(FORMAL_RESULT) != FORMAL_RESULT_FILE_SHA256:
        raise ValueError("formal result live file drift")
    if not INVALID_V0438_RESULT.is_file() or file_sha256(INVALID_V0438_RESULT) != INVALID_V0438_RESULT_FILE_SHA256:
        raise ValueError("invalid v0.438 raw result file drift")
    if data["lineage_count"] != BASE.LINEAGES or data["counterfactual_reset_births"] != BASE.LINEAGES:
        raise ValueError("lineage budget drift")
    if not data["intervention_contract"]["identity_seed_equality_required_all_lineages"]:
        raise ValueError("identity seed equality contract disabled")
    for item in data["source_identity"]:
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"source drift: {item['path']}")
    return {
        "target_sha256": canonical,
        "source_count": len(data["source_identity"]),
        "lineage_count": BASE.LINEAGES,
        "counterfactual_reset_births": BASE.LINEAGES,
    }
