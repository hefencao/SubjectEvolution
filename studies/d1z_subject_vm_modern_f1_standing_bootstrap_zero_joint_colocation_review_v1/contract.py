"""v0.451 source-first contract: attribution plus exact F1-v16 entry mechanics."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
ATTRIBUTION = STUDY / "attribution.json"
SCHEMA = "se-subject-vm-modern-f1-standing-zero-joint-colocation-review-v1"
REPLAY_COMMIT = "7849ded8"
F1_ENTRY_PATH = "src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py"
V449_TARGET = "studies/d1z_subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1/target.json"
V450_SUMMARY = "studies/d1z_subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1/result_summary.json"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def git_blob(commit: str, path: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=PROJECT)


def f1_v16_entry_mechanics() -> dict[str, Any]:
    text = git_blob(REPLAY_COMMIT, F1_ENTRY_PATH).decode("utf-8")
    required = (
        "donors = ordered[0::2]",
        "mates = ordered[1::2]",
        "standing = _prime_learning_standing_variation(sim, donors, seed=seed, p=p)",
        "storage.inherit_structure(\n        donors,\n        mates,",
        "if not _subject_vm_structure_equal(sim, donors, mates):",
    )
    missing = [item for item in required if item not in text]
    if missing:
        raise RuntimeError(f"F1-v16 matched-entry source contract missing: {missing}")
    return {
        "physical_founders_per_source": 512,
        "standing_donors_per_source": 256,
        "matched_mates_per_source": 256,
        "independent_final_standing_structures_per_source": 256,
        "physical_lineages_after_exact_copy_per_source": 512,
        "standing_generated_on_donors_only": True,
        "mate_structure_exact_copy_from_donor": True,
        "donor_mate_pair_is_experimental_control_not_reproduction_crossover": True,
        "source_commit": REPLAY_COMMIT,
        "source_path": F1_ENTRY_PATH,
        "source_file_sha256": hashlib.sha256(git_blob(REPLAY_COMMIT, F1_ENTRY_PATH)).hexdigest(),
    }


def build_source_audit() -> dict[str, Any]:
    attr = json.loads(ATTRIBUTION.read_text(encoding="utf-8"))
    mechanics = f1_v16_entry_mechanics()
    target = json.loads(git_blob(REPLAY_COMMIT, V449_TARGET).decode("utf-8"))
    summary = json.loads(git_blob(REPLAY_COMMIT, V450_SUMMARY).decode("utf-8"))
    unsigned = {
        "schema": SCHEMA,
        "review_experiment_id": "REVIEW_MODERN_F1_STANDING_BOOTSTRAP_ZERO_JOINT_COLOCATION_SOURCE_FIRST",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "replay_source_commit": REPLAY_COMMIT,
        "attribution_path": str(ATTRIBUTION.relative_to(PROJECT)),
        "attribution_file_sha256": file_sha256(ATTRIBUTION),
        "all_formal_digests_exact": all(v["exact"] for v in attr["formal_digest_exact"].values()),
        "formal_final_counts": summary["final_generation_counts"],
        "final_query_axis_marginals": attr["final_query_axis_marginals"],
        "final_query_axis_count_distribution": attr["final_query_axis_count_distribution"],
        "final_downstream_descriptors": attr["final_downstream_descriptors"],
        "fixed_marginal_downstream_colocation": attr["fixed_marginal_colocation"]["downstream"],
        "edge_sidecar": attr["final_edge_sidecar"],
        "f1_v16_entry_mechanics": mechanics,
        "v0449_modeled_founders_per_source": int(target["founders_per_source"]),
        "v0449_modeled_independent_lineages_per_source": int(target["founders_per_source"]),
        "v0449_modeled_final_independent_structures": int(target["final_founder_count"]),
        "actual_f1_v16_independent_standing_structures_per_source": 256,
        "actual_f1_v16_independent_final_structures_across_8_sources": 2048,
        "actual_f1_v16_physical_matched_lineages_across_8_sources": 4096,
        "actual_f1_v16_standing_mutation_births_across_8_sources_three_generations": 6144,
        "v0449_v0450_exact_selection_entry_distribution": False,
        "v0449_v0450_independent_standing_supply_audit_valid": True,
        "v0450_selection_entry_prevalence_interpretation_authorized": False,
        "query_downstream_repulsion_supported": False,
        "downstream_conjunction_sparse": True,
        "edge_neutralization_explains_zero_joint": False,
        "existing_generic_fields_can_express_missing_fact_path": True,
        "recombination_or_correlated_mutation_admitted": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_p0": "PREREGISTER_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_AUDIT",
    }
    return {**unsigned, "summary_sha256": canonical_sha256(unsigned)}


def verify_tracked() -> dict[str, Any]:
    path = STUDY / "source_audit.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    unsigned = {k: v for k, v in data.items() if k != "summary_sha256"}
    if canonical_sha256(unsigned) != data["summary_sha256"]:
        raise ValueError("v0.451 source audit canonical drift")
    return data
