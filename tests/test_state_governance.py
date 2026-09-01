from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from se.cmd import workspace as workspace_cmd
from se.state_governance import (
    CANONICAL_FAILURE_CLASSES,
    REQUIRED_REGISTRIES,
    _evidence_artifact_errors,
    delivery_name_error,
    governance_check,
    load_state,
    validate_handoff_text,
)


ROOT = Path(__file__).resolve().parents[1]


def _json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


CURRENT_GOVERNED_ENGINEERING_DRIFT_PATHS = frozenset({
    "pyproject.toml",
    "src/se/__init__.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/__init__.py",
    "src/se/subject_vm/ports.py",
    "src/se/subject_vm/lifecycle.py",
    "src/se/subject_vm/topology_evolution.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
})


def _assert_frozen_source_identity(item: dict) -> None:
    """Keep historical source pins exact except for the current governed engineering epoch."""

    relative=str(item["path"]); expected=str(item["sha256"]); path=ROOT/relative
    assert path.is_file(), relative
    actual=hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        assert relative in CURRENT_GOVERNED_ENGINEERING_DRIFT_PATHS, relative


def test_machine_state_has_exact_canonical_first_read_plane() -> None:
    manifest = _json("state/governance_manifest.json")
    assert tuple(manifest["required_machine_state"]) == REQUIRED_REGISTRIES
    assert manifest["authority_order"][:6] == [
        "state/governance_manifest.json",
        *REQUIRED_REGISTRIES,
    ]
    for relative in ("state/governance_manifest.json", *REQUIRED_REGISTRIES, "state/governance_incidents.json"):
        assert (ROOT / relative).is_file()


def test_current_sequence_matches_registry_and_preserves_frozen_prediction_progression() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments = _json("state/experiment_registry.json")
    active_id = manifest["active_experiment_id"]
    assert active_id == experiments["active_experiment_id"]
    assert manifest["active_task"]["id"] == active_id
    assert manifest["next_experiment_ids"] == experiments["next_experiment_ids"]
    assert "TOPO-T0" in set(manifest["hard_blocks"])
    assert {"PRED-P1", "PRED-G0"}.isdisjoint(set(manifest["hard_blocks"]))
    by_id = {item["id"]: item for item in experiments["experiments"]}
    assert by_id[active_id]["status"] == manifest["active_task"]["status"]
    assert by_id["KNOW-CONTROL-01"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["KNOW-CONTROL-01"]["new_mechanism"] is False
    assert by_id["ATTR-TRACE-01"]["status"] == "COMPLETE_AUDIT_SUPPORTED"
    assert by_id["SG57-PSR-01C"]["status"] == "COMPLETE_AUDIT_SUPPORTED"
    assert by_id["GEN-CONTROL-01"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["PRED-P1"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["PRED-P1"]["new_mechanism"] is True
    assert by_id["PRED-G0"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["PRED-G0"]["new_mechanism"] is False


def test_repaired_learning_substrate_panel_closes_first64_necessity_only() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    halted_id = "SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC"
    repair_id = "SUBJECT-NN-THOUGHT-EVENT-ID-COLLISION-REPAIR"
    active_id = "SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-REPAIRED"
    source_doc = "docs/迭代/v0.294_Learning_substrate_repaired_fresh诊断结果与时序边界.md"
    panel_decision_id = "DEC-SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-REPAIRED-PANEL"
    panel_evidence_id = "EVID-SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-REPAIRED-PANEL"
    active = experiments[active_id]
    halted = experiments[halted_id]
    repair = experiments[repair_id]

    assert active["source_doc"] == source_doc
    assert active["status"] == (
        "COMPLETE_FIRST64_A_B_NECESSITY_REJECTED_TEMPORAL_REVIEW_REQUIRED"
    )
    assert active["protocol"]["target_identity"] == (
        "0e8d7704c509419974ac282bf551324e869cdd52d9a3e8a40b4cfcf9fa3ceee0"
    )
    assert active["protocol"]["seeds"] == list(range(95401, 95417))
    assert active["protocol"]["pool_with_v0287_forbidden"] is True
    assert active["protocol"]["pool_with_v0290_forbidden"] is True
    execution = active["protocol"]["execution"]
    assert execution["completed_pairs"] == list(range(95401, 95417))
    assert execution["completed_arm_reports"] == 32
    assert execution["partial_pairs"] == []
    assert execution["identity_errors"] == 0
    assert execution["causal_divergence_pair_count"] == 4
    assert execution["behavior_manifestation_pair_count"] == 3
    assert execution["A_ready_necessary_compatible"] is False
    assert execution["A_ready_discriminating_support"] is False
    assert execution["B_ready_necessary_compatible"] is False
    assert execution["B_ready_discriminating_support"] is False
    assert execution["ready_nondivergent_seeds"] == [95404, 95408, 95409]
    assert [item["seed"] for item in execution["divergent_pairs"]] == [95403, 95407, 95411, 95414]
    assert execution["artifact_manifest_sha256"] == (
        "cf86ba22eb92661348aa6edad065b47c249726a3872bc8ee3c738ddf3c9a633c"
    )
    assert execution["panel_sha256"] == (
        "36d4163273ef761d643c297b170e35a04c0e1cc5eb9a00f4e0a9ce92038f1ee1"
    )
    assert execution["all_cut_channel_isolated"] is True
    assert execution["all_same_initial_graph"] is True
    assert execution["learning_gate_threshold_applied"] is False

    assert repair["status"] == "COMPLETE_IDENTITY_OWNER_REPAIR_FULL_VALIDATED"
    assert halted["status"] == "EXECUTION_HALTED_PARTIAL_RUNTIME_ID_COLLISION_NO_ASSESSMENT"
    assert halted["protocol"]["execution"]["partial_seed"] == 95312
    assert halted["protocol"]["execution"]["scientific_outcomes_interpreted"] is False

    assert decisions[panel_decision_id]["status"] == (
        "FIRST64_A_B_NECESSITY_FALSE_TEMPORAL_REVIEW_REQUIRED"
    )
    assert evidence[panel_evidence_id]["status"] == "COMPLETE_FIRST64_A_B_NECESSITY_REJECTED"
    issue = next(
        item for item in hypotheses_doc["issues"]
        if item["issue_id"] == "ISSUE-SUBJECT-NN-E6-LEARNING-SUBSTRATE-IDENTIFIABILITY"
    )
    by_hyp = {item["id"]: item for item in issue["competing_explanations"]}
    assert panel_evidence_id in by_hyp["HYP-SUBNNE6LEARN-A-EXPOSURE"]["evidence_ids"]
    assert panel_evidence_id in by_hyp["HYP-SUBNNE6LEARN-B-OWNER"]["evidence_ids"]
    assert panel_evidence_id in by_hyp["HYP-SUBNNE6LEARN-E-IDENTIFIABILITY"]["evidence_ids"]


def test_temporal_substrate_observability_review_freezes_prefix_owner() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    review_id = "SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-OBSERVABILITY-REVIEW"
    source_doc = "docs/迭代/v0.295_Learning_substrate时序prefix可观测性source-first审查.md"
    review = experiments[review_id]
    assert review["source_doc"] == source_doc
    assert review["status"] == "COMPLETE_SOURCE_REVIEW_PREFIX_CAUSAL_TEMPORAL_OWNER_FROZEN_PREREGISTRATION_REQUIRED"
    assert review["next_experiment_ids"] == ["SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-DIAGNOSTIC"]
    assert review["protocol"]["simulation_runs_authorized"] == 0
    assert review["protocol"]["fresh_target_created"] is False
    assert review["protocol"]["admitted_candidate"] == "PREFIX_CAUSAL_PRE_DIVERGENCE_STATE"
    assert review["protocol"]["canonical_temporal_index"] == "zero-based tick_records record_index"
    assert review["protocol"]["pre_divergence_prefix_rule"].endswith("excluding record d")
    assert "POSTHOC_LONGER_FIXED_WINDOW_128_256_768" in review["protocol"]["rejected_candidates"]
    assert review["protocol"]["shared_runtime_instrumentation_required"] is False
    worker = review["protocol"]["future_runner"]
    assert worker["required_worker_flag"] == "--max-workers"
    assert worker["zero_semantics"] == "runner-defined auto mode"
    assert worker["explicit_cap_example"] == 16
    assert worker["execution_metadata_only"] is True
    assert "subprocess/process" in worker["parallelism_isolation"]

    evid = "EVID-SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-OBSERVABILITY-REVIEW"
    dec = "DEC-SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-OBSERVABILITY-REVIEW"
    assert evidence[evid]["status"] == "COMPLETE_SOURCE_REVIEW_PREFIX_CAUSAL_TEMPORAL_OWNER_FROZEN"
    assert evidence[evid]["simulation_runs"] == 0
    assert decisions[dec]["status"] == "SOURCE_REVIEW_COMPLETE_PREFIX_CAUSAL_PREREGISTRATION_REQUIRED"
    assert dec in manifest["active_decision_ids"]



def test_temporal_diagnostic_is_fresh_frozen_and_general_mechanism_only() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    active_id = "SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-DIAGNOSTIC"
    result_source = "docs/迭代/v0.297_Learning_substrate_temporal_prefix诊断结果与下游机制边界.md"
    target_sha = "e5ec20f54c51eec43b386f3837a7293132cfebe4066791011289bc9f85b05e7e"
    active = experiments[active_id]
    assert active["source_doc"] == result_source
    assert active["status"] == (
        "COMPLETE_PRE_DIVERGENCE_A_B_NECESSITY_COMPATIBLE_DOWNSTREAM_GENERAL_MECHANISM_REVIEW_REQUIRED"
    )
    assert active["next_experiment_ids"] == [
        "SUBJECT-NN-E6-POST-CONSUMPTION-POLICY-CREDIT-OWNER-REVIEW"
    ]
    protocol = active["protocol"]
    assert protocol["target_identity"] == target_sha
    assert protocol["seeds"] == list(range(95501, 95517))
    assert not (set(protocol["seeds"]) & set(protocol["frozen_prior_seeds"]))
    assert protocol["ticks_per_arm"] == 1024
    assert protocol["temporal_owner"] == "PREFIX_CAUSAL_PRE_DIVERGENCE_STATE"
    assert protocol["fixed_numeric_early_window"] is None
    assert protocol["fixed_numeric_divergence_lookback"] is None
    assert protocol["nondivergent_policy"] == "censored_no_sufficiency_or_discriminating_support_claim"
    assert protocol["preregistration_simulation_runs"] == 0
    assert protocol["panel_gate_threshold"] is None
    assert protocol["experiment_specific_neural_special_cases_forbidden"] is True
    runner = protocol["runner"]
    assert runner["max_workers_allowed"] == [0, 16]
    assert runner["selected_worker_count_execution_metadata_only"] is True
    assert runner["seed_process_isolation"] is True
    assert runner["assessment_separate"] is True

    execution = protocol["execution"]
    assert execution["requested_max_workers"] == 16 == execution["resolved_max_workers"]
    assert execution["worker_count_execution_metadata_only"] is True
    assert execution["completed_pairs"] == list(range(95501, 95517))
    assert execution["completed_arm_reports"] == 32
    assert execution["partial_pairs"] == []
    assert execution["identity_errors"] == 0
    assert execution["causal_divergence_pair_count"] == 7
    assert execution["nondivergent_censored_pair_count"] == 9
    assert execution["behavior_manifestation_pair_count"] == 4
    assert execution["A_predivergence_necessary_compatible"] is True
    assert execution["B_predivergence_necessary_compatible"] is True
    assert execution["divergent_without_A_precondition_seeds"] == []
    assert execution["divergent_without_B_precondition_seeds"] == []
    assert execution["nondivergent_sufficiency_claim"] is False
    assert execution["learning_gate_threshold_applied"] is False
    assert execution["artifact_manifest_sha256"] == (
        "3e2ecacacee9d956083043d528571cdc67eb184a7c6cdd37c219cc7e0218abfc"
    )
    assert execution["panel_sha256"] == (
        "8439ae0bdffcd48aedd568c165e040cafcd1b477eb4f6431feee01a39b8ea419"
    )

    target = _json("studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/target.json")
    assert target["canonical_sha256"] == target_sha
    assert target["panel"]["fixed_numeric_early_window"] is None
    assert target["panel"]["fixed_numeric_divergence_lookback"] is None
    assert target["configuration_contract"]["experiment_specific_neural_special_cases_forbidden"] is True
    assert target["execution_contract"]["max_workers_allowed"] == [0, 16]
    assert target["execution_contract"]["selected_worker_count_is_execution_metadata_only"] is True

    prereg_evid = "EVID-SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-DIAGNOSTIC-PREREGISTRATION"
    prereg_dec = "DEC-SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-DIAGNOSTIC-PREREGISTRATION"
    panel_evid = "EVID-SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-DIAGNOSTIC-PANEL"
    panel_dec = "DEC-SUBJECT-NN-E6-LEARNING-SUBSTRATE-TEMPORAL-DIAGNOSTIC-PANEL"
    assert evidence[prereg_evid]["status"] == "TARGET_FROZEN_NOT_EXECUTED"
    assert evidence[prereg_evid]["target_identity"] == target_sha
    assert decisions[prereg_dec]["status"] == "TEMPORAL_FRESH_DIAGNOSTIC_TARGET_FROZEN_EXECUTION_AUTHORIZED_NOT_RUN"
    assert evidence[panel_evid]["status"] == "COMPLETE_PRE_DIVERGENCE_A_B_NECESSITY_COMPATIBLE"
    assert decisions[panel_dec]["status"] == (
        "PRE_DIVERGENCE_A_B_NECESSITY_COMPATIBLE_DOWNSTREAM_GENERAL_MECHANISM_REVIEW_REQUIRED"
    )
    assert panel_dec in manifest["active_decision_ids"]




def test_post_consumption_credit_owner_review_identifies_general_owner_split() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    review_id = "SUBJECT-NN-E6-POST-CONSUMPTION-POLICY-CREDIT-OWNER-REVIEW"
    source_doc = "docs/迭代/v0.298_post-consumption_canonical_decision_credit_owner_source-first审查.md"
    review = experiments[review_id]
    assert review["source_doc"] == source_doc
    assert review["next_experiment_ids"] == [
        "SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-ADMISSION"
    ]
    assert review["status"] == (
        "COMPLETE_SOURCE_REVIEW_CANONICAL_DECISION_CREDIT_OWNER_GAP_IDENTIFIED_ADMISSION_REQUIRED"
    )
    assert review["protocol"]["simulation_runs_authorized"] == 0
    assert review["protocol"]["shared_runtime_change"] is False
    assert review["protocol"]["primary_open_explanation"] == "CANONICAL_DECISION_CREDIT_OWNER_SPLIT"
    closed = review["protocol"]["closed_explanations"]
    assert closed["PERSISTENT_WRITE_MISSING"].startswith("REJECTED_")
    assert closed["LATER_NEURAL_READ_MISSING"].startswith("REJECTED_")
    assert closed["GLOBAL_CONTEXT_GENERALIZATION_MISSING"].startswith("REJECTED_")
    assert closed["POLICY_WORLD_CONSEQUENCE_PATH_MISSING"].startswith("REJECTED_")
    assert closed["V0297_RAW_IDENTIFIABILITY_MISSING"].startswith("REJECTED_")
    owners = review["protocol"]["owner_findings"]
    assert "node_learned_bias_delta" in owners["persistent_write_owner"]
    assert owners["policy_eligibility_timing"] == "currently committed before control arbitration"
    assert "post-arbitration" in owners["canonical_world_event_identity"]
    assert owners["production_exact_join_present"] is False
    candidates = review["protocol"]["candidate_review"]
    assert candidates["C1_CANONICAL_DECISION_CREDIT_CARRIER"] == "ADMISSION_REVIEW_ALLOWED_NOT_IMPLEMENTED"
    for key in (
        "C2_CONFIG_ONLY_POLICY_ELIGIBILITY_SWITCH",
        "C3_WIDEN_LOCAL_ELIGIBILITY_WINDOW",
        "C4_TRAINING_PROCESS_SUPERVISION_IN_PRODUCTION",
        "C5_OBSERVER_OR_PANEL_AWARE_SELECTOR",
        "C6_SECOND_Q_CRITIC_OPTIMIZER",
    ):
        assert candidates[key].startswith("REJECTED_")

    evid = "EVID-SUBJECT-NN-E6-POST-CONSUMPTION-POLICY-CREDIT-OWNER-REVIEW"
    dec = "DEC-SUBJECT-NN-E6-POST-CONSUMPTION-POLICY-CREDIT-OWNER-REVIEW"
    assert evidence[evid]["status"] == (
        "COMPLETE_SOURCE_REVIEW_CANONICAL_DECISION_CREDIT_OWNER_GAP_IDENTIFIED"
    )
    assert evidence[evid]["simulation_runs"] == 0
    assert decisions[dec]["status"] == (
        "SOURCE_REVIEW_COMPLETE_CANONICAL_DECISION_CREDIT_OWNER_ADMISSION_REQUIRED"
    )
    assert dec in manifest["active_decision_ids"]

    issue = next(
        item for item in hypotheses_doc["issues"]
        if item["issue_id"] == "ISSUE-SUBJECT-NN-E6-LEARNING-SUBSTRATE-IDENTIFIABILITY"
    )
    by_hyp = {item["id"]: item for item in issue["competing_explanations"]}
    # v0.298 is historical after v0.299 admission; preserve its evidence link
    # rather than freezing the current issue status at the older review stage.
    assert evid in by_hyp["HYP-SUBNNE6LEARN-B-OWNER"]["evidence_ids"]
    assert evid in by_hyp["HYP-SUBNNE6LEARN-E-IDENTIFIABILITY"]["evidence_ids"]



def test_canonical_decision_causal_ancestry_carrier_admission_is_general_and_not_e6_rescue() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}
    exp_id = "SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-ADMISSION"
    source = "docs/迭代/v0.299_canonical_decision_causal_ancestry_carrier准入审查.md"
    exp = experiments[exp_id]
    assert exp["source_doc"] == source
    assert exp["next_experiment_ids"] == [
        "SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-IMPLEMENTATION"
    ]
    assert exp["status"] == (
        "COMPLETE_DESIGN_ADMISSION_DEFAULT_OFF_GENERAL_CARRIER_IMPLEMENTATION_AUTHORIZED_NOT_E6_RESCUE"
    )
    assert exp["new_mechanism"] is True
    admission = exp["mechanism_admission"]
    assert admission["unexplained_observation_evidence_ids"] == [
        "EVID-SUBJECT-NN-E6-POST-CONSUMPTION-POLICY-CREDIT-OWNER-REVIEW"
    ]
    protocol = exp["protocol"]
    assert protocol["simulation_runs_authorized"] == 0
    assert protocol["shared_runtime_change"] is False
    assert protocol["current_e6_existing_mechanisms_adequate_for_lifetime_mediation"] is True
    assert protocol["current_e6_rescue_authorized"] is False
    assert protocol["admitted_component"] == "CANONICAL_DECISION_CAUSAL_ANCESTRY_CARRIER"
    assert protocol["admission_status"] == "ADMITTED_DEFAULT_OFF_GENERAL_PROVENANCE_COMPONENT_ONLY"
    c = protocol["component_contract"]
    assert c["reuse_existing_policy_causal_ancestry"] is True
    assert c["capture_net_policy_mark_contribution"] is True
    assert c["bind_event_identity_post_arbitration"] is True
    assert c["canonical_event_id_owner"] == "ActionIntentBatch.intent_id"
    assert c["body_policy_ownership_required"] is True
    assert c["controller_replacement_fail_closed"] is True
    assert c["reads_consequence"] is False
    assert c["writes_learned_delta"] is False
    assert c["knows_target_or_argument_semantics"] is False
    assert c["changes_action_or_world"] is False
    assert c["default_off"] is True
    assert all(str(v).startswith("REJECTED") for v in protocol["rejected_designs"].values())

    evid = "EVID-SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-ADMISSION"
    dec = "DEC-SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-ADMISSION"
    assert evidence[evid]["status"] == "COMPLETE_DESIGN_ADMISSION_DEFAULT_OFF_GENERAL_PROVENANCE_COMPONENT"
    assert evidence[evid]["simulation_runs"] == 0
    assert decisions[dec]["status"] == (
        "GENERAL_CANONICAL_DECISION_ANCESTRY_CARRIER_ADMITTED_IMPLEMENTATION_AUTHORIZED_NOT_E6_RESCUE"
    )
    assert dec in manifest["active_decision_ids"]
    proposals = {item["id"]: item for item in hypotheses_doc["mechanism_proposals"]}
    mech = proposals["MECH-SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER"]
    assert mech["status"] == "COMPONENT_SUPPORTED_DEFAULT_OFF_SHARED_RUNTIME"
    assert mech["mechanism_kind"] == "causal-provenance-carrier"
    assert mech["unexplained_observation_evidence_ids"]
    assert "Current E6 emission-learning path remains unchanged" in mech["note"]


def test_canonical_decision_causal_ancestry_carrier_implementation_is_supported_and_neutral() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    capabilities_doc = _json("state/capability_registry.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}
    capabilities = {item["id"]: item for item in capabilities_doc["capabilities"]}

    exp_id = "SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-IMPLEMENTATION"
    source = "docs/迭代/v0.300_canonical_decision_causal_ancestry_carrier实现.md"
    exp = experiments[exp_id]
    assert exp["source_doc"] == source
    assert exp["next_experiment_ids"] == ["SUBJECT-NN-DELAYED-EVIDENCE-CONSUMER-NECESSITY-REVIEW"]
    assert exp["evidence_class"] == "ENGINEERING_COMPONENT"
    assert exp["new_mechanism"] is True
    protocol = exp["protocol"]
    assert protocol["runtime_baseline_version"] == "0.261.0"
    assert protocol["engineering_version"] == "0.262.0"
    assert protocol["simulation_runs_authorized"] == 0
    assert protocol["scientific_panel_runs"] == 0
    assert protocol["shared_runtime_change"] is True
    assert protocol["default_off"] is True
    assert protocol["canonical_event_id_owner"] == "ActionIntentBatch.intent_id"
    assert protocol["existing_policy_commit_timing_preserved"] is True
    assert protocol["reuse_existing_policy_causal_ancestry"] is True
    assert protocol["controller_replacement_fail_closed"] is True
    assert protocol["reads_consequence"] is False
    assert protocol["writes_learned_delta"] is False
    assert protocol["changes_action_or_world"] is False
    assert protocol["current_e6_rescue_authorized"] is False
    assert protocol["focused_integration_passed"] == 42

    evid = "EVID-SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-IMPLEMENTATION"
    dec = "DEC-SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER-IMPLEMENTATION"
    cap = "CAP-SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER"
    proposals = {item["id"]: item for item in hypotheses_doc["mechanism_proposals"]}
    mech = proposals["MECH-SUBJECT-NN-CANONICAL-DECISION-CAUSAL-ANCESTRY-CARRIER"]
    if protocol["full_validation_status"] == "PENDING":
        assert exp["status"] == "IMPLEMENTATION_COMPLETE_DEFAULT_OFF_SHARED_RUNTIME_FULL_VALIDATION_PENDING"
        assert evidence[evid]["status"] == "IMPLEMENTATION_FOCUSED_SUPPORTED_FULL_VALIDATION_PENDING"
        assert decisions[dec]["status"] == "ENGINEERING_IMPLEMENTATION_COMPLETE_FULL_VALIDATION_PENDING_NOT_E6_RESCUE"
        assert capabilities[cap]["status"] == "IMPLEMENTATION_FOCUSED_SUPPORTED_FULL_VALIDATION_PENDING"
        assert mech["status"] == "IMPLEMENTATION_FOCUSED_SUPPORTED_FULL_VALIDATION_PENDING"
    else:
        assert protocol["full_validation_status"] == "COMPLETE_PASSED"
        assert exp["status"] == "IMPLEMENTATION_SUPPORTED_DEFAULT_OFF_SHARED_RUNTIME"
        assert evidence[evid]["status"] == "SUPPORTED_DEFAULT_OFF_FULL_VALIDATED"
        assert decisions[dec]["status"] == "ENGINEERING_IMPLEMENTATION_SUPPORTED_FULL_VALIDATED_NOT_E6_RESCUE"
        assert capabilities[cap]["status"] == "COMPONENT_SUPPORTED_DEFAULT_OFF_SHARED_RUNTIME"
        assert mech["status"] == "COMPONENT_SUPPORTED_DEFAULT_OFF_SHARED_RUNTIME"
        assert protocol["full_core_test_files"] == 277
        assert protocol["full_completed_batches"] == 60 == protocol["full_planned_batches"]
        assert len(protocol["full_source_tree_sha256"]) == 64
    assert dec in manifest["active_decision_ids"]
    assert "no delayed evidence consumer" in mech["note"].lower()


def test_delayed_evidence_consumer_necessity_review_keeps_new_consumer_unadmitted() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}
    proposals = {item["id"]: item for item in hypotheses_doc["mechanism_proposals"]}

    exp_id = "SUBJECT-NN-DELAYED-EVIDENCE-CONSUMER-NECESSITY-REVIEW"
    source = "docs/迭代/v0.301_delayed_evidence_consumer必要性source-first审查.md"
    exp = experiments[exp_id]
    assert exp["source_doc"] == source
    assert exp["next_experiment_ids"] == ["SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-REDESIGN-REVIEW"]
    assert exp["status"] == "COMPLETE_SOURCE_REVIEW_NO_NEW_CONSUMER_ADMISSION_CURRENT_MECHANISMS_ADEQUATE"
    assert exp["new_mechanism"] is False
    protocol = exp["protocol"]
    assert protocol["simulation_runs_authorized"] == 0
    assert protocol["shared_runtime_change"] is False
    assert protocol["carrier_component_supported"] is True
    assert protocol["current_e6_existing_mechanisms_adequate"] is True
    assert protocol["generic_consumer_independent_demand_established"] is False
    assert protocol["new_consumer_admission_authorized"] is False
    assert protocol["current_e6_rescue_authorized"] is False
    candidates = protocol["candidate_review"]
    assert candidates["C0_PROVENANCE_ONLY_EXISTING_FEEDBACK"] == "CURRENT_DECISION"
    assert candidates["C2_EVENT_ID_JOIN_GRAPH_MODULATION_EXISTING_WRITER"] == "HYPOTHESIS_ONLY_INDEPENDENT_DEMAND_REQUIRED"
    for key in (
        "C1_DIRECT_OBJECTIVE_DELTA_TIMES_ACTION_ANCESTRY",
        "C3_PROMOTE_PC0_DIRECT_SUPERVISION_TO_PRODUCTION",
        "C4_E6_SCORE_TO_CANONICAL_ACTION_CARRIER",
        "C5_OBSERVER_CAUSAL_TRUTH_SELECTOR",
    ):
        assert candidates[key].startswith("NOT_AUTHORIZED_")
    assert protocol["next_p0"] == "LEARNING_QUALIFICATION_SOURCE_FIRST_REDESIGN_REVIEW"

    evid = "EVID-SUBJECT-NN-DELAYED-EVIDENCE-CONSUMER-NECESSITY-REVIEW"
    dec = "DEC-SUBJECT-NN-DELAYED-EVIDENCE-CONSUMER-NECESSITY-REVIEW"
    assert evidence[evid]["status"] == "COMPLETE_SOURCE_REVIEW_NO_NEW_CONSUMER_ADMISSION"
    assert evidence[evid]["simulation_runs"] == 0
    assert decisions[dec]["status"] == "SOURCE_REVIEW_COMPLETE_EXISTING_MECHANISMS_ADEQUATE_CONSUMER_NOT_ADMITTED"
    assert dec in manifest["active_decision_ids"]

    future = proposals["MECH-SUBJECT-NN-EVENT-KEYED-DELAYED-ACTION-EVIDENCE-CONSUMER"]
    assert future["status"] == "HYPOTHESIS_ONLY"
    assert future["unexplained_observation_evidence_ids"] == []
    assert "Not established" in future["existing_mechanisms_inadequate_reason"]

    issue = next(
        item for item in hypotheses_doc["issues"]
        if item["issue_id"] == "ISSUE-SUBJECT-NN-E6-LEARNING-SUBSTRATE-IDENTIFIABILITY"
    )
    assert issue["status"] == (
        "ACTIVE_EXISTING_LEARNING_MEDIATION_ADEQUATE_NEW_DELAYED_CONSUMER_NOT_ADMITTED_"
        "LEARNING_REQUALIFICATION_REVIEW_REQUIRED"
    )
    by_hyp = {item["id"]: item for item in issue["competing_explanations"]}
    assert by_hyp["HYP-SUBNNE6LEARN-B-OWNER"]["status"] == (
        "CURRENT_E6_AND_MINIMUM_GENERAL_LEARNING_OWNER_ADEQUATE_NEW_DELAYED_CONSUMER_NOT_ADMITTED"
    )
    assert by_hyp["HYP-SUBNNE6LEARN-E-IDENTIFIABILITY"]["status"] == (
        "CURRENT_PANEL_IDENTIFIABLE_CARRIER_SUPPORTED_CONSUMER_DEMAND_UNESTABLISHED"
    )



def test_general_lifetime_learning_qualification_redesign_is_distinct_from_failed_e6_gate() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    exp_id = "SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-REDESIGN-REVIEW"
    source = "docs/迭代/v0.302_Learning资格source-first重设计审查.md"
    exp = experiments[exp_id]
    assert exp["source_doc"] == source
    assert manifest["active_experiment_id"] == experiments_doc["active_experiment_id"]
    assert exp["status"] == (
        "COMPLETE_SOURCE_REVIEW_DISTINCT_FRESH_GENERAL_LEARNING_QUALIFICATION_PREREGISTRATION_ALLOWED"
    )
    assert exp["new_mechanism"] is False
    protocol = exp["protocol"]
    assert protocol["simulation_runs_authorized"] == 0
    assert protocol["shared_runtime_change"] is False
    assert protocol["historical_e6_gate_status"] == "FAIL_L1_4_OF_16_BELOW_FROZEN_8_OF_16_UNCHANGED"
    assert protocol["new_estimand"] == "GENERAL_ORDINARY_LIFETIME_LEARNING_CAPABILITY"
    assert protocol["distinct_from_e6_channel_prevalence"] is True
    assert protocol["fresh_qualification_preregistration_allowed"] is True
    assert protocol["new_mechanism_authorized"] is False
    assert protocol["new_consumer_authorized"] is False
    pair = protocol["future_pair_contract"]
    assert "first intact write" in pair["Q2"]
    assert "prewrite divergence invalid" in pair["Q3"]
    assert "stable owner" in pair["Q4"]
    assert "same written stable owner" in pair["Q5"]
    assert pair["identified_label"] == "GENERAL_LIFETIME_LEARNING_IDENTIFIED"
    repeat = protocol["future_panel_repeatability"]
    assert repeat["rule"] == "PREDECLARED_DISJOINT_FRESH_COHORT_RECURRENCE"
    assert repeat["each_cohort_requires_evaluable_pair"] is True
    assert repeat["each_cohort_requires_identified_pair"] is True
    assert repeat["identified_over_evaluable_rate"] == "DESCRIPTIVE_ONLY"
    assert repeat["historical_rate_based_threshold_forbidden"] is True
    assert protocol["lineage_defaults"] == {
        "ticks_if_reused": 128,
        "thought_event_capacity_if_reused": 64,
        "thought_event_retention_if_reused": 48,
        "different_horizon_requires_independent_preexecution_rationale": True,
    }
    assert protocol["e6_lifecycle_required"] is False
    assert protocol["v0300_carrier_consumer_required"] is False
    assert protocol["pred_pc0_direct_supervision_required"] is False
    assert protocol["next_p0"] == "PREREGISTER_FRESH_GENERAL_LIFETIME_LEARNING_QUALIFICATION"

    evid = "EVID-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-REDESIGN-REVIEW"
    dec = "DEC-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-REDESIGN-REVIEW"
    assert evidence[evid]["status"] == (
        "COMPLETE_SOURCE_REVIEW_DISTINCT_FRESH_GENERAL_LEARNING_QUALIFICATION_ALLOWED"
    )
    assert evidence[evid]["simulation_runs"] == 0
    assert decisions[dec]["status"] == (
        "SOURCE_REVIEW_COMPLETE_DISTINCT_FRESH_GENERAL_LEARNING_PREREGISTRATION_AUTHORIZED"
    )
    assert dec in manifest["active_decision_ids"]

    old = experiments["SUBJECT-NN-E6-LEARNING-GATE-QUALIFICATION"]
    assert old["status"] == "QUALIFICATION_PANEL_EXECUTED_L1_NOT_MET_4_OF_16_CHANNEL_SUBSTANCE_OBSERVED"
    assert "4/16" in old["result_summary"]
    assert "threshold 8 not met" in old["result_summary"]

    issue = next(
        item for item in hypotheses_doc["issues"]
        if item["issue_id"] == "ISSUE-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION"
    )
    classes = {item["class"] for item in issue["competing_explanations"]}
    assert classes == set(CANONICAL_FAILURE_CLASSES)


def test_general_lifetime_learning_qualification_preregistration_remains_frozen_history() -> None:
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    exp_id = "SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION"
    target_path = "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/target.json"
    target_sha = "dd1299d3ddc3880b28d9bea0ae64603807431b736f36cbea7760644d766d5723"
    exp = experiments[exp_id]
    protocol = exp["protocol"]
    assert protocol["target_path"] == target_path
    assert protocol["target_identity"] == target_sha
    assert protocol["fresh_seeds"] == list(range(95601, 95617))
    assert protocol["cohorts"] == {
        "A": list(range(95601, 95609)),
        "B": list(range(95609, 95617)),
    }
    assert protocol["historical_e6_gate_status"] == "FAIL_L1_4_OF_16_BELOW_FROZEN_8_OF_16_UNCHANGED"
    assert protocol["panel_repeatability"]["historical_rate_threshold_applied"] is False
    execution = protocol["execution_contract"]
    assert execution["pair_process_isolation"] is True
    assert execution["max_workers_allowed"] == [0, 16]
    assert execution["worker_count_scientific_identity"] is False
    target = _json(target_path)
    assert target["canonical_sha256"] == target_sha
    assert target["panel"]["seeds"] == list(range(95601, 95617))

    prereg_evid = "EVID-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PREREGISTRATION"
    prereg_dec = "DEC-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PREREGISTRATION"
    assert evidence[prereg_evid]["status"] == "FROZEN_FRESH_TARGET_NO_EXECUTION"
    assert evidence[prereg_evid]["simulation_runs"] == 0
    assert decisions[prereg_dec]["status"] == "PREREGISTRATION_COMPLETE_FROZEN_FRESH_EXECUTION_SEPARATE_UNIT"


def test_general_lifetime_learning_qualification_result_remains_development_qualified_parent() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    capabilities_doc = _json("state/capability_registry.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}
    capabilities = {item["id"]: item for item in capabilities_doc["capabilities"]}

    exp_id = "SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION"
    source = "docs/迭代/v0.304_general_lifetime_Learning资格结果.md"
    exp = experiments[exp_id]
    assert exp["source_doc"] == source
    assert exp["next_experiment_ids"] == ["SUBJECT-NN-SELECTION-QUALIFICATION-SOURCE-FIRST-REVIEW"]
    assert exp["status"] == "COMPLETE_GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS"
    assert exp["evidence_class"] == "DEVELOPMENT_PROBE"
    assert exp["new_mechanism"] is False
    result = exp["protocol"]["execution_result"]
    assert result["requested_max_workers"] == 16
    assert result["resolved_max_workers"] == 16
    assert result["pair_process_isolation"] is True
    assert result["pair_count"] == 16
    assert result["arm_report_count"] == 32
    assert result["tick_record_count"] == 4096
    assert result["partial_pair_count"] == 0
    assert result["same_initial_graph_pair_count"] == 16
    assert result["invalid_pair_count"] == 0
    assert result["evaluable_pair_count"] == 14
    assert result["identified_pair_count"] == 5
    assert result["status_counts"] == {
        "GENERAL_LIFETIME_LEARNING_IDENTIFIED": 5,
        "NOT_IDENTIFIED_NO_SAME_OWNER_ACTION_MANIFESTATION": 7,
        "NOT_EVALUABLE_NO_WRITE_OPPORTUNITY": 2,
        "NOT_IDENTIFIED_FIRST_ACTION_DIVERGENCE_NOT_WRITTEN_OWNER": 2,
    }
    assert result["cohorts"] == {
        "A": {"evaluable_pair_count": 7, "identified_pair_count": 3, "recurrence_supported": True},
        "B": {"evaluable_pair_count": 7, "identified_pair_count": 2, "recurrence_supported": True},
    }
    assert result["repeatable_across_fresh_cohorts"] is True
    assert result["independent_raw_recompute_exact_core"] is True
    assert result["historical_rate_threshold_applied"] is False
    assert result["historical_e6_gate_status"] == "FAIL_L1_4_OF_16_BELOW_FROZEN_8_OF_16_UNCHANGED"
    assert result["panel_canonical_sha256"] == "a44c5b7a95d3298ef4746b8df2aec9907a04283e47b925d0187c213c933b0389"
    assert result["panel_file_sha256"] == "87fe142025d6f2edfbb6e744e7cbb61dcf16b35c8a6b2727f879209683995a57"
    assert exp["protocol"]["next_p0"] == "SELECTION_QUALIFICATION_SOURCE_FIRST_REVIEW"

    evid = "EVID-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PANEL"
    dec = "DEC-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PANEL"
    assert evidence[evid]["status"] == "GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS"
    assert evidence[evid]["simulation_runs"] == 32
    assert evidence[evid]["panel_canonical_sha256"] == result["panel_canonical_sha256"]
    assert evidence[evid]["panel_report_file_sha256"] == result["panel_file_sha256"]
    assert decisions[dec]["status"] == "GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_SELECTION_HOLD"
    assert dec in manifest["active_decision_ids"]

    cap = capabilities["CAP-SUBJECT-NN-GENERAL-ORDINARY-LIFETIME-LEARNING"]
    assert cap["status"] == "DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS"
    assert evid in cap["evidence_ids"]
    assert "v0.287 E6-specific gate qualification" in cap["does_not_support"]
    assert "Selection advantage" in cap["does_not_support"]

    issue = next(
        item for item in hypotheses_doc["issues"]
        if item["issue_id"] == "ISSUE-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION"
    )
    assert issue["status"] == "RESOLVED_GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_SELECTION_HOLD"
    classes = {item["class"] for item in issue["competing_explanations"]}
    assert classes == set(CANONICAL_FAILURE_CLASSES)
    by_id = {item["id"]: item for item in issue["competing_explanations"]}
    assert by_id["HYP-SUBNNGENLEARN-B-OWNER"]["status"] == "EXISTING_WRITER_READ_OWNER_CAUSAL_LEARNING_QUALIFIED_5_IDENTIFIED_ACROSS_COHORTS"
    assert by_id["HYP-SUBNNGENLEARN-D-SELECTION"]["status"] == "NOT_TESTED_SELECTION_REMAINS_HOLD_NEXT_SOURCE_REVIEW"
    assert by_id["HYP-SUBNNGENLEARN-E-IDENTIFIABILITY"]["status"] == "STRICT_Q1_Q5_IDENTIFIABILITY_QUALIFIED_0_INVALID_RAW_RECOMPUTE_MATCH"

def test_selection_qualification_source_review_remains_frozen_parent() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    exp_id = "SUBJECT-NN-SELECTION-QUALIFICATION-SOURCE-FIRST-REVIEW"
    source = "docs/迭代/v0.305_Selection资格source-first审查.md"
    exp = experiments[exp_id]
    assert exp["source_doc"] == source
    assert exp["next_experiment_ids"] == ["SUBJECT-NN-SHARED-WORLD-SELECTION-QUALIFICATION"]
    assert exp["status"] == "COMPLETE_SOURCE_REVIEW_EXISTING_SELECTION_OWNER_ADEQUATE_FRESH_SHARED_WORLD_PREREGISTRATION_ALLOWED"
    assert exp["evidence_class"] == "CONTRACT_REVIEW"
    assert exp["new_mechanism"] is False
    protocol = exp["protocol"]
    assert protocol["simulation_runs_authorized"] == 0
    assert protocol["shared_runtime_change"] is False
    assert protocol["general_lifetime_learning_status"] == "DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS"
    assert protocol["existing_selection_owner_adequate"] is True
    assert protocol["new_selection_owner_authorized"] is False
    assert protocol["acquired_learned_state_heredity_required"] is False
    assert protocol["newborn_learned_state_reset_required"] is True
    history = protocol["historical_evidence_boundary"]
    assert history["v0270_v0274"] == "ORDINARY_PLASTICITY_TO_CROSS_GENERATION_OUTCOME_DEVELOPMENT_CAUSAL_EVIDENCE_ONLY"
    assert history["v0273_v0276"] == "HERITABLE_SUBJECTVM_STRUCTURE_TO_CROSS_GENERATION_OUTCOME_DEVELOPMENT_CAUSAL_EVIDENCE_ONLY"
    assert history["logical_addition_to_selection_forbidden"] is True
    assert protocol["admitted_future_estimand"] == "SHARED_WORLD_HERITABLE_LEARNING_STRUCTURE_RELATIVE_FITNESS"
    assert protocol["future_preregistration_allowed"] is True
    ident = protocol["future_identifiability_contract"]
    assert ident["shared_world_relative_lineage_contribution_required"] is True
    assert ident["observer_lineage_labels_feed_back"] is False
    assert ident["ordinary_reproduction_death_owner_unchanged"] is True
    assert ident["role_neutral_natural_founder_structures"] is True
    assert ident["feedback_plasticity_write_cut_required"] is True
    assert ident["structural_inheritance_cut_required"] is True
    assert ident["founder_structure_bijection_recoding_required"] is True
    assert ident["recoding_surface"] == "SubjectVMStorage.structural_array_names only"
    assert ident["owner_world_genotype_dynamic_state_recoding_forbidden"] is True
    assert ident["global_population_total_difference_alone_insufficient"] is True
    rejected = protocol["rejected_candidates"]
    assert rejected["C3_FIXED_PROPORTION_SURVIVOR_PARENT_SELECTOR"].startswith("REJECTED_")
    assert rejected["C4_DESIGNER_FITNESS_OR_LINEAGE_RESOURCE_TUNING"].startswith("REJECTED_")
    assert rejected["C5_CONTROLLED_AB_NEURAL_FIXTURE_AS_FINAL_QUALIFICATION"].startswith("REJECTED_")
    assert rejected["C6_ACQUIRED_LEARNED_DELTA_HEREDITY"].startswith("REJECTED_")
    assert protocol["future_numeric_gate_status"] == "UNFROZEN_SOURCE_REVIEW_MUST_NOT_FIT_HISTORICAL_OUTCOMES"
    assert protocol["selection_gate_status"] == "HOLD_FRESH_QUALIFICATION_NOT_YET_PREREGISTERED_OR_RUN"
    assert protocol["catalytic_screening_status"] == "HOLD_SELECTION_GATE_OPEN"
    assert protocol["next_p0"] == "PREREGISTER_FRESH_SHARED_WORLD_SELECTION_QUALIFICATION"

    evid = "EVID-SUBJECT-NN-SELECTION-QUALIFICATION-SOURCE-FIRST-REVIEW"
    dec = "DEC-SUBJECT-NN-SELECTION-QUALIFICATION-SOURCE-FIRST-REVIEW"
    assert evidence[evid]["status"] == "COMPLETE_SOURCE_REVIEW_EXISTING_SELECTION_OWNER_ADEQUATE_FRESH_SHARED_WORLD_PREREGISTRATION_ALLOWED"
    assert evidence[evid]["simulation_runs"] == 0
    assert decisions[dec]["status"] == "SOURCE_REVIEW_COMPLETE_EXISTING_SELECTION_OWNER_ADEQUATE_FRESH_PREREGISTRATION_AUTHORIZED"
    assert dec in manifest["active_decision_ids"]



def test_shared_world_selection_result_remains_frozen_parent() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    exp_id = "SUBJECT-NN-SHARED-WORLD-SELECTION-QUALIFICATION"
    source = "docs/迭代/v0.307_shared_world_Selection资格结果.md"
    target_path = "studies/d1z_subject_vm_shared_world_selection_qualification_v1/target.json"
    target_sha = "73325a4dce862e07f0aceb153d23efd5e807628511c51d2d0cf0175f23d87441"
    exp = experiments[exp_id]
    assert manifest["active_experiment_id"] == experiments_doc["active_experiment_id"]
    assert exp["source_doc"] == source
    assert exp["status"] == "COMPLETE_NOT_QUALIFIED_S4_STRUCTURE_RECODING_FAILURE_SOURCE_REVIEW_REQUIRED"
    assert exp["evidence_class"] == "DEVELOPMENT_PROBE"
    assert exp["new_mechanism"] is False
    assert exp["fresh_seeds"] == list(range(97001,97009))
    assert exp["next_experiment_ids"] == ["SUBJECT-NN-SELECTION-ESTIMAND-IDENTIFIABILITY-REVIEW"]
    protocol = exp["protocol"]
    assert protocol["target_path"] == target_path
    assert protocol["target_identity"] == target_sha
    assert protocol["selection_gate_status"] == "HOLD_NOT_QUALIFIED_S4_STRUCTURE_RECODING_FAILURE"
    assert protocol["catalytic_screening_status"] == "HOLD_SELECTION_GATE_OPEN"
    assert protocol["next_p0"] == "SELECTION_ESTIMAND_IDENTIFIABILITY_SOURCE_FIRST_REVIEW"

    result = protocol["execution_result"]
    assert result["status"] == "NOT_QUALIFIED_OR_INCONCLUSIVE"
    assert result["requested_max_workers"] == result["resolved_max_workers"] == 16
    assert result["completed_arm_count"] == result["arm_report_count"] == 48
    assert result["partial_arm_count"] == result["child_error_count"] == 0
    assert result["mechanical_integrity_valid_seed_count"] == 8
    assert result["evaluable_seed_count"] == 6
    assert result["identified_seed_count"] == 0
    assert result["evaluable_pair_count"] == 9
    assert result["identified_pair_count"] == 0
    assert result["total_founder_pair_count"] == 96
    assert result["pair_status_counts"] == {
        "NOT_EVALUABLE_LEARNING_OR_DESCENDANT_OPPORTUNITY":87,
        "NOT_IDENTIFIED_FITNESS_DOES_NOT_FOLLOW_STRUCTURE_RECODING":9,
    }
    assert result["s4_evaluable_pair_count"] == 9
    assert result["s4_structure_following_pair_count"] == 0
    assert result["repeatable_across_fresh_cohorts"] is False
    assert result["historical_rate_threshold_applied"] is False
    assert result["observer_feedback_to_subject"] is False
    assert result["designer_fitness_or_reward"] is False
    assert result["artifact_manifest_canonical_sha256"] == "1e5a5d1c07f8ec205910ce6e8940db69c741909949fea0d38a26de9d19c96c70"
    assert result["panel_canonical_sha256"] == "c74e9c50ab56a7bbfe27693f97f9ba1447b1005f8775b9a743fdfa2195bdd2cf"

    target = _json(target_path)
    assert target["canonical_sha256"] == target_sha
    assert target["panel"]["arm_count"] == 48
    assert target["panel"]["seeds"] == list(range(97001,97009))
    assert target["fitness_contract"]["primary_endpoint"] == "descendant_parent_births"
    assert target["fitness_contract"]["observer_fields_feed_back"] is False
    assert target["factorial_contract"]["structure_mapping"]["owner_world_genotype_dynamic_or_acquired_state_swapped"] is False
    assert target["execution_contract"]["max_workers_allowed"] == [0,16]

    panel_evid="EVID-SUBJECT-NN-SHARED-WORLD-SELECTION-QUALIFICATION-PANEL"
    panel_dec="DEC-SUBJECT-NN-SHARED-WORLD-SELECTION-QUALIFICATION-PANEL"
    assert evidence[panel_evid]["status"] == "COMPLETE_NOT_QUALIFIED_S4_STRUCTURE_RECODING_FAILURE"
    assert evidence[panel_evid]["simulation_runs"] == 48
    assert evidence[panel_evid]["target_identity"] == target_sha
    assert decisions[panel_dec]["status"] == "SELECTION_HOLD_S4_STRUCTURE_RECODING_FAILURE_SOURCE_REVIEW_REQUIRED"
    assert panel_dec in manifest["active_decision_ids"]


def test_selection_estimand_identifiability_review_remains_frozen_parent() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    hypotheses_doc = _json("state/hypothesis_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    exp_id="SUBJECT-NN-SELECTION-ESTIMAND-IDENTIFIABILITY-REVIEW"
    source="docs/迭代/v0.308_Selection_estimand随机化context可识别性source-first审查.md"
    exp=experiments[exp_id]
    assert exp["status"] == "COMPLETE_SOURCE_REVIEW_RANDOMIZED_REPLICATED_STRUCTURE_ACF_ESTIMAND_ADMITTED_FRESH_PREREGISTRATION_REQUIRED"
    assert exp["evidence_class"] == "CONTRACT_REVIEW"
    assert exp["new_mechanism"] is False
    assert exp["fresh_seeds"] == []
    protocol=exp["protocol"]
    assert protocol["simulation_runs_authorized"] == 0
    assert protocol["historical_raw_reassessment_authorized"] is False
    assert protocol["shared_runtime_change"] is False
    assert protocol["v0307_frozen_boundary"] == {
        "target_identity":"73325a4dce862e07f0aceb153d23efd5e807628511c51d2d0cf0175f23d87441",
        "s3_evaluable_pair_count":9,
        "s4_structure_following_pair_count":0,
        "interpretation":"PLACEMENT_INVARIANT_PAIRWISE_DIRECTION_NOT_IDENTIFIED_ONLY",
        "raw_reuse_for_new_estimand_forbidden":True,
    }
    findings=protocol["source_findings"]
    assert findings["structure_seed_world_seed_decouplable_study_local"] is True
    assert findings["structure_replay_surface"] == "SubjectVMStorage.structural_array_names only"
    assert findings["new_runtime_owner_required"] is False
    assert findings["world_context_block_is_independent_unit"] is True
    assert findings["within_world_founder_pairs_are_clustered_repeated_outcomes"] is True
    candidates=protocol["candidate_estimands"]
    assert candidates["C1_PLACEMENT_INVARIANT_PAIRWISE_SAME_SIGN"] == "OPTIONAL_STRONG_SUBCLAIM_NOT_GENERAL_GATE"
    assert candidates["C2_REALIZED_CONTEXT_STRATIFICATION"] == "NOT_ADMITTED_POST_TREATMENT_SELECTION"
    assert candidates["C3_UNDIRECTED_STRUCTURE_FITNESS_COVARIANCE_VARIANCE"] == "DESCRIPTIVE_ONLY_NO_GENERIC_CAUSAL_DIRECTION"
    assert candidates["C4_RANDOMIZED_REPLICATED_RECIPROCAL_ASSIGNMENT_AVERAGE_CAUSAL_FITNESS"] == "ADMITTED_NEXT_DESIGN_FAMILY"
    assert candidates["C5_PREDECLARED_STRUCTURAL_TRAIT_COVARIANCE"] == "HOLD_REQUIRES_INDEPENDENT_TRAIT_OWNER"
    assert candidates["C6_RARE_INVASION_CLONED_NATURAL_STRUCTURE"] == "HOLD_CONTROLLED_DIAGNOSTIC_ONLY"
    assert candidates["C7_DE_NOVO_MUTATION_ENRICHMENT"] == "NOT_ADMITTED_CURRENT_LEVEL_SKIP"
    assert protocol["admitted_estimand"] == "RANDOMIZED_REPLICATED_STRUCTURE_AVERAGE_CAUSAL_FITNESS_EFFECT"
    ec=protocol["estimand_contract"]
    assert ec["structure_seed_independent_from_world_seed"] is True
    assert ec["same_exact_structure_pair_replayed_across_independent_world_context_blocks"] is True
    assert ec["reciprocal_assignments_per_block"] is True
    assert ec["primary_endpoint"] == "generation>=1 descendant-parent accepted reproduction by stable founder lineage"
    assert ec["arm_contrast"] == "D=(W(S1)-W(S2))/(W(S1)+W(S2)); D=0 when denominator=0"
    assert ec["block_average_causal_contrast"] == "C=(D_assignment_A+D_assignment_B)/2"
    assert ec["placement_interaction_sidecar"] == "I=(D_assignment_A-D_assignment_B)/2"
    assert ec["individual_reciprocal_same_sign_required"] is False
    assert ec["all_predeclared_world_blocks_enter_primary_estimand"] is True
    assert ec["realized_s3_learning_opportunity_primary_sample_censor"] is False
    rep=protocol["future_replication_contract"]
    assert rep["multiple_independent_structure_seed_panels_required"] is True
    assert rep["multiple_independent_world_seed_blocks_per_exact_structure_panel_required"] is True
    assert rep["disjoint_world_context_replication_cohorts_required"] is True
    assert rep["within_world_pair_pseudoreplication_forbidden"] is True
    assert rep["exact_numeric_budget_and_gate_deferred_to_fresh_preregistration"] is True
    assert rep["v0307_rate_or_effect_fitting_forbidden"] is True
    controls=protocol["causal_controls"]
    assert controls["feedback_plasticity_write_cut_required"] is True
    assert controls["structural_inheritance_cut_required"] is True
    assert controls["same_full_world_block_list_for_intact_and_cuts"] is True
    assert controls["stable_parentage_required"] is True
    assert controls["newborn_acquired_learned_delta_reset_required"] is True
    assert controls["acquired_learned_state_heredity_forbidden"] is True
    assert controls["learning_temporal_support_is_not_primary_sample_censor"] is True
    execution=protocol["execution_boundary"]
    assert execution["process_isolation_required"] is True
    assert execution["max_workers_allowed"] == [0,16]
    assert execution["worker_count_scientific_identity"] is False
    assert protocol["selection_gate_status"] == "HOLD_NEW_ESTIMAND_PREREGISTRATION_NOT_YET_FROZEN_OR_RUN"
    assert protocol["catalytic_screening_status"] == "HOLD_SELECTION_GATE_OPEN"
    assert protocol["next_p0"] == "PREREGISTER_FRESH_RANDOMIZED_REPLICATED_STRUCTURE_AVERAGE_CAUSAL_FITNESS_QUALIFICATION"

    evid="EVID-SUBJECT-NN-SELECTION-ESTIMAND-IDENTIFIABILITY-REVIEW"
    dec="DEC-SUBJECT-NN-SELECTION-ESTIMAND-IDENTIFIABILITY-REVIEW"
    assert evidence[evid]["status"] == "COMPLETE_SOURCE_REVIEW_RANDOMIZED_REPLICATED_STRUCTURE_ACF_ESTIMAND_ADMITTED"
    assert evidence[evid]["simulation_runs"] == 0
    assert decisions[dec]["status"] == "SOURCE_REVIEW_COMPLETE_RANDOMIZED_REPLICATED_STRUCTURE_ACF_PREREGISTRATION_AUTHORIZED"
    assert dec in manifest["active_decision_ids"]

    assert exp["source_doc"] == source

def test_randomized_replicated_selection_acf_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    exp_id="SUBJECT-NN-RANDOMIZED-REPLICATED-SELECTION-ACF-QUALIFICATION"
    source="docs/迭代/v0.309_randomized_replicated_Selection_ACF资格预注册.md"
    target_path="studies/d1z_subject_vm_randomized_replicated_selection_acf_v1/target.json"
    target_sha="3501eb8d1c596fd1ed9dd7b84e61ae207b8d9233286cb27a1e37fd6848b92afc"
    exp=experiments[exp_id]
    assert exp["new_mechanism"] is False
    protocol=exp["protocol"]
    assert protocol["target_path"]==target_path and protocol["target_identity"]==target_sha
    assert protocol["structure_panels"]=={"P1":97101,"P2":97102}
    assert [b["world_seed"] for b in protocol["blocks"]]==list(range(97201,97209))
    assert [b["assignment_seed"] for b in protocol["blocks"]]==list(range(97301,97309))
    assert protocol["planned_arm_runs"]==48 and protocol["preregistration_simulation_runs"]==0
    assert protocol["ticks_per_arm"]==256
    assert protocol["assignments"]==["A","B"]
    assert protocol["mechanisms"]==["intact","feedback_plasticity_write_cut","structural_inheritance_cut"]
    primary=protocol["primary_estimand"]
    assert primary["D"].endswith("zero denominator -> 0")
    assert primary["C"]=="(D_A+D_B)/2" and primary["I"]=="(D_A-D_B)/2"
    assert primary["all_predeclared_blocks_included"] is True
    assert primary["realized_opportunity_primary_censor"] is False
    assert primary["world_block_independent_unit"] is True and primary["within_world_pairs_clustered"] is True
    q=protocol["qualification"]
    assert q["historical_magnitude_floor"] is None
    assert q["panel_support"]=="at least one identified pair per structure panel"
    assert q["overall"]=="both P1 and P2 supported"
    ex=protocol["execution_contract"]
    assert ex["arm_process_isolation"] is True and ex["max_workers_allowed"]==[0,16]
    assert ex["worker_count_scientific_identity"] is False and ex["runner_assesses_science"] is False
    assert ex["partial_resume_or_rerun"] is False
    assert protocol["observer_feedback_to_subject"] is False
    assert protocol["designer_fitness_or_reward"] is False
    assert protocol["acquired_learned_state_heredity"] is False
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha
    assert target["panel"]["arm_count"]==48 and len(target["blocks"])==8
    assert target["fitness_contract"]["all_predeclared_blocks_in_primary_estimand"] is True
    assert target["fitness_contract"]["realized_learning_or_reproduction_opportunity_is_primary_censor"] is False
    assert target["fitness_contract"]["within_world_pairs_clustered"] is True
    assert target["execution_contract"]["max_workers_allowed"]==[0,16]
    evid="EVID-SUBJECT-NN-RANDOMIZED-REPLICATED-SELECTION-ACF-QUALIFICATION-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-RANDOMIZED-REPLICATED-SELECTION-ACF-QUALIFICATION-PREREGISTRATION"
    assert evidence[evid]["status"]=="FROZEN_FRESH_RANDOMIZED_REPLICATED_SELECTION_ACF_TARGET_NO_EXECUTION"
    assert evidence[evid]["simulation_runs"]==0 and evidence[evid]["target_identity"]==target_sha
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_RANDOMIZED_REPLICATED_SELECTION_ACF_EXECUTION_SEPARATE_UNIT"
    assert dec in manifest["active_decision_ids"]
    assert exp["protocol"]["target_identity"]==target_sha

def test_randomized_replicated_selection_acf_result_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-RANDOMIZED-REPLICATED-SELECTION-ACF-QUALIFICATION"
    source="docs/迭代/v0.310_randomized_replicated_Selection_ACF资格结果.md"
    exp=experiments[exp_id]
    assert manifest["active_experiment_id"]==experiments_doc["active_experiment_id"]
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_NOT_QUALIFIED_JOINT_LEARNING_HEREDITY_MEDIATION_NOT_COLOCALIZED_SOURCE_REVIEW_REQUIRED"
    protocol=exp["protocol"];result=protocol["execution_result"]
    assert result["status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE"
    assert result["source_commit"]=="3f89c418d48e"
    assert result["requested_max_workers"]==result["resolved_max_workers"]==16
    assert result["completed_arm_count"]==result["arm_report_count"]==48
    assert result["partial_arm_count"]==result["child_error_count"]==0
    assert result["mechanical_integrity_valid_block_count"]==8 and result["invalid_block_count"]==0
    assert result["primary_acf_recurrent_pair_count"]==4
    assert result["identified_pair_count"]==0
    assert result["repeatable_across_fresh_structure_panels"] is False
    assert result["primary_recurrent_pairs"]=={"P1":[[0,1],[8,9]],"P2":[[2,3],[18,19]]}
    assert result["joint_causal_boundary"]["P2_2_3"].endswith("NO_LEARNING_DEPENDENCE")
    assert result["joint_causal_boundary"]["P2_18_19"].endswith("NO_HEREDITY_DEPENDENCE")
    assert result["panel_canonical_sha256"]=="0e8982375c2d4d18b47a752fd4dc855332ba8745f96d9838e5f17c536870ad56"
    assert result["panel_file_sha256"]=="747d812c46bce4cfec1ed6ca1931eae05e5a5add8c32157341383953c76543bb"
    assert result["artifact_manifest_canonical_sha256"]=="67f5d9ce9918307cb36cf0cf93836be67bae855d1957f27ce38835944ae011f8"
    assert result["artifact_manifest_file_sha256"]=="e7d9e0971e7c37e8052bce887571236a736c0bd5e4c7899a87e9aeab7523247e"
    assert result["artifact_count"]==48
    assert result["historical_effect_threshold_applied"] is False
    assert result["observer_feedback_to_subject"] is False and result["designer_fitness_or_reward"] is False
    assert protocol["selection_gate_status"]=="HOLD_NOT_QUALIFIED_JOINT_MEDIATION_COLOCALIZATION_FAILURE"
    assert protocol["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN"
    assert protocol["next_p0"]=="SELECTION_JOINT_MEDIATION_OWNER_SOURCE_FIRST_REVIEW"
    evid="EVID-SUBJECT-NN-RANDOMIZED-REPLICATED-SELECTION-ACF-QUALIFICATION-PANEL"
    dec="DEC-SUBJECT-NN-RANDOMIZED-REPLICATED-SELECTION-ACF-QUALIFICATION-PANEL"
    assert evidence[evid]["status"]=="COMPLETE_NOT_QUALIFIED_JOINT_LEARNING_HEREDITY_MEDIATION_NOT_COLOCALIZED"
    assert evidence[evid]["simulation_runs"]==48
    assert evidence[evid]["panel_canonical_sha256"]==result["panel_canonical_sha256"]
    assert decisions[dec]["status"]=="SELECTION_HOLD_RANDOMIZED_ACF_COMPONENT_PRESENT_JOINT_MEDIATION_REVIEW_REQUIRED"
    assert dec in manifest["active_decision_ids"]
def test_selection_joint_mediation_owner_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-JOINT-MEDIATION-OWNER-REVIEW"
    source="docs/迭代/v0.311_Selection_joint_mediation_owner_source-first审查.md"
    exp=experiments[exp_id]
    assert manifest["active_experiment_id"]==experiments_doc["active_experiment_id"]
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_EXISTING_OWNERS_ADEQUATE_2X2_JOINT_MEDIATION_PREREGISTRATION_ALLOWED"
    assert exp["evidence_class"]=="CONTRACT_REVIEW" and exp["new_mechanism"] is False
    protocol=exp["protocol"]
    assert protocol["simulation_runs_authorized"]==0
    assert protocol["shared_runtime_change"] is False
    assert protocol["existing_learning_owner_adequate"] is True
    assert protocol["existing_exact_structure_heredity_owner_adequate"] is True
    assert protocol["existing_reproduction_selection_owner_adequate"] is True
    assert protocol["new_runtime_mechanism_authorized"] is False
    assert protocol["v0309_three_cell_joint_interaction_identifiable"] is False
    assert protocol["missing_cell"]=="LEARNING_OFF_X_PARENT_STRUCTURE_IDENTITY_HEREDITY_OFF"
    assert protocol["current_H_cut_final_qualification_status"]=="DIAGNOSTIC_ONLY_BROAD_DESCENDANT_NEURAL_FUNCTION_ABLATION"
    assert protocol["admitted_future_design"]=="2X2_LEARNING_WRITES_X_PARENT_STRUCTURE_IDENTITY_HEREDITY_WITH_FUNCTIONAL_NEUTRAL_REPLACEMENT"
    hoff=protocol["future_H_off_contract"]
    assert hoff["surface"]=="SubjectVMStorage.structural_array_names only"
    assert hoff["general_natural_neural_function_preserved"] is True
    assert hoff["outcome_or_fitness_read"] is False
    assert protocol["future_interaction_estimand"]["J"]=="(C11-C01)-(C10-C00)"
    assert protocol["candidate_verdicts"]["C3_2X2_WITH_FUNCTIONAL_NEUTRAL_REPLACEMENT"]=="ADMITTED_NEXT_DESIGN_FAMILY"
    assert protocol["future_numeric_contract_status"]=="UNFROZEN_PREREGISTRATION_MUST_NOT_USE_V0310_EFFECT_RATES"
    evid="EVID-SUBJECT-NN-SELECTION-JOINT-MEDIATION-OWNER-REVIEW"
    dec="DEC-SUBJECT-NN-SELECTION-JOINT-MEDIATION-OWNER-REVIEW"
    assert evidence[evid]["status"]=="COMPLETE_SOURCE_REVIEW_EXISTING_OWNERS_ADEQUATE_2X2_JOINT_MEDIATION_PREREGISTRATION_ALLOWED"
    assert evidence[evid]["simulation_runs"]==0
    assert decisions[dec]["status"]=="SOURCE_REVIEW_COMPLETE_2X2_JOINT_MEDIATION_PREREGISTRATION_AUTHORIZED"
    assert dec in manifest["active_decision_ids"]


def test_selection_joint_mediation_2x2_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-JOINT-MEDIATION-2X2-QUALIFICATION"
    target_path="studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/target.json"
    target_sha="b136f08303ac5e1635c1fe38fda93838c30b5296001a403dc36562e0bc9869c7"
    exp=experiments[exp_id]
    assert manifest["active_experiment_id"]==experiments_doc["active_experiment_id"]
    protocol=exp["protocol"]
    assert protocol["target_path"]==target_path and protocol["target_identity"]==target_sha
    assert protocol["structure_panels"]=={"P1":97401,"P2":97402}
    assert [b["world_seed"] for b in protocol["blocks"]]==list(range(97501,97509))
    assert [b["assignment_seed"] for b in protocol["blocks"]]==list(range(97601,97609))
    assert [b["replacement_seed"] for b in protocol["blocks"]]==list(range(97701,97709))
    assert len(protocol["fresh_seeds"])==26 and len(set(protocol["fresh_seeds"]))==26
    assert protocol["planned_arm_runs"]==64 and protocol["preregistration_simulation_runs"]==0
    assert protocol["ticks_per_arm"]==256
    assert protocol["assignments"]==["A","B"]
    assert protocol["cells"]==["L1H1","L0H1","L1H0","L0H0"]
    hoff=protocol["heredity_off_contract"]
    assert hoff["runtime_inherit_structure_on_birth"] is True
    assert hoff["when"]=="after birth commit and before newborn next SubjectVM activation"
    assert hoff["surface"]=="SubjectVMStorage.structural_array_names only"
    assert hoff["donor_family"]=="same frozen natural structure panel"
    assert "stable child entity ID" in hoff["assignment_owner"] and "exclude parent current structure index" in hoff["assignment_owner"]
    assert hoff["parent_exact_structure_identity_preserved"] is False
    assert hoff["general_natural_neural_function_preserved"] is True
    assert hoff["owner_genotype_resource_position_dynamic_eligibility_acquired_state_changed"] is False
    assert hoff["outcome_or_fitness_read"] is False
    primary=protocol["primary_estimand"]
    assert primary["D"].endswith("zero denominator -> 0")
    assert primary["C"]=="(D_A+D_B)/2" and primary["I"]=="(D_A-D_B)/2"
    assert primary["C11"]=="L1H1" and primary["C01"]=="L0H1" and primary["C10"]=="L1H0" and primary["C00"]=="L0H0"
    assert primary["DeltaL_H"]=="C11-C01" and primary["DeltaL_noH"]=="C10-C00" and primary["DeltaH_L"]=="C11-C10"
    assert primary["J"]=="(C11-C01)-(C10-C00)"
    assert primary["all_predeclared_blocks_included"] is True and primary["realized_opportunity_primary_censor"] is False
    assert primary["world_block_independent_unit"] is True and primary["within_world_pairs_clustered"] is True
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and target["panel"]["arm_count"]==64 and len(target["blocks"])==8
    assert target["heredity_off_contract"]["general_natural_neural_function_preserved"] is True
    assert target["fitness_contract"]["J"]=="(C11-C01)-(C10-C00)"
    assert target["execution_contract"]["max_workers_allowed"]==[0,16]
    evid="EVID-SUBJECT-NN-SELECTION-JOINT-MEDIATION-2X2-QUALIFICATION-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-SELECTION-JOINT-MEDIATION-2X2-QUALIFICATION-PREREGISTRATION"
    assert evidence[evid]["status"]=="FROZEN_FRESH_2X2_SELECTION_JOINT_MEDIATION_TARGET_NO_EXECUTION"
    assert evidence[evid]["simulation_runs"]==0 and evidence[evid]["target_identity"]==target_sha
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_2X2_SELECTION_JOINT_MEDIATION_EXECUTION_SEPARATE_UNIT"
    assert dec in manifest["active_decision_ids"]


def test_selection_joint_mediation_2x2_result_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-JOINT-MEDIATION-2X2-QUALIFICATION"
    source="docs/迭代/v0.313_Selection_joint_mediation_2x2资格结果.md"
    exp=experiments[exp_id]
    assert manifest["active_experiment_id"]==experiments_doc["active_experiment_id"]
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_NOT_QUALIFIED_LEARNING_TO_FITNESS_CONTRIBUTION_NOT_RECURRENT_SOURCE_REVIEW_REQUIRED"
    protocol=exp["protocol"];result=protocol["execution_result"]
    assert result["status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE"
    assert result["source_commit"]=="5ae8c9c01678"
    assert result["requested_max_workers"]==result["resolved_max_workers"]==16
    assert result["completed_arm_count"]==result["arm_report_count"]==64
    assert result["partial_arm_count"]==result["child_error_count"]==0
    assert result["mechanical_integrity_valid_block_count"]==8 and result["invalid_block_count"]==0
    assert result["primary_C11_recurrent_pair_count"]==6
    assert result["learning_contribution_DeltaL_H_pair_count"]==0
    assert result["identity_heredity_contribution_DeltaH_L_pair_count"]==4
    assert result["joint_interaction_J_pair_count"]==1
    assert result["temporal_mediation_pair_count"]==2
    assert result["identified_pair_count"]==0
    assert result["repeatable_across_fresh_structure_panels"] is False
    assert result["panel_canonical_sha256"]=="909d3b51dfd8b790af7b1d785deedeba7fa08253f1b9aa37ff73ca975d1b05c4"
    assert result["artifact_manifest_canonical_sha256"]=="7b4361c185194e7c50605c5793525974cb09f1df187d0ec48b087fc601360d28"
    assert result["artifact_count"]==64 and result["historical_effect_threshold_applied"] is False
    assert protocol["selection_gate_status"]=="HOLD_NOT_QUALIFIED_LEARNING_TO_FITNESS_CONTRIBUTION_NOT_RECURRENT"
    assert protocol["next_p0"]=="SELECTION_LEARNING_TO_FITNESS_MEDIATION_SOURCE_FIRST_REVIEW"
    evid="EVID-SUBJECT-NN-SELECTION-JOINT-MEDIATION-2X2-QUALIFICATION-PANEL"
    dec="DEC-SUBJECT-NN-SELECTION-JOINT-MEDIATION-2X2-QUALIFICATION-PANEL"
    assert evidence[evid]["status"]=="COMPLETE_NOT_QUALIFIED_LEARNING_TO_FITNESS_CONTRIBUTION_NOT_RECURRENT"
    assert evidence[evid]["simulation_runs"]==64
    assert decisions[dec]["status"]=="SELECTION_HOLD_LEARNING_TO_FITNESS_CONTRIBUTION_NOT_RECURRENT_SOURCE_REVIEW_REQUIRED"
    assert dec in manifest["active_decision_ids"]


def test_learning_to_fitness_mediation_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-LEARNING-FITNESS-MEDIATION-REVIEW"
    source="docs/迭代/v0.314_Learning_to_fitness_owner_mediation_source-first审查.md"
    exp=experiments[exp_id]
    assert manifest["active_experiment_id"]==experiments_doc["active_experiment_id"]
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_EXISTING_CHAIN_ADEQUATE_OWNER_COLOCALIZED_MEDIATION_PREREGISTRATION_ALLOWED"
    p=exp["protocol"]
    assert p["simulation_runs_authorized"]==0 and p["shared_runtime_change"] is False
    assert p["existing_learning_writer_read_owner_adequate"] is True
    assert p["existing_policy_world_owner_adequate"] is True
    assert p["existing_resource_fertility_reproduction_owner_adequate"] is True
    assert p["v0312_structure_index_temporal_owner_colocalized"] is False
    assert p["admitted_future_design"]=="STABLE_OWNER_PREFIX_CAUSAL_LEARNING_TO_FITNESS_MEDIATION"
    assert set(p["future_mediation_stages"])=={"M0","M1","M2","M3","M4"}
    assert p["candidate_verdicts"]["C3_DIRECT_REPRODUCE_LOGIT_ONLY"]=="NOT_ADMITTED_TOO_NARROW_EXCLUDES_ORDINARY_MULTISTEP_PATHS"
    evid="EVID-SUBJECT-NN-SELECTION-LEARNING-FITNESS-MEDIATION-REVIEW"
    dec="DEC-SUBJECT-NN-SELECTION-LEARNING-FITNESS-MEDIATION-REVIEW"
    assert evidence[evid]["simulation_runs"]==0
    assert decisions[dec]["status"]=="SOURCE_REVIEW_COMPLETE_OWNER_COLOCALIZED_MEDIATION_PREREGISTRATION_AUTHORIZED"
    assert dec in manifest["active_decision_ids"]


def test_stable_owner_learning_fitness_mediation_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-LEARNING-TO-FITNESS-OWNER-MEDIATION-QUALIFICATION"
    target_path="studies/d1z_subject_vm_learning_fitness_owner_mediation_v1/target.json"
    target_sha="8863209ded043d10bddce1e9669931bb6902123957d810367e6f499bfbd1be83"
    exp=experiments[exp_id]
    p=exp["protocol"]
    assert p["target_path"]==target_path and p["target_identity"]==target_sha
    assert p["fresh_seeds"]==list(range(97801,97817))
    assert p["cohorts"]=={"A":list(range(97801,97809)),"B":list(range(97809,97817))}
    assert p["conditions"]==["intact","feedback_plasticity_write_cut"]
    assert p["ticks_per_arm"]==256 and p["planned_arm_runs"]==32 and p["preregistration_simulation_runs"]==0
    assert p["owner_key"]=="stable entity_id + subject_id"
    m=p["mediation_contract"]
    assert set(m)=={"M0","M1","M2","M3","M4"}
    assert "any ordinary Action allowed" in m["M2"]
    assert p["panel_contract"]["invalid_first_divergence_owner_mismatch"]=="FAIL_CLOSED"
    ex=p["execution_contract"]
    assert ex["pair_process_isolation"] is True and ex["max_workers_allowed"]==[0,16]
    assert ex["worker_count_scientific_identity"] is False and ex["partial_resume_or_rerun"] is False
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha
    assert target["panel"]["seeds"]==list(range(97801,97817)) and target["panel"]["planned_arm_runs"]==32
    assert target["owner_contract"]["different_owner_stitching_forbidden"] is True
    assert target["owner_contract"]["M2"].endswith("any ordinary Action allowed")
    assert target["execution_contract"]["max_workers_allowed"]==[0,16]
    evid="EVID-SUBJECT-NN-LEARNING-TO-FITNESS-OWNER-MEDIATION-QUALIFICATION-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-LEARNING-TO-FITNESS-OWNER-MEDIATION-QUALIFICATION-PREREGISTRATION"
    assert evidence[evid]["status"]=="FROZEN_FRESH_STABLE_OWNER_LEARNING_TO_FITNESS_MEDIATION_TARGET_NO_EXECUTION"
    assert evidence[evid]["simulation_runs"]==0 and evidence[evid]["target_identity"]==target_sha
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_STABLE_OWNER_LEARNING_TO_FITNESS_MEDIATION_EXECUTION_SEPARATE_UNIT"
    assert dec in manifest["active_decision_ids"]


def test_stable_owner_learning_fitness_mediation_result_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-LEARNING-TO-FITNESS-OWNER-MEDIATION-QUALIFICATION"
    target_sha="8863209ded043d10bddce1e9669931bb6902123957d810367e6f499bfbd1be83"
    exp=experiments[exp_id]; p=exp["protocol"]; result=p["execution_result"]
    assert exp["status"]=="COMPLETE_INVALID_FAIL_CLOSED_FIRST_DIVERGENCE_OWNER_MISMATCH_SOURCE_REVIEW_REQUIRED"
    assert p["target_identity"]==target_sha
    assert result["status"]=="INVALID_FAIL_CLOSED" and result["source_commit"]=="2cf766db4c83"
    assert result["completed_pair_count"]==16 and result["arm_report_count"]==32 and result["tick_record_count"]==8192
    assert result["evaluable_pair_count"]==16 and result["identified_pair_count"]==5 and result["invalid_pair_count"]==6
    assert result["identified_seeds"]==[97801,97802,97813,97815,97816]
    assert result["invalid_first_divergence_owner_mismatch_seeds"]==[97803,97805,97806,97807,97809,97810]
    assert result["panel_canonical_sha256"]=="16fccb1fc35bdfa2a87cbcea9cf0a61ae3c3c6475e9340dd8ce18a5b864552b3"
    assert result["artifact_manifest_canonical_sha256"]=="a7aeb3ff584e555fc5c6e16d04ffe4e6502a85d89c4a58af4bb0a225124b1b30"
    assert p["panel_contract"]["invalid_first_divergence_owner_mismatch"]=="FAIL_CLOSED"
    evid="EVID-SUBJECT-NN-LEARNING-TO-FITNESS-OWNER-MEDIATION-QUALIFICATION-PANEL"
    dec="DEC-SUBJECT-NN-LEARNING-TO-FITNESS-OWNER-MEDIATION-QUALIFICATION-PANEL"
    assert evidence[evid]["status"]=="COMPLETE_INVALID_FAIL_CLOSED_FIRST_DIVERGENCE_OWNER_MISMATCH"
    assert decisions[dec]["status"]=="SELECTION_HOLD_OWNER_MEDIATION_PANEL_INVALID_SOURCE_REVIEW_REQUIRED"
    assert dec in manifest["active_decision_ids"]


def test_first_divergence_owner_identifiability_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-FIRST-DIVERGENCE-OWNER-IDENTIFIABILITY-REVIEW"
    source="docs/迭代/v0.317_first_divergence_owner_identifiability_source-first审查.md"
    exp=experiments[exp_id]
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_EXACT_FIRST_WRITE_BRANCH_PREREGISTRATION_ALLOWED"
    assert exp["evidence_class"]=="CONTRACT_REVIEW" and exp["new_mechanism"] is False
    p=exp["protocol"]
    assert p["simulation_runs_authorized"]==0 and p["shared_runtime_change"] is False and p["historical_978xx_raw_reassessment"] is False
    sf=p["source_findings"]
    assert sf["first_write_owner_set_semantics"]=="ONLY_OWNERS_CHANGED_ON_EARLIEST_WRITE_RECORD"
    assert sf["later_written_owners_in_old_M2_set"] is False
    assert sf["old_M2_global_signature_includes_resolution"] is True
    assert sf["feedback_plasticity_write_after_same_tick_action_potentials"] is True
    assert sf["simulation_clone_exact_semantic_branch_available"] is True
    assert sf["current_v0315_observer_complete_owner_local_causal_preimage"] is False
    verdicts=p["candidate_verdicts"]
    assert verdicts["C2_OWNER_LOCAL_FIRST_ON_ALREADY_DIVERGED_TRAJECTORIES"]=="REJECT_SHARED_WORLD_INTERFERENCE"
    assert verdicts["C3_COMPLETE_LOCAL_CAUSAL_PREFIX_FINGERPRINT"]=="DIAGNOSTIC_ONLY_NOT_PRIMARY"
    assert verdicts["C4_EXACT_FIRST_WRITE_FULL_WORLD_BRANCH"]=="ADMITTED_NEXT_DESIGN_FAMILY"
    assert p["admitted_future_design"]=="EXACT_FIRST_WRITE_FULL_WORLD_BRANCH_LEARNING_TO_FITNESS_MEDIATION"
    b=p["branch_boundary"]
    assert b["anchor"]=="END_OF_FIRST_FEEDBACK_PLASTICITY_WRITE_TICK"
    assert b["clone_owner"]=="TRUSTED_SIMULATION_CLONE"
    assert b["treatment_owner_set"]=="ALL_STABLE_OWNERS_WRITTEN_ON_FIRST_WRITE_RECORD"
    assert "NODE_AND_EDGE_LEARNED_DELTAS" in b["neutral_intervention"]
    assert b["other_state_changed"] is False and b["future_learning_enabled_both_branches"] is True
    f=p["future_branch_contract"]
    assert set(f)=={"B0","B1","B2","B3","B4","B5"}
    assert "GLOBAL CANONICAL INTENT divergence" in f["B2"] and "no resolution-only" in f["B2"]
    assert "same B2 owner" in f["B3"] and "same B2 owner" in f["B4"]
    assert p["first_manifestation_excludes_resolution_only"] is True
    assert p["different_owner_stitching_forbidden"] is True
    assert p["designer_reward_or_fitness_selector"] is False and p["new_neural_capability_authorized"] is False
    assert p["selection_gate_status"]=="HOLD_EXACT_BRANCH_LEARNING_TO_FITNESS_MEDIATION_UNQUALIFIED"
    assert p["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN"
    assert p["next_p0"]=="PREREGISTER_FRESH_EXACT_FIRST_WRITE_BRANCH_LEARNING_TO_FITNESS_MEDIATION"
    evid="EVID-SUBJECT-NN-SELECTION-FIRST-DIVERGENCE-OWNER-IDENTIFIABILITY-REVIEW"
    dec="DEC-SUBJECT-NN-SELECTION-FIRST-DIVERGENCE-OWNER-IDENTIFIABILITY-REVIEW"
    assert evidence[evid]["status"]=="COMPLETE_SOURCE_REVIEW" and evidence[evid]["simulation_runs"]==0
    assert decisions[dec]["status"]=="SOURCE_REVIEW_COMPLETE_EXACT_FIRST_WRITE_BRANCH_PREREGISTRATION_AUTHORIZED"
    assert dec in manifest["active_decision_ids"]


def test_exact_first_write_learning_fitness_branch_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION"
    source="docs/迭代/v0.318_exact_first_write_branch_Learning_to_fitness资格预注册.md"
    target_path="studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v1/target.json"
    target_sha="97d9bf1ad5f24db2ae5a9cc4658489bc8943fd0a463a9d2c2c7419b96dbbc96b"
    target_file_sha="0203e7dd1b53a54198142b89098a46bf318b3312634771644342ad436517a969"
    exp=experiments[exp_id]
    assert exp["new_mechanism"] is False
    p=exp["protocol"]
    assert p["runtime_baseline_version"]=="0.262.0"
    assert p["target_path"]==target_path and p["target_identity"]==target_sha and p["target_file_sha256"]==target_file_sha
    assert p["source_identity_count"]==26
    assert p["fresh_seeds"]==list(range(97901,97917))
    assert p["cohorts"]=={"A":list(range(97901,97909)),"B":list(range(97909,97917))}
    assert p["source_search_ticks"]==128 and p["branch_followup_ticks"]==256
    assert p["preregistration_simulation_runs"]==0 and p["historical_978xx_raw_reassessment"] is False
    assert p["synthetic_contract_tests_passed"]==14
    assert p["first_write_contract"]["boundary"]=="END_OF_FIRST_WRITE_TICK_AFTER_WORLD_SETTLEMENT"
    assert p["first_write_contract"]["treatment_owner_set"]=="ALL_STABLE_OWNERS_WRITTEN_ON_FIRST_WRITE_RECORD"
    assert p["branch_contract"]["clone_api"]=="TRUSTED_SIMULATION_CLONE"
    assert p["branch_contract"]["all_other_semantic_state_exact"] is True
    assert p["branch_contract"]["future_learning_enabled_both_branches"] is True
    q=p["qualification_contract"]
    assert set(q)=={"B0","B1","B2","B3","B4","B5"}
    assert "GLOBAL CANONICAL INTENT divergence" in q["B2"] and "resolution-only excluded" in q["B2"]
    assert "same B2 owner" in q["B3"] and "same B2 owner" in q["B4"]
    assert p["resolution_fields_downstream_only"] is True and p["different_owner_stitching_forbidden"] is True
    ex=p["execution_contract"]
    assert ex["seed_process_isolation"] is True and ex["max_workers_allowed"]==[0,16]
    assert ex["worker_count_scientific_identity"] is False and ex["partial_resume_or_rerun"] is False
    assert ex["runner_assesses_science"] is False and ex["independent_raw_only_assessment"] is True
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==26
    assert target["panel"]["seeds"]==list(range(97901,97917))
    assert target["panel"]["source_search_ticks"]==128 and target["panel"]["branch_followup_ticks"]==256
    assert target["branch_contract"]["future_feedback_plasticity_enabled_both_branches"] is True
    assert target["qualification_contract"]["B2"].startswith("first post-branch GLOBAL CANONICAL INTENT divergence")
    assert target["resolution_fields_are_downstream_only"] is True and target["different_owner_stitching_forbidden"] is True
    assert target["execution_contract"]["max_workers_allowed"]==[0,16]
    evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-PREREGISTRATION"
    assert evidence[evid]["status"]=="FROZEN_FRESH_EXACT_FIRST_WRITE_BRANCH_TARGET_NO_EXECUTION"
    assert evidence[evid]["simulation_runs"]==0 and evidence[evid]["target_identity"]==target_sha and evidence[evid]["target_file_sha256"]==target_file_sha
    assert source in evidence[evid]["artifacts"]
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_EXACT_FIRST_WRITE_BRANCH_EXECUTION_SEPARATE_UNIT"
    assert decisions[dec]["source_doc"]==source
    assert dec in manifest["active_decision_ids"]


def test_exact_first_write_learning_fitness_execution_halt_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION"
    source="docs/迭代/v0.319_exact_first_write_branch_Learning_to_fitness执行中止.md"
    target_sha="97d9bf1ad5f24db2ae5a9cc4658489bc8943fd0a463a9d2c2c7419b96dbbc96b"
    target_file_sha="0203e7dd1b53a54198142b89098a46bf318b3312634771644342ad436517a969"
    exp=experiments[exp_id]
    assert exp["source_doc"]==source
    assert exp["status"]=="HALTED_MECHANICAL_POSTFINALIZE_CLOSE_PATH_ASSESSMENT_FORBIDDEN_FRESH_TARGET_REQUIRED"
    assert exp["new_mechanism"] is False
    p=exp["protocol"]
    assert p["target_identity"]==target_sha and p["target_file_sha256"]==target_file_sha
    r=p["execution_result"]
    assert r["status"]=="HALTED_MECHANICAL_POSTFINALIZE_CLOSE_PATH_ASSESSMENT_FORBIDDEN"
    assert r["source_commit"]=="9072f8d19e37"
    assert r["requested_max_workers"]==r["resolved_max_workers"]==16 and r["seed_process_isolation"] is True
    assert r["runner_rc"]==1 and r["seed_processes_started"]==16
    assert r["final_seed_artifact_count"]==1 and r["final_seeds"]==[97901]
    assert r["partial_seed_count"]==15 and r["partial_seeds"]==list(range(97902,97917))
    assert r["panel_report_present"] is False and r["artifact_manifest_present"] is False
    assert r["independent_assessor_invoked"] is False and r["scientific_panel_available"] is False
    assert r["scientific_raw_fields_read_for_halt_record"] is False and r["partial_scientific_outcomes_read"] is False
    assert r["failure_seed"]==97901 and r["failure_phase"]=="POST_FINALIZE_SIMULATION_CLOSE" and r["failure_exception"]=="FileNotFoundError"
    assert "renamed _partial_seed_97901 to seed_97901 before finally closing Simulation" in r["root_cause"]
    assert "metrics.close" in r["root_cause"] and "stale _partial_seed_97901/source_run path" in r["root_cause"]
    assert r["final_raw_report_sha256"]=="f065c8e17eaf65f4229dedbe604761234ec941279d2cd46baaa656e20ef7d30f"
    assert r["final_seed_manifest_sha256"]=="8d29fb76b745dadcda4fc0c498172c79d1b87790b166fa3ab971c9ff0f27b07a"
    assert r["controller_log_sha256"]=="c799efc83ca459710732d8ee9df86bc5caf6e16642535df40a2f4bf54c9770b8"
    assert r["failure_stderr_sha256"]=="fc30d32a15217acb27cc1852ca14514c3590b7dde6222ad879ed3f1212317b5c"
    assert r["resume_or_rerun_authorized"] is False and r["fresh_target_required"] is True
    assert r["scientific_verdict"]=="NONE_EXECUTION_HALTED_BEFORE_PANEL"
    assert p["selection_gate_status"]=="HOLD_EXECUTION_HALTED_MECHANICAL_NO_PANEL"
    assert p["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN"
    assert p["next_p0"]=="REPAIR_EXACT_FIRST_WRITE_BRANCH_POSTFINALIZE_CLOSE_AND_PREREGISTER_FRESH_TARGET"
    evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-EXECUTION-HALTED"
    dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-EXECUTION-HALTED"
    assert evidence[evid]["status"]=="HALTED_MECHANICAL_POSTFINALIZE_CLOSE_PATH_ASSESSMENT_FORBIDDEN"
    assert evidence[evid]["target_identity"]==target_sha and evidence[evid]["target_file_sha256"]==target_file_sha
    assert evidence[evid]["complete_final_seed_artifacts"]==1 and evidence[evid]["partial_seed_artifacts"]==15
    assert evidence[evid]["independent_assessment_runs"]==0
    assert decisions[dec]["status"]=="EXECUTION_HALTED_MECHANICAL_FRESH_TARGET_REQUIRED" and dec in manifest["active_decision_ids"]


def test_exact_first_write_learning_fitness_v2_observer_audit_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V2"
    source="docs/迭代/v0.322_exact_first_write_detector_lifecycle_source-first审查.md"
    panel_source="docs/迭代/v0.321_exact_first_write_branch_no_write_opportunity边界.md"
    panel_result_doc="docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_LEARNING_FITNESS_V2_NO_WRITE_OPPORTUNITY.md"
    audit_result_doc="docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_V2_DETECTOR_INVALID_AUDIT.md"
    prereg_source="docs/迭代/v0.320_exact_first_write_branch_finalization修复与fresh资格预注册.md"
    target_path="studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v2/target.json"
    target_sha="b4393b260a916655d7aada328b5d70db8c077b53fd425b0b04c01a18d3e01f2a"
    target_file_sha="7444ba7eb3c0326cd10ed52ce508dd808df3f8da941da349e5c8cb5bb3322f3e"
    exp=experiments[exp_id]
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_INVALID_OBSERVER_AUDIT_FIRST_WRITE_DETECTOR_FRESH_TARGET_REQUIRED"
    assert exp["evidence_class"]=="INVALID_DEVELOPMENT_OBSERVER_AUDIT"
    assert exp["new_mechanism"] is False and exp["parent_experiment_id"]=="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION"
    p=exp["protocol"]
    assert p["runtime_baseline_version"]=="0.262.0"
    assert p["target_path"]==target_path and p["target_identity"]==target_sha and p["target_file_sha256"]==target_file_sha
    assert p["source_identity_count"]==30
    assert p["fresh_seeds"]==list(range(98001,98017))
    assert p["cohorts"]=={"A":list(range(98001,98009)),"B":list(range(98009,98017))}
    assert p["source_search_ticks"]==128 and p["branch_followup_ticks"]==256
    assert p["shared_runtime_change"] is False and p["scientific_contract_changed_from_v1"] is False
    assert p["selection_gate_status"]=="HOLD_V2_OBSERVER_INVALID_FRESH_TARGET_REQUIRED"
    assert p["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN"
    assert p["next_p0"]=="REPAIR_EXACT_BRANCH_FIRST_WRITE_DETECTOR_AND_PREREGISTER_FRESH_TARGET"
    assert p["replacement_target_required"] is True and p["invalid_target_identity"]==target_sha
    assert p["v1_979xx_reuse_authorized"] is False and p["v2_980xx_reuse_authorized"] is False
    q=p["qualification_contract"]
    assert set(q)=={"B0","B1","B2","B3","B4","B5"}
    assert "GLOBAL CANONICAL INTENT" in q["B2"] and "same B2 owner" in q["B3"] and "same B2 owner" in q["B4"]
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==30
    assert target["panel"]["source_search_ticks"]==128 and target["panel"]["branch_followup_ticks"]==256
    assert target["execution_contract"]["finalization_order"]=="close-all-simulation-writers-before-atomic-partial-to-final-rename"
    # Preserve v0.321 execution provenance exactly: the run was mechanically complete,
    # but posthoc audit removes scientific authority from its no-write censor interpretation.
    r=p["execution_result"]
    assert r["source_commit"]=="7b00dd991742f3e531340cbc1009afbcd9f8f115"
    assert r["runner_rc"]==0 and r["final_seed_artifact_count"]==16 and r["partial_seed_count"]==0
    assert r["independent_assessment_runs"]==1 and r["panel_status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE"
    assert r["evaluable_seed_count"]==r["identified_seed_count"]==r["invalid_seed_count"]==0
    assert r["no_first_write_opportunity_count"]==16 and r["status_counts"]=={"CENSOR_NO_FIRST_WRITE_OPPORTUNITY":16}
    assert r["panel_canonical_sha256"]=="98c7ae1d796879d832dab5842928eacd89c6a4bb8d2baa35e056b114c0c5b63c"
    assert r["panel_file_sha256"]=="37465c0f2c866b1ec3d6f34c3e2bce1a04554965a1c191bd12ece2eaf937277f"
    assert r["artifact_manifest_canonical_sha256"]=="aa74db8d4dc3c0ae5b033ae31a5c78b4c1c3950a253ac1f073da89dcef78f02f"
    assert r["artifact_manifest_file_sha256"]=="041b0b0181e18be787f89d76dda10c00bbb7731c9cc25e19950dcd9037a4179c"
    assert r["resume_or_rerun_authorized"] is False and r["horizon_extension_authorized"] is False and r["rescue_seed_authorized"] is False
    audit=p["posthoc_detector_audit"]
    assert audit["status"]=="INVALID_OBSERVER_AUDIT_FIRST_WRITE_DETECTOR" and audit["simulation_runs"]==0
    assert audit["runtime_epoch_difference_excluded"] is True
    assert audit["general_prereg_source_commit"]=="70b0d80f212ae12ca2c63b4499ec9bc7285bd889"
    assert audit["exact_source_commit"]=="7b00dd991742f3e531340cbc1009afbcd9f8f115"
    assert audit["ordered_microstep_enabled"] is True and audit["ordered_microstep_max_steps"]==2
    assert audit["ordinary_feedback_plasticity_writes_enabled"] is True and audit["internal_feedback_plasticity_writes_enabled"] is False
    assert audit["runtime_last_batch_overwritten_each_activation"] is True
    assert audit["v2_detector_surface"]=="last_feedback_plasticity_batch after Simulation.step"
    assert audit["v2_no_write_labels_scientifically_usable"] is False
    assert audit["v2_execution_integrity_still_valid"] is True and audit["v0320_finalization_repair_still_valid"] is True
    assert audit["retrospective_980xx_reassessment_possible"] is False and audit["shared_runtime_change_required"] is False
    assert audit["scientific_contract_changed"] is False and audit["horizons_changed"] is False and audit["B2_B5_changed"] is False
    assert audit["fresh_replacement_preregistration_required"] is True
    assert audit["identical_runtime_source_sha256"]=={
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py":"ee9843e8b19ab3e0a28a9e82edc5cb68b8e5a409f0d0310496b0ce3c39fe4b20",
        "src/se/subject_vm/runtime.py":"d281c4091bb078ef0765a2aadd8d2f8a30735208dc151023599274c0bffd257b",
        "src/se/subject_vm/activation.py":"92f4e72ecac819bfaf7a72888420f2512fee648c4bc34358dc5952d1173d73e1",
        "src/se/runtime/subject_vm_activation.py":"70e6a05f2c5ed46aed10279f1d6244f63b5dfe748c800e8b8f4cddec40fa845d",
        "configs/mvp_small.json":"89bba7e45ab9d33390aa5e38f795282b2fcce60ec06c7d3b157b10b606e236a0",
    }
    assert any("cumulative feedback-plasticity accounting" in item for item in audit["replacement_detector_contract"])
    assert any("never use activation-local last_feedback_plasticity_batch" in item for item in audit["replacement_detector_contract"])
    prereg_evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V2-PREREGISTRATION"
    prereg_dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V2-PREREGISTRATION"
    assert evidence[prereg_evid]["status"]=="FROZEN_V2_CLOSE_BEFORE_RENAME_FRESH_TARGET_NO_EXECUTION"
    assert decisions[prereg_dec]["status"]=="PREREGISTRATION_COMPLETE_V2_CLOSE_BEFORE_RENAME_EXECUTION_SEPARATE_UNIT"
    assert decisions[prereg_dec]["source_doc"]==prereg_source and prereg_dec in manifest["active_decision_ids"]
    panel_evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V2-PANEL"
    panel_dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V2-PANEL"
    assert evidence[panel_evid]["status"]=="COMPLETE_NOT_QUALIFIED_INCONCLUSIVE_NO_FIRST_WRITE_OPPORTUNITY"
    assert evidence[panel_evid]["complete_final_seed_artifacts"]==16 and evidence[panel_evid]["partial_seed_artifacts"]==0
    assert evidence[panel_evid]["posthoc_audit_status"]=="INVALID_OBSERVER_AUDIT_FIRST_WRITE_DETECTOR"
    assert evidence[panel_evid]["scientific_qualification_usable"] is False
    audit_evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-V2-DETECTOR-LIFECYCLE-AUDIT"
    audit_dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-V2-DETECTOR-LIFECYCLE-AUDIT"
    assert evidence[panel_evid]["superseded_interpretation_by_evidence_id"]==audit_evid
    assert evidence[audit_evid]["class"]=="INVALID_DEVELOPMENT_OBSERVER_AUDIT"
    assert evidence[audit_evid]["status"]=="COMPLETE_SOURCE_AUDIT_OBSERVER_INVALID_FRESH_TARGET_REQUIRED"
    assert evidence[audit_evid]["simulation_runs"]==0 and evidence[audit_evid]["invalid_target_identity"]==target_sha
    assert evidence[audit_evid]["v2_raw_panel_preserved"] is True and evidence[audit_evid]["v2_raw_panel_reassessment_authorized"] is False
    assert source in evidence[audit_evid]["artifacts"] and audit_result_doc in evidence[audit_evid]["artifacts"]
    assert panel_source in evidence[audit_evid]["artifacts"] and panel_result_doc in evidence[audit_evid]["artifacts"]
    assert decisions[panel_dec]["status"]=="EXACT_BRANCH_V2_INCONCLUSIVE_NO_FIRST_WRITE_OPPORTUNITY_SOURCE_AUDIT_REQUIRED"
    assert decisions[audit_dec]["status"]=="V2_FIRST_WRITE_OBSERVER_INVALID_FRESH_REPLACEMENT_PREREGISTRATION_ALLOWED"
    assert decisions[audit_dec]["source_doc"]==source and audit_dec in manifest["active_decision_ids"]
    issue=next(x for x in hypotheses["issues"] if x["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    # The global issue status may legitimately advance after the frozen v2 audit.
    # Preserve only the canonical explanation identities here; current statuses
    # are owned by the active v3 preregistration test below.
    by={x["id"]:x for x in issue["competing_explanations"]}
    assert set(by)=={
        "HYP-SUBNNSELECT-A-EXPOSURE",
        "HYP-SUBNNSELECT-B-OWNER",
        "HYP-SUBNNSELECT-C-VALUE",
        "HYP-SUBNNSELECT-D-SELECTION",
        "HYP-SUBNNSELECT-E-IDENTIFIABILITY",
    }


def test_exact_first_write_learning_fitness_v3_history_remains_invalid_after_clone_parity_repair() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V3"
    exp=experiments[exp_id]
    assert exp["status"]=="COMPLETE_SHARED_RUNTIME_CLONE_PARITY_REPAIR"
    assert exp["parent_experiment_id"]=="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V2"
    assert exp["source_doc"]=="docs/迭代/v0.326_Simulation_clone_last_knowledge_policy_plan_parity修复.md"
    p=exp["protocol"]
    # Frozen V3 target/result stays byte-bound to its historical 0.262 target.
    assert p["runtime_baseline_version"]=="0.262.0"
    assert p["target_identity"]=="0779f4b52820e9c4d11493a19d7c99d504e2cba6bc25260661a21f821f9f1559"
    assert p["target_file_sha256"]=="fd645200f7b0200c3bc77b14d0eca6757681b4efb6b69b42a19b3832391d66a6"
    assert p["source_identity_count"]==36 and p["fresh_seeds"]==list(range(98101,98117))
    assert p["source_search_ticks"]==128 and p["branch_followup_ticks"]==256
    r=p["execution_result"]
    assert r["status"]=="INVALID_FAIL_CLOSED_BRANCH_CLONE_IDENTITY"
    assert r["source_commit"]=="7b1ee85dd1038f97c4af424ff179f7e16a9c0675"
    assert r["final_seed_artifact_count"]==16 and r["partial_seed_count"]==0
    assert r["panel_status"]=="INVALID_FAIL_CLOSED" and r["invalid_seed_count"]==13
    assert r["branch_created_seed_count"]==13 and r["no_first_write_opportunity_count"]==3
    assert r["status_counts"]=={"INVALID_BRANCH_CLONE_IDENTITY":13,"CENSOR_NO_FIRST_WRITE_OPPORTUNITY":3}
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False
    assert r["scientific_verdict"]=="NONE_INVALID_FAIL_CLOSED_BEFORE_B2_B4"
    audit=p["clone_semantic_identity_audit"]
    assert audit["gap_status"]=="CONFIRMED_LAST_KNOWLEDGE_POLICY_PLAN_CLONE_OMISSION"
    assert audit["field"]=="last_knowledge_policy_plan" and audit["clone_copies_snapshot"] is False
    assert audit["preferred_repair"]=="clone-deepcopy-last_knowledge_policy_plan"
    repair=p["clone_semantic_identity_repair"]
    assert repair["status"]=="SUPPORTED_FULL_VALIDATED"
    assert repair["engineering_version"]=="0.263.0"
    assert repair["immediate_clone_full_state_regression_present"] is True
    assert repair["focused_checkpoint_replay_passed"]==4
    assert repair["full_validation_status"]=="COMPLETE_PASSED"
    assert repair["full_validation_source_tree_sha256"]=="c2b051c4ed9a48898b8f039c35ccebb25ac0f00c08729b7de4bd48e943304057"
    assert repair["full_validation_completed_batch_count"]==repair["full_validation_planned_batch_count"]==60
    assert repair["v3_981xx_reuse_or_reassessment_authorized"] is False
    panel_evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V3-PANEL"
    audit_evid="EVID-SUBJECT-NN-SIMULATION-CLONE-SEMANTIC-IDENTITY-AUDIT"
    repair_evid="EVID-SUBJECT-NN-SIMULATION-CLONE-LAST-KNOWLEDGE-POLICY-PLAN-PARITY-REPAIR"
    assert evidence[panel_evid]["status"]=="COMPLETE_INVALID_FAIL_CLOSED_BRANCH_CLONE_IDENTITY"
    assert evidence[audit_evid]["status"]=="COMPLETE_CLONE_LAST_KNOWLEDGE_POLICY_PLAN_PARITY_GAP_CONFIRMED_REPAIR_REQUIRED"
    assert evidence[repair_evid]["status"]=="COMPLETE_SHARED_RUNTIME_FULL_VALIDATED"
    assert decisions["DEC-SUBJECT-NN-SIMULATION-CLONE-SEMANTIC-IDENTITY-AUDIT"]["status"]=="SOURCE_AUDIT_COMPLETE_CLONE_PARITY_REPAIR_ENGINEERING_UNIT_REQUIRED"
    assert decisions["DEC-SUBJECT-NN-SIMULATION-CLONE-LAST-KNOWLEDGE-POLICY-PLAN-PARITY-REPAIR"]["status"]=="ENGINEERING_REPAIR_SUPPORTED_FULL_VALIDATED_FRESH_TARGET_REQUIRED"


def test_exact_first_write_learning_fitness_v4_preintent_hash_audit_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V4"
    parent="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V3"
    source="docs/迭代/v0.329_preintent_world_hash_surface_source-first审查.md"
    panel_source="docs/迭代/v0.328_exact_first_write_branch_v4_preintent_world_divergence_fail_closed.md"
    prereg_source="docs/迭代/v0.327_clone_parity修复后fresh_exact_branch预注册.md"
    result_doc="docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_V4_INVALID_PREINTENT_WORLD_DIVERGENCE.md"
    audit_result_doc="docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_V4_PREINTENT_HASH_SURFACE_INVALID_AUDIT.md"
    target_path="studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v4/target.json"
    target_sha="9bb66ddc45b7833238ffcaadce95347ce5a55f6f58de2edeb4c2b2f161b3abcc"
    target_file_sha="ca8ab44f12124c095737509243ecf8b569f6ab79a664c817b7629024a22d8ffd"
    exp=experiments[exp_id]
    assert exp["status"]=="COMPLETE_PREINTENT_HASH_SURFACE_STRUCTURALLY_INVALID_FRESH_TARGET_REQUIRED"
    assert exp["type"]=="CONTRACT_AUDIT" and exp["evidence_class"]=="CONTRACT_AUDIT"
    assert exp["new_mechanism"] is False and exp["parent_experiment_id"]==parent
    pr=exp["protocol"]
    # Frozen V4 target and execution remain byte-bound historical evidence.
    assert pr["runtime_baseline_version"]=="0.263.0"
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==45 and pr["fresh_seeds"]==list(range(98201,98217))
    assert pr["source_search_ticks"]==128 and pr["branch_followup_ticks"]==256
    assert pr["scientific_assessor_ast_exact_equal_to_v3"] is True and pr["scientific_contract_changed_from_v3"] is False
    assert pr["v1_979xx_reuse_authorized"] is False and pr["v2_980xx_reuse_authorized"] is False and pr["v3_981xx_reuse_authorized"] is False
    assert pr["selection_gate_status"]=="HOLD_V4_INVALID_FRESH_REPLACEMENT_TARGET_REQUIRED"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN"
    assert pr["next_p0"]=="PREREGISTER_FRESH_EXACT_BRANCH_WITH_PHASE_CORRECT_PREINTENT_WORLD_PROJECTION"
    r=pr["execution_result"]
    assert r["status"]=="INVALID_FAIL_CLOSED_PREINTENT_WORLD_DIVERGENCE"
    assert r["source_commit"]=="a6b24adb338b9228c1d6d2fdc025acc7084812f0"
    assert r["requested_max_workers"]==r["resolved_max_workers"]==16 and r["runner_rc"]==0
    assert r["final_seed_artifact_count"]==16 and r["partial_seed_count"]==0
    assert r["raw_report_count"]==16 and r["seed_manifest_count"]==16 and r["nonempty_seed_stderr_count"]==0
    assert r["independent_assessment_runs"]==1 and r["assessor_rc"]==0 and r["panel_status"]=="INVALID_FAIL_CLOSED"
    assert r["evaluable_seed_count"]==12 and r["identified_seed_count"]==0 and r["invalid_seed_count"]==8
    assert r["branch_created_seed_count"]==12 and r["no_first_write_opportunity_count"]==4
    assert r["status_counts"]=={"INVALID_PREINTENT_WORLD_DIVERGENCE":8,"CENSOR_NO_FIRST_WRITE_OPPORTUNITY":4,"EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE":4}
    assert r["panel_canonical_sha256"]=="c033fac928d11d1f95cd61d57b8e371640758041da8147f7bd7e97a5fd7f4012"
    assert r["panel_file_sha256"]=="db5e146bcfab4e8be643bbfaf5b14ac5d158afa58e000cbdedd2b583fb757224"
    assert r["artifact_manifest_canonical_sha256"]=="b6ceaefa9fb54b45759398f6e5679085b877e8aceb0c334bf77d9c67f78d6414"
    assert r["artifact_manifest_file_sha256"]=="4f4e2843ab19a2c33282ed760405f3b5a8a15593a4c1105a69e8159a0fc20bb7"
    assert r["branch_identity_flags"]=={"branch_seed_count":12,"source_clone_exact_true":12,"learned_clone_exact_true":12,"neutral_clone_exact_before_intervention_true":12,"neutral_intervention_scope_exact_true":12,"neutral_masked_post_intervention_matches_learned_true":12,"future_learning_enabled_both_branches_true":12}
    assert r["preintent_invalid_seeds"]==[98202,98203,98206,98207,98210,98211,98214,98215]
    assert r["preceding_raw_projection_equal_for_all_invalid"] is True
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False
    assert r["scientific_verdict"]=="NONE_INVALID_FAIL_CLOSED_BEFORE_B2"
    audit=pr["preintent_hash_surface_audit"]
    assert audit["simulation_runs"]==0
    assert audit["status"]=="CONFIRMED_STRUCTURALLY_OVERBROAD_FULL_CHECKPOINT_MINUS_SUBJECT_VM"
    assert audit["v4_world_body_implementation"]=="_full_checkpoint_state then pop subject_vm only"
    assert audit["full_checkpoint_literal_top_level_key_count"]==105
    assert audit["full_checkpoint_last_snapshot_key_count"]==13 and audit["full_checkpoint_explicit_diagnostic_key_count"]==5
    assert audit["policy_decision_in_checkpoint"] is True and audit["policy_decision_categorical_trace_stripped_only"] is True
    assert "subject_vm_logits" in audit["policy_decision_latent_fields_preserved"] and "logits" in audit["policy_decision_latent_fields_preserved"]
    assert audit["same_canonical_action_with_different_latent_policy_state_possible"] is True
    assert audit["last_policy_decision_next_tick_world_causal_read"] is False
    assert audit["last_knowledge_policy_plan_next_tick_world_causal_read"] is False
    assert audit["legacy_knowledge_enabled"] is False and audit["legacy_knowledge_learning_enabled"] is False and audit["legacy_knowledge_policy_influence_enabled"] is False
    assert audit["historical_exact_checkpoint_key_attribution_reconstructible_from_raw"] is False
    assert audit["v4_982xx_reassessment_authorized"] is False
    assert audit["admitted_repair"].startswith("study-local positive allowlist")
    assert audit["reject_pop_single_diagnostic_field"] is True
    assert audit["reject_checkpoint_or_parity_weakening"] is True
    assert audit["reject_remove_preintent_equality_gate"] is True and audit["reject_v4_raw_rescoring"] is True
    assert audit["shared_runtime_change_required"] is False and audit["B0_B5_changed"] is False and audit["horizons_changed"] is False
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and target["study_id"]==exp_id and target["parent_experiment_id"]==parent
    assert target["runtime_baseline_version"]=="0.263.0" and len(target["source_identity"])==45
    for item in target["source_identity"]:
        path=ROOT/item["path"]
        _assert_frozen_source_identity(item)
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    prereg_evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V4-PREREGISTRATION"
    panel_evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V4-PANEL"
    audit_evid="EVID-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-V4-PREINTENT-HASH-SURFACE-AUDIT"
    prereg_dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V4-PREREGISTRATION"
    panel_dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V4-PANEL"
    audit_dec="DEC-SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-V4-PREINTENT-HASH-SURFACE-AUDIT"
    assert evidence[prereg_evid]["status"]=="FROZEN_V4_REPAIRED_CLONE_FRESH_TARGET_NO_EXECUTION"
    assert decisions[prereg_dec]["source_doc"]==prereg_source
    assert evidence[panel_evid]["status"]=="COMPLETE_INVALID_FAIL_CLOSED_PREINTENT_WORLD_DIVERGENCE"
    assert evidence[panel_evid]["posthoc_audit_status"]=="INVALID_OBSERVER_AUDIT_PREINTENT_HASH_SURFACE"
    assert evidence[panel_evid]["scientific_qualification_usable"] is False
    assert evidence[panel_evid]["superseded_interpretation_by_evidence_id"]==audit_evid
    assert evidence[panel_evid]["v4_raw_panel_reassessment_authorized"] is False and result_doc in evidence[panel_evid]["artifacts"]
    assert decisions[panel_dec]["source_doc"]==panel_source
    assert evidence[audit_evid]["class"]=="INVALID_DEVELOPMENT_OBSERVER_AUDIT"
    assert evidence[audit_evid]["status"]=="COMPLETE_SOURCE_AUDIT_PREINTENT_HASH_SURFACE_STRUCTURALLY_INVALID_FRESH_TARGET_REQUIRED"
    assert evidence[audit_evid]["simulation_runs"]==0 and evidence[audit_evid]["invalid_target_identity"]==target_sha
    assert evidence[audit_evid]["historical_v4_raw_panel_preserved"] is True and evidence[audit_evid]["v4_raw_panel_reassessment_authorized"] is False
    assert source in evidence[audit_evid]["artifacts"] and audit_result_doc in evidence[audit_evid]["artifacts"]
    assert decisions[audit_dec]["status"]=="V4_PREINTENT_HASH_SURFACE_INVALID_FRESH_REPLACEMENT_PREREGISTRATION_ALLOWED"
    assert decisions[audit_dec]["source_doc"]==source and audit_dec in manifest["active_decision_ids"]


def test_exact_first_write_learning_fitness_v5_panel_remains_frozen_qualified_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V5"
    parent="SUBJECT-NN-EXACT-FIRST-WRITE-BRANCH-LEARNING-FITNESS-MEDIATION-V4"
    source="docs/迭代/v0.331_exact_first_write_branch_v5_Learning_to_fitness资格结果.md"
    prereg_source="docs/迭代/v0.330_phase_correct_preintent_projection与fresh_exact_branch预注册.md"
    result_doc="docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_LEARNING_FITNESS_V5_QUALIFIED.md"
    target_path="studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v5/target.json"
    audit_path="studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v5/fresh_seed_audit.json"
    target_sha="060056ce3c61597f9ca60d6abc1e1cc6017942c7fc4848f58bd99ff6e34b58df"
    target_file_sha="f8b64fcea26d3ec09f14aa44ec9182838a8eb22fba528af2ceaa2f96b1d1d754"
    prereg_evid=f"EVID-{exp_id}-PREREGISTRATION"
    panel_evid=f"EVID-{exp_id}-PANEL"
    prereg_dec=f"DEC-{exp_id}-PREREGISTRATION"
    panel_dec=f"DEC-{exp_id}-PANEL"
    next_p0="SELECTION_INTEGRATED_COLOCALIZATION_SOURCE_FIRST_REVIEW_AFTER_LEARNING_FITNESS_QUALIFICATION"
    exp=experiments[exp_id]
    assert exp["status"]=="COMPLETE_EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS"
    assert exp["type"]=="EXPERIMENT" and exp["evidence_class"]=="DEVELOPMENT_PROBE"
    assert exp["new_mechanism"] is False and exp["parent_experiment_id"]==parent
    pr=exp["protocol"]
    # Frozen prereg identity and V5-only observer repair remain exact.
    assert pr["runtime_baseline_version"]=="0.263.0"
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==52 and pr["fresh_seeds"]==list(range(98501,98517))
    assert pr["cohorts"]=={"A":list(range(98501,98509)),"B":list(range(98509,98517))}
    assert pr["source_search_ticks"]==128 and pr["branch_followup_ticks"]==256
    assert pr["preregistration_simulation_runs"]==0 and pr["synthetic_and_finalization_tests_passed"]==25
    assert pr["positive_preintent_projection_regressions_passed"]==4
    assert pr["scientific_assessor_ast_exact_equal_to_v4"] is True
    assert pr["branch_science_helpers_ast_exact_equal_to_v4"] is True
    assert pr["scientific_contract_changed_from_v4"] is False and pr["shared_runtime_change"] is False
    assert pr["observer_feedback_to_subject"] is False and pr["designer_fitness_or_reward"] is False and pr["new_neural_capability"] is False
    assert pr["v1_979xx_reuse_authorized"] is False and pr["v2_980xx_reuse_authorized"] is False
    assert pr["v3_981xx_reuse_authorized"] is False and pr["v4_982xx_reuse_authorized"] is False
    obs=pr["preintent_world_body_projection"]
    assert obs["schema"]=="se-exact-branch-preintent-physical-world-body-v1"
    assert obs["positive_allowlist"] is True and obs["full_checkpoint_subtraction_forbidden"] is True
    assert obs["top_level_owners"]==["tick","entities","environment","information","signal_scheduler","spatial","social","subjects"]
    assert obs["entity_cognitive_fields_excluded"]==["memory","working_memory_q","working_memory_previous_observation_q"]
    assert "subject_vm" in obs["forbidden_surfaces"] and "last_*" in obs["forbidden_surfaces"]
    assert obs["trusted_checkpoint_semantics_changed"] is False and obs["B2_manifestation_definition_changed"] is False
    q=pr["qualification_contract"]
    assert set(q)=={"B0","B1","B2","B3","B4","B5"} and "GLOBAL CANONICAL INTENT" in q["B2"]
    ex=pr["execution_contract"]
    assert ex["max_workers_allowed"]==[0,16] and ex["partial_resume_or_rerun"] is False
    assert ex["independent_raw_only_assessment"] is True and ex["result_subdir"]=="subject_vm_exact_first_write_learning_fitness_branch_v5"
    assert pr["selection_gate_status"]=="HOLD_LEARNING_TO_FITNESS_MEDIATION_QUALIFIED_INTEGRATED_COLOCALIZATION_REVIEW_REQUIRED"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    r=pr["execution_result"]
    assert r["status"]=="REPEATABLE_EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_BRANCH"
    assert r["source_commit"]=="0ee3e1db1a7692eed4cac5b2aac7430d7f82001f"
    assert r["requested_max_workers"]==r["resolved_max_workers"]==16 and r["runner_rc"]==0
    assert r["final_seed_artifact_count"]==16 and r["partial_seed_count"]==0
    assert r["raw_report_count"]==16 and r["seed_manifest_count"]==16 and r["nonempty_seed_stderr_count"]==0
    assert r["independent_assessor_invoked"] is True and r["independent_assessment_runs"]==1 and r["assessor_rc"]==0
    assert r["panel_status"]=="REPEATABLE_EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_BRANCH" and r["repeatable_across_fresh_cohorts"] is True
    assert r["evaluable_seed_count"]==14 and r["identified_seed_count"]==2 and r["invalid_seed_count"]==0
    assert r["branch_created_seed_count"]==14 and r["no_first_write_opportunity_count"]==2
    assert r["status_counts"]=={"CENSOR_NO_FIRST_WRITE_OPPORTUNITY":2,"EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE":7,"EVALUABLE_NO_COMPLETE_B0_B4_BRIDGE":5,"EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_BRANCH_IDENTIFIED":2}
    assert r["cohorts"]=={"A":{"seed_count":8,"evaluable_seed_count":6,"identified_seed_count":1,"invalid_seed_count":0,"supported":True},"B":{"seed_count":8,"evaluable_seed_count":8,"identified_seed_count":1,"invalid_seed_count":0,"supported":True}}
    assert r["branch_identity_flags"]=={"branch_seed_count":14,"source_clone_exact_true":14,"learned_clone_exact_true":14,"neutral_clone_exact_before_intervention_true":14,"neutral_intervention_scope_exact_true":14,"neutral_masked_post_intervention_matches_learned_true":14,"future_learning_enabled_both_branches_true":14}
    ws=r["identified_witnesses"]
    assert [(x["seed"],x["cohort"],x["owner_key"],x["source_tick"],x["B2_record"],x["B3_record"],x["B4_record"]) for x in ws]==[(98504,"A","6:1000000010",2,48,68,149),(98510,"B","23:1000000044",3,35,36,86)]
    assert ws[0]["B4_learned_accepted_reproduction"] is True and ws[0]["B4_neutral_accepted_reproduction"] is False
    assert ws[1]["B4_learned_accepted_reproduction"] is False and ws[1]["B4_neutral_accepted_reproduction"] is True
    assert r["historical_rate_threshold_applied"] is False and r["observer_feedback_to_subject"] is False and r["designer_fitness_or_reward"] is False
    assert r["selection_qualification"] is False and r["catalytic_qualification"] is False
    assert r["directional_fitness_benefit_claim"] is False and r["mixed_B4_direction_across_identified_witnesses"] is True
    assert r["panel_canonical_sha256"]=="25de66405550db8b8c8cb759c77487495d60963fe0f38d57ff0994c55ca82a2a"
    assert r["panel_file_sha256"]=="ab939698e5ff16cf75fc643c85e19e2a7195299bb3ddb0481fe33a9ddd5c89a0"
    assert r["artifact_manifest_canonical_sha256"]=="761ad1c7f6b0723d53f75f83748d7e9fb4e2c04f47cde1da9e4216b07f08b339"
    assert r["artifact_manifest_file_sha256"]=="57ede0452c018f131aa7823c4c1ffc86e07bdcc325d21528275a37f5e447ffcf"
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False
    assert r["horizon_extension_authorized"] is False and r["rescue_seed_authorized"] is False and r["next_p0"]==next_p0
    assert r["scientific_verdict"]=="DEVELOPMENT_QUALIFIED_EXACT_FIRST_WRITE_SAME_OWNER_LEARNING_TO_FITNESS_MEDIATION"
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and target["study_id"]==exp_id and target["parent_experiment_id"]==parent
    assert target["runtime_baseline_version"]=="0.263.0" and len(target["source_identity"])==52
    assert target["panel"]["seeds"]==list(range(98501,98517))
    for item in target["source_identity"]:
        path=ROOT/item["path"]
        _assert_frozen_source_identity(item)
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    audit=_json(audit_path)
    assert audit["candidate_seeds"]==list(range(98501,98517)) and audit["collisions"]==[] and audit["all_candidate_seeds_unused"] is True
    assert evidence[prereg_evid]["status"]=="FROZEN_V5_PHASE_CORRECT_PREINTENT_FRESH_TARGET_NO_EXECUTION"
    assert evidence[prereg_evid]["simulation_runs"]==0 and evidence[prereg_evid]["target_identity"]==target_sha
    assert decisions[prereg_dec]["status"]=="PREREGISTRATION_COMPLETE_V5_PHASE_CORRECT_PREINTENT_EXECUTION_SEPARATE_UNIT" and decisions[prereg_dec]["source_doc"]==prereg_source
    assert evidence[panel_evid]["status"]=="EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS"
    assert evidence[panel_evid]["simulation_runs"]==16 and evidence[panel_evid]["independent_assessment_runs"]==1
    assert evidence[panel_evid]["evaluable_seed_count"]==14 and evidence[panel_evid]["identified_seed_count"]==2 and evidence[panel_evid]["invalid_seed_count"]==0
    assert evidence[panel_evid]["selection_qualification"] is False and evidence[panel_evid]["directional_fitness_benefit_claim"] is False
    assert result_doc in evidence[panel_evid]["artifacts"]
    assert decisions[panel_dec]["status"]=="EXACT_FIRST_WRITE_LEARNING_TO_FITNESS_DEVELOPMENT_QUALIFIED_SELECTION_INTEGRATED_COLOCALIZATION_REVIEW_REQUIRED"
    assert decisions[panel_dec]["source_doc"]==source and panel_dec in manifest["active_decision_ids"]



def test_selection_integrated_colocalization_source_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-REVIEW"
    evid_id="EVID-SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-REVIEW"
    dec_id="DEC-SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-REVIEW"
    exp=experiments[exp_id]
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_HIERARCHICAL_STRUCTURE_ACF_EXACT_FIRST_WRITE_COLOCALIZATION_PREREGISTRATION_ALLOWED"
    assert exp["protocol"]["historical_boundaries"]["v0313_chronic_learning_necessity"].startswith("FROZEN_NOT_QUALIFIED_0_OF_24_DELTAL_H")
    assert exp["protocol"]["candidate_verdicts"]["C5_HIERARCHICAL_ACF_HEREDITY_PLUS_EXACT_FIRST_WRITE_COLOCALIZATION"]=="ADMITTED_NEXT_DESIGN_FAMILY"
    assert evidence[evid_id]["historical_chronic_DeltaL_H_negative_reinterpreted"] is False
    assert decisions[dec_id]["status"]=="SOURCE_REVIEW_COMPLETE_FRESH_HIERARCHICAL_SELECTION_COLOCALIZATION_PREREGISTRATION_AUTHORIZED"
    assert dec_id in manifest["active_decision_ids"]


def test_integrated_selection_colocalization_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-QUALIFICATION"
    evid_id=f"EVID-{exp_id}-PREREGISTRATION"
    dec_id=f"DEC-{exp_id}-PREREGISTRATION"
    target_path="studies/d1z_subject_vm_selection_integrated_colocalization_v1/target.json"
    audit_path="studies/d1z_subject_vm_selection_integrated_colocalization_v1/fresh_seed_audit.json"
    target_sha="1fad7f2bbbd1af5cdd7ec7c3e77616c65eddb21f3dc32df5f88392b73394789f"
    target_file_sha="983c661b90efe14d923de376f66bb5c7b85b1baf42f74beb8dfb134105cbabcc"
    exp=experiments[exp_id]
    pr=exp["protocol"]
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==44 and pr["fresh_seed_count"]==28 and pr["fresh_seed_collisions"]==0
    assert pr["mediation_pair_ordinals"]=={"P1":[1,9],"P2":[1,10]}
    assert pr["mediation_pairs"]=={"P1":[[2,3],[18,19]],"P2":[[2,3],[20,21]]}
    assert pr["panel_ticks"]==256 and pr["primary_arm_count"]==32 and pr["synthetic_and_finalization_tests_passed"]==17
    assert pr["primary_selection_contract"]["all_predeclared_blocks_in_primary_ITT"] is True
    assert pr["mediation_contract"]["no_skip_unbranchable_first_event"] is True
    assert pr["mediation_contract"]["whole_tick_accounting_recovered_owner_coverage_required"] is True
    assert pr["historical_boundary"]["v0313_chronic_DeltaL_H"]=="FROZEN_NEGATIVE_0_OF_24_NO_REASSESSMENT"
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==44
    for item in target["source_identity"]:
        path=ROOT/item["path"]
        _assert_frozen_source_identity(item)
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    audit=_json(audit_path)
    assert len(audit["candidate_seeds"])==28 and audit["collisions"]==[] and audit["all_candidate_seeds_unused"] is True
    assert evidence[evid_id]["status"]=="FROZEN_FRESH_INTEGRATED_SELECTION_COLOCALIZATION_TARGET_NO_EXECUTION"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["target_identity"]==target_sha
    assert decisions[dec_id]["status"]=="PREREGISTRATION_COMPLETE_INTEGRATED_SELECTION_COLOCALIZATION_EXECUTION_SEPARATE_UNIT"
    assert dec_id in manifest["active_decision_ids"]


def test_integrated_selection_colocalization_execution_halt_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-QUALIFICATION"
    halt_evid=f"EVID-{exp_id}-EXECUTION-HALTED"
    halt_dec=f"DEC-{exp_id}-EXECUTION-HALTED"
    source="docs/迭代/v0.334_integrated_Selection_colocalization执行中止与write-death观察边界.md"
    result_doc="docs/results/SUBJECT_NN_SELECTION_INTEGRATED_COLOCALIZATION_EXECUTION_HALTED.md"
    next_p0="INTEGRATED_SELECTION_FIRST_WRITE_OBSERVER_LIFECYCLE_SOURCE_FIRST_REVIEW"
    exp=experiments[exp_id]
    assert exp["source_doc"]==source
    assert exp["status"]=="HALTED_MECHANICAL_WRITE_DEATH_COVERAGE_GATE_ASSESSMENT_FORBIDDEN_FRESH_TARGET_REQUIRED"
    assert exp["evidence_class"]=="DEVELOPMENT_PROBE"
    r=exp["protocol"]["execution_result"]
    assert r["status"]=="HALTED_MECHANICAL_WRITE_DEATH_COVERAGE_GATE_ASSESSMENT_FORBIDDEN"
    assert r["source_commit"]=="ec8ac00cd95b05f268bab0586be4581206700d4c"
    assert r["target_identity"]=="1fad7f2bbbd1af5cdd7ec7c3e77616c65eddb21f3dc32df5f88392b73394789f"
    assert r["requested_max_workers"]==r["resolved_max_workers"]==16 and r["runner_rc"]==1
    assert r["child_processes_started"]==16 and r["final_arm_artifact_count"]==0 and r["partial_arm_count"]==16
    assert r["final_raw_report_count"]==0 and r["final_arm_manifest_count"]==0
    assert r["panel_report_present"] is False and r["artifact_manifest_present"] is False
    assert r["independent_assessor_invoked"] is False and r["independent_assessment_runs"]==0
    assert r["nonempty_child_stderr_count"]==2 and r["failing_children"]==["P1A1__B__H1","P1B1__B__H1"]
    assert r["failure_exception"]=="RuntimeError: feedback-plasticity accounting delta is not fully covered by recoverable pre-existing stable owners"
    assert r["failure_phase"]=="H1_POST_STEP_WHOLE_TICK_RECOVERED_WRITER_COVERAGE_GATE"
    assert r["controller_stdout_sha256"]=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert r["controller_stderr_sha256"]=="f849923ec9601be4cd83ac51019ff5f9b7a4053a53ab39f6ace00eca5931b491"
    assert r["failure_stderr_sha256"]=="79f8cd7816a6f6f6de27c0e9a2bc1466185efb165f361f5191340c786a6ecaa5"
    assert r["scientific_raw_fields_read_for_halt_record"] is False and r["partial_scientific_outcomes_read"] is False
    assert r["scientific_panel_available"] is False and r["scientific_verdict"]=="NONE_EXECUTION_HALTED_BEFORE_PANEL"
    assert "accounting is recorded during ordinary activation before same-tick death" in r["source_diagnosis"]
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False and r["fresh_target_required"] is True
    assert r["target_seed_identity_family_retired"] is True
    pr=exp["protocol"]
    assert pr["selection_gate_status"]=="HOLD_EXECUTION_HALTED_MECHANICAL_NO_PANEL"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    assert evidence[halt_evid]["class"]=="EXECUTION_HALT"
    assert evidence[halt_evid]["status"]=="HALTED_MECHANICAL_WRITE_DEATH_COVERAGE_GATE_ASSESSMENT_FORBIDDEN"
    assert evidence[halt_evid]["simulation_runs"]==16 and evidence[halt_evid]["complete_final_arm_artifacts"]==0 and evidence[halt_evid]["partial_arm_artifacts"]==16
    assert evidence[halt_evid]["independent_assessment_runs"]==0 and result_doc in evidence[halt_evid]["artifacts"]
    assert decisions[halt_dec]["status"]=="EXECUTION_HALTED_MECHANICAL_OBSERVER_LIFECYCLE_REVIEW_REQUIRED_FRESH_TARGET_ONLY"
    assert decisions[halt_dec]["source_doc"]==source and halt_dec in manifest["active_decision_ids"]


def test_integrated_first_write_observer_lifecycle_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-FIRST-WRITE-OBSERVER-LIFECYCLE-REVIEW"
    evid_id=f"EVID-{exp_id}"
    dec_id=f"DEC-{exp_id}"
    source="docs/迭代/v0.335_integrated_Selection_first_write_observer_lifecycle_source-first审查.md"
    exp=experiments[exp_id]
    assert exp["source_doc"]==source
    assert exp["type"]=="CONTRACT_AUDIT" and exp["evidence_class"]=="CONTRACT_REVIEW" and exp["new_mechanism"] is False
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_PRE_DEATH_ORDINARY_WRITE_CAPTURE_FRESH_PREREGISTRATION_ALLOWED"
    pr=exp["protocol"]
    assert pr["runtime_baseline_version"]=="0.263.0" and pr["simulation_runs_authorized"]==0
    assert pr["historical_raw_reassessment_authorized"] is False and pr["shared_runtime_change"] is False and pr["new_runtime_mechanism_authorized"] is False
    assert pr["candidate_verdicts"]["C1_STUDY_LOCAL_EXECUTE_ACTIVATION_PREDEATH_CAPTURE"]=="ADMITTED_MINIMUM_REPAIR"
    assert pr["admitted_capture_contract"]["patch_surface"]=="study-local scoped wrapper of se.subject_vm.runtime.execute_activation during source.step only"
    assert pr["admitted_capture_contract"]["whole_tick_cumulative_accounting_must_equal_immediate_ordinary_capture_aggregate"] is True
    assert pr["no_skip_contract"]["owner_ever_written_uses_immediate_capture_including_same_tick_deaths"] is True
    assert pr["no_skip_contract"]["later_event_search_after_censor"] is False
    assert pr["unchanged_science"]["branch_boundary"]=="END_OF_FIRST_WRITE_WORLD_TICK_AFTER_SETTLEMENT"
    assert pr["unchanged_science"]["B0_B4_changed"] is False and pr["unchanged_science"]["panel_ticks"]==256
    assert evidence[evid_id]["status"]=="COMPLETE_PRE_DEATH_ORDINARY_WRITE_CAPTURE_SOURCE_REVIEW"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["shared_runtime_change"] is False
    assert decisions[dec_id]["status"]=="SOURCE_REVIEW_COMPLETE_PRE_DEATH_WRITER_CAPTURE_FRESH_PREREGISTRATION_AUTHORIZED"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]


def test_repaired_integrated_selection_v2_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-QUALIFICATION-V2"
    evid_id=f"EVID-{exp_id}-PREREGISTRATION"
    dec_id=f"DEC-{exp_id}-PREREGISTRATION"
    target_path="studies/d1z_subject_vm_selection_integrated_colocalization_v2/target.json"
    audit_path="studies/d1z_subject_vm_selection_integrated_colocalization_v2/fresh_seed_audit.json"
    target_sha="6861a48762a7d5ce8bc1eda9e6fe1ad23680ffa7398f4bb752ca58cf838f157d"
    target_file_sha="a81098b57b74f5376ccb8bcc7ac9f7dba5c755ef9e2b5a091264d12270163922"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==53 and pr["fresh_seed_count"]==28 and pr["fresh_seed_collisions"]==0
    assert pr["mediation_pair_ordinals"]=={"P1":[1,9],"P2":[10,11]}
    assert pr["mediation_pairs"]=={"P1":[[2,3],[18,19]],"P2":[[20,21],[22,23]]}
    assert pr["panel_ticks"]==256 and pr["primary_arm_count"]==32 and pr["synthetic_and_finalization_tests_passed"]==25
    assert pr["preregistration_simulation_runs"]==0 and pr["shared_runtime_change"] is False and pr["new_neural_capability"] is False
    assert pr["scientific_assessor_ast_exact_equal_to_v1"] is True and pr["primary_and_B0_B4_science_ast_exact_equal_to_v1"] is True
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==53
    for item in target["source_identity"]:
        path=ROOT/item["path"]
        _assert_frozen_source_identity(item)
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    audit=_json(audit_path)
    assert len(audit["candidate_seeds"])==28 and audit["collisions"]==[] and audit["all_candidate_seeds_unused"] is True
    assert audit["halted_v1_identity_family_reuse_forbidden"] is True
    assert evidence[evid_id]["status"]=="FROZEN_REPAIRED_PRE_DEATH_FIRST_WRITE_FRESH_TARGET_NO_EXECUTION"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["target_identity"]==target_sha
    assert decisions[dec_id]["status"]=="PREREGISTRATION_COMPLETE_REPAIRED_PRE_DEATH_CAPTURE_EXECUTION_SEPARATE_UNIT"
    assert dec_id in manifest["active_decision_ids"]


def test_repaired_integrated_selection_v2_execution_halt_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-QUALIFICATION-V2"
    halt_evid=f"EVID-{exp_id}-EXECUTION-HALTED"
    halt_dec=f"DEC-{exp_id}-EXECUTION-HALTED"
    source="docs/迭代/v0.337_repaired_integrated_Selection执行中止与batch_quantization观察边界.md"
    result_doc="docs/results/SUBJECT_NN_SELECTION_INTEGRATED_COLOCALIZATION_V2_EXECUTION_HALTED.md"
    exp=experiments[exp_id]; r=exp["protocol"]["execution_result"]
    assert exp["source_doc"]==source
    assert exp["status"]=="HALTED_MECHANICAL_BATCH_PERSISTENT_QUANTIZATION_GATE_ASSESSMENT_FORBIDDEN_FRESH_TARGET_REQUIRED"
    assert r["source_commit"]=="43f4d6b4b780bed9d1964b06da7ffb2a9a52b34c"
    assert r["runner_rc"]==1 and r["child_processes_started"]==16
    assert r["final_arm_artifact_count"]==0 and r["partial_arm_count"]==16
    assert r["final_raw_report_count"]==0 and r["final_arm_manifest_count"]==0
    assert r["independent_assessment_runs"]==0 and r["scientific_verdict"]=="NONE_EXECUTION_HALTED_BEFORE_PANEL"
    assert r["failure_exception"]=="RuntimeError: ordinary feedback-plasticity batch update counts do not match learned-array changes"
    assert r["predeath_observer_seam_reached"] is True and r["same_tick_death_visibility_failure_recurred"] is False
    assert r["resume_or_rerun_authorized"] is False and r["target_seed_identity_family_retired"] is True
    assert evidence[halt_evid]["status"]=="HALTED_MECHANICAL_BATCH_PERSISTENT_QUANTIZATION_GATE_ASSESSMENT_FORBIDDEN"
    assert evidence[halt_evid]["independent_assessment_runs"]==0 and result_doc in evidence[halt_evid]["artifacts"]
    assert decisions[halt_dec]["status"]=="EXECUTION_HALTED_MECHANICAL_BATCH_QUANTIZATION_OBSERVER_REVIEW_REQUIRED_FRESH_TARGET_ONLY"
    assert halt_dec in manifest["active_decision_ids"]


def test_integrated_batch_quantization_observer_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-BATCH-QUANTIZATION-OBSERVER-REVIEW"
    evid_id=f"EVID-{exp_id}"
    dec_id=f"DEC-{exp_id}"
    source="docs/迭代/v0.338_integrated_Selection_batch_quantization_observer_source-first审查.md"
    next_p0="PREREGISTER_FRESH_INTEGRATED_SELECTION_WITH_LAYERED_PREDEATH_PERSISTENT_FIRST_WRITE_OBSERVER"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert exp["source_doc"]==source
    assert exp["type"]=="CONTRACT_AUDIT" and exp["evidence_class"]=="CONTRACT_REVIEW" and exp["new_mechanism"] is False
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_LAYERED_PREDEATH_PERSISTENT_FIRST_WRITE_FRESH_PREREGISTRATION_ALLOWED"
    assert pr["runtime_baseline_version"]=="0.263.0" and pr["simulation_runs_authorized"]==0
    assert pr["historical_raw_reassessment_authorized"] is False and pr["v2_partial_scientific_read_authorized"] is False
    assert pr["shared_runtime_change"] is False and pr["new_runtime_mechanism_authorized"] is False
    halt=pr["v0337_halt"]
    assert halt["target_identity"]=="6861a48762a7d5ce8bc1eda9e6fe1ad23680ffa7398f4bb752ca58cf838f157d"
    assert halt["runner_rc"]==1 and halt["final_arm_count"]==0 and halt["partial_arm_count"]==16
    assert halt["raw_report_count"]==0 and halt["arm_manifest_count"]==0 and halt["independent_assessment_runs"]==0
    assert halt["identity_family_reuse_authorized"] is False and halt["predeath_observer_seam_reached"] is True
    sem=pr["source_semantics"]
    assert sem["batch_updated_count_semantics"]=="mathematically nonzero bounded delta before np.float32 learned-state store"
    assert sem["persistent_write_semantics"]=="exact pre/post float32 learned-array bit-pattern mutation"
    assert sem["sub_ulp_batch_positive_nonpersistent_possible"] is True
    assert sem["batch_accounting_direct_recording"] is True and sem["batch_accounting_aggregate_identity_valid"] is True
    assert sem["batch_count_equals_persistent_changed_count_valid"] is False and sem["batch_l1_equals_persistent_array_l1_valid"] is False
    assert sem["current_prediction_write_enabled"] is False and sem["current_live_write_configured"] is False and sem["current_evaluation_enabled"] is False
    assert sem["ordinary_runtime_process_supervision_caller"] is False
    cv=pr["candidate_verdicts"]
    assert cv["C0_KEEP_EXACT_BATCH_COUNT_EQUALS_PERSISTENT_COUNT"].startswith("REJECTED")
    assert cv["C1_LAYERED_PREDEATH_BATCH_ACCOUNTING_PLUS_PERSISTENT_WRITE"]=="ADMITTED_MINIMUM_GENERIC_REPAIR"
    assert cv["C2_FIRST_BATCH_POSITIVE_NONPERSISTENT_CONSUMES_FIRST_WRITE_AND_CENSORS"].startswith("REJECTED")
    assert cv["C3_TREAT_ALL_BATCH_POSITIVE_AS_CAUSAL_LEARNED_WRITE"].startswith("REJECTED")
    assert cv["C4_CHANGE_SHARED_RUNTIME_ACCOUNTING_TO_POSTCAST_MUTATIONS"].startswith("REJECTED")
    assert cv["C5_FIXED_EPSILON_OR_ULP_THRESHOLD_INFER_PERSISTENCE"].startswith("REJECTED")
    cap=pr["admitted_layered_observer_contract"]
    assert cap["patch_surface"]=="study-local scoped wrapper of se.subject_vm.runtime.execute_activation during H1 source.step only"
    assert cap["bound_source_storage_only"] is True and cap["original_called_exactly_once"] is True and cap["return_value_unchanged"] is True
    assert cap["wrapper_restored_before_neutral_steps"] is True and cap["observer_feedback_to_subject"] is False
    a=cap["layer_A_batch_accounting"]
    assert a["ordinary_batch_required"] is True and a["batch_rows_exact_activation_rows"] is True
    assert a["internal_microstep_batch_must_be_none"] is True and a["whole_tick_accounting_exactly_matches_ordinary_batch_aggregate"] is True
    b=cap["layer_B_persistent_state"]
    assert b["pre_post_float32_bitwise_mutation_is_write_truth"] is True and b["persistent_writer_requires_same_row_batch_positive"] is True
    assert b["persistent_node_changed_count_le_batch_updated_nodes"] is True and b["persistent_edge_changed_count_le_batch_updated_edges"] is True
    assert b["batch_count_or_l1_exact_equality_to_persistent_forbidden"] is True
    assert b["batch_positive_bitwise_unchanged_status"]=="QUANTIZED_NONPERSISTENT_UPDATE"
    fw=pr["first_persistent_write_contract"]
    assert fw["owner_ever_written_surface"]=="owner_ever_persistently_written" and fw["generation_min"]==1
    assert fw["quantized_nonpersistent_update_consumes_first_persistent_write"] is False
    assert fw["same_tick_same_side_first_persistent_writers_all_treated"] is True
    assert fw["any_first_persistent_writer_nonbranchable_after_world_settlement"]=="CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE_NO_SURVIVOR_SUBSETTING"
    assert fw["later_persistent_event_search_after_censor"] is False
    assert fw["neutral_rollback_scope"]=="exact pre-write learned arrays of persistent treated writers only" and fw["future_learning_enabled_both_branches"] is True
    same=pr["unchanged_science"]
    assert same["primary_all_predeclared_blocks_ITT"] is True and same["H1_H0_definition_changed"] is False and same["panel_ticks"]==256
    assert same["branch_boundary"]=="END_OF_FIRST_PERSISTENT_WRITE_WORLD_TICK_AFTER_SETTLEMENT"
    assert same["phase_correct_preintent_changed"] is False and same["B2_B4_changed"] is False and same["structure_oriented_M_changed"] is False
    assert same["historical_v0313_chronic_negative_reinterpreted"] is False and same["V5_raw_reassessed"] is False
    fresh=pr["fresh_preregistration_requirements"]
    assert fresh["fresh_study_target"] is True and fresh["fresh_seed_families"] is True and fresh["fresh_external_result_root"] is True
    assert fresh["v2_identity_reuse"] is False and fresh["preregistration_simulation_runs"]==0
    assert fresh["pure_synthetic_quantization_regressions_required"] is True and fresh["formal_execution_separate_governed_unit"] is True
    assert pr["selection_gate_status"]=="HOLD_FRESH_LAYERED_PERSISTENT_WRITE_TARGET_REQUIRED"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    assert evidence[evid_id]["status"]=="COMPLETE_LAYERED_PREDEATH_PERSISTENT_WRITE_OBSERVER_SOURCE_REVIEW"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["v2_partial_scientific_read"] is False and evidence[evid_id]["shared_runtime_change"] is False
    assert evidence[evid_id]["v2_target_reuse_authorized"] is False
    assert decisions[dec_id]["status"]=="SOURCE_REVIEW_COMPLETE_LAYERED_PERSISTENT_FIRST_WRITE_FRESH_PREREGISTRATION_AUTHORIZED"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]
def test_layered_persistent_write_integrated_selection_v3_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-QUALIFICATION-V3"
    evid_id=f"EVID-{exp_id}-PREREGISTRATION"
    dec_id=f"DEC-{exp_id}-PREREGISTRATION"
    source="docs/迭代/v0.339_layered_persistent_first_write_integrated_Selection资格预注册.md"
    target_path="studies/d1z_subject_vm_selection_integrated_colocalization_v3/target.json"
    audit_path="studies/d1z_subject_vm_selection_integrated_colocalization_v3/fresh_seed_audit.json"
    target_sha="ef47cf2a6d082080d847df1ad572c0c2c9a42bc308330229ce20cf2ddb0ad25b"
    target_file_sha="6fc41aed4998fd0a58a760f18aac89cabaae4d017b974e2c38965b783795e4e2"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==62 and pr["fresh_seed_count"]==28 and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]=={
        "structure":[90101,90102],
        "world":list(range(90201,90209)),
        "assignment":list(range(90301,90309)),
        "replacement":list(range(90401,90409)),
        "mediation_pair_sample":[90051,90052],
    }
    assert pr["mediation_pair_ordinals"]=={"P1":[7,9],"P2":[0,8]}
    assert pr["mediation_pairs"]=={"P1":[[14,15],[18,19]],"P2":[[0,1],[16,17]]}
    assert pr["panel_ticks"]==256 and pr["primary_arm_count"]==32 and pr["max_neutral_branches_per_H1_arm"]==4
    assert pr["preregistration_simulation_runs"]==0 and pr["synthetic_and_finalization_tests_passed"]==28
    assert pr["shared_runtime_change"] is False and pr["new_neural_capability"] is False
    assert pr["observer_feedback_to_subject"] is False and pr["designer_fitness_or_reward"] is False
    assert pr["scientific_assessor_ast_exact_equal_to_v2"] is True and pr["contract_scientific_functions_ast_exact_equal_to_v2"] is True
    assert pr["run_probe_shared_function_ast_exact_equal_count"]=="37/39" and pr["B0_changed_only_to_first_persistent_write_per_v0338"] is True
    primary=pr["primary_selection_contract"]
    assert primary["ordinary_learning_enabled_both_cells"] is True and primary["all_predeclared_blocks_in_primary_ITT"] is True
    assert primary["mediation_opportunity_primary_censor"] is False and primary["H1_H0_definition_changed_from_v2"] is False
    obs=pr["layered_predeath_observer"]
    assert obs["surface"]=="study-local scoped se.subject_vm.runtime.execute_activation wrapper during H1 source.step only"
    assert obs["bound_source_storage_only"] is True and obs["original_execute_called_once_and_returned_unchanged"] is True
    a=obs["layer_A_batch_accounting"]
    assert a["batch_rows_exact_activation_rows"] is True and a["internal_microstep_feedback_plasticity_batch_allowed"] is False
    assert a["whole_tick_accounting_matches_returned_ordinary_batch"] is True
    b=obs["layer_B_persistent_state"]
    assert b["persistent_write_truth"]=="exact pre/post float32 learned-array bit-pattern mutation"
    assert b["persistent_writer_requires_same_row_batch_positive"] is True
    assert b["persistent_node_changed_count_le_batch_updated_nodes"] is True and b["persistent_edge_changed_count_le_batch_updated_edges"] is True
    assert b["batch_count_equals_persistent_count_required"] is False and b["batch_l1_equals_persistent_l1_required"] is False
    assert b["quantized_nonpersistent_status"]=="QUANTIZED_NONPERSISTENT_UPDATE"
    assert obs["post_step_survivor_recovery_forbidden"] is True and obs["wrapper_restored_before_neutral_steps"] is True
    fw=pr["first_persistent_write_contract"]
    assert fw["owner_ever_written_surface"]=="owner_ever_persistently_written" and fw["generation_min"]==1
    assert fw["quantized_nonpersistent_consumes_first_persistent_write"] is False
    assert fw["same_tick_same_side_first_persistent_writers_all_treated"] is True
    assert fw["write_then_death_status"]=="CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE"
    assert fw["survivor_subsetting"] is False and fw["later_event_search_after_censor"] is False
    same=pr["unchanged_science"]
    assert same["branch_boundary"]=="END_OF_FIRST_PERSISTENT_WRITE_WORLD_TICK_AFTER_SETTLEMENT"
    assert same["B2_B4_changed"] is False and same["phase_correct_preintent_changed"] is False and same["structure_oriented_M_changed"] is False
    assert same["primary_all_block_ITT"] is True and same["historical_v0313_chronic_negative_reinterpreted"] is False
    execution=pr["execution_contract"]
    assert execution["max_workers_allowed"]==[0,16] and execution["partial_resume_or_rerun"] is False
    assert execution["runner_assesses_science"] is False and execution["independent_raw_only_assessment"] is True and execution["single_use_assessment"] is True
    assert execution["mechanical_completeness_before_assessment"]=={"final_arms":32,"observation_reports":32,"arm_manifests":32,"partials":0}
    assert pr["result_root"].endswith("subject_vm_selection_integrated_colocalization_v3") and pr["result_root_absent_at_preregistration"] is True
    assert pr["future_runner_log_dir"]=="/tmp/subjectevolution_v0340_execution" and pr["future_runner_log_dir_absent_at_preregistration"] is True
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==62
    assert target["panel"]["primary_arm_count"]==32 and target["mediation_pairs_by_panel"]=={"P1":[[14,15],[18,19]],"P2":[[0,1],[16,17]]}
    assert target["mechanical_preflight"]["preregistration_simulation_runs"]==0 and target["mechanical_preflight"]["synthetic_and_finalization_tests_passed"]==28
    assert target["mechanical_preflight"]["B0_changed_only_to_first_persistent_write_per_v0338"] is True
    for item in target["source_identity"]:
        path=ROOT/item["path"]
        _assert_frozen_source_identity(item)
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    audit=_json(audit_path)
    assert audit["audit_head"]=="4c530d90e44b34e9e3b8b733a607504d08908644"
    assert len(audit["candidate_seeds"])==28 and len(set(audit["candidate_seeds"]))==28
    assert audit["collisions"]==[] and audit["all_candidate_seeds_unused"] is True
    assert audit["halted_v1_identity_family_reuse_forbidden"] is True and audit["halted_v2_identity_family_reuse_forbidden"] is True
    assert evidence[evid_id]["status"]=="FROZEN_LAYERED_PREDEATH_PERSISTENT_FIRST_WRITE_FRESH_TARGET_NO_EXECUTION"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["target_identity"]==target_sha and evidence[evid_id]["source_identity_count"]==62
    assert decisions[dec_id]["status"]=="PREREGISTRATION_COMPLETE_LAYERED_PERSISTENT_FIRST_WRITE_EXECUTION_SEPARATE_UNIT"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]
def test_layered_persistent_write_integrated_selection_v3_panel_remains_frozen_valid_non_support_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-QUALIFICATION-V3"
    evid_id=f"EVID-{exp_id}-PANEL"
    dec_id=f"DEC-{exp_id}-PANEL"
    source="docs/迭代/v0.340_layered_persistent_write_integrated_Selection资格结果.md"
    result_doc="docs/results/SUBJECT_NN_SELECTION_INTEGRATED_COLOCALIZATION_V3_NOT_QUALIFIED.md"
    next_p0="INTEGRATED_SELECTION_VALID_NON_SUPPORT_SOURCE_FIRST_REVIEW"
    exp=experiments[exp_id]; pr=exp["protocol"]; r=pr["execution_result"]
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_NOT_QUALIFIED_VALID_INTEGRATED_PANEL_ZERO_IDENTIFIED_PAIRS_SOURCE_REVIEW_REQUIRED"
    assert exp["evidence_class"]=="DEVELOPMENT_PROBE" and exp["new_mechanism"] is False
    assert r["status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE" and r["source_commit"]=="e87767c3cfc8775e6a62430ea6c7c1f93e72444b"
    assert r["source_branch"]=="evolve-subject/selection-integrated-v3"
    assert r["target_identity"]=="ef47cf2a6d082080d847df1ad572c0c2c9a42bc308330229ce20cf2ddb0ad25b"
    assert r["target_file_sha256"]=="6fc41aed4998fd0a58a760f18aac89cabaae4d017b974e2c38965b783795e4e2"
    assert r["requested_max_workers"]==r["resolved_max_workers"]==16 and r["runner_rc"]==0
    assert r["final_arm_artifact_count"]==32 and r["partial_arm_count"]==0
    assert r["final_raw_report_count"]==32 and r["final_arm_manifest_count"]==32
    assert r["independent_assessor_invoked"] is True and r["independent_assessment_runs"]==1 and r["assessor_rc"]==0
    assert r["panel_status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE" and r["repeatable_across_fresh_structure_panels"] is False
    assert r["selection_qualification"] is False and r["identified_pair_count"]==0
    assert r["invalid_block_count"]==0 and r["invalid_branch_count"]==0 and r["P1_supported"] is False and r["P2_supported"] is False
    g=r["sampled_pair_gate_summary"]
    assert g["P1_14_15"]["primary_C_H1_recurrence"] is False and g["P1_14_15"]["identity_heredity_contribution"] is True and g["P1_14_15"]["exact_persistent_write_colocalization"] is True
    assert g["P1_14_15"]["cohort_A_C_H1"]==0.25 and g["P1_14_15"]["cohort_B_C_H1"]==-0.25
    assert g["P1_14_15"]["A_branch_evaluable"]==3 and g["P1_14_15"]["B_branch_evaluable"]==2
    assert g["P1_14_15"]["A_branch_identified"]==1 and g["P1_14_15"]["B_branch_identified"]==1
    assert g["P1_18_19"]["primary_C_H1_recurrence"] is True and g["P1_18_19"]["identity_heredity_contribution"] is False and g["P1_18_19"]["exact_persistent_write_colocalization"] is False
    assert g["P1_18_19"]["cohort_A_C_H1"]==-0.75 and g["P1_18_19"]["cohort_B_C_H1"]==-0.25
    assert g["P1_18_19"]["cohort_B_DeltaH"]==0.0
    assert g["P2_0_1"]["primary_C_H1_recurrence"] is False and g["P2_16_17"]["primary_C_H1_recurrence"] is False
    assert r["selected_side_branch_record_count"]==64 and r["branch_complete_count"]==5
    assert r["no_generation1_first_persistent_write_opportunity_count"]==59
    assert r["selected_side_branch_status_counts"]=={"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY":59,"BRANCH_COMPLETE_ASSESSMENT_NOT_RUN":5}
    assert r["anchor_tick_min"]==33 and r["anchor_tick_max"]==108
    assert r["all_complete_branches_panel_pair_side"]=="P1 pair (14,15) structure side 14"
    assert r["panel_canonical_sha256"]=="9a5dc7a5e04c408e42850c33925b682476f5b842afd0040a90daa98856d88f88"
    assert r["panel_file_sha256"]=="7fbb0b4b1e64716e329eb17524c594ccfb3b7e98ae1752aecc60656f1bc0b01f"
    assert r["artifact_manifest_canonical_sha256"]=="3898f498284616c6d0ad3c9516dd402bd22551c0de5d3be126e7b5c92a60f879"
    assert r["artifact_manifest_file_sha256"]=="2f79b37ca03ad4e426c9095ba98ea10e9b00730c8a53f9ad232520dc7577befe"
    assert r["controller_stdout_sha256"]=="c87f73cc5e9103731a50e70f7132a4740db7e8ee539daa54a906d563affc204a"
    assert r["controller_stderr_sha256"]==r["assessor_stderr_sha256"]=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert r["assessor_stdout_sha256"]=="98f51a906b0b7964cb7468a8ea3ebaccb28dadf5861a5249bbac7d344fcf0bc6"
    assert r["all_predeclared_blocks_used"] is True and r["mediation_opportunity_primary_censor"] is False
    assert r["observer_feedback_to_subject"] is False and r["designer_fitness_or_reward"] is False and r["catalytic_qualification"] is False
    assert r["quantized_nonpersistent_full_panel_rate_reconstructable"] is False
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False and r["horizon_extension_authorized"] is False
    assert r["rescue_seed_authorized"] is False and r["pair_replacement_authorized"] is False
    assert r["scientific_verdict"]=="VALID_INTEGRATED_SELECTION_NOT_QUALIFIED_ZERO_IDENTIFIED_PAIRS" and r["next_p0"]==next_p0
    assert pr["selection_gate_status"]=="HOLD_NOT_QUALIFIED_VALID_INTEGRATED_PANEL_SOURCE_REVIEW_REQUIRED"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    assert evidence[evid_id]["status"]=="VALID_PANEL_NOT_QUALIFIED_ZERO_IDENTIFIED_PAIRS"
    assert evidence[evid_id]["simulation_runs"]==32 and evidence[evid_id]["complete_final_arm_artifacts"]==32 and evidence[evid_id]["partial_arm_artifacts"]==0
    assert evidence[evid_id]["independent_assessment_runs"]==1 and evidence[evid_id]["invalid_block_count"]==0 and evidence[evid_id]["invalid_branch_count"]==0
    assert evidence[evid_id]["identified_pair_count"]==0 and evidence[evid_id]["selection_qualification"] is False and evidence[evid_id]["catalytic_qualification"] is False
    assert source in evidence[evid_id]["artifacts"] and result_doc in evidence[evid_id]["artifacts"]
    assert decisions[dec_id]["status"]=="VALID_INTEGRATED_SELECTION_PANEL_NOT_QUALIFIED_SOURCE_REVIEW_REQUIRED"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]


def test_structural_learning_affordance_source_review_remains_frozen_parent_and_mechanism_hold() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-STRUCTURAL-LEARNABILITY-AFFORDANCE-REVIEW"
    evid_id=f"EVID-{exp_id}"
    dec_id=f"DEC-{exp_id}"
    source="docs/迭代/v0.341_integrated_Selection_valid_non_support_structural_learnability_source-first审查.md"
    next_p0="PREREGISTER_FRESH_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_DIAGNOSTIC"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert exp["type"]=="CONTRACT_AUDIT" and exp["evidence_class"]=="CONTRACT_REVIEW" and exp["new_mechanism"] is False
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_STATIC_LEARNING_AFFORDANCE_REACQUISITION_DIAGNOSTIC_PREREGISTRATION_ALLOWED_MECHANISM_HOLD"
    assert pr["simulation_runs_authorized"]==0 and pr["v3_scientific_verdict_reassessment_authorized"] is False
    assert pr["v3_postassessment_descriptive_diagnostics"] is True and pr["shared_runtime_change"] is False and pr["new_runtime_mechanism_authorized"] is False
    v3=pr["v3_frozen_boundary"]
    assert v3["target_identity"]=="ef47cf2a6d082080d847df1ad572c0c2c9a42bc308330229ce20cf2ddb0ad25b"
    assert v3["panel_canonical_sha256"]=="9a5dc7a5e04c408e42850c33925b682476f5b842afd0040a90daa98856d88f88"
    assert v3["panel_status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE" and v3["invalid_block_count"]==0 and v3["invalid_branch_count"]==0
    assert v3["selected_side_branch_record_count"]==64 and v3["branch_complete_count"]==5 and v3["no_generation1_first_persistent_write_opportunity_count"]==59
    assert v3["rerun_or_rescue_authorized"] is False
    allp=pr["descriptive_all_pair_boundary"]
    assert allp["scientific_gate_reassessment"] is False
    assert allp["P1"]=={"pair_count":12,"primary_recurrence_count":5,"heredity_contribution_count":4,"primary_and_heredity_count":3}
    assert allp["P2"]=={"pair_count":12,"primary_recurrence_count":2,"heredity_contribution_count":0,"primary_and_heredity_count":0}
    assert allp["total"]=={"pair_count":24,"primary_recurrence_count":7,"heredity_contribution_count":4,"primary_and_heredity_count":3,"both_cohort_C_H1_nonzero_count":9}
    gl=pr["global_learning_boundary"]
    assert gl["H1_arm_count"]==16 and gl["all_H1_cumulative_updated_targets_positive"] is True and gl["H1_cumulative_updated_targets_total"]==14399
    sem=pr["source_semantics"]
    assert sem["feedback_plasticity_enabled"] is True and sem["modulation_readout_schema"]=="fact-causal-node-gated-readout-v1"
    assert sem["eligibility_source_schema"]=="local-activity-v1" and sem["inherit_structure_on_birth"] is True
    assert sem["newborn_acquired_learned_delta_reset"] is True and sem["newborn_dynamic_eligibility_reset"] is True
    assert sem["natural_config_topology_evolution_enabled"] is False and sem["natural_config_feedback_ingress_evolution_enabled"] is False and sem["natural_config_feedback_plasticity_evolution_enabled"] is False
    assert sem["subject_vm_policy_potentials_add_to_genetic_logits"] is True
    aff=pr["static_learning_affordance_contract"]
    assert aff["observer_only"] is True and aff["outcome_independent"] is True and aff["enters_subject_or_world"] is False and aff["positive_fitness_sign_assumed"] is False
    assert aff["STATIC_WRITE_AFFORDANCE"]=="FACT_CAUSAL_MODULATION_POTENTIAL && LOCAL_ELIGIBILITY_POTENTIAL"
    assert aff["STATIC_POLICY_LEARNING_AFFORDANCE"]=="STATIC_WRITE_AFFORDANCE && POLICY_OUTPUT_POTENTIAL"
    assert aff["necessary_not_sufficient"] is True and aff["realized_write_or_fitness_not_used"] is True
    audit=pr["v3_static_audit"]
    assert audit["P1"]["structure_seed"]==90101 and audit["P1"]["policy_output_potential_count"]==20
    assert audit["P1"]["static_write_affordance_count"]==4 and audit["P1"]["static_policy_learning_affordance_count"]==3
    assert audit["P1"]["static_write_rows"]==[0,9,14,16] and audit["P1"]["static_policy_learning_rows"]==[9,14,16]
    assert audit["P2"]["structure_seed"]==90102 and audit["P2"]["policy_output_potential_count"]==16
    assert audit["P2"]["static_write_affordance_count"]==3 and audit["P2"]["static_policy_learning_affordance_count"]==3
    assert audit["P2"]["static_write_rows"]==[6,16,21] and audit["P2"]["static_policy_learning_rows"]==[6,16,21]
    assert audit["formal_complete_branch_structure_side"]=="P1:14 only" and audit["P2_side16_static_positive_but_realized_complete_branch_count"]==0
    cv=pr["candidate_verdicts"]
    assert cv["C0_RERUN_V3_MORE_WORLD_LONGER_T_OR_REPLACE_PAIRS"].startswith("REJECTED")
    assert cv["C1_PRIMARY_CENSOR_BY_REALIZED_WRITE_OPPORTUNITY"].startswith("REJECTED")
    assert cv["C2_STATIC_LEARNABILITY_AS_POSITIVE_FITNESS_VALUE"].startswith("REJECTED")
    assert cv["C3_FORCE_EVERY_RANDOM_FOUNDER_TO_BE_LEARNABLE"].startswith("REJECTED")
    assert cv["C4_CORRELATED_PLASTICITY_MOTIF_BLOCK_MUTATION"]=="HYPOTHESIS_ONLY_MECHANISM_ADMISSION_NOT_MET"
    assert cv["C5_DE_NOVO_MUTATION_ENRICHMENT"]=="REJECTED_LEVEL6_SKIP"
    assert cv["C6_DIRECT_SELECTION_QUALIFICATION_WITH_STATIC_AFFORDANCE_SAMPLE_CENSOR"].startswith("HOLD")
    assert cv["C7_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_DIAGNOSTIC"]=="ADMITTED_NEXT_DESIGN_FAMILY"
    gate=pr["correlated_mutation_mechanism_gate"]
    assert gate["proposal_id"]=="MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION" and gate["status"]=="HYPOTHESIS_ONLY"
    assert gate["existing_mechanisms_inadequate"] is False and gate["implementation_authorized"] is False
    future=pr["future_diagnostic_contract"]
    assert future["result_blind_static_classifier_frozen_before_simulation"] is True and future["controlled_standing_variation_static_positive_fixture"] is True
    assert future["fixture_is_positive_fitness_trait"] is False and future["exact_structure_inheritance_required"] is True and future["acquired_learned_state_inheritance_forbidden"] is True
    assert future["mutation_evolution_enabled"] is False and future["primary_endpoint"].startswith("generation>=1 stable owner exact persistent learned-array write")
    assert future["layered_predeath_persistent_write_observer_reused"] is True and future["quantized_nonpersistent_is_not_write"] is True
    assert future["B2_B4_reproduction_mediation_required"] is False and future["multiple_disjoint_fresh_cohorts_required"] is True
    assert future["historical_5_of_64_rate_used_for_threshold"] is False and future["max_workers_allowed"]==[0,16] and future["formal_execution_separate_governed_unit"] is True
    assert pr["selection_gate_status"]=="HOLD_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_PREREQUISITE"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    assert evidence[evid_id]["status"]=="COMPLETE_STRUCTURAL_LEARNING_AFFORDANCE_SOURCE_REVIEW_MECHANISM_HOLD"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["v3_scientific_reassessment"] is False and evidence[evid_id]["shared_runtime_change"] is False
    assert evidence[evid_id]["v3_static_policy_learning_affordance_counts"]=={"P1":"3/24","P2":"3/24"} and evidence[evid_id]["v3_H1_updated_targets_total"]==14399
    assert evidence[evid_id]["correlated_mutation_implementation_authorized"] is False
    assert decisions[dec_id]["status"]=="SOURCE_REVIEW_COMPLETE_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_DIAGNOSTIC_PREREGISTRATION_AUTHORIZED_MECHANISM_HOLD"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]
    proposal={x["id"]:x for x in hypotheses["mechanism_proposals"]}["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]
    assert proposal["status"]=="HYPOTHESIS_ONLY" and proposal["mechanism_kind"]=="topology_mutation"
    assert proposal["unexplained_observation_evidence_ids"] and "NOT_ESTABLISHED" in proposal["existing_mechanisms_inadequate_reason"]
    assert exp["source_doc"]==source
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]


def test_generation1_structural_learning_affordance_reacquisition_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-GENERATION1-STRUCTURAL-LEARNING-AFFORDANCE-REACQUISITION-DIAGNOSTIC"
    evid_id=f"EVID-{exp_id}-PREREGISTRATION"
    dec_id=f"DEC-{exp_id}-PREREGISTRATION"
    source="docs/迭代/v0.342_generation1_structural_learning_affordance_reacquisition资格预注册.md"
    target_path="studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/target.json"
    audit_path="studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/fresh_seed_audit.json"
    target_sha="b6efea76e3ec81feaf375b9095e4fe780bf4ab9b3677075ea9eedb619f0b005c"
    target_file_sha="fc2b588708cb277e1d7085b466ef6374be88000d5fb4840ce111093a097402cf"
    panel_sha={"P1":"d36dee2a6dc5c776fd1726071b08506f1636dbf288e4deeee902c70530b2a4b9","P2":"f902c7957fca4a55c47436c71a2a3793ccb1664ef358de90b37efe63a484cb82"}
    next_p0="EXECUTE_FRESH_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_DIAGNOSTIC"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert exp["type"]=="EXPERIMENT" and exp["new_mechanism"] is False
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==27 and pr["fresh_seed_count"]==48 and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]=={"structure_candidates":list(range(130101,130133)),"world":list(range(130201,130217))}
    assert pr["structure_panels"]["P1"]["static_positive_supply"]==37 and pr["structure_panels"]["P1"]["selected_count"]==24
    assert pr["structure_panels"]["P1"]["selected_unique_hashes"]==24 and pr["structure_panels"]["P1"]["panel_sha256"]==panel_sha["P1"]
    assert pr["structure_panels"]["P2"]["static_positive_supply"]==39 and pr["structure_panels"]["P2"]["selected_count"]==24
    assert pr["structure_panels"]["P2"]["selected_unique_hashes"]==24 and pr["structure_panels"]["P2"]["panel_sha256"]==panel_sha["P2"]
    aff=pr["static_affordance"]
    assert aff["schema"]=="static-policy-learning-affordance-v1" and aff["structural_arrays_only"] is True
    assert aff["world_or_fitness_outcome_used"] is False and aff["necessary_not_sufficient"] is True and aff["positive_fitness_trait"] is False
    assert aff["first24_by_candidate_seed_source_row"] is True
    rc=pr["run_contract"]
    assert rc["run_count"]==16 and rc["ticks_per_run"]==256 and rc["initial_entities"]==24 and rc["max_entities"]==64
    assert rc["cohorts"]=={"P1_A":list(range(130201,130205)),"P1_B":list(range(130205,130209)),"P2_A":list(range(130209,130213)),"P2_B":list(range(130213,130217))}
    ep=pr["diagnostic_endpoint"]
    assert ep["generation_min"]==1 and ep["exact_hereditary_structure_identity_required"] is True
    assert ep["panel_recurrence"].startswith("A and B reacquired structure sets have nonempty")
    assert ep["overall_support"].startswith("P1 and P2 panel recurrence") and ep["reacquisition_rate"]=="DESCRIPTIVE_ONLY_NO_HISTORICAL_THRESHOLD"
    life=pr["lifecycle_contract"]
    assert life["exact_structural_inheritance"] is True and life["newborn_acquired_learned_delta_reset"] is True and life["newborn_dynamic_eligibility_reset"] is True
    assert life["mutation_evolution_enabled"] is False and life["zero_birth_run_is_valid_no_opportunity"] is True
    obs=pr["observer_contract"]
    assert obs["V3_core_functions_ast_exact"]=="10/10" and obs["returned_batch_to_cumulative_accounting_exact"] is True
    assert obs["persistent_write_truth_bitwise"] is True and obs["quantized_nonpersistent_is_write"] is False and obs["capture_before_death_release"] is True
    assert obs["observer_feedback_to_subject"] is False and obs["designer_fitness_or_reward"] is False and obs["B2_B4_reproduction_mediation_required"] is False
    mech=pr["mechanical_preflight"]
    assert mech=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":20,"V3_layered_observer_ast_exact_count":"10/10","source_identity_count":27}
    execution=pr["execution_contract"]
    assert execution["max_workers_allowed"]==[0,16] and execution["single_use_result_root"] is True and execution["runner_scientific_assessment"] is False
    assert execution["independent_raw_only_assessment"] is True and execution["single_use_assessment"] is True and execution["resume_or_rerun"] is False
    assert execution["mechanical_completeness_before_assessment"]=={"final_runs":16,"observation_reports":16,"run_manifests":16,"partials":0}
    assert pr["result_root"].endswith("subject_vm_generation1_structural_learning_affordance_reacquisition_v1") and pr["result_root_absent_at_preregistration"] is True
    assert pr["future_runner_log_dir"]=="/tmp/subjectevolution_v0343_execution" and pr["future_runner_log_dir_absent_at_preregistration"] is True
    assert pr["shared_runtime_change"] is False and pr["new_neural_capability"] is False
    assert pr["correlated_mutation_mechanism_authorized"] is False and pr["de_novo_enrichment_authorized"] is False
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==27
    assert target["execution_contract"]["run_count"]==16 and target["panel_contract"]["ticks_per_run"]==256
    assert target["mechanical_preflight"]["preregistration_simulation_runs"]==0 and target["mechanical_preflight"]["synthetic_and_static_tests_passed"]==20
    assert target["structure_panels"]["P1"]["selected_panel_sha256"]==panel_sha["P1"]
    assert target["structure_panels"]["P2"]["selected_panel_sha256"]==panel_sha["P2"]
    for item in target["source_identity"]:
        path=ROOT/item["path"]
        _assert_frozen_source_identity(item)
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    audit=_json(audit_path)
    assert len(audit["candidate_seeds"])==48 and len(set(audit["candidate_seeds"]))==48 and audit["collisions"]==[] and audit["all_candidate_seeds_unused"] is True
    assert evidence[evid_id]["status"]=="FROZEN_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_FRESH_TARGET_NO_EXECUTION"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["target_identity"]==target_sha and evidence[evid_id]["source_identity_count"]==27
    assert evidence[evid_id]["structure_panel_sha256"]==panel_sha and evidence[evid_id]["correlated_mutation_implementation_authorized"] is False
    assert decisions[dec_id]["status"]=="PREREGISTRATION_COMPLETE_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_EXECUTION_SEPARATE_UNIT"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]
    proposal={x["id"]:x for x in hypotheses["mechanism_proposals"]}["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]
    assert proposal["status"]=="HYPOTHESIS_ONLY"
def test_generation1_structural_learning_affordance_reacquisition_panel_remains_frozen_supported_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-GENERATION1-STRUCTURAL-LEARNING-AFFORDANCE-REACQUISITION-DIAGNOSTIC"
    evid_id=f"EVID-{exp_id}-PANEL"; dec_id=f"DEC-{exp_id}-PANEL"
    source="docs/迭代/v0.343_generation1_structural_learning_affordance_reacquisition资格结果.md"
    result_doc="docs/results/SUBJECT_NN_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_SUPPORTED.md"
    next_p0="SELECTION_CAPABILITY_QUALIFIED_STANDING_VARIATION_SOURCE_FIRST_REVIEW"
    exp=experiments[exp_id]; pr=exp["protocol"]; r=pr["execution_result"]
    assert exp["status"]=="COMPLETE_SUPPORTED_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_SELECTION_SOURCE_REVIEW_REQUIRED"
    assert exp["evidence_class"]=="DEVELOPMENT_PROBE" and exp["new_mechanism"] is False
    assert r["source_commit"]=="ec58065618240c73c76e38d9d081021cd0b469d8" and r["source_branch"]=="evolve-subject/selection-integrated-v3"
    assert r["target_identity"]=="b6efea76e3ec81feaf375b9095e4fe780bf4ab9b3677075ea9eedb619f0b005c"
    assert r["target_file_sha256"]=="fc2b588708cb277e1d7085b466ef6374be88000d5fb4840ce111093a097402cf"
    assert r["requested_max_workers"]==r["resolved_max_workers"]==16 and r["runner_rc"]==0
    assert r["final_run_artifact_count"]==16 and r["partial_run_count"]==0 and r["final_raw_report_count"]==16 and r["final_run_manifest_count"]==16
    assert r["nonempty_child_stderr_count"]==0
    assert r["pre_assessment_operator_cli_rejection_count"]==1 and r["pre_assessment_operator_cli_rejection_rc"]==2
    assert r["pre_assessment_artifacts_created"] is False and "--result-root" in r["pre_assessment_operator_error"]
    assert r["independent_assessor_invoked"] is True and r["independent_assessment_runs"]==1 and r["assessor_rc"]==0
    assert r["panel_status"]=="REPEATABLE_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION"
    assert r["repeatable_across_fresh_structure_panels"] is True and r["generation1_structural_learning_affordance_reacquisition_supported"] is True and r["invalid_run_count"]==0
    p1=r["structure_panel_summary"]["P1"]; p2=r["structure_panel_summary"]["P2"]
    assert p1["A_reacquired_structure_count"]==13 and p1["B_reacquired_structure_count"]==13 and p1["recurrent_structure_count"]==13 and p1["supported"] is True
    assert p1["recurrent_structure_indices"]==[0,2,3,4,6,7,8,10,11,14,15,16,20]
    assert p1["A_generation1_persistent_writer_event_count"]==8019 and p1["B_generation1_persistent_writer_event_count"]==7014
    assert p2["A_reacquired_structure_count"]==19 and p2["B_reacquired_structure_count"]==17 and p2["recurrent_structure_count"]==17 and p2["supported"] is True
    assert p2["recurrent_structure_indices"]==[0,3,4,6,7,8,9,10,11,12,14,16,17,20,21,22,23]
    assert p2["A_generation1_persistent_writer_event_count"]==16833 and p2["B_generation1_persistent_writer_event_count"]==13071
    assert r["historical_rate_threshold_applied"] is False and r["static_affordance_positive_fitness_sign_assumed"] is False
    assert r["selection_qualification"] is False and r["correlated_mutation_mechanism_admitted"] is False and r["de_novo_enrichment_qualification"] is False and r["catalytic_qualification"] is False
    assert r["observer_feedback_to_subject"] is False and r["designer_fitness_or_reward"] is False
    assert r["panel_canonical_sha256"]=="f597c37337fb4c94388052c770e92a47ac5d836f6da8e5c4277f6f7f1738edfa"
    assert r["panel_file_sha256"]=="65e292c0715c8dd1baedeb06435b31ea2d686054b56cdf58490cbfdbbcdceb05"
    assert r["artifact_manifest_canonical_sha256"]=="b9588ce7be4c1c9e4d1fc4f80221235d68ca32dff73c4a12f95659539e9738a5"
    assert r["artifact_manifest_file_sha256"]=="ecab06e8df7e3942c019d797211fd28894284225f3ee810e0ebd14c7a1bfe007"
    assert r["controller_stdout_sha256"]=="aaa3540fa0c9409a3104050d39996c025351eb89c139acaf8260244bbdc65567"
    assert r["controller_stderr_sha256"]==r["scientific_assessor_stderr_sha256"]=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert r["pre_assessment_cli_stderr_sha256"]=="104ece4816859691710a164a752bb1a6fdc527363192ddd912abe8b1df9d427f"
    assert r["scientific_assessor_stdout_sha256"]=="f6bcce28817260a1813434eeb2aa5aff7de6127b731106a493a86b13d1374075"
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False and r["world_extension_authorized"] is False and r["donor_replacement_authorized"] is False
    assert r["scientific_verdict"]=="GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_SUPPORTED_SELECTION_NOT_TESTED" and r["next_p0"]==next_p0
    assert pr["selection_gate_status"]=="HOLD_REACQUISITION_PREREQUISITE_SUPPORTED_SOURCE_REVIEW_REQUIRED"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    assert evidence[evid_id]["status"]=="REPEATABLE_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION_SUPPORTED"
    assert evidence[evid_id]["simulation_runs"]==16 and evidence[evid_id]["complete_final_run_artifacts"]==16 and evidence[evid_id]["partial_run_artifacts"]==0
    assert evidence[evid_id]["independent_assessment_runs"]==1 and evidence[evid_id]["pre_assessment_cli_rejections"]==1 and evidence[evid_id]["invalid_run_count"]==0
    assert evidence[evid_id]["P1_recurrent_structure_count"]==13 and evidence[evid_id]["P2_recurrent_structure_count"]==17
    assert evidence[evid_id]["selection_qualification"] is False and evidence[evid_id]["correlated_mutation_mechanism_admitted"] is False
    assert source in evidence[evid_id]["artifacts"] and result_doc in evidence[evid_id]["artifacts"]
    assert decisions[dec_id]["status"]=="REACQUISITION_PREREQUISITE_SUPPORTED_SELECTION_SOURCE_REVIEW_REQUIRED"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]
    proposal={x["id"]:x for x in hypotheses["mechanism_proposals"]}["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]
    assert proposal["status"]=="HYPOTHESIS_ONLY"
def test_capability_qualified_standing_variation_selection_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-CAPABILITY-QUALIFIED-STANDING-VARIATION-LEVERAGE-REVIEW"
    evid_id=f"EVID-{exp_id}"; dec_id=f"DEC-{exp_id}"
    source="docs/迭代/v0.344_capability_qualified_standing_variation_Selection_source-first审查.md"
    next_p0="PREREGISTER_FRESH_CAPABILITY_QUALIFIED_STANDING_VARIATION_SELECTION_LEVERAGE_DIAGNOSTIC"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert exp_id in experiments and exp["source_doc"]==source
    assert exp["type"]=="CONTRACT_AUDIT" and exp["evidence_class"]=="CONTRACT_REVIEW" and exp["new_mechanism"] is False
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_DIAGNOSTIC_PREREGISTRATION_ALLOWED"
    assert pr["simulation_runs_authorized"]==0 and pr["historical_raw_reassessment_authorized"] is False and pr["shared_runtime_change"] is False and pr["new_runtime_mechanism_authorized"] is False
    b=pr["v0343_boundary"]
    assert b["target_identity"]=="b6efea76e3ec81feaf375b9095e4fe780bf4ab9b3677075ea9eedb619f0b005c"
    assert b["panel_canonical_sha256"]=="f597c37337fb4c94388052c770e92a47ac5d836f6da8e5c4277f6f7f1738edfa"
    assert b["status"]=="REPEATABLE_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION"
    assert b["P1_recurrent_structure_count"]==13 and b["P2_recurrent_structure_count"]==17 and b["invalid_run_count"]==0 and b["selection_qualification"] is False
    cv=pr["candidate_verdicts"]
    assert cv["C0_UPGRADE_V0343_TO_SELECTION"].startswith("REJECTED")
    assert cv["C1_DIRECT_FULL_INTEGRATED_V4_WITH_STATIC_POSITIVE"].startswith("REJECTED")
    assert cv["C2_FRESH_CAPABILITY_QUALIFIED_PRIMARY_ACF_HEREDITY"]=="ADMITTED_NEXT_DESIGN_FAMILY"
    assert cv["C3_REUSE_V0343_DONOR_PANELS"].startswith("REJECTED")
    assert cv["C4_RERUN_ALL_RANDOM_NATURAL_STRUCTURES"].startswith("REJECTED")
    assert cv["C5_SELECT_PAIRS_BY_OBSERVED_FITNESS"].startswith("REJECTED")
    assert cv["C6_STATIC_AFFORDANCE_AS_POSITIVE_FITNESS"].startswith("REJECTED")
    assert cv["C7_ENABLE_MUTATION_OR_CORRELATED_MOTIF"].startswith("REJECTED")
    assert pr["admitted_future_design"]=="CAPABILITY_QUALIFIED_STANDING_VARIATION_SELECTION_LEVERAGE_DIAGNOSTIC"
    sf=pr["static_fixture_contract"]
    assert sf["schema"]=="static-policy-learning-affordance-v1" and sf["fresh_structure_identity_required"] is True
    assert sf["classifier_structural_arrays_only"] is True and sf["world_or_fitness_outcome_used"] is False and sf["positive_fitness_trait"] is False
    primary=pr["primary_selection_contract"]
    assert primary["structure_panels"]==2 and primary["founders_per_panel"]==24 and primary["world_blocks_per_panel"]==4
    assert primary["reciprocal_assignments"] is True and primary["ordinary_learning_enabled_both_cells"] is True
    assert primary["cells"]==["H1_EXACT_PARENT_STRUCTURE_IDENTITY_HEREDITY","H0_STATIC_POSITIVE_FUNCTIONAL_NEUTRAL_REPLACEMENT"]
    assert primary["H0_replacement_donor_from_same_static_positive_panel"] is True and primary["H0_replacement_excludes_parent_structure_identity"] is True
    assert primary["all_predeclared_blocks_in_primary_ITT"] is True and primary["realized_learning_or_reproduction_opportunity_primary_censor"] is False
    assert primary["panel_ticks"]==256 and primary["exact_B0_B4_branch_in_next_diagnostic"] is False
    gate=pr["diagnostic_gate"]
    assert gate["pair_primary_recurrence"].startswith("A/B C_H1") and gate["pair_identity_heredity_contribution"].startswith("A/B DeltaH")
    assert gate["panel_support"].startswith("each independent structure panel") and gate["overall_support"]=="all independent panels supported" and gate["selection_qualification"] is False
    geom=pr["execution_geometry_guidance"]
    assert geom["structure_panels"]==2 and geom["world_blocks_per_panel"]==4 and geom["primary_arm_count"]==32 and geom["panel_ticks"]==256
    assert geom["initial_entities"]==24 and geom["max_entities"]==64 and geom["max_workers_allowed"]==[0,16] and geom["numbers_inherited_for_comparability_not_fit_to_v0343_rates"] is True
    assert pr["correlated_mutation_status"]=="HYPOTHESIS_ONLY_NOT_ADMITTED"
    assert pr["selection_gate_status"]=="HOLD_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_DIAGNOSTIC_PREREGISTRATION_REQUIRED"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    assert evidence[evid_id]["status"]=="COMPLETE_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_SOURCE_REVIEW"
    assert evidence[evid_id]["simulation_runs"]==0 and evidence[evid_id]["historical_raw_reassessment"] is False and evidence[evid_id]["shared_runtime_change"] is False
    assert evidence[evid_id]["selection_qualification"] is False and evidence[evid_id]["correlated_mutation_implementation_authorized"] is False
    assert decisions[dec_id]["status"]=="SOURCE_REVIEW_COMPLETE_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_DIAGNOSTIC_PREREGISTRATION_AUTHORIZED"
    assert decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]
    proposal={x["id"]:x for x in hypotheses["mechanism_proposals"]}["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]
    assert proposal["status"]=="HYPOTHESIS_ONLY"

def test_capability_qualified_primary_selection_leverage_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-CAPABILITY-QUALIFIED-STANDING-VARIATION-LEVERAGE-DIAGNOSTIC"
    evid_id=f"EVID-{exp_id}-PREREGISTRATION"
    dec_id=f"DEC-{exp_id}-PREREGISTRATION"
    source="docs/迭代/v0.345_capability_qualified_standing_variation_Selection_leverage资格预注册.md"
    target_path="studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/target.json"
    target_sha="4981c5b3e9392b3674ce646235b50f6476f7fd3ae586221dbea582a60d787183"
    target_file_sha="1b6bbaf2c0a30f26e869b725e460968bfc1d33040d94dc95648bb3f2bde7de68"
    next_p0="EXECUTE_FRESH_CAPABILITY_QUALIFIED_STANDING_VARIATION_SELECTION_LEVERAGE_DIAGNOSTIC"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert exp_id in experiments
    assert exp["type"]=="EXPERIMENT" and exp["evidence_class"]=="PREREGISTRATION" and exp["new_mechanism"] is False
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==29 and pr["fresh_seed_count"]==56 and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]["structure_candidates"]==list(range(131101,131133))
    assert pr["fresh_seed_groups"]["world"]==list(range(131201,131209))
    assert pr["fresh_seed_groups"]["assignment"]==list(range(131301,131309))
    assert pr["fresh_seed_groups"]["replacement"]==list(range(131401,131409))
    panels=pr["structure_panels"]
    assert panels["P1"]=={"candidate_seed_range":[131101,131116],"static_positive_supply":38,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"155e89da912fe302b28f227949c4039c49f174672c0f784faa8b40cec31c54f2"}
    assert panels["P2"]=={"candidate_seed_range":[131117,131132],"static_positive_supply":34,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"248edf1956c700bafe3b766ba4938ca72052fecb312eb43d6ecdbf94d0e4547b"}
    sf=pr["static_fixture_contract"]
    assert sf["schema"]=="static-policy-learning-affordance-v1" and sf["structural_arrays_only"] is True and sf["world_or_fitness_outcome_used"] is False
    assert sf["positive_fitness_trait"] is False and sf["necessary_not_sufficient"] is True
    primary=pr["primary_selection_contract"]
    assert primary["structure_pair_count"]==12 and primary["panel_count"]==2 and primary["world_blocks_per_panel"]==4
    assert primary["assignments"]==["A","B"] and primary["cells"]==["H1","H0"] and primary["ticks"]==256
    assert primary["ordinary_learning_enabled_both_cells"] is True and primary["H1_exact_parent_structure_identity_heredity"] is True
    assert primary["H0_replacement_donor_from_same_static_positive_panel"] is True and primary["H0_replacement_excludes_parent_structure_identity"] is True
    assert primary["all_predeclared_blocks_in_ITT"] is True and primary["realized_learning_or_reproduction_opportunity_primary_censor"] is False
    sci=pr["scientific_scope"]
    assert sci["selection_qualification_under_test"] is False and sci["exact_B0_B4_branch_included"] is False and sci["v0343_reacquisition_prerequisite"]=="SUPPORTED"
    mech=pr["mechanical_preflight"]
    assert mech=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":22,"source_identity_count":29,"V3_primary_estimand_equivalence_locked":True}
    ex=pr["execution_contract"]
    assert ex["arm_count"]==32 and ex["max_workers_allowed"]==[0,16] and ex["single_use_result_root"] is True
    assert ex["runner_scientific_assessment"] is False and ex["independent_raw_only_assessment"] is True and ex["single_use_assessment"] is True and ex["resume_or_rerun"] is False
    assert ex["mechanical_completeness_before_assessment"]=={"final_arms":32,"observation_reports":32,"arm_manifests":32,"partials":0}
    assert pr["shared_runtime_change"] is False and pr["new_neural_capability"] is False and pr["correlated_mutation_mechanism_authorized"] is False and pr["de_novo_enrichment_authorized"] is False
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==29
    assert target["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":22}
    assert target["frozen_boundaries"]["selection_qualification_under_test"] is False and target["frozen_boundaries"]["exact_B0_B4_branch_included"] is False
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    assert evidence[evid_id]["status"]=="FROZEN_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_FRESH_TARGET_NO_EXECUTION" and evidence[evid_id]["simulation_runs"]==0
    assert evidence[evid_id]["target_identity"]==target_sha and evidence[evid_id]["primary_arm_count"]==32 and evidence[evid_id]["selection_qualification"] is False
    assert decisions[dec_id]["status"]=="PREREGISTRATION_COMPLETE_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_EXECUTION_SEPARATE_UNIT" and decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]

def test_capability_qualified_primary_selection_leverage_result_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-CAPABILITY-QUALIFIED-STANDING-VARIATION-LEVERAGE-DIAGNOSTIC"
    evid_id=f"EVID-{exp_id}-PANEL"; dec_id=f"DEC-{exp_id}-PANEL"
    source="docs/迭代/v0.346_capability_qualified_standing_variation_Selection_leverage资格结果.md"
    result_doc="docs/results/SUBJECT_NN_CAPABILITY_QUALIFIED_SELECTION_LEVERAGE_SUPPORTED.md"
    next_p0="CAPABILITY_QUALIFIED_INTEGRATED_SELECTION_COLOCALIZATION_SOURCE_FIRST_REVIEW"
    exp=experiments[exp_id]; pr=exp["protocol"]; r=pr["execution_result"]
    assert exp_id in experiments and exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_SUPPORTED_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_INTEGRATED_SOURCE_REVIEW_REQUIRED"
    assert r["status"]=="REPEATABLE_CAPABILITY_QUALIFIED_STRUCTURE_SELECTION_LEVERAGE"
    assert r["source_commit"]=="4ba6e1528921b463252d2aea3517262ef9450394" and r["target_identity"]=="4981c5b3e9392b3674ce646235b50f6476f7fd3ae586221dbea582a60d787183"
    assert r["runner_rc"]==0 and r["final_arm_count"]==32 and r["partial_arm_count"]==0 and r["raw_report_count"]==32 and r["arm_manifest_count"]==32 and r["nonempty_child_stderr_count"]==0
    assert r["independent_assessment_runs"]==1 and r["assessor_rc"]==0 and r["invalid_block_count"]==0
    assert r["repeatable_across_fresh_structure_panels"] is True and r["capability_qualified_selection_leverage_supported"] is True and r["selection_qualification"] is False
    assert r["P1"]=={"primary_recurrence_count":3,"identity_heredity_count":2,"identified_pair_count":2,"identified_pairs":[[12,13],[14,15]]}
    assert r["P2"]=={"primary_recurrence_count":3,"identity_heredity_count":2,"identified_pair_count":2,"identified_pairs":[[0,1],[6,7]]}
    assert r["identified_pair_count"]==4 and r["historical_effect_threshold_applied"] is False and r["static_affordance_positive_fitness_sign_assumed"] is False
    assert r["correlated_mutation_mechanism_admitted"] is False and r["de_novo_enrichment_qualification"] is False and r["designer_fitness_or_reward"] is False
    assert r["panel_canonical_sha256"]=="6433e81db9e56e08169e9e1ac8a4e0a5a206a0e0b5eb6e5e302e4247f9c602ba"
    assert r["panel_file_sha256"]=="e3fa4c1e04b516fefc18eecbff35f34a66e0a6e02cbe977a8d818018c71e9356"
    assert r["artifact_manifest_canonical_sha256"]=="787779f97c6a73779b572a12bda2eb740a2b0b94d1746d188d1e9f4430f11fdd"
    assert r["artifact_manifest_file_sha256"]=="c7dd98678f85dde367b3185f510895e27484f4725228e32211e7937a5c3faa20"
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False
    assert r["scientific_verdict"]=="CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_SUPPORTED_INTEGRATED_MEDIATION_NOT_TESTED" and r["next_p0"]==next_p0
    assert evidence[evid_id]["status"]=="REPEATABLE_CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_SUPPORTED"
    assert evidence[evid_id]["simulation_runs"]==32 and evidence[evid_id]["complete_final_arm_artifacts"]==32 and evidence[evid_id]["partial_arm_artifacts"]==0 and evidence[evid_id]["independent_assessment_runs"]==1
    assert evidence[evid_id]["invalid_block_count"]==0 and evidence[evid_id]["identified_pair_count"]==4 and evidence[evid_id]["selection_qualification"] is False
    assert source in evidence[evid_id]["artifacts"] and result_doc in evidence[evid_id]["artifacts"]
    assert decisions[dec_id]["status"]=="CAPABILITY_QUALIFIED_PRIMARY_SELECTION_LEVERAGE_SUPPORTED_INTEGRATED_SOURCE_REVIEW_REQUIRED" and decisions[dec_id]["source_doc"]==source and dec_id in manifest["active_decision_ids"]

def test_capability_qualified_integrated_colocalization_review_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-CAPABILITY-QUALIFIED-INTEGRATED-COLOCALIZATION-REVIEW"
    evid_id=f"EVID-{exp_id}"; dec_id=f"DEC-{exp_id}"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert exp["status"]=="COMPLETE_SOURCE_REVIEW_BALANCED_ALL_PAIR_CAPABILITY_QUALIFIED_INTEGRATED_PREREGISTRATION_ALLOWED"
    assert pr["simulation_runs_authorized"]==0 and pr["historical_raw_reassessment_authorized"] is False
    assert pr["candidate_verdicts"]["C4_BALANCED_ALL_PAIR_DESIGNATED_ARM_MEDIATION"]=="ADMITTED_NEXT_DESIGN_FAMILY"
    assert pr["evidence_boundary"]["v0346_pair_reuse_for_future_selector"] is False
    assert pr["balanced_mediation_schedule"]["side_tasks_total"]==96 and pr["balanced_mediation_schedule"]["no_reassignment_after_no_opportunity"] is True
    assert evidence[evid_id]["status"]=="COMPLETE_BALANCED_ALL_PAIR_CAPABILITY_QUALIFIED_INTEGRATED_SOURCE_REVIEW"
    assert decisions[dec_id]["status"]=="SOURCE_REVIEW_COMPLETE_BALANCED_ALL_PAIR_CAPABILITY_QUALIFIED_INTEGRATED_PREREGISTRATION_AUTHORIZED"
    assert dec_id in manifest["active_decision_ids"]
    proposal={x["id"]:x for x in hypotheses["mechanism_proposals"]}["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]
    assert proposal["status"]=="HYPOTHESIS_ONLY"


def test_balanced_all_pair_capability_qualified_integrated_preregistration_remains_frozen_parent() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    exp_id="SUBJECT-NN-SELECTION-BALANCED-ALL-PAIR-CAPABILITY-QUALIFIED-INTEGRATED-COLOCALIZATION-V1"
    source="docs/迭代/v0.348_balanced_all_pair_capability_qualified_integrated_Selection资格预注册.md"
    target_path="studies/d1z_subject_vm_selection_integrated_capability_qualified_v1/target.json"
    target_sha="c7651b8306cd28b856dc6e8b8cdd487040f136bc097a51129aa32f70f4f333a3"
    target_file_sha="5088ff53c7b535b34add47af23bdf7d148b7af511b120349fb862427598c3e84"
    exp=experiments[exp_id]; pr=exp["protocol"]
    assert pr["target_path"]==target_path and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha and pr["source_identity_count"]==42
    assert pr["fresh_seed_count"]==60 and pr["fresh_seed_collisions"]==0
    assert pr["balanced_mediation_schedule"]["side_tasks_total"]==96 and pr["balanced_mediation_schedule"]["no_reassignment_after_no_opportunity"] is True
    assert pr["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":27,"source_identity_count":42}
    target=_json(target_path)
    assert target["canonical_sha256"]==target_sha and len(target["source_identity"])==42
    assert hashlib.sha256((ROOT/target_path).read_bytes()).hexdigest()==target_file_sha
    evid=evidence[f"EVID-{exp_id}-PREREGISTRATION"]
    assert evid["status"]=="FROZEN_BALANCED_ALL_PAIR_CAPABILITY_QUALIFIED_INTEGRATED_FRESH_TARGET_NO_EXECUTION" and evid["simulation_runs"]==0
    dec=decisions[f"DEC-{exp_id}-PREREGISTRATION"]
    assert dec["status"]=="PREREGISTRATION_COMPLETE_BALANCED_ALL_PAIR_CAPABILITY_QUALIFIED_INTEGRATED_EXECUTION_SEPARATE_UNIT" and dec["source_doc"]==source and dec["id"] in manifest["active_decision_ids"]


def test_balanced_all_pair_integrated_result_is_frozen_valid_non_support() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SELECTION-BALANCED-ALL-PAIR-CAPABILITY-QUALIFIED-INTEGRATED-COLOCALIZATION-V1"
    evid_id=f"EVID-{exp_id}-PANEL"; dec_id=f"DEC-{exp_id}-PANEL"
    source="docs/迭代/v0.349_balanced_all_pair_capability_qualified_integrated_Selection资格结果.md"
    result_doc="docs/results/SUBJECT_NN_BALANCED_CAPABILITY_QUALIFIED_INTEGRATED_SELECTION_NOT_QUALIFIED.md"
    next_p0="BALANCED_ALL_PAIR_INTEGRATED_COLOCALIZATION_MISMATCH_SOURCE_FIRST_REVIEW"
    exp=experiments[exp_id]; pr=exp["protocol"]; r=pr["execution_result"]
    assert exp_id in experiments
    assert exp["source_doc"]==source
    assert exp["status"]=="COMPLETE_VALID_NOT_QUALIFIED_BALANCED_ALL_PAIR_INTEGRATED_ZERO_IDENTIFIED_COLOCALIZATION_SOURCE_REVIEW_REQUIRED"
    assert r["status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE" and r["source_commit"]=="10b23f4c581b457a71f88bef15244c0b29e6f3bf"
    assert r["runner_rc"]==0 and r["final_arm_count"]==32 and r["partial_arm_count"]==0 and r["raw_report_count"]==32 and r["arm_manifest_count"]==32 and r["nonempty_child_stderr_count"]==0
    assert r["independent_assessment_runs"]==1 and r["assessor_rc"]==0 and r["invalid_block_count"]==0 and r["invalid_branch_count"]==0
    assert r["identified_pair_count"]==0 and r["repeatable_across_fresh_structure_panels"] is False and r["selection_qualification"] is False
    ph=r["primary_heredity_summary"]
    assert ph["P1"]["primary_and_heredity_count"]==1 and ph["P1"]["primary_and_heredity_pairs"]==[[2,3]]
    assert ph["P2"]["primary_and_heredity_count"]==1 and ph["P2"]["primary_and_heredity_pairs"]==[[8,9]]
    b=r["balanced_branch_summary"]
    assert b=={"side_task_count":96,"no_generation1_first_persistent_write_opportunity":61,"branch_complete_count":35,"evaluable_no_canonical_intent_divergence":27,"evaluable_no_complete_B0_B4_bridge":7,"complete_B0_B4_identified_branch_count":1,"aligned_integrated_pair_count":0}
    med=r["primary_heredity_pair_mediation"]
    assert med["P1_pair_2_3"]=={"A_evaluable_side_count":0,"B_evaluable_side_count":1,"A_aligned_witnesses":0,"B_aligned_witnesses":0}
    assert med["P2_pair_8_9"]=={"A_evaluable_side_count":0,"B_evaluable_side_count":0,"A_aligned_witnesses":0,"B_aligned_witnesses":0}
    w=r["sole_complete_B0_B4_witness"]
    assert w["panel"]=="P1" and w["cohort"]=="A" and w["pair"]==[8,9] and w["structure_side"]==9 and w["anchor_tick"]==26 and w["C_H1"]==0.0 and w["selection_alignment"] is False
    assert r["panel_canonical_sha256"]=="2fc8c3391263870470b7e3ac54bc51e20c33f0b5706319089984233797c61cc1"
    assert r["panel_file_sha256"]=="d7681e313c3d3e5e59a512225970a794c5ac3353e6981fcbaf3af8fcbf496a14"
    assert r["artifact_manifest_canonical_sha256"]=="a411acde98236333c9766c1bc11e41f551d4d1ac5c0331fe2e431468d4115920"
    assert r["artifact_manifest_file_sha256"]=="2975ea8d0debd1f8326216e0a23efb81da8c2d129bde3a4ab7eb9d918651d7be"
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False and r["pair_reschedule_authorized"] is False
    assert r["scientific_verdict"]=="PRIMARY_EXACT_HEREDITY_LEVERAGE_RECURS_BUT_LEARNING_FITNESS_COLOCALIZATION_NOT_SUPPORTED" and r["next_p0"]==next_p0
    assert pr["selection_gate_status"]=="HOLD_VALID_ALL_PAIR_NON_SUPPORT_COLOCALIZATION_SOURCE_REVIEW_REQUIRED" and pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    ev=evidence[evid_id]
    assert ev["status"]=="VALID_BALANCED_ALL_PAIR_INTEGRATED_NOT_QUALIFIED_ZERO_IDENTIFIED" and ev["simulation_runs"]==32 and ev["complete_final_arm_artifacts"]==32 and ev["partial_arm_artifacts"]==0
    assert ev["invalid_block_count"]==0 and ev["invalid_branch_count"]==0 and ev["identified_pair_count"]==0 and ev["primary_and_heredity_pair_count"]==2
    assert ev["branch_complete_count"]==35 and ev["no_first_persistent_write_opportunity_count"]==61 and ev["complete_B0_B4_branch_count"]==1 and ev["aligned_integrated_pair_count"]==0
    assert source in ev["artifacts"] and result_doc in ev["artifacts"]
    assert decisions[dec_id]["status"]=="VALID_ALL_PAIR_NON_SUPPORT_COLOCALIZATION_MISMATCH_SOURCE_REVIEW_REQUIRED" and decisions[dec_id]["source_doc"]==source
    proposal={x["id"]:x for x in hypotheses["mechanism_proposals"]}["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]
    assert proposal["status"]=="HYPOTHESIS_ONLY"


def test_active_or_incomplete_issue_carries_all_five_competing_explanation_classes() -> None:
    ledger = _json("state/hypothesis_ledger.json")
    manifest = _json("state/governance_manifest.json")
    experiments = _json("state/experiment_registry.json")
    active_id = manifest["active_experiment_id"]
    active_experiment = next(item for item in experiments["experiments"] if item["id"] == active_id)
    active_hypotheses = set(active_experiment.get("discriminates_explanations", []))
    matching = [
        issue for issue in ledger["issues"]
        if active_hypotheses & {item["id"] for item in issue["competing_explanations"]}
    ]
    if active_hypotheses and not str(manifest["active_task"]["status"]).startswith("COMPLETE_"):
        assert len(matching) == 1
        classes = {item["class"] for item in matching[0]["competing_explanations"]}
        assert classes == set(CANONICAL_FAILURE_CLASSES)
    else:
        for issue in matching:
            classes = {item["class"] for item in issue["competing_explanations"]}
            assert classes == set(CANONICAL_FAILURE_CLASSES)


def test_new_mechanisms_remain_gated_while_existing_knowledge_route_is_reused() -> None:
    ledger = _json("state/hypothesis_ledger.json")
    proposals = {item["id"]: item for item in ledger["mechanism_proposals"]}
    assert proposals["MECH-KNOWLEDGE-PROPAGATION-CONTROL"]["status"] == "EXISTING_BASELINE_CONFIRMED_NO_NEW_OWNER"
    assert proposals["MECH-KNOWLEDGE-PROPAGATION-CONTROL"]["unexplained_observation_evidence_ids"]
    assert proposals["MECH-GENERALIZATION-CONTROL"]["status"] == "DEVELOPMENT_SUPPORTED_EXPERIMENT_ONLY_NO_PRODUCTION_PROMOTION"
    assert proposals["MECH-PRED-P1"]["status"] == "DEVELOPMENT_SUPPORTED_FIXED_TOPOLOGY_ONLY"
    assert proposals["MECH-PRED-P1"]["unexplained_observation_evidence_ids"]
    bind = proposals.get("MECH-BIND-G0")
    if bind is not None:
        assert bind["mechanism_kind"] == "route"
        assert bind["unexplained_observation_evidence_ids"]
        assert "TOPO" not in bind["statement"].upper()


def test_second_occurrence_incidents_have_machine_automation_assessment() -> None:
    incidents = _json("state/governance_incidents.json")["incidents"]
    expected = {
        "wrong-baseline",
        "package-naming",
        "patch-replay",
        "stale-target",
        "missing-max-workers",
        "result-in-repo",
        "formal-development-confusion",
        "handoff-purpose-loss",
    }
    assert expected.issubset({item["error_class"] for item in incidents})
    for item in incidents:
        if item["occurrences_at_least"] >= 2:
            assert item["automation"]["status"] in {"IMPLEMENTED", "EVALUATED_INFEASIBLE"}


def test_alignment_authority_and_active_decisions_are_machine_resolved() -> None:
    manifest = _json("state/governance_manifest.json")
    alignment = manifest["alignment_authority"]
    assert alignment["always_read"] == ["docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md"]
    line_key = manifest["active_research_line"].split("-", 1)[0]
    assert alignment["active_read"] == alignment["research_line_map"][line_key]
    for relative in [*alignment["always_read"], *alignment["active_read"]]:
        assert relative in manifest["authority_order"]
        assert (ROOT / relative).is_file()

    decisions = {item["id"]: item for item in _json("state/decision_ledger.json")["decisions"]}
    selected = set(manifest["active_decision_ids"])
    assert "DEC-NEXT-CONTROL-ORDER" not in selected
    assert "DEC-KNOW-TO-GEN-SEQUENCE" not in selected
    assert decisions["DEC-NEXT-CONTROL-ORDER"]["status"].startswith("SUPERSEDED")
    assert decisions["DEC-KNOW-TO-GEN-SEQUENCE"]["status"].startswith("SUPERSEDED")


def test_delivery_name_rejects_duplicate_style_suffix() -> None:
    assert delivery_name_error(Path("SubjectEvolution_v0193_full(1).zip")) is not None
    assert delivery_name_error(Path("SubjectEvolution_v0193_full.zip")) is None


def test_handoff_validator_requires_state_and_stage_purpose(tmp_path: Path) -> None:
    state = load_state(ROOT)
    bad = tmp_path / "bad.md"
    bad.write_text("# handoff\nSG-57\n", encoding="utf-8")
    assert validate_handoff_text(ROOT, bad, state)

    manifest = state["state/governance_manifest.json"]
    experiments = {item["id"]: item for item in state["state/experiment_registry.json"]["experiments"]}
    required = [
        "# handoff",
        "state/governance_manifest.json",
        "state/capability_registry.json",
        "state/experiment_registry.json",
        "state/hypothesis_ledger.json",
        "state/decision_ledger.json",
        "state/evidence_ledger.json",
        *manifest["handoff_required_tokens"],
        *manifest["alignment_authority"]["always_read"],
        *manifest["alignment_authority"]["active_read"],
        experiments[manifest["active_experiment_id"]]["source_doc"],
    ]
    good = tmp_path / "good.md"
    good.write_text("\n".join(required), encoding="utf-8")
    assert validate_handoff_text(ROOT, good, state) == []



def test_active_normative_authority_is_chinese_first() -> None:
    manifest = _json("state/governance_manifest.json")
    language = manifest["language_authority"]
    assert language["normative_language"] == "zh-CN"
    assert set(language["required_scopes"]) == {
        "alignment_authority.always_read",
        "alignment_authority.active_read",
        "active_experiment.source_doc",
    }
    experiments = {item["id"]: item for item in _json("state/experiment_registry.json")["experiments"]}
    active_source = experiments[manifest["active_experiment_id"]]["source_doc"]
    paths = [
        *manifest["alignment_authority"]["always_read"],
        *manifest["alignment_authority"]["active_read"],
        active_source,
    ]
    minimum = int(language["minimum_han_characters"])
    for relative in paths:
        text = (ROOT / relative).read_text(encoding="utf-8")
        han_count = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
        assert han_count >= minimum, (relative, han_count, minimum)


def test_governance_check_passes_on_repository_authority() -> None:
    report = governance_check(ROOT)
    assert report["status"] == "ok", report["errors"]
    assert set(report["checks"]) == {f"G{index:03d}" for index in range(1, 16)}


def test_external_evidence_artifact_is_checksum_bound_reference_not_live_dependency(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    external_root = tmp_path / "external-results"
    missing_report = external_root / "historical" / "report.json"
    evidence = {
        "artifacts": [str(missing_report)],
        "result_root": str(external_root),
        "report_sha256": "a" * 64,
    }
    assert _evidence_artifact_errors(project, "EVID-EXTERNAL", evidence) == []

    no_checksum = dict(evidence)
    no_checksum.pop("report_sha256")
    assert any(
        "checksum-bound evidence metadata" in error
        for error in _evidence_artifact_errors(project, "EVID-EXTERNAL", no_checksum)
    )

    legacy_record = dict(evidence)
    legacy_record["report_sha256"] = "b" * 61
    legacy_record["external_artifact_identity_status"] = (
        "LEGACY_RECORDED_CHECKSUM_UNVERIFIABLE"
    )
    assert _evidence_artifact_errors(project, "EVID-PRED-OA0-DEVELOPMENT", legacy_record) == []
    assert any(
        "checksum-bound evidence metadata" in error
        for error in _evidence_artifact_errors(project, "EVID-NEW", legacy_record)
    )

    outside_root = dict(evidence, artifacts=[str(tmp_path / "other" / "report.json")])
    assert any(
        "outside result_root" in error
        for error in _evidence_artifact_errors(project, "EVID-EXTERNAL", outside_root)
    )


def test_repository_relative_evidence_artifact_still_must_exist(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    evidence = {"artifacts": ["docs/results/frozen.md"]}
    errors = _evidence_artifact_errors(project, "EVID-LOCAL", evidence)
    assert errors == ["G006 EVID-LOCAL: missing artifact docs/results/frozen.md"]

    target = project / "docs/results/frozen.md"
    target.parent.mkdir(parents=True)
    target.write_text("frozen evidence\n", encoding="utf-8")
    assert _evidence_artifact_errors(project, "EVID-LOCAL", evidence) == []


def test_replay_summary_is_concise_and_json_remains_available(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    dry_payload = {
        "dry_run": True,
        "current_main_head": "14dd8e3123456789",
        "planned_final_head": "1e0556aabcdef012",
        "steps": [
            {
                "archive": "/tmp/SubjectEvolution_14dd8e3_to_1e0556a_exact_patch_replay_v1.zip",
                "baseline": "14dd8e3123456789",
                "promotion_head": "1e0556aabcdef012",
            }
        ],
    }
    monkeypatch.setattr(workspace_cmd, "find_project_root", lambda _: ROOT)
    monkeypatch.setattr(workspace_cmd, "replay_patch_chain", lambda *args, **kwargs: dry_payload)
    workspace_cmd.main(["patch", "replay", "--project", ".", "--dry-run"])
    assert capsys.readouterr().out == (
        "DRY-RUN OK: 14dd8e3 -> 1e0556a via 1 package(s)\n"
        "  14dd8e3 -> 1e0556a  SubjectEvolution_14dd8e3_to_1e0556a_exact_patch_replay_v1.zip\n"
    )

    actual_payload = {
        "dry_run": False,
        "initial_main_head": "14dd8e3123456789",
        "final_main_head": "1e0556aabcdef012",
        "steps": [{}],
        "passed": True,
    }
    monkeypatch.setattr(workspace_cmd, "replay_patch_chain", lambda *args, **kwargs: actual_payload)
    workspace_cmd.main(["patch", "replay", "--project", "."])
    assert capsys.readouterr().out == "OK: exact replay 14dd8e3 -> 1e0556a via 1 package(s)\n"

    workspace_cmd.main(["patch", "replay", "--project", ".", "--json"])
    parsed = json.loads(capsys.readouterr().out)
    assert parsed == actual_payload


def test_v0350_credit_source_mismatch_review_is_frozen_and_mechanism_safe() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments = _json("state/experiment_registry.json")
    evidence = _json("state/evidence_ledger.json")
    decisions = _json("state/decision_ledger.json")
    hypotheses = _json("state/hypothesis_ledger.json")

    active = "SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-MISMATCH-CREDIT-REVIEW"
    source = "docs/迭代/v0.350_integrated_Selection_colocalization_mismatch_credit_source-first审查.md"
    evid = "EVID-SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-MISMATCH-CREDIT-REVIEW"
    dec = "DEC-SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-MISMATCH-CREDIT-REVIEW"
    next_p0 = "PREREGISTER_SAMPLED_POLICY_CAUSAL_ELIGIBILITY_SELECTION_WRITE_COLOCALIZATION_DIAGNOSTIC"

    exp = next(item for item in experiments["experiments"] if item["id"] == active)
    assert exp["type"] == "CONTRACT_AUDIT"
    assert exp["new_mechanism"] is False
    assert exp["source_doc"] == source
    assert exp["protocol"]["simulation_runs_authorized"] == 0
    assert exp["protocol"]["historical_raw_reassessment_authorized"] is False
    assert exp["protocol"]["shared_runtime_change"] is False
    assert exp["protocol"]["new_runtime_mechanism_authorized"] is False
    assert exp["protocol"]["frozen_parent_boundary"]["v0349_valid_panel"] is True
    assert exp["protocol"]["frozen_parent_boundary"]["v0349_rerun_or_reassessment"] is False
    assert exp["protocol"]["frozen_parent_boundary"]["completed_branch_count"] == 35
    assert exp["protocol"]["frozen_parent_boundary"]["behaviorally_inert_completed_branch_count"] == 27
    credit = exp["protocol"]["credit_source_diagnosis"]
    assert credit["current_eligibility_source"] == "local-activity-v1"
    assert credit["current_policy_decision_eligibility"] == "disabled"
    assert credit["failure_mode"].startswith("role-neutral local activity carriers")
    assert credit["static_reachability_status"] == "DIAGNOSTIC_NECESSARY_NOT_SUFFICIENT"
    assert credit["sampled_policy_owner_existing"] is True
    assert credit["sampled_policy_policy_schema"] == "sampled-categorical-causal-ancestry-score-v1"
    assert credit["sampled_policy_feedback_source_schema"] == "sampled-policy-decision-v1"
    verdicts = exp["protocol"]["candidate_verdicts"]
    assert verdicts["C3_EXISTING_SAMPLED_POLICY_CAUSAL_ANCESTRY_ELIGIBILITY"] == "ADMITTED_NEXT_FAILURE_DISCRIMINATION_DESIGN"
    assert verdicts["C1_STATIC_REACHABILITY_PRODUCTION_SELECTOR"].startswith("REJECTED")
    assert verdicts["C2_LONGER_LOCAL_ELIGIBILITY_WINDOW"].startswith("REJECTED")
    assert verdicts["C6_CORRELATED_PLASTICITY_MOTIF_MUTATION"] == "HYPOTHESIS_ONLY_NOT_ADMITTED"
    future = exp["protocol"]["admitted_future_design"]
    assert future["sampled_policy_eligibility_enabled"] is True
    assert future["ordinary_feedback_plasticity_unchanged"] is True
    assert future["neutral_branch_created"] is False
    assert future["selection_qualification_if_supported"] is False
    assert future["full_exact_branch_followup_only_if_supported"] is True
    assert exp["protocol"]["selection_gate_status"].startswith("HOLD_")
    assert exp["protocol"]["catalytic_screening_status"] == "HOLD_SELECTION_GATE_OPEN"
    assert exp["protocol"]["next_p0"] == next_p0

    ev = next(item for item in evidence["evidence"] if item["id"] == evid)
    assert ev["simulation_runs"] == 0
    assert ev["existing_sampled_policy_causal_eligibility"] is True
    assert ev["new_mechanism"] is False
    assert ev["full_integrated_branch_rerun_admitted"] is False
    assert ev["correlated_mutation_implementation_authorized"] is False
    assert ev["selection_qualification"] is False

    de = next(item for item in decisions["decisions"] if item["id"] == dec)
    assert de["source_doc"] == source
    assert de["next_p0"] == next_p0

    proposal = next(item for item in hypotheses["mechanism_proposals"] if item["id"] == "MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION")
    assert proposal["status"] == "HYPOTHESIS_ONLY"


def test_v0351_sampled_policy_write_colocalization_preregistration_is_frozen_history() -> None:
    experiments_doc = _json("state/experiment_registry.json")
    evidence_doc = _json("state/evidence_ledger.json")
    decisions_doc = _json("state/decision_ledger.json")
    exp_id = "SUBJECT-NN-SAMPLED-POLICY-CAUSAL-ELIGIBILITY-SELECTION-WRITE-COLOCALIZATION-DIAGNOSTIC"
    evid_id = f"EVID-{exp_id}-PREREGISTRATION"
    dec_id = f"DEC-{exp_id}-PREREGISTRATION"
    target_rel = "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/target.json"
    target_sha = "8a49349357f5a7bd1881159f657e3c6b8875b33b5dcbd20ee7c0dd7e103accf4"
    target_file_sha = "925de86f25ff0327e14354091184a6da194acce20077572b3022b2d132840db6"
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    exp = experiments[exp_id]; pr = exp["protocol"]
    assert pr["target_path"] == target_rel and pr["target_identity"] == target_sha and pr["target_file_sha256"] == target_file_sha
    assert pr["source_identity_count"] == 35 and pr["fresh_seed_count"] == 72 and pr["fresh_seed_collisions"] == 0
    assert pr["structure_panels"]["P1"]["panel_sha256"] == "b3846a340d56d141ca105e56f4176615f2eb2971aa11e2de62874473b8d6350f"
    assert pr["structure_panels"]["P2"]["panel_sha256"] == "78cb18c92f2d93d835c58b85bbad4ae701f25b808526d6de473514c0864fc497"
    assert pr["mechanical_preflight"] == {"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":28,"source_identity_count":35,"shared_runtime_change":False}
    assert pr["credit_source_contract"]["policy_decision_schema"] == "sampled-categorical-causal-ancestry-score-v1"
    assert pr["credit_source_contract"]["feedback_plasticity_eligibility_source_schema"] == "sampled-policy-decision-v1"
    assert pr["persistent_write_observer_contract"]["persistent_write_truth"] == "exact float32 learned-array bit-pattern mutation"
    assert pr["exact_B0_B4_branch_included"] is False and pr["sampled_policy_credit_superiority_assumed"] is False
    target_path = ROOT / target_rel; target = json.loads(target_path.read_text(encoding="utf-8"))
    assert target["canonical_sha256"] == target_sha and hashlib.sha256(target_path.read_bytes()).hexdigest() == target_file_sha
    assert len(target["source_identity"]) == 35
    for item in target["source_identity"]:
        _assert_frozen_source_identity(item)
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}[evid_id]
    assert evidence["status"] == "FROZEN_SAMPLED_POLICY_WRITE_COLOCALIZATION_FRESH_TARGET_NO_EXECUTION" and evidence["simulation_runs"] == 0
    decision = {item["id"]: item for item in decisions_doc["decisions"]}[dec_id]
    assert decision["status"] == "PREREGISTRATION_COMPLETE_SAMPLED_POLICY_WRITE_COLOCALIZATION_EXECUTION_SEPARATE_UNIT"


def test_v0352_sampled_policy_write_colocalization_result_is_frozen_valid_mixed() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments = {item["id"]: item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence = {item["id"]: item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions = {item["id"]: item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses = _json("state/hypothesis_ledger.json")
    exp_id = "SUBJECT-NN-SAMPLED-POLICY-CAUSAL-ELIGIBILITY-SELECTION-WRITE-COLOCALIZATION-DIAGNOSTIC"
    evid_id = f"EVID-{exp_id}-PANEL"; dec_id = f"DEC-{exp_id}-PANEL"
    source = "docs/迭代/v0.352_sampled_policy_causal_eligibility_write_colocalization资格结果.md"
    next_p0 = "SAMPLED_POLICY_WRITE_COLOCALIZATION_MIXED_RESULT_SOURCE_FIRST_REVIEW"
    exp = experiments[exp_id]; r = exp["protocol"]["execution_result"]
    assert exp["status"] == "COMPLETE_VALID_ONE_PANEL_SAMPLED_POLICY_COLOCALIZATION_OVERALL_NOT_REPEATABLE_SOURCE_REVIEW_REQUIRED"
    assert exp["source_doc"] == source and exp["evidence_class"] == "DEVELOPMENT_PROBE"
    assert r["status"] == "NOT_SUPPORTED_OR_INCONCLUSIVE" and r["source_commit"] == "f99ea35085136f814017b5c857648289fffaea6d"
    assert r["runner_rc"] == 0 and r["final_arm_count"] == 32 and r["partial_arm_count"] == 0 and r["nonempty_child_stderr_count"] == 0
    assert r["independent_assessment_runs"] == 1 and r["assessor_rc"] == 0 and r["invalid_block_count"] == 0
    assert r["identified_pair_count"] == 1 and r["primary_and_heredity_pair_count"] == 1 and r["repeatable_across_fresh_structure_panels"] is False
    assert r["selection_qualification"] is False and r["sampled_policy_write_colocalization_supported"] is False
    assert r["persistent_write_summary"] == {"generation1_first_write_owner_count":584,"owner_lifetime_first_write_owner_count":877,"arms_with_generation1_write":32,"H1_arms_with_generation1_write":16,"H0_arms_with_generation1_write":16}
    assert r["panel_layer_summary"]["P1"] == {"primary_recurrence_count":2,"identity_heredity_count":1,"A_B_write_recurrence_count":7,"primary_and_heredity_count":0,"identified_pair_count":0}
    assert r["panel_layer_summary"]["P2"] == {"primary_recurrence_count":2,"identity_heredity_count":2,"A_B_write_recurrence_count":9,"primary_and_heredity_count":1,"identified_pair_count":1,"identified_pairs":[[16,17]]}
    assert r["P2_identified_pair_16_17"]["A"]["H1_generation1_first_persistent_write_opportunity"] is True
    assert r["P2_identified_pair_16_17"]["B"]["H1_generation1_first_persistent_write_opportunity"] is True
    assert r["panel_canonical_sha256"] == "aef71d13929cbbbdea86c2079e3ea57856f0014ebe27fa8bbeabbdd620c0aca3"
    assert r["panel_file_sha256"] == "b6e50c703b9da8ccbfb0e565a483b69172ac7eb735fdcaa4971891c6747254c6"
    assert r["artifact_manifest_canonical_sha256"] == "f74853978ed4463ee1e95d205f68ffff939416566b7d1e51f635f620eb5640ba"
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False and r["sampled_policy_credit_superiority_claimed"] is False
    assert r["correlated_mutation_mechanism_admitted"] is False and r["latent_ownership_mechanism_admitted"] is False
    assert r["next_p0"] == next_p0 and exp["protocol"]["next_p0"] == next_p0
    ev = evidence[evid_id]
    assert ev["status"] == "VALID_ONE_PANEL_SAMPLED_POLICY_WRITE_COLOCALIZATION_OVERALL_NOT_REPEATABLE" and ev["identified_pair_count"] == 1
    assert ev["P1"]["primary_and_heredity_count"] == 0 and ev["P2"]["identified_pairs"] == [[16,17]]
    de = decisions[dec_id]
    assert de["status"] == "VALID_MIXED_ONE_PANEL_COLOCALIZATION_OVERALL_REPEATABILITY_SOURCE_REVIEW_REQUIRED" and de["next_p0"] == next_p0
    issue = next(item for item in hypotheses["issues"] if item["issue_id"] == "ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by = {item["id"]:item for item in issue["competing_explanations"]}
    proposals = {item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"] == "HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"] == "HYPOTHESIS_ONLY"


def test_v0353_sampled_policy_repeatability_review_is_frozen_and_mechanism_safe() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-WRITE-COLOCALIZATION-REPEATABILITY-REVIEW"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    source="docs/迭代/v0.353_sampled_policy_write_colocalization_repeatability_source-first审查.md"
    next_p0="PREREGISTER_FRESH_SAMPLED_POLICY_WRITE_COLOCALIZATION_REPLICATION_V2"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["new_mechanism"] is False and x["source_doc"]==source
    assert pr["simulation_runs_authorized"]==0 and pr["historical_raw_reassessment_authorized"] is False and pr["shared_runtime_change"] is False
    assert pr["frozen_parent_boundary"]=={"v0352_valid_panel":True,"v0352_rerun_or_reassessment":False,"P1_primary_and_heredity_count":0,"P1_write_recurrence_count":7,"P2_primary_and_heredity_count":1,"P2_identified_pair_count":1,"P2_identified_pair":[16,17],"overall_repeatable":False}
    assert pr["historical_primary_heredity_density"]=={"v0346":[2,2],"v0349":[1,1],"v0352":[0,1],"fresh_panels_with_at_least_one_primary_heredity_pair":5,"fresh_panel_count":6}
    v=pr["candidate_verdicts"]
    assert v["C3_ONE_FRESH_SAME_PROTOCOL_TWO_PANEL_REPLICATION"]=="ADMITTED_NEXT_P0"
    assert v["C2_REUSE_P2_PAIR_FOR_B2_B4"].startswith("REJECTED")
    assert v["C4_EXPAND_PANEL_OR_HORIZON"].startswith("REJECTED")
    assert v["C5_PAIRED_LOCAL_VS_SAMPLED_CREDIT_SOURCE"]=="HOLD_NOT_NEXT_P0"
    assert v["C6_CORRELATED_PLASTICITY_MOTIF_MUTATION"]=="HYPOTHESIS_ONLY_NOT_ADMITTED"
    assert v["C7_HERITABLE_LATENT_OWNERSHIP_GEOMETRY"]=="HYPOTHESIS_ONLY_NOT_ADMITTED"
    rc=pr["replication_contract"]
    assert rc["same_scientific_protocol_as_v0351"] is True and rc["panel_count"]==2 and rc["structures_per_panel"]==24 and rc["world_blocks_per_panel"]==4 and rc["ticks"]==256
    assert rc["B2_B4_branch"] is False and rc["local_activity_control"] is False and rc["successful_pair_reuse"] is False
    assert pr["if_replication_not_supported"].startswith("STOP_SAME_CLASS_REPLICATION")
    assert pr["selection_gate_status"]=="HOLD_ONE_FRESH_SAMPLED_POLICY_REPLICATION_REQUIRED" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["simulation_runs"]==0 and ev["same_protocol_replication_admitted"] is True and ev["B2_B4_admitted"] is False
    assert ev["paired_credit_source_contrast_admitted"] is False and ev["latent_ownership_implementation_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="SOURCE_REVIEW_COMPLETE_ONE_FRESH_SAMPLED_POLICY_REPLICATION_AUTHORIZED" and de["next_p0"]==next_p0
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"


def test_v0354_sampled_policy_replication_v2_preregistration_is_active_and_frozen() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SAMPLED-POLICY-CAUSAL-ELIGIBILITY-SELECTION-WRITE-COLOCALIZATION-DIAGNOSTIC-V2"
    evid=f"EVID-{exp_id}-PREREGISTRATION"; dec=f"DEC-{exp_id}-PREREGISTRATION"
    source="docs/迭代/v0.354_sampled_policy_write_colocalization_fresh_replication_v2资格预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/target.json"
    next_p0="EXECUTE_FRESH_SAMPLED_POLICY_WRITE_COLOCALIZATION_REPLICATION_V2"
    target_sha="f4634300fd1c464f25ec886c1c151c11dc5afdf10609a92a5178160d1b4c2e78"
    target_file_sha="322084c11a85c12a30544b3a6ff33272ed9c7425bf1520344c896633d24ee161"
    # v0.354 remains frozen preregistration provenance after v0.355 formal result.
    assert exp_id in experiments
    x=experiments[exp_id]; pr=x["protocol"]
    assert x["new_mechanism"] is False
    assert x["new_mechanism"] is False
    assert pr["target_path"]==target_rel and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==39 and pr["fresh_seed_count"]==72 and pr["fresh_seed_collisions"]==0
    assert pr["rejected_fresh_family"]=={"family":"134xxx","exact_token_collision_examples":[134114,134128,134144,134307]}
    assert pr["fresh_seed_groups"]["structure_candidates_P1"]==list(range(135101,135125))
    assert pr["fresh_seed_groups"]["structure_candidates_P2"]==list(range(135125,135149))
    assert pr["fresh_seed_groups"]["world"]==list(range(135201,135209))
    assert pr["fresh_seed_groups"]["assignment"]==list(range(135301,135309))
    assert pr["fresh_seed_groups"]["replacement"]==list(range(135401,135409))
    assert pr["structure_panels"]["P1"]=={"static_positive_supply":65,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"b7fb7c2c2ff5249f45f9197e6ba3a954118ec382607078649693e3cd06a011a6"}
    assert pr["structure_panels"]["P2"]=={"static_positive_supply":59,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"ca9bd6431d725fcf125006b855c2f169bc9e34fd9b8ae7e69eec6a4f2c2fbb76"}
    rc=pr["replication_contract"]
    assert rc["protocol_exact_to_v0351"] is True and rc["science_functions_ast_exact_to_v1"] is True
    assert rc["panel_count"]==2 and rc["structures_per_panel"]==24 and rc["world_blocks_per_panel"]==4 and rc["ticks"]==256
    assert rc["sampled_policy_credit_source"] is True and rc["B2_B4_branch"] is False and rc["local_activity_control"] is False and rc["successful_pair_reuse"] is False
    assert pr["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":29,"source_identity_count":39,"shared_runtime_change":False}
    assert pr["execution_contract"]["arm_count"]==32 and pr["execution_contract"]["max_workers_allowed"]==[0,16] and pr["execution_contract"]["resume_or_rerun"] is False
    assert pr["result_root_absent_at_preregistration"] is True and pr["future_runner_log_dir_absent_at_preregistration"] is True
    assert pr["selection_qualification"] is False and pr["sampled_policy_credit_superiority_assumed"] is False
    assert pr["correlated_mutation_mechanism_authorized"] is False and pr["latent_ownership_mechanism_authorized"] is False
    target=ROOT/target_rel; payload=json.loads(target.read_text(encoding="utf-8"))
    assert payload["canonical_sha256"]==target_sha and hashlib.sha256(target.read_bytes()).hexdigest()==target_file_sha
    assert len(payload["source_identity"])==39 and payload["mechanical_preflight"]["synthetic_and_static_tests_passed"]==29
    for item in payload["source_identity"]:
        _assert_frozen_source_identity(item)
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_PROTOCOL_EXACT_SAMPLED_POLICY_REPLICATION_V2_NO_EXECUTION" and ev["simulation_runs"]==0
    assert ev["protocol_exact_replication"] is True and ev["source_identity_count"]==39 and ev["fresh_seed_count"]==72
    assert ev["B2_B4_branch_included"] is False and ev["latent_ownership_implementation_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="PREREGISTRATION_COMPLETE_PROTOCOL_EXACT_REPLICATION_V2_EXECUTION_SEPARATE_UNIT" and de["next_p0"]==next_p0
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"



def test_v0355_sampled_policy_replication_v2_result_is_repeatable_prerequisite_support() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SAMPLED-POLICY-CAUSAL-ELIGIBILITY-SELECTION-WRITE-COLOCALIZATION-DIAGNOSTIC-V2"
    evid=f"EVID-{exp_id}-PANEL"; dec=f"DEC-{exp_id}-PANEL"
    source="docs/迭代/v0.355_sampled_policy_write_colocalization_replication_v2资格结果.md"
    result_doc="docs/results/SUBJECT_NN_SAMPLED_POLICY_WRITE_COLOCALIZATION_REPLICATION_SUPPORTED.md"
    next_p0="SAMPLED_POLICY_REPEATABLE_B0_COLOCALIZATION_B2_B4_SOURCE_FIRST_REVIEW"
    x=experiments[exp_id]; r=x["protocol"]["execution_result"]
    # v0.355 remains frozen positive result provenance after the v0.356 source review becomes active.
    assert exp_id in experiments
    assert x["status"]=="COMPLETE_VALID_REPEATABLE_SAMPLED_POLICY_WRITE_COLOCALIZATION_B2_B4_SOURCE_REVIEW_REQUIRED"
    assert x["evidence_class"]=="DEVELOPMENT_PROBE" and x["new_mechanism"] is False and x["source_doc"]==source
    assert r["source_commit"]=="5b79c4293d004bdff502d44363214a04a390d4ed"
    assert r["runner_rc"]==0 and r["final_arm_count"]==32 and r["partial_arm_count"]==0
    assert r["raw_report_count"]==32 and r["arm_manifest_count"]==32 and r["nonempty_child_stderr_count"]==0
    assert r["independent_assessment_runs"]==1 and r["assessor_rc"]==0 and r["invalid_block_count"]==0
    assert r["repeatable_across_fresh_structure_panels"] is True and r["sampled_policy_write_colocalization_supported"] is True
    assert r["identified_pair_count"]==2 and r["primary_and_heredity_pair_count"]==2 and r["selection_qualification"] is False
    assert r["P1"]["identified_pairs"]==[[14,15]] and r["P2"]["identified_pairs"]==[[16,17]]
    assert r["P1"]["primary_and_heredity_count"]==1 and r["P2"]["primary_and_heredity_count"]==1
    assert r["P1"]["A_B_write_recurrence_count"]==10 and r["P2"]["A_B_write_recurrence_count"]==8
    assert r["P1"]["identified_pair_cohorts"]["A"]=={"C_H1":-0.25,"C_H0":0.0,"DeltaH":-0.25}
    assert r["P1"]["identified_pair_cohorts"]["B"]=={"C_H1":-1/3,"C_H0":-1/12,"DeltaH":-0.25}
    assert r["P2"]["identified_pair_cohorts"]["A"]=={"C_H1":0.5,"C_H0":0.0,"DeltaH":0.5}
    assert r["P2"]["identified_pair_cohorts"]["B"]=={"C_H1":0.125,"C_H0":0.0,"DeltaH":0.125}
    assert r["B2_B4_mediation_tested"] is False and r["successful_pair_reuse_for_future_selector"] is False
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False
    assert r["panel_canonical_sha256"]=="a327d77f29c4df80abffd2ab200406e23eb9a954a1dea1a2eab861eebaca580d"
    assert r["panel_file_sha256"]=="54c61adc9e0ca63617afdb891fc2966fb480626e9c5b7a65fd13c438a89c900e"
    assert r["artifact_manifest_canonical_sha256"]=="906ddab05d6c81be0f153d67126541d3dd93d5b3afa2199d14c6c031ac079693"
    assert r["artifact_manifest_file_sha256"]=="ef3871f4ed7a2a7a5ed6d0718c56bc6248f03b33e7d8ee7793198b194b699246"
    ev=evidence[evid]
    assert ev["status"]=="VALID_REPEATABLE_SAMPLED_POLICY_WRITE_COLOCALIZATION_SUPPORTED"
    assert ev["simulation_runs"]==32 and ev["identified_pair_count"]==2 and ev["repeatable_across_fresh_structure_panels"] is True
    assert ev["B2_B4_mediation_tested"] is False and ev["selection_qualification"] is False
    assert source in ev["artifacts"] and result_doc in ev["artifacts"]
    de=decisions[dec]
    assert de["status"]=="VALID_REPEATABLE_SAMPLED_POLICY_B0_COLOCALIZATION_B2_B4_SOURCE_REVIEW_REQUIRED" and de["next_p0"]==next_p0
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert x["protocol"]["selection_gate_status"]=="HOLD_REPEATABLE_SAMPLED_POLICY_B0_COLOCALIZATION_B2_B4_SOURCE_REVIEW_REQUIRED"
    assert x["protocol"]["next_p0"]==next_p0


def test_v0356_sampled_policy_repeatable_B0_to_B4_review_is_frozen_and_mechanism_safe() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-REPEATABLE-B0-TO-B4-SOURCE-REVIEW"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    source="docs/迭代/v0.356_sampled_policy_repeatable_B0_to_B4_source-first审查.md"
    next_p0="PREREGISTER_FRESH_SAMPLED_POLICY_BALANCED_ALL_PAIR_INTEGRATED_B2_B4_SELECTION"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["new_mechanism"] is False and x["source_doc"]==source
    assert pr["simulation_runs_authorized"]==0 and pr["historical_raw_reassessment_authorized"] is False and pr["shared_runtime_change"] is False
    assert pr["frozen_parent_boundary"]=={"v0355_repeatable_B0_colocalization":True,"v0355_rerun_or_reassessment":False,"v0355_identified_pair_count":2,"successful_pair_reuse":False,"selection_qualification":False}
    v=pr["candidate_verdicts"]
    assert v["C4_FRESH_SAMPLED_POLICY_BALANCED_ALL_PAIR_B2_B4"]=="ADMITTED_NEXT_P0"
    assert v["C1_REUSE_V0355_SUCCESS_PAIRS"].startswith("REJECTED") and v["C2_THIRD_B0_ONLY_REPLICATION"].startswith("REJECTED")
    assert v["C7_CORRELATED_OR_LATENT_OWNER_MECHANISM"]=="HYPOTHESIS_ONLY_NOT_ADMITTED"
    f=pr["admitted_future_design"]
    assert f["panel_count"]==2 and f["structures_per_panel"]==24 and f["world_blocks_per_panel"]==4 and f["ticks"]==256
    assert f["sampled_policy_eligibility"] is True and f["pair_count_per_panel"]==12 and f["pairs_per_designated_arm"]==3
    assert f["designated_arms_per_pair_per_cohort"]==1 and f["pair_schedule_outcome_independent"] is True and f["no_reassignment_after_no_opportunity"] is True
    assert "first persistent" in f["B0"] and "canonical-intent" in f["B2"] and "accepted reproduction" in f["B3_B4"]
    assert f["overall_support"]=="both independent fresh panels supported"
    assert pr["selection_gate_status"]=="HOLD_FRESH_SAMPLED_POLICY_B2_B4_PREREGISTRATION_REQUIRED" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["simulation_runs"]==0 and ev["repeatable_sampled_policy_B0_supported"] is True and ev["fresh_balanced_all_pair_B2_B4_admitted"] is True
    assert ev["success_pair_reuse_authorized"] is False and ev["latent_ownership_implementation_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="SOURCE_REVIEW_COMPLETE_FRESH_SAMPLED_POLICY_BALANCED_ALL_PAIR_B2_B4_PREREGISTRATION_AUTHORIZED" and de["next_p0"]==next_p0
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"

def test_subject_genome_and_graph_ownership_alignment_is_authoritative_but_not_implemented() -> None:
    manifest = _json("state/governance_manifest.json")
    hypotheses = _json("state/hypothesis_ledger.json")
    decisions = {item["id"]: item for item in _json("state/decision_ledger.json")["decisions"]}

    genome = "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md"
    graph = "docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md"
    decision_id = "DEC-SUBJECT-NN-GENOME-GRAPH-OWNERSHIP-ARCHITECTURE-ALIGNMENT"
    proposal_id = "MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"
    next_p0 = "PREREGISTER_SAMPLED_POLICY_CAUSAL_ELIGIBILITY_SELECTION_WRITE_COLOCALIZATION_DIAGNOSTIC"

    subject_alignment = manifest["alignment_authority"]["research_line_map"]["SUBJECT"]
    assert subject_alignment[:2] == [genome, graph]
    assert manifest["alignment_authority"]["active_read"] == subject_alignment
    for relative in (genome, graph):
        assert relative in manifest["authority_order"]
        assert (ROOT / relative).is_file()

    # The long-term architecture remains authority but does not replace the sampled-policy scientific line.
    # A zero-Simulation engineering blocker audit may temporarily become active only as a child of that line.
    active_id=manifest["active_experiment_id"]
    if not active_id.startswith("SUBJECT-NN-SAMPLED-POLICY"):
        experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
        active=experiments[active_id]
        if active["new_mechanism"] is True:
            admitted_active_engineering = {
                "IMPLEMENT_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY": (
                    "generic-graph-evolvability",
                    "REVIEW_VALID_V6_HERITABLE_SELECTION_VS_LIFETIME_PLASTIC_POLICY_ALIGNMENT",
                ),
                "IMPLEMENT_OBJECTIVE_ITEM_FULL_CONTEXT_FEEDBACK_COMPOSITE_INPUT": (
                    "input-schema-composition",
                    "REVIEW_EXISTING_OWNER_NATURAL_TASK_RELEVANCE_AFTER_DEEP_COGNITION_REAUDIT",
                ),
                "IMPLEMENT_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_INPUT": (
                    "activation-local-structural-equality-input",
                    "REVIEW_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_AFTER_CONTEXT_FEEDBACK_COMPOSITION",
                ),
                "ENGINEER_GENERIC_NODE_TRACE_PROJECTION_BIRTH_EVOLVABILITY": (
                    "topology_mutation",
                    "REVIEW_CARRIER_PRESERVING_SELECTION_BOOTSTRAP_TRACE_AND_CAPABILITY_INTEGRATION_SOURCE_FIRST",
                ),
                "ENGINEER_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE": (
                    "birth_mutation_linkage",
                    "REVIEW_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_ALIGNMENT",
                ),
            }
            assert active_id in admitted_active_engineering
            expected_kind, expected_parent = admitted_active_engineering[active_id]
            assert active["mechanism_admission"]["mechanism_kind"] == expected_kind
            assert active["parent_experiment_id"] == expected_parent
        else:
            assert active["new_mechanism"] is False
        cursor=active
        seen=set()
        while not cursor["id"].startswith("SUBJECT-NN-SAMPLED-POLICY"):
            assert cursor["id"] not in seen
            seen.add(cursor["id"])
            parent_id=cursor.get("parent_experiment_id")
            assert parent_id in experiments
            cursor=experiments[parent_id]
    assert manifest["active_iteration_source"].startswith("docs/迭代/v0.")
    assert manifest["active_iteration_source"] not in {genome, graph}
    assert "LATENT" not in manifest["active_experiment_id"]

    proposal = next(item for item in hypotheses["mechanism_proposals"] if item["id"] == proposal_id)
    assert proposal["status"] == "HYPOTHESIS_ONLY"
    assert proposal["mechanism_kind"] == "owner"
    assert proposal["next_experiment_id"] is None
    assert proposal["unexplained_observation_evidence_ids"]
    assert "NOT_ESTABLISHED" in proposal["existing_mechanisms_inadequate_reason"]
    assert "birth" in proposal["statement"].lower()
    assert "fully dynamic" in proposal["statement"].lower()

    correlated = next(
        item for item in hypotheses["mechanism_proposals"]
        if item["id"] == "MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"
    )
    assert correlated["status"] == "HYPOTHESIS_ONLY"
    assert "narrower" in correlated["note"].lower()

    decision = decisions[decision_id]
    assert decision["status"] == "LONG_TERM_ARCHITECTURE_SPLIT_BIRTH_COMPILED_OWNER_PRIORITY_FULL_DYNAMIC_DOCUMENTED_HOLD"
    assert decision["source_doc"] == "docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_ALIGNMENT.md"
    assert decision["next_p0"] == next_p0
    assert decision_id in manifest["active_decision_ids"]

    genome_text = (ROOT / genome).read_text(encoding="utf-8")
    graph_text = (ROOT / graph).read_text(encoding="utf-8")
    assert "GeneType = Memory" in genome_text
    assert "birth-time ownership compilation" in genome_text
    assert "不构成机制准入" in genome_text
    assert "birth-compiled、lifetime-immutable owner" in graph_text
    assert "owner 动态语义不得变成动态内存布局" in graph_text
    assert "Fully Dynamic Lifetime Ownership" in graph_text
    assert "responsibility snapshot" in graph_text
    assert "LONG-TERM DESIGN / NOT ADMITTED / NOT IMPLEMENTED" in graph_text



def test_v0357_sampled_policy_balanced_exact_mediation_preregistration_is_frozen() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V1"
    evid=f"EVID-{exp_id}-PREREGISTRATION"; dec=f"DEC-{exp_id}-PREREGISTRATION"
    source="docs/迭代/v0.357_fresh_sampled_policy_balanced_all_pair_B2_B4资格预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_integrated_v1/target.json"
    next_p0="EXECUTE_FRESH_SAMPLED_POLICY_BALANCED_ALL_PAIR_INTEGRATED_B2_B4_SELECTION"
    target_sha="0ca52a96686c0a99413804c3c391c315b3e6404ea46f00eec019c882062e849d"
    target_file_sha="efb86f115f686e37a5388efddab7751bc779601c0531f6f7d4e9ad0fc2222cde"
    x=experiments[exp_id]; pr=x["protocol"]
    assert x["new_mechanism"] is False
    assert pr["target_path"]==target_rel and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==56 and pr["fresh_seed_count"]==76 and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]["structure_candidates_P1"]==list(range(149101,149125))
    assert pr["fresh_seed_groups"]["structure_candidates_P2"]==list(range(149125,149149))
    assert pr["fresh_seed_groups"]["world"]==list(range(149201,149209))
    assert pr["fresh_seed_groups"]["assignment"]==list(range(149301,149309))
    assert pr["fresh_seed_groups"]["replacement"]==list(range(149401,149409))
    assert pr["fresh_seed_groups"]["branch_schedule"]==list(range(149501,149505))
    assert pr["structure_panels"]["P1"]=={"static_positive_supply":62,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"af161d2cb563aa104a101a36449a851100452e40b24213bbb4156d9a658d1af1"}
    assert pr["structure_panels"]["P2"]=={"static_positive_supply":53,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"976b3b316be8813828862088587b27adf7217f8d22d9217db3ead2d71e8da278"}
    cr=pr["credit_source_contract"]
    assert cr["policy_decision_schema"]=="sampled-categorical-causal-ancestry-score-v1"
    assert cr["feedback_plasticity_eligibility_source_schema"]=="sampled-policy-decision-v1"
    assert cr["ordinary_feedback_plasticity_modulation_unchanged"] is True and cr["raw_provenance_fail_closed"] is True
    br=pr["balanced_branch_schedule"]
    assert br["H1_arms_per_cohort"]==4 and br["pairs_per_designated_arm"]==3 and br["designated_arms_per_pair_per_cohort"]==1
    assert br["side_tasks_total"]==96 and br["all_pairs_prospectively_covered"] is True and br["no_reassignment_after_no_opportunity"] is True
    med=pr["mediation_contract"]
    assert med["generation_min"]==1 and med["trusted_clone_exact"] is True and med["scoped_learned_state_neutralization"] is True
    assert med["B2_first_canonical_intent_divergence_treated_owner"] is True and med["B3_B4_same_stable_owner"] is True and med["B4_accepted_reproduction_within_T"] is True
    assert pr["lineage_regressions"]=={"primary_estimand_ast_exact":"10/10","V3_branch_assessor_ast_exact":"7/7","V3_branch_runtime_ast_exact":"12/12","sampled_policy_subject_config_ast_exact":True}
    assert pr["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":30,"source_identity_count":56,"shared_runtime_change":False}
    assert pr["execution_contract"]["arm_count"]==32 and pr["execution_contract"]["max_workers_allowed"]==[0,16] and pr["execution_contract"]["resume_or_rerun"] is False
    assert pr["integrated_gate"]["overall_support"]=="both independent fresh panels supported"
    assert pr["integrated_gate"]["selection_qualification_if_supported"]=="SAMPLED_POLICY_CONFIGURATION_DEVELOPMENT_GRADE_ONLY"
    assert pr["integrated_gate"]["baseline_promotion_if_supported"] is False
    assert pr["sampled_policy_credit_superiority_assumed"] is False and pr["baseline_promotion_authorized"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False and pr["de_novo_enrichment_authorized"] is False
    target=ROOT/target_rel; payload=json.loads(target.read_text(encoding="utf-8"))
    assert payload["canonical_sha256"]==target_sha and hashlib.sha256(target.read_bytes()).hexdigest()==target_file_sha
    assert len(payload["source_identity"])==56 and payload["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":30,"shared_runtime_change":False}
    for item in payload["source_identity"]:
        _assert_frozen_source_identity(item)
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_SAMPLED_POLICY_BALANCED_ALL_PAIR_B2_B4_TARGET_NO_EXECUTION" and ev["simulation_runs"]==0
    assert ev["source_identity_count"]==56 and ev["fresh_seed_count"]==76 and ev["balanced_side_task_count"]==96
    assert ev["B2_B4_branch_included"] is True and ev["baseline_promotion_authorized"] is False and ev["latent_ownership_implementation_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="PREREGISTRATION_COMPLETE_FRESH_SAMPLED_POLICY_BALANCED_B2_B4_EXECUTION_SEPARATE_UNIT" and de["next_p0"]==next_p0
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"



def test_v0358_sampled_policy_integrated_execution_halt_is_frozen_transport_only_and_unassessed() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V1"
    source="docs/迭代/v0.358_sampled_policy_integrated_B2_B4执行中止与controller_transport边界.md"
    result_doc="docs/results/SUBJECT_NN_SAMPLED_POLICY_INTEGRATED_B2_B4_EXECUTION_HALTED.md"
    next_p0="SAMPLED_POLICY_INTEGRATED_CONTROLLER_TRANSPORT_SOURCE_FIRST_REVIEW"
    evid=f"EVID-{exp_id}-EXECUTION-HALTED"; dec=f"DEC-{exp_id}-EXECUTION-HALTED"
    x=experiments[exp_id]; r=x["protocol"]["execution_result"]
    assert x["status"]=="EXECUTION_HALTED_EXTERNAL_CONTROLLER_TRANSPORT_NO_ASSESSMENT_FRESH_TARGET_REQUIRED"
    assert x["source_doc"]==source and x["evidence_class"]=="DEVELOPMENT_PROBE" and x["new_mechanism"] is False
    assert r["status"]=="HALTED_EXTERNAL_CONTROLLER_TRANSPORT_ASSESSMENT_FORBIDDEN"
    assert r["source_commit"]=="ec6ff0bff8654c68c3e10fe3e6e711f5ca951978"
    assert r["target_identity"]=="0ca52a96686c0a99413804c3c391c315b3e6404ea46f00eec019c882062e849d"
    assert r["requested_max_workers"]==16 and r["controller_rc_sentinel_present"] is False
    assert r["external_session_observation_status"]=="TIMEOUT_SIGNAL_KILLED"
    assert r["final_arm_count"]==0 and r["partial_arm_count"]==16
    assert r["final_raw_report_count"]==0 and r["final_arm_manifest_count"]==0
    assert r["child_stdout_log_count"]==16 and r["child_stderr_log_count"]==16 and r["nonempty_child_stderr_count"]==0
    assert r["controller_stdout_sha256"]==r["controller_stderr_sha256"]=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert r["panel_report_exists"] is False and r["artifact_manifest_exists"] is False
    assert r["independent_assessment_runs"]==0 and r["scientific_verdict"]=="NONE_EXECUTION_HALTED_BEFORE_PANEL" and r["partial_science_read"] is False
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False and r["target_identity_family_retired"] is True
    assert r["selection_qualification"] is False and r["baseline_promotion_authorized"] is False and r["next_p0"]==next_p0
    assert x["protocol"]["selection_gate_status"]=="HOLD_EXECUTION_TRANSPORT_HALTED_NO_PANEL" and x["protocol"]["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="HALTED_EXTERNAL_CONTROLLER_TRANSPORT_ASSESSMENT_FORBIDDEN_NO_SCIENTIFIC_VERDICT"
    assert ev["final_arm_count"]==0 and ev["partial_arm_count"]==16 and ev["independent_assessment_runs"]==0 and ev["partial_science_read"] is False
    assert ev["target_reuse_authorized"] is False and ev["resume_or_rerun_authorized"] is False and result_doc in ev["artifacts"]
    de=decisions[dec]
    assert de["status"]=="EXECUTION_HALTED_EXTERNAL_CONTROLLER_TRANSPORT_REVIEW_REQUIRED_FRESH_TARGET_ONLY" and de["next_p0"]==next_p0
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"



def test_v0359_detached_controller_transport_review_is_frozen_and_science_neutral() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-INTEGRATED-CONTROLLER-TRANSPORT-REVIEW"
    source="docs/迭代/v0.359_detached_controller_transport_source-first审查.md"
    next_p0="PREREGISTER_FRESH_SAMPLED_POLICY_BALANCED_ALL_PAIR_INTEGRATED_B2_B4_SELECTION_V2"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False and x["source_doc"]==source
    assert pr["simulation_runs_authorized"]==0 and pr["shared_runtime_change"] is False and pr["study_science_change"] is False
    assert pr["historical_partial_science_read"] is False and pr["v0358_target_reuse_authorized"] is False and pr["v0358_assessment_authorized"] is False
    smoke=pr["zero_sim_transport_smoke"]
    assert smoke=={"nohup_setsid_independent_poll_rc":0,"setsid_f_immediate_return":True,"async_pid_sentinel":True,"async_rc_sentinel":True,"smoke_simulation_runs":0}
    tr=pr["admitted_transport"]
    assert tr["launcher"]=="setsid -f bash -lc" and tr["stdin"]=="/dev/null"
    assert tr["controller_pid_sentinel"] is True and tr["controller_rc_sentinel"] is True
    assert tr["independent_short_polling_only"] is True and tr["session_observe_for_controller_forbidden"] is True
    assert tr["controller_logs_outside_runner_log_dir"] is True and tr["runner_log_dir_precreation_forbidden"] is True
    assert tr["scientific_command_unchanged"] is True and tr["max_workers"]==16 and tr["transport_scientific_identity"] is False
    rc=pr["replacement_contract"]
    assert rc=={"fresh_target_required":True,"fresh_result_root_required":True,"fresh_runner_log_dir_required":True,"fresh_structure_world_assignment_replacement_schedule_identities_required":True,"v0357_science_protocol_exact":True,"success_pair_reuse":False}
    assert pr["selection_gate_status"]=="HOLD_TRANSPORT_REVIEW_COMPLETE_FRESH_REPLACEMENT_PREREG_REQUIRED" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="DETACHED_CONTROLLER_TRANSPORT_MECHANICALLY_ADMITTED_ZERO_SIM" and ev["simulation_runs"]==0
    assert ev["async_sentinel_contract_verified"] is True and ev["scientific_protocol_changed"] is False and ev["v0358_target_reuse_authorized"] is False and ev["fresh_target_required"] is True
    de=decisions[dec]
    assert de["status"]=="SOURCE_REVIEW_COMPLETE_DETACHED_CONTROLLER_TRANSPORT_FRESH_REPLACEMENT_AUTHORIZED" and de["next_p0"]==next_p0
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"



def test_v0360_fresh_detached_sampled_policy_exact_mediation_v2_preregistration_is_frozen() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V2"
    source="docs/迭代/v0.360_fresh_sampled_policy_integrated_B2_B4_v2资格预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/target.json"
    next_p0="EXECUTE_FRESH_SAMPLED_POLICY_BALANCED_ALL_PAIR_INTEGRATED_B2_B4_SELECTION_V2"
    target_sha="a732f521700aabcd46307743c03b963d8228def4e8f1cb616f7adf5fc947fd14"
    target_file_sha="a100f909fe77c84cec893f3e1ace0e5085fc8174eb93c48b13258722cbc06be8"
    evid=f"EVID-{exp_id}-PREREGISTRATION"; dec=f"DEC-{exp_id}-PREREGISTRATION"
    x=experiments[exp_id]; pr=x["protocol"]
    assert pr["target_path"]==target_rel and pr["target_identity"]==target_sha and pr["target_file_sha256"]==target_file_sha
    assert pr["source_identity_count"]==64 and pr["fresh_seed_count"]==76 and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]["structure_candidates_P1"]==list(range(152101,152125))
    assert pr["fresh_seed_groups"]["structure_candidates_P2"]==list(range(152125,152149))
    assert pr["fresh_seed_groups"]["world"]==list(range(152201,152209))
    assert pr["fresh_seed_groups"]["assignment"]==list(range(152301,152309))
    assert pr["fresh_seed_groups"]["replacement"]==list(range(152401,152409))
    assert pr["fresh_seed_groups"]["branch_schedule"]==list(range(152501,152505))
    assert pr["rejected_fresh_families"]=={"150xxx":[150105,150204],"151xxx":[151104,151108]}
    assert pr["structure_panels"]["P1"]=={"static_positive_supply":46,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"dd6be4ecf8eb1fcb7f8852b4432623fb97a4470d377290cc2f23d200ee9aae4a"}
    assert pr["structure_panels"]["P2"]=={"static_positive_supply":56,"selected_count":24,"selected_unique_hashes":24,"panel_sha256":"4c2237d7d7cab650bf6d10e9698031393ba31fe576667416c7eff6faafd370db"}
    rb=pr["replacement_boundary"]
    assert rb=={"protocol_exact_to_v0357":True,"v0358_halted_target_reused":False,"v0358_partial_science_read":False,"v0359_detached_transport_admitted":True,"prior_success_pair_reuse":False}
    cr=pr["credit_source_contract"]
    assert cr["policy_decision_schema"]=="sampled-categorical-causal-ancestry-score-v1" and cr["feedback_plasticity_eligibility_source_schema"]=="sampled-policy-decision-v1"
    assert cr["ordinary_feedback_plasticity_modulation_unchanged"] is True and cr["raw_provenance_fail_closed"] is True and cr["new_mechanism"] is False
    assert pr["balanced_branch_schedule"]["side_tasks_total"]==96 and pr["balanced_branch_schedule"]["all_pairs_prospectively_covered"] is True and pr["balanced_branch_schedule"]["no_reassignment_after_no_opportunity"] is True
    assert pr["mediation_contract"]["trusted_clone_exact"] is True and pr["mediation_contract"]["B2_first_canonical_intent_divergence_treated_owner"] is True and pr["mediation_contract"]["B4_accepted_reproduction_within_T"] is True
    assert pr["integrated_gate"]["overall_support"]=="both independent fresh panels supported" and pr["integrated_gate"]["baseline_promotion_if_supported"] is False
    assert pr["lineage_regressions"]["v2_science_ast_exact_to_v0357"] is True
    assert pr["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":32,"source_identity_count":64,"shared_runtime_change":False}
    tr=pr["detached_transport_contract"]
    assert tr["launcher"]=="setsid -f bash -lc" and tr["independent_short_polling_only"] is True and tr["session_observe_for_controller_forbidden"] is True and tr["transport_scientific_identity"] is False
    assert pr["execution_contract"]["arm_count"]==32 and pr["execution_contract"]["formal_max_workers"]==16 and pr["execution_contract"]["resume_or_rerun"] is False
    assert pr["sampled_policy_credit_superiority_assumed"] is False and pr["baseline_promotion_authorized"] is False and pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    target=ROOT/target_rel; payload=json.loads(target.read_text(encoding="utf-8"))
    assert payload["canonical_sha256"]==target_sha and hashlib.sha256(target.read_bytes()).hexdigest()==target_file_sha
    assert len(payload["source_identity"])==64
    assert payload["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":32,"shared_runtime_change":False,"protocol_exact_to_v0357":True,"detached_controller_transport_required":True}
    for item in payload["source_identity"]:
        _assert_frozen_source_identity(item)
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_PROTOCOL_EXACT_SAMPLED_POLICY_B2_B4_V2_NO_EXECUTION" and ev["simulation_runs"]==0 and ev["source_identity_count"]==64 and ev["fresh_seed_count"]==76
    assert ev["protocol_exact_to_v0357"] is True and ev["detached_controller_transport_required"] is True and ev["v0358_target_reused"] is False and ev["baseline_promotion_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="PREREGISTRATION_COMPLETE_FRESH_PROTOCOL_EXACT_SAMPLED_POLICY_B2_B4_V2_EXECUTION_SEPARATE_UNIT" and de["next_p0"]==next_p0
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"


def test_v0361_sampled_policy_integrated_v2_cross_owner_first_intent_is_frozen() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    exp_id="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V2"
    source="docs/迭代/v0.361_sampled_policy_integrated_B2_B4_v2_cross_owner_first_intent_fail_closed.md"
    result_doc="docs/results/SUBJECT_NN_SAMPLED_POLICY_INTEGRATED_B2_B4_V2_INVALID_CROSS_OWNER_FIRST_INTENT.md"
    next_p0="SAMPLED_POLICY_CROSS_OWNER_FIRST_INTENT_DIVERGENCE_SOURCE_FIRST_REVIEW"
    evid=f"EVID-{exp_id}-PANEL"; dec=f"DEC-{exp_id}-PANEL"
    x=experiments[exp_id]; pr=x["protocol"]; r=pr["execution_result"]
    assert x["status"]=="INVALID_FAIL_CLOSED_FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH_SOURCE_REVIEW_REQUIRED"
    assert x["evidence_class"]=="DEVELOPMENT_PROBE" and x["new_mechanism"] is False and x["source_doc"]==source
    assert r["status"]=="INVALID_FAIL_CLOSED_FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH_NO_SELECTION_VERDICT"
    assert r["source_commit"]=="ce541c15d573b21a649d311963ea7488a3fa342d"
    assert r["target_identity"]=="a732f521700aabcd46307743c03b963d8228def4e8f1cb616f7adf5fc947fd14"
    assert r["detached_controller_transport_completed"] is True and r["controller_rc"]==0
    assert r["final_arm_count"]==32 and r["partial_arm_count"]==0 and r["final_raw_report_count"]==32 and r["final_arm_manifest_count"]==32
    assert r["nonempty_child_stderr_count"]==0 and r["independent_assessment_runs"]==1 and r["assessor_rc"]==0
    assert r["panel_status"]=="INVALID_FAIL_CLOSED" and r["invalid_block_count"]==0 and r["invalid_branch_count"]==1 and r["identified_pair_count"]==0
    inv=r["invalid_branch"]
    assert inv=={"panel":"P2","pair_ordinal":11,"structures":[22,23],"cohort":"A","designated_arm":["P2A2","A"],"structure_side":23,"status":"FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH","first_divergence_record":0,"treated_owner_keys":["65:1000000088"],"first_divergent_owner_keys":["9:1000000016"]}
    assert r["invalid_branch_boundary"]=={"treated_owner_count":1,"neutral_clone_exact_before_intervention":True,"neutral_intervention_scope_exact":True,"neutral_masked_post_intervention_matches_source":True,"future_learning_enabled_both_branches":True,"owner_generation_requirement":1,"structure_identity_exact":True}
    assert r["branch_status_counts"]=={"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY":73,"EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE":17,"SAMPLED_POLICY_BALANCED_EXACT_FIRST_WRITE_SELECTION_COLOCALIZATION_IDENTIFIED":3,"EVALUABLE_NO_COMPLETE_B0_B4_BRIDGE":2,"FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH":1}
    assert r["P1_descriptive"]=={"primary_recurrence_pairs":1,"heredity_contribution_pairs":1,"primary_and_heredity_pairs":0,"branch_evaluable_records":16,"branch_identified_records":2}
    assert r["P2_descriptive"]=={"primary_recurrence_pairs":3,"heredity_contribution_pairs":1,"primary_and_heredity_pairs":1,"primary_and_heredity_pair_structures":[[2,3]],"branch_evaluable_records":7,"branch_identified_records":1}
    assert r["panel_canonical_sha256"]=="99f649733a0dfb0e94088d9be8832d37edb9ba9e450c878ebf879151d8de9417"
    assert r["panel_file_sha256"]=="958827144d8a7ff93928059fefcaf67be031d8820eaf0561080694baaf1aa621"
    assert r["artifact_manifest_canonical_sha256"]=="8405a4579d873f865e67ecf820686a3bf044ffabe2a6c6fe479dc76a3eba411d"
    assert r["artifact_manifest_file_sha256"]=="00dd094c3a5616cfa8c246b6d0693562d11fc2186d550a7b001be1757666c466"
    assert r["scientific_verdict"]=="NONE_PANEL_INVALID_BEFORE_SELECTION_GATE"
    assert r["selection_qualification"] is False and r["baseline_promotion_authorized"] is False
    assert r["resume_or_rerun_authorized"] is False and r["reassessment_authorized"] is False and r["target_identity_family_retired"] is True
    assert r["next_p0"]==next_p0
    assert pr["selection_gate_status"]=="HOLD_INVALID_CROSS_OWNER_FIRST_INTENT_DIVERGENCE_NO_SELECTION_VERDICT" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="INVALID_FAIL_CLOSED_FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH_NO_SELECTION_VERDICT"
    assert ev["complete_final_arm_artifacts"]==32 and ev["partial_arm_artifacts"]==0 and ev["independent_assessment_runs"]==1
    assert ev["invalid_branch_status"]=="FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH" and ev["invalid_branch_treated_owner"]=="65:1000000088" and ev["invalid_branch_first_divergent_owner"]=="9:1000000016"
    assert ev["scientific_verdict"]=="NONE_PANEL_INVALID" and ev["resume_or_rerun_authorized"] is False and ev["reassessment_authorized"] is False
    assert source in ev["artifacts"] and result_doc in ev["artifacts"]
    de=decisions[dec]
    assert de["status"]=="PANEL_INVALID_CROSS_OWNER_FIRST_INTENT_DIVERGENCE_SOURCE_REVIEW_REQUIRED_NO_RERUN" and de["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    # Frozen prereg target remains exact despite the invalid panel.
    target=ROOT/"studies/d1z_subject_vm_sampled_policy_selection_integrated_v2/target.json"
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="a100f909fe77c84cec893f3e1ace0e5085fc8174eb93c48b13258722cbc06be8"


def test_v0362_cross_owner_policy_phase_source_review_is_preserved_historically() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-POLICY-PHASE-CAUSAL-TRACE-REVIEW"
    source="docs/迭代/v0.362_cross_owner_first_intent_policy_phase_source-first审查.md"
    next_p0="PREREGISTER_FRESH_SAMPLED_POLICY_CROSS_OWNER_POLICY_PHASE_CAUSAL_TRACE_DIAGNOSTIC"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["status"]=="COMPLETE_POLICY_PHASE_CAUSAL_TRACE_DIAGNOSTIC_ADMITTED_FRESH_TARGET_REQUIRED"
    assert x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False and x["source_doc"]==source
    assert pr["simulation_runs_authorized"]==0 and pr["shared_runtime_change"] is False and pr["study_science_change"] is False
    assert pr["historical_152xxx_reassessment"] is False and pr["same_owner_B2_preserved"] is True and pr["cross_owner_mediation_admitted"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    sf=pr["source_findings"]
    assert sf["same_tick_world_action_to_other_owner_policy_ruled_out"] is True
    assert sf["categorical_rng_stable_id_counter_local"] is True
    assert sf["core_subject_vm_activation_row_local"] is True
    assert sf["thought_event_content_mode"]=="identity" and sf["thought_event_recall_row_local"] is True
    assert sf["ordered_cognitive_microsteps_enabled"] is True and sf["ordered_cognitive_microstep_budget"]==2
    assert sf["entity_relation_working_set_owner_row_local"] is True and sf["candidate_residual_explicit_row_mapping"] is True
    assert sf["heuristic_social_guidance_enabled"] is False and sf["autonomy_recovery_enabled_by_default"] is False
    assert sf["clone_deep_owner_copy_path_present"] is True and sf["masked_full_sha_only_masks_learned_arrays"] is True
    assert sf["objective_item_global_allocator_present"] is True and sf["objective_item_absolute_identity_or_sequence_exposed_as_neural_value"] is False
    assert sf["frozen_invalid_treated_owner"]=="65:1000000088" and sf["frozen_invalid_first_divergent_owner"]=="9:1000000016" and sf["frozen_invalid_first_divergence_record"]==0
    assert sf["frozen_invalid_Y_action_learned"]==2 and sf["frozen_invalid_Y_action_neutral"]==3 and sf["frozen_invalid_X_action_both"]==7
    assert pr["candidate_verdicts"]=={"C0_same_target_rerun":"REJECT","C1_skip_unrelated_owner_first_divergence":"REJECT","C2_cross_owner_any_divergence_is_mediation":"HYPOTHESIS_ONLY_NOT_ADMITTED","C3_objective_item_allocator_repair":"NOT_ADMITTED_INSUFFICIENT_CAUSAL_EVIDENCE","C4_disable_microsteps_workingset_candidate_route":"REJECT_BROAD_SCIENCE_CHANGE","C5_fresh_policy_phase_causal_trace":"ADMIT"}
    ft=pr["fresh_trace_contract"]
    assert ft["study_local_observer_only"] is True and ft["sampled_policy_credit_unchanged"] is True and ft["first_persistent_write_anchor_unchanged"] is True and ft["same_owner_B2_unchanged"] is True
    assert ft["full_selection_panel_required"] is False and ft["full_B3_B4_continuation_required"] is False and ft["fresh_target_required"] is True
    for field in ["subject_vm_action_potentials","genetic_logits","subject_vm_logits","combined_logits","action_mask","categorical_probabilities","rng_key_components_and_uniform","sampled_action","canonical_intent","per_row_cognitive_selection_summary","per_row_candidate_route_summary"]:
        assert field in ft["capture_fields"]
    assert set(ft["classifications"])=={"SUBJECT_VM_POTENTIAL_DIVERGENCE","GENETIC_OR_OTHER_POLICY_LOGIT_DIVERGENCE","COMBINED_LOGIT_OR_MASK_DIVERGENCE","SAMPLING_IDENTITY_OR_VALUE_DIVERGENCE","SAMPLED_ACTION_DIVERGENCE","POST_POLICY_INTENT_DIVERGENCE","NO_POLICY_PHASE_DIVERGENCE"}
    assert pr["selection_gate_status"]=="HOLD_IDENTIFIABILITY_POLICY_PHASE_TRACE_REQUIRED" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="POLICY_PHASE_CAUSAL_TRACE_DIAGNOSTIC_ADMITTED_ZERO_SIM" and ev["simulation_runs"]==0
    assert ev["same_owner_B2_preserved"] is True and ev["cross_owner_mediation_admitted"] is False and ev["fresh_trace_diagnostic_admitted"] is True and ev["historical_152xxx_reassessment"] is False
    assert ev["latent_ownership_implementation_authorized"] is False and ev["correlated_mutation_implementation_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="SOURCE_REVIEW_COMPLETE_FRESH_POLICY_PHASE_CAUSAL_TRACE_DIAGNOSTIC_AUTHORIZED" and de["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"



def test_v0363_fresh_policy_phase_trace_preregistration_target_is_preserved_historically() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-POLICY-PHASE-CAUSAL-TRACE-V1"
    source="docs/迭代/v0.363_sampled_policy_cross_owner_policy_phase_trace预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/target.json"
    target_identity="14048a11ccf03cac8140b78426fac22a16e170ba46d6635042ed0755a376e2f0"
    target_file_sha="ece89b889c8b9035efa3f198dc182a61769b86002f706d6e95a00c9e14c3da94"
    next_p0="EXECUTE_FRESH_SAMPLED_POLICY_CROSS_OWNER_POLICY_PHASE_CAUSAL_TRACE_V1"
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    x=experiments[rid]; pr=x["protocol"]
    assert x["parent_experiment_id"]=="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-POLICY-PHASE-CAUSAL-TRACE-REVIEW"
    assert pr["target_path"]==target_rel and pr["target_identity"]==target_identity and pr["target_file_sha256"]==target_file_sha
    assert pr["runtime_baseline_version"]=="0.263.0" and pr["source_identity_count"]==32
    assert pr["fresh_seed_family"]=="287xxx" and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]["structure_candidate_seeds"]==list(range(287101,287125))
    assert pr["fresh_seed_groups"]["world_seeds"]==list(range(287201,287217))
    assert pr["fresh_seed_groups"]["assignment_seeds"]==list(range(287301,287317))
    assert pr["structure_panel"]=={
        "static_positive_supply":55,
        "selected_count":24,
        "selected_unique_hashes":24,
        "selected_panel_sha256":"0155b7384359372556360eec1021a11ee3da7fdb0bb14886c1e82385ccb54c41",
    }
    sc=pr["source_search_contract"]
    assert sc["ticks_max"]==256 and sc["generation_requirement"]==1
    assert sc["owner_lifetime_first_persistent_write_only"] is True and sc["quantized_nonpersistent_is_not_write"] is True
    assert sc["predeath_capture"] is True and sc["no_survivor_skip"] is True
    assert sc["anchor_tie_break"]=="earliest world tick, then lexicographic numeric (entity_id, subject_id) among generation>=1 branchable owner-lifetime first persistent writers"
    bc=pr["branch_contract"]
    assert bc["treated_owner_count"]==1 and bc["trusted_clone_exact"] is True and bc["scoped_neutralization"] is True
    assert bc["future_learning_enabled_both_branches"] is True and bc["post_intervention_ticks"]==1
    assert bc["categorical_sampling_trace_exact_runtime_kernel"] is True and bc["categorical_sampling_trace_observation_only"] is True
    assert bc["same_owner_B2_preserved_for_future_selection"] is True
    assert bc["policy_trace_layer_order"][-4:]==["uniform_draw","draw_index","sampled_action","canonical_intent"]
    dc=pr["diagnostic_contract"]
    assert dc["earliest_layer_only_for_primary_classification"] is True and dc["treated_vs_cross_owner_reported"] is True
    assert dc["no_selection_gate"] is True and dc["no_fitness_or_reproduction_endpoint"] is True and dc["no_cross_owner_divergence_auto_mediation"] is True
    assert dc["no_opportunity_is_censor_not_negative"] is True
    assert set(dc["fail_closed_invalid_statuses"])=={
        "OWNER_COHORT_DIVERGENCE",
        "PROBABILITY_DIVERGENCE_WITHOUT_LOGIT_OR_MASK_DIVERGENCE",
        "SAMPLING_IDENTITY_DIVERGENCE_WITHOUT_SAMPLING_INPUT_DIVERGENCE",
        "SAMPLED_ACTION_DIVERGENCE_WITHOUT_UPSTREAM_TRACE",
        "CANONICAL_INTENT_DIVERGENCE_WITHOUT_UPSTREAM_POLICY_TRACE",
    }
    mp=pr["mechanical_preflight"]
    assert mp["preregistration_simulation_runs"]==0 and mp["synthetic_and_static_tests_passed"]==16
    assert mp["static_candidate_positive_total"]==55 and mp["selected_static_unique_count"]==24 and mp["shared_runtime_change"] is False
    ec=pr["execution_contract"]
    assert ec["world_count"]==16 and ec["world_process_isolation"] is True and ec["max_workers_allowed"]==[0,16]
    assert ec["single_use_result_root"] is True and ec["runner_scientific_assessment"] is False and ec["independent_raw_only_assessment"] is True and ec["single_use_assessment"] is True
    assert ec["mechanical_completeness_before_assessment"]=={"final_worlds":16,"observation_reports":16,"world_manifests":16,"partials":0}
    assert pr["result_root_absent_at_preregistration"] is True and pr["historical_152xxx_reassessment"] is False
    assert pr["same_owner_B2_preserved"] is True and pr["cross_owner_mediation_admitted"] is False
    assert pr["selection_qualification"] is False and pr["baseline_promotion_authorized"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_POLICY_PHASE_TRACE_V1_NO_EXECUTION" and ev["simulation_runs"]==0
    assert ev["target_identity"]==target_identity and ev["target_file_sha256"]==target_file_sha and ev["source_identity_count"]==32
    assert ev["fresh_seed_family"]=="287xxx" and ev["world_count"]==16 and ev["source_search_ticks_max"]==256 and ev["post_intervention_ticks"]==1
    assert ev["synthetic_and_static_tests_passed"]==16 and ev["same_owner_B2_preserved"] is True and ev["cross_owner_mediation_admitted"] is False
    de=decisions[dec]
    assert de["status"]=="PREREGISTRATION_COMPLETE_FRESH_POLICY_PHASE_TRACE_V1_EXECUTION_SEPARATE_UNIT" and de["next_p0"]==next_p0
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()==target_file_sha
    target_doc=json.loads(target.read_text(encoding="utf-8"))
    assert target_doc["canonical_sha256"]==target_identity and len(target_doc["source_identity"])==32
    for item in target_doc["source_identity"]:
        _assert_frozen_source_identity(item)



def test_v0364_policy_phase_trace_result_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-POLICY-PHASE-CAUSAL-TRACE-V1"
    source="docs/迭代/v0.364_sampled_policy_cross_owner_policy_phase_trace结果与下一步.md"
    result_doc="docs/results/SUBJECT_NN_SAMPLED_POLICY_CROSS_OWNER_POLICY_PHASE_TRACE_V1.md"
    evid=f"EVID-{rid}-PANEL"; dec=f"DEC-{rid}-PANEL"
    next_p0="PREREGISTER_FRESH_BOUNDED_MULTI_TICK_SAMPLED_ACTION_DIVERGENCE_TRACE_DIAGNOSTIC"
    x=experiments[rid]; pr=x["protocol"]; er=pr["execution_result"]
    assert x["status"]=="COMPLETE_DIAGNOSTIC_TREATED_OWNER_SUBJECT_VM_LOGIT_LOCALIZED_NO_CROSS_OWNER_FIRST"
    assert x["evidence_class"]=="DEVELOPMENT_PROBE" and x["source_doc"]==source
    assert er["status"]=="COMPLETE_DIAGNOSTIC" and er["source_commit"]=="d4cc74ddd8cdc34041f7d85435b1c20e536f9f14"
    assert er["requested_max_workers"]==16 and er["controller_rc"]==0 and er["assessor_rc"]==0
    assert er["final_world_count"]==16 and er["partial_world_count"]==0 and er["observation_report_count"]==16 and er["world_manifest_count"]==16
    assert er["nonempty_child_stderr_count"]==0 and er["independent_assessment_runs"]==1
    assert er["complete_diagnostic_worlds"]==16 and er["censored_no_opportunity_worlds"]==0 and er["invalid_worlds"]==0
    assert er["first_layer_counts"]=={"subject_vm_logits":11,"none":5}
    assert er["treated_owner_first_worlds"]==11 and er["cross_owner_first_worlds"]==0 and er["no_policy_phase_divergence_worlds"]==5
    assert er["sampled_action_divergence_worlds"]==0 and er["canonical_intent_divergence_worlds"]==0
    assert er["panel_canonical_sha256"]=="eb20ebe03c61871ba0e99465178c59ba209dc0aca1e62a14cdead3702a9eef4d"
    assert er["panel_file_sha256"]=="5583af0f8c28f30e648889093dda0712ca48f01bd6cbe28afeeb8af5104b23ba"
    assert er["artifact_manifest_canonical_sha256"]=="4431ce959182635751763b58b8715cb0a9721f8d862993defc02abe9430399a2"
    assert er["artifact_manifest_file_sha256"]=="70605f787ed48cf5da8c4ff2972e19a15f599ec7f8cfc80cc7de3c1c5e264918"
    assert er["selection_qualification"] is False and er["baseline_promotion_authorized"] is False and er["distributed_mediation_claimed"] is False
    assert er["resume_or_rerun_authorized"] is False and er["reassessment_authorized"] is False
    assert pr["selection_gate_status"]=="HOLD_ACTION_DIVERGENCE_PHASE_NOT_YET_OBSERVED" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="COMPLETE_DIAGNOSTIC_TREATED_OWNER_SUBJECT_VM_LOGIT_LOCALIZED_NO_CROSS_OWNER_FIRST"
    assert ev["simulation_runs"]==16 and ev["complete_final_world_artifacts"]==16 and ev["partial_world_artifacts"]==0 and ev["independent_assessment_runs"]==1
    assert ev["first_layer_counts"]=={"subject_vm_logits":11,"none":5} and ev["treated_owner_first_worlds"]==11 and ev["cross_owner_first_worlds"]==0
    assert ev["sampled_action_divergence_worlds"]==0 and ev["canonical_intent_divergence_worlds"]==0
    assert source in ev["artifacts"] and result_doc in ev["artifacts"]
    de=decisions[dec]
    assert de["status"]=="DIAGNOSTIC_COMPLETE_TREATED_OWNER_LOGIT_LOCALIZED_BOUNDED_MULTI_TICK_ACTION_TRACE_NEXT" and de["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    # The frozen v0.363 target remains byte-exact after execution/result closeout.
    target=ROOT/"studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/target.json"
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="ece89b889c8b9035efa3f198dc182a61769b86002f706d6e95a00c9e14c3da94"



def test_v0365_bounded_multi_tick_action_trace_preregistration_is_frozen_history() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-BOUNDED-ACTION-DIVERGENCE-TRACE-V2"
    target_rel="studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v2/target.json"
    target_identity="23b781ae439bffa251ca024779f6f110bf2c5274779476d58846c1f9f7fab19e"
    target_file_sha="acdf96d90fc8a9cb17817d21a37f09051d4afe557eda1b4052e2e810511d1b77"
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="EXPERIMENT" and x["new_mechanism"] is False
    assert pr["target_path"]==target_rel and pr["target_identity"]==target_identity and pr["target_file_sha256"]==target_file_sha
    assert pr["runtime_baseline_version"]=="0.263.0" and pr["source_identity_count"]==36
    assert pr["fresh_seed_family"]=="317xxx" and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]["structure_candidate_seeds"]==list(range(317101,317125))
    assert pr["fresh_seed_groups"]["world_seeds"]==list(range(317201,317217))
    assert pr["fresh_seed_groups"]["assignment_seeds"]==list(range(317301,317317))
    assert pr["structure_panel"]=={
        "static_positive_supply":65,
        "selected_count":24,
        "selected_unique_hashes":24,
        "selected_panel_sha256":"499496bcefcf95dc4c97d4e6f01db86774601a2a316b0ad4df059c7ed8a86af2",
    }
    assert pr["source_search_contract"]["ticks_max"]==256 and pr["source_search_contract"]["generation_requirement"]==1
    bc=pr["branch_contract"]
    assert bc["treated_owner_count"]==1 and bc["trusted_clone_exact"] is True and bc["scoped_neutralization"] is True
    assert bc["future_learning_enabled_both_branches"] is True and bc["post_intervention_ticks"]==16
    assert bc["fixed_horizon_not_outcome_tuned"] is True and bc["stop_on_first_sampled_action_or_canonical_intent_divergence"] is True and bc["no_horizon_extension_after_no_action"] is True
    assert bc["same_owner_B2_preserved_for_future_selection"] is True
    dc=pr["diagnostic_contract"]
    assert dc["primary_endpoint"]=="first sampled Action or canonical intent divergence within 16 post-intervention ticks"
    assert dc["bounded_no_action_status"]=="COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON" and dc["bounded_no_action_is_not_selection_negative"] is True
    assert dc["no_selection_gate"] is True and dc["no_fitness_or_reproduction_endpoint"] is True and dc["no_cross_owner_divergence_auto_mediation"] is True
    assert pr["lineage_regressions"]=={"v2_key_helper_ast_exact_to_v1_count":14,"v1_one_tick_result_parent":True,"shared_runtime_change":False}
    assert pr["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":25,"static_candidate_positive_total":65,"selected_static_unique_count":24,"source_identity_count":36,"shared_runtime_change":False}
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_BOUNDED_ACTION_TRACE_V2_NO_EXECUTION" and ev["simulation_runs"]==0
    assert ev["target_identity"]==target_identity and ev["target_file_sha256"]==target_file_sha and ev["source_identity_count"]==36
    assert ev["fresh_seed_family"]=="317xxx" and ev["world_count"]==16 and ev["post_intervention_ticks"]==16
    de=decisions[dec]
    assert de["status"]=="PREREGISTRATION_COMPLETE_FRESH_BOUNDED_ACTION_TRACE_V2_EXECUTION_SEPARATE_UNIT"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()==target_file_sha
    payload=json.loads(target.read_text(encoding="utf-8"))
    assert payload["canonical_sha256"]==target_identity and len(payload["source_identity"])==36
    assert payload["branch_contract"]["post_intervention_ticks"]==16
    for item in payload["source_identity"]:
        path=ROOT/item["path"]
        assert path.is_file(),item["path"]
        _assert_frozen_source_identity(item)


def test_v0366_bounded_action_trace_transport_halt_is_frozen_and_science_unassessed() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-BOUNDED-ACTION-DIVERGENCE-TRACE-V2"
    evid=f"EVID-{rid}-EXECUTION-HALTED"; dec=f"DEC-{rid}-EXECUTION-HALTED"
    x=experiments[rid]; pr=x["protocol"]; er=pr["execution_result"]
    assert x["status"]=="EXECUTION_HALTED_EXTERNAL_CONTROLLER_TRANSPORT_NO_ASSESSMENT_FRESH_TARGET_REQUIRED"
    assert er["source_commit"]=="b7325f784402b0e07371286237272ed2248b3526" and er["requested_max_workers"]==16
    assert er["final_world_count"]==0 and er["partial_world_count"]==16
    assert er["final_raw_report_count"]==0 and er["final_world_manifest_count"]==0
    assert er["child_stdout_log_count"]==16 and er["child_stderr_log_count"]==16
    assert er["nonempty_child_stdout_count"]==0 and er["nonempty_child_stderr_count"]==0
    assert er["controller_pid_sentinel_present"] is True and er["controller_rc_sentinel_present"] is False
    assert er["panel_report_exists"] is False and er["artifact_manifest_exists"] is False and er["independent_assessment_runs"]==0
    assert er["scientific_verdict"]=="NONE_EXECUTION_HALTED_BEFORE_PANEL" and er["partial_science_read"] is False
    assert er["resume_or_rerun_authorized"] is False and er["reassessment_authorized"] is False and er["horizon_extension_authorized"] is False
    assert er["target_identity_family_retired"] is True and er["same_owner_B2_changed"] is False
    ev=evidence[evid]
    assert ev["status"]=="HALTED_EXTERNAL_CONTROLLER_TRANSPORT_ASSESSMENT_FORBIDDEN_NO_SCIENTIFIC_VERDICT"
    assert ev["final_worlds"]==0 and ev["partial_worlds"]==16 and ev["independent_assessment_runs"]==0
    assert ev["partial_science_read"] is False and ev["resume_or_rerun_authorized"] is False and ev["target_identity_family_retired"] is True
    assert decisions[dec]["status"]=="EXECUTION_HALTED_EXTERNAL_CONTROLLER_TRANSPORT_REVIEW_REQUIRED_FRESH_TARGET_ONLY"
    target=ROOT/"studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v2/target.json"
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="acdf96d90fc8a9cb17817d21a37f09051d4afe557eda1b4052e2e810511d1b77"


def test_v0367_full_fd_detached_controller_transport_review_is_frozen_and_science_neutral() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-SAMPLED-POLICY-BOUNDED-ACTION-TRACE-CONTROLLER-TRANSPORT-REVIEW"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["status"]=="COMPLETE_FULL_FD_DETACHED_CONTROLLER_TRANSPORT_ADMITTED_FRESH_TARGET_REQUIRED"
    assert pr["simulation_runs_authorized"]==0 and pr["shared_runtime_change"] is False and pr["study_science_change"] is False
    assert pr["historical_317xxx_partial_science_read"] is False and pr["v0366_target_reuse_authorized"] is False and pr["v0366_assessment_authorized"] is False
    tr=pr["admitted_transport"]
    assert tr["launcher"]=="setsid -f bash -lc" and tr["outer_stdin"]=="/dev/null"
    assert tr["outer_stdout_redirect_required"] is True and tr["outer_stderr_redirect_required"] is True
    assert tr["independent_short_polling_only"] is True and tr["session_observe_for_controller_forbidden"] is True
    assert tr["max_workers"]==16 and tr["transport_scientific_identity"] is False
    ev=evidence[f"EVID-{rid}"]
    assert ev["status"]=="FULL_FD_DETACHED_CONTROLLER_TRANSPORT_MECHANICALLY_ADMITTED_ZERO_SIM" and ev["simulation_runs"]==0
    assert decisions[f"DEC-{rid}"]["status"]=="SOURCE_REVIEW_COMPLETE_FULL_FD_DETACHED_TRANSPORT_FRESH_REPLACEMENT_AUTHORIZED"


def test_v0368_fresh_v3_bounded_action_trace_preregistration_is_frozen_history_and_target_exact() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-BOUNDED-ACTION-DIVERGENCE-TRACE-V3"
    target_rel="studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/target.json"
    target_identity="38239dd1eee2f839d65b1d8a937cf2ae2c6ab1902f8a7a670654f82e6f484640"
    target_file_sha="a5adf9ad680f52a89bbd812c2c9444362e76f0cb4581514499808d65caeebe91"
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="EXPERIMENT" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="SUBJECT-NN-SAMPLED-POLICY-BOUNDED-ACTION-TRACE-CONTROLLER-TRANSPORT-REVIEW"
    assert pr["target_path"]==target_rel and pr["target_identity"]==target_identity and pr["target_file_sha256"]==target_file_sha
    assert pr["runtime_baseline_version"]=="0.263.0" and pr["source_identity_count"]==43
    assert pr["fresh_seed_family"]=="318xxx" and pr["fresh_seed_collisions"]==0
    assert pr["structure_panel"]=={"static_positive_supply":59,"selected_count":24,"selected_unique_hashes":24,"selected_panel_sha256":"6cc50e2a3180156540fed9385932b808f82fd7663b0f25ed2d7129b3f691073b"}
    assert pr["lineage_regressions"]=={"v3_key_helper_ast_exact_to_v2_count":14,"v2_science_protocol_exact":True,"shared_runtime_change":False}
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_BOUNDED_ACTION_TRACE_V3_NO_EXECUTION" and ev["simulation_runs"]==0
    assert ev["target_identity"]==target_identity and ev["target_file_sha256"]==target_file_sha and ev["source_identity_count"]==43
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_FRESH_BOUNDED_ACTION_TRACE_V3_EXECUTION_SEPARATE_UNIT"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()==target_file_sha
    payload=json.loads(target.read_text(encoding="utf-8"))
    assert payload["canonical_sha256"]==target_identity and len(payload["source_identity"])==43
    for item in payload["source_identity"]:
        path=ROOT/item["path"]
        assert path.is_file(),item["path"]
        _assert_frozen_source_identity(item)


def test_v0369_v3_bounded_action_trace_result_is_frozen_history() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-BOUNDED-ACTION-DIVERGENCE-TRACE-V3"
    x=experiments[rid]; er=x["protocol"]["execution_result"]
    assert x["status"]=="COMPLETE_DIAGNOSTIC_TREATED_OWNER_ACTION_MANIFESTATION_NO_CROSS_OWNER_FIRST"
    assert er["source_commit"]=="a887bcccbc0aeebf8c3771b92ef90def15d9fab2" and er["controller_rc"]==0 and er["assessor_rc"]==0
    assert er["final_world_count"]==16 and er["partial_world_count"]==0 and er["independent_assessment_runs"]==1
    assert er["action_divergence_worlds"]==5 and er["bounded_no_action_divergence_worlds"]==11
    assert er["treated_owner_action_first_worlds"]==5 and er["cross_owner_action_first_worlds"]==0 and er["mixed_owner_action_first_worlds"]==0
    assert er["first_policy_contains_cross_owner_worlds"]==6 and er["action_crossing_worlds_with_cross_owner_in_first_policy_set"]==3
    assert er["selection_qualification"] is False and er["same_owner_B2_changed"] is False
    ev=evidence[f"EVID-{rid}-PANEL"]
    assert ev["simulation_runs"]==16 and ev["action_divergence_worlds"]==5 and ev["treated_owner_action_first_worlds"]==5 and ev["cross_owner_action_first_worlds"]==0
    assert decisions[f"DEC-{rid}-PANEL"]["status"]=="DIAGNOSTIC_COMPLETE_TREATED_OWNER_ACTION_MANIFESTATION_FRESH_INTEGRATED_SELECTION_RETURN_REVIEW_NEXT"
    target=ROOT/"studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v3/target.json"
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="a5adf9ad680f52a89bbd812c2c9444362e76f0cb4581514499808d65caeebe91"


def test_v0370_integrated_selection_return_review_is_frozen_history_and_zero_sim() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-INTEGRATED-SELECTION-RETURN-AFTER-ACTION-OWNER-LOCALIZATION-REVIEW"
    source="docs/迭代/v0.370_fresh_integrated_Selection_return_after_Action_owner_localization_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="PREREGISTER_FRESH_SAMPLED_POLICY_INTEGRATED_B2_B4_V3_COMPACT_POLICY_SIDECAR"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["status"]=="COMPLETE_SOURCE_REVIEW_INTEGRATED_V3_COMPACT_POLICY_SIDECAR_PREREGISTRATION_ALLOWED"
    assert x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="SUBJECT-NN-SAMPLED-POLICY-CROSS-OWNER-BOUNDED-ACTION-DIVERGENCE-TRACE-V3" and x["source_doc"]==source
    assert pr["simulation_runs_authorized"]==0 and pr["historical_152xxx_reassessment_authorized"] is False and pr["historical_318xxx_rerun_or_reassessment_authorized"] is False
    assert pr["shared_runtime_change"] is False and pr["new_runtime_mechanism_authorized"] is False
    assert pr["same_owner_B2_preserved"] is True and pr["sampled_action_replaces_B2"] is False and pr["cross_owner_mediation_admitted"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    pd=pr["parent_diagnostic"]
    assert pd["v3_action_divergence_worlds"]==5 and pd["v3_bounded_no_action_worlds"]==11 and pd["v3_treated_owner_action_first_worlds"]==5 and pd["v3_cross_owner_action_first_worlds"]==0
    sc=pr["integrated_science_preserved"]
    assert sc["panel_count"]==2 and sc["structures_per_panel"]==24 and sc["pairs_per_panel"]==12 and sc["world_blocks_per_panel"]==4 and sc["ticks"]==256
    assert sc["all_blocks_ITT"] is True and sc["reciprocal_assignments"] is True and sc["sampled_policy_eligibility"] is True
    assert sc["B2"]=="first canonical-intent divergence belongs to treated owner set" and sc["B3_B4"]=="same stable owner; B4 accepted reproduction within T"
    side=pr["compact_policy_sidecar"]
    assert side["study_local_observation_only"] is True and side["persistent_categorical_trace_writer_enabled"] is False and side["stateless_rng_recomputation"] is True
    assert side["draw_index"]==0 and side["stable_entity_ids_used"] is True and side["recomputed_action_must_equal_runtime_action"] is True
    assert side["mismatch_status"]=="INVALID_OBSERVER_RECOMPUTED_ACTION_MISMATCH" and side["sidecar_raw_inconsistency_fail_closed"] is True and side["sidecar_changes_selection_support_definition"] is False
    cost=pr["artifact_cost_audit"]
    assert cost["historical_integrated_result_root_approx_mb"]==819 and cost["historical_raw_report_count"]==32 and cost["historical_mediation_branches"]==96 and cost["historical_anchored_branches"]==23 and cost["historical_branch_records"]==4238 and cost["historical_max_records_per_branch"]==227
    assert cost["persistent_full_categorical_trace_rejected"] is True and cost["raw_schema_compression_deferred"] is True
    assert len(pr["required_lineage_regressions"])==9
    tr=pr["operational_transport_contract"]
    assert tr["launcher"]=="setsid -f bash -lc" and tr["outer_stdin"]=="/dev/null" and tr["outer_stdout_redirect_required"] is True and tr["outer_stderr_redirect_required"] is True
    assert tr["independent_short_polling_only"] is True and tr["session_observe_for_controller_forbidden"] is True and tr["formal_max_workers"]==16 and tr["transport_scientific_identity"] is False
    cv=pr["candidate_verdicts"]
    assert cv["C4_PROTOCOL_EXACT_INTEGRATED_SCIENCE_COMPACT_POLICY_SIDECAR_FULL_FD"]=="ADMITTED_NEXT_PREREGISTRATION"
    assert cv["C0_RESTORE_OR_REASSESS_152XXX"].startswith("REJECTED") and cv["C1_RELAX_B2_TO_ANY_CROSS_OWNER_FIRST_INTENT"].startswith("REJECTED") and cv["C2_IMPLEMENT_LATENT_OR_DISTRIBUTED_OWNER_NOW"].startswith("REJECTED") and cv["C3_COPY_V3_PERSISTENT_CATEGORICAL_TRACE_TO_INTEGRATED"].startswith("REJECTED")
    assert pr["fresh_family_required"] is True and pr["selection_gate_status"]=="HOLD_FRESH_INTEGRATED_V3_PREREGISTRATION_REQUIRED" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="COMPLETE_SOURCE_REVIEW_INTEGRATED_V3_COMPACT_POLICY_SIDECAR_PREREGISTRATION_ALLOWED" and ev["simulation_runs"]==0
    assert ev["same_owner_B2_preserved"] is True and ev["persistent_categorical_trace_writer_admitted"] is False and ev["stateless_rng_sidecar_admitted"] is True and ev["recomputed_action_exact_match_required"] is True
    assert decisions[dec]["status"]=="SOURCE_REVIEW_COMPLETE_PROTOCOL_EXACT_INTEGRATED_V3_COMPACT_SIDECAR_PREREGISTRATION_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"



def test_v0371_fresh_integrated_v3_preregistration_is_frozen_history_and_target_exact() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V3"
    source="docs/迭代/v0.371_fresh_integrated_B2_B4_v3_compact_policy_sidecar预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_integrated_v3/target.json"
    target_identity="26178b0db84cc57bd701f34a48f60ee4648de5388234d88f20ff8aac74da0015"
    target_file_sha="eb90ce747286c25bd379caa9b99df9ea1a0da98b90eac413acc2421d2cab97ca"
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    next_p0="EXECUTE_FRESH_SAMPLED_POLICY_INTEGRATED_B2_B4_V3_COMPACT_POLICY_SIDECAR"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="EXPERIMENT" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="SUBJECT-NN-SAMPLED-POLICY-INTEGRATED-SELECTION-RETURN-AFTER-ACTION-OWNER-LOCALIZATION-REVIEW"
    assert pr["target_path"]==target_rel and pr["target_identity"]==target_identity and pr["target_file_sha256"]==target_file_sha and pr["source_identity_count"]==51
    assert pr["runtime_baseline_version"]=="0.263.0" and pr["fresh_seed_family"]=="320xxx" and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]["P1_structure_candidate_seeds"]==list(range(320101,320125))
    assert pr["fresh_seed_groups"]["P2_structure_candidate_seeds"]==list(range(320125,320149))
    assert pr["fresh_seed_groups"]["world_seeds"]==list(range(320201,320209))
    assert pr["fresh_seed_groups"]["assignment_seeds"]==list(range(320301,320309))
    assert pr["fresh_seed_groups"]["replacement_seeds"]==list(range(320401,320409))
    assert pr["fresh_seed_groups"]["branch_schedule_seeds"]==list(range(320501,320505))
    assert pr["rejected_fresh_family"]=={"family":"319xxx","tracked_independent_token":319515,"path":"docs/迭代/v0.70/D3L_GPU_MEMORY_FAILURE_ANALYSIS.json"}
    assert pr["structure_panels"]["P1"]=={"static_positive_supply":64,"selected_count":24,"selected_unique_hashes":24,"selected_panel_sha256":"3362aa6477ef73893902d742ca5912ea71e17bce92d47a49ebbbee40249709e7"}
    assert pr["structure_panels"]["P2"]=={"static_positive_supply":55,"selected_count":24,"selected_unique_hashes":24,"selected_panel_sha256":"ca9ab96c4ccd4d7ab082db50c3e0116b515d4f516b9598dacdc1e1d38126ff82"}
    sc=pr["integrated_science_contract"]
    assert sc["panel_count"]==2 and sc["structures_per_panel"]==24 and sc["pairs_per_panel"]==12 and sc["world_blocks_per_panel"]==4 and sc["ticks"]==256
    assert sc["all_blocks_ITT"] is True and sc["same_owner_B2_B3_B4"] is True and sc["sampled_action_replaces_B2"] is False
    assert sc["B2"]=="first canonical-intent divergence belongs to treated owner set" and sc["integrated_selection_support_definition_unchanged"] is True
    side=pr["compact_policy_sidecar"]
    assert side["study_local_observation_only"] is True and side["persistent_categorical_trace_writer_enabled"] is False and side["stateless_rng_recomputation"] is True
    assert side["draw_index"]==0 and side["stable_entity_ids_used"] is True and side["recomputed_action_must_equal_runtime_action"] is True
    assert side["mismatch_status"]=="INVALID_OBSERVER_RECOMPUTED_ACTION_MISMATCH" and side["sidecar_raw_inconsistency_fail_closed"] is True and side["sidecar_changes_selection_support_definition"] is False
    assert pr["mechanical_preflight"]=={"preregistration_simulation_runs":0,"synthetic_and_static_tests_passed":36,"parent_v2_regression_tests_passed":32,"P1_static_positive_supply":64,"P2_static_positive_supply":55,"source_identity_count":51,"shared_runtime_change":False}
    ec=pr["execution_contract"]
    assert ec["arm_count"]==32 and ec["max_workers_allowed"]==[0,16] and ec["formal_max_workers"]==16 and ec["single_use_result_root"] is True
    assert ec["runner_scientific_assessment"] is False and ec["independent_raw_only_assessment"] is True and ec["single_use_assessment"] is True and ec["resume_or_rerun"] is False and ec["reassessment"] is False
    tr=pr["operational_transport_contract"]
    assert tr["launcher"]=="setsid -f bash -lc" and tr["outer_stdin"]=="/dev/null" and tr["outer_stdout_redirect_required"] is True and tr["outer_stderr_redirect_required"] is True
    assert tr["independent_short_polling_only"] is True and tr["session_observe_for_controller_forbidden"] is True and tr["formal_max_workers"]==16 and tr["transport_scientific_identity"] is False
    assert pr["result_root_absent_at_preregistration"] is True and pr["future_runner_log_dir_absent_at_preregistration"] is True and pr["future_controller_paths_absent_at_preregistration"] is True
    assert pr["historical_152xxx_reuse"] is False and pr["historical_318xxx_reuse"] is False and pr["same_owner_B2_preserved"] is True and pr["cross_owner_mediation_admitted"] is False
    assert pr["selection_qualification"] is False and pr["baseline_promotion_authorized"] is False and pr["shared_runtime_change"] is False and pr["new_neural_capability"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_INTEGRATED_B2_B4_V3_COMPACT_POLICY_SIDECAR_NO_EXECUTION" and ev["simulation_runs"]==0
    assert ev["target_identity"]==target_identity and ev["target_file_sha256"]==target_file_sha and ev["source_identity_count"]==51
    assert ev["P1_static_positive_supply"]==64 and ev["P2_static_positive_supply"]==55 and ev["synthetic_and_static_tests_passed"]==36 and ev["parent_v2_regression_tests_passed"]==32
    assert ev["same_owner_B2_preserved"] is True and ev["stateless_rng_sidecar_admitted"] is True and ev["persistent_categorical_trace_writer_admitted"] is False and ev["recomputed_action_exact_match_required"] is True
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_FRESH_INTEGRATED_B2_B4_V3_EXECUTION_SEPARATE_UNIT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()==target_file_sha
    payload=json.loads(target.read_text(encoding="utf-8"))
    assert payload["canonical_sha256"]==target_identity and len(payload["source_identity"])==51
    assert payload["mediation_contract"]["B2"]=="first canonical-intent divergence belongs to treated owner set" and payload["mediation_contract"]["B2_B4_same_owner"] is True
    assert payload["compact_policy_sidecar_contract"]["persistent_categorical_trace_writer_enabled"] is False and payload["compact_policy_sidecar_contract"]["recomputed_action_must_equal_runtime_action"] is True
    for item in payload["source_identity"]:
        path=ROOT/item["path"]
        assert path.is_file(),item["path"]
        _assert_frozen_source_identity(item)



def test_v0372_integrated_v3_repeated_cross_owner_fail_closed_is_frozen_history_after_v0373_audit() -> None:
    manifest=_json("state/governance_manifest.json"); experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}; evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}; decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}; hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V3"; source="docs/迭代/v0.372_fresh_integrated_B2_B4_v3_repeated_cross_owner_fail_closed.md"; result_doc="docs/results/SUBJECT_NN_SAMPLED_POLICY_INTEGRATED_B2_B4_V3_FAIL_CLOSED.md"; evid=f"EVID-{rid}-PANEL"; dec=f"DEC-{rid}-PANEL"; next_p0="REVIEW_REPEATED_CROSS_OWNER_CAUSAL_RESPONSIBILITY_AFTER_INTEGRATED_V3_FAIL_CLOSED"
    x=experiments[rid]; pr=x["protocol"]; er=pr["execution_result"]
    assert x["status"]=="INVALID_FAIL_CLOSED_REPEATED_FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH_CAUSAL_RESPONSIBILITY_REVIEW_REQUIRED" and x["evidence_class"]=="DEVELOPMENT_PROBE" and x["source_doc"]==source
    assert er["source_commit"]=="b673975f2edb590ca360a2442ee80de3ea0550de" and er["controller_rc"]==0 and er["assessor_rc"]==0 and er["requested_max_workers"]==er["resolved_max_workers"]==16 and er["outer_full_fd_detach"] is True
    assert er["final_arm_count"]==32 and er["partial_arm_count"]==0 and er["final_raw_report_count"]==32 and er["final_arm_manifest_count"]==32 and er["nonempty_child_stderr_count"]==0 and er["independent_assessment_runs"]==1
    assert er["panel_status"]=="INVALID_FAIL_CLOSED" and er["invalid_block_count"]==0 and er["invalid_branch_count"]==4 and er["identified_pair_count"]==0
    assert er["compact_policy_sidecar_integrity"]=="PASS" and er["sidecar_branches_checked"]==34
    assert er["branch_status_counts"]=={"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY":62,"EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE":21,"EVALUABLE_NO_COMPLETE_B0_B4_BRIDGE":9,"FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH":4}
    assert er["earliest_policy_layer_counts"]=={"subject_vm_logits":34} and er["earliest_policy_contains_treated_count"]==34 and er["earliest_policy_contains_cross_owner_count"]==1 and er["earliest_policy_cross_only_count"]==0
    assert er["canonical_intent_divergent_branch_count"]==13 and er["same_owner_first_intent_branch_count"]==9 and er["cross_owner_first_intent_branch_count"]==4 and er["cross_owner_first_intent_records"]==[3,9,16,19]
    assert len(er["invalid_branches"])==4 and all(item["paired_policy_rng_exact"] and item["recomputed_action_exact"] for item in er["invalid_branches"])
    assert er["P1_descriptive"]["primary_and_heredity_pair_ordinals"]==[3] and er["P2_descriptive"]["primary_and_heredity_pair_ordinals"]==[10]
    assert er["panel_canonical_sha256"]=="5019b827b796a9021bd7a4ec893d4b2d87273187e2427210fcda9d8537985717" and er["panel_file_sha256"]=="9240a42787d4e39a4f69985728f23a464d837fb1a42445a352948a7fedc2dae5"
    assert er["artifact_manifest_canonical_sha256"]=="730caf9267613f45a10a1f2c25ee279b4354422affc669d510476f28692a497e" and er["artifact_manifest_file_sha256"]=="c43dfbe17e0015e649eef6ef48357229cf44a41e97f52f630e639a8031dcb5d7"
    assert er["selection_qualification"] is False and er["baseline_promotion_authorized"] is False and er["same_owner_B2_changed"] is False and er["cross_owner_mediation_admitted"] is False and er["resume_or_rerun_authorized"] is False and er["reassessment_authorized"] is False and er["target_identity_family_retired"] is True and er["next_p0"]==next_p0
    ev=evidence[evid]; assert ev["status"]=="INVALID_FAIL_CLOSED_REPEATED_FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH_NO_SELECTION_VERDICT" and ev["simulation_runs"]==32 and ev["invalid_branch_count"]==4 and ev["compact_policy_sidecar_integrity"]=="PASS" and source in ev["artifacts"] and result_doc in ev["artifacts"]
    assert decisions[dec]["status"]=="INVALID_PANEL_REPEATED_CROSS_OWNER_FIRST_INTENT_CAUSAL_RESPONSIBILITY_SOURCE_REVIEW_NEXT" and decisions[dec]["next_p0"]==next_p0 and dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION"); by={item["id"]:item for item in issue["competing_explanations"]}; [(_ for _ in ()).throw(AssertionError()) for item in by.values() if evid not in item["evidence_ids"]]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}; assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY" and proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    target=ROOT/"studies/d1z_subject_vm_sampled_policy_selection_integrated_v3/target.json"; assert hashlib.sha256(target.read_bytes()).hexdigest()=="eb90ce747286c25bd379caa9b99df9ea1a0da98b90eac413acc2421d2cab97ca"



def test_v0373_candidate_residual_clone_checkpoint_parity_audit_is_frozen_history_after_repair() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-CANDIDATE-RESIDUAL-CLONE-CHECKPOINT-PARITY-AUDIT"
    source="docs/迭代/v0.373_repeated_cross_owner_candidate_residual_clone_parity_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"; next_p0="REPAIR_SUBJECT_VM_CANDIDATE_RESIDUAL_CLONE_CHECKPOINT_PARITY"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["status"]=="COMPLETE_SOURCE_AUDIT_CANDIDATE_RESIDUAL_CLONE_CHECKPOINT_PARITY_GAP_REPAIR_REQUIRED"
    assert x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False and x["source_doc"]==source
    assert x["parent_experiment_id"]=="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V3"
    assert pr["simulation_runs_authorized"]==0 and pr["simulation_step_calls"]==0 and pr["historical_320xxx_rerun_or_reassessment_authorized"] is False
    assert pr["shared_runtime_change"] is False and pr["new_runtime_mechanism_authorized"] is False
    assert pr["same_owner_B2_preserved"] is True and pr["cross_owner_mediation_admitted"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    core=pr["core_two_row_noninterference"]
    assert core=={"cases":12,"ticks_per_case":8,"passed":12,"perturbed_row_manifested":12,"other_row_byte_exact_cases":12,"production_config":True}
    adapter=pr["adapter_ordered_cognition_noninterference"]
    assert adapter["cases"]==adapter["passed"]==12 and adapter["ticks_per_case"]==8 and adapter["other_row_byte_exact_cases"]==12
    assert adapter["ordered_microsteps_per_tick"]==2 and adapter["candidate_feedback_exposures_per_tick"]==3 and adapter["production_subject_vm_action_potentials"] is True
    gap=pr["clone_parity_gap"]
    assert gap["causal_pending_field"]=="_staged_candidate_residuals" and gap["diagnostic_or_binding_companion_field"]=="last_staged_candidate_residuals"
    assert gap["next_activation_reads_pending_field"] is True and gap["one_shot_consumed_before_activation_execution"] is True
    assert gap["snapshot_state_preserves_pending"] is False and gap["restore_preserves_pending"] is False and gap["clone_preserves_pending"] is False
    assert gap["snapshot_false_equal_sweep_cases"]==gap["snapshot_false_equal_cases"]==12 and gap["source_pending_nonempty_cases"]==9 and gap["full_checkpoint_hash_can_false_pass"] is True
    reach=pr["structure12_reachability"]
    assert reach["candidate_feedback_segment"]==[29,32] and reach["feedback_node"]==1 and reach["feedback_port"]==29
    assert abs(reach["feedback_gate"]-0.7137380242347717)<1e-12
    assert reach["source_feedback_segment"]==[1.0,1.0,1.0,0.0] and reach["clone_feedback_segment"]==[0.0,0.0,0.0,0.0]
    assert abs(reach["source_node1_after_tick2"]-0.7253737449645996)<1e-12 and abs(reach["clone_node1_after_tick2"]-0.011635750532150269)<1e-12
    assert reach["output_path"]==[1,3,15] and reach["first_action_potential_divergence_tick"]==3 and abs(reach["max_abs_action_potential_difference"]-0.2780373990535736)<1e-12
    formal=pr["formal_overlap"]
    assert formal["invalid_branch_count"]==4 and formal["first_divergent_structure_indices"]==[12,12,12,12] and formal["all_first_divergent_are_structure12"] is True
    assert formal["treated_structure_indices"]==[9,8,9,19] and formal["treated_structures_read_candidate_residual_segment"] is False
    assert formal["formal_anchor_candidate_residual_payload_persisted"] is False and formal["branch_specific_residual_causation_claimed"] is False
    cv=pr["candidate_verdicts"]
    assert cv["C2_SHARED_RUNTIME_CLONE_CHECKPOINT_PARITY_REPAIR"]=="ADMITTED_NEXT_ENGINEERING_UNIT"
    assert cv["C0_IGNORE_PENDING_CANDIDATE_RESIDUAL"].startswith("REJECTED") and cv["C1_STUDY_LOCAL_HASH_PATCH"].startswith("REJECTED") and cv["C3_FRESH_INTEGRATED_TARGET_BEFORE_REPAIR"]=="REJECTED" and cv["C4_RELAX_B2_OR_IMPLEMENT_LATENT_OWNER"].startswith("REJECTED")
    repair=pr["repair_contract"]
    assert repair["preserve_pending_candidate_residual_in_current_runtime_schema"] is True and repair["restore_pending_candidate_residual"] is True and repair["clone_pending_candidate_residual"] is True
    assert repair["preserve_last_staged_candidate_residual"] is True and repair["legacy_missing_payload_restores_none"] is True and repair["copy_shared_mutable_arrays_forbidden"] is True
    assert repair["immediate_clone_exact_continuation_regression_required"] is True and repair["checkpoint_restore_before_consumption_regression_required"] is True and repair["one_shot_consumption_parity_regression_required"] is True
    assert repair["shared_runtime_full_validation_required"] is True and repair["engineering_version_epoch_required"] is True and repair["study_or_B2_change_authorized"] is False
    assert pr["selection_gate_status"]=="HOLD_PANEL_INVALID_TRUSTED_CLONE_EXACT_CONTINUATION_DEFECT" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="CANDIDATE_RESIDUAL_CLONE_CHECKPOINT_EXACT_CONTINUATION_GAP_CONFIRMED_ZERO_SIM" and ev["simulation_runs"]==0 and ev["simulation_step_calls"]==0
    assert ev["snapshot_false_equal_cases"]==12 and ev["source_pending_nonempty_cases"]==9 and ev["formal_first_divergent_structure12_count"]==4
    assert ev["formal_anchor_residual_payload_persisted"] is False and ev["branch_specific_causation_claimed"] is False and ev["same_owner_B2_preserved"] is True
    assert decisions[dec]["status"]=="SOURCE_AUDIT_COMPLETE_CANDIDATE_RESIDUAL_CLONE_CHECKPOINT_PARITY_REPAIR_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"



def test_v0374_candidate_residual_clone_checkpoint_repair_is_frozen_history_after_v0375_audit() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-CANDIDATE-RESIDUAL-CLONE-CHECKPOINT-PARITY-REPAIR"
    source="docs/迭代/v0.374_candidate_residual_clone_checkpoint_parity修复.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="REVIEW_FRESH_INTEGRATED_SELECTION_AFTER_CANDIDATE_RESIDUAL_CLONE_PARITY_REPAIR"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_SHARED_RUNTIME_CANDIDATE_RESIDUAL_CLONE_CHECKPOINT_PARITY_FULL_VALIDATED" and x["evidence_class"]=="ENGINEERING_COMPONENT" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="SUBJECT-NN-CANDIDATE-RESIDUAL-CLONE-CHECKPOINT-PARITY-AUDIT" and x["source_doc"]==source
    assert pr["simulation_runs"]==0 and pr["scientific_panel_runs"]==0 and pr["baseline_commit"]=="1f699dec"
    assert pr["baseline_engineering_version"]=="0.263.0" and pr["engineering_version"]=="0.264.0"
    assert pr["subject_vm_runtime_schema_before"]=="se-subject-vm-runtime-v24" and pr["subject_vm_runtime_schema_after"]=="se-subject-vm-runtime-v25"
    assert pr["current_checkpoint_fields"]==["candidate_residual_pending","candidate_residual_last_staged"]
    assert pr["clone_copies_owned_arrays"] is True and pr["restore_copies_owned_arrays"] is True
    assert pr["v24_and_older_missing_candidate_payload_restore_none"] is True and pr["v24_emission_carrier_lifecycle_pending_compatibility_preserved"] is True
    assert pr["pre_repair_direct_regression"]=={"passed":0,"failed":2} and pr["post_repair_direct_regression"]=={"passed":3,"failed":0}
    assert pr["focused_suite"]["passed"]==30 and pr["focused_suite"]["failed"]==0
    assert pr["full_validation_status"]=="COMPLETE_PASSED" and pr["full_validation_required"] is True and pr["shared_runtime_change"] is True and pr["checkpoint_schema_changed"] is True
    assert pr["full_validation_core_test_file_count"]==277 and pr["full_validation_planned_batch_count"]==60 and pr["full_validation_completed_batch_count"]==60 and pr["full_validation_shard_count"]==5
    assert pr["full_validation_nonzero_batch_count"]==0 and pr["full_validation_timeout_count"]==0
    assert len(pr["full_validation_source_tree_sha256"])==64
    assert pr["candidate_residual_semantics_changed"] is False and pr["same_owner_B2_changed"] is False and pr["selection_qualification"] is False and pr["cross_owner_mediation_admitted"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="COMPLETE_CANDIDATE_RESIDUAL_CLONE_CHECKPOINT_PARITY_FULL_VALIDATED" and ev["simulation_runs"]==0 and ev["engineering_version"]=="0.264.0" and ev["runtime_schema"]=="se-subject-vm-runtime-v25"
    assert ev["pre_repair_failed"]==2 and ev["post_repair_direct_passed"]==3 and ev["focused_passed"]==30 and ev["full_validation_status"]=="COMPLETE_PASSED"
    assert decisions[dec]["status"]=="ENGINEERING_COMPLETE_CANDIDATE_RESIDUAL_CLONE_CHECKPOINT_PARITY_FULL_VALIDATED_FRESH_SELECTION_REVIEW_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"


def test_v0375_future_causal_transient_audit_is_frozen_history_after_v0376_repair() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-FUTURE-CAUSAL-TRANSIENT-EXACT-CONTINUATION-AUDIT"
    source="docs/迭代/v0.375_repaired_clone_boundary_future_causal_transient_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="REPAIR_SUBJECT_VM_LEGACY_EMISSION_CARRIER_CLONE_CHECKPOINT_PARITY"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_AUDIT" and x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False
    assert x["status"]=="COMPLETE_SOURCE_AUDIT_LEGACY_E5_CLONE_CHECKPOINT_PARITY_GAP_REPAIR_REQUIRED" and x["source_doc"]==source
    assert x["parent_experiment_id"]=="SUBJECT-NN-CANDIDATE-RESIDUAL-CLONE-CHECKPOINT-PARITY-REPAIR"
    assert pr["simulation_runs_authorized"]==0 and pr["simulation_step_calls"]==0 and pr["historical_320xxx_rerun_or_reassessment_authorized"] is False
    assert pr["shared_runtime_change"] is False and pr["new_runtime_mechanism_authorized"] is False
    assert pr["same_owner_B2_preserved"] is True and pr["cross_owner_mediation_admitted"] is False
    inv=pr["inventory"]
    assert inv["subject_vm_init_field_count"]==65 and inv["simulation_init_field_count"]==112
    assert inv["candidate_residual_v25"]=="PRESERVED" and inv["emission_carrier_lifecycle"]=="PRESERVED"
    assert inv["partial_activation_metadata"]=="FAIL_CLOSED_NOT_SERIALIZED" and inv["legacy_emission_carrier"]=="CONFIRMED_GAP"
    gap=pr["legacy_e5_gap"]
    assert gap["field"]=="_staged_emission_carriers" and gap["config_reachable"] is True and gap["next_activation_reads"] is True and gap["one_shot_consumption"] is True
    assert gap["snapshot_preserves_pending"] is False and gap["clone_preserves_pending"] is False and gap["restore_preserves_pending"] is False
    assert gap["source_pending_before_clone"] is True and gap["clone_pending_before_activation"] is False and gap["restore_pending_before_activation"] is False
    assert gap["source_next_activation_support_nonzero_count"]==1 and gap["clone_next_activation_support_is_none"] is True
    assert gap["source_accounting_after_consumption"]=={"staged_batches":1,"staged_rows":1,"consumed_batches":1,"consumed_rows":1}
    assert gap["clone_accounting_after_activation"]=={"staged_batches":0,"staged_rows":0,"consumed_batches":0,"consumed_rows":0}
    acc=pr["accounting_gap"]
    assert acc["emission_carrier_accounting_checkpointed"] is False and acc["emission_credit_scheduling_accounting_checkpointed"] is False
    assert acc["future_neural_control"] is False and acc["existing_probe_observer_state"] is True and acc["repair_together_with_legacy_pending"] is True
    iso=pr["integrated_v3_isolation"]
    assert iso=={"emission_credit_binding_enabled":False,"emission_carrier_consumption_enabled":False,"E6_binding_or_consumption_enabled":False,"new_gap_reachable_in_v0372":False,"v0372_reinterpretation_authorized":False}
    cv=pr["candidate_verdicts"]
    assert cv["C3_SHARED_RUNTIME_LEGACY_E5_PARITY_REPAIR"]=="ADMITTED_NEXT_ENGINEERING_UNIT"
    assert all(cv[k].startswith("REJECTED") for k in ("C0_PREREGISTER_FRESH_INTEGRATED_V4_NOW","C1_DEPRECATE_OR_DELETE_LEGACY_E5","C2_PRESERVE_PENDING_ONLY"))
    repair=pr["repair_contract"]
    assert repair["runtime_schema_before"]=="se-subject-vm-runtime-v25" and repair["runtime_schema_after"]=="se-subject-vm-runtime-v26"
    assert repair["engineering_version_before"]=="0.264.0" and repair["engineering_version_after"]=="0.265.0"
    assert repair["preserve_legacy_pending"] is True and repair["preserve_emission_carrier_accounting"] is True and repair["preserve_emission_credit_scheduling_accounting"] is True
    assert repair["v25_and_older_missing_payload_restore_none_and_zero"] is True and repair["owned_array_copy_required"] is True
    assert repair["candidate_residual_v25_compatibility_required"] is True and repair["lifecycle_v24_v25_compatibility_required"] is True
    assert repair["one_shot_support_parity_regression_required"] is True and repair["shared_runtime_full_validation_required"] is True and repair["study_or_B2_change_authorized"] is False
    assert pr["selection_gate_status"]=="HOLD_KNOWN_GENERIC_TRUSTED_CLONE_LEGACY_E5_PARITY_GAP" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="LEGACY_E5_FUTURE_CAUSAL_CLONE_CHECKPOINT_PARITY_GAP_CONFIRMED_ZERO_SIM" and ev["simulation_runs"]==0 and ev["simulation_step_calls"]==0
    assert ev["legacy_pending_field"]=="_staged_emission_carriers" and ev["source_next_activation_support_nonzero_count"]==1 and ev["clone_next_activation_support_is_none"] is True
    assert ev["integrated_v3_E6_disabled"] is True and ev["v0372_reinterpretation_authorized"] is False and ev["same_owner_B2_preserved"] is True and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="SOURCE_AUDIT_COMPLETE_LEGACY_E5_CLONE_CHECKPOINT_PARITY_REPAIR_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"



def test_v0376_legacy_e5_clone_checkpoint_parity_repair_is_frozen_complete_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-LEGACY-EMISSION-CARRIER-CLONE-CHECKPOINT-PARITY-REPAIR"
    source="docs/迭代/v0.376_legacy_emission_carrier_clone_checkpoint_parity修复.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    pending_next="COMPLETE_IMPACT_REQUIRED_FULL_FOR_LEGACY_E5_CLONE_PARITY_REPAIR"
    complete_next="REVIEW_FRESH_INTEGRATED_SELECTION_AFTER_LEGACY_E5_CLONE_PARITY_REPAIR"
    x=experiments[rid]; pr=x["protocol"]; ev=evidence[evid]; de=decisions[dec]
    assert x["evidence_class"]=="ENGINEERING_COMPONENT" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="SUBJECT-NN-FUTURE-CAUSAL-TRANSIENT-EXACT-CONTINUATION-AUDIT" and x["source_doc"]==source
    assert pr["simulation_runs"]==0 and pr["scientific_panel_runs"]==0 and pr["baseline_commit"]=="4ddcf4d3"
    assert pr["baseline_engineering_version"]=="0.264.0" and pr["engineering_version"]=="0.265.0"
    assert pr["subject_vm_runtime_schema_before"]=="se-subject-vm-runtime-v25" and pr["subject_vm_runtime_schema_after"]=="se-subject-vm-runtime-v26"
    assert pr["current_checkpoint_fields"]==["legacy_emission_carrier_pending","emission_credit_scheduling_accounting","emission_carrier_accounting"]
    assert pr["legacy_pending_field"]=="_staged_emission_carriers"
    assert pr["clone_copies_owned_arrays"] is True and pr["restore_copies_owned_arrays"] is True
    assert pr["v25_missing_legacy_payload_restores_none_and_zero"] is True
    assert pr["v25_candidate_residual_compatibility_preserved"] is True and pr["v24_v25_lifecycle_pending_compatibility_preserved"] is True
    assert pr["pre_repair_direct_regression"]=={"passed":0,"failed":2}
    assert pr["post_repair_direct_regression"]=={"passed":2,"failed":0}
    assert pr["focused_suite"]["passed"]==52 and pr["focused_suite"]["failed"]==0 and len(pr["focused_suite"]["files"])==7
    assert pr["full_validation_required"] is True and pr["shared_runtime_change"] is True and pr["checkpoint_schema_changed"] is True
    assert pr["legacy_e5_semantics_changed"] is False and pr["candidate_residual_semantics_changed"] is False
    assert pr["same_owner_B2_changed"] is False and pr["selection_qualification"] is False and pr["cross_owner_mediation_admitted"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    assert pr["post_full_next_p0"]==complete_next
    assert ev["simulation_runs"]==0 and ev["engineering_version"]=="0.265.0" and ev["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert ev["pre_repair_failed"]==2 and ev["post_repair_direct_passed"]==2 and ev["focused_passed"]==52
    assert dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"

    assert x["status"]=="COMPLETE_SHARED_RUNTIME_LEGACY_E5_CLONE_CHECKPOINT_PARITY_FULL_VALIDATED"
    assert pr["full_validation_status"]=="COMPLETE_PASSED"
    assert isinstance(pr["full_validation_source_tree_sha256"],str) and len(pr["full_validation_source_tree_sha256"])==64
    assert pr["full_validation_core_test_file_count"]==277
    assert pr["full_validation_completed_batch_count"]==pr["full_validation_planned_batch_count"]==60
    assert pr["full_validation_shard_count"]==5
    assert pr["full_validation_nonzero_batch_count"]==0 and pr["full_validation_timeout_count"]==0
    assert ev["status"]=="COMPLETE_LEGACY_E5_CLONE_CHECKPOINT_PARITY_FULL_VALIDATED" and ev["full_validation_status"]=="COMPLETE_PASSED"
    assert de["status"]=="ENGINEERING_COMPLETE_LEGACY_E5_CLONE_CHECKPOINT_PARITY_FULL_VALIDATED_FRESH_SELECTION_REVIEW_NEXT"
    assert de["next_p0"]==complete_next and pr["next_p0"]==complete_next


def test_v0377_repaired_clone_boundary_review_is_frozen_history_after_v0378_preregistration() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-REPAIRED-CLONE-BOUNDARY-FRESH-INTEGRATED-SELECTION-REVIEW"
    source="docs/迭代/v0.377_repaired_clone_boundary_fresh_integrated_selection_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="PREREGISTER_FRESH_SAMPLED_POLICY_INTEGRATED_B2_B4_V4_REPAIRED_CLONE_PREFLIGHT"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_REVIEW" and x["status"]=="COMPLETE_SOURCE_REVIEW_FRESH_INTEGRATED_V4_PREREGISTRATION_ADMITTED"
    assert x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False and x["source_doc"]==source
    assert x["parent_experiment_id"]=="SUBJECT-NN-LEGACY-EMISSION-CARRIER-CLONE-CHECKPOINT-PARITY-REPAIR"
    assert pr["simulation_runs"]==0 and pr["simulation_step_calls"]==0 and pr["target_created"] is False
    assert pr["historical_320xxx_rerun_or_reassessment_authorized"] is False
    assert pr["v3_prereg_source_commit"]=="b673975f2edb590ca360a2442ee80de3ea0550de"
    assert pr["current_engineering_version"]=="0.265.0" and pr["current_subject_vm_runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["shared_runtime_subject_vm_delta_commits"]==["d33844f8","d32a2d60"]
    assert pr["shared_runtime_subject_vm_changed_paths"]==["src/se/subject_vm/runtime.py"]
    assert pr["policy_world_assessor_science_runtime_drift_found"] is False
    assert pr["full_checkpoint_owns_subject_vm_snapshot"] is True and pr["v3_full_semantic_sha_uses_full_checkpoint_state"] is True
    assert pr["repaired_fields_naturally_in_semantic_hash"]==["candidate_residual_pending","candidate_residual_last_staged","legacy_emission_carrier_pending","emission_credit_scheduling_accounting","emission_carrier_accounting"]
    assert pr["zero_sim_exact_continuation_regression"]=={"passed":4,"failed":0,"candidate_residual_clone":True,"candidate_residual_checkpoint_one_shot":True,"legacy_e5_clone":True,"legacy_e5_checkpoint_one_shot":True}
    assert pr["integrated_config"]=={"emission_credit_binding_enabled":False,"emission_carrier_consumption_enabled":False,"E6_binding_or_consumption_enabled":False,"mutation_evolution_enabled":False}
    sc=pr["science_contract"]
    assert sc["v4_protocol_exact_to_v3_required"] is True and sc["same_owner_B2_preserved"] is True
    assert sc["B2"]=="first canonical-intent divergence belongs to treated owner set"
    assert (sc["panel_count"],sc["structures_per_panel"],sc["pairs_per_panel"],sc["world_blocks_per_panel"],sc["T"])==(2,24,12,4,256)
    assert sc["balanced_all_pair_mediation"] is True and sc["compact_policy_sidecar_preserved"] is True and sc["full_fd_transport_preserved"] is True and sc["max_workers"]==16
    cv=pr["candidate_verdicts"]
    assert cv["C3_PROTOCOL_EXACT_V4_WITH_REPAIRED_CLONE_PREFLIGHT"]=="ADMITTED_NEXT_PREREGISTRATION"
    assert cv["C0_RERUN_OR_REASSESS_320XXX"].startswith("REJECTED") and cv["C1_RELAX_B2_OR_ADMIT_LATENT_OWNER"].startswith("REJECTED") and cv["C2_NEW_BRANCH_DIAGNOSTIC_BEFORE_FRESH_PANEL"].startswith("REJECTED")
    assert pr["shared_runtime_change"] is False and pr["same_owner_B2_changed"] is False and pr["selection_qualification"] is False and pr["cross_owner_mediation_admitted"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    assert pr["selection_gate_status"]=="HOLD_FRESH_INTEGRATED_V4_PREREGISTRATION_ADMITTED" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="REPAIRED_CLONE_BOUNDARY_V4_PREREGISTRATION_ADMITTED_ZERO_SIM" and ev["simulation_runs"]==0 and ev["zero_sim_exact_continuation_passed"]==4 and ev["zero_sim_exact_continuation_failed"]==0
    assert ev["same_owner_B2_preserved"] is True and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="SOURCE_REVIEW_COMPLETE_PROTOCOL_EXACT_FRESH_INTEGRATED_V4_PREREGISTRATION_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"


def test_v0378_fresh_repaired_clone_integrated_v4_preregistration_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V4"
    prereg_source="docs/迭代/v0.378_fresh_integrated_B2_B4_v4_repaired_clone_preflight预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_integrated_v4/target.json"
    target=ROOT/target_rel
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    prereg_next="EXECUTE_FRESH_SAMPLED_POLICY_INTEGRATED_B2_B4_V4_REPAIRED_CLONE_BOUNDARY"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="EXPERIMENT" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="SUBJECT-NN-REPAIRED-CLONE-BOUNDARY-FRESH-INTEGRATED-SELECTION-REVIEW"
    assert pr["runtime_baseline_version"]=="0.265.0" and pr["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["target_path"]==target_rel and pr["target_identity"]=="4d781b063e19e2f6234c615492644346937431f52c3e584a5b652e2c453ae5da"
    assert pr["target_file_sha256"]=="74a0612cb8f48457964ccae89cde012d17f0a330e272b50ac892e2037b52b6fb" and hashlib.sha256(target.read_bytes()).hexdigest()==pr["target_file_sha256"]
    payload=json.loads(target.read_text(encoding="utf-8")); assert payload["canonical_sha256"]==pr["target_identity"] and len(payload["source_identity"])==pr["source_identity_count"]==66
    for item in payload["source_identity"]: _assert_frozen_source_identity(item)
    assert pr["fresh_seed_family"]=="323xxx" and pr["fresh_seed_collisions"]==0
    assert pr["fresh_seed_groups"]["P1_structure_candidate_seeds"]==list(range(323101,323125)) and pr["fresh_seed_groups"]["P2_structure_candidate_seeds"]==list(range(323125,323149))
    assert pr["fresh_seed_groups"]["world_seeds"]==list(range(323201,323209)) and pr["fresh_seed_groups"]["assignment_seeds"]==list(range(323301,323309))
    assert pr["fresh_seed_groups"]["replacement_seeds"]==list(range(323401,323409)) and pr["fresh_seed_groups"]["branch_schedule_seeds"]==list(range(323501,323505))
    assert [item["family"] for item in pr["rejected_fresh_families"]]==["321xxx","322xxx"]
    assert pr["structure_panels"]["P1"]=={"static_positive_supply":74,"selected_count":24,"selected_unique_hashes":24,"selected_panel_sha256":"2d17bd7cda1362e27398782c16df4aaa2f4fa605116e1b9b3aeede3dd31c3965"}
    assert pr["structure_panels"]["P2"]=={"static_positive_supply":44,"selected_count":24,"selected_unique_hashes":24,"selected_panel_sha256":"bbfbb2fd1e0aa619dadab0d2a950b2a7fb18aa418cd9fcc7ce44bf946f97fcc8"}
    science=pr["integrated_science_contract"]
    assert science["protocol_exact_to_v3"] is True and science["ticks"]==256 and science["all_blocks_ITT"] is True and science["E6_binding_consumption_enabled"] is False and science["mutation_evolution_enabled"] is False
    assert science["B2"]=="first canonical-intent divergence belongs to treated owner set" and science["same_owner_B2_B3_B4"] is True and science["sampled_action_replaces_B2"] is False
    repair=pr["repaired_clone_preflight"]
    assert repair=={"runtime_schema":"se-subject-vm-runtime-v26","full_checkpoint_owns_subject_vm_snapshot":True,"candidate_residual_fields_in_semantic_surface":True,"legacy_e5_fields_in_semantic_surface":True,"exact_continuation_regression_tests_passed":4,"exact_continuation_regression_tests_failed":0,"integrated_E6_binding_consumption_enabled":False,"study_local_hash_patch":False}
    pre=pr["mechanical_preflight"]
    assert pre["preregistration_simulation_runs"]==0 and pre["simulation_step_calls"]==0 and pre["synthetic_and_static_tests_passed"]==38 and pre["parent_v3_regression_tests_passed"]==36 and pre["repaired_clone_exact_continuation_regression_tests_passed"]==4
    assert pre["source_identity_count"]==66 and pre["deterministic_target_rebuild_exact"] is True and pre["target_verify_passed"] is True
    assert pr["historical_152xxx_reuse"] is False and pr["historical_318xxx_reuse"] is False and pr["historical_320xxx_reuse"] is False
    assert pr["same_owner_B2_preserved"] is True and pr["cross_owner_mediation_admitted"] is False
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_REPAIRED_CLONE_BOUNDARY_V4_NO_EXECUTION" and ev["source_doc"]==prereg_source and ev["simulation_runs"]==0 and ev["simulation_step_calls"]==0
    assert ev["target_identity"]==pr["target_identity"] and ev["source_identity_count"]==66 and ev["v4_tests_passed"]==38 and ev["parent_v3_tests_passed"]==36 and ev["repaired_clone_exact_continuation_tests_passed"]==4
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_FRESH_REPAIRED_CLONE_BOUNDARY_V4_EXECUTION_SEPARATE_UNIT" and decisions[dec]["source_doc"]==prereg_source and decisions[dec]["next_p0"]==prereg_next
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    for item in issue["competing_explanations"]: assert evid in item["evidence_ids"]


def test_v0379_fresh_repaired_clone_integrated_v4_valid_not_qualified_result_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V4"
    source="docs/迭代/v0.379_fresh_integrated_B2_B4_v4_valid_not_qualified.md"
    result_doc="docs/results/SUBJECT_NN_SAMPLED_POLICY_INTEGRATED_B2_B4_V4_NOT_QUALIFIED.md"
    evid=f"EVID-{rid}-PANEL"; dec=f"DEC-{rid}-PANEL"
    next_p0="REVIEW_VALID_V4_B0_B2_B4_MEDIATION_ALIGNMENT_BOTTLENECK"
    x=experiments[rid]; pr=x["protocol"]; out=pr["execution_result"]
    assert x["status"]=="COMPLETE_VALID_NOT_QUALIFIED_OR_INCONCLUSIVE_MEDIATION_ALIGNMENT_REVIEW_REQUIRED" and x["evidence_class"]=="DEVELOPMENT_PROBE" and x["source_doc"]==source
    assert pr["selection_gate_status"]=="HOLD_VALID_PANEL_NOT_QUALIFIED_OR_INCONCLUSIVE" and pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    assert out["source_commit"]=="276ac7cce27eb7832cff686deac8b657b1e4d8d6" and out["target_identity"]==pr["target_identity"] and out["target_file_sha256"]==pr["target_file_sha256"]
    assert out["requested_max_workers"]==out["resolved_max_workers"]==16 and out["outer_full_fd_detach"] is True and out["controller_rc"]==0
    assert out["final_arm_count"]==32 and out["partial_arm_count"]==0 and out["final_raw_report_count"]==32 and out["final_arm_manifest_count"]==32
    assert out["child_stdout_log_count"]==32 and out["child_stderr_log_count"]==32 and out["nonempty_child_stderr_count"]==0
    assert out["independent_assessment_runs"]==1 and out["assessor_rc"]==0
    assert out["panel_status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE" and out["invalid_block_count"]==0 and out["invalid_branch_count"]==0 and out["identified_pair_count"]==0
    assert out["compact_policy_sidecar_integrity"]=="PASS" and out["sidecar_branches_checked"]==29
    assert out["prospective_mediation_side_task_count"]==96 and out["raw_branch_status_counts"]=={"CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY":67,"BRANCH_COMPLETE_ASSESSMENT_NOT_RUN":29}
    assert out["anchored_branch_count"]==29 and out["earliest_policy_layer_counts"]=={"subject_vm_logits":29} and out["earliest_policy_record_counts"]=={"0":22,"1":6,"2":1}
    assert out["earliest_policy_contains_treated_count"]==29 and out["earliest_policy_contains_cross_owner_count"]==0 and out["earliest_policy_cross_only_count"]==0
    assert out["canonical_intent_B2_branch_count"]==7 and out["same_owner_B2_branch_count"]==7 and out["cross_owner_B2_branch_count"]==0
    assert out["sampled_action_crossing_B2_count"]==6 and out["target_or_intent_only_B2_count"]==1 and out["anchored_without_B2_count"]==22
    assert out["complete_B0_B4_branch_witness_count"]==1 and out["B2_without_complete_B0_B4_bridge_count"]==6
    sole=out["sole_complete_branch_witness"]
    assert sole["panel"]=="P2" and sole["cohort"]=="A" and sole["pair_ordinal"]==6 and sole["structures"]==[12,13] and sole["owner_key"]=="25:1000000048"
    assert sole["B2_record"]==sole["B3_record"]==sole["B4_record"]==61 and sole["structure_oriented_M"]==1 and sole["pair_primary_recurrence"] is False and sole["pair_identity_heredity_contribution"] is True
    assert out["P1_descriptive"]=={"primary_recurrence_pair_ordinals":[8,11],"heredity_contribution_pair_ordinals":[8,11],"primary_and_heredity_pair_ordinals":[8,11],"mediation_aligned_pair_ordinals":[]}
    assert out["P2_descriptive"]=={"primary_recurrence_pair_ordinals":[10],"heredity_contribution_pair_ordinals":[6,10],"primary_and_heredity_pair_ordinals":[10],"mediation_aligned_pair_ordinals":[]}
    assert [item["pair_ordinal"] for item in out["primary_heredity_overlap_bottlenecks"]]==[8,11,10]
    assert out["panel_canonical_sha256"]=="52f4c28fc4c343e366c1ca925b407fefef71292adc04c75b58d5609ad674d7ee" and out["panel_file_sha256"]=="e8dd7a76a413ef8666db577753f5d450675612086a7e65b3406e25b3b3188661"
    assert out["artifact_manifest_canonical_sha256"]=="61d2d3f639c68cdb71c27d889a89034a24f258c3ecdd15eed19b41034ddd6896" and out["artifact_manifest_file_sha256"]=="8dc2c0eb5e5c3a0e125dfa73ac6b33b7b7acd176ae65e0f561dfd2555c83fb5b"
    assert out["scientific_verdict"]=="VALID_PANEL_NOT_QUALIFIED_OR_INCONCLUSIVE" and out["selection_qualification"] is False and out["repeatable_across_fresh_structure_panels"] is False
    assert out["same_owner_B2_changed"] is False and out["cross_owner_mediation_admitted"] is False and out["resume_or_rerun_authorized"] is False and out["reassessment_authorized"] is False and out["target_identity_family_retired"] is True
    ev=evidence[evid]
    assert ev["status"]=="VALID_NOT_QUALIFIED_OR_INCONCLUSIVE_NO_SELECTION_QUALIFICATION" and ev["source_doc"]==source and ev["simulation_runs"]==32
    assert ev["invalid_block_count"]==0 and ev["invalid_branch_count"]==0 and ev["B2_branch_count"]==7 and ev["same_owner_B2_branch_count"]==7 and ev["complete_B0_B4_branch_witness_count"]==1 and ev["primary_heredity_overlap_pair_count"]==3 and ev["mediation_aligned_pair_count"]==0
    assert ev["selection_qualification"] is False and ev["rerun_or_reassessment_authorized"] is False and result_doc in ev["artifacts"]
    assert decisions[dec]["status"]=="VALID_PANEL_NOT_QUALIFIED_MEDIATION_ALIGNMENT_SOURCE_REVIEW_NEXT" and decisions[dec]["source_doc"]==source and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    for item in issue["competing_explanations"]: assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"


def test_v0380_valid_v4_mediation_alignment_source_review_admits_zero_sim_affordance_v2_audit() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-VALID-V4-MEDIATION-ALIGNMENT-SAMPLED-POLICY-AFFORDANCE-REVIEW"
    parent="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V4"
    source="docs/迭代/v0.380_valid_v4_mediation_alignment_sampled_policy_affordance_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="PREREGISTER_ZERO_SIM_STATIC_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2_AUDIT"
    assert rid in experiments
    assert experiments_doc["active_experiment_id"] != rid and manifest["active_experiment_id"] != rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_REVIEW" and x["status"]=="COMPLETE_SOURCE_REVIEW_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2_ZERO_SIM_AUDIT_ADMITTED" and x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]==parent and x["source_doc"]==source
    assert pr["simulation_runs"]==0 and pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False
    frozen=pr["frozen_v4_result"]
    assert frozen=={"status":"NOT_QUALIFIED_OR_INCONCLUSIVE","invalid_block_count":0,"invalid_branch_count":0,"selection_qualification":False,"identified_pair_count":0,"target_identity":"4d781b063e19e2f6234c615492644346937431f52c3e584a5b652e2c453ae5da","target_family":"323xxx","rerun_or_reassessment_authorized":False}
    hist=pr["historical_static_schema"]
    assert hist=={"schema":"static-policy-learning-affordance-v1","origin_eligibility_context":"local-activity-v1","sampled_policy_reuse_identified":True,"historical_schema_mutation_authorized":False}
    credit=pr["sampled_policy_credit"]
    assert credit=={"policy_decision_schema":"sampled-categorical-causal-ancestry-score-v1","feedback_plasticity_eligibility_source_schema":"sampled-policy-decision-v1","policy_causal_ancestry_required_for_mark":True,"production_runtime_change_required":False}
    audit=pr["causal_overlap_static_audit"]
    assert audit["candidate_schema"]=="static-sampled-policy-causal-learning-affordance-v2" and audit["outcome_independent"] is True and audit["production_feedback_or_policy_write"] is False
    assert audit["v3"]=={"old_v1_positive_structures":48,"causal_overlap_positive_structures":35,"disconnected_structures":13,"joint_tasks":70,"joint_B0":34,"disconnected_tasks":26,"disconnected_B0":0}
    assert audit["v4"]=={"old_v1_positive_structures":48,"causal_overlap_positive_structures":36,"disconnected_structures":12,"joint_tasks":72,"joint_B0":29,"disconnected_tasks":24,"disconnected_B0":0}
    assert audit["combined_disconnected_tasks"]==50 and audit["combined_disconnected_B0"]==0
    assert audit["v4_candidate_supply"]=={"P1_old_v1_positive":74,"P1_v2_overlap_positive":54,"P2_old_v1_positive":44,"P2_v2_overlap_positive":32,"both_panels_have_at_least_24":True}
    b0=pr["v4_B0_decomposition"]
    assert b0=={"prospective_tasks":96,"generation1_owner_available_tasks":69,"no_generation1_owner_tasks":27,"causal_overlap_and_generation1_tasks":48,"B0_among_causal_overlap_and_generation1":29,"no_B0_among_causal_overlap_and_generation1":19,"disconnected_generation1_tasks":21,"disconnected_generation1_B0":0}
    pol=pr["v4_policy_manifestation"]
    assert pol["anchored_B0"]==29 and pol["treated_owner_subject_vm_logit_difference"]==29 and pol["canonical_intent_B2"]==7 and pol["same_owner_B2"]==7 and pol["cross_owner_B2"]==0 and pol["anchored_without_B2"]==22
    assert pol["B2_max_abs_combined_logit_shift_range"]==[0.00039267539978027344,0.09310674667358398]
    assert pol["B2_probability_total_variation_range"]==[0.00010687385431722152,0.028315941972650107]
    assert pol["non_B2_effect_magnitude_observed"] is False and pol["learning_rate_or_temperature_tuning_admitted"] is False
    repro=pr["v4_reproduction_mediation"]
    assert repro=={"B2":7,"same_record_B3":7,"B4":1,"B2_involving_REPRODUCE":3,"direct_REPRODUCE_capacity_rejections":2,"direct_REPRODUCE_accepted_B4":1,"capacity_arbitration":"stateless-random-v1","reproduction_specific_learned_output_admitted":False}
    pairs=pr["standing_pair_bottlenecks"]
    assert [(q["panel"],q["pair_ordinal"],q["B0"],q["B2"],q["B3"],q["B4"],q["bottleneck"]) for q in pairs]==[
        ("P1",8,2,0,0,0,"POLICY_DECISION_MANIFESTATION"),
        ("P1",11,4,1,1,0,"ACCEPTED_REPRODUCTION_ENDPOINT"),
        ("P2",10,0,0,0,0,"CAPABILITY_FLOOR_AND_NATURAL_B0_OPPORTUNITY"),
    ]
    cv=pr["candidate_verdicts"]
    assert cv["C0_FRESH_V5_OR_MORE_WORLD_OR_LONGER_T"]=="REJECT_AS_NEXT_P0"
    assert cv["C1_TUNE_PLASTICITY_TEMPERATURE_REPRODUCTION"]=="REJECT_NO_SOURCE_SUPPORT"
    assert cv["C2_RELAX_B2_OR_REPLACE_WITH_SAMPLED_ACTION"]=="REJECT_SAME_OWNER_B2_SUPPORTED_7_OF_7"
    assert cv["C3_LATENT_OWNER_OR_CORRELATED_MUTATION"]=="HYPOTHESIS_ONLY_NOT_ADMITTED"
    assert cv["C4_VERSION_STATIC_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2"]=="ADMITTED_NEXT_ZERO_SIM_CONTRACT"
    assert cv["C5_USE_V2_TO_IMMEDIATELY_RERUN_SELECTION"]=="HOLD_NOT_NEXT"
    assert cv["C6_FUTURE_ALL_ANCHOR_POLICY_MARGIN_OBSERVER"]=="DEFERRED_OBSERVABILITY_OPTION"
    v2=pr["v2_next_contract"]
    assert v2=={"schema_name":"static-sampled-policy-causal-learning-affordance-v2","simulation_runs":0,"only_structural_arrays":True,"requires_v1_fact_causal_modulation":True,"requires_local_eligible_parameter_policy_causal_overlap":True,"fitness_or_value_label":False,"production_runtime_change":False,"historical_v1_rewrite":False,"automatic_selection_rerun":False}
    assert pr["shared_runtime_change"] is False and pr["same_owner_B2_changed"] is False and pr["selection_qualification"] is False and pr["cross_owner_mediation_admitted"] is False
    assert pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    assert pr["selection_gate_status"]=="HOLD_STATIC_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2_AUDIT_REQUIRED" and pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="SAMPLED_POLICY_STATIC_AFFORDANCE_SCHEMA_MISMATCH_IDENTIFIED_V2_ZERO_SIM_AUDIT_ADMITTED" and ev["simulation_runs"]==0 and ev["simulation_step_calls"]==0 and ev["fresh_target_created"] is False
    assert ev["v3_v4_disconnected_task_count"]==50 and ev["v3_v4_disconnected_B0_count"]==0 and ev["v4_generation1_and_causal_overlap_tasks"]==48 and ev["v4_generation1_and_causal_overlap_B0"]==29
    assert ev["P1_v2_static_supply"]==54 and ev["P2_v2_static_supply"]==32 and ev["same_owner_B2_preserved"] is True and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="SOURCE_REVIEW_COMPLETE_STATIC_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2_ZERO_SIM_AUDIT_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    # Historical v0.380 evidence remains attached after the active issue advances
    # to the separately preregistered v0.381 audit; current statuses are owned
    # by the v0.381 regression below.
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"




def test_v0381_static_sampled_policy_causal_affordance_v2_preregistration_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-STATIC-SAMPLED-POLICY-CAUSAL-AFFORDANCE-V2-AUDIT"
    parent="SUBJECT-NN-VALID-V4-MEDIATION-ALIGNMENT-SAMPLED-POLICY-AFFORDANCE-REVIEW"
    prereg_source="docs/迭代/v0.381_static_sampled_policy_causal_affordance_v2资格预注册.md"
    target_rel="studies/d1z_subject_vm_static_sampled_policy_causal_affordance_v2_audit_v1/target.json"
    target_path=ROOT/target_rel
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    prereg_next="EXECUTE_ZERO_SIM_STATIC_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2_AUDIT"
    x=experiments[rid]; pr=x["protocol"]
    assert x["parent_experiment_id"]==parent and x["new_mechanism"] is False
    assert pr["simulation_runs"]==0 and pr["simulation_step_calls"]==0
    assert pr["target_path"]==target_rel and pr["target_identity"]=="917f4c86ab327f5334e01890be9eaebe092746fdcadde92ada47ed5b36639baf"
    assert pr["target_file_sha256"]=="a0d5409c3889de6d9a29d70bffaa4c1e6c7413e12a90bbe8453ac8ccb66618db"
    assert hashlib.sha256(target_path.read_bytes()).hexdigest()==pr["target_file_sha256"]
    target=json.loads(target_path.read_text(encoding="utf-8"))
    canonical=hashlib.sha256(json.dumps(target,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()
    assert canonical==pr["target_identity"] and len(target["source_identity"])==pr["source_identity_count"]==12
    for item in target["source_identity"]: _assert_frozen_source_identity(item)
    cc=pr["classifier_contract"]
    assert cc["schema"]=="static-sampled-policy-causal-learning-affordance-v2" and cc["historical_v1_schema"]=="static-policy-learning-affordance-v1"
    assert cc["only_structural_arrays"] is True and cc["world_or_fitness_outcome_used"] is False
    assert cc["requires_v1_fact_causal_modulation"] is True and cc["requires_local_eligible_parameter_policy_causal_overlap"] is True
    assert cc["dynamic_policy_mark_guaranteed"] is False and cc["historical_v1_rewrite"] is False and cc["production_runtime_change"] is False
    assert pr["historical_selected_audit"]=={
        "V3":{"P1":{"v1":24,"v2":18,"disconnected":6},"P2":{"v1":24,"v2":17,"disconnected":7}},
        "V4":{"P1":{"v1":24,"v2":18,"disconnected":6},"P2":{"v1":24,"v2":18,"disconnected":6}},
    }
    fresh=pr["fresh_seed_audit"]
    assert [q["family"] for q in fresh["rejected_families"]]==["324xxx","325xxx","326xxx","327xxx","328xxx"]
    assert fresh["selected_family"]=="329xxx" and fresh["P1_structure_candidate_seeds"]==list(range(329101,329125))
    assert fresh["P2_structure_candidate_seeds"]==list(range(329125,329149)) and fresh["pool_widening_authorized"] is False
    assert pr["fresh_supply"]=={
        "P1":{"v1_positive":52,"v2_positive":42,"first24_unique":24,"first24_descriptor_sha256":"e783a61ee58ab7337d06e4b0a11848db7b06d3ed3644b88bd1b7d6b202a25b63"},
        "P2":{"v1_positive":44,"v2_positive":30,"first24_unique":24,"first24_descriptor_sha256":"2ab987532b4a630408aaa38be37ca66276037e8ea74072eaf3b28006a0a76863"},
    }
    assert pr["prefreeze"]=={"tests_passed":10,"tests_failed":0,"deterministic_target_rebuild_exact":True,"target_verify_passed":True}
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_ZERO_SIM_STATIC_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2_AUDIT_NO_EXECUTION"
    assert ev["source_doc"]==prereg_source and ev["simulation_runs"]==0 and ev["simulation_step_calls"]==0
    assert ev["target_identity"]==pr["target_identity"] and ev["source_identity_count"]==12
    assert ev["fresh_family"]=="329xxx" and ev["P1_v2_static_supply"]==42 and ev["P2_v2_static_supply"]==30
    assert ev["historical_V3_v2_positive"]==35 and ev["historical_V4_v2_positive"]==36
    assert ev["production_runtime_change"] is False and ev["same_owner_B2_preserved"] is True and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_ZERO_SIM_STATIC_AFFORDANCE_V2_AUDIT_EXECUTION_SEPARATE_UNIT"
    assert decisions[dec]["source_doc"]==prereg_source and decisions[dec]["next_p0"]==prereg_next
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


def test_v0382_static_sampled_policy_causal_affordance_v2_result_qualifies_contract_not_selection() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-STATIC-SAMPLED-POLICY-CAUSAL-AFFORDANCE-V2-AUDIT"
    source="docs/迭代/v0.382_static_sampled_policy_causal_affordance_v2资格结果与下一步.md"
    result_doc="docs/results/SUBJECT_NN_STATIC_SAMPLED_POLICY_CAUSAL_AFFORDANCE_V2_AUDIT.md"
    evid=f"EVID-{rid}-RESULT"; dec=f"DEC-{rid}-RESULT"
    next_p0="PREREGISTER_FRESH_V2_CAPABILITY_QUALIFIED_SAMPLED_POLICY_B0_COLOCALIZATION"
    assert rid in experiments
    assert experiments_doc["active_experiment_id"] != rid and manifest["active_experiment_id"] != rid
    x=experiments[rid]; pr=x["protocol"]; out=pr["execution_result"]
    assert x["status"]=="COMPLETE_ZERO_SIM_STATIC_AFFORDANCE_V2_QUALIFIED_FRESH_B0_COLOCALIZATION_PREREQ_NEXT"
    assert x["evidence_class"]=="CONTRACT_AUDIT" and x["source_doc"]==source and x["new_mechanism"] is False
    assert out["source_commit"]=="fd3b7b2cef0605f4c6e3230b861b63c06b3fd9d5"
    assert out["result_schema"]=="se-subject-vm-static-sampled-policy-causal-affordance-v2-audit-result-v1"
    assert out["result_canonical_sha256"]=="657ce0670837ba4c1c0572104c567596449294ba55b62b4462a6a04f759cc391"
    assert out["result_file_sha256"]=="bd3c5dd073ff00c8700172956e1ffe50c2994677bbcc43817cfcbbdab6740cd2"
    assert out["target_identity"]==pr["target_identity"] and out["simulation_runs"]==0 and out["simulation_step_calls"]==0
    assert out["historical_V3_v2_positive"]==35 and out["historical_V4_v2_positive"]==36
    assert out["fresh_P1_v1_positive"]==52 and out["fresh_P1_v2_positive"]==42
    assert out["fresh_P2_v1_positive"]==44 and out["fresh_P2_v2_positive"]==30
    assert out["fresh_P1_first24_unique"] is True and out["fresh_P2_first24_unique"] is True
    assert out["selection_target_authorized_by_runner"] is False and out["formal_result_valid"] is True
    assert pr["direct_integrated_V5_authorized"] is False and pr["fresh_329_reuse_authorized"] is False
    nx=pr["next_experiment_contract"]
    assert nx=={
        "kind":"fresh-v2-capability-qualified-sampled-policy-B0-colocalization-prerequisite",
        "fresh_identity_required":True,"two_independent_panels":True,"structures_per_panel":24,"pairs_per_panel":12,
        "v2_static_floor_required":True,"primary_recurrence_required":True,"exact_heredity_contribution_required":True,
        "generation1_first_persistent_write_colocalization_required":True,"B2_B3_B4_enabled":False,
        "clone_or_neutral_branch_enabled":False,"selection_qualification":False,
        "production_learner_policy_reproduction_change":False,"same_owner_B2_change":False,
    }
    assert pr["selection_gate_status"]=="HOLD_FRESH_V2_B0_COLOCALIZATION_PREREQUISITE_REQUIRED"
    assert pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="ZERO_SIM_STATIC_AFFORDANCE_V2_QUALIFIED_NO_SELECTION_AUTHORIZATION"
    assert ev["source_doc"]==source and ev["simulation_runs"]==0 and ev["simulation_step_calls"]==0
    assert ev["result_canonical_sha256"]==out["result_canonical_sha256"] and ev["result_file_sha256"]==out["result_file_sha256"]
    assert ev["historical_V3_v2_positive"]==35 and ev["historical_V4_v2_positive"]==36
    assert ev["fresh_family"]=="329xxx" and ev["P1_v2_static_supply"]==42 and ev["P2_v2_static_supply"]==30
    assert ev["direct_integrated_V5_authorized"] is False and ev["fresh_B0_colocalization_prerequisite_admitted"] is True
    assert ev["same_owner_B2_preserved"] is True and ev["production_runtime_change"] is False and ev["selection_qualification"] is False
    assert source in ev["artifacts"] and result_doc in ev["artifacts"]
    assert decisions[dec]["status"]=="STATIC_AFFORDANCE_V2_QUALIFIED_FRESH_B0_COLOCALIZATION_PREREQUISITE_NEXT"
    assert decisions[dec]["source_doc"]==source and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    # v0.382 result remains frozen evidence after the active issue advances to
    # the separately preregistered v0.383 B0 co-localization prerequisite.
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"


def test_v0383_fresh_v2_capability_B0_colocalization_preregistration_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-V2-CAPABILITY-QUALIFIED-SAMPLED-POLICY-B0-COLOCALIZATION-DIAGNOSTIC-V3"
    parent="SUBJECT-NN-STATIC-SAMPLED-POLICY-CAUSAL-AFFORDANCE-V2-AUDIT"
    source="docs/迭代/v0.383_v2_capability_sampled_policy_B0_colocalization资格预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v3/target.json"
    target_path=ROOT/target_rel
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    next_p0="EXECUTE_FRESH_V2_CAPABILITY_QUALIFIED_SAMPLED_POLICY_B0_COLOCALIZATION"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="EXPERIMENT" and x["new_mechanism"] is False and x["parent_experiment_id"]==parent
    assert pr["simulation_runs"]==0 and pr["simulation_step_calls"]==0
    assert pr["target_path"]==target_rel and pr["target_identity"]=="7a80873d947dc1fdcc435fd7af1203175553a26314ca80934dd80b626e7d9419"
    assert pr["target_file_sha256"]=="4d4992035b612e070302cd17141152a23d51fe2d6b55cfd1a015bee03d33ee92"
    assert hashlib.sha256(target_path.read_bytes()).hexdigest()==pr["target_file_sha256"]
    target=json.loads(target_path.read_text(encoding="utf-8"))
    unsigned={k:v for k,v in target.items() if k!="canonical_sha256"}
    canonical=hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()
    assert canonical==pr["target_identity"]==target["canonical_sha256"]
    assert len(target["source_identity"])==pr["source_identity_count"]==37
    for item in target["source_identity"]: _assert_frozen_source_identity(item)
    assert pr["fresh_seed_family"]=="344xxx"
    assert [q["family"] for q in pr["rejected_fresh_families"]]==[f"{n}xxx" for n in range(330,344)]
    groups=pr["fresh_seed_groups"]
    assert groups["P1_structure_candidate_seeds"]==list(range(344101,344125))
    assert groups["P2_structure_candidate_seeds"]==list(range(344125,344149))
    assert groups["world_seeds"]==list(range(344201,344209)) and groups["assignment_seeds"]==list(range(344301,344309)) and groups["replacement_seeds"]==list(range(344401,344409))
    assert pr["structure_panels"]=={
        "P1":{"v1_positive_supply":45,"v2_positive_supply":32,"selected_count":24,"selected_unique_hashes":24,"selected_panel_sha256":"a7334ee47eb9f98f4c75646e2b884c5ba2e533453a69150f3b16f842482f27fd"},
        "P2":{"v1_positive_supply":58,"v2_positive_supply":40,"selected_count":24,"selected_unique_hashes":24,"selected_panel_sha256":"286b8eb51cfee8520271e858edfce416a9871b1ca742aa403ac316478487e71f"},
    }
    cap=pr["capability_contract"]
    assert cap=={"active_schema":"static-sampled-policy-causal-learning-affordance-v2","historical_schema":"static-policy-learning-affordance-v1","only_panel_inclusion_change_from_historical_B0_prerequisite":True,"structural_arrays_only":True,"outcome_or_fitness_used_for_structure_selection":False,"pool_widening_authorized":False}
    sc=pr["science_contract"]
    assert sc["protocol_exact_B0_science_to_v0354"] is True
    assert (sc["panels"],sc["structures_per_panel"],sc["pairs_per_panel"],sc["blocks"],sc["ticks"])==(2,24,12,8,256)
    assert sc["B0"]=="generation>=1 owner-lifetime first actual persistent float32 learned-array mutation on exact H1 treatment structure identity"
    assert sc["policy_decision_schema"]=="sampled-categorical-causal-ancestry-score-v1" and sc["feedback_plasticity_eligibility_source_schema"]=="sampled-policy-decision-v1"
    assert sc["learner_step_scale_changed"] is False and sc["policy_temperature_changed"] is False and sc["reproduction_changed"] is False
    assert sc["clone_or_neutral_branch"] is False and sc["B2_B3_B4_enabled"] is False and sc["same_owner_B2_changed"] is False
    assert pr["execution_contract"]=={"arm_count":32,"max_workers":16,"max_workers_allowed":[0,16],"process_isolated":True,"outer_full_fd_detach_required":True,"single_use_result_root":True,"single_use_assessment":True,"partial_resume_or_rerun":False}
    assert pr["prefreeze"]=={"tests_passed":30,"tests_failed":0,"target_verify_passed":True,"deterministic_target_rebuild_exact":True,"result_root_absent":True,"log_dir_absent":True}
    assert pr["selection_qualification"] is False and pr["direct_integrated_V5_authorized"] is False
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_V2_CAPABILITY_B0_COLOCALIZATION_NO_EXECUTION" and ev["simulation_runs"]==0 and ev["simulation_step_calls"]==0
    assert ev["target_identity"]==pr["target_identity"] and ev["source_identity_count"]==37 and ev["fresh_family"]=="344xxx"
    assert (ev["P1_v1_static_supply"],ev["P1_v2_static_supply"],ev["P2_v1_static_supply"],ev["P2_v2_static_supply"])==(45,32,58,40)
    assert ev["B2_B3_B4_enabled"] is False and ev["same_owner_B2_preserved"] is True and ev["production_runtime_change"] is False and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_FRESH_V2_CAPABILITY_B0_COLOCALIZATION_EXECUTION_SEPARATE_UNIT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    for item in by.values(): assert evid in item["evidence_ids"]
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"


def test_v0384_v2_capability_B0_colocalization_result_is_repeatable_but_selection_stays_hold() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-V2-CAPABILITY-QUALIFIED-SAMPLED-POLICY-B0-COLOCALIZATION-DIAGNOSTIC-V3"
    source="docs/迭代/v0.384_v2_capability_sampled_policy_B0_colocalization资格结果.md"
    result_doc="docs/results/SUBJECT_NN_V2_CAPABILITY_SAMPLED_POLICY_B0_COLOCALIZATION_SUPPORTED.md"
    evid=f"EVID-{rid}-PANEL"; dec=f"DEC-{rid}-PANEL"
    next_p0="REVIEW_V2_CAPABILITY_B0_TO_POLICY_MANIFESTATION_BEFORE_B2_B4"
    x=experiments[rid]; pr=x["protocol"]; out=pr["execution_result"]
    assert x["status"]=="COMPLETE_VALID_REPEATABLE_V2_CAPABILITY_B0_COLOCALIZATION_SUPPORTED_POLICY_MANIFESTATION_REVIEW_NEXT"
    assert x["evidence_class"]=="DEVELOPMENT_PROBE" and x["source_doc"]==source and x["new_mechanism"] is False
    assert out["source_commit"]=="932c8cb02f241fc36f186e870c5d7b5705f404a2"
    assert out["target_identity"]=="7a80873d947dc1fdcc435fd7af1203175553a26314ca80934dd80b626e7d9419"
    assert out["target_file_sha256"]=="4d4992035b612e070302cd17141152a23d51fe2d6b55cfd1a015bee03d33ee92"
    assert out["requested_max_workers"]==out["resolved_max_workers"]==16 and out["outer_full_fd_detach"] is True and out["controller_rc"]==0
    assert out["final_arm_count"]==32 and out["partial_arm_count"]==0 and out["final_raw_report_count"]==32 and out["final_arm_manifest_count"]==32
    assert out["nonempty_child_stderr_count"]==0 and out["controller_stderr_bytes"]==0 and out["independent_assessment_runs"]==1 and out["assessor_rc"]==0 and out["assessor_stderr_bytes"]==0
    assert out["panel_status"]=="REPEATABLE_SAMPLED_POLICY_CAUSAL_ELIGIBILITY_WRITE_COLOCALIZATION"
    assert out["invalid_block_count"]==0 and out["repeatable_across_fresh_structure_panels"] is True and out["sampled_policy_write_colocalization_supported"] is True
    assert out["identified_pair_count"]==2 and out["primary_and_heredity_pair_count"]==4 and out["selection_qualification"] is False
    assert out["panel_pair_density"]=={
        "P1":{"primary":4,"heredity":3,"primary_and_heredity":2,"B0_recurrence":10,"identified":1},
        "P2":{"primary":4,"heredity":3,"primary_and_heredity":2,"B0_recurrence":9,"identified":1},
    }
    assert out["identified_pairs"]==[
        {"panel":"P1","pair_ordinal":0,"structures":[0,1],"A_C_H1":-0.5,"A_DeltaH":-0.5,"B_C_H1":-0.25,"B_DeltaH":-0.25,"A_B_B0_recurrence":True},
        {"panel":"P2","pair_ordinal":11,"structures":[22,23],"A_C_H1":0.25,"A_DeltaH":0.25,"B_C_H1":0.25,"B_DeltaH":0.5,"A_B_B0_recurrence":True},
    ]
    misses=out["primary_heredity_without_B0"]
    assert [(q["panel"],q["pair_ordinal"],q["A_descendant_parent_births"],q["B_descendant_parent_births"],q["A_first_writers"],q["B_first_writers"]) for q in misses]==[("P1",9,10,3,0,0),("P2",4,6,3,0,0)]
    assert out["panel_report_canonical_sha256"]=="9614c549764a4f790f0b592177ef98dc4c0d44714704800c7522bc83842a7963" and out["panel_report_file_sha256"]=="05e512c6af9e71c040a5be56336a613d29a8ee4efd6601d788d8e348c3a4f0f1"
    assert out["artifact_manifest_canonical_sha256"]=="c11367e00038a422bd998167901d6e15fcf2b0d29350b0769d5193ecc1b86881" and out["artifact_manifest_file_sha256"]=="105170550a8276d837a138251e7f839c3d2a268c702c9932530236a963d989d0"
    assert out["target_family_retired"] is True and out["rerun_or_reassessment_authorized"] is False
    assert out["direct_integrated_B2_B4_authorized"] is False and out["policy_manifestation_source_review_required"] is True
    assert out["same_owner_B2_changed"] is False and out["production_runtime_change"] is False
    assert pr["selection_gate_status"]=="HOLD_B0_COLOCALIZATION_SUPPORTED_POLICY_MANIFESTATION_REVIEW_REQUIRED" and pr["catalytic_screening_status"]=="HOLD_SELECTION_GATE_OPEN" and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="VALID_REPEATABLE_V2_CAPABILITY_B0_COLOCALIZATION_SUPPORTED_NO_SELECTION_QUALIFICATION" and ev["simulation_runs"]==32 and ev["invalid_block_count"]==0
    assert ev["identified_pair_count"]==2 and ev["primary_and_heredity_pair_count"]==4 and ev["P1_identified_pair_count"]==ev["P2_identified_pair_count"]==1
    assert ev["selection_qualification"] is False and ev["direct_integrated_B2_B4_authorized"] is False and ev["policy_manifestation_source_review_required"] is True
    assert source in ev["artifacts"] and result_doc in ev["artifacts"]
    assert decisions[dec]["status"]=="VALID_REPEATABLE_V2_CAPABILITY_B0_COLOCALIZATION_POLICY_MANIFESTATION_REVIEW_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]

def test_v0385_all_anchor_policy_margin_source_review_admits_compact_fresh_diagnostic() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-REVIEW"
    source="docs/迭代/v0.385_v2_B0_all_anchor_policy_margin_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="PREREGISTER_FRESH_V2_B0_ALL_ANCHOR_POLICY_MARGIN_DIAGNOSTIC"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="CONTRACT_REVIEW" and x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False
    assert x["source_doc"]==source and pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False
    fr=pr["frozen_evidence"]
    assert (fr["v4_anchored_B0"],fr["v4_treated_owner_subject_vm_logit_difference"],fr["v4_canonical_intent_B2"],fr["v4_no_B2_anchors_without_full_margin_surface"])==(29,29,7,22)
    assert (fr["bounded_action_trace_B0"],fr["bounded_action_trace_action_or_intent_crossing"],fr["bounded_action_trace_no_crossing"])==(16,5,11)
    assert fr["bounded_action_crossing_offsets"]==[0,1,1,2,4]
    rc=pr["runtime_categorical_contract"]
    assert rc=={"temperature":0.8,"phase":50,"stream":"POLICY_ACTION","draw_index":0,"stable_entity_id_keyed":True,"action_rule":"count(CDF_j < uniform_draw)","trace_reconstruction_runtime_exact_required":True}
    nx=pr["admitted_diagnostic"]
    assert nx["fresh_family"]=="350xxx" and nx["structure_candidate_seeds"]==list(range(350101,350125))
    assert nx["v1_static_supply"]==50 and nx["v2_static_supply"]==42 and nx["first24_unique"] is True
    assert nx["first24_descriptor_sha256"]=="e3a27e722e0c2a4a7a94cbaa6f2f2b90a5758ccead0241c43f6a7096692b70bb"
    assert nx["world_seeds"]==list(range(350201,350233)) and nx["assignment_seeds"]==list(range(350301,350333)) and nx["world_count"]==32
    assert nx["source_search_ticks"]==256 and nx["post_intervention_ticks"]==16 and nx["max_workers"]==16
    assert nx["offset0_primary_continuous_surface"] is True and nx["bounded_16_tick_secondary_manifestation"] is True and nx["persistent_full_multi_owner_trace"] is False
    assert pr["candidate_verdicts"]["COMPACT_ALL_ANCHOR_MARGIN"]=="ADMITTED" and pr["candidate_verdicts"]["TUNE_STEP_SCALE_OR_TEMPERATURE"]=="REJECT_NO_MARGIN_EVIDENCE"
    assert pr["production_runtime_change"] is False and pr["same_owner_B2_changed"] is False and pr["selection_qualification"] is False and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="ZERO_SIM_COMPACT_ALL_ANCHOR_POLICY_MARGIN_DIAGNOSTIC_ADMITTED" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["fresh_family"]=="350xxx" and ev["fresh_v2_static_supply"]==42 and ev["world_count_admitted"]==32 and ev["post_intervention_ticks"]==16
    assert ev["selection_qualification"] is False and ev["same_owner_B2_preserved"] is True and ev["production_runtime_change"] is False
    assert decisions[dec]["status"]=="ALL_ANCHOR_POLICY_MARGIN_SOURCE_REVIEW_COMPLETE_FRESH_PREREG_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]

def test_v0386_fresh_all_anchor_policy_margin_preregistration_is_frozen_and_active() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-DIAGNOSTIC-V1"
    parent="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-REVIEW"
    source="docs/迭代/v0.386_fresh_v2_B0_all_anchor_policy_margin资格预注册.md"
    target_rel="studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v1/target.json"
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    next_p0="EXECUTE_FRESH_V2_B0_ALL_ANCHOR_POLICY_MARGIN_DIAGNOSTIC"
    x=experiments[rid]; pr=x["protocol"]
    assert x["parent_experiment_id"]==parent and x["type"]=="EXPERIMENT" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["target_path"]==target_rel and pr["target_identity"]=="58a26f9c930d8e92f1c2e3085fe19d26e7d33f0580e1b1bf2a41dd66820f3a93"
    assert pr["target_file_sha256"]=="e1fdcb02aeff50cdee1abdf37cac3c1e9623c359af46f524e33accae66fd0a44" and pr["source_identity_count"]==31
    target=ROOT/target_rel; assert hashlib.sha256(target.read_bytes()).hexdigest()==pr["target_file_sha256"]
    payload=json.loads(target.read_text(encoding="utf-8")); unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    assert hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()==pr["target_identity"]==payload["canonical_sha256"]
    repair_changed_paths={
        "studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v1/run_probe.py",
        "studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v1/test_contract.py",
    }
    for item in payload["source_identity"]:
        if item["path"] not in repair_changed_paths: _assert_frozen_source_identity(item)
    assert pr["fresh_family"]=="350xxx" and pr["structure_candidate_seeds"]==list(range(350101,350125))
    assert pr["v1_static_supply"]==50 and pr["v2_static_supply"]==42 and pr["selected_count"]==pr["selected_unique"]==24
    assert pr["selected_panel_sha256"]=="e3a27e722e0c2a4a7a94cbaa6f2f2b90a5758ccead0241c43f6a7096692b70bb"
    assert pr["world_seeds"]==list(range(350201,350233)) and pr["assignment_seeds"]==list(range(350301,350333)) and pr["world_count"]==32
    assert pr["min_evaluable_worlds"]==24 and pr["source_search_ticks"]==256 and pr["post_intervention_ticks"]==16 and pr["max_workers"]==16
    assert pr["offset0_primary_continuous_surface"] is True and pr["bounded_secondary_manifestation"] is True and pr["persistent_full_multi_owner_trace"] is False
    assert pr["stateless_exact_categorical_recompute"] is True and pr["no_effect_threshold"] is True and pr["no_opportunity_is_censor"] is True
    assert pr["selection_qualification"] is False and pr["same_owner_B2_changed"] is False and pr["production_runtime_change"] is False
    assert pr["prefreeze"]=={"tests_passed":12,"tests_failed":0,"deterministic_target_rebuild_exact":True,"target_verify_passed":True,"result_root_absent":True,"log_dir_absent":True}
    ev=evidence[evid]
    assert ev["source_doc"]==source
    assert ev["status"]=="FROZEN_FRESH_V2_B0_ALL_ANCHOR_POLICY_MARGIN_NO_EXECUTION" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["target_identity"]==pr["target_identity"] and ev["fresh_family"]=="350xxx" and ev["v2_static_supply"]==42 and ev["world_count"]==32
    assert ev["selection_qualification"] is False and ev["same_owner_B2_preserved"] is True and ev["production_runtime_change"] is False
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_FRESH_ALL_ANCHOR_POLICY_MARGIN_EXECUTION_SEPARATE_UNIT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"]

def test_v0387_policy_margin_350xxx_execution_halt_is_mechanical_and_unassessed() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-DIAGNOSTIC-V1"
    source="docs/迭代/v0.387_all_anchor_policy_margin_350xxx执行中止与target_payload调用边界.md"
    evid=f"EVID-{rid}-EXECUTION-HALTED"; dec=f"DEC-{rid}-EXECUTION-HALTED"
    next_p0="REPAIR_POLICY_MARGIN_VALIDATED_TARGET_PAYLOAD_INVOCATION_ZERO_SIM"
    x=experiments[rid]; pr=x["protocol"]; out=pr["execution_result"]
    assert x["status"]=="EXECUTION_HALTED_TARGET_PAYLOAD_SUMMARY_MISUSE_ASSESSMENT_FORBIDDEN" and x["evidence_class"]=="EXECUTION_HALT" and x["source_doc"]==source
    assert out["source_commit"]=="a7a4c19fdf24e8cbab930c6d3f40a3e7fd953ac4" and out["controller_rc"]==1
    assert out["requested_max_workers"]==out["resolved_max_workers"]==16
    assert (out["final_world_count"],out["partial_world_count"],out["raw_report_count"],out["world_manifest_count"])==(0,16,0,0)
    assert out["nonempty_child_stderr_count"]==16 and out["child_error_signature_count"]==1 and out["child_error_signature"]=="KeyError: 'structure_panel'"
    assert out["failure_stage"]=="post-Simulation-construction before panel descriptor installation/source-search"
    assert out["independent_assessment_runs"]==0 and out["assessment_forbidden"] is True and out["science_result_available"] is False
    assert out["target_family_retired"] is True and out["rerun_or_resume_authorized"] is False and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="HALTED_BEFORE_SOURCE_SEARCH_TARGET_PAYLOAD_SUMMARY_MISUSE_NO_ASSESSMENT" and ev["simulation_processes_started"]==16
    assert ev["final_world_count"]==0 and ev["partial_world_count"]==16 and ev["raw_report_count"]==0 and ev["controller_rc"]==1
    assert ev["assessment_forbidden"] is True and ev["family_retired"] is True and ev["rerun_or_resume_authorized"] is False and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="HALT_350XXX_RETIRE_ZERO_SIM_TARGET_PAYLOAD_INVOCATION_REPAIR_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

def test_v0388_policy_margin_target_payload_invocation_repair_is_active() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-TARGET-PAYLOAD-INVOCATION-REPAIR"
    source="docs/迭代/v0.388_policy_margin_validated_target_payload_zero_sim修复.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="PREREGISTER_FRESH_REPLACEMENT_V2_B0_ALL_ANCHOR_POLICY_MARGIN_DIAGNOSTIC"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_VALIDATED_TARGET_PAYLOAD_INVOCATION_REPAIRED_FRESH_REPLACEMENT_PREREG_NEXT"
    assert x["source_doc"]==source and x["parent_experiment_id"]=="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-DIAGNOSTIC-V1"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["production_runtime_change"] is False and pr["shared_runtime_change"] is False
    assert pr["old_failure_signature"]=="KeyError: 'structure_panel'" and pr["repair_helper"]=="_validated_target_payload"
    assert pr["verification_summary_is_payload"] is False and pr["payload_read_after_verify"] is True
    assert pr["canonical_identity_rechecked"] is pr["panel_identity_rechecked"] is pr["world_count_rechecked"] is True
    assert pr["direct_regression_red_before_fix"]==2 and pr["direct_regression_green_after_fix"]==2 and pr["study_contract_tests_passed"]==14
    assert pr["retired_family"]=="350xxx" and pr["retired_family_reuse_authorized"] is False and pr["science_contract_changed"] is False and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="ZERO_SIM_VALIDATED_TARGET_PAYLOAD_INVOCATION_REPAIRED" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["retired_family"]=="350xxx" and ev["rerun_or_resume_authorized"] is False and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="VALIDATED_TARGET_PAYLOAD_INVOCATION_REPAIRED_FRESH_REPLACEMENT_PREREG_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

def test_v0389_fresh_replacement_policy_margin_prereg_is_frozen_history() -> None:
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-DIAGNOSTIC-V2"
    source="docs/迭代/v0.389_fresh_replacement_v2_B0_all_anchor_policy_margin资格预注册.md"
    target_rel="studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v2/target.json"
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    next_p0="EXECUTE_FRESH_REPLACEMENT_V2_B0_ALL_ANCHOR_POLICY_MARGIN_DIAGNOSTIC"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="7209017dbc473c94b5625afb72fa4bd46d7dead5b1f917fb3716688d1a50280f"
    payload=json.loads(target.read_text(encoding="utf-8")); unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    assert hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()==payload["canonical_sha256"]=="6fa5272d477e8edf62c9b85d7ef95b7f2549cf2aff9f8094f14ef2ddf68c280a"
    for item in payload["source_identity"]: _assert_frozen_source_identity(item)
    assert payload["study_id"]==rid and payload["fresh_seed_audit"]["selected_family"]=="355xxx"
    assert payload["structure_panel"]["candidate_seeds"]==list(range(355101,355125))
    assert payload["structure_panel"]["candidate_v2_positive_count"]==32 and payload["structure_panel"]["selected_count"]==24
    assert payload["structure_panel"]["selected_panel_sha256"]=="b6492fdc8b1872aeb79e82fc3ad943c3c06f55271418ca441b85fd987b1e6a32"
    assert [x["world_seed"] for x in payload["worlds"]]==list(range(355201,355233))
    assert [x["assignment_seed"] for x in payload["worlds"]]==list(range(355301,355333))
    assert payload["diagnostic_contract"]["world_count"]==32 and payload["diagnostic_contract"]["min_evaluable_worlds"]==24
    assert payload["source_search_contract"]["ticks_max"]==256 and payload["branch_contract"]["post_intervention_ticks"]==16
    assert payload["margin_contract"]["primary_surface"].startswith("offset0") and payload["margin_contract"]["no_effect_threshold"] is True
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_REPLACEMENT_V2_B0_ALL_ANCHOR_POLICY_MARGIN_NO_EXECUTION" and ev["source_doc"]==source
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0 and ev["target_identity"]==payload["canonical_sha256"]
    assert ev["fresh_family"]=="355xxx" and ev["v2_static_supply"]==32 and ev["world_count"]==32
    assert ev["selection_qualification"] is False and ev["same_owner_B2_preserved"] is True and ev["production_runtime_change"] is False
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_FRESH_REPLACEMENT_POLICY_MARGIN_EXECUTION_SEPARATE_UNIT" and decisions[dec]["next_p0"]==next_p0

def test_v0390_fresh355_margin_result_is_frozen_history_and_action_crossing_is_zero() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-DIAGNOSTIC-V2"
    evid=f"EVID-{rid}-PANEL"; dec=f"DEC-{rid}-PANEL"
    next_p0="REVIEW_FIRST_WRITE_TO_ACTION_DIFFERENTIAL_POLICY_GAIN_AFTER_MARGIN_DIAGNOSTIC"
    x=experiments[rid]; out=x["protocol"]["execution_result"]
    assert x["status"]=="COMPLETE_VALID_MARGIN_DIAGNOSTIC_ZERO_SAMPLED_ACTION_CROSSING_DYNAMIC_POLICY_GAIN_REVIEW_REQUIRED"
    assert out["source_commit"]=="2bd7008be1c90a55bd8def8a1558095152af5273" and out["controller_rc"]==out["assessor_rc"]==0
    assert (out["final_world_count"],out["partial_world_count"],out["raw_report_count"],out["world_manifest_count"])==(32,0,32,32)
    assert out["evaluable_offset0_worlds"]==32 and out["censored_no_opportunity_worlds"]==out["invalid_worlds"]==0
    assert out["offset0_sampled_action_divergence_worlds"]==0 and out["bounded_sampled_action_divergence_worlds"]==0
    assert out["bounded_canonical_intent_only_divergence_worlds"]==2
    assert out["offset0_no_logit_manifestation_worlds"]==6 and out["offset0_masked_action_only_logit_effect_worlds"]==2 and out["offset0_valid_action_distribution_shift_worlds"]==24
    assert out["offset0_same_boundary_closure_fraction_median"]==pytest.approx(3.7293676876278657e-05)
    assert out["offset0_same_boundary_closure_fraction_max"]==pytest.approx(0.16305973172762736)
    assert out["bounded_max_same_boundary_closure_fraction_median"]==pytest.approx(0.0046165747001118695)
    assert out["bounded_max_same_boundary_closure_fraction_max"]==pytest.approx(0.6793180670185963) and out["bounded_boundary_flip_worlds"]==0
    assert out["canonical_intent_only_worlds"]==[{"world_seed":355206,"offset":12,"field":"argument_values"},{"world_seed":355224,"offset":14,"field":"argument_values"}]
    assert out["panel_canonical_sha256"]=="a89b66eee43c866e8f2f8c7c5123e25bab599ac98e1172e4ed0acb5080d55f42"
    assert out["panel_file_sha256"]=="d06f841fbd23eca99e39650068218283c0878a231ed543004b86383dbca53119"
    assert out["artifact_manifest_canonical_sha256"]=="02e4bca9761d88c42d486a2c5bc650827a344edbc42d50e2fab824de9832d455"
    assert out["artifact_manifest_file_sha256"]=="932fdd609f3a67e559065eae287fba37522e7ae775f089460fa849b5a6552f94"
    assert out["family_retired"] is True and out["rerun_resume_reassessment_authorized"] is False and out["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["offset0_sampled_action_crossings"]==ev["bounded_sampled_action_crossings"]==0 and ev["bounded_canonical_intent_only_crossings"]==2
    assert ev["offset0_no_logit_manifestation_worlds"]==6 and ev["offset0_masked_only_logit_effect_worlds"]==2 and ev["offset0_valid_action_distribution_shift_worlds"]==24
    assert decisions[dec]["status"]=="VALID_MARGIN_DIAGNOSTIC_ACTION_DIFFERENTIAL_POLICY_GAIN_SOURCE_REVIEW_NEXT" and decisions[dec]["next_p0"]==next_p0


def test_v0391_dynamic_policy_gain_source_review_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-FIRST-WRITE-TO-ACTION-DIFFERENTIAL-POLICY-GAIN-REVIEW"
    source="docs/迭代/v0.391_first_write_to_action_differential_policy_gain_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    next_p0="PREREGISTER_FRESH_COMPACT_WRITE_LOCUS_POLICY_GAIN_DIAGNOSTIC"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]==x["evidence_class"]=="CONTRACT_REVIEW" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="SUBJECT-NN-V2-B0-ALL-ANCHOR-POLICY-MARGIN-DIAGNOSTIC-V2" and x["source_doc"]==source
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False
    f=pr["frozen_v0390"]
    assert f["fresh_family"]=="355xxx" and f["evaluable_worlds"]==32 and f["invalid_worlds"]==0 and f["sampled_action_boundary_flips"]==0 and f["rerun_or_reassessment_authorized"] is False
    timing=pr["production_timing"]
    assert timing["eligibility_decay_before_feedback_snapshot"] is True and timing["feedback_write_consumes_decayed_prior_policy_eligibility"] is True
    assert timing["current_action_sample_after_feedback_write"] is timing["current_sampled_action_mark_committed_after_action"] is True and timing["current_write_can_affect_current_action"] is False
    assert timing["eligibility_decay"]==pytest.approx(0.9) and timing["eligibility_max_age_ticks"]==24 and timing["temporal_basis_schema"]=="single-exponential-scalar-v1"
    sm=pr["schedule_mask_decomposition"]
    assert sm["schedule_zero_worlds"]==6 and sm["structure19_zero_worlds"]==3 and sm["structure19_anchor_ticks"]==[17,23,11]
    assert sm["structure2_zero_worlds"]==2 and sm["structure2_anchor_ticks"]==[20,20]
    assert sm["structure3_internal_control"]=={"odd_tick_zero":21,"even_tick_nonzero":22,"output_period":2}
    assert sm["masked_only_worlds"]==2 and sm["masked_structure_index"]==14 and sm["affected_action_port"]==4 and sm["affected_action"]=="SHARE" and sm["action_mask_false_both_worlds"] is True
    gain=pr["write_gain_decomposition"]
    assert gain["valid_shift_worlds"]==24 and gain["node_only_writes"]==9 and gain["edge_only_writes"]==17 and gain["mixed_writes"]==6
    assert gain["positive_log_write_l1_vs_log_cdf_shift_corr"]==pytest.approx(0.7829315308822402)
    assert gain["valid_action_logit_gain_per_l1_min"]==pytest.approx(0.0021918693291884594)
    assert gain["valid_action_logit_gain_per_l1_median"]==pytest.approx(0.31818391581675826)
    assert gain["valid_action_logit_gain_per_l1_max"]==pytest.approx(0.8921262944385908) and gain["valid_action_logit_gain_span_ratio"]==pytest.approx(407.01618593700607)
    temporal=pr["temporal_credit_boundary"]
    assert temporal["policy_eligibility_is_cumulative_parameter_scalar"] is True and temporal["adjacent_two_mark_scalar_basis_rank"]==1
    assert temporal["existing_dual_basis_available"] is True and temporal["dual_basis_reopen_as_rescue"] is False and temporal["fresh355_exact_latest_mark_vs_aggregate_observed"] is False
    ancestry=pr["canonical_ancestry_boundary"]
    assert ancestry["v0300_component_supported"] is True and ancestry["fresh355_carrier_enabled"] is False and ancestry["provenance_only"] is True and ancestry["new_delayed_consumer_admitted"] is False
    verdict=pr["candidate_verdicts"]
    assert verdict["ACTIVATION_SCHEDULE_AND_ACTION_MASK"]=="SUPPORTED_PARTIAL_ROOT_CAUSE"
    assert verdict["STRUCTURE_DEPENDENT_DYNAMIC_TRANSFER_GAIN"]=="SUPPORTED_MAJOR_OPEN_LAYER"
    assert verdict["CUMULATIVE_SCALAR_HISTORY_MIXING"]=="PLAUSIBLE_UNMEASURED"
    assert verdict["DUAL_TEMPORAL_BASIS_OR_DECAY_TUNING"]=="REJECT_AS_HISTORICAL_RESCUE" and verdict["STEP_SCALE_OR_TEMPERATURE_TUNING"]=="REJECT"
    assert verdict["EVENT_KEYED_DELAYED_ACTION_CONSUMER"]=="NOT_ADMITTED" and verdict["LATENT_OWNER_OR_CORRELATED_MUTATION"]=="NOT_ADMITTED"
    nxt=pr["next_diagnostic_contract"]
    assert nxt["world_count_admitted"]==16 and nxt["observer_only"] is True and nxt["production_runtime_change"] is False and nxt["selection_qualification"] is False
    assert pr["same_owner_B2_changed"] is False and pr["selection_qualification"] is False and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="COMPLETE_ZERO_SIM_DYNAMIC_POLICY_GAIN_SOURCE_REVIEW_COMPACT_WRITE_LOCUS_DIAGNOSTIC_ADMITTED" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["schedule_zero_worlds_explained"]==6 and ev["masked_only_worlds_explained"]==2 and ev["valid_shift_worlds"]==24
    assert ev["history_mixing_identified_root_cause"] is False and ev["dual_temporal_basis_rescue_authorized"] is False and ev["delayed_event_consumer_admitted"] is False
    assert decisions[dec]["status"]=="SOURCE_REVIEW_COMPLETE_FRESH_COMPACT_WRITE_LOCUS_POLICY_GAIN_PREREGISTRATION_NEXT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


def test_v0392_compact_write_locus_policy_gain_prereg_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-COMPACT-WRITE-LOCUS-POLICY-GAIN-DIAGNOSTIC-V1"
    source="docs/迭代/v0.392_fresh_compact_write_locus_policy_gain资格预注册.md"
    target_rel="studies/d1z_subject_vm_compact_write_locus_policy_gain_v1/target.json"
    evid=f"EVID-{rid}-PREREGISTRATION"; dec=f"DEC-{rid}-PREREGISTRATION"
    next_p0="EXECUTE_FRESH_COMPACT_WRITE_LOCUS_POLICY_GAIN_DIAGNOSTIC"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="64b75a4c30ebadc8502411f2ff50b49422501fdf6fa5607624e0a90cda08391e"
    payload=json.loads(target.read_text(encoding="utf-8")); unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    assert hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()==payload["canonical_sha256"]=="e02f1c7ae78c02a3099e841aed4d3b902365a10a6b8d3fcbf7facf9d98e5361f"
    assert len(payload["source_identity"])==32
    for item in payload["source_identity"]: _assert_frozen_source_identity(item)
    assert payload["fresh_seed_audit"]["selected_family"]=="360xxx"
    panel=payload["structure_panel"]
    assert panel["candidate_seeds"]==list(range(360101,360125))
    assert panel["candidate_v1_positive_count"]==65 and panel["candidate_v2_positive_count"]==45
    assert panel["selected_count"]==24 and panel["selected_panel_sha256"]=="6ea60ed236e1077da5750fd7992784f91f49779cb090a7e87cef5926f3549154"
    assert [x["world_seed"] for x in payload["worlds"]]==list(range(360201,360217))
    assert [x["assignment_seed"] for x in payload["worlds"]]==list(range(360301,360317))
    assert payload["source_search_contract"]["ticks_max"]==256
    assert payload["branch_contract"]["future_policy_activations"]==1
    assert payload["observer_contract"]["study_local_only"] is True and payload["observer_contract"]["forward_path_write"] is False
    assert payload["observer_contract"]["capture_latest_nonzero_per_locus_policy_net_mark_before_write"] is True
    assert payload["diagnostic_contract"]["no_prevalence_pass_threshold"] is True and payload["diagnostic_contract"]["selection_qualification"] is False
    x=experiments[rid]; pr=x["protocol"]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["target_identity"]==payload["canonical_sha256"] and pr["target_file_sha256"]=="64b75a4c30ebadc8502411f2ff50b49422501fdf6fa5607624e0a90cda08391e"
    assert pr["source_identity_count"]==32 and pr["world_count"]==16 and pr["source_search_ticks"]==256 and pr["future_policy_activations"]==1 and pr["max_workers"]==16
    assert pr["v1_static_supply"]==65 and pr["v2_static_supply"]==45 and pr["selected_count"]==pr["selected_unique"]==24
    assert pr["observer_only"] is True and pr["shared_runtime_change"] is False and pr["selection_qualification"] is False and pr["same_owner_B2_changed"] is False
    assert pr["learning_rate_temperature_temporal_tuning_authorized"] is False and pr["event_consumer_admitted"] is False and pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    assert pr["prefreeze"]["zero_sim_tests_passed"]==15 and pr["prefreeze"]["target_verify_passed"] is True and pr["next_p0"]==next_p0
    ev=evidence[evid]
    assert ev["status"]=="FROZEN_FRESH_COMPACT_WRITE_LOCUS_POLICY_GAIN_NO_EXECUTION" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["target_identity"]==payload["canonical_sha256"] and ev["source_identity_count"]==32 and ev["world_count"]==16 and ev["zero_sim_tests_passed"]==15
    assert ev["selection_qualification"] is False and ev["same_owner_B2_preserved"] is True and ev["production_runtime_change"] is False and ev["rerun_or_resume_authorized"] is False
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and decisions[dec]["next_p0"]==next_p0
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


def test_v0393_fresh360_gain_result_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="SUBJECT-NN-COMPACT-WRITE-LOCUS-POLICY-GAIN-DIAGNOSTIC-V1"
    exec_id="EXECUTE_FRESH_COMPACT_WRITE_LOCUS_POLICY_GAIN_DIAGNOSTIC"
    review_id="SUBJECT-NN-LEARNED-LOCUS-TO-VALID-ACTION-TRANSFER-PATH-REVIEW"
    source="docs/迭代/v0.393_fresh360_compact_write_locus_policy_gain结果与transfer_path下一步.md"
    evid=f"EVID-{rid}-PANEL"; dec=f"DEC-{rid}-PANEL"
    x=experiments[rid]; out=x["protocol"]["execution_result"]
    assert x["status"]=="COMPLETE_VALID_DESCRIPTIVE_GAIN_DIAGNOSTIC_STRUCTURE_TRANSFER_REVIEW_REQUIRED" and x["source_doc"]==source
    assert out["source_commit"]=="5bc3103c8eeecbc80a2888b0ae9b088acfead992" and out["controller_rc"]==out["assessor_rc"]==0
    assert (out["final_world_count"],out["partial_world_count"],out["raw_report_count"],out["world_manifest_count"])==(16,0,16,16)
    assert out["nonempty_child_stderr_count"]==out["controller_stderr_bytes"]==0 and out["independent_assessment_runs"]==1
    assert out["panel_status"]=="COMPLETE_DESCRIPTIVE_GAIN_DIAGNOSTIC" and out["evaluable_worlds"]==16 and out["censored_worlds"]==out["invalid_worlds"]==0
    assert out["exposure_counts"]=={"ZERO_LOGIT":2,"MASKED_ONLY":1,"VALID_ACTION_SHIFT":13} and out["sampled_action_divergence_worlds"]==0
    assert out["writer_formula_max_relative_error"]==pytest.approx(4.7156187230402655e-08)
    assert out["schedule_zero_worlds"]==[360207,360212] and out["schedule_zero_structure_index"]==12 and out["schedule_zero_node_index"]==6 and out["schedule_zero_next_policy_due"] is False
    assert out["masked_only_worlds"]==[360201] and out["masked_only_structure_index"]==9 and out["masked_only_action_port"]==4 and out["masked_only_action"]=="SHARE" and out["masked_only_action_mask_false"] is True
    assert out["latest_aggregate_same_sign_locus_count"]==26 and out["latest_aggregate_opposite_sign_locus_count"]==0
    assert out["valid_shift_gain_min"]==pytest.approx(0.011318491284626999) and out["valid_action_logit_gain_per_write_l1_max"]==pytest.approx(0.7183921499409716) and out["valid_shift_gain_span_ratio"]==pytest.approx(63.47066334863076)
    assert out["repeated_structure_mean_span_ratio"]==pytest.approx(11.521719464665283)
    assert out["repeated_structure_gain"]["1"]["mean"]==pytest.approx(0.17720915280350652)
    assert out["repeated_structure_gain"]["11"]["mean"]==pytest.approx(0.1293911558259407)
    assert out["repeated_structure_gain"]["16"]["mean"]==pytest.approx(0.4265154157729159)
    assert out["repeated_structure_gain"]["18"]["mean"]==pytest.approx(0.0370183822892885)
    assert out["panel_canonical_sha256"]=="b54fb5a64993d6e924fca7f27261a56923c853de553eac7d98e3958421312787"
    assert out["panel_file_sha256"]=="5d64b2a9c25e6cd1ed4ac130de1fddcdc79fcf8f6bea4ec8099aabe05dc3f903"
    assert out["artifact_manifest_canonical_sha256"]=="6559175c91c81164cb8a4ee70e008db8c24963e89ac7529e8191395ef8f8a3c3"
    assert out["artifact_manifest_file_sha256"]=="b3b34580d67286ae01ed923320f46b3558909d79593d5ccd5ab3cbc49244f2dc"
    assert out["selection_qualification"] is False and out["step_scale_temperature_temporal_tuning_authorized"] is False and out["event_keyed_delayed_consumer_admitted"] is False and out["same_owner_B2_changed"] is False
    assert out["latent_ownership_mechanism_admitted"] is False and out["correlated_mutation_mechanism_admitted"] is False and out["family_retired"] is True and out["rerun_resume_reassessment_authorized"] is False and out["next_p0"]==review_id
    ex=experiments[exec_id]
    assert ex["status"]=="COMPLETE_SINGLE_USE_FORMAL_AND_SINGLE_ASSESSMENT" and ex["protocol"]["simulation_runs"]==16 and ex["protocol"]["assessment_runs"]==1 and ex["protocol"]["rerun_resume_reassessment_authorized"] is False
    ev=evidence[evid]
    assert ev["status"]=="COMPLETE_VALID_DESCRIPTIVE_GAIN_DIAGNOSTIC_STRUCTURE_TRANSFER_REVIEW_REQUIRED" and ev["simulation_runs"]==16 and ev["evaluable_worlds"]==16 and ev["invalid_worlds"]==0
    assert ev["writer_formula_max_relative_error"]==pytest.approx(4.7156187230402655e-08) and ev["valid_shift_gain_span_ratio"]==pytest.approx(63.47066334863076)
    assert ev["selection_qualification"] is False and ev["tuning_authorized"] is False and ev["event_consumer_admitted"] is False and ev["rerun_or_reassessment_authorized"] is False
    assert decisions[dec]["status"]=="VALID_GAIN_DIAGNOSTIC_EXACT_TRANSFER_PATH_SOURCE_REVIEW_NEXT" and decisions[dec]["next_p0"]==review_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


def test_v0394_transfer_path_review_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="SUBJECT-NN-LEARNED-LOCUS-TO-VALID-ACTION-TRANSFER-PATH-REVIEW"
    source="docs/迭代/v0.394_learned_locus_to_valid_action_transfer_path_source-first审查.md"
    evid=f"EVID-{rid}"; dec=f"DEC-{rid}"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_EXISTING_DYNAMIC_TRANSFER_JACOBIAN_OWNER_CONFIRMED_FRESH_INTEGRATED_SELECTION_RETURN_ADMITTED" and x["source_doc"]==source
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False and pr["new_mechanism_admitted"] is False
    assert pr["production_learned_node_read_confirmed"] is True and pr["production_learned_edge_read_confirmed"] is True and pr["existing_policy_causal_trace_confirmed"] is True
    fd=pr["zero_sim_basis_adjoint_finite_difference"]
    assert fd["simulation_created"] is False and max(item["abs_error"] for item in fd["zero_delay_checks"])==pytest.approx(0.00013208389282226562)
    assert fd["delay1_node_current_to_downstream_analytic"]==fd["delay1_node_current_to_downstream_numeric"]==0.0
    assert fd["not_due_rank"]==-1 and fd["not_due_analytic"]==fd["not_due_numeric"]==0.0
    assert pr["static_v2_dynamic_execution_guaranteed"] is False and pr["static_v2_dynamic_gain_threshold_added"] is False and pr["first_write_B2_preserved"] is True
    assert pr["step_scale_temperature_temporal_tuning_authorized"] is False and pr["event_consumer_admitted"] is False and pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    ev=evidence[evid]
    assert ev["status"]=="COMPLETE_ZERO_SIM_EXISTING_DYNAMIC_TRANSFER_JACOBIAN_OWNER_CONFIRMED" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["existing_policy_causal_trace_confirmed"] is True and ev["basis_adjoint_finite_difference_supported"] is True and ev["dynamic_gain_selector_admitted"] is False
    assert ev["same_owner_B2_preserved"] is True and ev["tuning_authorized"] is False and ev["selection_qualification"] is False
    assert decisions[dec]["status"]=="EXISTING_TRANSFER_OWNER_CONFIRMED_FRESH_V2_INTEGRATED_SELECTION_PREREG_NEXT"
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


def test_v0395_fresh_v2_integrated_selection_v5_prereg_is_frozen_history() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="PREREGISTER_FRESH_V2_CAPABILITY_INTEGRATED_B2_B4_SELECTION_V5"
    study_id="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V5"
    source="docs/迭代/v0.395_fresh_v2_capability_integrated_B2_B4_selection_v5预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/target.json"
    evid=f"EVID-{study_id}-PREREGISTRATION"; dec=f"DEC-{study_id}-PREREGISTRATION"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="97c6a2840896214a63cf3f8b8168aadb6635dc5fbf6c09d0006a46ac9bdd2054"
    payload=json.loads(target.read_text(encoding="utf-8")); unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    assert hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()==payload["canonical_sha256"]=="942edc331072803477a8aaa6290bf5380f179275b3eecd299d761202bcfe22c2"
    assert len(payload["source_identity"])==82
    repair_changed_paths={
        "studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/run_probe.py",
        "studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/test_contract.py",
    }
    for item in payload["source_identity"]:
        if item["path"] not in repair_changed_paths: _assert_frozen_source_identity(item)
    assert payload["fresh_seed_audit"]["selected_family"]=="362xxx"
    p1,p2=payload["structure_panels"]["P1"],payload["structure_panels"]["P2"]
    assert (p1["candidate_positive_count"],p2["candidate_positive_count"])==(41,37)
    assert p1["selected_panel_sha256"]=="0bb9761098dd05e3105627b24843cde548d961daf7f4c256594b95e593c47d23"
    assert p2["selected_panel_sha256"]=="1560520ee3fe43a46ea9be148e2a3663e24a9b07b29cc578dfa914f355ba081d"
    assert payload["structure_supply_contract"]["dynamic_gain_threshold"] is None and payload["structure_supply_contract"]["world_or_fitness_outcome_used"] is False
    pre=payload["mechanical_preflight"]
    assert pre["preregistration_simulation_runs"]==0 and pre["synthetic_and_static_tests_passed"]==40 and pre["parent_v4_regression_tests_passed"]==38 and pre["repaired_clone_exact_continuation_regression_tests_passed"]==4
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and x["source_doc"]==source
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["target_identity"]==payload["canonical_sha256"] and pr["source_identity_count"]==82
    assert pr["same_owner_B2_preserved"] is True and pr["selection_qualification"] is False
    ev=evidence[evid]
    assert ev["status"]=="TARGET_FROZEN_NOT_EXECUTED" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["target_identity"]==payload["canonical_sha256"] and ev["source_identity_count"]==82 and ev["dynamic_gain_selector_used"] is False
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_EXECUTION_SEPARATE_SINGLE_USE_UNIT"
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


def test_v0396_v5_execution_halt_is_mechanical_unassessed_and_362_retired() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="EXECUTE_FRESH_V2_CAPABILITY_INTEGRATED_B2_B4_SELECTION_V5"
    repair="REPAIR_INTEGRATED_V5_REPORT_PROVENANCE_SYMBOL_CLOSURE_ZERO_SIM"
    source="docs/迭代/v0.396_fresh_v2_integrated_selection_v5执行中止与report_provenance调用缺口.md"
    evid="EVID-SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V5-EXECUTION-HALTED"
    dec="DEC-SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V5-EXECUTION-HALTED"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="HALTED_MECHANICAL_REPORT_PROVENANCE_NAMEERROR_NO_ASSESSMENT" and x["source_doc"]==source
    assert pr["source_commit"]=="10137e54ccccb84f42cd757739a0b8012bb8ce51" and pr["controller_rc"]==1
    assert (pr["final_arm_count"],pr["partial_arm_count"],pr["observation_report_count"],pr["arm_manifest_count"])==(0,16,0,0)
    assert pr["nonempty_child_stderr_count"]==1 and pr["assessment_runs"]==0 and pr["assessment_forbidden"] is True
    assert pr["failure_symbol"]=="STATIC_AFFORDANCE_SCHEMA" and pr["family_retired"] is True and pr["rerun_resume_reassessment_authorized"] is False and pr["selection_qualification"] is False
    assert pr["next_p0"]==repair and repair in experiments
    ev=evidence[evid]
    assert ev["status"]=="HALTED_MECHANICAL_NO_SCIENCE_NO_ASSESSMENT" and ev["final_arm_count"]==0 and ev["partial_arm_count"]==16 and ev["assessment_runs"]==0
    assert ev["controller_stderr_sha256"]=="f18d08c034622a568b4c62c77dbb030a30c625ae27ce228b22ddb95e7f606f5f"
    assert ev["child_stderr_sha256"]=="5a01c8db4f8a3ba1f264277488433a910dde32222c91ce84ec0eac3cf96cc7b4"
    assert decisions[dec]["status"]=="FORMAL_HALTED_ASSESSMENT_FORBIDDEN_FRESH_REPAIR_REQUIRED" and decisions[dec]["next_p0"]==repair
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


def test_v0397_integrated_v5_report_provenance_closure_repair_is_active() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REPAIR_INTEGRATED_V5_REPORT_PROVENANCE_SYMBOL_CLOSURE_ZERO_SIM"
    next_id="PREREGISTER_FRESH_REPLACEMENT_V2_CAPABILITY_INTEGRATED_B2_B4_SELECTION_V6"
    source="docs/迭代/v0.397_integrated_v5_report_provenance_symbol_closure_zero_sim修复.md"
    evid="EVID-SUBJECT-NN-INTEGRATED-V5-REPORT-PROVENANCE-SYMBOL-CLOSURE-REPAIR"
    dec="DEC-SUBJECT-NN-INTEGRATED-V5-REPORT-PROVENANCE-SYMBOL-CLOSURE-REPAIR"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_REPORT_PROVENANCE_SYMBOL_CLOSURE_REPAIRED_FRESH_V6_PREREG_NEXT"
    assert x["source_doc"]==source and x["parent_experiment_id"]=="EXECUTE_FRESH_V2_CAPABILITY_INTEGRATED_B2_B4_SELECTION_V5"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["shared_runtime_change"] is pr["production_runtime_change"] is False
    assert pr["retired_family"]=="362xxx" and pr["retired_family_reuse_authorized"] is False and pr["partial_science_read"] is False and pr["assessment_runs"]==0
    assert pr["old_failure_symbol"]=="STATIC_AFFORDANCE_SCHEMA" and pr["missing_globals_before_fix"]==["STATIC_AFFORDANCE_SCHEMA"] and pr["missing_globals_after_fix"]==[]
    assert pr["direct_regression_red_before_fix"]==2 and pr["direct_regression_green_after_fix"]==2 and pr["study_contract_tests_passed"]==42
    assert pr["run_arm_global_symbol_closure_regression"] is True and pr["report_provenance"]=={"static_affordance_schema":"static-sampled-policy-causal-learning-affordance-v2"}
    assert pr["science_contract_changed"] is False and pr["same_owner_B2_changed"] is False and pr["selection_qualification"] is False and pr["next_p0"]==next_id
    changed=pr["repair_changed_paths"]
    assert changed==["studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/run_probe.py","studies/d1z_subject_vm_sampled_policy_selection_integrated_v5/test_contract.py"]
    assert pr["historical_target_source_sha256"][changed[0]]=="48232811cdbd1856f16c6375e78f291a9b6160fb6776e7caa9a7e2a26e84b760"
    assert pr["historical_target_source_sha256"][changed[1]]=="f6e70eb16d4c4f6a83a7576306496031ced47edcdd061008280e77b78f1bd77e"
    assert next_id in experiments
    ev=evidence[evid]
    assert ev["status"]=="ZERO_SIM_REPORT_PROVENANCE_SYMBOL_CLOSURE_REPAIRED" and ev["simulation_runs"]==ev["simulation_step_calls"]==0 and ev["selection_qualification"] is False
    assert ev["direct_regression_red_before_fix"]==ev["direct_regression_green_after_fix"]==2 and ev["study_contract_tests_passed"]==42
    assert decisions[dec]["status"]=="REPORT_PROVENANCE_CLOSURE_REPAIRED_FRESH_V6_REPLACEMENT_PREREG_NEXT" and decisions[dec]["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    assert dec in manifest["recent_decision_ids"]


def test_v0398_fresh364_v6_replacement_prereg_is_frozen_history() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="PREREGISTER_FRESH_REPLACEMENT_V2_CAPABILITY_INTEGRATED_B2_B4_SELECTION_V6"
    study_id="SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V6"
    source="docs/迭代/v0.398_fresh_replacement_v2_capability_integrated_B2_B4_selection_v6预注册.md"
    target_rel="studies/d1z_subject_vm_sampled_policy_selection_integrated_v6/target.json"
    evid=f"EVID-{study_id}-PREREGISTRATION"; dec=f"DEC-{study_id}-PREREGISTRATION"
    target=ROOT/target_rel
    assert hashlib.sha256(target.read_bytes()).hexdigest()=="18181a3d511dfb20e6b7eb0c31cde2c743d4b9ea729ae995c4e3922efdacd8be"
    payload=json.loads(target.read_text(encoding="utf-8")); unsigned={k:v for k,v in payload.items() if k!="canonical_sha256"}
    assert hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()==payload["canonical_sha256"]=="1e2e5bc523ea386586f64338bcb995b18dfdb16adaffa5d565d44b5e1d0b2ea6"
    assert len(payload["source_identity"])==93
    for item in payload["source_identity"]: _assert_frozen_source_identity(item)
    audit=payload["fresh_seed_audit"]
    assert audit["selected_family"]=="364xxx" and [x["family"] for x in audit["rejected_families"]]==["363xxx"] and audit["world_simulation_runs_during_audit"]==0
    p1,p2=payload["structure_panels"]["P1"],payload["structure_panels"]["P2"]
    assert (p1["candidate_positive_count"],p2["candidate_positive_count"])==(39,37)
    assert p1["selected_panel_sha256"]=="fae11f5a07be021ee685b1224ef401080e25068a4875809acfb54eeca3f72398"
    assert p2["selected_panel_sha256"]=="00a2f76069d0989b9139f0985f39302db0a19d3fb0d99cd1b5221954eb756c88"
    pre=payload["mechanical_preflight"]
    assert pre["synthetic_and_static_tests_passed"]==42 and pre["parent_repaired_v5_regression_tests_passed"]==42 and pre["run_arm_global_symbol_closure_regression"] is True and pre["report_provenance_v2_smoke"] is True
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and x["source_doc"]==source
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["target_identity"]==payload["canonical_sha256"] and pr["source_identity_count"]==93
    assert pr["dynamic_gain_threshold"] is None and pr["same_owner_B2_preserved"] is True and pr["selection_qualification"] is False
    ev=evidence[evid]
    assert ev["status"]=="TARGET_FROZEN_NOT_EXECUTED" and ev["target_identity"]==payload["canonical_sha256"] and ev["source_identity_count"]==93
    assert decisions[dec]["status"]=="PREREGISTRATION_COMPLETE_EXECUTION_SEPARATE_SINGLE_USE_UNIT"


def test_v0399_fresh364_v6_valid_nonqualification_is_frozen_history() -> None:
    experiments={item["id"]:item for item in _json("state/experiment_registry.json")["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="EXECUTE_FRESH_REPLACEMENT_V2_CAPABILITY_INTEGRATED_B2_B4_SELECTION_V6"
    review="REVIEW_VALID_V6_HERITABLE_SELECTION_VS_LIFETIME_PLASTIC_POLICY_ALIGNMENT"
    source="docs/迭代/v0.399_fresh364_integrated_selection_v6_valid_not_qualified与plasticity_selection_alignment下一步.md"
    evid="EVID-SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V6-PANEL"
    dec="DEC-SUBJECT-NN-SAMPLED-POLICY-BALANCED-ALL-PAIR-INTEGRATED-B2-B4-SELECTION-V6-PANEL"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_VALID_NOT_QUALIFIED_SECOND_VALID_INTEGRATED_NEGATIVE_DYNAMIC_ALIGNMENT_REVIEW_REQUIRED" and x["source_doc"]==source
    assert pr["source_commit"]=="2b2136c427bf52b3219bd0337e83c92caa1a504f" and (pr["controller_rc"],pr["final_arm_count"],pr["partial_arm_count"])==(0,32,0)
    assert pr["assessment_runs"]==1 and pr["assessor_rc"]==0 and pr["panel_status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE"
    assert pr["stage_census"]=={"prospective_side_tasks":96,"no_B0":60,"B0":36,"B0_no_B2":27,"B2":9,"B2_no_B3":1,"B3":8,"B3_no_B4":6,"complete_B0_B4":2}
    assert (pr["standing_designated_branch_count"],pr["standing_B0"],pr["standing_B0_with_subject_vm_logit_difference"],pr["standing_B2"])==(16,5,5,0)
    assert pr["second_valid_integrated_negative_after_v4"] is True and pr["third_fresh_integrated_panel_authorized_before_source_review"] is False
    assert evidence[evid]["status"]=="VALID_SECOND_INTEGRATED_NOT_QUALIFIED_OR_INCONCLUSIVE_DYNAMIC_ALIGNMENT_REVIEW_REQUIRED"
    assert decisions[dec]["status"]=="VALID_SECOND_INTEGRATED_NONQUALIFICATION_NO_THIRD_FRESH_PANEL_DYNAMIC_ALIGNMENT_SOURCE_REVIEW_NEXT" and decisions[dec]["next_p0"]==review


def test_v0400_plasticity_selection_alignment_review_admits_only_generic_intrinsic_evolvability() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_VALID_V6_HERITABLE_SELECTION_VS_LIFETIME_PLASTIC_POLICY_ALIGNMENT"
    next_id="IMPLEMENT_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY"
    source="docs/迭代/v0.400_V6后heritable_selection与lifetime_plasticity动态对齐_source-first审查.md"
    evid="EVID-SUBJECT-NN-V6-PLASTICITY-SELECTION-EVOLVABILITY-ALIGNMENT-REVIEW"
    dec="DEC-SUBJECT-NN-V6-PLASTICITY-SELECTION-EVOLVABILITY-ALIGNMENT-REVIEW"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_GENERIC_NODE_INTRINSIC_EVOLVABILITY_GAP_CONFIRMED_COMPONENT_IMPLEMENTATION_ADMITTED"
    assert x["source_doc"]==source and pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False
    assert pr["global_step_scale_is_heritable"] is False and pr["per_entity_learning_rate_owner_admitted"] is False and pr["latent_owner_admitted"] is False and pr["correlated_motif_mutation_admitted"] is False
    assert pr["structural_mutation_coverage_gap"]["node_activation_period"] is True and pr["structural_mutation_coverage_gap"]["node_bias"] is True
    z=pr["zero_sim_sg06a_birth_probe"]
    assert (z["lineages"],z["generations"],z["expressed_nodes"],z["expressed_edges"])==(16,4,29,21)
    assert z["expressed_phase_values"]==[0,1,2,3] and z["expressed_period_values"]==[1] and z["nonzero_expressed_base_bias_count"]==0 and z["max_abs_base_bias"]==0.0
    assert z["node_expression_mutations"]==33 and z["node_operator_mutations"]==23 and z["node_phase_mutations"]==29 and z["node_output_mutations"]==28 and z["edge_parameter_mutations"]==24
    assert pr["period_independent_dynamic_manifestation_evidence"] is True and pr["base_bias_v6_root_cause_claimed"] is False
    assert pr["admitted_component"]=="GENERIC_NODE_INTRINSIC_PARAMETER_EVOLVABILITY_PERIOD_AND_BASE_BIAS" and pr["component_is_selection_rescue"] is False and pr["selection_qualification"] is False and pr["same_owner_B2_changed"] is False and pr["V7_authorized"] is False
    nx=experiments[next_id]
    assert nx["status"] in {"IMPLEMENTED_FOCUSED_GREEN_FULL_PENDING","COMPLETE_GENERIC_NODE_INTRINSIC_EVOLVABILITY_FULL_VALIDATED"} and nx["type"]=="ENGINEERING" and nx["new_mechanism"] is True
    ma=nx["mechanism_admission"]; assert ma["mechanism_kind"]=="generic-graph-evolvability" and ma["unexplained_observation_evidence_ids"]==[evid] and "node_activation_period" in ma["existing_mechanisms_inadequate_reason"] and "node_bias" in ma["existing_mechanisms_inadequate_reason"]
    assert nx["protocol"]["shared_runtime_change"] is True and nx["protocol"]["version_bump_required"] is True and nx["protocol"]["full_required"] is True and nx["protocol"]["selection_qualification"] is False
    ev=evidence[evid]
    assert ev["status"]=="ZERO_SIM_GENERIC_NODE_INTRINSIC_PARAMETER_EVOLVABILITY_GAP_CONFIRMED" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["node_activation_period_heritable"] is True and ev["node_activation_period_birth_mutable"] is False and ev["node_bias_heritable"] is True and ev["node_bias_birth_mutable"] is False
    assert ev["generic_period_component_admitted"] is ev["generic_bias_component_admitted"] is True and ev["base_bias_v6_root_cause_claimed"] is False
    assert decisions[dec]["status"]=="GENERIC_NODE_INTRINSIC_EVOLVABILITY_COMPONENT_ADMITTED_NO_V7" and decisions[dec]["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNSELECT-D-SELECTION"]["evidence_ids"]
    assert evid in by["HYP-SUBNNSELECT-E-IDENTIFIABILITY"]["evidence_ids"]
    assert (ROOT/source).is_file()


def test_v0401_generic_node_intrinsic_evolvability_pending_or_complete() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="IMPLEMENT_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY"
    source="docs/迭代/v0.401_generic_node_intrinsic_period_bias_evolvability工程.md"
    evid="EVID-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PARAMETER-EVOLVABILITY-ENGINEERING"
    dec="DEC-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PARAMETER-EVOLVABILITY-ENGINEERING"
    full_next="COMPLETE_IMPACT_REQUIRED_FULL_FOR_GENERIC_NODE_INTRINSIC_PARAMETER_EVOLVABILITY"
    post_full="PREREGISTER_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY_SOURCE_HEALTH"
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="ENGINEERING" and x["evidence_class"]=="ENGINEERING_COMPONENT" and x["new_mechanism"] is True
    assert x["parent_experiment_id"]=="REVIEW_VALID_V6_HERITABLE_SELECTION_VS_LIFETIME_PLASTIC_POLICY_ALIGNMENT" and x["source_doc"]==source
    ma=x["mechanism_admission"]
    assert ma["mechanism_kind"]=="generic-graph-evolvability" and ma["unexplained_observation_evidence_ids"]==["EVID-SUBJECT-NN-V6-PLASTICITY-SELECTION-EVOLVABILITY-ALIGNMENT-REVIEW"]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["baseline_commit"]=="af01e8c93e8c3df5f3dcbd484c204c9fd7987793"
    assert pr["baseline_engineering_version"]=="0.265.0" and pr["engineering_version"]=="0.266.0" and pr["subject_vm_runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["checkpoint_schema_changed"] is False and pr["shared_runtime_change"] is True and pr["version_bump_required"] is True and pr["full_required"] is True
    assert pr["config_fields"]==["node_period_probability","max_activation_period","node_bias_probability","bias_mutation_std","bias_min","bias_max"]
    assert pr["stateless_mutation_streams"]=={"period":[510,511,512],"bias":[520,521,522,523]}
    assert pr["period_min"]==1 and pr["period_max_from_config"]=="max_activation_period" and pr["bias_additive_bounded"] is True and pr["role_neutral"] is True
    assert pr["default_off_exact_parity_required"] is True and pr["default_off_config_identity_preserved"] is True and pr["newborn_learned_delta_reset_preserved"] is True
    assert pr["pre_implementation_regression"]=={"passed":0,"failed":5} and pr["post_implementation_component_regression"]=={"passed":5,"failed":0}
    assert pr["related_regression"]["passed"]==31 and pr["related_regression"]["failed"]==0 and len(pr["related_regression"]["files"])==4
    sanity=pr["role_neutral_recode_sanity"]
    assert sanity["output_ports"]==[1,7] and sanity["child_periods"]==[3,3] and sanity["child_biases"][0]==sanity["child_biases"][1]
    assert sanity["child_learned_bias_deltas"]==[0.0,0.0] and sanity["node_period_mutations"]==sanity["node_bias_mutations"]==[1,1] and sanity["birth_mutation_cost_units"]==[4,4]
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False and pr["same_owner_B2_changed"] is False
    assert pr["step_scale_temperature_temporal_tuning_authorized"] is False and pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    assert pr["post_full_next_p0"]==post_full
    ev=evidence[evid]
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0 and ev["engineering_version"]=="0.266.0" and ev["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert ev["pre_implementation_failed"]==5 and ev["post_implementation_passed"]==5 and ev["related_regression_passed"]==31
    assert ev["default_off_config_identity_preserved"] is True and ev["role_neutral_recode_exact"] is True and ev["newborn_learned_delta_reset_preserved"] is True
    assert ev["selection_qualification"] is False and ev["V7_authorized"] is False
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    de=decisions[dec]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    proposals={item["id"]:item for item in hypotheses["mechanism_proposals"]}
    assert proposals["MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"]["status"]=="HYPOTHESIS_ONLY"
    assert proposals["MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION"]["status"]=="HYPOTHESIS_ONLY"
    assert (ROOT/source).is_file()
    if x["status"]=="IMPLEMENTED_FOCUSED_GREEN_FULL_PENDING":
        assert pr["full_validation_status"]=="PENDING" and pr["full_validation_source_tree_sha256"] is None
        assert pr["full_validation_completed_batch_count"]==pr["full_validation_nonzero_batch_count"]==pr["full_validation_timeout_count"]==0
        assert ev["status"]=="IMPLEMENTED_FOCUSED_GREEN_FULL_PENDING" and ev["full_validation_status"]=="PENDING"
        assert de["status"]=="ENGINEERING_IMPLEMENTED_FOCUSED_GREEN_FULL_PENDING" and de["next_p0"]==full_next
        assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]==rid
        assert experiments_doc["next_experiment_ids"]==manifest["next_experiment_ids"]==[]
        assert manifest["active_iteration_source"]==source and manifest["active_task"]["id"]==rid
        assert pr["next_p0"]==manifest["active_task"]["next_p0"]==full_next
        assert issue["status"]=="ACTIVE_GENERIC_NODE_INTRINSIC_EVOLVABILITY_ENGINEERING_FULL_PENDING" and issue["next_experiment_ids"]==[]
        assert by["HYP-SUBNNSELECT-D-SELECTION"]["status"]=="SELECTION_RETEST_BLOCKED_INTRINSIC_EVOLVABILITY_FULL_PENDING"
        assert by["HYP-SUBNNSELECT-E-IDENTIFIABILITY"]["status"]=="GENERIC_NODE_INTRINSIC_EVOLVABILITY_IMPLEMENTED_FULL_PENDING"
    else:
        assert x["status"]=="COMPLETE_GENERIC_NODE_INTRINSIC_EVOLVABILITY_FULL_VALIDATED"
        assert pr["full_validation_status"]=="COMPLETE_PASSED" and isinstance(pr["full_validation_source_tree_sha256"],str) and len(pr["full_validation_source_tree_sha256"])==64
        assert pr["full_validation_core_test_file_count"]>0 and pr["full_validation_completed_batch_count"]==pr["full_validation_planned_batch_count"]>0
        assert pr["full_validation_shard_count"]>0 and pr["full_validation_nonzero_batch_count"]==pr["full_validation_timeout_count"]==0
        assert ev["status"]=="COMPLETE_GENERIC_NODE_INTRINSIC_EVOLVABILITY_FULL_VALIDATED" and ev["full_validation_status"]=="COMPLETE_PASSED"
        assert de["status"]=="ENGINEERING_COMPLETE_GENERIC_NODE_INTRINSIC_EVOLVABILITY_FULL_VALIDATED_SOURCE_HEALTH_NEXT" and de["next_p0"]==post_full
        assert pr["next_p0"]==post_full
        assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid

def test_v0402_intrinsic_source_health_preregistration_is_frozen_without_selection_execution() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="PREREGISTER_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY_SOURCE_HEALTH"
    execute="EXECUTE_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY_SOURCE_HEALTH"
    source="docs/迭代/v0.402_generic_node_intrinsic_period_bias_source_health资格预注册.md"
    target="studies/d1z_subject_vm_node_intrinsic_evolvability_source_health_v1/target.json"
    evid="EVID-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PARAMETER-EVOLVABILITY-SOURCE-HEALTH-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PARAMETER-EVOLVABILITY-SOURCE-HEALTH-PREREGISTRATION"
    canonical="0a4b4572ee3d225b3d3398c9d9d9786f83cd9d5da2e53b6de2c38f1df5e573d3"
    file_sha="9f9c1d1574ec03bf5a19a2edf04988bfabb3810be42af05e50b86059aadc3e24"
    seeds=[158583581,1039808043,1515504341]
    x=experiments[rid]; pr=x["protocol"]
    assert x["type"]=="PREREGISTRATION_UNIT" and x["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and x["new_mechanism"] is False
    assert x["parent_experiment_id"]=="IMPLEMENT_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY" and x["source_doc"]==source
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["runtime_baseline_version"]=="0.266.0" and pr["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["target_path"]==target and pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha and pr["source_identity_count"]==14
    assert pr["fresh_commit_derived_seeds"]==seeds and pr["lineages"]==16 and pr["replacement_generations"]==4
    assert pr["prefreeze"]=={"contract_tests_passed":10,"synthetic_smoke_seed":999,"synthetic_smoke_lineages":2,"synthetic_smoke_generations":2,"synthetic_smoke_qualified":True,"formal_seed_execution_count":0,"formal_result_root_absent":True,"target_rebuild_exact":True,"target_verify_passed":True}
    assert pr["direct_subject_vm_runtime_only"] is True and pr["fitness_selection_enabled"] is False and pr["world_environment_used"] is False
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False and pr["same_owner_B2_changed"] is False
    assert pr["step_scale_temperature_temporal_tuning_authorized"] is False and pr["latent_ownership_mechanism_authorized"] is False and pr["correlated_mutation_mechanism_authorized"] is False
    execution=experiments[execute]
    assert execution["parent_experiment_id"]==rid and execution["protocol"]["target_identity"]==canonical and execution["protocol"]["formal_seeds"]==seeds
    ev=evidence[evid]
    assert ev["status"]=="TARGET_FROZEN_ZERO_SELECTION_SOURCE_HEALTH_EXECUTION_PENDING" and ev["simulation_runs"]==ev["simulation_step_calls"]==ev["formal_seed_execution_count"]==0
    assert ev["target_identity"]==canonical and ev["target_file_sha256"]==file_sha and ev["result_root_present_at_freeze"] is False
    de=decisions[dec]
    assert de["status"]=="SOURCE_HEALTH_TARGET_FROZEN_EXECUTION_SEPARATE_NO_SELECTION_V7" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"]
    import hashlib, json as _jsonmod
    target_data=_jsonmod.loads((ROOT/target).read_text())
    assert target_data["canonical_sha256"]==canonical
    assert hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==file_sha
    assert len(target_data["source_identity"])==14
    for item in target_data["source_identity"]:
        _assert_frozen_source_identity(item)
    assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid
    assert (ROOT/source).is_file()


def test_v0403_intrinsic_source_health_qualifies_generic_substrate_but_keeps_selection_blocked() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="EXECUTE_GENERIC_SUBJECT_VM_NODE_INTRINSIC_PARAMETER_EVOLVABILITY_SOURCE_HEALTH"
    review="REVIEW_QUALIFIED_GENERIC_NODE_INTRINSIC_EVOLVABILITY_BEFORE_SELECTION_RETEST"
    source="docs/迭代/v0.403_generic_node_intrinsic_period_bias_source_health资格结果与下一步.md"
    result="docs/results/SUBJECT_NN_GENERIC_NODE_INTRINSIC_EVOLVABILITY_SOURCE_HEALTH.md"
    evid="EVID-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PARAMETER-EVOLVABILITY-SOURCE-HEALTH-PANEL"
    dec="DEC-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PARAMETER-EVOLVABILITY-SOURCE-HEALTH-PANEL"
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_QUALIFIED_GENERIC_INTRINSIC_EVOLVABILITY_SOURCE_HEALTH_POST_REVIEW_REQUIRED" and x["source_doc"]==source
    assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_source_health_seed_runs"]==3 and pr["runner_rc"]==0
    assert pr["source_commit"]=="5619adebf7613f6989869857320f1df5f3a44c02" and pr["qualified"] is True and pr["qualified_seed_count"]==pr["seed_count"]==3
    assert pr["study_sha256"]=="7a1d40f6be9a1d8154b0152b3bd7b5607f97f75c6220c66609fd44827bb89861"
    assert pr["study_report_file_sha256"]=="2d786c8734f767646ceeb8d0ed35fda5a4c92bc3473c68fb006ce27bd62bb30b"
    assert pr["artifact_manifest_file_sha256"]=="0489037fa0560556f73724ef6c102d2921bfc88b83e8ca612948b040966608c1"
    assert pr["intrinsic_only_period_mutations_per_seed"]==pr["intrinsic_only_bias_mutations_per_seed"]==[64,64,64]
    assert pr["intrinsic_only_nondefault_period_count_by_seed"]=={"158583581":25,"1039808043":23,"1515504341":26}
    assert pr["intrinsic_only_nonzero_bias_count_by_seed"]=={"158583581":28,"1039808043":32,"1515504341":28}
    assert all(pr[k] is True for k in ("repeatability_exact_all_seeds","role_recode_exact_all_seeds","mutated_variant_heredity_exact_all_seeds","newborn_learned_delta_reset_all_seeds","default_off_identity_exact_all_seeds","clone_checkpoint_exact_all_seeds","coexistence_all_registered_families_positive"))
    totals=pr["coexistence_mutation_totals"]
    assert len(totals)==12 and all(int(v)>0 for v in totals.values()) and totals["node_period_mutations"]==totals["node_bias_mutations"]==192 and totals["node_retention_mutations"]==138
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False and pr["rerun_authorized"] is False and pr["next_p0"]==review
    ev=evidence[evid]
    assert ev["status"]=="QUALIFIED_GENERIC_NODE_INTRINSIC_EVOLVABILITY_SOURCE_HEALTH_3_OF_3" and ev["qualified_seed_count"]==ev["seed_count"]==3
    assert ev["selection_qualification"] is False and ev["V7_authorized"] is False and ev["rerun_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="SOURCE_HEALTH_QUALIFIED_ZERO_SIM_POST_REVIEW_BEFORE_SELECTION_RETEST" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"]
    assert (ROOT/source).is_file() and (ROOT/result).is_file()


def test_v0404_post_source_health_review_admits_alignment_discriminator_not_v7() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_QUALIFIED_GENERIC_NODE_INTRINSIC_EVOLVABILITY_BEFORE_SELECTION_RETEST"
    next_id="PREREGISTER_GENERIC_NODE_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT_DISCRIMINATOR"
    source="docs/迭代/v0.404_intrinsic_evolvability_source_health后plasticity_selection_alignment_source-first审查.md"
    evid="EVID-SUBJECT-NN-INTRINSIC-EVOLVABILITY-POST-SOURCE-HEALTH-SELECTION-ALIGNMENT-REVIEW"
    dec="DEC-SUBJECT-NN-INTRINSIC-EVOLVABILITY-POST-SOURCE-HEALTH-SELECTION-ALIGNMENT-REVIEW"
    assert experiments_doc["active_experiment_id"] != rid and manifest["active_experiment_id"] != rid
    assert experiments[rid]["next_experiment_ids"] == [next_id]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT_DISCRIMINATOR_ADMITTED_NO_V7" and x["source_doc"]==source
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False
    assert pr["source_health_qualified"] is True and pr["selection_qualification"] is False and pr["V7_authorized"] is False
    assert pr["existing_selection_auto_enables_intrinsic_mutation"] is False and pr["v6_mutation_evolution_enabled"] is False
    profiles=pr["f1_existing_profiles"]
    assert profiles["standing"]=={"topology_mutation_probability":0.75,"node_period_probability":0.0,"node_bias_probability":0.0}
    assert profiles["ecological"]=={"topology_mutation_probability":0.01,"node_period_probability":0.0,"node_bias_probability":0.0}
    assert profiles["none"]=={"topology_mutation_probability":0.0,"node_period_probability":0.0,"node_bias_probability":0.0}
    assert pr["period_bias_only_f1_config_constructible_without_runtime_change"] is True and pr["measurement_ecology_mutation_profile_none_valid"] is True
    sg14=pr["historical_sg14_selection"]
    assert sg14["qualified_sources"]==sg14["source_count"]==8
    assert 0.416 < sg14["learning_specific_enrichment_gap_min"] < sg14["learning_specific_enrichment_gap_median"] < sg14["learning_specific_enrichment_gap_max"] < 0.623
    assert pr["historical_sg46_heritable_learning_capacity_variation_without_selection"] is True
    assert pr["historical_f1_selection_direction"]=={"v15":"MEDIATION_REPLICATED_SELECTION_DIRECTION_NOT_QUALIFIED","v16":"SHARED_WORLD_SELECTION_DIRECTION_NOT_QUALIFIED"}
    ad=pr["admitted_discriminator"]
    assert ad["standing_variation_source"]=="OUTCOME_FREE_PERIOD_BIAS_ONLY_BIRTH_MUTATION"
    assert ad["paired_arms"]==["intrinsic-intact","intrinsic-write-cut","template-intact","template-write-cut"]
    assert ad["same_variants_copied_across_learning_pair"] is True and ad["ecological_structure_mutation_enabled"] is False and ad["ordinary_f1_world_lifecycle_reused"] is True
    assert ad["outcome_derived_structure_selection"] is False and ad["good_period_or_bias_direction_predeclared"] is False
    assert ad["claim_boundary"]=="INTRINSIC_STRUCTURE_X_LIFETIME_LEARNING_ECOLOGICAL_ALIGNMENT_ONLY_NOT_SELECTION_QUALIFICATION"
    assert next_id in experiments
    ev=evidence[evid]
    assert ev["status"]=="ZERO_SIM_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT_DISCRIMINATOR_ADMITTED_NO_V7" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["existing_selection_auto_enables_intrinsic_mutation"] is False and ev["alignment_discriminator_admitted"] is True and ev["selection_qualification"] is False and ev["V7_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="INTRINSIC_STANDING_VARIATION_WRITE_CUT_ALIGNMENT_DISCRIMINATOR_NEXT_NO_V7" and de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"]
    assert (ROOT/source).is_file()

def test_v0405_intrinsic_plasticity_alignment_target_was_frozen_before_execution() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="PREREGISTER_GENERIC_NODE_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT_DISCRIMINATOR"
    execute="EXECUTE_GENERIC_NODE_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT_DISCRIMINATOR"
    source="docs/迭代/v0.405_generic_node_intrinsic_plasticity_selection_alignment资格预注册.md"
    evid="EVID-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PLASTICITY-SELECTION-ALIGNMENT-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PLASTICITY-SELECTION-ALIGNMENT-PREREGISTRATION"
    target_rel="studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/target.json"
    bank_rel="studies/d1z_subject_vm_node_intrinsic_plasticity_selection_alignment_v1/variant_bank.json"
    assert experiments_doc["active_experiment_id"] != rid and manifest["active_experiment_id"] != rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and x["source_doc"]==source
    assert x["next_experiment_ids"]==[execute]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["target_identity"]=="c8b7e8f2868ce2f72456bcdb2729393a6008c2a9b9dac6b287c55a5aef0ea249"
    assert pr["target_file_sha256"]=="e2dd17bc8c8cf5e6f539a52f747be030a89a156dab5ae4914b81bfff534403df"
    assert pr["source_identity_count"]==22
    assert pr["variant_bank_identity"]=="03ce7d42862d22a52935eae897f336c6d9f456ba6b97eedbbfdacff16896536f"
    assert pr["variant_bank_file_sha256"]=="c02b5c6c0de00b33a87309b925f4147caaef3afb7d75185e67167bbfb659d03f"
    assert pr["standing_seeds"]==[1933233881,1479905375]
    assert pr["ecology_seeds"]==[590518939,2001654133,2139589432,848685031]
    assert pr["founders"]==64 and pr["pairs"]==32 and pr["cycles"]==64 and pr["experience_density_multiplier"]==2
    assert pr["formal_record_count"]==8 and pr["formal_record_execution_count"]==0 and pr["formal_assessment_execution_count"]==0
    assert pr["matched_precursor_design"] is True and pr["raw_f1_scaffold_learning_substrate_zero_source_audit"] is True
    assert pr["all_32_labels_retained_per_panel"] is True and pr["structure_selected_by_result"] is False
    assert pr["panel_learning_capable_precursor_count"]==[28,24]
    assert pr["panel_unique_intrinsic_delta_signature_count"]==[32,32]
    assert pr["panel_intrinsic_period_mutations"]==pr["panel_intrinsic_bias_mutations"]==[32,32]
    assert pr["intrinsic_stage_other_mutation_zero"] is True and pr["ecological_structure_mutation_enabled"] is False
    assert pr["minimum_nonzero_effect_labels_each_replicate"]==8 and pr["minimum_distinct_effect_values_each_replicate"]==4
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False and pr["integrated_B0_B4_qualification"] is False
    target=_json(target_rel)
    assert target["canonical_sha256"]==pr["target_identity"]
    assert hashlib.sha256((ROOT/target_rel).read_bytes()).hexdigest()==pr["target_file_sha256"]
    assert len(target["source_identity"])==22
    for item in target["source_identity"]:
        _assert_frozen_source_identity(item)
    bank=_json(bank_rel)
    assert bank["canonical_sha256"]==pr["variant_bank_identity"]
    assert hashlib.sha256((ROOT/bank_rel).read_bytes()).hexdigest()==pr["variant_bank_file_sha256"]
    ev=evidence[evid]
    assert ev["status"]=="TARGET_FROZEN_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT_EXECUTION_PENDING_NO_V7"
    assert ev["formal_record_count"]==8 and ev["formal_record_execution_count"]==ev["formal_assessment_execution_count"]==0
    assert ev["result_root_present_at_freeze"] is False and ev["selection_qualification"] is False and ev["V7_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="INTRINSIC_PLASTICITY_ALIGNMENT_TARGET_FROZEN_EXECUTION_SEPARATE_NO_V7" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"]
    assert execute in experiments and (ROOT/source).is_file()


def test_v0406_intrinsic_plasticity_alignment_is_valid_but_not_repeatable() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="EXECUTE_GENERIC_NODE_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT_DISCRIMINATOR"
    review="REVIEW_INTRINSIC_PLASTICITY_CONTEXT_STABILITY_AFTER_ALIGNMENT_PANEL"
    source="docs/迭代/v0.406_intrinsic_plasticity_selection_alignment_not_qualified与context_stability_source_review下一步.md"
    result="docs/results/SUBJECT_NN_GENERIC_NODE_INTRINSIC_PLASTICITY_SELECTION_ALIGNMENT.md"
    evid="EVID-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PLASTICITY-SELECTION-ALIGNMENT-PANEL"
    dec="DEC-SUBJECT-NN-GENERIC-NODE-INTRINSIC-PLASTICITY-SELECTION-ALIGNMENT-PANEL"
    root=Path("/home/unkloser/projects/SubjectEvolution-results/subject_vm_node_intrinsic_plasticity_selection_alignment_v1")
    assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_VALID_NOT_QUALIFIED_INTRINSIC_ALIGNMENT_NOT_REPEATABLE_CONTEXT_STABILITY_REVIEW_REQUIRED"
    assert x["source_doc"]==source and x["evidence_ids"]==[evid] and x["next_experiment_ids"]==[review]
    assert pr["simulation_runs"]==8 and pr["simulation_step_calls"]==1536
    assert pr["source_commit"]=="c33c1ce8f1c69e9e94554b1c5e714fc89a7ef83d"
    assert pr["runner_rc"]==pr["runner_stderr_bytes"]==0
    assert pr["formal_record_execution_count"]==pr["mechanically_valid_record_count"]==8
    assert pr["assessment_execution_count"]==1 and pr["assessor_rc"]==pr["assessor_stderr_bytes"]==0
    assert pr["assessment_status"]=="NOT_QUALIFIED_OR_INCONCLUSIVE" and pr["hard_valid"] is True and pr["qualified"] is False
    panels=pr["panel_results"]
    assert [p["panel_pass"] for p in panels]==[False,False]
    assert panels[0]["nonzero_E_labels"]==[11,7] and panels[1]["nonzero_E_labels"]==[13,6]
    assert panels[0]["support_gate"]==panels[1]["support_gate"]==[True,False]
    assert panels[0]["spearman_rho"]==pytest.approx(0.027572006553070214)
    assert panels[1]["spearman_rho"]==pytest.approx(0.0714175124675149)
    assert panels[0]["permutation_p"]==pytest.approx(0.39492311447400535)
    assert panels[1]["permutation_p"]==pytest.approx(0.37100317305345376)
    exposure=pr["descriptive_exposure"]
    assert exposure["plasticity_updated_targets_per_cohort_range"]==[1324,2863] and exposure["plasticity_updated_targets_total"]==31689
    assert exposure["sampled_policy_causal_edge_marks_per_cohort_range"]==[1593,5011] and exposure["sampled_policy_causal_edge_marks_total"]==50760
    assert exposure["nonzero_ordinary_intact_cut_birth_pair_labels_per_record_range"]==[14,21]
    assert exposure["low_primary_support_explained_by_global_learning_absence"] is False
    assert pr["selection_qualification"] is False and pr["integrated_B0_B4_qualification"] is False and pr["V7_authorized"] is False
    assert pr["rerun_or_reassessment_authorized"] is False and pr["new_world_target_authorized_before_review"] is False and pr["next_p0"]==review
    assert hashlib.sha256((root/"assessment.json").read_bytes()).hexdigest()==pr["assessment_file_sha256"]
    assert hashlib.sha256((root/"execution_summary.json").read_bytes()).hexdigest()==pr["execution_summary_file_sha256"]
    assert hashlib.sha256((root/"artifact_manifest.json").read_bytes()).hexdigest()==pr["artifact_manifest_file_sha256"]
    ev=evidence[evid]
    assert ev["status"]=="VALID_NOT_QUALIFIED_INTRINSIC_PLASTICITY_ALIGNMENT_NOT_REPEATABLE_CONTEXT_STABILITY_REVIEW_REQUIRED"
    assert ev["record_count"]==ev["mechanically_valid_record_count"]==8 and ev["assessment_runs"]==1
    de=decisions[dec]
    assert de["status"]=="VALID_INTRINSIC_ALIGNMENT_NONQUALIFICATION_CONTEXT_STABILITY_SOURCE_REVIEW_NEXT_NO_V7" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and review in experiments
    assert (ROOT/source).is_file() and (ROOT/result).is_file()


def test_v0407_current_head_deep_cognition_reaudit_supersedes_broad_v0258_persistence_inference() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_INTRINSIC_PLASTICITY_CONTEXT_STABILITY_AFTER_ALIGNMENT_PANEL"
    next_id="REVIEW_EXISTING_OWNER_NATURAL_TASK_RELEVANCE_AFTER_DEEP_COGNITION_REAUDIT"
    source="docs/迭代/v0.407_intrinsic_plasticity_context_stability_source-first审查.md"
    evid="EVID-SUBJECT-NN-INTRINSIC-PLASTICITY-CONTEXT-STABILITY-DEEP-COGNITION-REAUDIT"
    dec="DEC-SUBJECT-NN-INTRINSIC-PLASTICITY-CONTEXT-STABILITY-DEEP-COGNITION-REAUDIT"
    assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid

    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_CURRENT_HEAD_DEEP_COGNITION_REAUDIT_V0258_GLOBAL_INFERENCE_SUPERSEDED_NO_NEW_MECHANISM" and x["source_doc"]==source
    assert x["next_experiment_ids"]==[next_id]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False
    assert pr["current_head_mechanism_tests_passed"]==41
    assert pr["v0258_local_semantic_boundary_still_valid"] is True
    assert pr["v0258_global_persistence_inference_superseded"] is True

    internal=pr["same_world_internal_cognition"]
    assert internal=={
        "ordered_candidate_residual_re_evaluation_each_activation":True,
        "candidate_residual_consumed_one_shot_per_activation":True,
        "node_state_persists_across_internal_activations":True,
        "node_retention_reuses_previous_state":True,
        "world_tick_advances_during_internal_microstep":False,
        "physical_world_mutation_during_internal_microstep":False,
    }
    cross=pr["cross_world_state"]
    assert all(cross.values())
    assert "prediction commitment" in pr["external_prediction_learning_chain"]
    assert "learned node/edge delta" in pr["external_prediction_learning_chain"]

    hist=pr["existing_evidence"]
    assert hist["pred_p1_repeated_error_start"]==1.0
    assert hist["pred_p1_repeated_error_final_lt"]==0.05
    assert hist["pred_p1_write_cut_error_constant"]==1.0
    assert hist["pred_goal_pc1_fresh_sources_supported"]==8
    assert hist["pred_goal_pc1_goal_cut_deferred_mae"]==1.0
    assert hist["pred_goal_pc1_forced_reentry_gain_range"]==pytest.approx([0.999784,0.999806])
    assert hist["pred_oa0_fresh_sources_supported"]==8
    assert hist["general_lifetime_learning_pairs_total"]==16
    assert hist["general_lifetime_learning_evaluable"]==14
    assert hist["general_lifetime_learning_identified"]==5
    assert hist["general_lifetime_learning_cohort_recurrence"]==["3/7","2/7"]
    assert hist["canonical_decision_ancestry_component_supported"] is True
    assert hist["new_delayed_evidence_consumer_rejected_by_v0301"] is True
    assert all(value is False for value in pr["architecture_admission"].values())
    assert pr["next_p0"]==next_id

    # Keep the old v0.258 local semantic audit as history, but forbid promoting
    # it back into a current missing-persistence authority.
    old=experiments["SUBJECT-NN-GOAL-RESIDUAL-COEXISTENCE-AUDIT"]
    assert old["status"]=="COMPLETE_SOURCE_AUDIT_NO_GOAL_OWNER"
    assert old["source_doc"]=="docs/迭代/v0.258_实体Goal-residual-evidence语义并存source-first审查.md"
    assert experiments["PRED-GOAL-PC1"]["status"]=="COMPLETE_DEVELOPMENT_SUPPORTED"
    assert experiments["SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION"]["status"]=="COMPLETE_GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS"
    assert experiments["SUBJECT-NN-DELAYED-EVIDENCE-CONSUMER-NECESSITY-REVIEW"]["status"]=="COMPLETE_SOURCE_REVIEW_NO_NEW_CONSUMER_ADMISSION_CURRENT_MECHANISMS_ADEQUATE"

    ev=evidence[evid]
    assert ev["status"]=="CURRENT_HEAD_DEEP_COGNITION_CONFIRMED_V0258_GLOBAL_PERSISTENCE_INFERENCE_SUPERSEDED_NO_NEW_MECHANISM"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["current_head_mechanism_tests_passed"]==41
    findings=ev["findings"]
    for key in (
        "staged_candidate_residual_one_shot_local",
        "ordered_internal_residual_re_evaluation",
        "candidate_result_cross_tick_retention",
        "objective_item_multi_item_residual_parent_feedback_retention",
        "node_state_recurrent_persistence",
        "thought_event_historical_reentry",
        "prediction_error_historical_reentry",
        "prediction_settlement_persistent_learned_delta_write",
        "general_lifetime_learning_qualified",
        "bounded_goal_like_reentry_supported",
        "canonical_final_action_ancestry_supported",
    ):
        assert findings[key] is True
    assert findings["new_delayed_evidence_consumer_needed"] is False
    assert findings["semantic_goal_owner_present"] is False
    assert findings["semantic_goal_owner_required_by_current_evidence"] is False
    assert ev["general_lifetime_learning_identified_evaluable"]=="5/14"
    assert ev["general_lifetime_learning_cohorts"]==["3/7","2/7"]
    assert ev["new_mechanism_admitted"] is False and ev["selection_qualification"] is False and ev["V7_authorized"] is False

    de=decisions[dec]
    assert de["status"]=="CURRENT_HEAD_DEEP_COGNITION_PERSISTENCE_ADEQUATE_V0258_GLOBAL_INFERENCE_OUTDATED_NATURAL_TASK_RELEVANCE_REVIEW_NEXT_NO_V7"
    assert de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    progressed=experiments[next_id]
    assert progressed["status"]=="COMPLETE_ZERO_SIM_TWO_STRUCTURAL_EXPOSURE_SEAMS_CONTEXT_FEEDBACK_COMPOSITION_ENGINEERING_NEXT"
    assert progressed["protocol"]["simulation_runs"]==progressed["protocol"]["simulation_step_calls"]==0
    assert progressed["protocol"]["fresh_target_created"] is False and progressed["protocol"]["shared_runtime_change"] is False
    assert progressed["protocol"]["selection_qualification"] is False and progressed["protocol"]["V7_authorized"] is False

    issues={item["issue_id"]:item for item in hypotheses["issues"]}
    sel=issues["ISSUE-SUBJECT-NN-SELECTION-QUALIFICATION"]
    assert sel["status"]=="ACTIVE_SELECTION_HOLD_CONTEXT_DEPENDENT_ALIGNMENT_DEEP_COGNITION_PERSISTENCE_NOT_GAP_NO_V7"
    assert sel["next_experiment_ids"]==[]
    sel_by={item["id"]:item for item in sel["competing_explanations"]}
    assert sel_by["HYP-SUBNNSELECT-D-SELECTION"]["status"]=="V7_BLOCKED_CONTEXT_DEPENDENT_ALIGNMENT_NO_DEEP_PERSISTENCE_GAP"
    assert sel_by["HYP-SUBNNSELECT-E-IDENTIFIABILITY"]["status"]=="ALIGNMENT_IDENTIFIABLE_CONTEXT_DEPENDENT_CURRENT_HEAD_DEEP_STATE_ADEQUATE"

    cog=issues["ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION"]
    cog_by={item["id"]:item for item in cog["competing_explanations"]}
    # Later reviews may advance the live competing-explanation status, but the
    # v0.407 re-audit evidence must remain part of every current explanation.
    assert all(evid in cog_by[key]["evidence_ids"] for key in (
        "HYP-SUBNNR0-A-EXPOSURE","HYP-SUBNNR0-B-OWNER","HYP-SUBNNR0-C-VALUE","HYP-SUBNNR0-D-SELECTION","HYP-SUBNNR0-E-IDENTIFIABILITY"
    ))

    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines()) < 160


def test_v0408_current_head_task_relevance_review_identifies_two_structural_exposure_seams() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    capabilities={item["id"]:item for item in _json("state/capability_registry.json")["capabilities"]}
    hypotheses=_json("state/hypothesis_ledger.json")

    rid="REVIEW_EXISTING_OWNER_NATURAL_TASK_RELEVANCE_AFTER_DEEP_COGNITION_REAUDIT"
    next_id="IMPLEMENT_OBJECTIVE_ITEM_FULL_CONTEXT_FEEDBACK_COMPOSITE_INPUT"
    source="docs/迭代/v0.408_existing_owner_natural_task_relevance_context_feedback_source-first审查.md"
    evid="EVID-SUBJECT-NN-NATURAL-TASK-RELEVANCE-CONTEXT-FEEDBACK-SOURCE-REVIEW"
    dec="DEC-SUBJECT-NN-NATURAL-TASK-RELEVANCE-CONTEXT-FEEDBACK-SOURCE-REVIEW"

    assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid

    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_TWO_STRUCTURAL_EXPOSURE_SEAMS_CONTEXT_FEEDBACK_COMPOSITION_ENGINEERING_NEXT" and x["source_doc"]==source
    assert x["new_mechanism"] is False and x["next_experiment_ids"]==[next_id]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False
    assert all(pr["production_exact_joins"].values())

    cf=pr["context_feedback_counterfactual"]
    assert cf["only_changed_field"]=="objective_item_feedback_success"
    assert cf["rich_relation_context_schema_width"]==140
    assert cf["rich_relation_context_exact_equal"] is True and cf["rich_relation_context_diff_count"]==0
    assert cf["feedback_schema_width"]==57
    assert cf["feedback_schema_exact_equal"] is False and cf["feedback_schema_diff_count"]==1
    assert cf["all_existing_flags_objective_item_width"]==93
    assert cf["all_existing_flags_exact_equal"] is False and cf["all_existing_flags_diff_count"]==1

    sf=pr["source_mapping_counterfactual"]
    assert sf["left_source_event_ids"]==[7001,7002] and sf["right_source_event_ids"]==[7002,7001]
    assert sf["exact_bind_succeeded_both"] is True and sf["source_mapping_differs"] is True
    for key in ("base_exact_equal","feedback_exact_equal","target_exact_equal","parent_exact_equal","candidate_exact_equal","relation_exact_equal","all_existing_flags_exact_equal","complete_working_set_neural_input_exact_equal"):
        assert sf[key] is True

    gaps=pr["identified_gaps"]
    assert gaps["full_context_plus_world_feedback_schema_missing"] is True
    assert gaps["objective_item_source_event_graph_visible_relation_missing"] is True
    assert gaps["persistent_goal_owner_missing_as_current_explanation"] is False
    assert gaps["cross_tick_learning_missing_as_current_explanation"] is False
    disp=pr["candidate_disposition"]
    assert disp["C1_OBJECTIVE_ITEM_FULL_CONTEXT_FEEDBACK_COMPOSITE_INPUT"]=="ADMITTED_SEPARATE_ENGINEERING_UNIT"
    assert disp["C2_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_STRUCTURAL_INPUT"]=="PRESERVE_FOR_LATER_SEPARATE_SOURCE_ADMISSION_REVIEW"
    assert disp["C3_RAW_SOURCE_EVENT_ID_FLOAT"]==disp["C4_ORDINAL_LATEST_SLOT_RESIDUAL_PROXY"]==disp["C5_GOAL_VALUE_WINNER_PRIORITY_BIT"]=="REJECTED"
    assert pr["new_state_owner_admitted"] is False and pr["semantic_goal_owner_admitted"] is False and pr["critic_q_planner_admitted"] is False
    assert pr["source_recall_match_implementation_authorized"] is False
    assert pr["next_p0"]==next_id

    # v0.256 remains exact provenance-only: it never claimed that the graph can
    # consume source identity. v0.408 therefore narrows rather than rewrites it.
    source_cap=capabilities["CAP-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-CARRIER"]
    assert "does not make the Subject Graph consume source identity" in source_cap["does_not_support"]

    engineering=experiments[next_id]
    assert engineering["status"] in {"IMPLEMENTED_FOCUSED_GREEN_BOUNDED_FULL_PENDING","COMPLETE_SHARED_RUNTIME_FULL_CONTEXT_FEEDBACK_COMPOSITE_FULL_VALIDATED"}
    assert engineering["new_mechanism"] is True
    ep=engineering["protocol"]
    assert ep["runtime_baseline_version"]=="0.266.0"
    assert ep["simulation_runs_authorized"]==ep["scientific_panel_runs"]==0
    assert ep["shared_runtime_change"] is True and ep["input_abi_extension"] is True
    assert ep["new_state_arrays"] is False and ep["default_off"] is True
    assert all(ep[k] is True for k in ("reuse_existing_objective_item_owner","reuse_existing_feature_encoders","include_world_feedback","include_target_addresses","include_parent_addresses","include_candidate_context","include_relation_context","full_validation_required"))
    assert ep["source_recall_match_in_scope"] is False and ep["semantic_goal_or_value_in_scope"] is False
    ma=engineering["mechanism_admission"]
    assert ma["mechanism_kind"]=="input-schema-composition"
    assert ma["unexplained_observation_evidence_ids"]==[evid]
    assert "byte-identical" in ma["existing_mechanisms_inadequate_reason"]

    ev=evidence[evid]
    assert ev["status"]=="CURRENT_HEAD_TWO_STRUCTURAL_INPUT_EXPOSURE_SEAMS_CONFIRMED_CONTEXT_FEEDBACK_COMPOSITE_FIRST"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["new_mechanism_admitted"] is False and ev["selection_qualification"] is False and ev["V7_authorized"] is False
    de=decisions[dec]
    assert de["status"]=="CURRENT_HEAD_STRUCTURAL_EXPOSURE_GAPS_CONFIRMED_FULL_CONTEXT_FEEDBACK_ENGINEERING_NEXT_SOURCE_RECALL_MATCH_HELD"
    assert de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert all(evid in by[key]["evidence_ids"] for key in (
        "HYP-SUBNNR0-A-EXPOSURE","HYP-SUBNNR0-B-OWNER","HYP-SUBNNR0-C-VALUE","HYP-SUBNNR0-D-SELECTION","HYP-SUBNNR0-E-IDENTIFIABILITY"
    ))

    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines()) < 160


def test_v0409_objective_item_context_feedback_composite_engineering_is_versioned_and_full_gated() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    capabilities={item["id"]:item for item in _json("state/capability_registry.json")["capabilities"]}

    rid="IMPLEMENT_OBJECTIVE_ITEM_FULL_CONTEXT_FEEDBACK_COMPOSITE_INPUT"
    source="docs/迭代/v0.409_ObjectiveItem_full_context_feedback_composite_input实现.md"
    evid="EVID-SUBJECT-NN-OBJECTIVE-ITEM-FULL-CONTEXT-FEEDBACK-COMPOSITE-IMPLEMENTATION"
    dec="DEC-SUBJECT-NN-OBJECTIVE-ITEM-FULL-CONTEXT-FEEDBACK-COMPOSITE-IMPLEMENTATION"
    next_id="REVIEW_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_AFTER_CONTEXT_FEEDBACK_COMPOSITION"

    assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["source_doc"]==source and x["new_mechanism"] is True
    assert pr["runtime_baseline_version"]=="0.266.0" and pr["engineering_version"]=="0.267.0"
    assert pr["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["implemented_schema"]=="objective-entity-relation-objective-item-context-feedback-input-ports-v1"
    assert pr["red_regression"]=={"passed":0,"failed":2}
    assert pr["green_regression"]=={"passed":2,"failed":0}
    assert pr["focused_related_passed"]==52 and pr["focused_related_failed"]==0
    assert pr["new_state_arrays"] is False and pr["checkpoint_schema_changed"] is False
    assert pr["source_recall_match_in_scope"] is False and pr["full_validation_required"] is True
    assert all(pr[k] is True for k in ("reuse_existing_objective_item_owner","reuse_existing_feature_encoders","include_world_feedback","include_target_addresses","include_parent_addresses","include_candidate_context","include_relation_context"))
    assert x["mechanism_admission"]["mechanism_kind"]=="input-schema-composition"

    # Source/test fingerprint must remain identical across all bounded FULL
    # slices, so this regression accepts the pre-FULL and post-FULL machine-state
    # phases without changing core test code between them.
    full=pr["full_validation_status"]
    assert full in {"PENDING","COMPLETE_PASSED"}
    ev=evidence[evid]; de=decisions[dec]
    assert ev["engineering_version"]=="0.267.0" and ev["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert ev["red_failed"]==2 and ev["green_passed"]==2 and ev["focused_related_passed"]==52
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    assert full == "COMPLETE_PASSED"
    assert x["status"]=="COMPLETE_SHARED_RUNTIME_FULL_CONTEXT_FEEDBACK_COMPOSITE_FULL_VALIDATED"
    assert x["next_experiment_ids"]==[next_id]
    assert pr["full_validation_core_test_file_count"]>0
    assert pr["full_validation_completed_batch_count"]==pr["full_validation_planned_batch_count"]>0
    assert pr["full_validation_nonzero_batch_count"]==pr["full_validation_timeout_count"]==0
    assert len(pr["full_validation_source_tree_sha256"])==64
    assert ev["status"]=="SUPPORTED_FULL_CONTEXT_FEEDBACK_COMPOSITE_INPUT_FULL_VALIDATED"
    assert ev["full_validation_status"]=="COMPLETE_PASSED"
    assert de["status"]=="ENGINEERING_COMPLETE_FULL_CONTEXT_FEEDBACK_COMPOSITE_FULL_VALIDATED_SOURCE_RECALL_REVIEW_NEXT"
    assert de["next_p0"]==next_id
    cap=capabilities["CAP-SUBJECT-NN-OBJECTIVE-ITEM-FULL-CONTEXT-FEEDBACK-INPUT"]
    assert cap["status"]=="COMPONENT_SUPPORTED_DEFAULT_OFF_SHARED_RUNTIME"
    assert "source ThoughtEvent" in cap["does_not_support"]

    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines()) < 160



def test_v0410_source_recall_match_review_admits_only_activation_local_structural_equality() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")

    rid="REVIEW_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_AFTER_CONTEXT_FEEDBACK_COMPOSITION"
    next_id="IMPLEMENT_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_INPUT"
    source="docs/迭代/v0.410_ObjectiveItem_source_recall_match_structural_input_source-first审查.md"
    evid="EVID-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-REVIEW"
    dec="DEC-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-REVIEW"

    assert experiments_doc["active_experiment_id"]!=rid and manifest["active_experiment_id"]!=rid

    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_SOURCE_RECALL_STRUCTURAL_MATCH_ADMITTED_ENGINEERING_NEXT"
    assert x["new_mechanism"] is False and x["source_doc"]==source and x["next_experiment_ids"]==[next_id]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False
    assert pr["current_head_lifecycle_tests_passed"]==25 and pr["current_head_lifecycle_tests_failed"]==0
    assert pr["max_recall_positions"]==4 and pr["source_mapping_current_input_exact_equal"] is True
    mr=pr["minimal_match_relation"]
    assert mr["shape"]=="objective_item_capacity x 4" and mr["value_domain"]==[0,1]
    assert all(mr[k] is True for k in ("source_cut_exact_zero","one_sided_shuffle_exact_zero","two_sided_identity_recoding_exact","recall_position_preserved","unused_positions_exact_zero"))
    disp=pr["candidate_disposition"]
    assert disp["FIXED_ITEM_X4_SOURCE_RECALL_MATCH"]=="ADMITTED_SEPARATE_ENGINEERING_UNIT"
    assert disp["NO_NEW_INPUT"].startswith("REJECTED") and disp["ONE_BIT_ANY_RECALL_PER_ITEM"].startswith("REJECTED")
    assert disp["APPEND_TO_RECALL_INGRESS"].startswith("REJECTED") and disp["PERSIST_SELECTED_EVENT_IN_WORKING_SET"].startswith("REJECTED")
    assert disp["RAW_EVENT_OR_ITEM_ID_FLOAT"]==disp["ORDINAL_LATEST_SLOT_RESIDUAL_PROXY"]=="REJECTED"
    assert pr["new_state_owner_admitted"] is False and pr["persistent_selected_event_state_admitted"] is False
    assert pr["recall_input_width_change_admitted"] is False and pr["recall_cost_change_admitted"] is False
    assert pr["raw_stable_identity_float_allowed"] is False and pr["semantic_goal_or_value_allowed"] is False
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False

    ev=evidence[evid]
    assert ev["status"]=="CURRENT_HEAD_SOURCE_RECALL_NONIDENTIFIABILITY_CONFIRMED_STRUCTURAL_MATCH_ADMITTED"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["current_head_lifecycle_tests_passed"]==25 and ev["current_head_lifecycle_tests_failed"]==0
    f=ev["findings"]
    assert f["existing_objective_item_source_owner_exact"] is True and f["existing_shared_recall_owner_exact"] is True
    assert f["source_mapping_swap_current_neural_input_exact_equal"] is True
    assert f["item_x_recall_binary_match_distinguishes_swap"] is True
    assert f["source_cut_exact_zero"] is True and f["one_sided_shuffle_exact_zero"] is True and f["two_sided_identity_recoding_exact"] is True
    assert f["new_state_needed"] is False and f["raw_id_float_needed"] is False and f["recall_width_or_cost_change_needed"] is False

    de=decisions[dec]
    assert de["status"]=="SOURCE_RECALL_STRUCTURAL_MATCH_ADMITTED_ENGINEERING_NEXT_NO_RAW_ID_NO_NEW_STATE"
    assert de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    eng=experiments[next_id]; ep=eng["protocol"]
    assert eng["status"] in {"PENDING_DEFAULT_OFF_SOURCE_RECALL_MATCH_INPUT_ENGINEERING_FULL_REQUIRED","IMPLEMENTED_FOCUSED_GREEN_BOUNDED_FULL_PENDING","COMPLETE_SHARED_RUNTIME_SOURCE_RECALL_MATCH_INPUT_FULL_VALIDATED"} and eng["new_mechanism"] is True
    assert eng["parent_experiment_id"]==rid
    assert ep["runtime_baseline_version"]=="0.267.0" and ep["engineering_version"]=="0.268.0"
    assert ep["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert ep["simulation_runs_authorized"]==ep["scientific_panel_runs"]==0
    assert ep["shared_runtime_change"] is True and ep["input_abi_extension"] is True and ep["full_validation_required"] is True
    assert ep["new_state_arrays"] is False and ep["checkpoint_schema_changed"] is False and ep["default_off"] is True
    assert ep["fixed_recall_match_positions"]==4 and ep["activation_local_only"] is True
    assert ep["reuse_existing_objective_item_source_owner"] is True and ep["reuse_existing_recall_selection_owner"] is True
    assert ep["raw_stable_identity_float_allowed"] is False and ep["persistent_selected_event_state_allowed"] is False
    assert ep["recall_input_width_unchanged"] is True and ep["recall_cost_unchanged"] is True and ep["recall_structure_evolution_unchanged"] is True
    assert ep["semantic_goal_or_value_in_scope"] is False and ep["selection_qualification"] is False and ep["V7_authorized"] is False
    assert eng["mechanism_admission"]["mechanism_kind"]=="activation-local-structural-equality-input"

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert all(evid in by[key]["evidence_ids"] for key in ("HYP-SUBNNR0-A-EXPOSURE","HYP-SUBNNR0-B-OWNER","HYP-SUBNNR0-C-VALUE","HYP-SUBNNR0-D-SELECTION","HYP-SUBNNR0-E-IDENTIFIABILITY"))

    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines()) < 160



def test_v0411_source_recall_match_input_engineering_is_versioned_full_gated_and_default_off() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    capabilities={item["id"]:item for item in _json("state/capability_registry.json")["capabilities"]}

    rid="IMPLEMENT_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_INPUT"
    source="docs/迭代/v0.411_ObjectiveItem_source_recall_match_input实现.md"
    evid="EVID-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-INPUT-IMPLEMENTATION"
    dec="DEC-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-INPUT-IMPLEMENTATION"
    cap_id="CAP-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-INPUT"
    next_id="REVIEW_EXISTING_GRAPH_USE_OF_SOURCE_RECALL_MATCH_AFTER_FULL"

    x=experiments[rid]; pr=x["protocol"]
    assert x["source_doc"]==source and x["new_mechanism"] is True
    assert pr["runtime_baseline_version"]=="0.267.0" and pr["engineering_version"]=="0.268.0"
    assert pr["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["implemented_schema"]=="objective-entity-relation-objective-item-context-feedback-source-recall-match-input-ports-v1"
    assert pr["red_regression"]=={"passed":0,"failed":4}
    assert pr["green_regression"]=={"passed":5,"failed":0}
    assert pr["focused_related_passed"]==37 and pr["focused_related_failed"]==0
    assert pr["new_state_arrays"] is False and pr["checkpoint_schema_changed"] is False and pr["default_off"] is True
    assert pr["fixed_recall_match_positions"]==4 and pr["activation_local_only"] is True
    assert pr["runtime_overlay_after_recall_selection"] is True and pr["caller_input_copy_on_write"] is True
    assert pr["legacy_v0409_schema_exact"] is True
    assert pr["raw_stable_identity_float_allowed"] is False and pr["persistent_selected_event_state_allowed"] is False
    assert pr["recall_input_width_unchanged"] is True and pr["recall_cost_unchanged"] is True and pr["recall_structure_evolution_unchanged"] is True
    assert pr["semantic_goal_or_value_in_scope"] is False and pr["selection_qualification"] is False and pr["V7_authorized"] is False
    assert x["mechanism_admission"]["mechanism_kind"]=="activation-local-structural-equality-input"

    ev=evidence[evid]; de=decisions[dec]
    assert ev["engineering_version"]=="0.268.0" and ev["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert ev["red_failed"]==4 and ev["green_passed"]==5 and ev["focused_related_passed"]==37
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    full=pr["full_validation_status"]
    assert full in {"PENDING","COMPLETE_PASSED"}
    if full=="PENDING":
        assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]==rid
        assert manifest["active_iteration_source"]==source
        assert x["status"]==manifest["active_task"]["status"]=="IMPLEMENTED_FOCUSED_GREEN_BOUNDED_FULL_PENDING"
        assert experiments_doc["next_experiment_ids"]==manifest["next_experiment_ids"]==[]
        assert ev["status"]=="IMPLEMENTED_FOCUSED_GREEN_FULL_PENDING" and ev["full_validation_status"]=="PENDING"
        assert de["status"]=="ENGINEERING_IMPLEMENTED_FOCUSED_GREEN_FULL_PENDING"
        assert manifest["active_task"]["next_p0"]=="COMPLETE_BOUNDED_FULL_FOR_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH"
        assert cap_id not in capabilities
    else:
        assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
        assert x["status"]=="COMPLETE_SHARED_RUNTIME_SOURCE_RECALL_MATCH_INPUT_FULL_VALIDATED"
        assert next_id in experiments
        assert pr["full_validation_core_test_file_count"]>0
        assert pr["full_validation_completed_batch_count"]==pr["full_validation_planned_batch_count"]>0
        assert pr["full_validation_nonzero_batch_count"]==pr["full_validation_timeout_count"]==0
        assert len(pr["full_validation_source_tree_sha256"])==64
        assert ev["status"]=="SUPPORTED_SOURCE_RECALL_MATCH_INPUT_FULL_VALIDATED" and ev["full_validation_status"]=="COMPLETE_PASSED"
        assert de["status"]=="ENGINEERING_COMPLETE_SOURCE_RECALL_MATCH_INPUT_FULL_VALIDATED_REVIEW_NEXT" and de["next_p0"]==next_id
        cap=capabilities[cap_id]
        assert cap["status"]=="COMPONENT_SUPPORTED_DEFAULT_OFF_SHARED_RUNTIME"
        assert "Goal" in cap["does_not_support"] and "Selection" in cap["does_not_support"]

    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines()) < 160
    assert "0.270.0" in status


def test_v0412_source_recall_graph_learning_review_reuses_generic_consumers_and_separates_natural_incidence() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}

    rid="REVIEW_EXISTING_GRAPH_USE_OF_SOURCE_RECALL_MATCH_AFTER_FULL"
    next_id="PREREGISTER_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_NATURAL_USE_OBSERVATION"
    source="docs/迭代/v0.412_source_recall_match_existing_graph_learning_use_source-first审查.md"
    evid="EVID-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-GRAPH-LEARNING-USE-REVIEW"
    dec="DEC-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-GRAPH-LEARNING-USE-REVIEW"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_EXISTING_GRAPH_AND_LIFETIME_LEARNING_CONSUMER_ADEQUATE_NATURAL_USE_UNMEASURED"
    assert x["new_mechanism"] is False and x["source_doc"]==source and x["next_experiment_ids"]==[next_id]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False
    assert pr["shared_runtime_change"] is False and pr["new_mechanism_admitted"] is False
    assert pr["graph_visible_relation_supported"] is True and pr["runtime_overlay_before_execute_activation"] is True
    assert pr["normal_node_input_port_uses_dynamic_schema_width"] is True and pr["direct_same_activation_action_potential_effect_proven"] is True
    assert pr["generic_birth_topology_mutation_samples_dynamic_input_width"] is True and pr["neutral_founder_initializer_samples_dynamic_input_width"] is True
    assert pr["lifetime_learning_rewrites_input_routing"] is False
    assert pr["internal_microstep_eligibility_writes_enabled"] is True and pr["internal_microstep_feedback_plasticity_writes_enabled"] is False
    assert pr["feedback_plasticity_consumes_prior_eligibility"] is True and pr["learned_state_later_activation_readback"] is True
    assert pr["general_lifetime_learning_qualification"]["identified_count"]==5
    assert pr["general_lifetime_learning_qualification"]["fresh_cohort_identified_over_evaluable"]==["3/7","2/7"]
    assert pr["source_recall_specific_learner_needed"] is False and pr["new_owner_needed"] is False
    assert pr["natural_source_recall_use_prevalence_established"] is False and pr["natural_match_conditioned_learning_established"] is False
    assert pr["semantic_goal_or_value_allowed"] is False and pr["selection_qualification"] is False and pr["V7_authorized"] is False

    ev=evidence[evid]; de=decisions[dec]
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["findings"]["general_lifetime_learning_qualified"] is True
    assert ev["findings"]["source_recall_specific_learner_needed"] is False
    assert ev["findings"]["natural_source_recall_use_prevalence_established"] is False
    assert de["next_p0"]==next_id and dec in manifest["active_decision_ids"]
    assert experiments[next_id]["parent_experiment_id"]==rid
    assert (ROOT/source).is_file()


def test_v0413_source_recall_natural_use_preregistration_is_frozen_before_single_use_execution() -> None:
    import hashlib
    import json as json_module

    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")

    rid="PREREGISTER_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_NATURAL_USE_OBSERVATION"
    execute="EXECUTE_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_NATURAL_USE_OBSERVATION"
    source="docs/迭代/v0.413_source_recall_match自然消费观测预注册.md"
    target="studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/target.json"
    evid="EVID-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-NATURAL-USE-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-NATURAL-USE-PREREGISTRATION"
    canonical="4567c0148b4addbe565eba9d3d79c3ac02f4f8cebc1825ebf5a5b6f72a930965"
    file_sha="805e2346f3b40ace76ae6de23017165fded01e5c231d4e7b8c89a6783334f033"
    seeds=list(range(131501,131517))

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert execute in experiments

    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and x["new_mechanism"] is False
    assert x["source_doc"]==source and x["parent_experiment_id"]=="REVIEW_EXISTING_GRAPH_USE_OF_SOURCE_RECALL_MATCH_AFTER_FULL"
    assert x["next_experiment_ids"]==[execute]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_arm_execution_count"]==0
    assert pr["runtime_baseline_version"]=="0.268.0" and pr["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["mechanism_commit"]=="7ddbc5b863c786d1beecaff21194beff5a8c6641"
    assert pr["prereg_audit_head"]=="ce37a01be86512593332ac60b406cdb4145f8bc7"
    assert pr["target_path"]==target and pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha
    assert pr["source_identity_count"]==15 and pr["fresh_seeds"]==seeds
    assert pr["conditions"]==["intact","source_recall_match_neural_cut"] and pr["ticks_per_arm"]==256
    assert pr["initial_entities"]==24 and pr["max_entities"]==64
    assert pr["input_port_width"]==462 and pr["objective_item_capacity"]==4
    assert pr["all_match_port_count"]==16 and pr["effective_match_port_count"]==8
    assert pr["multi_evidence_max_results"]==pr["thought_event_parent_capacity"]==2
    assert pr["configuration_inactive_match_positions"]==[2,3]
    assert pr["same_schema_width_owner_world_graph_both_arms"] is True
    assert pr["source_owner_cleared"] is False and pr["recall_selection_changed"] is False and pr["working_set_changed"] is False
    assert pr["reserved_match_nodes"] is False and pr["match_port_sampling_bias"] is False
    assert pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"target_rebuild_exact":True,"formal_arm_execution_count":0,"formal_result_root_absent":True}
    assert pr["result_root_present_at_freeze"] is False
    assert pr["new_shared_runtime_mechanism"] is False and pr["source_recall_specific_learner"] is False
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False

    assert experiments[execute]["parent_experiment_id"]==rid

    ev=evidence[evid]
    assert ev["status"]=="TARGET_FROZEN_ZERO_FORMAL_EXECUTION_NATURAL_USE_PANEL_PENDING"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==ev["formal_arm_execution_count"]==0
    assert ev["target_identity"]==canonical and ev["target_file_sha256"]==file_sha and ev["source_identity_count"]==15
    assert ev["formal_seeds"]==seeds and ev["planned_formal_arm_count"]==32
    assert ev["all_match_port_count"]==16 and ev["effective_match_port_count"]==8 and ev["multi_evidence_max_results"]==2
    assert ev["prefreeze_contract_tests"]=="5/5" and ev["result_root_present_at_freeze"] is False
    assert ev["source_recall_specific_learner"] is False and ev["selection_qualification"] is False and ev["V7_authorized"] is False

    de=decisions[dec]
    assert de["status"]=="NATURAL_USE_TARGET_FROZEN_EXECUTION_SEPARATE_NO_NEW_LEARNER_SELECTION_V7"
    assert de["next_p0"]==execute and dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]


    target_path=ROOT/target
    target_data=json_module.loads(target_path.read_text(encoding="utf-8"))
    assert target_data["canonical_sha256"]==canonical
    assert hashlib.sha256(target_path.read_bytes()).hexdigest()==file_sha
    assert target_data["panel"]["seeds"]==seeds and target_data["panel"]["ticks_per_arm"]==256
    assert target_data["configuration"]["multi_evidence_max_results"]==2
    assert target_data["configuration"]["effective_match_positions_in_this_panel"]==[0,1]
    assert target_data["configuration"]["inactive_match_positions_are_not_exposure_failures"]==[2,3]
    assert len(target_data["source_identity"])==15
    import subprocess
    for item in target_data["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"aebfad80:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]

    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines()) < 160
    assert "0.270.0" in status


def test_v0414_source_recall_natural_use_result_identifies_causal_use_and_writer_coexposure_boundary() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_NATURAL_USE_OBSERVATION"
    review="REVIEW_SOURCE_RECALL_MATCH_ACTIVE_USE_WRITER_COEXPOSURE_AFTER_NATURAL_PANEL"
    source="docs/迭代/v0.414_source_recall_match自然消费观测结果.md"
    evid="EVID-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-NATURAL-USE-PANEL"
    dec="DEC-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-NATURAL-USE-PANEL"
    panel="9d936459a01354acfa130022a4d7bf46dcd51c5b4ac189abcbdc383ce8ff7b38"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert review in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_NATURAL_SOURCE_RECALL_CAUSAL_USE_IDENTIFIED_LEARNING_MEDIATION_NOT_IDENTIFIED"
    assert x["source_doc"]==source and x["next_experiment_ids"]==[review] and x["new_mechanism"] is False
    assert pr["simulation_runs"]==32 and pr["simulation_step_calls"]==8192 and pr["formal_arm_execution_count"]==32
    assert pr["source_commit"]=="aebfad802b67202e09b430236f0c53e25d7176bb"
    assert pr["pair_count"]==16 and pr["arm_report_count"]==32 and pr["partial_pair_count"]==0 and pr["runner_exit_code"]==0
    assert pr["panel_canonical_sha256"]==panel
    assert pr["panel_report_file_sha256"]=="144ea3aa7ac2340a9f4888ea6ddf380eb7b5854a6d5a4643bbc965733a443e6f"
    assert pr["raw_report_manifest_set_sha256"]=="806e8aa35666a297572577eedc7e7cd83e4778048c6fb66385e4d56c8921b265"
    frozen=pr["frozen_assessment"]
    assert (frozen["structural_supply_source_count"],frozen["exact_match_exposure_source_count"])==(14,16)
    assert (frozen["direct_action_potential_manifestation_source_count"],frozen["eligibility_manifestation_source_count"],frozen["causal_manifestation_union_source_count"])==(2,2,3)
    assert frozen["learned_state_divergence_source_count"]==frozen["strict_later_readback_source_count"]==0
    assert frozen["status_counts"]=={"CENSOR_NO_EFFECTIVE_STRUCTURAL_SUPPLY":2,"CAUSAL_MANIFESTATION_NO_ELIGIBILITY_TO_WRITE_MEDIATION":3,"MATCH_EXPOSURE_NO_PREFIX_EXACT_CAUSAL_MANIFESTATION":11}
    assert frozen["historical_rate_threshold_applied"] is frozen["prevalence_threshold_applied"] is False
    post=pr["posthoc_owner_overlap_diagnostic"]
    assert (post["writer_source_count"],post["writer_owner_count"],post["updated_target_count"])==(14,100,73578)
    assert (post["wired_owner_count"],post["active_match_owner_count"],post["active_match_record_count"])==(28,3,85)
    assert (post["wired_writer_overlap_source_count"],post["wired_writer_overlap_owner_count"])==(1,2)
    assert post["active_match_writer_overlap_source_count"]==post["active_match_writer_overlap_owner_count"]==0
    assert post["active_match_owner_causal_manifestation_count"]==3
    assert post["causal_owner_later_activation_counts"]=={"131502":328,"131510":493,"131514":523}
    assert post["causal_owner_later_feedback_write_records"]=={"131502":0,"131510":0,"131514":0}
    assert pr["source_recall_specific_learner_needed"] is pr["new_owner_needed"] is pr["match_conditioned_lifetime_learning_identified"] is False
    assert pr["selection_qualification"] is False and pr["V7_authorized"] is False and pr["next_p0"]==review
    ev=evidence[evid]
    assert ev["status"]=="NATURAL_SOURCE_RECALL_CAUSAL_USE_IDENTIFIED_ACTIVE_MATCH_WRITER_COEXPOSURE_ABSENT_LEARNING_MEDIATION_NOT_IDENTIFIED"
    assert ev["simulation_runs"]==32 and ev["simulation_step_calls"]==8192 and ev["panel_canonical_sha256"]==panel
    assert ev["posthoc_diagnostic"]["active_match_owners"]==3 and ev["posthoc_diagnostic"]["active_match_writer_overlap_owners"]==0
    assert ev["posthoc_diagnostic"]["all_active_match_owners_have_action_or_eligibility_causal_manifestation"] is True
    assert ev["source_recall_specific_learner_needed"] is False and ev["match_conditioned_lifetime_learning_identified"] is False
    de=decisions[dec]
    assert de["status"]=="NATURAL_CAUSAL_USE_IDENTIFIED_ZERO_ACTIVE_MATCH_WRITER_OVERLAP_SOURCE_FIRST_COMPOSITION_REVIEW_NEXT_NO_NEW_LEARNER"
    assert de["next_p0"]==review and dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nxt=experiments[review]; np=nxt["protocol"]
    assert nxt["status"]=="COMPLETE_ZERO_SIM_EXISTING_STRUCTURE_COMPOSABLE_STATIC_COAFFORDANCE_EXISTS_EVENT_ADDRESS_ALIGNMENT_SPARSE" and nxt["new_mechanism"] is False
    assert np["simulation_runs"]==np["simulation_step_calls"]==0
    assert np["existing_structure_can_express_joint_reader_writer_affordance"] is True
    assert np["correlated_motif_mutation_admitted"] is np["latent_ownership_admitted"] is False
    assert np["source_recall_specific_wiring_forbidden"] is np["source_recall_specific_learner_forbidden"] is True
    summary=_json("studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/result_summary.json")
    assert summary["panel_canonical_sha256"]==panel and summary["summary_sha256"]=="b69c2a45c67a85ce1f6d7755ac7cbaafa3b30f826087c47c5afde8751894a407"
    assert summary["posthoc_owner_overlap_diagnostic"]["active_match_writer_overlap_owner_count"]==0
    assert hashlib.sha256((ROOT/"studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/result_summary.json").read_bytes()).hexdigest()=="e7d51e91a176fe6173abfc89eb22fbdcee78817284037e10b34bd6d3d5c5d318"
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0415_active_match_writer_coexposure_review_localizes_exact_address_timing_and_keeps_new_mechanisms_hold() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_SOURCE_RECALL_MATCH_ACTIVE_USE_WRITER_COEXPOSURE_AFTER_NATURAL_PANEL"
    next_id="PREREGISTER_SOURCE_RECALL_MATCH_STATIC_CAUSAL_WRITER_COAFFORDANCE_AUDIT"
    source="docs/迭代/v0.415_source_recall_match_active_use_writer_coexposure_source-first审查.md"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-ACTIVE-USE-WRITER-COEXPOSURE-REVIEW"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-ACTIVE-USE-WRITER-COEXPOSURE-REVIEW"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_EXISTING_STRUCTURE_COMPOSABLE_STATIC_COAFFORDANCE_EXISTS_EVENT_ADDRESS_ALIGNMENT_SPARSE"
    assert x["source_doc"]==source and x["next_experiment_ids"]==[next_id] and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["fresh_target_created"] is False and pr["shared_runtime_change"] is False
    assert all(v is False for v in pr["v0414_mutation_enabled"].values())
    assert pr["structural_inheritance_contains_joint_fields"] is True and pr["birth_mutation_owners_coexist_in_same_child_hook"] is True
    assert pr["birth_evolution_focused_tests"]=="27/27"
    assert pr["birth_mutation_random_stream_independence_established"] is False
    assert pr["overlapping_topology_feedback_plasticity_draw_streams"]==[100,101,102,103,106,107,108]
    static=pr["frozen_founder_static_replay"]
    assert (static["match_wired_source_count"],static["match_wired_owner_count"])==(14,28)
    assert (static["static_write_affordance_source_count"],static["static_write_affordance_owner_count"])==(15,47)
    assert (static["match_wired_static_write_coaffordance_source_count"],static["match_wired_static_write_coaffordance_owner_count"])==(2,3)
    assert (static["match_wired_static_policy_learning_coaffordance_source_count"],static["match_wired_static_policy_learning_coaffordance_owner_count"])==(1,2)
    assert static["coaffordance_sources"]==[131511,131515]
    near=pr["near_miss_131515"]
    assert (near["owner_entity_id"],near["owner_subject_id"],near["reader_node"],near["reader_port"])==(2,1000000002,12,357)
    assert near["owner_any_effective_match_activation_records"]==509 and near["owner_feedback_writer_records"]==255
    assert near["reader_exact_port_nonzero_records"]==1 and near["reader_exact_port_nonzero_tick"]==1
    assert near["reader_activation_period"]==2 and near["reader_due_on_exact_port_match"] is False
    assert pr["existing_structure_can_express_joint_reader_writer_affordance"] is True
    assert pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is False
    assert pr["selection_qualification"] is pr["V7_authorized"] is False

    ev=evidence[evid]; de=decisions[dec]
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["status"]=="EXISTING_STRUCTURE_COMPOSABLE_STATIC_READER_WRITER_COAFFORDANCE_EXISTS_EXACT_ADDRESS_TIMING_SPARSE"
    assert ev["findings"]["frozen_match_wired_static_write_coaffordance_owners"]==3
    assert ev["findings"]["near_miss_131515_exact_reader_match_due"] is False
    assert de["next_p0"]==next_id and dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-A-EXPOSURE"]["evidence_ids"]
    assert evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    assert evid in by["HYP-SUBNNR0-D-SELECTION"]["evidence_ids"]
    for proposal_id in ("MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION","MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"):
        proposal=next(item for item in hypotheses["mechanism_proposals"] if item["id"]==proposal_id)
        assert proposal["status"]=="HYPOTHESIS_ONLY" and proposal["next_experiment_id"] is None

    nxt=experiments[next_id]
    assert nxt["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT"
    assert nxt["protocol"]["simulation_runs"]==nxt["protocol"]["simulation_step_calls"]==0
    assert nxt["protocol"]["topology_evolution_enabled"] is False and nxt["protocol"]["positive_fitness_trait"] is False
    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0416_static_source_recall_writer_coaffordance_preregistration_is_frozen_before_supply_execution() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_SOURCE_RECALL_MATCH_STATIC_CAUSAL_WRITER_COAFFORDANCE_AUDIT"
    execute="EXECUTE_SOURCE_RECALL_MATCH_STATIC_CAUSAL_WRITER_COAFFORDANCE_AUDIT"
    source="docs/迭代/v0.416_source_recall_match_static_causal_writer_coaffordance资格预注册.md"
    target="studies/d1z_subject_vm_source_recall_match_static_causal_writer_coaffordance_v1/target.json"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-CAUSAL-WRITER-COAFFORDANCE-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-CAUSAL-WRITER-COAFFORDANCE-PREREGISTRATION"
    canonical="3d3ce4cf17d57f1ff6cce8cee42aeec9ec83bb9b6c5b37f005bf031d559c8332"
    file_sha="e2aba14b424b9b6ee28b1a3d87c95ea402b13cc87d6719a7d0eb9ccea281b02a"
    P1=list(range(138101,138133)); P2=list(range(138133,138165))

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert execute in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and x["new_mechanism"] is False
    assert x["source_doc"]==source and x["next_experiment_ids"]==[execute]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_static_execution_count"]==0
    assert pr["runtime_baseline_version"]=="0.268.0" and pr["target_path"]==target and pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha
    assert pr["source_identity_count"]==14 and pr["fresh_family"]=="138xxx" and pr["fresh_seeds"]=={"P1":P1,"P2":P2}
    assert pr["structures_per_panel"]==768 and pr["total_fixed_structures"]==1536
    assert pr["fresh_seed_git_exact_integer_token_hits"]==pr["fresh_seed_external_result_text_exact_integer_token_hits"]==0
    assert pr["classifier_schema"]=="static-source-recall-causal-writer-coaffordance-v1" and pr["structural_arrays_only"] is True
    assert pr["same_activation_relation_causal_path_only"] is pr["relation_conditionable_mutable_locus_required"] is pr["fact_causal_modulation_required"] is True
    assert pr["policy_output_reachability_sidecar_only"] is True and pr["activation_period_or_world_timing_conditioning"] is False
    assert pr["topology_evolution_enabled"] is pr["feedback_ingress_evolution_enabled"] is pr["feedback_plasticity_evolution_enabled"] is pr["recall_structure_evolution_enabled"] is False
    assert pr["combined_mutation_supply_tested"] is False and pr["random_stream_namespace_audit_required_before_combined_mutation_claim"] is True
    assert pr["no_prevalence_threshold"] is pr["no_pool_widening"] is True and pr["positive_structure_selection"] is pr["positive_fitness_trait"] is False
    assert pr["result_root_present_at_freeze"] is False and pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"target_rebuild_exact":True,"formal_static_execution_count":0,"formal_result_root_absent":True}
    assert pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    target_data=_json(target)
    assert target_data["canonical_sha256"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==file_sha
    assert target_data["panels"]=={"P1":P1,"P2":P2} and target_data["structures_per_seed"]==24
    assert target_data["classifier"]["structural_arrays_only"] is True and target_data["classifier"]["birth_mutation_enabled"] is False
    assert target_data["assessment"]["no_prevalence_threshold"] is target_data["assessment"]["no_pool_widening"] is True
    assert target_data["mutation_boundary"]["combined_mutation_supply_not_tested"] is True
    assert len(target_data["source_identity"])==14
    for item in target_data["source_identity"]:
        assert hashlib.sha256((ROOT/item["path"]).read_bytes()).hexdigest()==item["sha256"]

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="TARGET_FROZEN_ZERO_STATIC_EXECUTION_CAUSAL_WRITER_COAFFORDANCE_AUDIT_PENDING"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==ev["formal_static_execution_count"]==0
    assert ev["target_identity"]==canonical and ev["target_file_sha256"]==file_sha and ev["source_identity_count"]==14
    assert ev["P1_seeds"]==P1 and ev["P2_seeds"]==P2 and ev["total_fixed_structures"]==1536
    assert ev["birth_mutation_enabled"] is False and ev["world_or_fitness_outcome_used"] is False
    assert de["status"]=="STATIC_CAUSAL_WRITER_COAFFORDANCE_TARGET_FROZEN_EXECUTION_SEPARATE_NO_MUTATION_SELECTION_V7" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nxt=experiments[execute]
    assert nxt["status"]=="COMPLETE_ZERO_SIM_PRIMARY_CAUSAL_WRITER_SUPPLY_REPEATED_SPARSE_POLICY_SIDECAR_NOT_REPEATED" and nxt["protocol"]["formal_static_execution_count"]==1
    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0417_static_source_recall_writer_coaffordance_result_repeats_primary_supply_but_not_policy_sidecar() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_SOURCE_RECALL_MATCH_STATIC_CAUSAL_WRITER_COAFFORDANCE_AUDIT"
    next_id="REVIEW_SOURCE_RECALL_MATCH_CAUSAL_WRITER_FUTURE_READBACK_REACHABILITY_AFTER_STATIC_AUDIT"
    source="docs/迭代/v0.417_source_recall_match_static_causal_writer_coaffordance资格结果.md"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-CAUSAL-WRITER-COAFFORDANCE-RESULT"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-CAUSAL-WRITER-COAFFORDANCE-RESULT"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_PRIMARY_CAUSAL_WRITER_SUPPLY_REPEATED_SPARSE_POLICY_SIDECAR_NOT_REPEATED"
    assert x["source_doc"]==source and x["next_experiment_ids"]==[next_id] and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_static_execution_count"]==1
    assert pr["source_commit"]=="a3505d5c" and pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["direct_cli_import_failure_before_candidate_loop"] is True and pr["direct_cli_import_failure_created_result_root"] is False
    assert pr["direct_cli_failure_scientific_execution_count"]==0 and pr["import_isolated_exact_frozen_source_execution_count"]==1 and pr["runner_exit_code"]==0
    assert pr["result_canonical_sha256"]=="15e3182e2d592f23ce7affe9c9602452ac7f6d517868d934317c1b0624c23f8e"
    assert pr["result_file_sha256"]=="adf7a6ff0a25bfc485622cd18ec23c76118d10587c2a72a4e9d82e74fe3d3a66"
    assert pr["result_summary_sha256"]=="70f6c17ba87c0fd11ab48db1a863b495c0c845818276c82ce5ffc9ff4ca8f68a"
    assert pr["result_summary_file_sha256"]=="9191a3fdd30a705969870378d766d37d961a7d679e6f6a6bd67eae89b9c658be"
    assert pr["panel_results"]=={
        "P1":{"structure_count":768,"match_reader_row_count":79,"relation_conditionable_row_count":31,"fact_causal_modulation_row_count":98,"primary_count":6,"primary_unique":6,"policy_sidecar_count":1,"policy_sidecar_unique":1},
        "P2":{"structure_count":768,"match_reader_row_count":72,"relation_conditionable_row_count":19,"fact_causal_modulation_row_count":107,"primary_count":1,"primary_unique":1,"policy_sidecar_count":0,"policy_sidecar_unique":0},
    }
    assert pr["both_panels_have_primary_supply"] is True and pr["both_panels_have_policy_sidecar_supply"] is False
    assert pr["primary_supply_repeated_but_sparse"] is True and pr["hard_structural_composition_impossibility_supported"] is False
    assert pr["same_tick_policy_sidecar_is_future_readback_definition"] is False
    assert pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    summary=_json("studies/d1z_subject_vm_source_recall_match_static_causal_writer_coaffordance_v1/result_summary.json")
    assert summary["summary_sha256"]==pr["result_summary_sha256"]
    assert hashlib.sha256((ROOT/"studies/d1z_subject_vm_source_recall_match_static_causal_writer_coaffordance_v1/result_summary.json").read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert summary["both_panels_have_primary_supply"] is True and summary["both_panels_have_policy_sidecar_supply"] is False

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="PRIMARY_CAUSAL_WRITER_COAFFORDANCE_REPEATS_SPARSE_POLICY_SIDECAR_NOT_REPEATED"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0 and ev["formal_static_execution_count"]==1
    assert ev["findings"]["P1"]["primary"]==6 and ev["findings"]["P2"]["primary"]==1
    assert ev["findings"]["both_panels_primary_nonzero"] is True and ev["findings"]["both_panels_policy_sidecar_nonzero"] is False
    assert ev["findings"]["hard_structural_composition_impossibility_supported"] is False and ev["findings"]["future_learned_state_policy_readback_established"] is False
    assert de["status"]=="PRIMARY_CAUSAL_WRITER_SUPPLY_REPEATED_SPARSE_FUTURE_READBACK_SOURCE_REVIEW_NEXT_NO_NEW_MECHANISM" and de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-A-EXPOSURE"]["evidence_ids"]
    assert evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    assert evid in by["HYP-SUBNNR0-E-IDENTIFIABILITY"]["evidence_ids"]
    for proposal_id in ("MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION","MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"):
        proposal=next(item for item in hypotheses["mechanism_proposals"] if item["id"]==proposal_id)
        assert proposal["status"]=="HYPOTHESIS_ONLY" and proposal["next_experiment_id"] is None
    nxt=experiments[next_id]
    assert nxt["status"]=="COMPLETE_ZERO_SIM_EXISTING_FUTURE_READBACK_ADEQUATE_SAME_TICK_SIDECAR_TOO_NARROW_CONTROLLED_NATURAL_MEDIATION_PREREG_NEXT" and nxt["protocol"]["simulation_runs"]==nxt["protocol"]["simulation_step_calls"]==0
    assert (ROOT/source).is_file() and (ROOT/"docs/results/SUBJECT_NN_SOURCE_RECALL_MATCH_STATIC_CAUSAL_WRITER_COAFFORDANCE.md").is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0418_future_readback_review_uses_delayed_paths_and_admits_only_controlled_natural_prereg() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_SOURCE_RECALL_MATCH_CAUSAL_WRITER_FUTURE_READBACK_REACHABILITY_AFTER_STATIC_AUDIT"
    next_id="PREREGISTER_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_DIAGNOSTIC"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-CAUSAL-WRITER-FUTURE-READBACK-REVIEW"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-CAUSAL-WRITER-FUTURE-READBACK-REVIEW"
    source="docs/迭代/v0.418_source_recall_match_causal_writer_future_readback_source-first审查.md"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_EXISTING_FUTURE_READBACK_ADEQUATE_SAME_TICK_SIDECAR_TOO_NARROW_CONTROLLED_NATURAL_MEDIATION_PREREG_NEXT"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["shared_runtime_change"] is False
    assert pr["learned_node_bias_read_on_future_activation"] is pr["learned_edge_gate_read_on_future_transmission"] is pr["delay_one_reads_previous_source_state"] is True
    assert pr["current_match_to_eligible_locus"]=={"same_reader_node":"5/7","same_activation_downstream_node":"2/7","edge_locus_positive":"0/7"}
    assert pr["future_policy_reachability"]=={"P1":"3/6","P2":"1/1","both_panels_nonzero":True,"historical_same_tick_sidecar_recovers":"1/7"}
    assert len(pr["sidecar_missed_concrete_paths"])==3 and all("d1" in item["path"] for item in pr["sidecar_missed_concrete_paths"])
    assert pr["same_tick_policy_ancestry_equivalent_to_future_readback"] is pr["future_readback_owner_gap_supported"] is pr["new_mechanism_admitted"] is False
    assert pr["fresh_controlled_natural_mediation_diagnostic_admitted"] is True and pr["reuse_138xxx_positive_formal_treatment_forbidden"] is True
    assert pr["static_precondition_positive_fitness_trait"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="EXISTING_FUTURE_READBACK_SEMANTICS_ADEQUATE_SAME_TICK_POLICY_SIDECAR_TOO_NARROW"
    assert ev["findings"]["both_panels_future_policy_reachable"] is True
    assert ev["findings"]["same_tick_sidecar_is_future_readback_definition"] is ev["findings"]["future_readback_owner_gap_supported"] is False
    assert de["status"]=="EXISTING_FUTURE_READBACK_ADEQUATE_FRESH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PREREG_NEXT_NO_NEW_MECHANISM" and de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    assert evid in by["HYP-SUBNNR0-E-IDENTIFIABILITY"]["evidence_ids"]
    for proposal_id in ("MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION","MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"):
        proposal=next(item for item in hypotheses["mechanism_proposals"] if item["id"]==proposal_id)
        assert proposal["status"]=="HYPOTHESIS_ONLY" and proposal["next_experiment_id"] is None
    nxt=experiments[next_id]
    assert nxt["status"]=="PREREGISTRATION_COMPLETE_CANDIDATE_TARGET_FROZEN_STATIC_SCREEN_SEPARATE_SINGLE_USE_UNIT"
    assert nxt["protocol"]["static_positive_fitness_trait"] is False
    assert nxt["protocol"]["selection_qualification"] is nxt["protocol"]["V7_authorized"] is False
    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0419_static_preconditioned_mediation_candidate_prereg_is_frozen_before_fresh_supply() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_DIAGNOSTIC"
    screen="EXECUTE_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITION_SCREEN"
    source="docs/迭代/v0.419_source_recall_match_static_preconditioned_natural_mediation候选预注册.md"
    target="studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/candidate_target.json"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-CANDIDATE-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-CANDIDATE-PREREGISTRATION"
    canonical="3c64eb0786740aca33431c5344ee08c0f5c779ed0e1bf23e4c9f40da814fe689"
    file_sha="be87e142d622384e932f6e2c83acd79165f1fe28aeb7bceaf2cea283c10c6a0e"
    P1=list(range(146101,146133)); P2=list(range(146133,146165))

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert screen in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_CANDIDATE_TARGET_FROZEN_STATIC_SCREEN_SEPARATE_SINGLE_USE_UNIT"
    assert x["source_doc"]==source and x["next_experiment_ids"]==[screen] and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_static_screen_execution_count"]==0
    assert pr["runtime_baseline_version"]=="0.268.0" and pr["shared_runtime_change"] is False and pr["fresh_target_created"] is True
    assert pr["candidate_target_path"]==target and pr["candidate_target_identity"]==canonical and pr["candidate_target_file_sha256"]==file_sha
    assert pr["source_identity_count"]==12 and pr["fresh_family"]=="146xxx" and pr["fresh_seeds"]=={"P1":P1,"P2":P2}
    assert pr["structures_per_seed"]==24 and pr["structures_per_panel"]==768 and pr["total_fixed_structures"]==1536
    assert pr["classifier_schema"]=="static-source-recall-causal-writer-future-readback-v1"
    assert pr["relation_conditionable_mutable_locus_required"] is pr["fact_causal_modulation_required"] is pr["future_policy_readback_reachability_required"] is True
    assert pr["delay_zero_requires_phase_order"] is pr["delay_one_previous_state_allowed"] is True
    assert pr["topology_evolution_enabled"] is pr["feedback_ingress_evolution_enabled"] is pr["feedback_plasticity_evolution_enabled"] is False
    assert pr["max_selected_per_panel"]==8 and pr["minimum_selected_per_panel"]==0
    assert pr["selection_order"]==["candidate_seed","source_row","structural_sha256"] and pr["deduplicate_structural_sha256"] is True
    assert pr["no_pool_widening"] is pr["under_cap_retained"] is True and pr["static_positive_fitness_trait"] is False
    assert pr["result_root_present_at_freeze"] is False
    assert pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"target_rebuild_exact":True,"formal_static_screen_execution_count":0,"formal_result_root_absent":True}
    assert pr["future_world_execution_authorized"] is pr["source_recall_specific_learner_admitted"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    t=_json(target)
    assert t["canonical_sha256"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==file_sha
    assert t["candidate_panels"]=={"P1":P1,"P2":P2} and t["total_fixed_structures"]==1536
    assert t["selection_rule"]["max_selected_per_panel"]==8 and t["selection_rule"]["minimum_selected_per_panel"]==0 and t["selection_rule"]["no_pool_widening"] is True
    assert t["classifier"]["world_or_fitness_outcome_used"] is t["classifier"]["birth_mutation_enabled"] is False
    assert t["execution_contract"]["simulation_runs"]==t["execution_contract"]["simulation_step_calls"]==0
    assert len(t["source_identity"])==12
    import subprocess
    for item in t["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"2e17536b:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="CANDIDATE_TARGET_FROZEN_ZERO_STATIC_SCREEN_EXECUTION_PRE_SUPPLY"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==ev["formal_static_screen_execution_count"]==0
    assert ev["candidate_target_identity"]==canonical and ev["fresh_family"]=="146xxx" and ev["total_fixed_structures"]==1536
    assert ev["max_selected_per_panel"]==8 and ev["minimum_selected_per_panel"]==0 and ev["no_pool_widening"] is True
    assert de["status"]=="STATIC_PRECONDITION_CANDIDATE_TARGET_FROZEN_SCREEN_SEPARATE_NO_WORLD_MUTATION_SELECTION_V7" and de["next_p0"]==screen
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    assert evid in by["HYP-SUBNNR0-D-SELECTION"]["evidence_ids"]
    for proposal_id in ("MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION","MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"):
        proposal=next(item for item in hypotheses["mechanism_proposals"] if item["id"]==proposal_id)
        assert proposal["status"]=="HYPOTHESIS_ONLY" and proposal["next_experiment_id"] is None
    nxt=experiments[screen]
    assert nxt["status"]=="COMPLETE_ZERO_SIM_STATIC_PRECONDITION_SUPPLY_REPEATED_SPARSE_THREE_SELECTED"
    assert nxt["protocol"]["simulation_runs"]==nxt["protocol"]["simulation_step_calls"]==0 and nxt["protocol"]["formal_static_screen_execution_count"]==1
    assert nxt["protocol"]["world_execution_authorized"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0420_static_precondition_screen_repeats_full_chain_and_freezes_three_structures() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITION_SCREEN"
    next_id="PREREGISTER_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PANEL"
    source="docs/迭代/v0.420_source_recall_match_static_preconditioned_natural_mediation候选筛选结果.md"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-SCREEN-RESULT"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-SCREEN-RESULT"
    result_summary="studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/result_summary.json"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_STATIC_PRECONDITION_SUPPLY_REPEATED_SPARSE_THREE_SELECTED"
    assert x["source_doc"]==source and x["next_experiment_ids"]==[next_id] and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_static_screen_execution_count"]==1
    assert pr["candidate_target_identity"]=="3c64eb0786740aca33431c5344ee08c0f5c779ed0e1bf23e4c9f40da814fe689"
    assert pr["source_commit"].startswith("2e17536b") and pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["result_canonical_sha256"]=="a7b45cbbd167ddd68d0477cd4877e5d12e9659a2b5271d88dc763d16435b17e1"
    assert pr["result_file_sha256"]=="f0c70171135e1ba4999801b873cb77d66b39bfd862e161834e973fe394eec624"
    assert pr["result_summary_sha256"]=="6517236e6a3cfbff44d2ce0157fb79ebc099a60d3ddb6026b6d505ff2dca7d64"
    assert pr["result_summary_file_sha256"]=="eef76b729a72bd988bcc94295f239dba6234f113559e466faebc272da3611317"
    assert pr["panel_results"]["P1"]=={"structure_count":768,"match_reader_row_count":76,"primary_causal_writer_row_count":2,"future_reachable_locus_row_count":7,"static_preconditioned_positive_count":1,"static_preconditioned_unique_structure_count":1,"selected_count":1}
    assert pr["panel_results"]["P2"]=={"structure_count":768,"match_reader_row_count":64,"primary_causal_writer_row_count":3,"future_reachable_locus_row_count":7,"static_preconditioned_positive_count":2,"static_preconditioned_unique_structure_count":2,"selected_count":2}
    assert pr["total_selected_count"]==3 and pr["both_panels_nonzero"] is pr["no_pool_widening"] is True
    assert pr["postexecution_test_compatibility_changed_current_head"] is pr["frozen_source_identity_verified_against_prereg_git_bytes"] is True
    assert pr["static_positive_fitness_trait"] is pr["world_execution_authorized"] is pr["source_recall_specific_learner_admitted"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    selected=pr["selected_descriptors"]
    assert [(x["candidate_seed"],x["source_row"]) for x in selected["P1"]]==[(146124,4)]
    assert [(x["candidate_seed"],x["source_row"]) for x in selected["P2"]]==[(146140,14),(146149,22)]
    loci=[x["classifier"] for p in ("P1","P2") for x in selected[p]]
    assert sum(bool(x["future_policy_reachable_node_loci"]) for x in loci)==1
    assert sum(bool(x["future_policy_reachable_edge_loci"]) for x in loci)==2

    summary=_json(result_summary)
    assert summary["summary_sha256"]==pr["result_summary_sha256"] and summary["total_selected_count"]==3 and summary["both_panels_nonzero"] is True
    assert hashlib.sha256((ROOT/result_summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="BOTH_FRESH_PANELS_STATIC_PRECONDITION_NONZERO_THREE_UNIQUE_SELECTED_NO_WIDENING"
    assert ev["findings"]["P1"]["full_precondition"]==1 and ev["findings"]["P2"]["full_precondition"]==2 and ev["findings"]["total_selected"]==3
    assert ev["findings"]["selected_node_locus_count"]==1 and ev["findings"]["selected_edge_locus_count"]==2
    assert de["status"]=="STATIC_PRECONDITION_SUPPLY_REPEATED_SPARSE_THREE_SELECTED_NATURAL_MEDIATION_PREREG_NEXT" and de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    assert evid in by["HYP-SUBNNR0-D-SELECTION"]["evidence_ids"]
    nxt=experiments[next_id]
    assert nxt["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT"
    assert nxt["protocol"]["selected_structure_count"]==3 and nxt["protocol"]["formal_arm_execution_count"]==0
    assert (ROOT/source).is_file() and (ROOT/"docs/results/SUBJECT_NN_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_MEDIATION_CANDIDATES.md").is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0421_static_preconditioned_natural_mediation_target_is_frozen_before_world_execution() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PANEL"
    execute="EXECUTE_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PANEL"
    source="docs/迭代/v0.421_source_recall_match_static_preconditioned_natural_mediation资格预注册.md"
    target="studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/natural_target.json"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-PREREGISTRATION"
    canonical="da384460ee1127bfc19e286ef223944f9dda14bcf47e7f8b2ee7a3947ed5aa1a"
    file_sha="713cdd6cca9a2c4772c664041aaa00445aa0838cfcfe22ef02bec446a3fcba1a"
    worlds=list(range(162201,162213))

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert execute in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_TARGET_FROZEN_EXECUTION_SEPARATE_SINGLE_USE_UNIT" and x["new_mechanism"] is False
    assert x["source_doc"]==source and x["next_experiment_ids"]==[execute]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_arm_execution_count"]==0
    assert pr["runtime_baseline_version"]=="0.268.0" and pr["shared_runtime_change"] is False
    assert pr["target_path"]==target and pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha and pr["source_identity_count"]==14
    assert pr["selected_structure_bundle_canonical"]=="096db6706cea2bf4331108c6c9a8cc71e3d0392eeda0ff214cb67463ce44caa2" and pr["selected_structure_count"]==3
    assert pr["designated_node_locus_structure_count"]==1 and pr["designated_edge_locus_structure_count"]==2
    assert pr["fresh_world_seeds"]==worlds and pr["fresh_world_git_exact_integer_token_hits"]==pr["fresh_world_external_result_text_exact_integer_token_hits"]==0
    assert pr["worlds_per_structure"]==4 and pr["pair_count"]==12 and pr["arm_count"]==24 and pr["ticks_per_arm"]==512 and pr["planned_simulation_step_calls"]==12288
    assert pr["initial_entities"]==24 and pr["max_entities"]==64 and pr["treated_initial_owner_count"]==1 and pr["other_neutral_initial_owner_count"]==23
    assert pr["treated_structure_structural_arrays_only"] is True and pr["treated_dynamic_state_copied_from_static_source"] is False
    assert pr["neural_cut_treated_owner_only"] is True and pr["other_owner_match_inputs_directly_cut"] is False
    assert pr["source_owner_cleared"] is pr["recall_selection_changed"] is pr["working_set_changed"] is pr["world_feedback_directly_changed"] is False
    assert pr["node_and_edge_designated_locus_supported"] is pr["learned_state_excluding_designated_locus_hash_recorded"] is True
    assert len(pr["status_taxonomy"])==8 and pr["no_prevalence_or_effect_threshold"] is pr["no_structure_replacement"] is pr["no_world_seed_replacement"] is pr["no_horizon_extension"] is True
    assert pr["result_root_present_at_freeze"] is False and pr["max_workers_allowed"]==[0,12,16]
    assert pr["prefreeze"]=={"contract_tests_passed":7,"target_verify_passed":True,"target_rebuild_exact":True,"formal_arm_execution_count":0,"formal_result_root_absent":True}
    assert pr["population_prevalence_claim"] is pr["static_positive_fitness_trait"] is pr["source_recall_specific_learner_admitted"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    t=_json(target)
    assert t["canonical_sha256"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==file_sha
    assert t["pair_count"]==12 and t["arm_count"]==24 and t["ticks_per_arm"]==512 and t["planned_simulation_step_calls"]==12288
    assert t["world_contract"]["treated_initial_owner_count"]==1 and t["world_contract"]["other_initial_owners_remain_neutral_random_founders"]==23
    assert t["intervention"]["treated_owner_only"] is True and t["intervention"]["other_owners_directly_cut"] is False
    assert t["designated_locus_observer"]["node_and_edge_loci_supported"] is True and t["designated_locus_observer"]["record_learned_state_excluding_designated_locus_hash"] is True
    assert t["assessment"]["no_prevalence_or_effect_threshold"] is True and len(t["assessment"]["statuses"])==8
    assert len(t["source_identity"])==14
    import subprocess
    for item in t["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"9f213eb8:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="TARGET_FROZEN_ZERO_FORMAL_WORLD_EXECUTION_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PENDING"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==ev["formal_arm_execution_count"]==0
    assert ev["target_identity"]==canonical and ev["pair_count"]==12 and ev["arm_count"]==24 and ev["planned_simulation_step_calls"]==12288
    assert ev["treated_owner_only_cut"] is True and ev["node_locus_count"]==1 and ev["edge_locus_count"]==2
    assert de["status"]=="STATIC_PRECONDITIONED_NATURAL_MEDIATION_TARGET_FROZEN_EXECUTION_SEPARATE_NO_SELECTION_V7" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    nxt=experiments[execute]
    assert nxt["status"]=="COMPLETE_ALL_PAIRS_CENSORED_NO_TREATED_OWNER_SOURCE_RECALL_MATCH_EXPOSURE"
    assert nxt["protocol"]["formal_arm_execution_count"]==24 and nxt["protocol"]["simulation_step_calls"]==12288
    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160



def test_v0422_conditional_mediation_panel_censors_before_causal_root_and_reviews_owner_local_exposure() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PANEL"
    review="REVIEW_SOURCE_RECALL_MATCH_TREATED_OWNER_RELATION_EXPOSURE_AFTER_CONDITIONAL_MEDIATION_PANEL"
    source="docs/迭代/v0.422_source_recall_match_static_preconditioned_natural_mediation结果.md"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-PANEL"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-PANEL"
    summary="studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1/natural_result_summary.json"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert review in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ALL_PAIRS_CENSORED_NO_TREATED_OWNER_SOURCE_RECALL_MATCH_EXPOSURE" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==24 and pr["simulation_step_calls"]==12288 and pr["formal_arm_execution_count"]==24
    assert pr["source_commit"]=="9f213eb8" and pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["runner_exit_code"]==0 and pr["final_pair_count"]==12 and pr["partial_pair_count"]==0 and pr["arm_report_count"]==24
    assert pr["panel_canonical_sha256"]=="2396586ddc1e88c442709326f42b49a96d4d052fd00be7640f6de995f3826206"
    assert pr["panel_report_file_sha256"]=="6f05f1f1964ea7bff011e97ccc338837fe7dfe45e09604475d80c09ffdd7d5c4"
    assert pr["raw_arm_manifest_set_sha256"]=="863d39cae3fc69d3380bc2faf671086397dfd52747ae4b2148147615cb920faf"
    frozen=pr["frozen_assessment"]
    assert frozen=={"exact_designated_reader_due_exposure_pair_count":0,"designated_eligibility_causal_pair_count":0,"designated_locus_write_divergence_pair_count":0,"strict_later_graph_readback_pair_count":0,"strict_later_output_readback_pair_count":0,"status_counts":{"CENSOR_NO_EXACT_DESIGNATED_READER_DUE_MATCH":12}}
    post=pr["posthoc_treated_owner_diagnostic"]
    assert post["treated_activation_records"]==17046 and post["treated_any_match_nonzero_records"]==0 and post["designated_reader_port_nonzero_records"]==0
    assert post["designated_reader_due_records"]==10053 and post["ordinary_feedback_write_records"]==2666 and post["designated_locus_learned_changed_records"]==872
    assert post["all_worlds_have_objective_events"] is post["all_worlds_have_selected_recall"] is True
    assert pr["later_learning_readback_failure_established"] is False and pr["treated_owner_relation_exposure_absent"] is True
    assert pr["no_rerun_or_horizon_extension"] is True
    assert pr["source_recall_specific_learner_admitted"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    sm=_json(summary)
    assert sm["summary_sha256"]=="5ace55bd32edcfb1fe4b2af6834cff745ababd9be5e8720e4b92c6df57febc44"
    assert hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()=="92a926fecc553ece4c2e2724abab760bcf1786f045f3be106b74c5d2b3398a3e"
    assert sm["frozen_assessment"]["status_counts"]=={"CENSOR_NO_EXACT_DESIGNATED_READER_DUE_MATCH":12}
    assert sm["posthoc_treated_owner_diagnostic"]["total_treated_any_match_nonzero_records"]==0

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="ALL_PAIRS_CENSORED_TREATED_OWNER_MATCH_RELATION_EXPOSURE_ABSENT_LEARNING_READBACK_UNEVALUATED"
    assert ev["simulation_runs"]==24 and ev["simulation_step_calls"]==12288 and ev["formal_arm_execution_count"]==24
    assert ev["findings"]["treated_any_match_nonzero_records"]==0 and ev["findings"]["designated_reader_due_records"]==10053
    assert ev["findings"]["ordinary_feedback_write_records"]==2666 and ev["findings"]["later_learning_readback_failure_established"] is False
    assert de["status"]=="TREATED_OWNER_RELATION_EXPOSURE_ABSENT_SOURCE_FIRST_REVIEW_NEXT_NO_RERUN_OR_NEW_LEARNER" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-A-EXPOSURE"]["evidence_ids"] and evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    for proposal_id in ("MECH-SUBJECT-NN-CORRELATED-PLASTICITY-MOTIF-MUTATION","MECH-SUBJECT-NN-HERITABLE-LATENT-OWNERSHIP-GEOMETRY"):
        proposal=next(item for item in hypotheses["mechanism_proposals"] if item["id"]==proposal_id)
        assert proposal["status"]=="HYPOTHESIS_ONLY" and proposal["next_experiment_id"] is None
    nxt=experiments[review]
    assert nxt["status"]=="COMPLETE_ZERO_SIM_ALL_CENSOR_EXPLAINED_BY_MISSING_QUERY_PRODUCTION_PRECONDITION_FRESH_V2_PREREG_NEXT"
    assert nxt["protocol"]["simulation_runs"]==nxt["protocol"]["simulation_step_calls"]==0 and nxt["protocol"]["shared_runtime_change"] is False
    assert (ROOT/source).is_file() and (ROOT/"docs/results/SUBJECT_NN_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION.md").is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160



def test_v0423_source_first_review_identifies_missing_config_derived_query_production_precondition() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_SOURCE_RECALL_MATCH_TREATED_OWNER_RELATION_EXPOSURE_AFTER_CONDITIONAL_MEDIATION_PANEL"
    next_id="PREREGISTER_FRESH_SOURCE_RECALL_MATCH_QUERY_CAPABLE_STATIC_PRECONDITIONED_MEDIATION_CANDIDATES_V2"
    source="docs/迭代/v0.423_source_recall_match_treated_owner_relation_exposure_source-first审查.md"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-TREATED-OWNER-RELATION-EXPOSURE-REVIEW"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-TREATED-OWNER-RELATION-EXPOSURE-REVIEW"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_ALL_CENSOR_EXPLAINED_BY_MISSING_QUERY_PRODUCTION_PRECONDITION_FRESH_V2_PREREG_NEXT" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["shared_runtime_change"] is False
    assert pr["active_recall_schema"]=="bounded-multi-evidence-token-block-prior-thought-event-recall-v1"
    assert pr["active_request_emission_schema"]=="graph-token-ordered-cognition-operation-emission-v1" and pr["configured_query_token_ports"]==[20]
    assert pr["selected_structure_count"]==3 and pr["selected_structures_with_query_coordinate_writer"]==0 and pr["selected_structures_without_query_coordinate_writer"]==3
    assert pr["S1_trace_ports"]==[11,22,3,21,2] and pr["S2_trace_ports"]==[15,22,18,11,12,14] and pr["S3_trace_ports"]==[13,1,4,0,5]
    assert (pr["S1_recall_ingress_nodes"],pr["S2_recall_ingress_nodes"],pr["S3_recall_ingress_nodes"])==(1,1,0)
    assert pr["zero_norm_query_rank_returns_empty"] is pr["query_production_precondition_missing_from_v0420_classifier"] is True
    assert pr["v0420_downstream_structural_supply_still_valid"] is True and pr["v0422_learning_readback_failure_supported"] is False
    assert pr["recall_request_carry_enabled"] is False and pr["thought_event_retention_ticks"]==48 and pr["recall_min_age_ticks"]==1 and pr["recall_similarity_threshold"]==0.0
    assert "node_trace_port" in pr["next_classifier_query_production_definition"] and pr["query_port_derived_from_config_not_literal_semantics"] is True
    assert pr["objective_item_source_dynamic_observer_required"] is pr["recall_selected_identity_dynamic_observer_required"] is True
    assert pr["reuse_146xxx_posthoc_positive_forbidden"] is pr["no_rerun_or_horizon_extension"] is True
    assert pr["source_recall_specific_learner_admitted"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="ALL_CENSOR_DETERMINISTICALLY_EXPLAINED_BY_MISSING_SHARED_RECALL_QUERY_PRODUCTION_PRECONDITION"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["findings"]["selected_structures_with_query_coordinate_writer"]==0 and ev["findings"]["zero_norm_query_rank_returns_empty"] is True
    assert ev["findings"]["v0420_downstream_structural_supply_still_valid"] is True and ev["findings"]["v0422_learning_readback_failure_supported"] is False
    assert de["status"]=="REPAIR_STUDY_PRECONDITION_WITH_CONFIG_DERIVED_QUERY_PRODUCTION_FRESH_V2_PREREG_NO_NEW_MECHANISM" and de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-A-EXPOSURE"]["evidence_ids"] and evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    nxt=experiments[next_id]
    assert nxt["status"]=="PREREGISTRATION_COMPLETE_V2_QUERY_CAPABLE_TARGET_FROZEN_SCREEN_SEPARATE_SINGLE_USE_UNIT"
    assert nxt["protocol"]["fresh_structure_identity_required"] is nxt["protocol"]["candidate_budget_frozen_before_supply"] is nxt["protocol"]["no_pool_widening"] is True
    assert nxt["protocol"]["reuse_146xxx_forbidden"] is nxt["protocol"]["query_production_affordance_required"] is nxt["protocol"]["query_ports_derived_from_active_config"] is True
    assert nxt["protocol"]["static_positive_fitness_trait"] is nxt["protocol"]["selection_qualification"] is nxt["protocol"]["V7_authorized"] is False
    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160



def test_v0424_query_capable_v2_prereg_freezes_fresh_target_before_supply() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FRESH_SOURCE_RECALL_MATCH_QUERY_CAPABLE_STATIC_PRECONDITIONED_MEDIATION_CANDIDATES_V2"
    execute="EXECUTE_FRESH_SOURCE_RECALL_MATCH_QUERY_CAPABLE_STATIC_PRECONDITION_SCREEN_V2"
    source="docs/迭代/v0.424_source_recall_match_query_capable_static_preconditioned_mediation_v2候选预注册.md"
    target="studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/target.json"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-CAPABLE-STATIC-PRECONDITION-V2-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-CAPABLE-STATIC-PRECONDITION-V2-PREREGISTRATION"
    canonical="07fd7aa7a34a69320d18a8f39129378577d1179353e391fab36da24206d49c18"
    file_sha="f4bf801ae275577b3fdce8f630976a818d633ecc15497e72ce860b60c8b679ac"
    P1=list(range(163101,163133)); P2=list(range(163133,163165))

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert execute in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_V2_QUERY_CAPABLE_TARGET_FROZEN_SCREEN_SEPARATE_SINGLE_USE_UNIT" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_static_execution_count"]==0
    assert pr["target_path"]==target and pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha and pr["source_identity_count"]==15
    assert pr["fresh_family"]=="163xxx" and pr["fresh_seeds"]=={"P1":P1,"P2":P2}
    assert pr["structures_per_seed"]==24 and pr["structures_per_panel"]==768 and pr["total_fixed_structures"]==1536
    assert pr["classifier_schema"]=="static-source-recall-query-capable-causal-writer-future-readback-v2"
    assert pr["configured_query_token_ports"]==[20] and pr["query_ports_derived_from_active_config"] is pr["query_writer_structural_drive_required"] is pr["v1_downstream_classifier_reused"] is True
    assert pr["max_selected_per_panel"]==8 and pr["minimum_selected_per_panel"]==0 and pr["result_root_present_at_freeze"] is False
    assert pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"formal_static_execution_count":0,"formal_result_root_absent":True}
    assert pr["future_static_screen_authorized"] is pr["static_positive_fitness_trait"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    t=_json(target)
    assert t["canonical_sha256"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==file_sha
    assert t["candidate_panels"]=={"P1":P1,"P2":P2} and t["total_fixed_structures"]==1536
    assert t["classifier"]["v1_downstream_classifier_reused"] is t["classifier"]["query_ports_derived_from_active_config"] is True
    assert t["classifier"]["query_token_ports"]==[20] and "ordinary" in t["classifier"]["query_writer_drive_requirement"]
    assert t["selection_rule"]["no_pool_widening"] is True and t["selection_rule"]["minimum_selected_per_panel"]==0
    assert t["reuse_146xxx_forbidden"] is True and len(t["later_dynamic_observer_requirements"])==6 and len(t["source_identity"])==15
    import subprocess
    for item in t["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"e7261ef7:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="V2_QUERY_CAPABLE_TARGET_FROZEN_ZERO_STATIC_EXECUTION_PRE_SUPPLY"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==ev["formal_static_execution_count"]==0 and ev["total_fixed_structures"]==1536
    assert ev["query_ports_derived_from_active_config"] is ev["v1_downstream_classifier_reused"] is ev["query_writer_structural_drive_required"] is True
    assert de["status"]=="V2_QUERY_CAPABLE_STATIC_TARGET_FROZEN_SCREEN_SEPARATE_NO_WORLD_SELECTION_V7" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nxt=experiments[execute]
    assert nxt["status"]=="COMPLETE_ZERO_SIM_QUERY_SUPPLY_ABUNDANT_DOWNSTREAM_SPARSE_JOINT_ZERO_NO_RESCUE" and nxt["protocol"]["formal_static_execution_count"]==1
    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160



def test_v0425_query_capable_v2_result_records_zero_joint_without_pool_rescue() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FRESH_SOURCE_RECALL_MATCH_QUERY_CAPABLE_STATIC_PRECONDITION_SCREEN_V2"
    review="REVIEW_SOURCE_RECALL_MATCH_QUERY_DOWNSTREAM_JOINT_EVOLVABILITY_AFTER_V2_STATIC_SCREEN"
    source="docs/迭代/v0.425_source_recall_match_query_capable_static_preconditioned_v2结果.md"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-CAPABLE-STATIC-PRECONDITION-V2-RESULT"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-CAPABLE-STATIC-PRECONDITION-V2-RESULT"
    summary="studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/result_summary_v2.json"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert review in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_QUERY_SUPPLY_ABUNDANT_DOWNSTREAM_SPARSE_JOINT_ZERO_NO_RESCUE" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_static_execution_count"]==1
    assert pr["source_commit"]=="e7261ef7" and pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["result_canonical_sha256"]=="70ad7f91bda183a131316397a66499807e0f3b9bb85080959e0d56961e4bfd7d"
    assert pr["result_file_sha256"]=="1acf464dbd008434ef02d381158582d11ad6f8f8165cfb1203bbba4d8e39b280"
    assert pr["result_summary_sha256"]=="1c10b38a81a6361d8f28138a86165f806680151581b9814e6c9aaeb9ef69cb5a"
    assert pr["panel_results"]=={"P1":{"structures":768,"v1_downstream_positive":2,"query_production_affordance":176,"v2_joint_positive":0,"selected":0},"P2":{"structures":768,"v1_downstream_positive":1,"query_production_affordance":183,"v2_joint_positive":0,"selected":0}}
    assert pr["both_panels_query_supply_nonzero"] is pr["both_panels_v1_downstream_nonzero"] is True and pr["both_panels_v2_joint_nonzero"] is False
    assert pr["total_selected"]==0 and pr["no_pool_widening_or_replacement"] is True and pr["hard_structural_incompatibility_established"] is False
    assert abs(pr["descriptive_fixed_marginal_zero_overlap_probability"]["product"]-0.45242568193855937)<1e-12
    assert pr["world_execution_authorized"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    sm=_json(summary)
    assert sm["summary_sha256"]==pr["result_summary_sha256"] and hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert sm["total_selected"]==0 and sm["both_panels_query_supply_nonzero"] is sm["both_panels_v1_downstream_nonzero"] is True and sm["both_panels_v2_joint_nonzero"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="QUERY_PRODUCTION_ABUNDANT_DOWNSTREAM_SPARSE_JOINT_UNOBSERVED_FIXED_BUDGET"
    assert ev["findings"]["P1"]=={"query":176,"downstream":2,"joint":0,"selected":0} and ev["findings"]["P2"]=={"query":183,"downstream":1,"joint":0,"selected":0}
    assert ev["findings"]["hard_structural_incompatibility_established"] is False
    assert de["status"]=="QUERY_SUPPLY_ABUNDANT_DOWNSTREAM_SPARSE_JOINT_ZERO_GENERIC_EVOLVABILITY_REVIEW_NEXT_NO_RESCUE" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nxt=experiments[review]
    assert nxt["status"]=="COMPLETE_ZERO_SIM_GENERIC_COMPOSITION_POSSIBLE_TRACE_PORT_FROZEN_NAMESPACE_ISOLATION_NEXT" and nxt["protocol"]["simulation_runs"]==nxt["protocol"]["simulation_step_calls"]==0
    assert (ROOT/source).is_file() and (ROOT/"docs/results/SUBJECT_NN_SOURCE_RECALL_MATCH_QUERY_CAPABLE_STATIC_PRECONDITIONED_V2.md").is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "0.270.0" in status


def test_v0426_joint_evolvability_review_requires_generic_mutation_stream_namespace_isolation() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_SOURCE_RECALL_MATCH_QUERY_DOWNSTREAM_JOINT_EVOLVABILITY_AFTER_V2_STATIC_SCREEN"
    next_id="ENGINEER_SUBJECT_VM_BIRTH_MUTATION_STREAM_NAMESPACE_ISOLATION"
    source="docs/迭代/v0.426_source_recall_match_query_downstream_joint_evolvability_source-first审查.md"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-DOWNSTREAM-JOINT-EVOLVABILITY-REVIEW"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-DOWNSTREAM-JOINT-EVOLVABILITY-REVIEW"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_GENERIC_COMPOSITION_POSSIBLE_TRACE_PORT_FROZEN_NAMESPACE_ISOLATION_NEXT" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["shared_runtime_change"] is False
    assert pr["structural_inheritance_copies_node_trace_port_gate"] is True
    assert pr["node_trace_port_birth_mutation_supported"] is False and pr["node_trace_gate_existing_binding_update_safety_supported"] is True
    assert pr["query_projection_coordinate_heritable_but_birth_mutation_frozen"] is True
    assert (pr["fresh_query_supply_P1"],pr["fresh_query_supply_P2"])==(176,183) and pr["trace_projection_mutation_admitted"] is False
    assert pr["generic_topology_can_mutate_match_reader_input"] is pr["generic_topology_can_mutate_future_output_edge_reachability"] is True
    assert pr["generic_feedback_ingress_can_mutate_fact_ingress"] is pr["generic_feedback_plasticity_can_mutate_local_eligibility"] is True
    assert pr["generic_structural_composition_physically_possible"] is True
    assert pr["topology_feedback_plasticity_overlapping_streams"]==[100,101,102,103,106,107,108]
    assert pr["combined_mutation_independence_identifiable"] is False and pr["namespace_isolation_required_before_combined_supply_claim"] is True
    assert pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="GENERIC_COMPOSITION_POSSIBLE_TRACE_PORT_HERITABLE_BUT_FROZEN_MUTATION_NAMESPACE_COLLISION_BLOCKS_CLEAN_COMBINED_SUPPLY"
    assert ev["simulation_runs"]==ev["simulation_step_calls"]==0
    assert ev["findings"]["topology_feedback_plasticity_overlapping_streams"]==[100,101,102,103,106,107,108]
    assert ev["findings"]["trace_projection_mutation_necessity_established"] is ev["findings"]["source_specific_mutation_necessity_established"] is False
    assert de["status"]=="ISOLATE_GENERIC_BIRTH_MUTATION_STREAM_NAMESPACE_BEFORE_COMBINED_SUPPLY_TRACE_MUTATION_NOT_YET_ADMITTED" and de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    by={item["id"]:item for item in issue["competing_explanations"]}
    assert evid in by["HYP-SUBNNR0-A-EXPOSURE"]["evidence_ids"]
    # Historical v0.426 evidence membership is frozen, but the live competing-
    # explanation status is intentionally allowed to advance with later reviews.
    assert isinstance(by["HYP-SUBNNR0-A-EXPOSURE"]["status"], str) and by["HYP-SUBNNR0-A-EXPOSURE"]["status"]
    assert evid in by["HYP-SUBNNR0-B-OWNER"]["evidence_ids"]
    assert isinstance(by["HYP-SUBNNR0-B-OWNER"]["status"], str) and by["HYP-SUBNNR0-B-OWNER"]["status"]
    assert evid in by["HYP-SUBNNR0-D-SELECTION"]["evidence_ids"]
    assert isinstance(by["HYP-SUBNNR0-D-SELECTION"]["status"], str) and by["HYP-SUBNNR0-D-SELECTION"]["status"]
    assert evid in by["HYP-SUBNNR0-E-IDENTIFIABILITY"]["evidence_ids"]
    assert isinstance(by["HYP-SUBNNR0-E-IDENTIFIABILITY"]["status"], str) and by["HYP-SUBNNR0-E-IDENTIFIABILITY"]["status"]

    nxt=experiments[next_id]; npr=nxt["protocol"]
    assert nxt["status"] in {
        "IMPLEMENTED_NAMESPACE_ISOLATED_IMPACT_VALIDATION_PENDING",
        "COMPLETE_GENERIC_BIRTH_MUTATION_STREAM_NAMESPACE_ISOLATION_FULL_VALIDATED",
    } and nxt["new_mechanism"] is False
    assert npr["simulation_runs"]==npr["simulation_step_calls"]==0 and npr["shared_runtime_change_required"] is True
    assert npr["current_overlapping_streams"]==[100,101,102,103,106,107,108]
    assert npr["mutation_probability_change_allowed"] is npr["mutation_field_scope_change_allowed"] is npr["source_recall_semantic_branch_allowed"] is npr["trace_projection_mutation_admitted"] is False
    assert npr["version_epoch_advance_required"] is npr["impact_required_validation"] is True
    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.426" in status and "100/101/102/103/106/107/108" in status


def test_v0427_birth_mutation_namespace_isolation_is_full_gated_and_namespace_clean() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="ENGINEER_SUBJECT_VM_BIRTH_MUTATION_STREAM_NAMESPACE_ISOLATION"
    next_id="PREREGISTER_SOURCE_RECALL_MATCH_QUERY_POSITIVE_LINEAGE_GENERIC_COMBINED_BIRTH_MUTATION_SUPPLY_AUDIT"
    source="docs/迭代/v0.427_SubjectVM_birth_mutation_stream_namespace_isolation工程.md"
    evid="EVID-SUBJECT-NN-BIRTH-MUTATION-STREAM-NAMESPACE-ISOLATION-IMPLEMENTATION"
    dec="DEC-SUBJECT-NN-BIRTH-MUTATION-STREAM-NAMESPACE-ISOLATION-IMPLEMENTATION"
    x=experiments[rid]; pr=x["protocol"]

    assert x["new_mechanism"] is False and x["source_doc"]==source
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["implementation_complete"] is pr["namespace_zero_legacy_exact"] is pr["direct_stream_isolation_covered"] is pr["signed_substream_isolation_covered"] is True
    assert pr["engineering_version"]=="0.269.0" and pr["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["feedback_plasticity_namespace"]=="FPLA" and pr["focused_tests_passed"]==27
    assert pr["mutation_probability_change_allowed"] is pr["mutation_field_scope_change_allowed"] is pr["source_recall_semantic_branch_allowed"] is pr["trace_projection_mutation_admitted"] is False

    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    if x["status"]=="IMPLEMENTED_NAMESPACE_ISOLATED_IMPACT_VALIDATION_PENDING":
        assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]==rid
        assert manifest["active_iteration_source"]==source
        assert experiments_doc["next_experiment_ids"]==manifest["next_experiment_ids"]==hypotheses["next_experiment_ids"]==[]
        assert manifest["active_task"]["next_p0"]=="COMPLETE_IMPACT_REQUIRED_BOUNDED_FULL"
        assert pr["impact_full_complete"] is pr["impact_full_passed"] is False
        assert issue["status"]=="ACTIVE_GENERIC_BIRTH_MUTATION_STREAM_NAMESPACE_ISOLATION_FULL_VALIDATION_PENDING" and issue["next_experiment_ids"]==[]
        assert evid not in evidence and dec not in decisions
    else:
        assert x["status"]=="COMPLETE_GENERIC_BIRTH_MUTATION_STREAM_NAMESPACE_ISOLATION_FULL_VALIDATED"
        assert next_id in experiments
        assert pr["impact_full_complete"] is pr["impact_full_passed"] is True
        assert pr["full_validation_completed_batch_count"]==pr["full_validation_planned_batch_count"]>0
        assert pr["full_validation_nonzero_batch_count"]==pr["full_validation_timeout_count"]==0
        assert len(pr["full_validation_source_tree_sha256"])==64 and len(pr["full_validation_report_sha256"])==64
        ev=evidence[evid]; de=decisions[dec]
        assert ev["status"]=="SUPPORTED_GENERIC_BIRTH_MUTATION_STREAM_NAMESPACE_ISOLATION_FULL_VALIDATED"
        assert ev["engineering_version"]=="0.269.0" and ev["simulation_runs"]==ev["simulation_step_calls"]==0
        assert de["status"]=="ENGINEERING_COMPLETE_GENERIC_MUTATION_STREAM_NAMESPACE_ISOLATED_FULL_VALIDATED_GENERIC_SUPPLY_PREREG_NEXT" and de["next_p0"]==next_id
        assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
        assert experiments[next_id]["status"] in {
            "PENDING_NAMESPACE_CLEAN_QUERY_POSITIVE_LINEAGE_GENERIC_COMBINED_BIRTH_MUTATION_SUPPLY_PREREGISTRATION",
            "PREREGISTRATION_COMPLETE_NAMESPACE_CLEAN_QUERY_LINEAGE_GENERIC_BIRTH_MUTATION_TARGET_FROZEN_EXECUTION_SEPARATE",
        }

    assert (ROOT/source).is_file()
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "0.270.0" in status and "FPLA" in status


def test_v0428_query_lineage_generic_birth_mutation_supply_target_is_frozen_before_fresh_execution() -> None:
    import hashlib
    import subprocess
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="PREREGISTER_SOURCE_RECALL_MATCH_QUERY_POSITIVE_LINEAGE_GENERIC_COMBINED_BIRTH_MUTATION_SUPPLY_AUDIT"
    execute="EXECUTE_SOURCE_RECALL_MATCH_QUERY_POSITIVE_LINEAGE_GENERIC_COMBINED_BIRTH_MUTATION_SUPPLY_AUDIT"
    source="docs/迭代/v0.428_source_recall_match_query_lineage_generic_birth_mutation_supply预注册.md"
    target="studies/d1z_subject_vm_source_recall_match_query_lineage_generic_birth_mutation_supply_v1/target.json"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-LINEAGE-GENERIC-BIRTH-MUTATION-SUPPLY-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-LINEAGE-GENERIC-BIRTH-MUTATION-SUPPLY-PREREGISTRATION"
    canonical="e1825bf5a3c928793e104b6d0e92b186e08a47cfee69f9cc21a197af39963e20"
    file_sha="9d15b5c6c193f80f9164841555ef7a3fcfedffbc677adfcfebe678f43ecf69b1"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert execute in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_NAMESPACE_CLEAN_QUERY_LINEAGE_GENERIC_BIRTH_MUTATION_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert x["new_mechanism"] is False and x["source_doc"]==source and x["next_experiment_ids"]==[execute]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_static_execution_count"]==0
    assert pr["runtime_baseline_version"]=="0.269.0" and pr["runtime_schema"]=="se-subject-vm-runtime-v26"
    assert pr["target_path"]==target and pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha and pr["source_identity_count"]==22
    assert pr["fresh_parent_family"]=="164xxx" and pr["total_parent_structures"]==1536 and pr["children_per_parent"]==4 and pr["total_fixed_child_births"]==6144
    assert pr["child_entity_id_range"]==[164200001,164206144] and pr["child_subject_id_range"]==[164300001,164306144]
    assert pr["all_children_executed_independent_of_parent_query_status"] is pr["parent_inclusion_uses_query_only_posthoc"] is True
    assert pr["parent_downstream_or_joint_used_for_inclusion"] is False
    assert pr["mutation_profile_schema"]=="maximal-existing-generic-one-birth-operator-v1" and pr["mutation_profile_is_operator_reachability_not_ecological_incidence"] is True
    assert pr["trace_projection_mutation_admitted"] is pr["recall_structure_mutation_enabled"] is pr["source_recall_specific_mutation_admitted"] is False
    assert pr["minimum_positive_required"]==0 and pr["no_pool_widening"] is pr["no_result_conditioned_child_extension"] is True
    assert pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"fresh_164xxx_candidate_runtime_calls":0,"formal_static_execution_count":0,"formal_result_root_absent":True}
    assert pr["result_root_present_at_freeze"] is False
    assert pr["selection_qualification"] is pr["V7_authorized"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is False

    target_path=ROOT/target
    data=_json(target)
    assert data["canonical_sha256"]==canonical and hashlib.sha256(target_path.read_bytes()).hexdigest()==file_sha
    assert data["total_parent_structures"]==1536 and data["total_fixed_child_births"]==6144
    assert data["execution_contract"]["result_root_absent_at_freeze"] is True and data["execution_contract"]["run_only_after_clean_prereg_commit"] is True
    assert len(data["source_identity"])==22
    for item in data["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"2be7c007:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="TARGET_FROZEN_ZERO_FRESH_SUPPLY_NAMESPACE_CLEAN_GENERIC_BIRTH_MUTATION_AUDIT_PENDING"
    assert ev["findings"]["fresh_164xxx_supply_read"] is False and ev["fixed_child_births"]==6144
    assert de["status"]=="QUERY_LINEAGE_GENERIC_BIRTH_MUTATION_TARGET_FROZEN_EXECUTION_SEPARATE_NO_SELECTION_V7" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    assert experiments[execute]["status"] in {
        "PENDING_CLEAN_PREREG_COMMIT_NAMESPACE_CLEAN_GENERIC_BIRTH_MUTATION_SUPPLY_EXECUTION",
        "COMPLETE_ZERO_SIM_GENERIC_ONE_BIRTH_OPERATOR_REACHABILITY_DE_NOVO_JOINT_BOTH_PANELS",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0429_generic_one_birth_operator_supply_produces_de_novo_joint_in_both_fresh_panels() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    rid="EXECUTE_SOURCE_RECALL_MATCH_QUERY_POSITIVE_LINEAGE_GENERIC_COMBINED_BIRTH_MUTATION_SUPPLY_AUDIT"
    review="REVIEW_SOURCE_RECALL_MATCH_DE_NOVO_GENERIC_BIRTH_OPERATOR_ATTRIBUTION"
    source="docs/迭代/v0.429_source_recall_match_query_lineage_generic_birth_mutation_supply结果.md"
    summary_path="studies/d1z_subject_vm_source_recall_match_query_lineage_generic_birth_mutation_supply_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-LINEAGE-GENERIC-BIRTH-MUTATION-SUPPLY-RESULT"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-QUERY-LINEAGE-GENERIC-BIRTH-MUTATION-SUPPLY-RESULT"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert review in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_GENERIC_ONE_BIRTH_OPERATOR_REACHABILITY_DE_NOVO_JOINT_BOTH_PANELS" and x["new_mechanism"] is False
    assert x["next_experiment_ids"]==[review]
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_static_execution_count"]==1
    assert pr["source_commit"]=="2be7c007" and pr["preexecution_worktree_clean"] is pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["result_canonical_sha256"]=="bf6eaf2de2aec6344d6d7b683cf8e57e3f7a24dc67b87cc7230c2c3ac008afd6"
    assert pr["result_file_sha256"]=="38d278a076258353ce5ffc14bbe7f43c47bb429b5b0ba607756c021471fe38c1"
    assert pr["both_panels_de_novo_joint_nonzero"] is True and pr["total_de_novo_joint_children"]==4 and pr["total_de_novo_joint_parents"]==4
    assert pr["total_query_lineage_child_births"]==1332 and abs(pr["combined_de_novo_per_query_lineage_birth"]-4/1332)<1e-15
    assert pr["parent_joint_positive_total"]==0 and pr["retained_joint_children_total"]==0
    assert pr["trace_array_difference_total"]==2419 and pr["trace_array_difference_due_to_node_disable_neutralization"] is True and pr["direct_trace_port_mutation_operator_added"] is False
    assert pr["ecological_mutation_incidence_estimated"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    p1=pr["panel_results"]["P1"]; p2=pr["panel_results"]["P2"]
    assert (p1["parent_query_positive"],p1["parent_joint_positive"],p1["query_lineage_child_births"],p1["de_novo_joint_children"],p1["de_novo_joint_parent_count"])==(151,0,604,2,2)
    assert (p2["parent_query_positive"],p2["parent_joint_positive"],p2["query_lineage_child_births"],p2["de_novo_joint_children"],p2["de_novo_joint_parent_count"])==(182,0,728,2,2)
    assert p1["topology_mutated_births"]==p1["feedback_ingress_mutated_births"]==p1["feedback_plasticity_mutated_births"]==3072
    assert p2["topology_mutated_births"]==p2["feedback_ingress_mutated_births"]==p2["feedback_plasticity_mutated_births"]==3072

    sm=_json(summary_path)
    assert sm["summary_sha256"]==pr["result_summary_sha256"] and hashlib.sha256((ROOT/summary_path).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert sm["both_panels_de_novo_joint_nonzero"] is True and sm["total_de_novo_joint_children"]==4 and sm["total_de_novo_joint_parents"]==4
    assert sm["ecological_mutation_incidence_estimated"] is sm["selection_qualification"] is sm["V7_authorized"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="BOTH_FRESH_PANELS_DE_NOVO_GENERIC_ONE_BIRTH_JOINT_NONZERO_OPERATOR_REACHABILITY_SUPPORTED"
    assert ev["findings"]["generic_operator_reachability_supported"] is True and ev["findings"]["ecological_mutation_incidence_estimated"] is False
    assert de["status"]=="GENERIC_ONE_BIRTH_OPERATOR_REACHABILITY_SUPPORTED_ATTRIBUTION_REVIEW_NEXT_NO_SELECTION" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    assert experiments[review]["status"] in {
        "PENDING_ZERO_SIM_DE_NOVO_GENERIC_BIRTH_OPERATOR_ATTRIBUTION_REVIEW",
        "COMPLETE_ZERO_SIM_FOUR_HASH_EXACT_POSITIVES_MULTIPLE_GENERIC_COMPLETION_PATTERNS_NO_MOTIF_ADMISSION",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0430_operator_attribution_finds_multiple_generic_completion_patterns_without_motif_admission() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_SOURCE_RECALL_MATCH_DE_NOVO_GENERIC_BIRTH_OPERATOR_ATTRIBUTION"
    next_id="REVIEW_EXISTING_GENERIC_BIRTH_MUTATION_PROFILES_FOR_FULL_SUPPORT_AFTER_OPERATOR_ATTRIBUTION"
    source="docs/迭代/v0.430_source_recall_match_de_novo_generic_birth_operator_attribution_source-first审查.md"
    attr="studies/d1z_subject_vm_source_recall_match_query_lineage_generic_birth_mutation_supply_v1/posthoc_operator_attribution_summary.json"
    evid="EVID-SUBJECT-NN-SOURCE-RECALL-MATCH-DE-NOVO-GENERIC-BIRTH-OPERATOR-ATTRIBUTION-REVIEW"
    dec="DEC-SUBJECT-NN-SOURCE-RECALL-MATCH-DE-NOVO-GENERIC-BIRTH-OPERATOR-ATTRIBUTION-REVIEW"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert next_id in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_FOUR_HASH_EXACT_POSITIVES_MULTIPLE_GENERIC_COMPLETION_PATTERNS_NO_MOTIF_ADMISSION" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0
    assert pr["formal_positive_descriptor_count"]==pr["hash_verified_replay_count"]==4
    assert pr["new_random_supply_runs"]==pr["mutation_owner_counterfactual_runs"]==0 and pr["mutation_owner_counterfactuals_authorized"] is False
    assert pr["distinct_completion_patterns_observed"]==4 and pr["source_specific_motif_required_by_observation"] is False
    assert pr["trace_projection_mutation_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    data=_json(attr)
    assert data["summary_sha256"]==pr["attribution_summary_sha256"] and hashlib.sha256((ROOT/attr).read_bytes()).hexdigest()==pr["attribution_summary_file_sha256"]
    assert data["formal_positive_count"]==data["hash_verified_replay_count"]==4 and data["new_random_supply_runs"]==data["mutation_owner_counterfactual_runs"]==0
    assert len(data["records"])==4 and all(item["owner_causal_necessity_claimed"] is False for item in data["records"])
    keys={(item["parent_seed"],item["parent_row"],item["child_ordinal"]) for item in data["records"]}
    assert keys=={(164111,6,2),(164119,2,0),(164159,18,1),(164161,21,2)}
    bykey={(item["parent_seed"],item["parent_row"],item["child_ordinal"]):item for item in data["records"]}
    assert bykey[(164119,2,0)]["parent_axis"]["fact_mod"] is False and bykey[(164119,2,0)]["child_axis"]["fact_mod"] is True
    assert bykey[(164159,18,1)]["parent_axis"]["match_readers"]==[] and bykey[(164159,18,1)]["child_axis"]["match_readers"]==[2]
    assert bykey[(164159,18,1)]["key_generic_field_changes"]["node_input_port"][0]=={"index":2,"parent":-1,"child":357}
    assert bykey[(164161,21,2)]["key_generic_field_changes"]["node_output_port"][0]=={"index":9,"parent":-1,"child":6}

    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FOUR_HASH_EXACT_DE_NOVO_POSITIVES_SHOW_MULTIPLE_GENERIC_COMPLETION_PATTERNS_NO_SINGLE_MOTIF_REQUIRED"
    assert ev["findings"]["source_specific_correlated_motif_required"] is False and ev["findings"]["generic_field_composition_supported"] is True and ev["findings"]["owner_causal_necessity_established"] is False
    assert de["status"]=="MULTIPLE_GENERIC_COMPLETION_PATHS_EXIST_REVIEW_EXISTING_FULL_SUPPORT_PROFILES_NEXT_NO_MOTIF_SELECTION" and de["next_p0"]==next_id
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nxt=experiments[next_id]
    assert nxt["status"] in {"PENDING_ZERO_SIM_EXISTING_GENERIC_MUTATION_PROFILE_FULL_SUPPORT_REVIEW","COMPLETE_ZERO_SIM_NO_PREEXISTING_FULL_SUPPORT_PROFILE_EXISTING_RATE_ANCHORS_IDENTIFIED"}
    assert nxt["protocol"]["existing_profiles_only"] is True and nxt["protocol"]["new_mutation_probability_choice_allowed"] is False
    assert nxt["protocol"]["full_support_required_fields"]==["node_input","node_output_or_edge_topology","feedback_ingress","node_modulation","node_or_edge_eligibility"]
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160



def test_v0431_existing_profiles_have_no_preexisting_full_support_and_reuse_rate_anchors() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_EXISTING_GENERIC_BIRTH_MUTATION_PROFILES_FOR_FULL_SUPPORT_AFTER_OPERATOR_ATTRIBUTION"
    nxt="PREREGISTER_GENERIC_FULL_SUPPORT_BIRTH_MUTATION_INTENSITY_ANCHOR_SUPPLY_AUDIT"
    source="docs/迭代/v0.431_existing_generic_birth_mutation_profiles_full_support_source-first审查.md"
    matrix="studies/d1z_subject_vm_source_recall_match_query_lineage_generic_birth_mutation_supply_v1/existing_profile_support_matrix.json"
    evid="EVID-SUBJECT-NN-EXISTING-GENERIC-BIRTH-MUTATION-PROFILE-FULL-SUPPORT-REVIEW"
    dec="DEC-SUBJECT-NN-EXISTING-GENERIC-BIRTH-MUTATION-PROFILE-FULL-SUPPORT-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert nxt in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_NO_PREEXISTING_FULL_SUPPORT_PROFILE_EXISTING_RATE_ANCHORS_IDENTIFIED"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["repository_evolution_config_modules_scanned"]==39
    assert pr["broad_support_candidate_module_count"]==10 and pr["lexical_full_support_counterexample_candidate_count"]==1
    assert pr["indirect_input_capable_base_plus_plasticity_counterexample_found"] is False
    assert pr["pre_v0428_full_support_profile_count"]==0 and pr["v0428_operator_stress_full_support"] is True
    assert (pr["ecological_birth_intensity_anchor"],pr["standing_birth_intensity_anchor"],pr["operator_ceiling_already_tested"])==(0.01,0.75,1.0)
    assert (pr["generic_field_probability_anchor"],pr["eligibility_field_probability_anchor"])==(0.65,0.5)
    assert pr["new_mutation_probability_choice_allowed"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    m=_json(matrix)
    assert m["canonical_sha256"]==pr["support_matrix_sha256"] and hashlib.sha256((ROOT/matrix).read_bytes()).hexdigest()==pr["support_matrix_file_sha256"]
    assert m["pre_v0428_full_support_profile_count"]==0 and m["v0428_stress_full_support"] is True
    assert m["repository_experiment_modules_with_evolution_config_refs_scanned"]==39 and m["broad_support_candidate_module_count"]==10
    assert m["counterexample_search"]["lexical_node_input_feedback_plasticity_candidate_count"]==1 and m["counterexample_search"]["indirect_input_capable_base_plus_plasticity_counterexample_found"] is False
    by={item["id"]:item for item in m["profiles"]}
    assert by["feedback_relation_joint_topology_ingress"]["support"]=={"feedback_ingress":True,"node_input":True,"node_modulation":False,"node_or_edge_eligibility":False,"node_output_or_edge_topology":True}
    assert by["catalytic_f1_ecological"]["birth_probability"]==0.01 and by["catalytic_f1_ecological"]["support"]["node_input"] is False
    assert by["sg46_heritable_attribution_capacity"]["support"]["node_or_edge_eligibility"] is True
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="NO_PRE_V0428_FULL_SUPPORT_PROFILE_GENERIC_OPERATORS_DISTRIBUTED_EXISTING_RATE_ANCHORS_AVAILABLE"
    assert ev["findings"]["new_rate_needed"] is ev["findings"]["source_specific_profile_needed"] is False
    assert de["status"]=="NO_EXISTING_FULL_SUPPORT_PROFILE_PREREG_GENERIC_EXISTING_INTENSITY_ANCHORS_NEXT" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]
    assert nx["status"] in {"PENDING_FRESH_GENERIC_FULL_SUPPORT_INTENSITY_ANCHOR_PREREGISTRATION","PREREGISTRATION_COMPLETE_FRESH_PAIRED_EXISTING_ANCHOR_FULL_SUPPORT_TARGET_FROZEN_EXECUTION_SEPARATE"}
    assert nx["protocol"]["owner_birth_probability_by_profile"]=={"ecological-full-support":0.01,"standing-full-support":0.75}
    assert nx["protocol"]["new_probability_choice_allowed"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160



def test_v0432_generic_full_support_intensity_anchor_prereg_is_frozen_before_fresh_supply() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_GENERIC_FULL_SUPPORT_BIRTH_MUTATION_INTENSITY_ANCHOR_SUPPLY_AUDIT"
    nxt="EXECUTE_GENERIC_FULL_SUPPORT_BIRTH_MUTATION_INTENSITY_ANCHOR_SUPPLY_AUDIT"
    source="docs/迭代/v0.432_generic_full_support_birth_mutation_intensity_anchor_supply预注册.md"
    target="studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/target.json"
    evid="EVID-SUBJECT-NN-GENERIC-FULL-SUPPORT-BIRTH-MUTATION-INTENSITY-ANCHOR-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-GENERIC-FULL-SUPPORT-BIRTH-MUTATION-INTENSITY-ANCHOR-PREREGISTRATION"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert nxt in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_FRESH_PAIRED_EXISTING_ANCHOR_FULL_SUPPORT_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_static_execution_count"]==0
    assert pr["fresh_family"]=="169xxx" and pr["paired_identity_count"]==6144 and pr["fixed_birth_evaluations"]==12288
    assert pr["owner_birth_probability_by_profile"]=={"ecological-full-support":0.01,"standing-full-support":0.75}
    assert (pr["topology_ingress_modulation_field_probability"],pr["eligibility_field_probability"],pr["eligibility_disable_probability"])==(0.65,0.5,0.05)
    assert pr["owner_gate_nesting_required"] is True and pr["phenotype_monotonicity_required"] is False
    assert pr["new_probability_choice_allowed"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    data=_json(target)
    assert data["canonical_sha256"]==pr["target_identity"] and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==pr["target_file_sha256"]
    assert data["paired_identity_count"]==6144 and data["total_fixed_birth_evaluations"]==12288
    assert data["profiles"]["ecological-full-support"]["owner_birth_probability"]==0.01 and data["profiles"]["standing-full-support"]["owner_birth_probability"]==0.75
    assert data["profiles"]["ecological-full-support"]["feedback_plasticity"]["disable_probability"]==0.05
    assert data["paired_contract"]["ecological_owner_gate_subset_of_standing_expected"] is True and data["paired_contract"]["phenotype_or_joint_monotonicity_required"] is False
    assert data["profile_authority"]["new_probability_selected_from_current_outcome"] is False
    import subprocess
    for item in data["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"58eb70e6:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]
    assert pr["result_root_present_at_freeze"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FRESH_169XXX_PAIRED_EXISTING_ANCHOR_FULL_SUPPORT_TARGET_FROZEN_ZERO_EXECUTION"
    assert ev["findings"]["new_probability_selected_from_current_outcome"] is ev["findings"]["phenotype_monotonicity_assumed"] is False
    assert de["status"]=="PAIRED_EXISTING_ANCHOR_FULL_SUPPORT_TARGET_FROZEN_EXECUTION_SEPARATE_NO_SELECTION" and de["next_p0"]==nxt
    nx=experiments[nxt]
    assert nx["status"] in {"PENDING_SINGLE_USE_PAIRED_GENERIC_FULL_SUPPORT_INTENSITY_ANCHOR_STATIC_AUDIT","COMPLETE_ZERO_SIM_ECOLOGICAL_AND_STANDING_JOINT_ZERO_EXISTING_ANCHOR_COMPOSITION_SUPPLY_GAP"} and nx["protocol"]["fixed_birth_evaluations"]==12288
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0433_existing_anchor_full_support_supply_is_zero_joint_without_overturning_operator_ceiling() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_GENERIC_FULL_SUPPORT_BIRTH_MUTATION_INTENSITY_ANCHOR_SUPPLY_AUDIT"
    review="REVIEW_GENERIC_FULL_SUPPORT_INTENSITY_ANCHOR_ZERO_JOINT_COMPOSITION_GAP"
    source="docs/迭代/v0.433_generic_full_support_birth_mutation_intensity_anchor_supply结果.md"
    summary="studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-GENERIC-FULL-SUPPORT-BIRTH-MUTATION-INTENSITY-ANCHOR-SUPPLY-RESULT"
    dec="DEC-SUBJECT-NN-GENERIC-FULL-SUPPORT-BIRTH-MUTATION-INTENSITY-ANCHOR-SUPPLY-RESULT"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert review in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_ECOLOGICAL_AND_STANDING_JOINT_ZERO_EXISTING_ANCHOR_COMPOSITION_SUPPLY_GAP"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_static_execution_count"]==1
    assert pr["source_commit"]=="58eb70e6" and pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["paired_identity_count"]==6144 and pr["fixed_birth_evaluations"]==12288
    assert pr["both_profiles_both_panels_joint_zero"] is True and pr["owner_mutation_nesting_violations"]==0
    assert pr["no_pool_widening_or_replacement"] is pr["operator_ceiling_sufficiency_preserved"] is True
    assert pr["ecological_or_standing_supply_qualification"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    sm=_json(summary)
    assert sm["summary_sha256"]==pr["result_summary_sha256"] and hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert sm["paired_identity_count"]==6144 and sm["fixed_birth_evaluations"]==12288 and sm["both_profiles_both_panels_joint_zero"] is True
    eco=sm["totals"]["ecological-full-support"]; stand=sm["totals"]["standing-full-support"]
    assert (eco["query_lineage_births"],eco["query_loss_children"],eco["child_downstream_positive"],eco["child_joint_positive"])==(1272,0,8,0)
    assert (eco["topology_mutated_births"],eco["feedback_ingress_mutated_births"],eco["feedback_plasticity_mutated_births"])==(60,43,48)
    assert (stand["query_lineage_births"],stand["query_loss_children"],stand["child_downstream_positive"],stand["child_joint_positive"])==(1272,41,11,0)
    assert (stand["topology_mutated_births"],stand["feedback_ingress_mutated_births"],stand["feedback_plasticity_mutated_births"])==(4548,3116,3434)
    assert sm["owner_mutation_nesting_violations"]==0 and sm["operator_ceiling_sufficiency_preserved"] is True and sm["pool_widening"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="BOTH_EXISTING_ANCHOR_PROFILES_ZERO_JOINT_FIXED_FRESH_BUDGET_OPERATOR_CEILING_REACHABILITY_PRESERVED"
    assert ev["findings"]["operator_ceiling_sufficiency_preserved"] is True and ev["findings"]["pool_widening"] is ev["findings"]["selection_qualification"] is False
    assert de["status"]=="EXISTING_ANCHOR_ONE_BIRTH_JOINT_ZERO_COMPOSITION_GAP_REVIEW_NEXT_NO_WIDENING_SELECTION" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nxt=experiments[review]
    assert nxt["status"] in {"PENDING_ZERO_SIM_EXISTING_ANCHOR_ZERO_JOINT_COMPOSITION_GAP_REVIEW","COMPLETE_ZERO_SIM_FORMAL_REPLAY_EXACT_QUERY_LINEAGE_FIELD_COLOCATION_AND_ACCUMULATION_GAP"}
    assert nxt["protocol"]["simulation_runs"]==nxt["protocol"]["simulation_step_calls"]==nxt["protocol"]["fresh_supply_runs"]==0
    assert nxt["protocol"]["frozen_identity_replay_only"] is True and nxt["protocol"]["owner_ablation_authorized"] is nxt["protocol"]["new_probability_choice_allowed"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160



def test_v0434_zero_joint_attribution_identifies_query_lineage_multistep_colocation_gap() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_GENERIC_FULL_SUPPORT_INTENSITY_ANCHOR_ZERO_JOINT_COMPOSITION_GAP"
    nxt="PREREGISTER_FRESH_GENERIC_FULL_SUPPORT_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_ACCUMULATION_AUDIT"
    source="docs/迭代/v0.434_existing_anchor_zero_joint_composition_gap_source-first审查.md"
    attr="studies/d1z_subject_vm_generic_full_support_birth_mutation_intensity_anchor_supply_v1/posthoc_composition_gap_attribution.json"
    evid="EVID-SUBJECT-NN-GENERIC-FULL-SUPPORT-INTENSITY-ANCHOR-ZERO-JOINT-COMPOSITION-GAP-REVIEW"
    dec="DEC-SUBJECT-NN-GENERIC-FULL-SUPPORT-INTENSITY-ANCHOR-ZERO-JOINT-COMPOSITION-GAP-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert nxt in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_FORMAL_REPLAY_EXACT_QUERY_LINEAGE_FIELD_COLOCATION_AND_ACCUMULATION_GAP"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0 and pr["owner_ablation_authorized"] is False
    assert pr["formal_result_replay_exact"] is True and pr["formal_panel_digest_exact_count"]==2
    assert pr["replay_identity_count"]==6144 and pr["replay_birth_evaluation_count"]==12288
    assert pr["downstream_positive_total"]==19 and pr["downstream_positive_from_parent_query"]==0 and pr["downstream_positive_child_query_positive"]==0
    assert pr["query_positive_parent_count"]==318 and pr["standing_query_lineage_births"]==1272 and pr["standing_all_three_owner_mutation_count"]==254
    assert pr["standing_reader_locus_future_missing_fact"]==9 and pr["standing_reader_locus_fact_missing_future"]==2
    assert pr["trace_retarget_mutation_necessity_established"] is False and pr["multistep_accumulation_review_admitted"] is True
    a=_json(attr)
    assert a["summary_sha256"]==pr["attribution_summary_sha256"] and hashlib.sha256((ROOT/attr).read_bytes()).hexdigest()==pr["attribution_file_sha256"]
    assert a["formal_digest_exact_all_panels"] is True
    assert a["findings"]=={"downstream_positive_child_query_positive_all_profiles":0,"downstream_positive_count_all_profiles":19,"downstream_positive_from_parent_query_all_profiles":0,"formal_replay_exact":True}
    assert a["query_positive_parent_axis_combos"]=={"Q1R0L0F0U0D0":256,"Q1R0L0F1U0D0":36,"Q1R1L0F0U0D0":16,"Q1R1L0F1U0D0":2,"Q1R1L1F0U0D0":7,"Q1R1L1F0U1D0":1}
    assert a["standing_query_lineage_all_three_owner_mutation_count"]==254
    assert a["standing_near_miss_reader_locus_future_missing_fact"]==9 and a["standing_near_miss_reader_locus_fact_missing_future"]==2
    assert len(a["standing_query_lineage_near_miss_records"])==11
    flags=a["interpretation_flags"]
    assert flags["all_downstream_positive_children_from_query_negative_parents"] is flags["all_downstream_positive_children_query_negative"] is True
    assert flags["owner_comutation_absence_explains_standing_zero"] is flags["query_loss_alone_explains_standing_zero"] is flags["trace_retarget_mutation_necessity_established"] is False
    assert flags["multi_step_accumulation_review_admitted"] is True
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FORMAL_REPLAY_EXACT_DOWNSTREAM_SUPPLY_SEPARATED_FROM_QUERY_LINEAGE_MULTISTEP_COLOCATION_GAP_IDENTIFIED"
    assert ev["findings"]["query_parent_empty_downstream_axes_count"]==256 and ev["findings"]["standing_TTT_births"]==254
    assert de["status"]=="FIELD_COLOCATION_AND_MULTISTEP_ACCUMULATION_GAP_THREE_GENERATION_NEUTRAL_STANDING_PREREG_NEXT_NO_NEW_OPERATOR" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]
    assert nx["status"] in {"PENDING_FRESH_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_ACCUMULATION_PREREGISTRATION","PREREGISTRATION_COMPLETE_FRESH_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_TARGET_FROZEN_EXECUTION_SEPARATE"}
    assert nx["protocol"]["replacement_generations"]==3 and nx["protocol"]["one_to_one_neutral_replacement"] is nx["protocol"]["standing_profile_reused_exactly"] is True
    assert nx["protocol"]["founder_query_status_used_for_execution"] is nx["protocol"]["new_probability_choice_allowed"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0435_three_generation_neutral_standing_accumulation_target_is_frozen_before_fresh_supply() -> None:
    import hashlib
    import json
    import subprocess
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FRESH_GENERIC_FULL_SUPPORT_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_ACCUMULATION_AUDIT"
    execute="EXECUTE_FRESH_GENERIC_FULL_SUPPORT_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_ACCUMULATION_AUDIT"
    source="docs/迭代/v0.435_generic_full_support_standing_three_generation_neutral_lineage_accumulation预注册.md"
    target="studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/target.json"
    audit="studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/fresh_identity_audit.json"
    evid="EVID-SUBJECT-NN-GENERIC-FULL-SUPPORT-STANDING-THREE-GENERATION-NEUTRAL-LINEAGE-ACCUMULATION-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-GENERIC-FULL-SUPPORT-STANDING-THREE-GENERATION-NEUTRAL-LINEAGE-ACCUMULATION-PREREGISTRATION"
    canonical="fe358515a8667f13e73426ded471eea6f89a2352ad37b640cbd5367ead202a27"
    file_sha="fb73f558284df50af62f0cd8ddd2ee39fd38234ed0e6e5ab862ffda448964874"

    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert execute in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_FRESH_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["formal_static_execution_count"]==0
    assert pr["fresh_family"]=="170xxx" and pr["lineage_count"]==1536 and pr["replacement_generations"]==3 and pr["fixed_births"]==4608
    assert pr["fresh_seeds"]=={"P1":list(range(170101,170133)),"P2":list(range(170133,170165))}
    assert pr["descendant_entity_id_range"]==[170200001,170204608] and pr["descendant_subject_id_range"]==[170300001,170304608]
    assert (pr["standing_owner_birth_probability"],pr["standing_field_probability"],pr["eligibility_probability"],pr["eligibility_disable_probability"])==(0.75,0.65,0.5,0.05)
    assert pr["horizon_selected_from_v0433_or_v0434_outcome"] is pr["near_miss_branching_allowed"] is pr["pool_widening_allowed"] is pr["horizon_extension_allowed"] is False
    assert pr["trace_retarget_mutation_admitted"] is pr["source_specific_mutation_admitted"] is pr["correlated_motif_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"fresh_170xxx_candidate_runtime_calls":0,"formal_static_execution_count":0,"formal_result_root_absent":True}
    data=_json(target)
    assert data["canonical_sha256"]==pr["target_identity"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==pr["target_file_sha256"]==file_sha
    assert data["lineage_count"]==1536 and data["replacement_generations"]==3 and data["total_fixed_births"]==4608
    assert data["standing_profile"]["exact_v0432_config_reuse"] is True and data["standing_profile"]["owner_birth_probability"]==0.75
    assert data["horizon_authority"]=={"replacement_generations":3,"selected_from_v0433_or_v0434_outcome":False,"source":"src/se/experiments/subject_vm_feedback_mixing_standing_variation.py"}
    lc=data["lineage_contract"]
    assert lc["one_child_per_founder_per_generation"] is lc["next_generation_parent_is_previous_generation_only_child"] is lc["all_founder_lineages_execute_all_generations"] is True
    assert lc["founder_query_status_used_for_execution"] is lc["founder_downstream_status_used_for_execution"] is lc["fitness_or_selection_parent_choice"] is lc["world_outcome_used_for_parent_choice"] is False
    assert data["estimands"]["no_pool_widening"] is data["estimands"]["no_horizon_extension"] is data["estimands"]["no_near_miss_branching"] is True
    assert data["selection_qualification"] is data["V7_authorized"] is False
    assert len(data["source_identity"])==pr["source_identity_count"]==20
    for item in data["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"5aa95ead:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]
    ident=_json(audit)
    assert ident["audit_head"]=="b5135523" and ident["selected_parent_family"]=="170xxx"
    assert ident["parent_seed_range"]==[170101,170164] and ident["descendant_identity_count_each"]==4608
    assert ident["fresh_structure_supply_read_during_audit"] is False
    assert pr["result_root_present_at_freeze"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FRESH_170XXX_THREE_GENERATION_NEUTRAL_STANDING_TARGET_FROZEN_ZERO_EXECUTION" and ev["findings"]["fresh_170xxx_structure_supply_read"] is False
    assert de["status"]=="THREE_GENERATION_NEUTRAL_STANDING_TARGET_FROZEN_EXECUTION_SEPARATE_NO_SELECTION" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[execute]
    assert nx["status"] in {"PENDING_SINGLE_USE_FRESH_THREE_GENERATION_NEUTRAL_STANDING_ACCUMULATION_STATIC_AUDIT","COMPLETE_ZERO_SIM_THREE_GENERATION_NEUTRAL_STANDING_FIRST_JOINT_GENERATION2_BOTH_FRESH_PANELS"}
    assert nx["protocol"]["fixed_births"]==4608 and nx["protocol"]["replacement_generations"]==3 and nx["protocol"]["fitness_or_selection_parent_choice"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0436_three_generation_neutral_standing_result_has_generation2_first_joint_in_both_panels() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FRESH_GENERIC_FULL_SUPPORT_STANDING_THREE_GENERATION_NEUTRAL_LINEAGE_ACCUMULATION_AUDIT"
    review="REVIEW_THREE_GENERATION_NEUTRAL_STANDING_FIRST_JOINT_STRUCTURAL_ACCUMULATION_ATTRIBUTION"
    source="docs/迭代/v0.436_generic_full_support_standing_three_generation_neutral_lineage_accumulation结果.md"
    summary="studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-GENERIC-FULL-SUPPORT-STANDING-THREE-GENERATION-NEUTRAL-LINEAGE-ACCUMULATION-RESULT"
    dec="DEC-SUBJECT-NN-GENERIC-FULL-SUPPORT-STANDING-THREE-GENERATION-NEUTRAL-LINEAGE-ACCUMULATION-RESULT"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert review in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_THREE_GENERATION_NEUTRAL_STANDING_FIRST_JOINT_GENERATION2_BOTH_FRESH_PANELS"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_static_execution_count"]==1
    assert pr["source_commit"]=="5aa95ead" and pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["lineage_count"]==1536 and pr["replacement_generations"]==3 and pr["fixed_births"]==4608
    assert pr["founder_counts_total"]=={"eligible_de_novo_founder_lineages":376,"founder_downstream_positive":2,"founder_joint_positive":0,"founder_query_positive":376,"founder_structures":1536}
    assert pr["eligible_first_joint_generation_total"]=={"1":0,"2":2,"3":0,"none":374}
    assert pr["both_fresh_panels_first_joint_at_generation2"] is pr["generation1_joint_zero_both_panels"] is pr["generation2_joint_nonzero_both_panels"] is pr["generation2_joint_retained_generation3_both_panels"] is True
    assert pr["multibirth_structural_accumulation_supply_supported"] is True and pr["generation1_causal_necessity_established"] is False
    assert pr["no_pool_widening_or_horizon_extension"] is True
    assert pr["trace_retarget_mutation_admitted"] is pr["source_specific_mutation_admitted"] is pr["latent_ownership_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    data=_json(summary)
    assert data["summary_sha256"]==pr["result_summary_sha256"] and hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert data["result_canonical_sha256"]==pr["result_canonical_sha256"] and data["result_file_sha256"]==pr["result_file_sha256"]
    assert data["totals"]["eligible_founder_first_joint_generation"]=={"1":0,"2":2,"3":0,"none":374}
    assert data["panels"]["P1"]["eligible_founder_first_joint_generation"]=={"1":0,"2":1,"3":0,"none":203}
    assert data["panels"]["P2"]["eligible_founder_first_joint_generation"]=={"1":0,"2":1,"3":0,"none":171}
    assert data["panels"]["P1"]["identity_structure_digest"]=="491841f20c7352f353b11e94e1529254a1a019c0840fc928102e02f26498d958"
    assert data["panels"]["P2"]["identity_structure_digest"]=="f56abd7ed72a0a28ac359403b241c4824c523f4da5c5c8a44563ea84c57ad57f"
    assert data["panels"]["P1"]["first_joint_descriptors"][0]["first_joint_generation"]==2 and data["panels"]["P1"]["first_joint_descriptors"][0]["founder_seed"]==170115 and data["panels"]["P1"]["first_joint_descriptors"][0]["founder_row"]==1
    assert data["panels"]["P2"]["first_joint_descriptors"][0]["first_joint_generation"]==2 and data["panels"]["P2"]["first_joint_descriptors"][0]["founder_seed"]==170141 and data["panels"]["P2"]["first_joint_descriptors"][0]["founder_row"]==14
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="BOTH_FRESH_PANELS_FIRST_JOINT_AT_GENERATION2_NEUTRAL_MULTIBIRTH_STRUCTURAL_REACHABILITY_SUPPORTED"
    assert ev["findings"]["multibirth_structural_reachability_supported"] is True and ev["findings"]["generation1_causal_necessity_established"] is False
    assert de["status"]=="NEUTRAL_MULTIBIRTH_STRUCTURAL_REACHABILITY_SUPPORTED_ATTRIBUTE_TWO_GEN2_POSITIVES_BEFORE_SELECTION" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[review]
    assert nx["status"] in {"PENDING_ZERO_SIM_TWO_FORMAL_POSITIVE_LINEAGE_STRUCTURAL_ACCUMULATION_ATTRIBUTION","COMPLETE_ZERO_SIM_TWO_FORMAL_POSITIVES_HASH_EXACT_G1_DIRECT_FINAL_CORE_OVERLAP_ZERO_FOUNDER_RESET_COUNTERFACTUAL_NEXT"}
    assert nx["protocol"]["fresh_supply_runs"]==0 and nx["protocol"]["counterfactual_ablation_authorized"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0437_two_positive_attribution_keeps_multibirth_reachability_but_not_serial_necessity() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_THREE_GENERATION_NEUTRAL_STANDING_FIRST_JOINT_STRUCTURAL_ACCUMULATION_ATTRIBUTION"
    nxt="PREREGISTER_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL"
    source="docs/迭代/v0.437_three_generation_neutral_standing_first_joint_structural_accumulation_source-first审查.md"
    attr="studies/d1z_subject_vm_generic_full_support_standing_three_generation_neutral_lineage_accumulation_v1/posthoc_first_joint_structural_attribution.json"
    evid="EVID-SUBJECT-NN-THREE-GENERATION-NEUTRAL-STANDING-FIRST-JOINT-STRUCTURAL-ACCUMULATION-REVIEW"
    dec="DEC-SUBJECT-NN-THREE-GENERATION-NEUTRAL-STANDING-FIRST-JOINT-STRUCTURAL-ACCUMULATION-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert nxt in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_TWO_FORMAL_POSITIVES_HASH_EXACT_G1_DIRECT_FINAL_CORE_OVERLAP_ZERO_FOUNDER_RESET_COUNTERFACTUAL_NEXT"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["formal_positive_lineage_count"]==pr["formal_hash_exact_count"]==2
    assert pr["generation1_direct_final_core_overlap_count"]==0
    assert (pr["P1_generation1_change_count"],pr["P2_generation1_change_count"])==(2,22)
    assert (pr["P1_g1_persisted_into_g2_count"],pr["P2_g1_persisted_into_g2_count"])==(2,21)
    assert pr["generation2_closes_observed_missing_axes_in_both"] is True
    assert pr["serial_accumulation_causal_necessity_established"] is False and pr["additional_birth_opportunity_explanation_remains_open"] is True
    a=_json(attr)
    assert a["summary_sha256"]==pr["attribution_summary_sha256"] and hashlib.sha256((ROOT/attr).read_bytes()).hexdigest()==pr["attribution_file_sha256"]
    assert a["findings"]=={"P1_g1_persisted_unchanged_into_g2":2,"P1_generation1_changes":2,"P2_g1_persisted_unchanged_into_g2":21,"P2_generation1_changes":22,"additional_birth_opportunity_explanation_remains_open":True,"both_formal_lineages_hash_exact":True,"generation1_direct_final_core_overlap_count":0,"generation2_closes_observed_missing_axes_in_both":True,"serial_accumulation_causal_necessity_established":False}
    by={item["panel"]:item for item in a["records"]}
    assert by["P1"]["g1_direct_final_core_overlap_changes"]==[] and by["P2"]["g1_direct_final_core_overlap_changes"]==[]
    assert by["P1"]["g2_axis_closing_changes"]==[{"after":4,"array":"node_output_port","before":-1,"index":[10]},{"after":-0.27576300501823425,"array":"node_output_gate","before":0.0,"index":[10]}]
    assert by["P2"]["g2_axis_closing_changes"]==[{"after":5,"array":"node_output_port","before":-1,"index":[14]},{"after":0.26415368914604187,"array":"node_output_gate","before":0.0,"index":[14]},{"after":0.2669960856437683,"array":"node_modulation_gate","before":0.0,"index":[9]}]
    assert by["P1"]["stage_details"][0]["raw_fact_causal_nodes"]==by["P1"]["stage_details"][1]["raw_fact_causal_nodes"]==[3,10]
    assert by["P2"]["stage_details"][0]["raw_fact_causal_nodes"]==by["P2"]["stage_details"][1]["raw_fact_causal_nodes"]==[9]
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="TWO_FORMAL_POSITIVES_HASH_EXACT_G1_DIRECT_FINAL_CORE_OVERLAP_ZERO_SERIAL_NECESSITY_UNESTABLISHED"
    assert de["status"]=="MULTIBIRTH_REACHABILITY_RETAINED_SERIAL_ACCUMULATION_NECESSITY_UNESTABLISHED_FOUNDER_RESET_COUNTERFACTUAL_NEXT" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]
    assert nx["status"] in {"PENDING_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL_PREREGISTRATION","PREREGISTRATION_COMPLETE_FROZEN_170XXX_G2_INHERITED_VS_FOUNDER_RESET_TARGET_FROZEN_EXECUTION_SEPARATE"}
    assert nx["protocol"]["counterfactual_reset_births"]==nx["protocol"]["lineage_count"]==1536 and nx["protocol"]["eligible_founder_lineage_count"]==376
    assert nx["protocol"]["same_generation2_child_identity_across_inherited_and_reset"] is nx["protocol"]["formal_inherited_arm_reused_not_resampled"] is nx["protocol"]["known_outcome_posthoc_mechanistic_design"] is True
    assert nx["protocol"]["fresh_supply_runs"]==0 and nx["protocol"]["new_prevalence_claim"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0438_generation2_founder_reset_counterfactual_is_frozen_before_execution() -> None:
    import hashlib
    import subprocess
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL"
    execute="EXECUTE_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL"
    source="docs/迭代/v0.438_frozen_170xxx_generation2_inherited_vs_founder_reset_counterfactual预注册.md"
    target="studies/d1z_subject_vm_generic_full_support_standing_generation2_founder_reset_counterfactual_v1/target.json"
    evid="EVID-SUBJECT-NN-FROZEN-170XXX-GENERATION2-INHERITED-VS-FOUNDER-RESET-COUNTERFACTUAL-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-FROZEN-170XXX-GENERATION2-INHERITED-VS-FOUNDER-RESET-COUNTERFACTUAL-PREREGISTRATION"
    canonical="317420cd5a3d750b5fb6c1d1943c97128fd5b09514d78e920fdd78c4498b532a"
    file_sha="5c6e1a1f1d34d90761354edf27411deeb47fad41775179081170f875d1509007"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert execute in experiments
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_FROZEN_170XXX_G2_INHERITED_VS_FOUNDER_RESET_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0 and pr["formal_counterfactual_execution_count"]==0
    assert pr["lineage_count"]==pr["counterfactual_reset_births"]==1536 and pr["eligible_founder_lineage_count"]==376
    assert pr["same_generation2_child_identity_across_inherited_and_reset"] is pr["formal_inherited_arm_reused_not_resampled"] is pr["known_outcome_posthoc_mechanistic_design"] is True
    assert pr["new_prevalence_claim"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["formal_result_canonical_sha256"]=="849bf2e58fa34d9ecffa4a0d7a539630fb850c2913b94adec263698ec414d5e5" and pr["formal_result_file_sha256"]=="8a42de01e644387478127c89e5b7a6c780303c1e9fbdcb500a39e6b77d17fb3e"
    assert pr["prefreeze"]=={"contract_tests_passed":4,"target_verify_passed":True,"fresh_170xxx_candidate_runtime_calls":0,"counterfactual_reset_births_executed":0,"formal_result_root_absent":True}
    data=_json(target)
    assert data["canonical_sha256"]==pr["target_identity"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==pr["target_file_sha256"]==file_sha
    assert data["lineage_count"]==data["counterfactual_reset_births"]==1536 and data["eligible_founder_lineage_count"]==376
    assert data["formal_inherited_result"]["canonical_sha256"]==pr["formal_result_canonical_sha256"] and data["formal_inherited_result"]["file_sha256"]==pr["formal_result_file_sha256"]
    assert data["arm_contract"]["same_generation2_entity_subject_identity"] is data["arm_contract"]["same_generation2_owner_random_key_expected"] is data["arm_contract"]["all_1536_reset_births_execute_regardless_of_known_outcome"] is True
    assert data["primary_estimand"]["new_prevalence_claim"] is False
    assert data["execution_contract"]["result_root_absent_at_freeze"] is data["execution_contract"]["no_pool_widening"] is data["execution_contract"]["no_horizon_extension"] is True
    assert data["selection_qualification"] is data["V7_authorized"] is data["trace_retarget_mutation_admitted"] is data["source_specific_mutation_admitted"] is data["latent_ownership_admitted"] is False
    assert len(data["source_identity"])==pr["source_identity_count"]==16
    for item in data["source_identity"]:
        frozen=subprocess.check_output(["git","show",f"a69980e1:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==item["sha256"]
    assert pr["result_root_present_at_freeze"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FROZEN_170XXX_G2_INHERITED_VS_FOUNDER_RESET_TARGET_FROZEN_ZERO_COUNTERFACTUAL_EXECUTION"
    assert ev["findings"]["historical_mechanical_owner_gate_match_passed"] is True and ev["findings"]["fresh_170xxx_runtime_calls_prefreeze"]==0
    assert de["status"]=="FOUNDER_RESET_G2_COUNTERFACTUAL_TARGET_FROZEN_EXECUTION_SEPARATE_NO_SELECTION" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[execute]
    assert nx["status"] in {"PENDING_SINGLE_USE_FROZEN_170XXX_G2_FOUNDER_RESET_COUNTERFACTUAL","COMPLETE_EXECUTION_INVALID_COUNTERFACTUAL_PARENT_IDENTITY_CHANGED_MUTATION_RNG_NOT_IDENTIFIABLE"}
    assert nx["protocol"]["counterfactual_reset_births"]==1536 and nx["protocol"]["formal_inherited_arm_resampled"] is False
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160


def test_v0439_founder_reset_counterfactual_is_invalid_when_parent_identity_changes_rng() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FROZEN_170XXX_GENERATION2_INHERITED_VS_FOUNDER_RESET_COUNTERFACTUAL"
    nxt="PREREGISTER_FROZEN_170XXX_GENERATION2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL"
    source="docs/迭代/v0.439_generation2_founder_reset_counterfactual_not_identifiable结果.md"
    summary="studies/d1z_subject_vm_generic_full_support_standing_generation2_founder_reset_counterfactual_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-GENERATION2-FOUNDER-RESET-COUNTERFACTUAL-NOT-IDENTIFIABLE"
    dec="DEC-SUBJECT-NN-GENERATION2-FOUNDER-RESET-COUNTERFACTUAL-NOT-IDENTIFIABLE"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["next_experiment_ids"]==[nxt] and pr["next_p0"]==nxt
    assert x["status"]=="COMPLETE_EXECUTION_INVALID_COUNTERFACTUAL_PARENT_IDENTITY_CHANGED_MUTATION_RNG_NOT_IDENTIFIABLE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_counterfactual_execution_count"]==1
    assert pr["source_commit"]=="a69980e1" and pr["preexecution_target_exact"] is pr["preexecution_formal_result_exact"] is pr["preexecution_result_root_absent"] is True
    assert pr["owner_gate_match_violations_total"]==2060 and pr["owner_gate_comparisons"]==4608
    assert (pr["P1_owner_gate_match_violations"],pr["P2_owner_gate_match_violations"])==(1029,1031)
    assert pr["raw_formal_inherited_joint_reset_nonjoint"]==2 and pr["raw_reset_joint_count"]==0
    assert pr["same_mutation_randomness_assumption_satisfied"] is pr["scientific_counterfactual_identifiable"] is pr["generation1_necessity_established"] is False
    assert pr["invalidity_source"]=="lifecycle._identity_seed includes parent_entity_id"
    data=_json(summary)
    assert data["summary_sha256"]==pr["result_summary_sha256"] and hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert data["totals"]=={"eligible_founder_lineages":376,"formal_inherited_joint_reset_nonjoint":2,"owner_gate_comparisons":4608,"owner_gate_match_violations":2060,"reset_joint_count":0}
    assert data["contract_violation"]["scientific_counterfactual_identifiable"] is False and data["formal_positive_interpretation_authorized"] is data["generation1_necessity_established"] is False
    lifecycle=(ROOT/"src/se/subject_vm/lifecycle.py").read_text(encoding="utf-8")
    assert "parent_entity_id: int" in lifecycle and "^ _mix64(int(child_entity_id))" in lifecycle
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="EXECUTION_COMPLETE_BUT_PARENT_IDENTITY_CHANGED_MUTATION_RNG_COUNTERFACTUAL_NOT_IDENTIFIABLE" and ev["findings"]["scientific_counterfactual_identifiable"] is False
    assert de["status"]=="REJECT_COUNTERFACTUAL_INFERENCE_REPAIR_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_NEXT" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]
    assert nx["status"] in {
        "PENDING_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL_PREREGISTRATION",
        "PREREGISTRATION_COMPLETE_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_TARGET_FROZEN_EXECUTION_SEPARATE",
    }
    assert nx["protocol"]["lineage_count"]==nx["protocol"]["counterfactual_reset_births"]==1536 and nx["protocol"]["eligible_founder_lineage_count"]==376
    assert nx["protocol"]["founder_structural_arrays_restored"] is nx["protocol"]["formal_generation1_parent_identity_preserved"] is nx["protocol"]["formal_generation2_child_identity_preserved"] is nx["protocol"]["identity_seed_equality_required_all_lineages"] is True
    assert nx["protocol"]["fresh_random_supply_runs"]==0 and nx["protocol"]["formal_inherited_arm_resampled"] is nx["protocol"]["new_prevalence_claim"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_G2_COUNTERFACTUAL_INVALID_PARENT_IDENTITY_RNG_REPAIR_NEXT",
        "ACTIVE_G2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_PREREG_FROZEN_EXECUTION_NEXT",
        "ACTIVE_STANDING_REPEATED_MUTATION_OPPORTUNITY_SUPPORTED_SELECTION_GATE_REVIEW_NEXT",
        "ACTIVE_STANDING_BOOTSTRAP_REACHABLE_ECOLOGICAL_SUPPLY_UNQUALIFIED_SELECTION_HOLD",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_PREREG_FROZEN_EXECUTION_NEXT",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT",
        "ACTIVE_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_GENERIC_SUPPORT_GAP_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
            "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
            "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
            "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
            "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.439" in status and "2060/4608" in status and "0.270.0" in status


def test_v0440_parent_identity_preserved_structural_reset_target_is_frozen_before_execution() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FROZEN_170XXX_GENERATION2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL"
    execute="EXECUTE_FROZEN_170XXX_GENERATION2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL"
    source="docs/迭代/v0.440_generation2_parent_identity_preserved_structural_reset_counterfactual预注册.md"
    target="studies/d1z_subject_vm_generic_full_support_standing_generation2_parent_identity_preserved_structural_reset_counterfactual_v1/target.json"
    evid="EVID-SUBJECT-NN-GENERATION2-PARENT-IDENTITY-PRESERVED-STRUCTURAL-RESET-COUNTERFACTUAL-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-GENERATION2-PARENT-IDENTITY-PRESERVED-STRUCTURAL-RESET-COUNTERFACTUAL-PREREGISTRATION"
    canonical="a7df64bfc5aacc31fd82e26299c5a8349dab7e1d3df6348a925dbbc07f84c3cb"
    file_sha="2a8b2a94a13ff3186d8537aabfedd75a47a3c661f93e9b39c15736d9856d0d9e"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["next_experiment_ids"]==[execute]
    assert x["status"]=="PREREGISTRATION_COMPLETE_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_random_supply_runs"]==pr["formal_counterfactual_execution_count"]==0
    assert pr["lineage_count"]==pr["counterfactual_reset_births"]==1536 and pr["eligible_founder_lineage_count"]==376
    assert pr["founder_structural_arrays_restored"] is pr["formal_generation1_parent_identity_preserved"] is pr["formal_generation2_child_identity_preserved"] is pr["identity_seed_equality_required_all_lineages"] is True
    assert pr["formal_inherited_arm_resampled"] is False and pr["formal_v0436_result_exact"] is pr["invalid_v0438_result_provenance_exact"] is True
    assert pr["prefreeze"]=={"contract_tests_passed":4,"target_verify_passed":True,"repaired_170xxx_counterfactual_births":0,"formal_result_root_absent":True}
    data=_json(target)
    assert data["canonical_sha256"]==pr["target_identity"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==pr["target_file_sha256"]==file_sha
    assert len(data["source_identity"])==pr["source_identity_count"]==15
    assert data["intervention_contract"]["identity_seed_equality_required_all_lineages"] is True
    assert data["intervention_contract"]["dynamic_or_learned_state_carried_between_static_generations"] is False
    assert data["execution_contract"]["fresh_random_supply_runs"]==0 and data["primary_estimand"]["new_prevalence_claim"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_TARGET_FROZEN_ZERO_EXECUTION" and ev["findings"]["repaired_counterfactual_executed"] is False
    assert de["status"]=="IDENTITY_PRESERVED_STRUCTURAL_RESET_TARGET_FROZEN_EXECUTION_SEPARATE_NO_SELECTION" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[execute]
    assert nx["status"] in {
        "PENDING_SINGLE_USE_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL",
        "COMPLETE_IDENTITY_SEED_EXACT_ALL_FORMAL_POSITIVES_SURVIVE_STRUCTURAL_RESET_G1_STRUCTURAL_NECESSITY_REFUTED",
    }
    assert nx["protocol"]["counterfactual_reset_births"]==1536
    if nx["status"]=="PENDING_SINGLE_USE_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL":
        assert nx["protocol"]["identity_seed_match_required"]==1536
    else:
        assert nx["protocol"]["identity_seed_match_count"]==1536 and nx["protocol"]["identity_seed_match_violations"]==0
    assert nx["protocol"]["formal_inherited_arm_resampled"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_G2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_PREREG_FROZEN_EXECUTION_NEXT",
        "ACTIVE_STANDING_REPEATED_MUTATION_OPPORTUNITY_SUPPORTED_SELECTION_GATE_REVIEW_NEXT",
        "ACTIVE_STANDING_BOOTSTRAP_REACHABLE_ECOLOGICAL_SUPPLY_UNQUALIFIED_SELECTION_HOLD",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_PREREG_FROZEN_EXECUTION_NEXT",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT",
        "ACTIVE_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_GENERIC_SUPPORT_GAP_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
            "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
            "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
            "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
            "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.440" in status and "1536/1536" in status and "2060/4608" in status and "FPLA" in status


def test_v0441_identity_preserved_reset_refutes_g1_structural_necessity_for_both_formal_positives() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FROZEN_170XXX_GENERATION2_PARENT_IDENTITY_PRESERVED_STRUCTURAL_RESET_COUNTERFACTUAL"
    review="REVIEW_STANDING_GENERIC_MUTATION_OPPORTUNITY_SUPPLY_AND_SELECTION_GATE_AFTER_IDENTITY_PRESERVED_RESET"
    source="docs/迭代/v0.441_generation2_parent_identity_preserved_structural_reset_counterfactual结果.md"
    summary="studies/d1z_subject_vm_generic_full_support_standing_generation2_parent_identity_preserved_structural_reset_counterfactual_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-GENERATION2-PARENT-IDENTITY-PRESERVED-STRUCTURAL-RESET-COUNTERFACTUAL-RESULT"
    dec="DEC-SUBJECT-NN-GENERATION2-PARENT-IDENTITY-PRESERVED-STRUCTURAL-RESET-COUNTERFACTUAL-RESULT"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["next_experiment_ids"]==[review] and pr["next_p0"]==review
    assert x["status"]=="COMPLETE_IDENTITY_SEED_EXACT_ALL_FORMAL_POSITIVES_SURVIVE_STRUCTURAL_RESET_G1_STRUCTURAL_NECESSITY_REFUTED"
    assert pr["source_commit"]=="be1676f6" and pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_counterfactual_execution_count"]==1
    assert pr["lineage_count"]==pr["counterfactual_reset_births"]==pr["identity_seed_match_count"]==1536 and pr["identity_seed_match_violations"]==0
    assert pr["eligible_founder_lineage_count"]==376
    assert pr["eligible_transitions"]=={"inherited_joint_reset_joint":2,"inherited_joint_reset_nonjoint":0,"inherited_nonjoint_reset_joint":0,"inherited_nonjoint_reset_nonjoint":374}
    assert pr["all_lineage_transitions"]=={"inherited_joint_reset_joint":2,"inherited_joint_reset_nonjoint":0,"inherited_nonjoint_reset_joint":0,"inherited_nonjoint_reset_nonjoint":1534}
    assert pr["formal_inherited_joint_count"]==pr["formal_inherited_joint_reset_joint_count"]==pr["formal_positive_structural_hash_changed_under_reset_count"]==2
    assert pr["formal_inherited_joint_reset_nonjoint_count"]==pr["generation1_structural_necessity_supported_count"]==pr["binary_joint_outcome_changed_by_structural_reset_count"]==0
    assert pr["generation1_structural_necessity_refuted_count"]==2 and pr["serial_structural_accumulation_required_for_formal_generation2_positives"] is False and pr["repeated_identity_conditioned_mutation_opportunity_supported"] is True
    data=_json(summary)
    assert data["summary_sha256"]==pr["result_summary_sha256"] and hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert data["identity_seed_match_count"]==1536 and data["identity_seed_match_violations"]==0
    assert data["generation1_structural_necessity_refuted_count"]==2 and data["generation1_structural_necessity_supported_count"]==0
    assert data["interpretation"]["generation2_identity_conditioned_mutation_opportunity_sufficient_for_formal_positives_from_founder_structure"] is True
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="IDENTITY_SEED_EXACT_1536_FORMAL_POSITIVES_RESET_POSITIVE_G1_STRUCTURAL_NECESSITY_REFUTED" and ev["findings"]["selection_qualification"] is False
    assert de["status"]=="G1_STRUCTURAL_NECESSITY_REFUTED_REPEATED_MUTATION_OPPORTUNITY_SUPPORTED_SELECTION_GATE_REVIEW_NEXT" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[review]
    assert nx["status"] in {
        "PENDING_ZERO_SIM_STANDING_VS_ECOLOGICAL_REPRODUCTION_SELECTION_GATE_REVIEW",
        "COMPLETE_ZERO_SIM_STANDING_BOOTSTRAP_NOT_ECOLOGICAL_REPRODUCTION_ECOLOGICAL_SUPPLY_GATE_NEXT_SELECTION_HOLD",
    }
    assert nx["protocol"]["standing_owner_birth_probability"]==0.75 and nx["protocol"]["ecological_owner_birth_probability"]==0.01
    assert nx["protocol"]["ordinary_reproduction_incidence_qualified"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_STANDING_REPEATED_MUTATION_OPPORTUNITY_SUPPORTED_SELECTION_GATE_REVIEW_NEXT",
        "ACTIVE_STANDING_BOOTSTRAP_REACHABLE_ECOLOGICAL_SUPPLY_UNQUALIFIED_SELECTION_HOLD",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_PREREG_FROZEN_EXECUTION_NEXT",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT",
        "ACTIVE_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_GENERIC_SUPPORT_GAP_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
            "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
            "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
            "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
            "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.441" in status and "1536/1536" in status and "0/2" in status and "2060/4608" in status and "FPLA" in status


def test_v0442_selection_gate_separates_standing_bootstrap_from_ecological_supply() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_STANDING_GENERIC_MUTATION_OPPORTUNITY_SUPPLY_AND_SELECTION_GATE_AFTER_IDENTITY_PRESERVED_RESET"
    nxt="PREREGISTER_FRESH_GENERIC_FULL_SUPPORT_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_AUDIT"
    source="docs/迭代/v0.442_standing_mutation_opportunity_supply_selection_gate_source-first审查.md"
    audit="studies/d1z_subject_vm_generic_full_support_standing_generation2_parent_identity_preserved_structural_reset_counterfactual_v1/posthoc_selection_gate_source_audit.json"
    evid="EVID-SUBJECT-NN-STANDING-MUTATION-OPPORTUNITY-SUPPLY-SELECTION-GATE-REVIEW"
    dec="DEC-SUBJECT-NN-STANDING-MUTATION-OPPORTUNITY-SUPPLY-SELECTION-GATE-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["next_experiment_ids"]==[nxt] and pr["next_p0"]==nxt
    assert x["status"]=="COMPLETE_ZERO_SIM_STANDING_BOOTSTRAP_NOT_ECOLOGICAL_REPRODUCTION_ECOLOGICAL_SUPPLY_GATE_NEXT_SELECTION_HOLD"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0 and pr["source_first_only"] is True
    assert (pr["standing_owner_birth_probability"],pr["ecological_owner_birth_probability"],pr["standing_field_probability"],pr["ecological_field_probability"])==(0.75,0.01,0.65,0.65)
    assert pr["standing_and_ecological_timescales_separated"] is pr["runtime_birth_owner_exists"] is pr["selection_substrate_exists"] is True
    assert pr["new_selection_owner_required"] is False
    assert (pr["v0433_ecological_one_births"],pr["v0433_ecological_query_lineage_births"],pr["v0433_ecological_joint"])==(6144,1272,0)
    assert pr["v0441_standing_formal_positive_count"]==2 and pr["v0441_fresh_prevalence_estimate_created"] is False
    assert pr["ordinary_ecological_repeated_birth_joint_supply_qualified"] is pr["standing_supply_can_directly_qualify_selection"] is pr["selection_preregistration_admitted_now"] is False
    assert pr["next_ecological_supply_budget_selected"] is pr["budget_may_use_v0441_positive_rate"] is False
    assert pr["selection_qualification"] is pr["V7_authorized"] is False
    a=_json(audit)
    assert a["summary_sha256"]==pr["source_audit_sha256"]=="bcdbdf40f22674aebdd4d82ac14f8556af31b9ed6c16dc191e870b1343d32a8a"
    assert hashlib.sha256((ROOT/audit).read_bytes()).hexdigest()==pr["source_audit_file_sha256"]=="2c3eb112ce1269c743ac7bcb07d24cb120a41722a5b05f658558e581e32076a6"
    assert a["f1_mutation_authority"]["formal_world_profile"]=="ecological" and a["gate_verdict"]["standing_075_is_ordinary_ecological_mutation_incidence"] is False
    assert a["gate_verdict"]["selection_substrate_missing"] is a["gate_verdict"]["selection_preregistration_admitted_now"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="STANDING_075_BOOTSTRAP_ONLY_ECOLOGICAL_001_ORDINARY_SUPPLY_UNQUALIFIED_SELECTION_SUBSTRATE_PRESENT"
    assert de["status"]=="SELECTION_HOLD_STANDING_IS_BOOTSTRAP_FRESH_ECOLOGICAL_REPEATED_BIRTH_SUPPLY_PREREG_NEXT" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]
    assert nx["status"] in {
        "PENDING_FRESH_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_PREREGISTRATION",
        "PREREGISTRATION_COMPLETE_FRESH_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_TARGET_FROZEN_EXECUTION_SEPARATE",
    }
    assert nx["protocol"]["ecological_owner_birth_probability"]==0.01 and nx["protocol"]["repeated_birth_required"] is True
    assert nx["protocol"]["budget_selected_from_v0441_positive_rate"] is nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_STANDING_BOOTSTRAP_REACHABLE_ECOLOGICAL_SUPPLY_UNQUALIFIED_SELECTION_HOLD",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_PREREG_FROZEN_EXECUTION_NEXT",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT",
        "ACTIVE_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_GENERIC_SUPPORT_GAP_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
            "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
            "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
            "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
            "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.442" in status and "6144" in status and "1536/1536" in status and "0/2" in status and "2060/4608" in status and "FPLA" in status



def test_v0443_ecological_repeated_birth_neutral_supply_target_is_frozen_before_fresh_read() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FRESH_GENERIC_FULL_SUPPORT_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_AUDIT"
    execute="EXECUTE_FRESH_GENERIC_FULL_SUPPORT_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_AUDIT"
    source="docs/迭代/v0.443_generic_full_support_ecological_repeated_birth_neutral_supply预注册.md"
    target="studies/d1z_subject_vm_generic_full_support_ecological_repeated_birth_neutral_supply_v1/target.json"
    evid="EVID-SUBJECT-NN-GENERIC-FULL-SUPPORT-ECOLOGICAL-REPEATED-BIRTH-NEUTRAL-SUPPLY-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-GENERIC-FULL-SUPPORT-ECOLOGICAL-REPEATED-BIRTH-NEUTRAL-SUPPLY-PREREGISTRATION"
    canonical="c2b352d87426098d1389554bca541a01065f182fed71f2f6bab89fe0a0598f92"
    file_sha="b910985180bd24ae27893e407c70de9483a7d63cacbd45f3294d9a77526ce512"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["next_experiment_ids"]==[execute] and pr["next_p0"]==execute
    assert x["status"]=="PREREGISTRATION_COMPLETE_FRESH_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["fresh_parent_family"]=="174xxx" and pr["fresh_parent_seed_range"]==[174101,174164]
    assert pr["fresh_founder_count"]==1536 and pr["trajectories_per_founder"]==4 and pr["trajectory_count"]==6144
    assert pr["replacement_generations"]==3 and pr["total_fixed_births"]==18432
    assert pr["ecological_owner_birth_probability"]==0.01 and pr["ecological_field_probability"]==0.65
    assert pr["budget_selected_from_v0441_positive_rate"] is pr["budget_selected_from_fresh_ecological_outcome"] is False
    assert pr["fitness_or_selection_parent_choice"] is False and pr["all_trajectories_execute_all_generations"] is True
    assert pr["prefreeze"]=={"contract_tests_passed":4,"target_verify_passed":True,"fresh_174xxx_supply_reads":0,"formal_result_root_absent":True}
    data=_json(target)
    assert data["canonical_sha256"]==pr["target_identity"]==canonical
    assert hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==pr["target_file_sha256"]==file_sha
    assert len(data["source_identity"])==pr["source_identity_count"]==17
    assert data["fresh_identity_audit"]["selected_parent_family"]=="174xxx"
    assert data["fresh_identity_audit"]["parent_git_exact_token_hits"]==data["fresh_identity_audit"]["parent_external_exact_token_hits"]==0
    assert data["fresh_identity_audit"]["descendant_entity_git_exact_token_hits"]==data["fresh_identity_audit"]["descendant_entity_external_exact_token_hits"]==0
    assert data["fresh_identity_audit"]["descendant_subject_git_exact_token_hits"]==data["fresh_identity_audit"]["descendant_subject_external_exact_token_hits"]==0
    assert data["fresh_identity_audit"]["fresh_structure_supply_read_during_audit"] is data["fresh_identity_audit"]["fresh_descendant_mutation_supply_read_during_audit"] is False
    assert data["budget_authority"]["trajectory_count"]==6144 and data["budget_authority"]["replacement_generations"]==3
    assert data["budget_authority"]["selected_from_v0441_positive_rate"] is data["budget_authority"]["selected_from_fresh_ecological_outcome"] is False
    assert data["execution_contract"]["fixed_births"]==18432 and data["execution_contract"]["fresh_supply_runs_before_clean_prereg_commit"]==0
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FRESH_174XXX_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_TARGET_FROZEN_ZERO_FRESH_SUPPLY_READ"
    assert ev["findings"]["target_frozen_before_fresh_supply_read"] is True and ev["findings"]["selection_qualification"] is False
    assert de["status"]=="ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_TARGET_FROZEN_EXECUTION_SEPARATE_SELECTION_HOLD" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[execute]
    assert nx["status"] in {
        "PENDING_SINGLE_USE_FRESH_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_EXECUTION",
        "COMPLETE_FIXED_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_ECOLOGICAL_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT",
    }
    assert nx["protocol"]["fixed_births"]==18432
    assert nx["protocol"]["formal_supply_execution_count"] in {0,1}
    assert nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_PREREG_FROZEN_EXECUTION_NEXT",
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT",
        "ACTIVE_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_GENERIC_SUPPORT_GAP_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
            "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
            "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
            "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
            "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.443" in status and "18432" in status and "174101..174164" in status and "0.270.0" in status and "FPLA" in status



def test_v0444_ecological_repeated_birth_zero_joint_is_second_fixed_ecological_negative() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FRESH_GENERIC_FULL_SUPPORT_ECOLOGICAL_REPEATED_BIRTH_NEUTRAL_SUPPLY_AUDIT"
    nxt="REVIEW_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_OWNER_COMPOSITION_SUPPLY_SOURCE_FIRST"
    source="docs/迭代/v0.444_generic_full_support_ecological_repeated_birth_neutral_supply结果.md"
    summary="studies/d1z_subject_vm_generic_full_support_ecological_repeated_birth_neutral_supply_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-GENERIC-FULL-SUPPORT-ECOLOGICAL-REPEATED-BIRTH-NEUTRAL-SUPPLY-RESULT"
    dec="DEC-SUBJECT-NN-GENERIC-FULL-SUPPORT-ECOLOGICAL-REPEATED-BIRTH-NEUTRAL-SUPPLY-RESULT"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["next_experiment_ids"]==[nxt] and pr["next_p0"]==nxt
    assert x["status"]=="COMPLETE_FIXED_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_ECOLOGICAL_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT"
    assert pr["source_commit"]=="1e9f6c1b" and pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_supply_execution_count"]==1
    assert pr["fresh_founder_count"]==1536 and pr["trajectory_count"]==6144 and pr["replacement_generations"]==3 and pr["fixed_births"]==18432
    assert pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_git_clean"] is pr["preexecution_result_root_absent"] is True
    assert pr["all_trajectories_executed"] is True and pr["fitness_or_selection_parent_choice"] is False
    assert pr["founder_counts"]=={"founder_structures":1536,"founder_query_positive":331,"founder_downstream_positive":1,"founder_joint_positive":0}
    assert pr["first_joint_generation"]=={"1":0,"2":0,"3":0,"none":6144}
    assert pr["eligible_founder_trajectories"]==1324 and pr["eligible_founder_trajectory_joint"]==0
    assert pr["owner_mutation_totals"]=={"topology_mutated_births":176,"feedback_ingress_mutated_births":127,"feedback_plasticity_mutated_births":120,"all_three_owner_mutated_births":0}
    assert pr["joint_supply_observed"] is pr["ordinary_ecological_repeated_birth_joint_supply_qualified"] is False
    assert pr["second_fixed_ecological_joint_negative_after_v0433_one_birth_zero"] is True
    assert pr["pool_widening"] is pr["horizon_extension"] is pr["generation4_authorized"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    data=_json(summary)
    assert data["summary_sha256"]==pr["result_summary_sha256"]=="29579c2ccc46f0f8e48304a72ad03d6e5ceeafeded5f9cedd95bb7fd7fcee22c"
    assert hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]=="774b9e8462d743e313ee50c505f88e3d403ab187fd797c752c0e2210d3ffdf51"
    assert data["result_canonical_sha256"]==pr["result_canonical_sha256"]=="c2184a7c75525d453aa4b83e4fae1d5594cf44756c972ea408cc8caf0ba9de74"
    assert data["result_file_sha256"]==pr["result_file_sha256"]=="953f20dc43af9aa0c4924087bbef89daed447fb749da86448061bd337dada085"
    assert data["generation_counts"]["1"]["joint_positive"]==data["generation_counts"]["2"]["joint_positive"]==data["generation_counts"]["3"]["joint_positive"]==0
    assert data["interpretation"]["mutation_activity_present"] is True and data["interpretation"]["all_three_owner_same_birth_mutation_observed"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FRESH_ECOLOGICAL_18432_BIRTHS_COMPLETE_ZERO_JOINT_MUTATION_ACTIVE_SECOND_ECOLOGICAL_NEGATIVE"
    assert ev["findings"]["second_fixed_ecological_joint_negative"] is True and ev["findings"]["selection_qualification"] is False
    assert de["status"]=="SECOND_ECOLOGICAL_ZERO_JOINT_NO_RESCUE_SOURCE_FIRST_OWNER_COMPOSITION_REVIEW_NEXT_SELECTION_HOLD" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]
    assert nx["status"] in {
        "PENDING_ZERO_SIM_ECOLOGICAL_ZERO_JOINT_OWNER_COMPOSITION_SUPPLY_REVIEW",
        "COMPLETE_ZERO_SIM_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_PROFILE_NOT_FULL_SUPPORT_CARRIER_PRESERVING_PROFILE_NEXT",
    }
    assert nx["protocol"]["simulation_runs"]==nx["protocol"]["simulation_step_calls"]==0
    assert nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_SECOND_NEGATIVE_OWNER_COMPOSITION_REVIEW_NEXT",
        "ACTIVE_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_GENERIC_SUPPORT_GAP_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
            "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
            "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
            "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
            "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.444" in status and "18432" in status and "176/127/120" in status and "0.270.0" in status and "FPLA" in status



def test_v0445_ecological_owner_composition_review_routes_to_carrier_preserving_generic_support() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_ECOLOGICAL_REPEATED_BIRTH_ZERO_JOINT_OWNER_COMPOSITION_SUPPLY_SOURCE_FIRST"
    nxt="PREREGISTER_CARRIER_PRESERVING_GENERIC_FULL_SUPPORT_SELECTION_BOOTSTRAP_SUPPLY_AUDIT"
    source="docs/迭代/v0.445_ecological_zero_joint_owner_composition_selection_profile_source-first审查.md"
    audit="studies/d1z_subject_vm_generic_full_support_ecological_repeated_birth_neutral_supply_v1/posthoc_owner_composition_selection_profile_audit.json"
    evid="EVID-SUBJECT-NN-ECOLOGICAL-ZERO-JOINT-OWNER-COMPOSITION-SELECTION-PROFILE-REVIEW"
    dec="DEC-SUBJECT-NN-ECOLOGICAL-ZERO-JOINT-OWNER-COMPOSITION-SELECTION-PROFILE-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x_next=experiments[rid]["next_experiment_ids"]
    assert x_next==[nxt]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_PROFILE_NOT_FULL_SUPPORT_CARRIER_PRESERVING_PROFILE_NEXT"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0 and pr["source_commit"]=="2c384c85"
    assert pr["posthoc_audit_sha256"]=="f0aec1953a581180e144c18d3a14755bf8edc828687a468857437d5567feac59"
    assert hashlib.sha256((ROOT/audit).read_bytes()).hexdigest()==pr["posthoc_audit_file_sha256"]=="8402130e08364f36837931be0cbbf94bffe9f955d463266e29ea118dc8aa7ee4"
    assert pr["v0444_all_birth_gate_multi_owner_at_least_two"]==8 and pr["v0444_all_birth_actual_multi_owner_at_least_two"]==3
    assert pr["v0444_all_trajectory_gate_two_owner"]==17 and pr["v0444_all_trajectory_gate_three_owner"]==0
    assert pr["eligible_trajectories"]==1324 and (pr["eligible_gate_zero_owner"],pr["eligible_gate_one_owner"],pr["eligible_gate_two_owner"],pr["eligible_gate_three_owner"])==(1195,125,4,0)
    assert pr["eligible_actual_two_owner"]==2 and pr["eligible_actual_three_owner"]==pr["eligible_topology_plus_ingress_gate_exposure"]==0
    assert pr["eligible_final_all_downstream_axes_empty"]==1012 and pr["eligible_final_reader_locus_future_missing_fact"]==10
    assert pr["de_novo_downstream_from_founder_downstream_negative"]==[0,0,0]
    assert pr["v0431_pre_v0428_full_support_profile_count"]==0 and pr["f1_old_profile_pre_v0428_full_support"] is False
    assert pr["f1_missing_required_generic_support_classes"]==["node_input","node_modulation"]
    assert pr["correlated_owner_mutation_admitted"] is pr["rate_tuning_authorized"] is pr["pool_widening_authorized"] is pr["generation4_authorized"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    a=_json(audit)
    assert a["summary_sha256"]==pr["posthoc_audit_sha256"] and a["replay_integrity"]["all_exact"] is True
    assert a["verdict"]["eligible_trajectories_with_two_or_more_gate_owner_families"]==4
    assert a["verdict"]["eligible_trajectories_with_topology_and_ingress_gate_exposure"]==0
    assert a["verdict"]["near_miss_count_reader_locus_future_missing_fact"]==10
    assert a["v0431_pre_v0428_existing_full_support_profile_count"]==0 and a["verdict"]["old_f1_selection_mutation_envelope_is_full_support_for_known_completion_patterns"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="ECOLOGICAL_MULTI_OWNER_EXPOSURE_SPARSE_OLD_F1_MISSING_GENERIC_INPUT_MODULATION_SUPPORT" and ev["findings"]["selection_qualification"] is False
    assert de["status"]=="NO_ECOLOGICAL_RESCUE_RESTORE_PREIDENTIFIED_GENERIC_SUPPORT_CLASSES_IN_CARRIER_PRESERVING_BOOTSTRAP_NEXT" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]; npr=nx["protocol"]
    assert nx["status"] in {
        "PENDING_CARRIER_PRESERVING_GENERIC_FULL_SUPPORT_SELECTION_BOOTSTRAP_SUPPLY_PREREGISTRATION",
        "PREFLIGHT_BLOCKED_TRACE_PROJECTION_ZERO_BY_CONSTRUCTION_NO_FRESH_SUPPLY_READ",
    }
    assert npr["standing_owner_birth_probability"]==0.75 and npr["node_input_probability"]==npr["node_modulation_probability"]==0.65
    assert npr["node_expression_probability"]==npr["edge_expression_probability"]==npr["node_output_probability"]==0.0
    assert npr["edge_routing_probability"]==npr["edge_parameter_probability"]==npr["feedback_ingress_field_probability"]==0.65
    assert npr["replacement_generations"]==3 and npr["budget_selected_from_v0444_result"] is False
    assert npr["selection_qualification"] is npr["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_ECOLOGICAL_COMPOSITION_SPARSE_OLD_F1_GENERIC_SUPPORT_GAP_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
            "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
            "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
            "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
            "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
            "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
        "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
        "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
        "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
        "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.445" in status and "1195" in status and "node_input" in status and "0.270.0" in status and "FPLA" in status



def test_v0446_blocks_structural_zero_bootstrap_and_admits_generic_trace_evolvability() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    blocked="PREREGISTER_CARRIER_PRESERVING_GENERIC_FULL_SUPPORT_SELECTION_BOOTSTRAP_SUPPLY_AUDIT"
    rid="REVIEW_CARRIER_PRESERVING_SELECTION_BOOTSTRAP_TRACE_AND_CAPABILITY_INTEGRATION_SOURCE_FIRST"
    nxt="ENGINEER_GENERIC_NODE_TRACE_PROJECTION_BIRTH_EVOLVABILITY"
    source="docs/迭代/v0.446_selection_bootstrap_trace_projection_capability_integration_source-first审查.md"
    audit="studies/d1z_subject_vm_selection_bootstrap_capability_integration_review_v1/source_audit.json"
    evid="EVID-SUBJECT-NN-SELECTION-BOOTSTRAP-TRACE-CAPABILITY-INTEGRATION-REVIEW"
    dec="DEC-SUBJECT-NN-SELECTION-BOOTSTRAP-TRACE-CAPABILITY-INTEGRATION-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[nxt]
    b=experiments[blocked]; bp=b["protocol"]
    assert b["status"]=="PREFLIGHT_BLOCKED_TRACE_PROJECTION_ZERO_BY_CONSTRUCTION_NO_FRESH_SUPPLY_READ" and b["next_experiment_ids"]==[rid]
    assert bp["fresh_target_created"] is False and bp["fresh_structural_supply_reads"]==bp["fresh_supply_runs"]==0
    assert bp["fresh_identity_candidate_tokens"]==list(range(175101,175109)) and bp["fresh_identity_git_hits"]==bp["fresh_identity_external_hits"]==0
    assert bp["planned_node_input_modulation_repair_sufficient"] is bp["old_f1_current_unified_capability_config"] is bp["trace_projection_birth_evolvability_supported"] is False
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_BOOTSTRAP_QUERY_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["blocked_target_created"] is False and pr["blocked_fresh_structural_supply_reads"]==0 and pr["blocked_query_positive_ceiling"]==0
    assert pr["f1_bootstrap_clears_node_trace_port_gate"] is True and pr["enabled_f1_birth_owner_can_create_node_trace_binding"] is False and pr["query_production_requires_trace_binding"] is True
    assert (pr["v0426_prior_query_supply_P1"],pr["v0426_prior_query_supply_P2"])==(176,183) and pr["v0426_deferred_evolvability_trigger_now_satisfied"] is True
    assert pr["f1_input_port_schema"]=="objective-entity-input-ports-v1" and "source-recall-match" in pr["current_input_port_schema"]
    assert (pr["f1_trace_token_width"],pr["current_trace_token_width"])==(3,24)
    assert pr["f1_thought_event_enabled"] is pr["f1_request_emission_enabled"] is False
    assert pr["current_thought_event_enabled"] is pr["current_request_emission_enabled"] is True
    assert pr["old_f1_current_unified_capability_config"] is False and pr["v6_current_subject_vm_ordinary_world_reproduction_compatibility_observed"] is True and pr["v6_complete_same_owner_B0_B4_bridges"]==2
    assert pr["bootstrap_trace_injection_admitted"] is False and pr["generic_trace_projection_birth_evolvability_admitted"] is True
    assert pr["generic_trace_projection_owner"]=="existing topology evolution owner" and pr["new_owner_required"] is False and pr["query_port_awareness_allowed"] is False
    assert pr["shared_runtime_change_next"] is pr["version_advance_required_next"] is pr["full_validation_required_next"] is True
    assert pr["selection_qualification"] is pr["V7_authorized"] is False and x["next_experiment_ids"]==[nxt]
    a=_json(audit)
    assert a["summary_sha256"]==pr["source_audit_sha256"]=="17e6488eb67fc9c29966afba917dc0fb4d4a26f57b42bde094af35f9f4bff855"
    assert hashlib.sha256((ROOT/audit).read_bytes()).hexdigest()==pr["source_audit_file_sha256"]=="9b18596f920335abf469cefc957e5f154b9b7f7be3bf9d690bcbdcfb49d0b358"
    assert a["fresh_identity_preflight"]["structural_supply_instantiated"] is a["fresh_identity_preflight"]["mutation_supply_consumed"] is False
    assert a["candidate_verdicts"]["execute_original_carrier_preserving_v0446"]=="REJECT_STRUCTURAL_QUERY_ZERO_BY_CONSTRUCTION"
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="BOOTSTRAP_TRACE_ZERO_QUERY_STRUCTURALLY_IMPOSSIBLE_OLD_F1_CAPABILITY_SURFACE_STALE_GENERIC_TRACE_EVOLVABILITY_TRIGGERED"
    assert de["status"]=="BLOCK_ORIGINAL_BOOTSTRAP_EXTEND_GENERIC_TOPOLOGY_TRACE_EVOLVABILITY_THEN_COMPOSE_MODERN_CAPABILITY_WITH_F1_ECOLOGY" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    eng=experiments[nxt]; epr=eng["protocol"]
    assert eng["status"] in {
        "PENDING_GENERIC_TOPOLOGY_OWNER_TRACE_PROJECTION_BIRTH_EVOLVABILITY",
        "COMPLETE_GENERIC_TOPOLOGY_TRACE_PROJECTION_BIRTH_EVOLVABILITY_FULL_VALIDATED",
    } and eng["new_mechanism"] is True
    assert eng["mechanism_admission"]["mechanism_kind"]=="topology_mutation" and evid in eng["mechanism_admission"]["unexplained_observation_evidence_ids"]
    assert epr["owner"]=="generic topology evolution" and epr["new_owner_required"] is epr["query_port_awareness_allowed"] is epr["source_specific_mutation_allowed"] is epr["correlated_owner_gate_allowed"] is False
    assert epr["default_probability"]==0.0 and epr["historical_config_behavior_preserved_by_default"] is True
    assert epr["shared_runtime_change_required"] is epr["version_advance_required"] is epr["full_validation_required"] is True
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_SELECTION_BOOTSTRAP_TRACE_ZERO_OLD_F1_CAPABILITY_STALE_GENERIC_TRACE_EVOLVABILITY_ENGINEERING_NEXT",
        "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
        "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
        "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.446" in status and "175101..175108" in status and "trace width=3" in status and "0.270.0" in status and "FPLA" in status


def test_v0447_generic_trace_projection_birth_evolvability_is_existing_owner_default_off() -> None:
    import hashlib
    import subprocess
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="ENGINEER_GENERIC_NODE_TRACE_PROJECTION_BIRTH_EVOLVABILITY"
    nxt="REVIEW_MODERN_SUBJECT_VM_CAPABILITY_F1_ECOLOGY_CONFIG_COMPOSITION"
    source="docs/迭代/v0.447_generic_node_trace_projection_birth_evolvability工程实现.md"
    evid="EVID-SUBJECT-NN-GENERIC-TRACE-PROJECTION-BIRTH-EVOLVABILITY-ENGINEERING"
    dec="DEC-SUBJECT-NN-GENERIC-TRACE-PROJECTION-BIRTH-EVOLVABILITY-ENGINEERING"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["next_experiment_ids"]==[nxt]
    assert x["status"]=="COMPLETE_GENERIC_TOPOLOGY_TRACE_PROJECTION_BIRTH_EVOLVABILITY_FULL_VALIDATED" and x["new_mechanism"] is True
    assert x["mechanism_admission"]["mechanism_kind"]=="topology_mutation"
    assert pr["shared_runtime_change"] is pr["shared_runtime_change_required"] is True
    assert pr["engineering_version"]=="0.270.0" and pr["node_trace_probability_default"]==pr["default_probability"]==0.0
    assert pr["owner"]=="generic topology evolution" and pr["new_owner_required"] is False
    assert pr["trace_surface_required_when_enabled"] is True and pr["trace_coordinate_semantics_read"] is pr["query_port_awareness_allowed"] is False
    assert pr["source_specific_mutation_allowed"] is pr["correlated_owner_gate_allowed"] is False
    assert pr["deterministic_streams"]==[600,601,602,603] and pr["stream_collision_with_existing_birth_mutators"] is False
    assert pr["accounting_field"]=="node_trace_mutations" and pr["legacy_zero_field_stripped_from_config_identity"] is True
    assert pr["dedicated_regression_passed"] is True and pr["focused_topology_trace_namespace_tests_passed"]==15
    assert pr["full_validation_profile"]=="full" and pr["full_validation_baseline"]=="2452b779"
    assert pr["full_validation_complete_required"] is pr["full_validation_pass_required"] is True
    assert pr["selection_qualification"] is pr["V7_authorized"] is False and x["next_experiment_ids"]==[nxt]
    for path,sha in pr["source_sha256"].items():
        frozen=subprocess.check_output(["git","show",f"25872afa:{path}"],cwd=ROOT)
        assert hashlib.sha256(frozen).hexdigest()==sha
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="GENERIC_TOPOLOGY_TRACE_PROJECTION_BIRTH_EVOLVABILITY_IMPLEMENTED_DEFAULT_OFF_STREAM_ISOLATED_FULL_VALIDATED"
    assert ev["findings"]["can_create_active_trace_binding_from_empty_surface"] is ev["findings"]["action_output_recoding_invariant"] is True
    assert ev["findings"]["fresh_supply_runs"]==0 and ev["findings"]["selection_qualification"] is False
    assert de["status"]=="ACCEPT_GENERIC_TRACE_EVOLVABILITY_REPAIR_MODERN_SUBJECT_VM_F1_ECOLOGY_COMPOSITION_NEXT_SELECTION_HOLD" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]; npr=nx["protocol"]
    assert nx["status"] in {
        "PENDING_ZERO_SIM_MODERN_SUBJECT_VM_F1_ECOLOGY_CONFIG_COMPOSITION",
        "COMPLETE_ZERO_SIM_OWNER_BY_OWNER_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_PREREG_NEXT",
    }
    assert npr["simulation_runs"]==npr["simulation_step_calls"]==npr["fresh_supply_runs"]==0
    assert npr["current_unified_subject_vm_required"] is npr["f1_physics_reproduction_reused"] is True
    assert (npr["standing_owner_birth_probability_authority"],npr["ecological_owner_birth_probability_authority"])==(0.75,0.01)
    assert npr["fresh_target_created"] is npr["selection_qualification"] is npr["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_GENERIC_TRACE_EVOLVABILITY_REPAIRED_MODERN_F1_CAPABILITY_COMPOSITION_NEXT",
        "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
        "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.447" in status and "600/601/602/603" in status and "175101..175108" in status and "0.270.0" in status and "FPLA" in status



def test_v0448_modern_subject_vm_f1_ecology_config_composition_is_owner_by_owner_and_selection_hold() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_MODERN_SUBJECT_VM_CAPABILITY_F1_ECOLOGY_CONFIG_COMPOSITION"
    nxt="PREREGISTER_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_AUDIT"
    source="docs/迭代/v0.448_modern_subject_vm_f1_ecology_config_composition_source-first审查.md"
    audit="studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/source_audit.json"
    contract="studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/contract.py"
    test="studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/test_contract.py"
    evid="EVID-SUBJECT-NN-MODERN-SUBJECT-VM-F1-ECOLOGY-CONFIG-COMPOSITION-REVIEW"
    dec="DEC-SUBJECT-NN-MODERN-SUBJECT-VM-F1-ECOLOGY-CONFIG-COMPOSITION-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[nxt]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_OWNER_BY_OWNER_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_PREREG_NEXT" and x["new_mechanism"] is False
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["runtime_or_birth_instantiated"] is pr["fresh_target_created"] is False
    assert pr["profiles_validated"]==["none","standing","ecological"] and pr["contract_tests_passed"]==5
    assert pr["modern_input_port_schema"]=="objective-entity-relation-objective-item-context-feedback-source-recall-match-input-ports-v1"
    assert pr["modern_trace_token_width"]==24 and pr["modern_query_token_ports"]==[20]
    assert pr["objective_item_reference_token_ports"]==[6,7,19,21]
    assert pr["f1_interaction_event_reception_preserved"] is pr["f1_dual_temporal_eligibility_preserved"] is pr["f1_policy_decision_ancestry_preserved"] is True
    assert (pr["f1_plasticity_step_scale"],pr["f1_node_edge_delta_clip"],pr["f1_max_l1_delta_per_tick"])==(0.10,0.20,0.50)
    assert pr["graph_owned_modulation_readout_preserved"] is True and pr["node_state_width"]==2
    assert (pr["standing_owner_birth_probability"],pr["ecological_owner_birth_probability"],pr["generic_field_probability"],pr["node_edge_eligibility_probability"])==(0.75,0.01,0.65,0.50)
    assert (pr["node_input_probability"],pr["node_modulation_probability"],pr["node_trace_probability"])==(0.65,0.65,0.65)
    assert pr["node_expression_probability"]==pr["edge_expression_probability"]==pr["node_output_probability"]==0.0
    assert pr["node_bias_probability"]==pr["node_retention_probability"]==pr["node_period_probability"]==0.0
    assert pr["intrinsic_scope_expansion_admitted"] is pr["new_owner_required"] is pr["query_or_source_specific_mutation_admitted"] is pr["correlated_owner_gate_admitted"] is pr["latent_ownership_admitted"] is False
    assert pr["fresh_standing_bootstrap_supply_preregistration_admitted"] is True
    assert pr["selection_preregistration_admitted_now"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["source_audit_sha256"]=="a99a8a42cfcd78e2d2d6989c73f590ec9b75052f11c7f8f66db7cee0f60a1967"
    assert hashlib.sha256((ROOT/audit).read_bytes()).hexdigest()==pr["source_audit_file_sha256"]=="0a5c0944edaee4c50ff6f0a67811ecfad22296f211632071e8603a2de463146e"
    assert hashlib.sha256((ROOT/contract).read_bytes()).hexdigest()==pr["composition_contract_file_sha256"]=="008fdc6924a5b4f2f06c079cff1912f49c9fc8ed3449abbc26db28de8d461309"
    assert hashlib.sha256((ROOT/test).read_bytes()).hexdigest()==pr["contract_test_file_sha256"]=="71ca0cefaeb4900c89278e39efc34918fafa2cc76ff4858d1ad5f2f41e13c672"
    a=_json(audit)
    assert a["summary_sha256"]==pr["source_audit_sha256"] and a["runtime_or_birth_instantiated"] is False
    assert a["simulation_runs"]==a["simulation_step_calls"]==a["fresh_supply_runs"]==0
    assert a["candidate_verdicts"]["owner_by_owner_composition"]=="ADMIT"
    assert a["candidate_verdicts"]["node_output_mutation"]=="REJECT_ACTION_IDENTITY_INVARIANT"
    assert a["candidate_verdicts"]["bias_retention_period_scope_expansion"]=="NOT_ADMITTED_NO_EXISTING_COMPLETION_REQUIREMENT"
    assert a["next_gate"]["fresh_standing_bootstrap_supply_preregistration_admitted"] is True
    assert a["next_gate"]["selection_preregistration_admitted_now"] is a["next_gate"]["V7_authorized"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="MODERN_SOURCE_RECALL_CAPABILITY_AND_F1_ECOLOGY_OWNERS_COMPOSE_VALID_CARRIER_PRESERVING_STANDING_PREREG_NEXT"
    assert ev["findings"]["fresh_supply_runs"]==0 and ev["findings"]["new_owner_required"] is ev["findings"]["selection_qualification"] is False
    assert de["status"]=="ADMIT_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_PREREG_SELECTION_HOLD" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]; npr=nx["protocol"]
    assert nx["status"] in {
        "PENDING_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_PREREGISTRATION",
        "PREREGISTRATION_COMPLETE_FRESH_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_SEPARATE",
    }
    assert npr["fresh_target_created"] in {False,True} and npr["fresh_identity_audit_complete"] in {False,True} and npr["fixed_budget_selected"] in {False,True}
    assert npr["simulation_runs"]==npr["simulation_step_calls"]==npr["fresh_supply_runs"]==0
    assert (npr["standing_owner_birth_probability"],npr["generic_field_probability"],npr["node_edge_eligibility_probability"])==(0.75,0.65,0.50)
    assert npr["node_input_probability"]==npr["node_modulation_probability"]==npr["node_trace_probability"]==0.65
    assert npr["node_expression_probability"]==npr["edge_expression_probability"]==npr["node_output_probability"]==0.0
    assert npr["replacement_generations"]==3 and npr["fitness_or_selection_parent_choice"] is npr["selection_qualification"] is npr["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_MODERN_F1_CONFIG_COMPOSITION_VALID_FRESH_STANDING_BOOTSTRAP_PREREG_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
        "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.448" in status and "0.270.0" in status



def test_v0449_modern_f1_standing_bootstrap_supply_target_is_frozen_before_fresh_read() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_AUDIT"
    execute="EXECUTE_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_AUDIT"
    source="docs/迭代/v0.449_modern_f1_carrier_preserving_standing_bootstrap_supply预注册.md"
    target="studies/d1z_subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1/target.json"
    audit="studies/d1z_subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1/fresh_identity_audit.json"
    evid="EVID-SUBJECT-NN-MODERN-F1-CARRIER-PRESERVING-STANDING-BOOTSTRAP-SUPPLY-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-MODERN-F1-CARRIER-PRESERVING-STANDING-BOOTSTRAP-SUPPLY-PREREGISTRATION"
    canonical="1bd3aadfb3d794e72312c9540e89ea8f4df0af01df42cd305457dce78a1c96df"
    file_sha="1708f3e9cd53a15403e77a23dc1ef1ea7b7e5aafbbcfa3681ddd4a4210853b35"
    sources=[178101,178105,178109,178113,178117,178121,178125,178129]
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[execute]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_FRESH_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["fresh_target_created"] is pr["fresh_identity_audit_complete"] is pr["fixed_budget_selected"] is True
    assert pr["fresh_sources"]==sources and pr["fresh_source_spacing"]==4
    assert pr["fresh_source_git_exact_token_hits"]==pr["fresh_source_external_exact_token_hits"]==0
    assert pr["descendant_entity_identity_count"]==pr["descendant_subject_identity_count"]==12288
    assert pr["descendant_entity_git_exact_token_hits"]==pr["descendant_entity_external_exact_token_hits"]==0
    assert pr["descendant_subject_git_exact_token_hits"]==pr["descendant_subject_external_exact_token_hits"]==0
    assert (pr["source_count"],pr["founders_per_source"],pr["replacement_generations"],pr["final_founder_count"],pr["total_fixed_births"])==(8,512,3,4096,12288)
    assert pr["budget_selected_from_current_positive_rate"] is pr["budget_selected_from_fresh_outcome"] is False
    assert pr["primary_estimand"].startswith("generation-3 final") and pr["generation_1_2_process_sidecar_only"] is True
    assert pr["fitness_or_selection_parent_choice"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha and pr["source_identity_count"]==18
    assert pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"fresh_178xxx_supply_reads":0,"formal_result_root_absent":True}
    t=_json(target); a=_json(audit)
    assert t["canonical_sha256"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==file_sha
    assert t["sources"]==sources and t["fixed_births"]==12288 and t["final_founder_count"]==4096 and len(t["source_identity"])==18
    assert t["execution_contract"]["simulation_runs"]==t["execution_contract"]["simulation_step_calls"]==0
    assert t["execution_contract"]["fitness_or_selection_parent_choice"] is t["execution_contract"]["run_until_positive"] is t["execution_contract"]["pool_widening"] is False
    assert t["classifier"]["query_ports"]==[20] and t["classifier"]["generation_1_2_process_sidecar_only"] is True
    assert a["selected_sources"]==sources and a["generation_windows_overlap"] is False
    assert a["fresh_structure_supply_read_during_audit"] is a["fresh_mutation_supply_read_during_audit"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FRESH_178XXX_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_ZERO_FRESH_SUPPLY_READ"
    assert ev["findings"]["fresh_structure_supply_reads"]==ev["findings"]["fresh_mutation_supply_reads"]==0
    assert de["status"]=="MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_SEPARATE_SELECTION_HOLD" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[execute]
    assert nx["status"] in {
        "PENDING_SINGLE_USE_FRESH_MODERN_F1_STANDING_BOOTSTRAP_SUPPLY_EXECUTION",
        "COMPLETE_FIXED_MODERN_F1_STANDING_BOOTSTRAP_QUERY_SUPPLY_RESTORED_FINAL_JOINT_ZERO_ATTRIBUTION_NEXT",
    }
    assert nx["protocol"]["formal_supply_execution_count"] in {0,1} and nx["protocol"]["fixed_births"]==12288
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_TARGET_FROZEN_EXECUTION_NEXT",
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
        "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "0.270.0" in status



def test_v0450_modern_f1_standing_bootstrap_restores_query_supply_but_final_joint_is_zero() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FRESH_MODERN_F1_CARRIER_PRESERVING_STANDING_BOOTSTRAP_SUPPLY_AUDIT"
    review="REVIEW_MODERN_F1_STANDING_BOOTSTRAP_ZERO_JOINT_COLOCATION_SOURCE_FIRST"
    source="docs/迭代/v0.450_modern_f1_carrier_preserving_standing_bootstrap_supply结果.md"
    summary="studies/d1z_subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-MODERN-F1-CARRIER-PRESERVING-STANDING-BOOTSTRAP-SUPPLY-RESULT"
    dec="DEC-SUBJECT-NN-MODERN-F1-CARRIER-PRESERVING-STANDING-BOOTSTRAP-SUPPLY-RESULT"
    raw_can="5bf800fb0f313ef2a587c794280f09bfe49941002ebd85788edac09e0bc6f98c"
    raw_sha="d2f27157858cc649ec61ec5cefe9f767b5b8570be73e8faa5d04a2a362c340ed"
    sum_can="03d7da3f83c5a24e5f1c99a1d279dd2b12615185c104b618fb1197d569822370"
    sum_sha="a9dcca3bd78f02fc8deb11e408663a1d49f950f468825071c3351faa42e871a1"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[review]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_FIXED_MODERN_F1_STANDING_BOOTSTRAP_QUERY_SUPPLY_RESTORED_FINAL_JOINT_ZERO_ATTRIBUTION_NEXT"
    assert pr["source_commit"]=="f25bacab" and pr["simulation_runs"]==pr["simulation_step_calls"]==0 and pr["formal_supply_execution_count"]==1
    assert pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_git_clean"] is pr["preexecution_result_root_absent"] is True
    assert pr["all_sources_all_generations_executed"] is True and pr["fixed_births"]==12288 and pr["final_founder_count"]==4096
    assert pr["generation_counts"]=={"1":{"query_positive":53,"downstream_positive":0,"joint_positive":0},"2":{"query_positive":102,"downstream_positive":2,"joint_positive":0},"3":{"query_positive":161,"downstream_positive":2,"joint_positive":0}}
    assert pr["final_generation_counts"]=={"query_positive":161,"downstream_positive":2,"joint_positive":0}
    assert pr["final_downstream_positive_sources"]==[178117,178125]
    assert pr["old_f1_query_zero_blocker_resolved"] is pr["standing_query_supply_observed"] is pr["standing_downstream_supply_observed"] is True
    assert pr["standing_joint_supply_observed"] is pr["selection_entry_joint_supply_qualified"] is False
    assert pr["topology_mutation_totals"]["mutated_births"]==9203 and pr["topology_mutation_totals"]["node_trace_mutations"]==5920
    assert pr["feedback_ingress_mutation_totals"]["mutated_births"]==6230 and pr["feedback_plasticity_mutation_totals"]["mutated_births"]==6923
    assert pr["action_carrier_exact_counts"]=={"1":4096,"2":4096,"3":4096}
    assert pr["fewer_than_8_edges_sidecar"]=={"1":0,"2":2,"3":17}
    assert pr["pool_widening"] is pr["horizon_extension"] is pr["generation4_authorized"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["result_canonical_sha256"]==raw_can and pr["result_file_sha256"]==raw_sha
    assert pr["result_summary_sha256"]==sum_can and pr["result_summary_file_sha256"]==sum_sha
    data=_json(summary)
    assert data["summary_sha256"]==sum_can and hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==sum_sha
    assert data["result_canonical_sha256"]==raw_can and data["result_file_sha256"]==raw_sha
    assert data["final_generation_counts"]=={"query_positive":161,"downstream_positive":2,"joint_positive":0}
    assert data["carrier_sidecar"]["hard_action_carrier_failure_count"]==0
    assert data["interpretation"]["old_f1_query_zero_blocker_resolved"] is True and data["interpretation"]["modern_f1_standing_bootstrap_final_joint_zero"] is True
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="MODERN_F1_STANDING_BOOTSTRAP_QUERY_SUPPLY_RESTORED_FINAL_JOINT_ZERO_FIXED_BUDGET"
    assert ev["findings"]["old_f1_query_zero_blocker_resolved"] is ev["findings"]["mutation_activity_present"] is ev["findings"]["action_carrier_exact_all_generations"] is True
    assert de["status"]=="QUERY_ZERO_BLOCKER_RESOLVED_STANDING_FINAL_JOINT_ZERO_FROZEN_COLOCATION_ATTRIBUTION_NEXT_SELECTION_HOLD" and de["next_p0"]==review
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[review]; npr=nx["protocol"]
    assert nx["status"] in {
        "PENDING_ZERO_SIM_FROZEN_178XXX_STANDING_ZERO_JOINT_COLOCATION_ATTRIBUTION",
        "COMPLETE_ZERO_SIM_EXACT_178XXX_ATTRIBUTION_F1V16_ENTRY_MODEL_MISMATCH_CORRECTED_MATCHED_PREREG_NEXT",
    }
    assert npr["simulation_runs"]==npr["simulation_step_calls"]==npr["fresh_supply_runs"]==0 and npr["exact_replay_required"] is True
    assert npr["formal_final_query_positive"]==161 and npr["formal_final_downstream_positive"]==2 and npr["formal_final_joint_positive"]==0
    assert npr["selection_qualification"] is npr["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_MODERN_F1_STANDING_BOOTSTRAP_QUERY_RESTORED_JOINT_ZERO_COLOCATION_REVIEW_NEXT",
        "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.450" in status and "161" in status and "12288" in status and "0.270.0" in status and "FPLA" in status



def test_v0451_exact_replay_finds_sparse_downstream_and_corrects_f1v16_matched_entry_identity() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_MODERN_F1_STANDING_BOOTSTRAP_ZERO_JOINT_COLOCATION_SOURCE_FIRST"
    nxt="PREREGISTER_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_AUDIT"
    source="docs/迭代/v0.451_modern_f1_standing_zero_joint_colocation_and_entry_identifiability_source-first审查.md"
    base="studies/d1z_subject_vm_modern_f1_standing_bootstrap_zero_joint_colocation_review_v1"
    attribution=f"{base}/attribution.json"; audit=f"{base}/source_audit.json"
    evid="EVID-SUBJECT-NN-MODERN-F1-STANDING-ZERO-JOINT-COLOCATION-ENTRY-IDENTIFIABILITY-REVIEW"
    dec="DEC-SUBJECT-NN-MODERN-F1-STANDING-ZERO-JOINT-COLOCATION-ENTRY-IDENTIFIABILITY-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[nxt]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_EXACT_178XXX_ATTRIBUTION_F1V16_ENTRY_MODEL_MISMATCH_CORRECTED_MATCHED_PREREG_NEXT"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["formal_digest_exact_sources"]==8 and pr["formal_final_query_positive"]==161 and pr["formal_final_downstream_positive"]==2 and pr["formal_final_joint_positive"]==0
    assert pr["final_query_axis_marginals"]=={"reader":7,"locus":1,"fact":18,"future":1,"downstream":0,"joint":0}
    assert pr["final_query_axis_count_distribution"]=={"0":137,"1":22,"2":1,"3":1}
    assert pr["final_downstream_lineages"]==[{"source":178117,"ordinal":444},{"source":178125,"ordinal":306}]
    assert abs(pr["fixed_marginal_zero_overlap_probability"]-0.9229225093482906)<1e-15
    assert pr["query_downstream_repulsion_supported"] is pr["edge_neutralization_explains_zero_joint"] is False
    assert pr["downstream_conjunction_sparse"] is True
    assert (pr["actual_f1_v16_physical_founders_per_source"],pr["actual_f1_v16_standing_donors_per_source"],pr["actual_f1_v16_matched_mates_per_source"])==(512,256,256)
    assert pr["actual_f1_v16_independent_final_structures_across_8_sources"]==2048 and pr["actual_f1_v16_physical_lineages_across_8_sources"]==4096 and pr["actual_f1_v16_three_generation_standing_mutation_births"]==6144
    assert pr["v0449_v0450_independent_standing_supply_audit_valid"] is True
    assert pr["v0449_v0450_exact_selection_entry_distribution"] is pr["v0450_selection_entry_prevalence_interpretation_authorized"] is False
    assert pr["existing_generic_fields_can_express_missing_fact_path"] is True
    assert pr["recombination_or_correlated_mutation_admitted"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert hashlib.sha256((ROOT/attribution).read_bytes()).hexdigest()==pr["attribution_file_sha256"]=="f29171f6e9b14a2286161c3efd4dd253632a75214dc930103b2e7a531c7aa813"
    assert hashlib.sha256((ROOT/audit).read_bytes()).hexdigest()==pr["source_audit_file_sha256"]=="813df39908e8709ab52515f3023310045bd7faef44846f34eea16669814467ff"
    a=_json(audit)
    assert a["summary_sha256"]==pr["source_audit_sha256"]=="513e2747f86531e78503c7236ead14cd3bab796e33fe02958b1247f6b4be4910"
    assert a["f1_v16_entry_mechanics"]["standing_generated_on_donors_only"] is a["f1_v16_entry_mechanics"]["mate_structure_exact_copy_from_donor"] is True
    assert a["v0449_v0450_independent_standing_supply_audit_valid"] is True and a["v0449_v0450_exact_selection_entry_distribution"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="EXACT_178XXX_REPLAY_DOWNSTREAM_SPARSE_NO_REPULSION_F1V16_MATCHED_ENTRY_MODEL_MISMATCH"
    assert de["status"]=="DOWNGRADE_V0450_SELECTION_ENTRY_INTERPRETATION_PREREGISTER_FRESH_EXACT_F1V16_MATCHED_ENTRY_SELECTION_HOLD" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]; npr=nx["protocol"]
    assert nx["status"] in {
        "PENDING_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_PREREGISTRATION",
        "PREREGISTRATION_COMPLETE_FRESH_EXACT_F1V16_MATCHED_ENTRY_TARGET_FROZEN_EXECUTION_SEPARATE",
    }
    assert (npr["source_count"],npr["physical_founders_per_source"],npr["standing_donors_per_source"],npr["matched_mates_per_source"],npr["replacement_generations"])==(8,512,256,256,3)
    assert npr["fixed_standing_mutation_births"]==6144 and npr["independent_final_structures"]==2048 and npr["physical_matched_lineages"]==4096
    assert npr["fresh_target_created"] in {False,True} and npr["fresh_identity_audit_complete"] in {False,True}
    assert npr["selection_qualification"] is npr["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_F1V16_MATCHED_STANDING_ENTRY_IDENTIFIABILITY_CORRECTION_PREREG_NEXT",
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
                "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    } and issue["next_experiment_ids"] in ([nxt], ["EXECUTE_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_AUDIT"], ["REVIEW_EXACT_F1V16_MATCHED_STANDING_ENTRY_ZERO_DOWNSTREAM_SOURCE_FIRST"], ["REVIEW_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_ALIGNMENT"], ["ENGINEER_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE"], [], ["REVIEW_F1V16_NGLK_MATCHED_STANDING_CONFIG_COMPOSITION_SOURCE_FIRST"], ["ENGINEER_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION"], ["PREREGISTER_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_AUDIT"])
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "state/governance_manifest.json" in status and "v0.451" in status and "6144" in status and "2048" in status and "0.270.0" in status



def test_v0452_exact_f1v16_matched_standing_entry_target_is_frozen_before_fresh_read() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="PREREGISTER_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_AUDIT"
    execute="EXECUTE_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_AUDIT"
    source="docs/迭代/v0.452_exact_f1v16_matched_modern_standing_entry_supply预注册.md"
    target="studies/d1z_subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/target.json"
    audit="studies/d1z_subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/fresh_identity_audit.json"
    evid="EVID-SUBJECT-NN-EXACT-F1V16-MATCHED-MODERN-STANDING-ENTRY-SUPPLY-PREREGISTRATION"
    dec="DEC-SUBJECT-NN-EXACT-F1V16-MATCHED-MODERN-STANDING-ENTRY-SUPPLY-PREREGISTRATION"
    canonical="b5dc7c9190ce61c097ad3e7d110b0b1a6c3d6c5c46755be90a65e7ce96c4b0d5"
    file_sha="0b625dc271b00075029a0ff744e6bddda2cdf8c12c1e7c6078f1bdf8ecbc9fb4"
    sources=[179101,179105,179109,179113,179117,179121,179125,179129]
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[execute]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="PREREGISTRATION_COMPLETE_FRESH_EXACT_F1V16_MATCHED_ENTRY_TARGET_FROZEN_EXECUTION_SEPARATE"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["fresh_target_created"] is pr["fresh_identity_audit_complete"] is pr["fixed_budget_selected"] is True
    assert pr["fresh_sources"]==sources and pr["source_spacing"]==4
    assert pr["source_git_exact_token_hits"]==pr["source_external_exact_token_hits"]==0
    assert pr["descendant_entity_identity_count"]==pr["descendant_subject_identity_count"]==6144
    assert pr["descendant_entity_git_exact_token_hits"]==pr["descendant_entity_external_exact_token_hits"]==0
    assert pr["descendant_subject_git_exact_token_hits"]==pr["descendant_subject_external_exact_token_hits"]==0
    assert (pr["source_count"],pr["physical_founders_per_source"],pr["standing_donors_per_source"],pr["matched_mates_per_source"],pr["replacement_generations"])==(8,512,256,256,3)
    assert pr["fixed_standing_mutation_births"]==6144 and pr["independent_final_structures"]==2048 and pr["physical_matched_lineages"]==4096
    assert pr["budget_selected_from_v0450_positive_rate"] is pr["fitness_or_selection_parent_choice"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["target_identity"]==canonical and pr["target_file_sha256"]==file_sha and pr["source_identity_count"]==19
    assert pr["prefreeze"]=={"contract_tests_passed":5,"target_verify_passed":True,"fresh_179xxx_supply_reads":0,"formal_result_root_absent":True}
    t=_json(target); a=_json(audit)
    assert t["canonical_sha256"]==canonical and hashlib.sha256((ROOT/target).read_bytes()).hexdigest()==file_sha and len(t["source_identity"])==19
    assert t["sources"]==sources and t["fixed_standing_mutation_births"]==6144 and t["independent_final_structures"]==2048 and t["physical_matched_lineages"]==4096
    assert t["entry_mechanics"]["standing_generated_on_donors_only"] is t["entry_mechanics"]["final_structure_exact_copy_donor_to_mate"] is True
    assert t["entry_mechanics"]["mates_count_as_independent_structural_repeats"] is False
    assert t["classifier"]["query_ports"]==[20] and "2048 independent donor structures" in t["classifier"]["primary_estimand"]
    assert t["execution_contract"]["simulation_runs"]==t["execution_contract"]["simulation_step_calls"]==0
    assert t["execution_contract"]["fitness_or_selection_parent_choice"] is t["execution_contract"]["run_until_positive"] is t["execution_contract"]["pool_widening"] is t["execution_contract"]["generation4"] is False
    assert a["selected_sources"]==sources and a["generation_windows_overlap"] is False
    assert a["fresh_structure_supply_read_during_audit"] is a["fresh_mutation_supply_read_during_audit"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="FRESH_179XXX_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_ZERO_FRESH_SUPPLY_READ"
    assert ev["findings"]["fresh_structure_supply_reads"]==ev["findings"]["fresh_mutation_supply_reads"]==0
    assert de["status"]=="EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_SEPARATE_SELECTION_HOLD" and de["next_p0"]==execute
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[execute]; npr=nx["protocol"]
    assert nx["status"] in {
        "PENDING_SINGLE_USE_FRESH_EXACT_F1V16_MATCHED_MODERN_STANDING_ENTRY_SUPPLY_EXECUTION",
        "COMPLETE_EXACT_F1V16_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
    }
    assert npr["formal_supply_execution_count"] in {0,1} and npr["fixed_standing_mutation_births"]==6144 and npr["independent_final_structures"]==2048 and npr["physical_matched_lineages"]==4096
    assert npr["selection_qualification"] is npr["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_EXACT_F1V16_MATCHED_STANDING_ENTRY_TARGET_FROZEN_EXECUTION_NEXT",
        "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
                "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
                "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
                "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "state/governance_manifest.json" in status and "v0.453" in status and "6144" in status and "2048" in status and "0.270.0" in status


def test_v0453_exact_f1v16_matched_entry_query_present_downstream_zero_closes_without_rescue() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="EXECUTE_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_AUDIT"
    nxt="REVIEW_EXACT_F1V16_MATCHED_STANDING_ENTRY_ZERO_DOWNSTREAM_SOURCE_FIRST"
    source="docs/迭代/v0.453_exact_f1v16_matched_modern_standing_entry_supply结果.md"
    summary="studies/d1z_subject_vm_exact_f1v16_matched_modern_standing_entry_supply_v1/result_summary.json"
    evid="EVID-SUBJECT-NN-EXACT-F1V16-MATCHED-MODERN-STANDING-ENTRY-SUPPLY-RESULT"
    dec="DEC-SUBJECT-NN-EXACT-F1V16-MATCHED-MODERN-STANDING-ENTRY-SUPPLY-RESULT"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[nxt]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_EXACT_F1V16_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT"
    assert pr["source_commit"]=="e9460805" and pr["formal_supply_execution_count"]==1
    assert pr["preexecution_target_exact"] is pr["preexecution_source_identity_exact"] is pr["preexecution_git_clean"] is pr["preexecution_result_root_absent"] is True
    assert pr["generation_counts"]=={"1":{"query_positive":22,"downstream_positive":0,"joint_positive":0,"edge_lt8":0},"2":{"query_positive":51,"downstream_positive":0,"joint_positive":0,"edge_lt8":2},"3":{"query_positive":78,"downstream_positive":0,"joint_positive":0,"edge_lt8":3}}
    assert pr["final_generation_counts"]=={"query_positive":78,"downstream_positive":0,"joint_positive":0}
    assert pr["fixed_standing_mutation_births"]==6144 and pr["independent_final_structures"]==2048 and pr["physical_matched_lineages"]==4096 and pr["mate_structure_exact_copy_count"]==2048
    assert pr["topology_mutation_totals"]["mutated_births"]==4568 and pr["topology_mutation_totals"]["node_input_mutations"]==2969 and pr["topology_mutation_totals"]["node_trace_mutations"]==2947 and pr["topology_mutation_totals"]["node_modulation_mutations"]==2946
    assert pr["feedback_ingress_mutation_totals"]["mutated_births"]==3104 and pr["feedback_plasticity_mutation_totals"]["mutated_births"]==3508
    assert pr["modern_query_supply_observed"] is True and pr["downstream_supply_observed"] is pr["joint_supply_observed"] is pr["selection_entry_structural_supply_qualified"] is False
    assert pr["pool_widening"] is pr["horizon_extension"] is pr["generation4_authorized"] is pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["result_canonical_sha256"]=="541dbbd4cba9bbb6468367059a6f6c4167ad8286525c9b6e1e1a2fab1374a5b3" and pr["result_file_sha256"]=="0bcd9ee31e1e99b0e6e78f9fefd431d840b4b40e3ff8f99920d8db4c5110823a"
    assert pr["result_summary_sha256"]=="6f69630d1359842fb2c3cf02621cc0d4212276568d7a7485507deb04155c1f86" and pr["result_summary_file_sha256"]=="8c3296434f718fad6fa5d88c1f344af7f00eccf56c0ac69b3ba5154c6bfaf787"
    s=_json(summary); assert s["summary_sha256"]==pr["result_summary_sha256"] and hashlib.sha256((ROOT/summary).read_bytes()).hexdigest()==pr["result_summary_file_sha256"]
    assert s["interpretation"]["modern_query_supply_observed_under_exact_f1v16_matched_entry"] is True and s["interpretation"]["downstream_supply_observed_under_exact_f1v16_matched_entry"] is False
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="EXACT_F1V16_MATCHED_ENTRY_6144_BIRTHS_QUERY_PRESENT_DOWNSTREAM_ZERO_FIXED_BUDGET"
    assert de["status"]=="QUERY_PRESENT_DOWNSTREAM_ZERO_NO_RESCUE_SOURCE_FIRST_DOWNSTREAM_COMPOSITION_REVIEW_NEXT_SELECTION_HOLD" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]; assert nx["status"] in {
        "PENDING_ZERO_SIM_EXACT_MATCHED_ENTRY_ZERO_DOWNSTREAM_ATTRIBUTION",
        "COMPLETE_ZERO_SIM_EXACT_179XXX_DOWNSTREAM_COMPOSITIONAL_RARITY_GENERIC_HEREDITY_REVIEW_NEXT",
    }
    assert nx["protocol"]["fresh_supply_runs"]==nx["protocol"]["simulation_runs"]==nx["protocol"]["simulation_step_calls"]==0
    assert nx["protocol"]["v0453_final_query_positive"]==78 and nx["protocol"]["v0453_final_downstream_positive"]==nx["protocol"]["v0453_final_joint_positive"]==0
    assert nx["protocol"]["selection_qualification"] is nx["protocol"]["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_EXACT_MATCHED_ENTRY_QUERY_PRESENT_DOWNSTREAM_ZERO_SOURCE_FIRST_REVIEW_NEXT",
        "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
        "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
        "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
        "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.453" in status and "78" in status and "6144" in status and "2048" in status and "0.270.0" in status


def test_v0454_exact_matched_entry_downstream_is_compositionally_sparse_and_routes_to_generic_heredity_review() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_EXACT_F1V16_MATCHED_STANDING_ENTRY_ZERO_DOWNSTREAM_SOURCE_FIRST"
    nxt="REVIEW_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_ALIGNMENT"
    source="docs/迭代/v0.454_exact_f1v16_matched_entry_zero_downstream_source-first审查.md"
    base="studies/d1z_subject_vm_exact_f1v16_matched_entry_zero_downstream_review_v1"
    evid="EVID-SUBJECT-NN-EXACT-F1V16-MATCHED-ENTRY-ZERO-DOWNSTREAM-ATTRIBUTION-REVIEW"
    dec="DEC-SUBJECT-NN-EXACT-F1V16-MATCHED-ENTRY-ZERO-DOWNSTREAM-ATTRIBUTION-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[nxt]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_EXACT_179XXX_DOWNSTREAM_COMPOSITIONAL_RARITY_GENERIC_HEREDITY_REVIEW_NEXT"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0 and pr["formal_digest_exact_sources"]==8
    assert pr["final_axis_marginals"]=={"query":78,"reader":36,"locus":4,"fact":220,"future":4,"downstream":0,"joint":0}
    assert pr["final_axis_combinations"]=={"----":1794,"--F-":218,"R---":30,"R-F-":2,"RL-U":4}
    assert pr["final_query_axis_combinations"]=={"----":71,"--F-":6,"R---":1}
    assert pr["final_three_axis_near_miss_count"]==4
    assert pr["three_axis_near_miss_failure_classes"]==["NO_MODULATION_GATE","NO_FACT_CAUSAL_ROOT","SEPARATED_WITHOUT_CURRENT_TICK_CAUSAL_PATH","NO_FACT_CAUSAL_ROOT"]
    assert abs(pr["fixed_marginal_rlu_fact_expected_overlap"]-0.4296875)<1e-15 and pr["fixed_marginal_rlu_fact_observed_overlap"]==0 and abs(pr["fixed_marginal_rlu_fact_zero_probability"]-0.6345000257493687)<1e-15
    assert abs(pr["fixed_marginal_rlu_query_zero_probability"]-0.8560411852082767)<1e-15
    assert pr["production_field_hosts_independent_role_neutral"] is pr["feedback_plasticity_namespace_isolated"] is pr["compositional_rarity_supported"] is True
    assert pr["hard_incompatibility_supported"] is pr["shared_runtime_change_admitted_now"] is pr["recombination_admitted_now"] is pr["latent_ownership_admitted_now"] is False
    attr=ROOT/f"{base}/attribution.json"; audit=ROOT/f"{base}/source_audit.json"
    assert hashlib.sha256(attr.read_bytes()).hexdigest()==pr["attribution_file_sha256"]=="7d1d0c290cbb6dbf8ee2a7be782d0f370409904a1f2cc8061b78a32cda006c46"
    assert hashlib.sha256(audit.read_bytes()).hexdigest()==pr["source_audit_file_sha256"]=="21d41dbd8608fcb33de8fc142d764315495c867c624a84c965167fbb6aa3cb90"
    a=_json(f"{base}/source_audit.json"); assert a["summary_sha256"]==pr["source_audit_sha256"]=="b05ff81d205199993ee7f2404464950e794ceacc6217d9c8b98689bb0920ede1"
    assert a["candidate_verdicts"]["more_sources_or_generation4_or_rate_tuning"]=="REJECT_RESULT_RESCUE"
    assert a["candidate_verdicts"]["restore_shared_rng_correlation_between_mutation_owners"]=="REJECT_IDENTIFIABILITY_REGRESSION"
    assert a["candidate_verdicts"]["generic_structural_node_gene_linkage_and_recombination_evolvability_design_review"]=="ADMIT_DESIGN_REVIEW_ONLY"
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="EXACT_179XXX_DOWNSTREAM_AXES_COMPOSITIONALLY_SPARSE_INDEPENDENT_FIELD_HOSTS" and ev["findings"]["new_mechanism_admitted"] is False
    assert de["status"]=="NO_SUPPLY_RESCUE_ADMIT_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_DESIGN_REVIEW_ONLY_SELECTION_HOLD" and de["next_p0"]==nxt
    assert dec in manifest["active_decision_ids"] and dec in manifest["recent_decision_ids"]
    nx=experiments[nxt]; npr=nx["protocol"]
    assert nx["status"] in {
        "PENDING_ZERO_SIM_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW",
        "COMPLETE_ZERO_SIM_MINIMAL_GENERIC_NODE_LOCAL_HOST_LINKAGE_ADMITTED_RECOMBINATION_OWNERSHIP_DEFER",
    } and nx["new_mechanism"] is False
    assert npr["simulation_runs"]==npr["simulation_step_calls"]==npr["fresh_supply_runs"]==0 and npr["shared_runtime_change_at_entry"] is False
    assert npr["source_specific_gene_semantics_allowed"] is npr["shared_rng_correlation_allowed"] is npr["latent_ownership_admitted_at_entry"] is npr["recombination_admitted_at_entry"] is npr["selection_qualification"] is npr["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_REVIEW_NEXT",
        "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
        "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
        "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    assert issue["next_experiment_ids"] in ([nxt], ["ENGINEER_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE"], [], ["REVIEW_F1V16_NGLK_MATCHED_STANDING_CONFIG_COMPOSITION_SOURCE_FIRST"], ["ENGINEER_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION"], ["PREREGISTER_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_AUDIT"])
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.454" in status and "36/4/220/4" in status and "FPLA" in status and "0.270.0" in status


def test_v0455_generic_heredity_review_admits_minimal_default_off_node_local_linkage_only() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_GENERIC_STRUCTURAL_GENE_LINKAGE_RECOMBINATION_EVOLVABILITY_ALIGNMENT"
    nxt="ENGINEER_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE"
    source="docs/迭代/v0.455_generic_structural_gene_linkage_recombination_evolvability设计审查.md"
    audit="studies/d1z_subject_vm_generic_structural_gene_linkage_recombination_evolvability_review_v1/source_audit.json"
    evid="EVID-SUBJECT-NN-GENERIC-STRUCTURAL-GENE-LINKAGE-RECOMBINATION-EVOLVABILITY-REVIEW"
    dec="DEC-SUBJECT-NN-GENERIC-STRUCTURAL-GENE-LINKAGE-RECOMBINATION-EVOLVABILITY-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    assert experiments[rid]["next_experiment_ids"]==[nxt]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_MINIMAL_GENERIC_NODE_LOCAL_HOST_LINKAGE_ADMITTED_RECOMBINATION_OWNERSHIP_DEFER"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["birth_request_parent_count"]==1 and pr["cross_parent_recombination_abi_present"] is False
    assert pr["structural_arrays_inherited_together"] is True
    assert pr["two_field_same_host_probability"]==0.125 and pr["two_independent_pair_colocations_probability"]==0.015625
    assert abs(pr["v0454_observed_reader_to_local_locus_fraction"]-(4/36))<1e-15
    assert pr["generic_node_local_host_linkage_admitted"] is True
    assert pr["cross_parent_recombination_admitted"] is pr["latent_ownership_admitted"] is False
    a=_json(audit); assert a["summary_sha256"]==pr["source_audit_sha256"]=="d47ecfacf1ac5cec12a5f0bc2d700e47304f0c2598d3ba60cec174f982c20d41"
    assert hashlib.sha256((ROOT/audit).read_bytes()).hexdigest()==pr["source_audit_file_sha256"]=="30631c3a208e3d931375730056feab7c16a9d3d0b1c2682aca07fa143e66933c"
    assert a["candidate_review"]["generic_node_local_mutation_host_linkage"]["verdict"]=="ADMIT_ENGINEERING"
    assert a["candidate_review"]["cross_parent_recombination_now"]["verdict"]==a["candidate_review"]["latent_ownership_now"]["verdict"]=="DEFER"
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="SINGLE_PARENT_BUNDLE_INHERITANCE_PRESENT_FORMATION_HOSTS_INDEPENDENT_MINIMAL_NODE_LINKAGE_ADMITTED"
    assert de["status"]=="ADMIT_DEFAULT_OFF_GENERIC_NODE_LOCAL_HOST_LINKAGE_ENGINEERING_DEFER_RECOMBINATION_OWNERSHIP_SELECTION_HOLD" and de["next_p0"]==nxt
    eng=experiments[nxt]; ma=eng["mechanism_admission"]; ep=eng["protocol"]
    assert eng["new_mechanism"] is True and eng["status"] in {
        "PENDING_DEFAULT_OFF_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE",
        "IMPLEMENTATION_COMPLETE_FULL_VALIDATION_PENDING",
        "COMPLETE_DEFAULT_OFF_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE_FULL_VALIDATED",
    }
    assert ma["mechanism_kind"]=="birth_mutation_linkage" and ma["unexplained_observation_evidence_ids"]==["EVID-SUBJECT-NN-EXACT-F1V16-MATCHED-ENTRY-ZERO-DOWNSTREAM-ATTRIBUTION-REVIEW"]
    assert "choose node-local mutation hosts independently" in ma["existing_mechanisms_inadequate_reason"]
    assert ma["source_specific"] is ma["query_specific"] is ma["fitness_conditioned"] is ma["new_semantic_owner"] is ma["cross_parent_recombination"] is ma["latent_ownership"] is False
    assert ep["engineering_version_from"]=="0.270.0" and ep["engineering_version_to"]=="0.271.0" and ep["default_enabled"] is False
    assert ep["new_namespace"]=="NGLK" and ep["single_parent_only"] is ep["owner_gate_probabilities_unchanged"] is ep["field_gate_probabilities_unchanged"] is ep["mutation_value_streams_unchanged"] is True
    assert ep["node_expression_probability_zero_required"] is ep["FPLA_namespace_preserved"] is ep["edge_mutation_unlinked"] is ep["specialized_projection_mutation_unlinked"] is ep["full_validation_required"] is True
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT",
        "ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_FULL_VALIDATION_PENDING",
        "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
                "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    if issue["status"]=="ACTIVE_GENERIC_NODE_LOCAL_MUTATION_HOST_LINKAGE_ENGINEERING_NEXT":
        assert issue["next_experiment_ids"]==[nxt]
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.455" in status and "NGLK" in status and "0.270.0" in status and "0.271.0" in status


def test_v0456_generic_node_local_birth_mutation_host_linkage_is_default_off_and_full_gated() -> None:
    from dataclasses import asdict
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="ENGINEER_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE"
    source="docs/迭代/v0.456_generic_node_local_birth_mutation_host_linkage工程实现.md"
    next_review="REVIEW_F1V16_NGLK_MATCHED_STANDING_CONFIG_COMPOSITION_SOURCE_FIRST"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]!=rid
    x=experiments[rid]; pr=x["protocol"]; ma=x["mechanism_admission"]
    assert x["new_mechanism"] is True and ma["mechanism_kind"]=="birth_mutation_linkage"
    assert x["status"] in {
        "IMPLEMENTATION_COMPLETE_FULL_VALIDATION_PENDING",
        "COMPLETE_DEFAULT_OFF_GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE_FULL_VALIDATED",
    }
    assert pr["engineering_version_from"]=="0.270.0" and pr["engineering_version_to"]==pr["engineering_version"]=="0.271.0"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["default_enabled"] is False and pr["new_namespace"]=="NGLK" and pr["single_parent_only"] is True
    assert pr["owner_gate_probabilities_unchanged"] is pr["field_gate_probabilities_unchanged"] is pr["mutation_value_streams_unchanged"] is True
    assert pr["node_expression_probability_zero_required"] is pr["FPLA_namespace_preserved"] is pr["edge_mutation_unlinked"] is pr["specialized_projection_mutation_unlinked"] is True
    assert pr["implementation_complete"] is pr["dedicated_regression_passed"] is True and pr["dedicated_regression_tests_passed"]==6
    assert pr["focused_existing_owner_tests_passed"]==33 and pr["state_and_nglk_tests_passed"]==172
    assert pr["full_validation_required"] is True and pr["full_validation_profile"]=="full" and pr["full_validation_baseline"]=="5841c998"
    assert ma["source_specific"] is ma["query_specific"] is ma["fitness_conditioned"] is ma["new_semantic_owner"] is ma["cross_parent_recombination"] is ma["latent_ownership"] is False
    from se.subject_vm import SubjectVMNodeLocalMutationLinkageConfig, SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA
    assert SubjectVMNodeLocalMutationLinkageConfig().enabled is False and SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA=="generic-node-local-birth-mutation-host-linkage-v1"
    lifecycle=(ROOT/"src/se/subject_vm/lifecycle.py").read_text(encoding="utf-8")
    assert '_MUTATION_NAMESPACE_NODE_GENE_LINKAGE = 0x4E474C4B  # "NGLK"' in lifecycle
    assert '_MUTATION_NAMESPACE_FEEDBACK_PLASTICITY = 0x46504C41  # "FPLA"' in lifecycle
    assert "linked_node_host" in lifecycle and "node_local_mutation_linkage_accounting" in (ROOT/"src/se/subject_vm/runtime.py").read_text(encoding="utf-8")
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    if x["status"]=="IMPLEMENTATION_COMPLETE_FULL_VALIDATION_PENDING":
        assert pr["full_validation_complete"] is pr["full_validation_passed"] is False
    else:
        assert pr["full_validation_complete"] is pr["full_validation_passed"] is True
        assert x["next_experiment_ids"]==[next_review] and next_review in experiments
        nr=experiments[next_review]
        assert nr["status"] in {
            "PENDING_ZERO_SIM_F1V16_NGLK_MATCHED_STANDING_CONFIG_COMPOSITION",
            "COMPLETE_ZERO_SIM_PRODUCTION_F1_CONFIG_IDENTITY_STALE_UNIFIED_PROFILE_ENGINEERING_NEXT",
        }
        assert issue["status"] in {
            "ACTIVE_NGLK_ENGINEERING_COMPLETE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT",
            "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
            "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
            "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
        }
        assert issue["next_experiment_ids"] in ([next_review], ["ENGINEER_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION"], [], ["PREREGISTER_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_AUDIT"] )
        ev=evidence["EVID-SUBJECT-NN-GENERIC-NODE-LOCAL-BIRTH-MUTATION-HOST-LINKAGE-IMPLEMENTATION"]
        de=decisions["DEC-SUBJECT-NN-GENERIC-NODE-LOCAL-BIRTH-MUTATION-HOST-LINKAGE-IMPLEMENTATION"]
        assert ev["status"]=="GENERIC_NODE_LOCAL_BIRTH_MUTATION_HOST_LINKAGE_IMPLEMENTED_DEFAULT_OFF_NGLK_FULL_VALIDATED"
        assert de["status"]=="ACCEPT_DEFAULT_OFF_GENERIC_NODE_LOCAL_HOST_LINKAGE_F1V16_CONFIG_COMPOSITION_REVIEW_NEXT_SELECTION_HOLD" and de["next_p0"]==next_review
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "NGLK" in status and "0.271.0" in status and "0.270.0" in status


def test_v0457_f1v16_nglk_production_config_review_blocks_supply_until_production_profile_integration() -> None:
    import hashlib
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="REVIEW_F1V16_NGLK_MATCHED_STANDING_CONFIG_COMPOSITION_SOURCE_FIRST"
    nxt="ENGINEER_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION"
    audit="studies/d1z_subject_vm_f1v16_nglk_production_config_composition_review_v1/source_audit.json"
    evid="EVID-SUBJECT-NN-F1V16-NGLK-PRODUCTION-CONFIG-COMPOSITION-REVIEW"
    dec="DEC-SUBJECT-NN-F1V16-NGLK-PRODUCTION-CONFIG-COMPOSITION-REVIEW"
    assert experiments_doc["active_experiment_id"]==manifest["active_experiment_id"]==nxt
    assert rid != manifest["active_experiment_id"]
    assert experiments[rid]["next_experiment_ids"]==[nxt]
    x=experiments[rid]; pr=x["protocol"]
    assert x["status"]=="COMPLETE_ZERO_SIM_PRODUCTION_F1_CONFIG_IDENTITY_STALE_UNIFIED_PROFILE_ENGINEERING_NEXT"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["standing_production_to_modern_diff_count"]==pr["ecological_production_to_modern_diff_count"]==42
    assert pr["modern_to_NGLK_diff_count"]==2
    assert pr["production_standing_uses_stale_builder"] is pr["production_ecological_uses_stale_builder"] is True
    assert pr["exact_179xxx_uses_study_local_modern_candidate"] is pr["production_owned_profile_integration_required"] is True
    assert pr["selection_qualification"] is pr["V7_authorized"] is False
    a=_json(audit)
    assert a["summary_sha256"]==pr["source_audit_summary_sha256"]=="b1c987d804ac58c5b09f50953470b2bd71fb4373d999ba3963c5b5e6c7122a88"
    assert hashlib.sha256((ROOT/audit).read_bytes()).hexdigest()==pr["source_audit_file_sha256"]=="7bd33b171977675a9c494d3619f835e4bb89c0ff1873e7da9796b18f26598b37"
    assert a["candidate_verdicts"]["production_owned_unified_subject_vm_mutation_profile_composition_consumed_by_standing_and_ecological"]=="ADMIT_ENGINEERING"
    assert a["candidate_verdicts"]["fresh_supply_or_Selection_before_production_config_integration"]=="BLOCK"
    ev=evidence[evid]; de=decisions[dec]
    assert ev["status"]=="PRODUCTION_F1_STANDING_ECOLOGICAL_STALE_BUILDER_MODERN_NGLK_COMPOSITION_CLEAN_CONFIG_INTEGRATION_REQUIRED"
    assert de["status"]=="ADMIT_PRODUCTION_OWNED_UNIFIED_F1_SUBJECT_VM_PROFILE_ENGINEERING_FRESH_SUPPLY_SELECTION_HOLD" and de["next_p0"]==nxt
    eng=experiments[nxt]; ep=eng["protocol"]
    assert eng["new_mechanism"] is False and eng["status"] in {
        "PENDING_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION",
        "IMPLEMENTATION_COMPLETE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
        "COMPLETE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED",
    }
    assert ep["engineering_version_from"]=="0.271.0" and ep["engineering_version_to"]=="0.272.0"
    assert ep["production_config_authority_integration_only"] is ep["standing_ecological_same_capability_owner_required"] is ep["exact_static_audit_same_owner_required"] is True
    assert ep["preserve_standing_owner_probability"]==0.75 and ep["preserve_ecological_owner_probability"]==0.01
    assert ep["selection_qualification"] is ep["V7_authorized"] is False
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    assert issue["status"] in {
        "ACTIVE_PRODUCTION_F1_UNIFIED_SUBJECT_VM_PROFILE_ENGINEERING_NEXT",
        "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
        "ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT",
    }
    assert issue["next_experiment_ids"] in ([nxt], [], ["PREREGISTER_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_AUDIT"])
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.458" in status and "0.272.0" in status


def test_v0458_production_f1_unified_profile_is_full_gated_and_unblocks_only_fresh_prereg() -> None:
    manifest=_json("state/governance_manifest.json")
    experiments_doc=_json("state/experiment_registry.json")
    experiments={item["id"]:item for item in experiments_doc["experiments"]}
    evidence={item["id"]:item for item in _json("state/evidence_ledger.json")["evidence"]}
    decisions={item["id"]:item for item in _json("state/decision_ledger.json")["decisions"]}
    hypotheses=_json("state/hypothesis_ledger.json")
    rid="ENGINEER_PRODUCTION_F1_UNIFIED_SUBJECT_VM_MUTATION_PROFILE_COMPOSITION"
    prereg="PREREGISTER_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_AUDIT"
    impl_evid="EVID-SUBJECT-NN-PRODUCTION-F1-UNIFIED-SUBJECT-VM-PROFILE-INTEGRATION"
    impl_dec="DEC-SUBJECT-NN-PRODUCTION-F1-UNIFIED-SUBJECT-VM-PROFILE-INTEGRATION"
    assert manifest["active_experiment_id"]==experiments_doc["active_experiment_id"]==rid
    x=experiments[rid]; pr=x["protocol"]
    assert x["new_mechanism"] is False
    assert x["status"] in {
        "IMPLEMENTATION_COMPLETE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING",
        "COMPLETE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED",
    }
    assert pr["engineering_version_from"]=="0.271.0" and pr["engineering_version_to"]==pr["engineering_version"]=="0.272.0"
    assert pr["simulation_runs"]==pr["simulation_step_calls"]==pr["fresh_supply_runs"]==0
    assert pr["production_config_authority_integration_only"] is True and pr["new_neural_semantic_mechanism"] is False and pr["new_semantic_owner"] is False
    assert pr["production_unified_capability_exact_frozen_modern"] is True and pr["production_F1_profiles_exact_v0448_plus_NGLK"] is True
    assert pr["production_profile_dedicated_tests_passed"]==5 and pr["F1_and_microstep_wider_tests_passed"]==44 and pr["world_settlement_ownership_targeted_tests_passed"]==4
    assert pr["world_settlement_batches_preserved"]==["recall_physical","topology_physical","feedback_physical","feedback_plasticity"]
    assert pr["internal_cognition_state_restored_from_primary"] is False and pr["microstep_world_settlement_bug_fixed"] is True
    assert pr["preserve_standing_owner_probability"]==0.75 and pr["preserve_ecological_owner_probability"]==0.01
    assert pr["NGLK_default_off_capability_preserved"] is True and pr["selection_qualification"] is pr["V7_authorized"] is False
    assert pr["full_validation_profile"]=="full" and pr["full_validation_baseline"]=="4fc6c98d"
    for relative, expected in pr["source_sha256"].items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==expected, relative
    blocked=experiments[prereg]
    issue=next(item for item in hypotheses["issues"] if item["issue_id"]=="ISSUE-SUBJECT-ENTITY-LOCAL-COGNITION")
    if x["status"]=="IMPLEMENTATION_COMPLETE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING":
        assert pr["full_validation_complete"] is pr["full_validation_passed"] is False
        assert manifest["next_experiment_ids"]==experiments_doc["next_experiment_ids"]==hypotheses["next_experiment_ids"]==[]
        assert x["next_experiment_ids"]==[]
        assert blocked["status"]=="BLOCKED_PENDING_PRODUCTION_PROFILE_FULL_VALIDATION"
        assert issue["status"]=="ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATION_PENDING" and issue["next_experiment_ids"]==[]
        assert impl_evid not in evidence and impl_dec not in decisions
    else:
        assert pr["full_validation_complete"] is pr["full_validation_passed"] is True
        assert pr["full_validation_completed_batches"]==pr["full_validation_planned_batches"]
        assert pr["full_validation_core_test_files"]>0 and pr["full_validation_shards"]>0
        assert isinstance(pr["full_validation_source_tree_sha256"],str) and len(pr["full_validation_source_tree_sha256"])==64
        assert manifest["next_experiment_ids"]==experiments_doc["next_experiment_ids"]==hypotheses["next_experiment_ids"]==[prereg]
        assert x["next_experiment_ids"]==[prereg]
        assert blocked["status"]=="PENDING_FRESH_EXACT_F1V16_PRODUCTION_UNIFIED_NGLK_MATCHED_STANDING_ENTRY_SUPPLY_PREREGISTRATION"
        assert issue["status"]=="ACTIVE_PRODUCTION_F1_UNIFIED_PROFILE_FULL_VALIDATED_FRESH_MATCHED_STANDING_PREREG_NEXT" and issue["next_experiment_ids"]==[prereg]
        assert impl_evid in evidence and impl_dec in decisions
        assert evidence[impl_evid]["simulation_runs"]==evidence[impl_evid]["simulation_step_calls"]==0
        assert decisions[impl_dec]["next_p0"]==prereg
    status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    assert sum(1 for _ in status.splitlines())<160 and "v0.458" in status and "0.272.0" in status and "NGLK" in status
