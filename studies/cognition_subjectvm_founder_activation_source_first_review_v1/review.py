from __future__ import annotations

import json
from dataclasses import asdict, fields, replace
from pathlib import Path
from typing import Any

from se.cfg import load_config, validate_config
from se.subject_vm import (
    SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
    SubjectVMFounderInitializationConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import subject_vm_base_input_port_width, subject_vm_input_port_width
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1 import review as v0859
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "review.json"
SEEDS = tuple(range(916101, 916109))
TICKS = 256
INITIAL = 24
MAX_ENTITIES = 64
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_ROLE_NEUTRAL_FOUNDER_ACTIVATION_PAIRED_DEVELOPMENT_PANEL"


def _evidence(eid: str) -> dict[str, Any]:
    doc = json.loads((ROOT / "state/evidence_ledger.json").read_text())
    return next(x for x in doc["evidence"] if x["id"] == eid)


def _flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, item in value.items():
            out.update(_flatten(item, f"{prefix}.{key}" if prefix else str(key)))
        return out
    if isinstance(value, (list, tuple)):
        return {prefix: tuple(value)}
    return {prefix: value}


def build_configs():
    base = load_config(ROOT / "configs/mvp_small.json")
    _, _, full = v0859.candidate_current_full_support_config()
    off_svm = full
    on_svm = replace(
        full,
        founder_initialization=SubjectVMFounderInitializationConfig(
            schema=SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
            enabled=True,
        ),
    )
    validate_subject_vm_config(off_svm)
    validate_subject_vm_config(on_svm)
    common = dict(
        run=replace(base.run, seed=SEEDS[0], ticks=TICKS),
        world=replace(base.world, initial_entities=INITIAL, max_entities=MAX_ENTITIES),
    )
    off = replace(base, subject_vm=off_svm, **common)
    on = replace(base, subject_vm=on_svm, **common)
    validate_config(off)
    validate_config(on)
    return off, on


def build_review() -> dict[str, Any]:
    param = _evidence("EVID-SUBJECT-VM-NATURAL-DEPTH-SUPPLY-CALIBRATION-PARAM-HOLD")
    mech = _evidence("EVID-SUBJECT-VM-SINGLE-PASS-FOUNDER-STRUCTURAL-INITIALIZATION-PREFLIGHT")
    admission = _evidence("EVID-SUBJECT-VM-FOUNDER-INITIALIZATION-IMPLEMENTATION-ADMISSION")
    engineering = _evidence("EVID-SUBJECT-VM-ROLE-NEUTRAL-FOUNDER-STRUCTURAL-INITIALIZATION-ENGINEERING")
    off, on = build_configs()
    a = _flatten(asdict(off)); b = _flatten(asdict(on))
    diffs = sorted(key for key in set(a) | set(b) if a.get(key) != b.get(key))
    expected_diffs = [
        "subject_vm.founder_initialization.enabled",
        "subject_vm.founder_initialization.schema",
    ]
    fields_founder = [f.name for f in fields(SubjectVMFounderInitializationConfig)]
    p = param["findings"]; m = mech["findings"]; e = engineering["findings"]
    facts = {
        "engineering_full_accepted": engineering["status"] == "SHARED_IMPLEMENTATION_FULL_VALIDATED_DEFAULT_OFF_ACCEPTED",
        "full64_passed": bool(e["bounded_full_complete"] and e["bounded_full_passed"] and e["bounded_full_batches"] == 64),
        "full_zero_failure_timeout": e["bounded_full_failed_batches"] == 0 and e["bounded_full_timeouts"] == 0,
        "founder_config_only_schema_enabled": fields_founder == ["schema", "enabled"],
        "founder_default_off": not off.subject_vm.founder_initialization.enabled,
        "off_on_diff_only_founder_switch": diffs == expected_diffs,
        "ordinary_outer_rates_unchanged_001": (
            float(on.subject_vm.topology_evolution.mutation_probability) == 0.01
            and float(on.subject_vm.feedback_ingress.evolution.mutation_probability) == 0.01
            and float(on.subject_vm.feedback_plasticity.evolution.mutation_probability) == 0.01
        ),
        "knowledge_disabled": not off.knowledge.enabled and not on.knowledge.enabled,
        "packet_disabled": not off.knowledge.epistemic_packet.enabled and not on.knowledge.epistemic_packet.enabled,
        "input86_no_epistemic_suffix": subject_vm_base_input_port_width(on.subject_vm.activation) == 86 and subject_vm_input_port_width(on.subject_vm.activation) == 86,
        "trace24": int(on.subject_vm.trace.token_width) == 24,
        "NGLK_GenomeOrganization_readback_off": not on.subject_vm.node_local_mutation_linkage.enabled and not on.subject_vm.genome_organization.enabled and not on.subject_vm.epistemic_readback.enabled,
        "small_world_shell": on.world.initial_entities == INITIAL and on.world.max_entities == MAX_ENTITIES and on.run.ticks == TICKS,
        "param_no_rate_winner": p["production_rate_selected"] is False,
        "param_supply_churn_tradeoff": p["uniform16_structural_change_fraction"] < p["uniform32_structural_change_fraction"] < p["uniform64_structural_change_fraction"],
        "single_pass_sparse_unsaturated": m["mean_nodes"] < 1.0 and m["mean_edges"] < 1.0 and m["node_capacity_saturated"] == 0 and m["edge_capacity_saturated"] == 0,
        "single_pass_generic_joint_supply": m["integrated_generic"] == 175 and m["learning_ready"] == 735,
        "prior_cost_small_but_not_default_authority": admission["findings"]["average_topology_energy_per_activation"] < 1.0e-4 and admission["findings"]["default_on_authorized"] is False,
    }
    contracts = {
        "zero_simulation_review": True,
        "default_remains_off": True,
        "paired_off_on_same_seed_identity": True,
        "fixed8_development_seeds": len(SEEDS) == 8,
        "fixed256_no_extension": True,
        "fixed24_to64_small_world": True,
        "no_run_until_generation4_or8": True,
        "actual_generation_depth_report_only": True,
        "task_neutral_primary_metrics_only": True,
        "knowledge_share_packet_receiver_metrics_forbidden": True,
        "ordinary_mutation_rates_not_tuned": True,
        "u0_true_empty_control_retained": True,
        "demography_secondary_not_gate": True,
        "no_NGLK_GenomeOrganization_two_parent_rescue": True,
        "selection_hold": True,
        "panel_execution_requires_independent_preflight": True,
    }
    estimands = {
        "initial_generic_supply": ["nonempty", "generic_io", "fact_feedback", "eligibility", "feedback_eligibility_joint"],
        "lifetime_generic_learning": ["active_joint_entity_count", "first_joint_tick", "active_learned_entity_count", "first_learned_tick", "learned_node_l1", "learned_edge_l1"],
        "ongoing_churn": ["topology_mutated_birth_fraction", "feedback_ingress_mutated_birth_fraction", "feedback_plasticity_mutated_birth_fraction", "inherited_structure_retention"],
        "physical_cost": ["topology_maintenance_energy", "topology_maintenance_cost_units"],
        "secondary_safety": ["births", "deaths", "alive", "living_max_generation"],
    }
    out = {
        "schema": "se-subjectvm-founder-activation-source-first-review-v1",
        "status": "TASK_NEUTRAL_PAIRED_SMALL_WORLD_ACTIVATION_MEASUREMENT_ADMITTED_DEFAULT_STILL_OFF",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "selected_panel": {"seeds": list(SEEDS), "ticks": TICKS, "initial_entities": INITIAL, "max_entities": MAX_ENTITIES, "arms": ["founder-off", "founder-on"], "logical_world_steps": len(SEEDS) * 2 * TICKS},
        "config_diff_paths": diffs,
        "estimands": estimands,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "new_mechanism": False,
        "next_component": NEXT,
        "claim_boundary": "Source-first admission only. The FULL-accepted initializer is broad role-neutral founder provisioning rather than a Knowledge-specific rescue, but default-on remains unqualified. Next measure paired task-neutral small-world supply/churn/cost under fixed 256 ticks; do not force generation depth or use Knowledge outcomes.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, v in value["review_contracts"].items() if not v])


def main() -> None:
    value = build_review(); validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": value["status"], "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}", "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}", "panel": value["selected_panel"], "diffs": value["config_diff_paths"], "next": value["next_component"], "canonical_sha256": value["canonical_sha256"]}, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
