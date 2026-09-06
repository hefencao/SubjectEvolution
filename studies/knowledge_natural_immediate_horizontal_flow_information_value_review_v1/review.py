from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.subject_vm import (
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
)
from se.subject_vm.config import subject_vm_input_port_width
from studies.knowledge_natural_immediate_horizontal_flow_observer_preflight_v1.preflight import (
    composed_immediate_cfg,
)

ROOT = Path(__file__).resolve().parents[2]
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_ADDRESS_PROFILE_COMPOSITION"
CLASSIFICATION = (
    "FRESH_NATURAL_HORIZONTAL_PANEL_BLOCKED_BY_ADDRESS_PROFILE_COMPOSITION_DEBT_"
    "ACCEPTED_111D_OPERATION_FACTORIZED_PROFILE_PREFLIGHT_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _load(path: str) -> dict[str, Any]:
    return json.loads((ROOT / path).read_text())


def _evidence(evidence: dict[str, Any], evidence_id: str) -> dict[str, Any]:
    return next(item for item in evidence["evidence"] if item["id"] == evidence_id)


def build_review() -> dict[str, Any]:
    evidence = _load("state/evidence_ledger.json")
    v0755 = _load(
        "studies/knowledge_natural_immediate_horizontal_flow_observer_preflight_v1/preflight.json"
    )
    v0629 = _load(
        "studies/knowledge_post_86d_immediate_packet_causal_panel_preregistration_review_v1/review.json"
    )
    v0623 = _evidence(
        evidence, "EVID-SUBJECT-KNOWLEDGE-POST-86D-EPISTEMIC-ADDRESSABILITY-DESIGN"
    )
    v0626 = _evidence(
        evidence, "EVID-SUBJECT-KNOWLEDGE-POST-86D-EPISTEMIC-ADDRESSABILITY-ENGINEERING"
    )
    v0562 = _evidence(
        evidence, "EVID-SUBJECT-NN-INPUT-BINDING-OPERATION-PRODUCTION-RATE-AUTHORITY-REVIEW"
    )
    v0563 = _evidence(
        evidence, "EVID-SUBJECT-NN-INPUT-BINDING-PRODUCTION-PROFILE-PREFLIGHT"
    )
    v0567 = _evidence(
        evidence, "EVID-SUBJECT-NN-INPUT-BINDING-OPERATION-ECOLOGICAL-SOURCE-HEALTH-ASSESSMENT"
    )
    v0632 = _evidence(
        evidence, "EVID-SUBJECT-KNOWLEDGE-POST-86D-IMMEDIATE-PACKET-CAUSAL-PANEL-ASSESSMENT"
    )

    p = f1.Parameters()
    standing = f1._subject_vm_config(
        p, plasticity_enabled=True, mutation_profile="standing"
    )
    ecological = f1._subject_vm_config(
        p, plasticity_enabled=True, mutation_profile="ecological"
    )
    immediate = composed_immediate_cfg(seed=1, p=p).subject_vm

    standing_topology = standing.topology_evolution
    ecological_topology = ecological.topology_evolution
    immediate_topology = immediate.topology_evolution

    source_facts = {
        "v0755_preflight_exact": v0755["canonical_sha256"]
        == "7674d5cc32aa35170d7173730c3633415c5836ec62fa612a860ed7884325f221",
        "v0755_observer_exact_parity": bool(
            v0755["natural_development"]["exact_record_parity"]
        ),
        "v0755_development_zero_address_is_not_prevalence_gate": bool(
            v0755["natural_development"]["natural_packet_positive_required_for_preflight"]
            is False
        ),
        "operation_factorization_rate_authority_exists": (
            v0562["findings"]["presence_field_probability"] == 0.65
            and v0562["findings"]["address_field_probability"] == 0.65
            and v0562["findings"]["standing_owner_probability"] == 0.75
            and v0562["findings"]["ecological_owner_probability"] == 0.01
        ),
        "operation_profile_mechanically_qualified": v0563["status"]
        == "PRODUCTION_PROFILE_COMPOSITION_MECHANICALLY_QUALIFIED",
        "operation_ecological_source_health_qualified": (
            v0567["findings"]["source_support_count"] == 13
            and v0567["findings"]["source_count"] == 32
            and v0567["findings"]["profile_reference_5pct_floor"] == 7
        ),
        "epistemic_descriptor_shared_full_accepted": (
            v0626["findings"]["accepted"] is True
            and v0626["findings"]["operations_birth_epistemic_reachability"] is True
            and v0626["findings"]["enabled_epistemic_total_width"] == 111
        ),
        "controlled_immediate_causal_penetration_robust": (
            v0632["findings"]["classification"] == "ROBUST"
            and v0632["findings"]["presence_support"] == 15
            and v0632["findings"]["token_support"] == 16
            and v0632["findings"]["token_content_support"] == 16
        ),
        "flat_epistemic_candidate_previously_rejected_for_width_coupling": (
            v0623["findings"]["flat_candidate_verdict"]
            == "REJECT_WIDTH_COUPLED_INTERNAL_FLATNESS"
        ),
        "v0629_controlled_supply_used_operations_profile": (
            v0629["supply"]["presence_total"] == 50
            and v0629["supply"]["token_unique_after_presence_dedup"] == 53
        ),
        "current_f1_standing_width_is86": subject_vm_input_port_width(standing.activation) == 86,
        "current_f1_standing_epistemic_ingress_disabled": not standing.activation.epistemic_ingress.enabled,
        "current_f1_standing_still_legacy_flat": (
            standing_topology.node_input_address_mutation_schema == "legacy-flat-v1"
            and standing_topology.node_input_presence_probability == 0.0
        ),
        "current_f1_ecological_base_still_legacy_flat": (
            subject_vm_input_port_width(ecological.activation) == 86
            and ecological_topology.node_input_address_mutation_schema == "legacy-flat-v1"
            and ecological_topology.node_input_presence_probability == 0.0
        ),
        "v0755_immediate_runtime_width_is111": subject_vm_input_port_width(immediate.activation) == 111,
        "v0755_immediate_ecological_still_legacy_flat": (
            immediate_topology.node_input_address_mutation_schema == "legacy-flat-v1"
            and immediate_topology.node_input_presence_probability == 0.0
        ),
        "accepted_operations_schema_is_available": bool(
            SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA
            == "schema-factorized-operations-v1"
        ),
    }

    diagnosis = {
        "development_zero_address": "NOT_A_NATURAL_NEGATIVE",
        "standing_supply": (
            "COMPOSITION_GAP: _prime_learning_standing_variation constructs the historical 86D "
            "F1 standing config directly, so Knowledge-ON founders cannot receive accepted epistemic "
            "addresses from the standing bootstrap."
        ),
        "ecological_supply": (
            "AUTHORITY_MISMATCH: immediate Knowledge-ON runtime is111D but still uses legacy-flat-v1; "
            "flat sampling can mechanically hit epistemic ports, but that path was explicitly rejected "
            "as the long-term addressability authority."
        ),
        "accepted_resolution": (
            "Compose the already-FULL-accepted operations schema with existing generic rate anchors: "
            "standing/ecological owner incidence0.75/0.01, presence/address field gates0.65/0.65, "
            "old disable-q0, and the accepted111D epistemic descriptor."
        ),
        "network_or_architecture_defect_claim": False,
        "mutation_rate_insufficiency_claim": False,
        "fresh_population_claim": False,
    }

    candidate_disposition = {
        "run_fresh_panel_on_current_v0755_profile": {
            "decision": "REJECT",
            "reason": (
                "A negative or sparse receiver-address result would mix natural formation with a known "
                "profile-authority mismatch: founders start from86D standing variation and ecological "
                "births use legacy-flat rather than the accepted operations authority."
            ),
        },
        "raise_mutation_rate_or_preplant_epistemic_addresses": {
            "decision": "REJECT",
            "reason": (
                "Generic operation rates are already source-authorized and fresh source-health qualified; "
                "preplanting or retuning would answer a different question."
            ),
        },
        "treat_legacy_flat111_as_natural_authority": {
            "decision": "REJECT",
            "reason": (
                "v0.623 explicitly rejected flat epistemic sampling as width-coupled; it remains compat/control."
            ),
        },
        "compose_accepted_operations_profile_for_knowledge_on": {
            "decision": "SELECT_NEXT",
            "reason": (
                "This reuses already accepted mechanism, rates and111D descriptor and repairs only the "
                "experiment activation composition before fresh science."
            ),
        },
    }

    next_contract = {
        "zero_simulation": True,
        "no_fresh_identity_selected": True,
        "no_shared_runtime_change_expected": True,
        "reuse_operations_schema_no_new_mutation_mechanism": True,
        "reuse_presence_address_rates_065": True,
        "reuse_standing_owner075_ecological_owner001": True,
        "enable111d_epistemic_descriptor_in_standing_composition": True,
        "enable111d_epistemic_descriptor_in_ecological_composition": True,
        "legacy_flat_remains_compat_not_natural_authority": True,
        "later_readback_remains_disabled": True,
        "no_mutation_rate_rescue": True,
        "no_preplanted_positive_receiver": True,
        "mechanical_preflight_before_fresh_preregistration": True,
        "fresh_panel_denominators_must_be_outcome_independent": True,
        "utility_fitness_selection_v7_hold": True,
    }

    out = {
        "schema": "se-natural-immediate-horizontal-flow-information-value-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "diagnosis": diagnosis,
        "candidate_disposition": candidate_disposition,
        "next_preflight_contract": next_contract,
        "next_contract_passed": sum(map(bool, next_contract.values())),
        "next_contract_total": len(next_contract),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "new_mechanism_admitted": False,
        "shared_runtime_change": False,
        "intervention_authorized": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_review()
    Path(__file__).with_name("review.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "source_fact_passed",
                    "source_fact_total",
                    "diagnosis",
                    "candidate_disposition",
                    "next_contract_passed",
                    "next_contract_total",
                    "classification",
                    "next_component",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
