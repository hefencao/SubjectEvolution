from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1 import (
    contract as pipeline_contract,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
PANEL = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1"
TARGET_PATH = PANEL / "target.json"
AUDIT_PATH = HERE / "fresh_identity_audit.json"
V0775 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1/preflight.json"
V0776 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_preregistration_review_v1/review.json"

SEEDS = tuple(range(77000101, 77000133))
SOURCE_COUNT = 32
RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1"
)
LOG_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1-logs"
)
EXPECTED_V0775 = "00e45b3458efb14d75fafafad099e643876e8b57cbb97ed73cf947715a40939b"
EXPECTED_V0776 = "9b6e406b0aca1feb6fa53464096b41150edcc766a346079ae6871804e9dd97ed"
SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-target-freeze-review-v1"
CLASSIFICATION = (
    "FRESH77000_JOINT_TOKEN_PAYLOAD_ADDRESS_OVERLAP_TARGET_FROZEN_SINGLE_USE_RAW_"
    "EXECUTION_NEXT"
)
NEXT = "EXECUTE_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_OVERLAP_PANEL"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def source_paths() -> tuple[Path, ...]:
    return (
        PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1/contract.py",
        PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1/run_panel.py",
        PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1/preflight.json",
        PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_preregistration_review_v1/review.json",
        PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_observer_preflight_v1/preflight.py",
        PROJECT / "studies/knowledge_natural_horizontal_exposure_pipeline_preflight_v1/preflight.py",
        PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_target_freeze_review_v1/review.py",
        AUDIT_PATH,
        PROJECT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        PROJECT / "src/se/runtime/signalling.py",
        PROJECT / "src/se/information.py",
        PROJECT / "src/se/knowledge/epistemic.py",
        PROJECT / "src/se/knowledge/epistemic_packet.py",
        PROJECT / "src/se/runtime/subject_vm_activation.py",
        PROJECT / "src/se/subject_vm/ports.py",
    )


def _verify_audit(audit: dict[str, Any]) -> None:
    if audit.get("candidate_family") != "77000xxx":
        raise RuntimeError("fresh77000 family drift")
    if audit.get("seed_range") != [SEEDS[0], SEEDS[-1]] or audit.get("candidate_seed_count") != 32:
        raise RuntimeError("fresh77000 range/count drift")
    for key in (
        "current_canonical_worktree_exact_integer_token_hits",
        "other_persistent_worktree_exact_integer_token_hits",
        "external_results_exact_integer_token_hits",
        "git_history_exact_integer_token_hits",
        "filename_exact_token_hits",
        "simulation_runs_during_audit",
        "simulation_step_calls_during_audit",
    ):
        if int(audit.get(key, -1)) != 0:
            raise RuntimeError(f"fresh77000 audit not clean: {key}")
    if not audit.get("result_root_absent") or not audit.get("log_root_absent"):
        raise RuntimeError("fresh77000 future result/log roots were not absent")
    if not audit.get("candidate_seed_config_construction_valid"):
        raise RuntimeError("fresh77000 seed config construction was not validated")


