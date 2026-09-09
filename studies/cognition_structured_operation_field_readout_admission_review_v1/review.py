from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.storage import STORAGE_SCHEMA, SubjectVMStorage
import se.subject_vm.storage as storage_module
import se.subject_vm.recombination as recombination_module
import se.subject_vm.lifecycle as lifecycle_module
import se.subject_vm.runtime as runtime_module
import se.subject_vm.policy_decision_eligibility as policy_eligibility_module
import se.subject_vm.entity_relation_working_set as working_set_module
import se.intents as intents_module
import se.random_api as random_api_module

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("review.json")
PARENT = ROOT / "studies/cognition_structured_operation_field_readout_preflight_v1/preflight.json"
PARENT_SHA = "3cc7cc4736cbe482b3fac38fa8aab2c039c332ba4c85c03e62152d268493a34e"


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def _canonical(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def _current_storage_bytes() -> tuple[int, int]:
    storage = SubjectVMStorage(unified_subject_vm_capability_config(), 1)
    snapshot_names = storage.snapshot_array_names()
    snapshot_bytes = sum(int(np.asarray(getattr(storage, name)).nbytes) for name in snapshot_names)
    all_array_bytes = sum(
        int(value.nbytes)
        for value in vars(storage).values()
        if isinstance(value, np.ndarray)
    )
    return snapshot_bytes, all_array_bytes


def build_review() -> dict[str, object]:
    parent = json.loads(PARENT.read_text(encoding="utf-8"))
    storage_source = inspect.getsource(storage_module)
    recombination_source = inspect.getsource(recombination_module)
    lifecycle_source = inspect.getsource(lifecycle_module)
    runtime_source = inspect.getsource(runtime_module)
    eligibility_source = inspect.getsource(policy_eligibility_module)
    working_set_source = inspect.getsource(working_set_module)
    intents_source = inspect.getsource(intents_module)
    random_source = inspect.getsource(random_api_module)

    snapshot_bytes, current_all_bytes = _current_storage_bytes()
    node_capacity = int(unified_subject_vm_capability_config().total_node_capacity)
    enum_width = 5
    reference_width = 6
    scalar_width = 1
    enabled_width = enum_width + reference_width + scalar_width
    enabled_float_count = node_capacity * enabled_width
    enabled_extra_bytes = enabled_float_count * np.dtype(np.float32).itemsize
    high_scale_entities = 131072
    high_scale_extra_bytes = enabled_extra_bytes * high_scale_entities

    facts = {
        "parent_preflight_exact": parent.get("canonical_sha256") == PARENT_SHA,
        "parent_preflight_facts_30_of_30": parent.get("source_fact_passed") == parent.get("source_fact_total") == 30,
        "parent_preflight_contracts_20_of_20": parent.get("contract_passed") == parent.get("contract_total") == 20,
        "current_storage_schema_v15": STORAGE_SCHEMA == "se-subject-vm-storage-v15",
        "current_runtime_schema_v31": runtime_module.RUNTIME_SCHEMA == "se-subject-vm-runtime-v31",
        "current_project_version_0_291": (
            'version = "0.291.0"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
            and '__version__ = "0.291.0"' in (ROOT / "src/se/__init__.py").read_text(encoding="utf-8")
        ),
        "single_parent_structural_inheritance_is_generic": "for name in self.structural_array_names()" in storage_source,
        "two_parent_node_locus_copies_all_node_structural_fields": "names=child_storage.node_structural_array_names()" in recombination_source,
        "two_parent_copy_boolean_indexes_whole_node_locus": "destination[~from_second] = first[~from_second]" in recombination_source and "destination[from_second] = second[from_second]" in recombination_source,
        "node_disable_has_explicit_structural_neutralization_seam": "def _disable_node" in lifecycle_source,
        "topology_mutation_already_owns_generic_node_readout_fields": "node_output_probability" in lifecycle_source and "node_modulation_probability" in lifecycle_source,
        "founder_initialization_reuses_topology_mutator": "founder_initialization" in runtime_source and "initialize_founder_structures" in runtime_source,
        "policy_eligibility_mark_accumulation_is_additive": "float(slow_values[index]) + float(mark)" in eligibility_source,
        "policy_eligibility_fast_mark_accumulation_is_additive": "float(fast_values[index]) + float(mark)" in eligibility_source,
        "activation_causal_trace_is_runtime_pending_owner": "_pending_policy_causal_trace" in runtime_source,
        "working_set_entity_descriptor_width_is_six": "ENTITY_REFERENCE_FEATURE_NAMES" in working_set_source and len(working_set_module.ENTITY_REFERENCE_FEATURE_NAMES) == 6,
        "working_set_descriptor_names_match_neutral_reference_contract": tuple(working_set_module.ENTITY_REFERENCE_FEATURE_NAMES) == (
            "present", "observed-current", "objective-fact-present", "energy-ratio", "retained-reference", "staleness-fraction"
        ),
        "stable_entity_identity_is_structural_sidecar": "Stable identities remain structural sidecars" in working_set_source,
        "intent_batch_already_has_target_and_argument_fields": all(token in intents_source for token in ("target_entity_id", "argument_coordinates", "argument_values")),
        "policy_target_materialization_already_uses_stable_entity_sidecar": "target_entity_ids" in intents_source and "selected_partner" in intents_source,
        "stateless_random_stream_has_free_post96_namespace": "SUBJECT_OBJECT_MOVEMENT = 96" in random_source,
        "current_snapshot_bytes_per_entity_measured": snapshot_bytes == 3024,
        "current_all_array_bytes_per_entity_measured": current_all_bytes == 3216,
        "full_semantic_reference_is_192_float32_per_entity": enabled_float_count == 192 and enabled_extra_bytes == 768,
        "full_semantic_reference_is_about24pct_current_array_storage": 0.23 < enabled_extra_bytes / current_all_bytes < 0.25,
        "high_scale_enabled_extra_is_96_mib": high_scale_extra_bytes == 96 * 1024 * 1024,
        "zero_width_float32_slab_has_zero_payload_bytes": np.zeros((1, node_capacity, 0), dtype=np.float32).nbytes == 0,
        "three_dimensional_node_slab_is_boolean_locus_copy_compatible": (
            np.zeros((node_capacity, enabled_width), dtype=np.float32)[np.zeros(node_capacity, dtype=bool)].shape[1] == enabled_width
        ),
        "full_width_direct_linear_map_has_192_independent_coefficients": node_capacity * enabled_width == 192,
        "no_world_or_simulation_execution": True,
    }

    ownership_contract = {
        "semantic_owner": "SubjectGraph whole-node structural phenotype",
        "storage_field": "node_structured_operation_field_readout_coeff",
        "storage_shape_disabled": "[entity,node,0] float32",
        "storage_shape_enabled": "[entity,node,12] float32",
        "layout": {
            "enum_slice": [0, 5],
            "reference_slice": [5, 11],
            "scalar_index": 11,
        },
        "enum_descriptor_owner": "fixed physical actuator coordinate identity basis",
        "reference_descriptor_owner": "existing six-value neutral entity working-set view",
        "reference_identity_owner": "stable entity ID structural sidecar only",
        "scalar_owner": "separate bounded final-actuation projection",
        "action_owner": "existing ordinary policy categorical Action sample",
        "intent_and_world_owner": "existing ActionIntentBatch and ordinary settlement",
        "learning_owner": "existing node/edge learned deltas through existing decision causal eligibility + graph-owned feedback plasticity",
        "second_policy_genome": False,
        "second_persistent_learner": False,
        "stable_id_in_semantic_score": False,
    }

    storage_contract = {
        "classification": "CONDITIONAL_FULL_WIDTH_SLAB",
        "disabled_payload_bytes_per_entity": 0,
        "enabled_payload_bytes_per_entity": enabled_extra_bytes,
        "enabled_extra_fraction_of_current_all_arrays": enabled_extra_bytes / current_all_bytes,
        "enabled_131072_entity_extra_bytes": high_scale_extra_bytes,
        "full_float32_expressivity_preserved": True,
        "low_rank_in_first_shared_implementation": False,
        "quantization_in_first_shared_implementation": False,
        "sparse_variable_length_node_storage": False,
        "one_structural_slab_not_three_parallel_gene_blocks": True,
        "old_v15_restore_when_feature_disabled": "zero-width compatibility fill",
        "old_v15_restore_when_feature_enabled": "fail closed; do not synthesize missing heritable coefficients",
        "new_v16_snapshot": "requires slab shape exactly matching configured 0-or-12 width",
    }

    mutation_contract = {
        "owner": "existing generic topology evolution",
        "new_probability": "node_structured_operation_field_readout_probability",
        "new_mutation_scale": False,
        "reuse_gate_mutation_std_and_bounds": True,
        "proposal": "uniformly select one expressed node and one configured coefficient coordinate, then bounded additive mutation",
        "task_or_outcome_conditioning": False,
        "nglk_required": False,
        "founder_initialization": "reuse existing forced generic topology mutation pass",
        "whole_node_recombination": True,
        "lifetime_learned_coefficients": False,
    }

    rng_contract = {
        "new_stream": "SUBJECT_OPERATION_FIELD",
        "proposed_stream_id": 97,
        "ordinary_action_stream_unchanged": True,
        "field_identity": "field ordinal encoded by draw_index/counter identity",
        "reference_sampling": "stable-ID canonical valid-option order then existing categorical kernel",
        "stable_id_in_score": False,
        "outcome_conditioned_resample": False,
        "mutable_rng_state": False,
    }

    credit_contract = {
        "ordinary_action_commit_order": 0,
        "target_field_commit_order": 1,
        "argument_field_commit_order": 2,
        "same_existing_node_edge_policy_eligibility_arrays": True,
        "additive_not_overwrite": True,
        "same_tick_activation_causal_trace_reused": True,
        "target_argument_component_observer_before_accumulation": True,
        "new_persistent_field_eligibility_tensor": False,
        "categorical_score_function_credit_admitted": True,
        "direct_scalar_specific_decision_credit_admitted": False,
        "scalar_first_implementation_boundary": "emit bounded scalar + clip/causal provenance only; do not claim scalar Learning until its delayed-credit scale semantics receive a dedicated mechanical qualification",
    }

    compatibility_contract = {
        "legacy_premask_candidate_route_retained": True,
        "legacy_route_may_supply_hypothetical_evaluation": True,
        "legacy_route_may_not_override_new_final_fields": True,
        "final_field_owner_when_new_schema_enabled": "typed structured operation-field readout after ordinary Action sample",
        "legacy_and_new_final_parameter_owners_compete": False,
        "input_width_86_unchanged": True,
        "thought_token_width_24_unchanged": True,
        "knowledge_packet_bytes_unchanged": True,
        "candidate_context_376d_echo_not_restored": True,
    }

    performance_contract = {
        "full_graph_reruns_per_option": 0,
        "reference_capacity_bound": 5,
        "enum_capacity_bound": 5,
        "host_authoritative_subject_vm_preserved": True,
        "gpu_policy_action_sample_preserved": True,
        "post_action_field_materialization_at_existing_host_intent_boundary": True,
        "per_option_python_graph_execution_forbidden": True,
        "low_rank_only_future_parity_or_declared_approximation_optimization": True,
        "enabled_high_scale_memory_requires_future_optimization_before_large_scale_activation_if_material": True,
    }

    implementation_contract = {
        "classification": "ADMIT_DEFAULT_OFF_SHARED_IMPLEMENTATION",
        "commit_type": "EVOLVE-SUBJECT",
        "version_from": "0.291.0",
        "version_to": "0.292.0",
        "storage_schema_from": "se-subject-vm-storage-v15",
        "storage_schema_to": "se-subject-vm-storage-v16",
        "runtime_schema_from": "se-subject-vm-runtime-v31",
        "runtime_schema_to": "se-subject-vm-runtime-v32",
        "shared_config_default": "disabled",
        "bounded_full_required": True,
        "default_off_behavior_rng_world_cost_exact": True,
        "fresh_science_required_before_implementation": False,
        "fresh_science_authorized_in_this_review": False,
    }

    patch_plan = {
        "new_module": [
            "src/se/subject_vm/structured_operation_field_readout.py owns pure typed query/score/canonical-reference-sample/result batches",
        ],
        "config": [
            "default-off approved typed-field schema; physical widths come from existing fixed ABI, not task config",
            "generic topology evolution gains one role-neutral coefficient-mutation probability and reuses existing gate mutation scale/bounds",
        ],
        "storage": [
            "single float32 node_structured_operation_field_readout_coeff slab with configured width 0 or 12",
            "include slab in whole-node structural and snapshot surfaces; clear/disable/move/clone support",
            "v15->v16 compatibility only zero-fills when typed field is disabled; enabled restore without coefficients fails closed",
        ],
        "heredity": [
            "reuse existing single-parent structural copy and two-parent whole-node origin mask",
            "no second genome and no GenomeOrganization semantic role",
        ],
        "activation_and_credit": [
            "reuse current node state and existing causal tape; no graph rerun per option",
            "generic arbitrary terminal node-state adjoint helper accumulates categorical target/argument marks into existing policy eligibility arrays",
            "Action mark commits first; field components add in fixed ordinal order and retain observer component accounting",
        ],
        "final_actuation": [
            "after canonical Action sample, derive required field schema from physical Action ABI",
            "REFERENCE descriptors are exactly existing six neutral entity working-set values; stable IDs only canonicalize sample order/materialize target sidecar",
            "write selected target/argument/value into existing ActionIntentBatch fields and use existing settlement/provenance",
        ],
        "rng": [
            "add isolated stateless SUBJECT_OPERATION_FIELD stream id 97; Action stream/key unchanged",
        ],
        "compatibility": [
            "86D input, 24D ThoughtToken, Knowledge packet and legacy hypothetical pre-mask route unchanged",
            "new final field owner never competes with legacy final parameter materialization",
        ],
        "validation": [
            "focused config/storage/inheritance/recombination/checkpoint/RNG/permutation/credit/CPU-GPU-boundary tests",
            "impact-required bounded FULL because shared SubjectVM semantics and storage schema change",
        ],
    }

    contracts = {
        "mechanical_preflight_is_sufficient_for_shared_engineering_admission": True,
        "owner_is_whole_node_structural_not_second_policy_genome": not ownership_contract["second_policy_genome"],
        "dynamic_reference_reuses_existing_neutral_six_feature_surface": facts["working_set_entity_descriptor_width_is_six"] and facts["working_set_descriptor_names_match_neutral_reference_contract"],
        "stable_id_remains_score_blind": not ownership_contract["stable_id_in_semantic_score"] and not rng_contract["stable_id_in_score"],
        "final_world_transport_reuses_existing_intent_fields": facts["intent_batch_already_has_target_and_argument_fields"],
        "disabled_dense_payload_is_zero_bytes": storage_contract["disabled_payload_bytes_per_entity"] == 0,
        "enabled_reference_cost_is_explicit_not_hidden": storage_contract["enabled_payload_bytes_per_entity"] == 768 and storage_contract["enabled_131072_entity_extra_bytes"] == 96 * 1024 * 1024,
        "no_low_rank_or_quantization_semantic_substitution": not storage_contract["low_rank_in_first_shared_implementation"] and not storage_contract["quantization_in_first_shared_implementation"],
        "old_enabled_checkpoint_cannot_synthesize_new_heritable_readout": str(storage_contract["old_v15_restore_when_feature_enabled"]).startswith("fail closed"),
        "existing_whole_node_heredity_is_reused": facts["single_parent_structural_inheritance_is_generic"] and facts["two_parent_node_locus_copies_all_node_structural_fields"],
        "generic_topology_mutation_owns_structural_coefficient_variation": mutation_contract["owner"] == "existing generic topology evolution" and not mutation_contract["task_or_outcome_conditioning"],
        "nglk_is_not_required": mutation_contract["nglk_required"] is False,
        "ordinary_action_rng_authority_is_unchanged": rng_contract["ordinary_action_stream_unchanged"] and not rng_contract["mutable_rng_state"],
        "reference_sampling_is_pathwise_slot_permutation_safe_by_structural_order": "stable-ID canonical" in rng_contract["reference_sampling"],
        "field_credit_adds_to_existing_decision_carrier": facts["policy_eligibility_mark_accumulation_is_additive"] and credit_contract["same_existing_node_edge_policy_eligibility_arrays"] and credit_contract["additive_not_overwrite"],
        "target_argument_categorical_credit_is_admitted_without_second_learner": credit_contract["categorical_score_function_credit_admitted"] and not credit_contract["new_persistent_field_eligibility_tensor"],
        "scalar_direct_credit_is_not_overclaimed": credit_contract["direct_scalar_specific_decision_credit_admitted"] is False,
        "legacy_premask_is_control_not_competing_final_owner": compatibility_contract["legacy_premask_candidate_route_retained"] and not compatibility_contract["legacy_and_new_final_parameter_owners_compete"],
        "86d_24d_packet_semantics_stay_unchanged": compatibility_contract["input_width_86_unchanged"] and compatibility_contract["thought_token_width_24_unchanged"] and compatibility_contract["knowledge_packet_bytes_unchanged"],
        "no_per_option_graph_rerun": performance_contract["full_graph_reruns_per_option"] == 0 and performance_contract["per_option_python_graph_execution_forbidden"],
        "host_gpu_boundary_is_reused_not_rearchitected": performance_contract["host_authoritative_subject_vm_preserved"] and performance_contract["gpu_policy_action_sample_preserved"] and performance_contract["post_action_field_materialization_at_existing_host_intent_boundary"],
        "shared_semantics_require_version_storage_runtime_advance_and_full": implementation_contract["version_to"] == "0.292.0" and implementation_contract["storage_schema_to"].endswith("v16") and implementation_contract["runtime_schema_to"].endswith("v32") and implementation_contract["bounded_full_required"],
        "default_off_exact_behavior_rng_world_cost_is_hard_gate": implementation_contract["default_off_behavior_rng_world_cost_exact"],
        "fresh_science_not_required_before_default_off_engineering": implementation_contract["fresh_science_required_before_implementation"] is False,
        "h128_transfer_g_selection_remain_blocked": True,
    }

    result: dict[str, object] = {
        "schema": "se-cognition-structured-operation-field-readout-admission-review-v1",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "ownership_contract": ownership_contract,
        "storage_contract": storage_contract,
        "mutation_contract": mutation_contract,
        "rng_contract": rng_contract,
        "credit_contract": credit_contract,
        "compatibility_contract": compatibility_contract,
        "performance_contract": performance_contract,
        "implementation_contract": implementation_contract,
        "patch_plan": patch_plan,
        "contracts": contracts,
        "contract_passed": sum(bool(v) for v in contracts.values()),
        "contract_total": len(contracts),
        "classification": "STRUCTURED_OPERATION_FIELD_READOUT_SHARED_IMPLEMENTATION_ADMITTED_DEFAULT_OFF_CONDITIONAL_FULL_WIDTH_WHOLE_NODE_SLAB_STORAGE_V16_RUNTIME_V32_VERSION_0_292_CATEGORICAL_CREDIT_ONLY_BOUNDED_FULL_REQUIRED",
        "next_p0": "IMPLEMENT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT",
        "claim_boundary": "Zero-Simulation source-first shared implementation admission. It authorizes a default-off full-semantic-width typed final-actuator field readout owned by whole-node SubjectGraph structure, with stable-ID-blind reference scoring, structural canonical sampling, existing intent/world transport and additive categorical decision credit. It does not qualify direct scalar-specific delayed Learning, E/F cue sufficiency or competence, retire the legacy pre-mask codebook, change 86D/24D/Knowledge packet semantics, or authorize H128/transfer/G/Selection.",
        "source_sha256": {
            path: _sha(path)
            for path in (
                "studies/cognition_structured_operation_field_readout_preflight_v1/preflight.json",
                "src/se/subject_vm/storage.py",
                "src/se/subject_vm/recombination.py",
                "src/se/subject_vm/lifecycle.py",
                "src/se/subject_vm/runtime.py",
                "src/se/subject_vm/policy_decision_eligibility.py",
                "src/se/subject_vm/entity_relation_working_set.py",
                "src/se/intents.py",
                "src/se/random_api.py",
            )
        },
    }
    result["canonical_sha256"] = _canonical(result)
    return result


def validate_review(value: dict[str, object]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError("source facts did not all pass")
    if value["contract_passed"] != value["contract_total"]:
        raise RuntimeError("admission contracts did not all pass")
    body = dict(value)
    expected = body.pop("canonical_sha256")
    if expected != _canonical(body):
        raise RuntimeError("canonical hash drift")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "classification": value["classification"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['contract_passed']}/{value['contract_total']}",
        "enabled_extra_bytes_per_entity": value["storage_contract"]["enabled_payload_bytes_per_entity"],
        "disabled_payload_bytes_per_entity": value["storage_contract"]["disabled_payload_bytes_per_entity"],
        "next": value["next_p0"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
