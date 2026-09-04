from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path[:0] = [str(PROJECT), str(PROJECT / "src")]

from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.subject_vm.profiles import unified_subject_vm_capability_config

SOURCE_REVIEW = PROJECT / "studies/cognition_entity_targeted_movement_unassisted_ecological_topology_supply_budget_review_v1/review.json"
PROFILE_PREFLIGHT = PROJECT / "studies/cognition_subject_vm_input_binding_production_profile_preflight_v1/preflight.json"
SCHEMA = "se-subject-vm-input-binding-operation-source-health-budget-review-v1"
SOURCE_COUNT = 32
ECOLOGICAL_OWNER = 0.01
FIELD = 0.65
TRACE_CHOICES_WITH_DISABLED = 25
EXTERNAL_CURRENT_PORTS = (23, 29, 35, 41)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def at_least_one(p: float, n: int) -> float:
    return 1.0 - (1.0 - p) ** n


def expected_source_support(p: float, schedule: list[int]) -> float:
    return sum(at_least_one(p, n) for n in schedule)


def build_review() -> dict[str, Any]:
    old = json.loads(SOURCE_REVIEW.read_text())
    preflight = json.loads(PROFILE_PREFLIGHT.read_text())
    schedule = [int(v) for v in old["candidate_realistic_neutral_schedule"]["source_balanced_opportunities"]]
    total = sum(schedule)
    if total != 1676 or len(schedule) != SOURCE_COUNT:
        raise RuntimeError("frozen opportunity authority drifted")

    activation = unified_subject_vm_capability_config().activation
    descriptors = subject_vm_input_port_descriptors(activation)
    paths = {int(d.flat_port): tuple(d.path) for d in descriptors}

    def tree_leaf_probabilities(items: dict[int, tuple[str, ...]]) -> dict[int, float]:
        root: dict[str, Any] = {}
        for flat_port, path in items.items():
            node = root
            for component in path:
                node = node.setdefault(component, {})
            node["__leaf__"] = flat_port
        probabilities: dict[int, float] = {}
        def walk(node: dict[str, Any], mass: float) -> None:
            leaf = node.get("__leaf__")
            children = [(k, v) for k, v in node.items() if k != "__leaf__"]
            if leaf is not None:
                if children:
                    raise RuntimeError("descriptor leaf also has children")
                probabilities[int(leaf)] = mass
                return
            if not children:
                raise RuntimeError("empty descriptor branch")
            share = mass / len(children)
            for _, child in sorted(children):
                walk(child, share)
        walk(root, 1.0)
        if len(probabilities) != len(items) or not math.isclose(sum(probabilities.values()), 1.0, abs_tol=1e-12):
            raise RuntimeError("descriptor probability coverage drifted")
        return probabilities

    probs = tree_leaf_probabilities(paths)
    ext_probs = {port: float(probs[port]) for port in EXTERNAL_CURRENT_PORTS}
    external_current_mass = sum(ext_probs.values())
    if not math.isclose(external_current_mass, 1.0 / 30.0, rel_tol=0.0, abs_tol=1e-15):
        raise RuntimeError("external-current schema-tree mass drifted")

    # Generic operation supply is deliberately an outcome-blind gate-level estimand.
    # Presence has priority. The union of independent address/presence field gates is
    # 1-(1-FIELD)^2, but only one realized input structural change is possible per host/birth.
    p_operation_gate = ECOLOGICAL_OWNER * (1.0 - (1.0 - FIELD) ** 2)

    # Task-adjacent ceilings are prestate-specific and must not be added together.
    # absent -> presence-on; present -> presence misses then address-retarget hits.
    p_external_absent = ECOLOGICAL_OWNER * FIELD * external_current_mass
    p_external_present = ECOLOGICAL_OWNER * (1.0 - FIELD) * FIELD * external_current_mass
    p_matching_trace_given_selected_external = FIELD / TRACE_CHOICES_WITH_DISABLED
    p_direct_absent = p_external_absent * p_matching_trace_given_selected_external
    p_direct_present = p_external_present * p_matching_trace_given_selected_external

    review: dict[str, Any] = {
        "schema": SCHEMA,
        "evidence_class": "SOURCE_FIRST_BUDGET_IDENTIFIABILITY_REVIEW",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "fresh_identity_family_selected": False,
        "authorities": {
            "frozen422_budget_review": str(SOURCE_REVIEW.relative_to(PROJECT)),
            "frozen422_budget_review_sha256": sha256_file(SOURCE_REVIEW),
            "production_profile_preflight": str(PROFILE_PREFLIGHT.relative_to(PROJECT)),
            "production_profile_preflight_sha256": sha256_file(PROFILE_PREFLIGHT),
            "production_profile_preflight_canonical": preflight["canonical_sha256"],
            "accepted_birth_opportunities_through_tick1000": total,
            "source_count": SOURCE_COUNT,
            "source_balanced_opportunities": schedule,
            "unlogged_1000_to_1024_tail_inferred": False,
        },
        "accepted_ecological_profile": {
            "topology_owner_probability": ECOLOGICAL_OWNER,
            "address_field_probability": FIELD,
            "presence_field_probability": FIELD,
            "presence_priority": True,
            "max_realized_input_changes_per_host_birth": 1,
            "production_rate_tuning": False,
        },
        "schema_tree_geometry": {
            "external_current_ports": list(EXTERNAL_CURRENT_PORTS),
            "external_current_leaf_probabilities": {str(k): v for k, v in ext_probs.items()},
            "external_current_total_mass": external_current_mass,
            "external_current_one_in_address_proposal": 1.0 / external_current_mass,
            "trace_choices_including_disabled": TRACE_CHOICES_WITH_DISABLED,
        },
        "identifiability": {
            "generic_input_operation_gate": {
                "per_birth_probability": p_operation_gate,
                "expected_events_total": total * p_operation_gate,
                "probability_at_least_one_total": at_least_one(p_operation_gate, total),
                "expected_source_support": expected_source_support(p_operation_gate, schedule),
                "mean_source_support_probability": expected_source_support(p_operation_gate, schedule) / SOURCE_COUNT,
                "primary_source_health_eligible": True,
                "claim_boundary": "gate-level generic operation supply only; realized-change count remains prestate-dependent",
            },
            "external_current_acquisition_absent_prestate_optimistic_ceiling": {
                "per_birth_probability": p_external_absent,
                "expected_events_total": total * p_external_absent,
                "probability_at_least_one_total": at_least_one(p_external_absent, total),
                "expected_source_support": expected_source_support(p_external_absent, schedule),
                "primary_gate_eligible": False,
            },
            "external_current_retarget_present_prestate_ceiling": {
                "per_birth_probability": p_external_present,
                "expected_events_total": total * p_external_present,
                "probability_at_least_one_total": at_least_one(p_external_present, total),
                "expected_source_support": expected_source_support(p_external_present, schedule),
                "primary_gate_eligible": False,
            },
            "direct_external_current_matching_trace_absent_prestate_ceiling": {
                "per_birth_probability": p_direct_absent,
                "expected_events_total": total * p_direct_absent,
                "probability_at_least_one_total": at_least_one(p_direct_absent, total),
                "expected_source_support": expected_source_support(p_direct_absent, schedule),
                "primary_gate_eligible": False,
            },
            "direct_external_current_matching_trace_present_prestate_ceiling": {
                "per_birth_probability": p_direct_present,
                "expected_events_total": total * p_direct_present,
                "probability_at_least_one_total": at_least_one(p_direct_present, total),
                "expected_source_support": expected_source_support(p_direct_present, schedule),
                "primary_gate_eligible": False,
            },
            "prestate_paths_are_mutually_exclusive": True,
            "prestate_specific_ceilings_must_not_be_summed": True,
        },
        "decision": {
            "generic_operation_source_health_preregistration_authorized": True,
            "budget_authority": "exact frozen422 accepted-birth mass through logged tick1000: 1676 source-balanced opportunities",
            "primary_estimand": "source support for at least one ecological topology-owner hit with at least one input operation field gate hit",
            "secondary_estimands": [
                "realized presence/address/suppressed/no-op accounting",
                "external-current address acquisition/retarget as non-gating sidecars",
                "matching entity-reference trace direct motif as non-gating sidecar",
            ],
            "rare_motif_primary_gate_authorized": False,
            "inverse_positive_budget_expansion_authorized": False,
            "fresh_identity_family_selected": False,
            "next_p0": "PREREGISTER_GENERIC_SUBJECT_VM_INPUT_BINDING_OPERATION_ECOLOGICAL_SOURCE_HEALTH",
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "classification": "GENERIC_INPUT_OPERATION_SOURCE_HEALTH_IDENTIFIABLE_AT_REALISTIC_BIRTH_MASS_TASK_MOTIFS_NON_GATING_PREREGISTRATION_NEXT",
    }
    review["canonical_sha256"] = canonical_sha256(review)
    return review


def main() -> None:
    out = build_review()
    (STUDY / "review.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"canonical_sha256": out["canonical_sha256"], "classification": out["classification"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