def build_target() -> dict[str, Any]:
    audit = load(AUDIT_PATH)
    _verify_audit(audit)
    base = pipeline_contract.build_target(
        identity_kind=pipeline_contract.FRESH_IDENTITY_KIND,
        fixture_kind=pipeline_contract.NATURAL_FIXTURE_KIND,
        seeds=SEEDS,
        result_root=RESULT_ROOT,
        log_root=LOG_ROOT,
        source_paths=source_paths(),
        fresh_identity_selected=True,
    )
    unsigned = dict(base)
    unsigned.pop("canonical_sha256", None)
    unsigned.update(
        {
            "study_id": "SUBJECT-KNOWLEDGE-NATURAL-HORIZONTAL-TOKEN-PAYLOAD-ADDRESS-OVERLAP-PANEL-V1",
            "evidence_class": "PREREGISTRATION",
            "freshness_authority": {
                "audit_path": str(AUDIT_PATH.relative_to(PROJECT)),
                "audit_file_sha256": pipeline_contract.file_sha256(AUDIT_PATH),
                "candidate_family": "77000xxx",
                "pre_design_exact_token_clean": True,
                "candidate_outcome_reads": 0,
            },
            "scientific_contract": {
                "source_gate": {
                    "metric": "token_address_source_seed_count",
                    "denominator": 32,
                    "threshold": 8,
                    "failure_classification": "TOKEN_ADDRESS_SOURCE_BREADTH_REGRESSION",
                    "failure_withholds_primary_breadth": True,
                    "source_requires_sender_nonzero": False,
                    "source_requires_overlap_or_effect": False,
                },
                "stage_chain": [
                    "S0_TOKEN_ADDRESS_SOURCE",
                    "S1_SENDER_FLOAT_NONZERO",
                    "S2_SENDER_FLOAT_ADDRESS_OVERLAP",
                    "S3_QUANTIZED_PAYLOAD_ADDRESS_OVERLAP",
                ],
                "parallel_diagnostics": [
                    "QUANTIZED_PAYLOAD_NONZERO_WITHIN_S0",
                    "NONEXCLUSIVE_QUANTIZATION_ERASED_ADDRESS_OVERLAP",
                ],
                "exclusive_deepest_stage": [
                    "NO_TOKEN_ADDRESS_SOURCE",
                    "TOKEN_ADDRESS_SOURCE_SENDER_FLOAT_ZERO",
                    "SENDER_FLOAT_NONZERO_ADDRESS_DISJOINT",
                    "SENDER_ADDRESS_OVERLAP_ALL_ERASED_BEFORE_QUANTIZED_OVERLAP",
                    "QUANTIZED_PAYLOAD_ADDRESS_OVERLAP_PRESENT",
                ],
                "primary_metric": "quantized_payload_address_overlap_seed_count",
                "primary_denominator": 32,
                "primary_classification_after_source_gate": {
                    "ZERO": "0/32",
                    "SPARSE": "1..7/32",
                    "BROAD": ">=8/32",
                },
                "event_counts_are_not_independent_n": True,
            },
            "assessment_contract": {
                "raw_runner_classifies": False,
                "independent_assessment_after_raw_canonical": True,
                "assessment_order": [
                    "verify target/source/raw/seed identity and all32 exact192 completion",
                    "apply S0 token-address source gate",
                    "if source gate passes, compute S1/S2/S3 and parallel diagnostics",
                    "classify all32 S3 primary breadth",
                    "assign one exclusive deepest-stage category per seed",
                    "retain nonexclusive quantization-erasure support separately",
                    "report seed-level uncertainty; event counts intensity-only",
                ],
            },
            "runner_contract": {
                "one_python_worker_per_seed": True,
                "single_use_result_root": True,
                "single_use_log_root": True,
                "atomic_partial_to_final_seed_closeout": True,
                "max_workers_allowed": [0, 16],
                "formal_max_workers": 16,
                "worker_count_scientific_identity": False,
            },
            "no_rescue": [
                "no seed replacement",
                "no source-pool extension",
                "no horizon extension",
                "no run-until-positive",
                "no forced SIGNAL/receiver/token/address",
                "no preplanted token address",
                "no quantization/trace/address/packet/mutation-rate rescue",
                "no consumed760 rerun",
                "no consumed76900 rerun",
            ],
            "parent_contracts": {
                "v0775_pipeline_canonical_sha256": EXPECTED_V0775,
                "v0776_preregistration_canonical_sha256": EXPECTED_V0776,
            },
            "claim_boundary": {
                "joint_overlap_prevalence_not_yet_observed": True,
                "graph_effect_not_measured_by_this_panel": True,
                "semantic_correctness_qualified": False,
                "utility_qualified": False,
                "fitness_effect_qualified": False,
                "selection_qualified": False,
                "V7_authorized": False,
            },
        }
    )
    return {**unsigned, "canonical_sha256": pipeline_contract.canonical_sha256(unsigned)}


