"""Frozen preregistration contract for intrinsic plasticity-selection alignment."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-GENERIC-NODE-INTRINSIC-PLASTICITY-SELECTION-ALIGNMENT-V1"
TARGET_SCHEMA = "se-subject-vm-node-intrinsic-plasticity-selection-alignment-target-v1"
BANK_SCHEMA = "se-subject-vm-node-intrinsic-plasticity-selection-alignment-bank-v1"
RECORD_SCHEMA = "se-subject-vm-node-intrinsic-plasticity-selection-alignment-record-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-node-intrinsic-plasticity-selection-alignment-assessment-v1"
REVIEW_COMMIT_FULL = "0c38f12b4f9af8845cbd944294349e4c400f4f4e"
SEED_PREFIX = (
    f"{REVIEW_COMMIT_FULL}|v0.405|"
    "generic-node-intrinsic-plasticity-selection-alignment|"
)
RESULT_SUBDIR = "subject_vm_node_intrinsic_plasticity_selection_alignment_v1"
VARIANT_BANK = STUDY / "variant_bank.json"
TARGET = STUDY / "target.json"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _derived_seed(family: str, index: int) -> int:
    digest = hashlib.sha256(f"{SEED_PREFIX}{family}|{index}".encode()).digest()
    return int.from_bytes(digest[:4], "big") & 0x7FFFFFFF


def derived_standing_seeds() -> tuple[int, int]:
    return tuple(_derived_seed("standing-panel", i) for i in range(2))  # type: ignore[return-value]


def derived_ecology_seeds() -> tuple[int, int, int, int]:
    return tuple(_derived_seed("ecology", i) for i in range(4))  # type: ignore[return-value]


STANDING_SEEDS = derived_standing_seeds()
ECOLOGY_SEEDS = derived_ecology_seeds()
PANEL_ECOLOGY = (
    (ECOLOGY_SEEDS[0], ECOLOGY_SEEDS[1]),
    (ECOLOGY_SEEDS[2], ECOLOGY_SEEDS[3]),
)


@dataclass(frozen=True)
class Parameters:
    founders: int = 64
    pairs: int = 32
    max_entities: int = 192
    cycles: int = 64
    experience_density_multiplier: int = 2
    objects_per_cycle: int = 32
    material_per_channel_per_object: float = 0.0125
    base_standing_generations: int = 3
    intrinsic_generations: int = 1
    max_activation_period: int = 4
    bias_mutation_std: float = 0.25
    bias_min: float = -1.0
    bias_max: float = 1.0
    intrinsic_field_probability: float = 1.0
    minimum_unique_intrinsic_delta_signatures: int = 24
    minimum_learning_capable_base_labels: int = 8
    minimum_nonzero_effect_labels: int = 8
    minimum_distinct_effect_values: int = 4
    permutation_count: int = 4096
    permutation_p_max: float = 0.05

    def validate(self) -> None:
        if (self.founders, self.pairs, self.max_entities) != (64, 32, 192):
            raise ValueError("alignment population geometry changed")
        if (self.cycles, self.experience_density_multiplier) != (64, 2):
            raise ValueError("alignment F1 bounded scale changed")
        if (self.objects_per_cycle, self.material_per_channel_per_object) != (32, 0.0125):
            raise ValueError("alignment material-flux identity changed")
        if (self.base_standing_generations, self.intrinsic_generations) != (3, 1):
            raise ValueError("alignment standing-variation generation contract changed")
        if self.max_activation_period != 4:
            raise ValueError("alignment period bound changed")
        if (self.bias_mutation_std, self.bias_min, self.bias_max) != (0.25, -1.0, 1.0):
            raise ValueError("alignment bias mutation contract changed")
        if self.intrinsic_field_probability != 1.0:
            raise ValueError("alignment intrinsic mutation incidence changed")
        if (self.minimum_unique_intrinsic_delta_signatures, self.minimum_learning_capable_base_labels) != (24, 8):
            raise ValueError("alignment prereg source-health support gate changed")
        if (self.minimum_nonzero_effect_labels, self.minimum_distinct_effect_values) != (8, 4):
            raise ValueError("alignment ecological effect support gate changed")
        if (self.permutation_count, self.permutation_p_max) != (4096, 0.05):
            raise ValueError("alignment repeatability permutation gate changed")


def record_identities() -> tuple[tuple[int, int, str], ...]:
    rows: list[tuple[int, int, str]] = []
    for panel_index, seeds in enumerate(PANEL_ECOLOGY):
        for ecology_seed in seeds:
            for structure_arm in ("matched-preintrinsic-template", "intrinsic-period-bias"):
                rows.append((panel_index, int(ecology_seed), structure_arm))
    return tuple(rows)


def record_filename(panel_index: int, ecology_seed: int, structure_arm: str) -> str:
    safe = str(structure_arm).replace("-", "_")
    return f"panel_{int(panel_index)}__seed_{int(ecology_seed)}__{safe}.json"


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1"
    return (
        "docs/迭代/v0.404_intrinsic_evolvability_source_health后plasticity_selection_alignment_source-first审查.md",
        "docs/迭代/v0.405_generic_node_intrinsic_plasticity_selection_alignment资格预注册.md",
        f"{base}/README.md",
        f"{base}/LOCAL_RUN_COMMANDS.md",
        f"{base}/contract.py",
        f"{base}/bank.py",
        f"{base}/run_probe.py",
        f"{base}/assess.py",
        f"{base}/test_contract.py",
        f"{base}/variant_bank.json",
        "pyproject.toml",
        "src/se/__init__.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py",
        "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/topology_evolution.py",
        "tests/test_catalytic_feedback_network_incubation_f1.py",
        "tests/test_subject_vm_node_intrinsic_evolvability_v0401.py",
    )


def verify_bank(*, bank_path: Path = VARIANT_BANK) -> dict[str, Any]:
    data = json.loads(bank_path.read_text(encoding="utf-8"))
    canonical = str(data.get("canonical_sha256", ""))
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if data.get("schema") != BANK_SCHEMA:
        raise ValueError("variant bank schema drift")
    if data.get("review_commit") != REVIEW_COMMIT_FULL:
        raise ValueError("variant bank review commit drift")
    if tuple(int(v) for v in data.get("standing_seeds", [])) != STANDING_SEEDS:
        raise ValueError("variant bank standing seed drift")
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("variant bank canonical identity drift")
    p = Parameters(); p.validate()
    source_health = data.get("source_health", {})
    if source_health.get("all_panels_pass") is not True:
        raise ValueError("variant bank source-health gate not passed")
    panels = data.get("panels", [])
    if len(panels) != 2 or any(len(panel.get("variants", [])) != p.pairs for panel in panels):
        raise ValueError("variant bank panel geometry drift")
    return {
        "verified": True,
        "canonical_sha256": canonical,
        "file_sha256": file_sha256(bank_path),
        "panel_count": len(panels),
        "variant_count": sum(len(panel["variants"]) for panel in panels),
    }


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    p = Parameters(); p.validate()
    bank = verify_bank(bank_path=VARIANT_BANK)
    unsigned: dict[str, Any] = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "review_commit": REVIEW_COMMIT_FULL,
        "engineering_version": "0.266.0",
        "runtime_schema": "se-subject-vm-runtime-v26",
        "question": (
            "Does outcome-free period/base-bias standing variation create repeatable, variant-specific "
            "Learning-dependent reproductive consequences in ordinary F1 shared-world ecology beyond each "
            "variant's exact pre-intrinsic template background?"
        ),
        "seed_derivation": (
            "sha256(review commit | v0.405 | generic-node-intrinsic-plasticity-selection-alignment | "
            "family | index), first31bits"
        ),
        "standing_seeds": list(STANDING_SEEDS),
        "ecology_seeds": list(ECOLOGY_SEEDS),
        "panel_ecology": [list(row) for row in PANEL_ECOLOGY],
        "fresh_seed_exact_token_audit": {
            "tracked_repository": "NONE",
            "external_SubjectEvolution_results": "NONE",
            "audit_before_target_freeze": True,
        },
        "parameters": {
            key: getattr(p, key)
            for key in p.__dataclass_fields__
        },
        "variant_bank": bank,
        "variant_bank_role": (
            "Frozen before world execution. Each label has an outcome-free broad F1 learning-structure precursor and "
            "an exact one-birth period/bias-only descendant. Formal worlds load these exact structures; they do not "
            "generate or select structures from ecological outcomes."
        ),
        "record_identities": [
            {"panel_index": panel, "ecology_seed": seed, "structure_arm": arm}
            for panel, seed, arm in record_identities()
        ],
        "factorial_estimand": {
            "within_shared_world": "delta_births = cumulative_births_intact - cumulative_births_write_cut",
            "matched_template_difference": (
                "E(label,replicate) = delta_births_intrinsic_period_bias - "
                "delta_births_matched_preintrinsic_template"
            ),
            "primary_repeatability": (
                "Spearman rank correlation of E(label,replicate_1) versus E(label,replicate_2) across all 32 labels, "
                "evaluated independently in both standing panels"
            ),
            "secondary": "same difference-of-differences for final alive; descriptive only",
            "directional_fitness_claim": False,
        },
        "qualification_gate": {
            "all_8_records_mechanically_valid": True,
            "each_record_exact_32_pairs": True,
            "same_label_structure_exact_within_intact_write_cut_pair": True,
            "intrinsic_and_template_use_same_label_to_pair_placement_within_replicate": True,
            "independent_result_blind_label_permutation_between_ecology_replicates": True,
            "ecological_structural_feedback_plasticity_mutation_zero": True,
            "inherited_linear_policy_mutation_zero": True,
            "write_cut_acquired_state_zero_after_each_step_and_final": True,
            "both_cohorts_pay_plasticity_cost_and_receive_updates": True,
            "all_eight_actions_observed": True,
            "minimum_nonzero_E_labels_each_replicate": p.minimum_nonzero_effect_labels,
            "minimum_distinct_E_values_each_replicate": p.minimum_distinct_effect_values,
            "panel_0_spearman_positive_and_permutation_p_le": p.permutation_p_max,
            "panel_1_spearman_positive_and_permutation_p_le": p.permutation_p_max,
            "permutation_count_each_panel": p.permutation_count,
            "both_panels_must_independently_pass": True,
        },
        "permutation_test": {
            "null": "replicate-2 E values are exchangeable across variant labels under no repeatable structure identity effect",
            "permutation_generation": (
                "for each panel and permutation index, sort labels by sha256(STUDY_ID|repeatability-null|"
                "standing_seed|permutation_index|label); outcome values never enter permutation construction"
            ),
            "tail": "one-sided rho_permuted >= rho_observed",
            "p_value": "(1 + exceedance_count) / (1 + 4096)",
        },
        "mechanical_preflight": {
            "preregistration_simulation_runs": 0,
            "preregistration_simulation_step_calls": 0,
            "variant_bank_generated_with_direct_SubjectVMRuntime_only": True,
            "formal_ecology_records_executed_before_target_freeze": 0,
            "formal_result_root_exists_before_freeze": False,
        },
        "execution_contract": {
            "formal_execution_after_clean_prereg_commit_only": True,
            "simulation_records": 8,
            "worlds_per_record": 1,
            "founders_per_world": p.founders,
            "cycles_per_world": p.cycles,
            "world_ticks_per_world": p.cycles * 3,
            "shared_world_intact_write_cut_pairing": True,
            "formal_max_workers": 16,
            "single_use_result_root": True,
            "result_subdir": RESULT_SUBDIR,
            "result_root_policy": "project-external",
            "assessment_after_all_records_only": True,
            "assessment_single_use": True,
        },
        "claim_boundary": (
            "Can qualify only repeatable variant-specific interaction between frozen intrinsic period/base-bias "
            "standing structure and retained lifetime Learning under ordinary F1 ecology. It does not qualify an "
            "overall fitness advantage, Selection, integrated B0-B4 mediation, V7, RL, scalar value, policy-task "
            "performance, latent ownership, correlated motif mutation or parameter tuning."
        ),
        "not_authorized_even_if_qualified": [
            "Selection V7",
            "integrated B0-B4 target",
            "overall positive fitness/Selection claim",
            "step_scale or policy-temperature tuning",
            "same-owner B2 relaxation",
            "static/dynamic gain selector",
            "latent ownership",
            "correlated motif mutation",
        ],
        "preregistration_simulation_runs": 0,
        "source_identity": [
            {"path": rel, "sha256": file_sha256(project / rel)} for rel in target_source_paths()
        ],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path = TARGET) -> dict[str, Any]:
    data = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(data.get("canonical_sha256", ""))
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if data.get("schema") != TARGET_SCHEMA or data.get("study_id") != STUDY_ID:
        raise ValueError("alignment target schema/study drift")
    if canonical_sha256(unsigned) != canonical:
        raise ValueError("alignment target canonical drift")
    if data.get("review_commit") != REVIEW_COMMIT_FULL:
        raise ValueError("alignment review commit drift")
    if tuple(int(v) for v in data.get("standing_seeds", [])) != STANDING_SEEDS:
        raise ValueError("alignment standing seeds drift")
    if tuple(int(v) for v in data.get("ecology_seeds", [])) != ECOLOGY_SEEDS:
        raise ValueError("alignment ecology seeds drift")
    if data.get("preregistration_simulation_runs") != 0:
        raise ValueError("alignment preregistration Simulation count drift")
    bank = verify_bank(bank_path=VARIANT_BANK)
    if data.get("variant_bank") != bank:
        raise ValueError("alignment target variant bank identity drift")
    if data.get("execution_contract", {}).get("simulation_records") != 8:
        raise ValueError("alignment formal record count drift")
    for item in data.get("source_identity", []):
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"alignment source drift: {item['path']}")
    return {
        "verified": True,
        "canonical_sha256": canonical,
        "file_sha256": file_sha256(target),
        "source_identity_count": len(data["source_identity"]),
        "record_count": len(data["record_identities"]),
        "bank_file_sha256": bank["file_sha256"],
    }
