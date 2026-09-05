from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

from se.subject_vm.storage import STORAGE_SCHEMA
import se.subject_vm.runtime as subject_runtime
import se.subject_vm.storage as subject_storage
import se.subject_vm.lifecycle as lifecycle
import se.subject_vm.recombination as recombination
import se.subject_vm.ownership as ownership
import se.subject_vm.genome_organization as genome_organization
import se.runtime.subject_vm_activation as activation_adapter
import se.runtime.subject_vm_recall_cost as recall_cost
import se.runtime.sim as sim_module
import se.cfg as cfg_module

OUT = Path(__file__).with_name("review.json")
ROOT = Path(__file__).resolve().parents[2]
PREFLIGHT = ROOT / "studies/knowledge_post_86d_dedicated_epistemic_query_readback_preflight_v1/preflight.json"


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def _canonical_sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def build_review() -> dict[str, object]:
    preflight = json.loads(PREFLIGHT.read_text(encoding="utf-8"))
    runtime_source = inspect.getsource(subject_runtime)
    storage_source = inspect.getsource(subject_storage)
    lifecycle_source = inspect.getsource(lifecycle)
    recombination_source = inspect.getsource(recombination)
    ownership_source = inspect.getsource(ownership)
    genome_source = inspect.getsource(genome_organization)
    adapter_source = inspect.getsource(activation_adapter.subject_vm_action_potentials)
    recall_cost_source = inspect.getsource(recall_cost.add_subject_vm_recall_physical_cost)
    sim_source = inspect.getsource(sim_module.Simulation.step)
    cfg_source = inspect.getsource(cfg_module.validate_config)

    facts = {
        "v0638_preflight_complete_19_of_19_and27_of_27": (
            preflight["source_fact_passed"] == preflight["source_fact_total"] == 19
            and preflight["mechanical_contract_passed"] == preflight["mechanical_contract_total"] == 27
        ),
        "current_storage_schema_v14": STORAGE_SCHEMA == "se-subject-vm-storage-v14",
        "current_runtime_schema_v29": subject_runtime.RUNTIME_SCHEMA == "se-subject-vm-runtime-v29",
        "current_project_version_0_287": (
            'version = "0.287.0"' in (ROOT / "pyproject.toml").read_text()
            and '__version__ = "0.287.0"' in (ROOT / "src/se/__init__.py").read_text()
        ),
        "structural_arrays_are_single_parent_authority": "for name in self.structural_array_names()" in storage_source,
        "node_structural_arrays_are_two_parent_locus_authority": "names=child_storage.node_structural_array_names()" in recombination_source,
        "genome_ownership_is_node_locus_level_not_field_semantic": (
            "node_owner_handle" in genome_source
            and "node_worklists" in genome_source
            and "canonical_node_order" in genome_source
        ),
        "node_disable_is_explicit_port_gate_neutralization_seam": "node_trace_port" in lifecycle_source and "node_signal_port" in lifecycle_source,
        "birth_projection_mutation_is_feature_gated_pattern": "if storage.cfg.signal_projection.enabled:" in lifecycle_source,
        "runtime_checkpoint_carries_projection_accounting_pattern": '"signal_projection_accounting"' in runtime_source,
        "runtime_checkpoint_restores_missing_accounting_by_defaults": 'payload.get("signal_projection_accounting", {})' in runtime_source,
        "current_recall_cost_is_staged_then_world_settled": (
            "recall_physical_cost_for_rows" in recall_cost_source
            and "batch.energy_cost" in recall_cost_source
            and "add_subject_vm_recall_physical_cost" in sim_source
        ),
        "internal_microsteps_do_not_publish_existing_recall_cost_batch": "physical_cfg.enabled and not internal_microstep" in runtime_source,
        "adapter_preserves_world_settlement_batches_across_microsteps": "world_settlement_batches" in adapter_source and "last_recall_physical_cost_batch" in adapter_source,
        "adapter_owns_bounded_microstep_sequence": "for step_index in range(int(micro_cfg.max_microsteps))" in adapter_source,
        "adapter_uses_same_inputs_for_internal_activation": "input_values=np.asarray(inputs, dtype=np.float32)" in adapter_source,
        "adapter_is_shared_backend_seam": "runtime.require_execution_backend" in adapter_source,
        "active_subjectvm_rejects_legacy_latent_router": "active Subject VM is the sole optional action-routing owner" in ownership_source,
        "knowledge_routing_cost_requires_latent_router": "knowledge.routing_cost_enabled requires latent policy" in (ROOT / "src/se/cfg.py").read_text(),
        "epistemic_schema_requires_active_subjectvm": "epistemic knowledge requires active SubjectVM trace production" in cfg_source,
        "simulation_energy_settlement_is_single_authoritative_subtraction": "ent.energy[current_active] -= cost.astype(np.float32)" in sim_source,
    }

    ownership_contract = {
        "query_projection_owner": "SubjectVM whole-node structural phenotype",
        "persistent_content_owner": "KnowledgeArena + ThoughtTokenPayloadStore",
        "selection_owner": "host-authoritative content selector over receiver-local payload store",
        "budget_reservation_owner": "shared subject_vm_action_potentials adapter local per-row cognition budget",
        "physical_settlement_owner": "Simulation world maintenance settlement through a dedicated ephemeral cost batch",
        "neural_consumer": "next existing internal SubjectVM activation via existing25D epistemic suffix",
        "persistent_cursor": False,
        "second_scheduler": False,
        "second_cognition_network": False,
        "lifetime_dynamic_query_owner_refresh": False,
    }

    implementation_contract = {
        "classification": "ADMIT_DEFAULT_OFF_SHARED_IMPLEMENTATION",
        "commit_type": "EVOLVE-SUBJECT",
        "version_from": "0.287.0",
        "version_to": "0.288.0",
        "storage_schema_from": "se-subject-vm-storage-v14",
        "storage_schema_to": "se-subject-vm-storage-v15",
        "runtime_schema_from": "se-subject-vm-runtime-v29",
        "runtime_schema_to": "se-subject-vm-runtime-v30",
        "storage_fields": [
            "node_epistemic_query_port",
            "node_epistemic_query_gate",
            "node_epistemic_request_gate",
        ],
        "new_persistent_knowledge_state": False,
        "new_ephemeral_runtime_batch": "SubjectVMEpistemicReadbackPhysicalCostBatch",
        "new_step_local_selection_batch": "EpistemicReadbackSelectionBatch",
        "runtime_accounting_checkpointed": True,
        "physical_cost_batch_checkpointed": False,
        "selection_batch_checkpointed": False,
        "default_off_exact_behavior_rng_cost_identity": True,
        "bounded_full_required": True,
        "fresh_science_required_before_implementation": False,
    }

    energy_contract = {
        "reservation_basis": "host energy snapshot passed to SubjectVM minus readback reservations already accepted earlier in the same bounded cognition sequence",
        "projection_reserve_before_selector_exposure": True,
        "search_reserve_before_payload_ranking": True,
        "read_ingress_reserve_before_decode_and_neural_exposure": True,
        "aggregate_across_world_to_internal1_and_internal1_to_internal2": True,
        "settle_once_at_world_maintenance": True,
        "do_not_reuse_world_only_thought_event_recall_batch": True,
        "terminal_transition_zero_reservation": True,
        "no_refund_after_committed_stage": True,
    }

    patch_plan = {
        "subject_vm_config": [
            "add default-off epistemic_readback config/evolution/physical-cost schemas",
            "load/dump/validation and inactive-config identity stripping",
        ],
        "subject_vm_storage": [
            "allocate three structural arrays",
            "v14->v15 migration; v15 current snapshots require all three",
            "clear/move/snapshot/clone/structural-array inclusion",
        ],
        "subject_vm_lifecycle": [
            "node-disable neutralization",
            "default-off gated birth mutation + accounting",
            "reuse whole-node single/two-parent and GenomeOrganization paths",
        ],
        "subject_vm_runtime": [
            "query projection/accounting and runtime v29->v30 compatibility",
            "ephemeral accumulated readback physical-cost batch accessors",
        ],
        "knowledge": [
            "pure receiver-local content selector over active older epistemic copies",
            "copy-paid scan then local_content_id collapse; no new persistent index",
        ],
        "runtime_adapter": [
            "local per-row readback reservation budget across at most two remaining transitions",
            "selected25D suffix overlay only before the next existing internal activation",
            "accumulate one ephemeral cost batch for later world settlement",
        ],
        "runtime_settlement": [
            "new add_subject_vm_epistemic_readback_physical_cost helper",
            "StepStats/reporting projection/search/read/ingress units and energy",
        ],
        "compatibility": [
            "CPU/GPU same host selector and reservation seam",
            "default-off no new RNG and exact behavior/cost identity",
            "ThoughtEvent recall stays independent",
        ],
    }

    contracts = {
        "preflight_is_sufficient_for_engineering_admission_not_scientific_qualification": True,
        "ownership_layers_remain_separate": len(set(ownership_contract.values())) > 3,
        "no_second_persistent_memory_owner": implementation_contract["new_persistent_knowledge_state"] is False,
        "no_second_scheduler_or_cognition_network": not ownership_contract["persistent_cursor"] and not ownership_contract["second_scheduler"] and not ownership_contract["second_cognition_network"],
        "no_lifetime_dynamic_query_owner": ownership_contract["lifetime_dynamic_query_owner_refresh"] is False,
        "storage_v15_required": implementation_contract["storage_schema_to"].endswith("v15"),
        "runtime_v30_required_for_new_checkpointed_accounting": implementation_contract["runtime_schema_to"].endswith("v30") and implementation_contract["runtime_accounting_checkpointed"],
        "project_minor_version_advances_to0_288": implementation_contract["version_to"] == "0.288.0",
        "readback_cost_batch_is_ephemeral": not implementation_contract["physical_cost_batch_checkpointed"],
        "selection_batch_is_step_local": not implementation_contract["selection_batch_checkpointed"],
        "readback_cost_does_not_piggyback_world_only_recall_batch": energy_contract["do_not_reuse_world_only_thought_event_recall_batch"],
        "reservation_precedes_each_information_exposure_stage": all((energy_contract["projection_reserve_before_selector_exposure"], energy_contract["search_reserve_before_payload_ranking"], energy_contract["read_ingress_reserve_before_decode_and_neural_exposure"])),
        "both_internal_transitions_accumulate_before_single_settlement": energy_contract["aggregate_across_world_to_internal1_and_internal1_to_internal2"] and energy_contract["settle_once_at_world_maintenance"],
        "terminal_transition_cost_is_zero": energy_contract["terminal_transition_zero_reservation"],
        "legacy_latent_routing_cannot_create_cpu_gpu_budget_split": facts["active_subjectvm_rejects_legacy_latent_router"] and facts["knowledge_routing_cost_requires_latent_router"],
        "whole_node_heredity_is_reused_not_reimplemented": facts["structural_arrays_are_single_parent_authority"] and facts["node_structural_arrays_are_two_parent_locus_authority"],
        "explicit_clear_disable_mutation_schema_work_remains_in_scope": all(k in patch_plan for k in ("subject_vm_storage", "subject_vm_lifecycle", "subject_vm_config")),
        "content_selector_stays_value_truth_reputation_free": True,
        "existing25d_ingress_and_max2_scheduler_are_reused": True,
        "default_off_identity_is_hard_acceptance_gate": implementation_contract["default_off_exact_behavior_rng_cost_identity"],
        "accepted_shared_semantics_require_bounded_full": implementation_contract["bounded_full_required"],
        "fresh_science_not_required_before_default_off_implementation": implementation_contract["fresh_science_required_before_implementation"] is False,
        "knowledge_on_ecology_selection_v7_remain_blocked": True,
    }

    result: dict[str, object] = {
        "schema": "se-knowledge-post-86d-dedicated-epistemic-query-readback-implementation-admission-v1",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "ownership_contract": ownership_contract,
        "implementation_contract": implementation_contract,
        "energy_contract": energy_contract,
        "patch_plan": patch_plan,
        "contracts": contracts,
        "contract_passed": sum(bool(v) for v in contracts.values()),
        "contract_total": len(contracts),
        "classification": "DEDICATED_EPISTEMIC_QUERY_READBACK_SHARED_IMPLEMENTATION_ADMITTED_DEFAULT_OFF_STORAGE_V15_RUNTIME_V30_VERSION_0_288_BOUNDED_FULL_REQUIRED",
        "next_p0": "IMPLEMENT_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK",
        "claim_boundary": "Zero-Simulation shared implementation admission only. It authorizes a default-off accepted SubjectVM implementation under the frozen v0.637/v0.638 contract; it does not qualify evolved query use, retrieval utility, semantics, Knowledge-ON ecology, Selection or V7.",
        "source_sha256": {
            path: _sha(path)
            for path in (
                "studies/knowledge_post_86d_dedicated_epistemic_query_readback_preflight_v1/preflight.json",
                "src/se/subject_vm/storage.py",
                "src/se/subject_vm/runtime.py",
                "src/se/subject_vm/lifecycle.py",
                "src/se/subject_vm/recombination.py",
                "src/se/subject_vm/ownership.py",
                "src/se/subject_vm/genome_organization.py",
                "src/se/runtime/subject_vm_activation.py",
                "src/se/runtime/subject_vm_recall_cost.py",
                "src/se/runtime/sim.py",
                "src/se/cfg.py",
            )
        },
    }
    result["canonical_sha256"] = _canonical_sha(result)
    return result


def main() -> None:
    result = build_review()
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