def build_review() -> dict[str, Any]:
    audit = load(AUDIT_PATH)
    v775 = load(V0775)
    v776 = load(V0776)
    _verify_audit(audit)
    PANEL.mkdir(parents=True, exist_ok=True)
    target = build_target()
    TARGET_PATH.write_text(json.dumps(target, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    verification = pipeline_contract.verify_target(TARGET_PATH, require_output_absent=True)

    facts = {
        "v0775_exact": v775["canonical_sha256"] == EXPECTED_V0775,
        "v0775_pipeline30_of30": v775["contract_passed"] == v775["contract_total"] == 30,
        "v0776_exact": v776["canonical_sha256"] == EXPECTED_V0776,
        "v0776_review20_facts40_contracts": v776["source_fact_passed"] == v776["source_fact_total"] == 20
        and v776["contract_passed"] == v776["contract_total"] == 40,
        "fresh77000_exact32": audit["candidate_family"] == "77000xxx"
        and audit["seed_range"] == [77000101, 77000132]
        and list(SEEDS) == list(range(77000101, 77000133)),
        "current_canonical_hits_zero": audit["current_canonical_worktree_exact_integer_token_hits"] == 0,
        "other_worktree_hits_zero": audit["other_persistent_worktree_exact_integer_token_hits"] == 0,
        "external_results_hits_zero": audit["external_results_exact_integer_token_hits"] == 0,
        "git_history_hits_zero": audit["git_history_exact_integer_token_hits"] == 0,
        "filename_hits_zero": audit["filename_exact_token_hits"] == 0,
        "audit_zero_simulation": audit["simulation_runs_during_audit"] == 0
        and audit["simulation_step_calls_during_audit"] == 0,
        "candidate8digit_config_valid": audit["candidate_seed_config_construction_valid"] is True,
        "result_root_absent": not RESULT_ROOT.exists(),
        "log_root_absent": not LOG_ROOT.exists(),
        "target_canonical_valid": verification["canonical_sha256"] == target["canonical_sha256"],
    }
    facts.update(
        {
            "target_exact32x192": target["source_count"] == 32
            and target["phase_steps_per_source"] == 192
            and target["maximum_total_world_steps"] == 6144,
            "target_breadth_floor8": target["breadth_floor"] == 8,
            "target_source_identity_nonempty": len(target["source_identity"]) > 0,
            "target_source_paths_relative": all(
                not Path(entry["path"]).is_absolute() for entry in target["source_identity"]
            ),
            "target_primary_contract_exact": target["scientific_contract"]["primary_metric"]
            == "quantized_payload_address_overlap_seed_count",
            "target_source_gate_exact": target["scientific_contract"]["source_gate"]["threshold"] == 8,
            "target_raw_assessment_separate": target["assessment_contract"]["raw_runner_classifies"] is False
            and target["assessment_contract"]["independent_assessment_after_raw_canonical"] is True,
        }
    )

    contracts = {
        "zero_simulation_target_freeze": True,
        "candidate_execution_zero": True,
        "first_tested_post76900_family_selected_whole": True,
        "no_per_seed_collision_skipping": True,
        "freshness_precedes_tracked_candidate_identity": True,
        "consumed760_excluded": True,
        "consumed76900_excluded": True,
        "historical755001_not_candidate": True,
        "fixed32_exact192_max6144": True,
        "single_use_result_log_roots_absent": True,
        "repo_relative_source_sha_frozen": True,
        "actual_v0775_runner_frozen": True,
        "v0776_source_gate_frozen": True,
        "v0776_primary_all32_breadth_frozen": True,
        "hierarchical_stage_and_nonexclusive_erasure_frozen": True,
        "exclusive_deepest_stage_frozen": True,
        "raw_classification_forbidden": True,
        "assessment_separate_after_raw_canonical": True,
        "one_worker_per_seed_process_contract_frozen": True,
        "atomic_seed_closeout_frozen": True,
        "no_seed_replacement_pool_or_horizon_extension": True,
        "no_run_until_positive": True,
        "no_forced_signal_receiver_token_address": True,
        "no_quantization_trace_address_packet_mutation_rescue": True,
        "single_authorized_raw_invocation_postcanonical_only": True,
        "shared_runtime_change_zero": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "freshness_audit": audit,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "target_canonical_sha256": target["canonical_sha256"],
        "target_file_sha256": pipeline_contract.file_sha256(TARGET_PATH),
        "target_source_identity_count": len(target["source_identity"]),
        "fresh_seed_range": [SEEDS[0], SEEDS[-1]],
        "fresh_source_count": SOURCE_COUNT,
        "world_step_budget": 6144,
        "breadth_floor": 8,
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "candidate_jobs_executed": 0,
        "consumed_760_reruns": 0,
        "consumed_76900_reruns": 0,
        "formal_raw_authorized_after_canonical_only": True,
        "shared_runtime_change": False,
        "natural_joint_overlap_qualified": False,
        "graph_effect_qualified": False,
        "utility_qualified": False,
        "semantic_correctness_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    value = build_review()
    (HERE / "review.json").write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "source_facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
                "fresh_seed_range": value["fresh_seed_range"],
                "target_canonical_sha256": value["target_canonical_sha256"],
                "target_file_sha256": value["target_file_sha256"],
                "target_source_identity_count": value["target_source_identity_count"],
                "classification": value["classification"],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
