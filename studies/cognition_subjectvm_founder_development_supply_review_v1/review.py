from __future__ import annotations

import inspect
import json
from dataclasses import fields
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import load_config
from se.runtime.state import EntityState
from se.subject_vm.config import SubjectVMConfig
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import SubjectVMStorage
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "review.json"
V0910 = ROOT / "studies/subjectvm_natural_depth_supply_mismatch_review_v1/review.json"
EXPECTED_V0910 = "49afc6e24c683efb627a4b5eee4389168a6e099355c0b431564a043f1fdeeb27"
PARAM_COMMIT = "df66061dd4890dfc265a119af7601c1c5d8e3fa4"
PARAM_ASSESSMENT_CANONICAL = "dc1358162c351b4faf53d3ebcbe445b9f7f56284c6b9f1cb5969570395986d74"
PARAM_ASSESSMENT_FILE_SHA256 = "63aca9d11137bf9c7f659f3fbb08cb1d8dfd54d73909999bb6a1712f842deee6"
SCHEMA = "se-subjectvm-founder-development-supply-review-v1"
NEXT = "DESIGN_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_STRUCTURE_INITIALIZATION"


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text())
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _current_founder_facts() -> dict[str, Any]:
    _, _, cfg = v0908.build_candidate()
    entities = EntityState(cfg)
    initial_count = min(24, int(cfg.world.initial_entities))
    initial = np.arange(initial_count, dtype=np.int32)
    genotype = np.asarray(entities.genotype[initial], dtype=np.float32)
    genotype_nonzero = int(np.count_nonzero(genotype))
    genotype_unique_rows = int(np.unique(genotype, axis=0).shape[0]) if genotype.size else 0

    runtime = SubjectVMRuntime.initialize(
        cfg.subject_vm,
        entity_capacity=int(cfg.world.max_entities),
        active_rows=initial,
        entity_ids=entities.entity_id,
        subject_ids=np.where(entities.entity_id > 0, entities.entity_id, np.uint64(1)),
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("mvp_small SubjectVM unexpectedly disabled")

    node_expressed = int(np.count_nonzero(storage.node_expressed[initial]))
    edge_expressed = int(np.count_nonzero(storage.edge_expressed[initial]))
    active_input = int(np.count_nonzero(storage.node_input_port[initial] >= 0))
    active_output = int(np.count_nonzero(storage.node_output_port[initial] >= 0))
    active_trace = int(np.count_nonzero(storage.node_trace_port[initial] >= 0))
    active_feedback = int(np.count_nonzero(storage.node_feedback_port[initial] >= 0))
    active_node_plasticity = int(np.count_nonzero(storage.node_plasticity_flags[initial]))
    active_edge_plasticity = int(np.count_nonzero(storage.plasticity_flags[initial]))

    structural = set(SubjectVMStorage.structural_array_names())
    learned_dynamic = {
        "node_learned_bias_delta",
        "edge_learned_forward_gate_delta",
        "node_eligibility_value",
        "node_eligibility_fast_value",
        "eligibility_value",
        "eligibility_fast_value",
        "node_state",
        "feedback_fact",
    }
    cfg_fields = {field.name for field in fields(SubjectVMConfig)}
    founder_named_fields = sorted(
        name for name in cfg_fields if any(token in name for token in ("founder", "genesis", "initializer", "initialization"))
    )

    entity_source = inspect.getsource(EntityState.__init__)
    svm_init_source = inspect.getsource(SubjectVMRuntime.initialize)
    inherit_source = inspect.getsource(SubjectVMStorage.inherit_structure)

    return {
        "entity_founder_genotype_nonzero_values": genotype_nonzero,
        "entity_founder_genotype_unique_rows": genotype_unique_rows,
        "entity_founder_count": int(initial.size),
        "subjectvm_founder_expressed_nodes": node_expressed,
        "subjectvm_founder_expressed_edges": edge_expressed,
        "subjectvm_founder_active_inputs": active_input,
        "subjectvm_founder_active_outputs": active_output,
        "subjectvm_founder_active_traces": active_trace,
        "subjectvm_founder_active_feedback": active_feedback,
        "subjectvm_founder_active_node_plasticity": active_node_plasticity,
        "subjectvm_founder_active_edge_plasticity": active_edge_plasticity,
        "subjectvm_structural_array_count": len(structural),
        "learned_dynamic_excluded_from_structural": sorted(learned_dynamic - structural),
        "founder_initializer_config_fields": founder_named_fields,
        "entity_source_has_stable_id_keyed_founder_genotype_draw": (
            "self.genotype[idx, trait]" in entity_source
            and "normal(init_ctx, ids" in entity_source
        ),
        "subjectvm_initialize_calls_storage_initialize_rows": "storage.initialize_rows(rows" in svm_init_source,
        "inherit_structure_copies_structural_arrays_only": (
            "for name in self.structural_array_names()" in inherit_source
            and "getattr(self, name)[children] = getattr(self, name)[parents]" in inherit_source
        ),
    }


def build_review() -> dict[str, Any]:
    v0910 = _load_exact(V0910, EXPECTED_V0910)
    founder = _current_founder_facts()
    m = v0910["metrics"]

    param_summary = {
        "source_commit": PARAM_COMMIT,
        "assessment_canonical_sha256": PARAM_ASSESSMENT_CANONICAL,
        "assessment_file_sha256": PARAM_ASSESSMENT_FILE_SHA256,
        "disposition": "HOLD_IMPORTANT_EVIDENCE_NO_RATE_PROMOTION",
        "uniform16_g8_learning_ready": 256,
        "uniform16_g8_integrated": 125,
        "uniform16_integrated_retention": 0.9666666666666667,
        "uniform16_structural_change_fraction": 0.16607666015625,
        "uniform32_g8_integrated": 752,
        "uniform32_structural_change_fraction": 0.3922119140625,
        "uniform64_world_joint": 295,
        "uniform64_world_active_learned_state": 140,
        "uniform64_world_node_learned_l1": 0.08001758903265,
        "uniform64_world_edge_learned_l1": 0.004276426974684,
        "uniform64_structural_change_fraction": 0.744476318359375,
        "production_rate_selected": False,
    }

    facts = {
        "v0910_exact": v0910["canonical_sha256"] == EXPECTED_V0910,
        "natural_world_depth2": int(m["v0909"]["living_max_generation"]) == 2,
        "generic_joint_first_generation28": int(m["v0860_generic_supply"]["earliest_fact_joint_generation"]) == 28,
        "body_policy_founder_genotype_nonzero": founder["entity_founder_genotype_nonzero_values"] > 0,
        "body_policy_founders_structurally_varied": founder["entity_founder_genotype_unique_rows"] > 1,
        "subjectvm_founder_no_expressed_nodes": founder["subjectvm_founder_expressed_nodes"] == 0,
        "subjectvm_founder_no_expressed_edges": founder["subjectvm_founder_expressed_edges"] == 0,
        "subjectvm_founder_no_io_trace_feedback": all(
            founder[key] == 0 for key in (
                "subjectvm_founder_active_inputs",
                "subjectvm_founder_active_outputs",
                "subjectvm_founder_active_traces",
                "subjectvm_founder_active_feedback",
            )
        ),
        "subjectvm_founder_no_plasticity_surface": (
            founder["subjectvm_founder_active_node_plasticity"] == 0
            and founder["subjectvm_founder_active_edge_plasticity"] == 0
        ),
        "subjectvm_has_existing_heritable_structural_surface": founder["subjectvm_structural_array_count"] > 0,
        "learned_dynamic_state_not_heritable_structural": len(founder["learned_dynamic_excluded_from_structural"]) == 8,
        "descendants_copy_existing_structural_surface": founder["inherit_structure_copies_structural_arrays_only"],
        "subjectvm_has_no_founder_initializer_config": founder["founder_initializer_config_fields"] == [],
        "entity_founder_genotype_is_stable_id_keyed": founder["entity_source_has_stable_id_keyed_founder_genotype_draw"],
        "subjectvm_founder_init_is_storage_empty_init": founder["subjectvm_initialize_calls_storage_initialize_rows"],
        "param_branch_selected_no_production_rate": not param_summary["production_rate_selected"],
        "high_rate_can_make_existing_learning_runtime_write": (
            param_summary["uniform64_world_joint"] > 0
            and param_summary["uniform64_world_active_learned_state"] > 0
            and param_summary["uniform64_world_node_learned_l1"] > 0
        ),
        "high_rate_has_large_structural_churn": param_summary["uniform64_structural_change_fraction"] > 0.7,
        "moderate_rate_supply_retains_but_does_not_select_default": (
            param_summary["uniform16_g8_integrated"] > 0
            and param_summary["uniform16_integrated_retention"] > 0.96
            and not param_summary["production_rate_selected"]
        ),
    }

    contracts = {
        "zero_Simulation": True,
        "zero_world_steps": True,
        "zero_births": True,
        "no_rate_promotion": True,
        "no_param_branch_merge": True,
        "U0_empty_founder_remains_science_baseline": True,
        "historical_A1_bootstrap_remains_assisted_control": True,
        "no_task_specific_founder_graph": True,
        "no_SHARE_packet_receiver_EF_metric_in_initializer_admission": True,
        "no_learned_or_dynamic_state_in_founder_heredity": True,
        "no_NGLK_GenomeOrganization_auto_enable": True,
        "no_two_parent_auto_enable": True,
        "founder_mechanism_requires_independent_design_before_implementation": True,
        "Selection_and_fitness_hold": True,
    }

    routes = {
        "KEEP_EMPTY_FOUNDER_AS_ONLY_PRODUCTION_GENESIS": {
            "decision": "REJECT_AS_ONLY_PRODUCTION_ROUTE",
            "reason": "Empty founder remains mandatory U0 science baseline, but current production small worlds reach generation2 while generic joint Learning substrate first appeared at generation28. BODY/policy already starts with stable-ID-keyed heritable variation, so treating SubjectVM empty morphology as the only production founder semantics creates an architecture-level initialization asymmetry.",
        },
        "PROMOTE_STATIC_UNIFORM_MUTATION_RATE": {
            "decision": "REJECT",
            "reason": "Task-neutral PARAM exploration proves the existing Learning runtime can write when generic supply is high, but no rate was selected. The supply gain comes with a strong ongoing structural-churn tradeoff (about16.6% at16x,39.2% at32x,74.4% at64x in the branch calibration).",
        },
        "REUSE_A1_STANDING_OR_RANDOM_BOOTSTRAP_AS_PRODUCTION": {
            "decision": "REJECT",
            "reason": "Historical standing/fixed/random founder scaffolds are assisted source-health controls. Hidden virtual generations or copied fixtures would erase the distinction between a production founder mechanism and an experimental search aid.",
        },
        "ENABLE_TWO_PARENT_OR_GENOME_ORGANIZATION_NOW": {
            "decision": "DEFER",
            "reason": "Recombination and organization operate on existing heritable variation/co-adapted structure. They do not answer the first-founder provisioning asymmetry and must not be activated merely because their shared runtime exists.",
        },
        "ROLE_NEUTRAL_FOUNDER_STRUCTURAL_ALLELE_INITIALIZATION": {
            "decision": "SELECT_FOR_INDEPENDENT_DESIGN",
            "reason": "SubjectVM already owns an explicit stable-locus heritable structural surface that descendants copy while learned/dynamic state resets. The next design should decide whether t=0 founders can receive stable-ID-keyed role-neutral values on this existing surface, with U0 forcing the mechanism off, instead of paying persistent high mutation churn for de-novo provisioning.",
        },
    }

    design_constraints = {
        "scientific_baseline": "U0 forces founder initializer OFF and continues to start from true empty SubjectVM morphology.",
        "production_candidate_status": "New mechanism must be default-off until separate implementation/FULL and scientific activation; this review does not authorize a default change.",
        "scope": "t=0 founder heritable structural base only; no lifetime learned delta, eligibility values, retained dynamic node state, feedback history, Knowledge storage or policy surgery.",
        "identity": "deterministic run-seed + stable entity/subject identity; no outcome/fitness/task/source selection.",
        "semantics": "role-neutral across declared generic structural domains; no SHARE/E/F/packet/receiver-specific port or motif prior.",
        "lifecycle": "descendants continue existing structural inheritance + ordinary low-rate mutation; no hidden standing generations or virtual maturation loop.",
        "architecture_choice": "Compare direct initialization of existing structural alleles against any separate latent germline/development seed; do not duplicate genotype without proving need.",
        "evaluation": "First mechanical target is founder variation/validity/inheritance/dynamic-state reset and task-neutral generation2 supply/churn, not competence or fitness.",
    }

    out = {
        "schema": SCHEMA,
        "status": "FOUNDER_PROVISIONING_ASYMMETRY_IDENTIFIED_ROLE_NEUTRAL_INITIALIZER_DESIGN_SELECTED",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "founder_runtime_facts": founder,
        "parameter_exploration_evidence": param_summary,
        "routes": routes,
        "design_constraints": design_constraints,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "next_component": NEXT,
        "claim_boundary": "Source-first architecture review only. It separates empty-founder U0 external-validity baseline from the unresolved production founder-provisioning role. It does not promote a mutation rate, random scaffold, founder initializer implementation, GenomeOrganization, two-parent heredity, fitness or Selection.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, ok in value["review_contracts"].items() if not ok])
    if value["routes"]["ROLE_NEUTRAL_FOUNDER_STRUCTURAL_ALLELE_INITIALIZATION"]["decision"] != "SELECT_FOR_INDEPENDENT_DESIGN":
        raise RuntimeError("selected route drift")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "founder": value["founder_runtime_facts"],
        "selected": value["routes"]["ROLE_NEUTRAL_FOUNDER_STRUCTURAL_ALLELE_INITIALIZATION"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
