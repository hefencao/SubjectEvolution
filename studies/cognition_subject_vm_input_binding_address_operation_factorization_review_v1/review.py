from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-cognition-subject-vm-input-binding-address-operation-factorization-review-v1"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _text(rel: str) -> str:
    return (PROJECT / rel).read_text(encoding="utf-8")


def build_review() -> dict[str, Any]:
    storage = _text("src/se/subject_vm/storage.py")
    activation = _text("src/se/subject_vm/activation.py")
    lifecycle = _text("src/se/subject_vm/lifecycle.py")
    binding = _text("src/se/subject_vm/binding.py")
    safety = _text("src/se/subject_vm/update_safety.py")
    topology = _text("src/se/subject_vm/topology_evolution.py")
    recombination = _text("src/se/subject_vm/recombination.py")
    v557 = _text("docs/迭代/v0.557_generic_subject_vm_schema_factorized_input_address_production_activation_pruning_authority_source-first审查.md")
    sg06a_target = json.loads(
        (PROJECT / "protocols/targets/subject_vm_topology_evolution_sg06a_source_health_v1.json").read_text(encoding="utf-8")
    )

    source_facts = {
        "flat_port_and_gate_are_heritable_node_fields": (
            '"node_input_port"' in storage and '"node_input_gate"' in storage and "node_structural_array_names" in storage
        ),
        "minus_one_is_current_no_address_encoding": "self.node_input_port = np.full((e, n), -1" in storage,
        "zero_gate_is_zero_forward_contribution": "input_contribution = input_gate * input_value" in activation,
        "structural_binding_liveness_is_port_based_not_gate_based": (
            "storage.node_input_port[row] >= 0" in binding
            and "int(storage.node_input_port[row, target_index]) < 0" in safety
        ),
        "input_mutation_uses_nglk_linked_host_when_present": "linked_node_host" in lifecycle and "_draw(seed, 91)" in lifecycle,
        "node_input_port_gate_recombine_in_same_whole_node_locus": (
            '("node_input_port", "node_input_gate")' in recombination
            and "node_structural_array_names()" in recombination
        ),
        "physical_cost_counts_nodes_edges_not_input_bindings": (
            "node_counts" in topology and "edge_counts" in topology and "node_input_port" not in topology
        ),
        "sg06a_generic_field_probability_anchor": float(sg06a_target["field_mutation_probability"]),
        "sg06a_owner_probability_anchor": float(sg06a_target["mutation_probability"]),
        "v557_global_q_numeric_authority_missing": "PRODUCTION_INPUT_PRUNING_NUMERIC_AUTHORITY_NOT_IDENTIFIED" in v557,
    }
    if not all(value is True for key, value in source_facts.items() if isinstance(value, bool)):
        raise RuntimeError(f"source contract drift: {source_facts}")
    if source_facts["sg06a_generic_field_probability_anchor"] != 0.65:
        raise RuntimeError("SG-06A generic field anchor drifted")

    alternatives = {
        "global-disable-q": {
            "verdict": "REJECT_AS_OPERATION_OWNER",
            "reason": "keeps binding-state mutation hidden inside address sampling and requires a numeric sparsity/turnover authority that v0.557 did not identify",
        },
        "gate-zero-means-binding-absent": {
            "verdict": "REJECT_AS_DIRECT_REUSE",
            "reason": "gate zero is forward-neutral but current binding/update-safety owners define input liveness from port>=0; overloading amplitude as structural absence would silently change lifetime-update and observer semantics",
        },
        "node-expression-is-only-input-presence-owner": {
            "verdict": "REJECT_AS_TOO_COARSE",
            "reason": "node deletion removes every node-local function and is deliberately disabled in some fixed-carrier profiles; it cannot provide input-binding-local turnover",
        },
        "flat-port-state-aware-presence-plus-address-operations": {
            "verdict": "ADMIT_TO_MECHANICAL_PREFLIGHT",
            "reason": "existing -1 versus active flat port already expresses final absence/presence; a presence toggle and active-address retarget can be defined as separate role-neutral operations without adding storage or a target sparsity objective",
        },
        "new-factorized-genotype-enable-bit": {
            "verdict": "DEFER_NOT_YET_NECESSARY",
            "reason": "the required final states remain representable by the current port/gate allele; genotype expansion is justified only if mechanical operation composition cannot be made deterministic/fail-closed on the flat representation",
        },
        "task-guided-pruning-or-retarget": {
            "verdict": "REJECT",
            "reason": "address hit, MOVE_SOCIAL, contact, fitness, source-recall or assessor output must not become mutation guidance",
        },
    }

    admitted_candidate = {
        "name": "flat-port-state-aware-presence-plus-address-operations",
        "shared_engineering_authorized_now": False,
        "mechanical_preflight_authorized": True,
        "legacy_flat_schema_behavior_must_remain_exact": True,
        "factorized_schema_only": True,
        "binding_presence_operation": {
            "kind": "role-neutral symmetric state toggle",
            "absent_to_present": "sample a valid configured-ABI address with the accepted schema-tree sampler and initialize a nonzero input gate",
            "present_to_absent": "write node_input_port=-1 and node_input_gate=0",
            "must_not_read": ["live input value", "task label", "fitness", "action correctness", "assessor output"],
        },
        "address_operation": {
            "kind": "role-neutral active-address retarget",
            "precondition": "input binding present at the operation seam",
            "proposal": "sample configured-ABI address with sibling-symmetric schema-tree traversal",
            "must_not_disable_binding": True,
        },
        "same_birth_composition": {
            "must_be_deterministic": True,
            "must_be_fail_closed": True,
            "must_have_explicit_prestate_or_order_contract": True,
            "must_not_depend_on_task_outcome": True,
            "mechanical_preflight_required_before_shared_engineering": True,
        },
        "host_ownership": "reuse existing NGLK linked node host when enabled; otherwise existing topology input host selection",
        "mutation_cost_accounting": "presence and address edits must be separately observable; realized changed-field accounting must not count discarded/no-op proposals as successful structural changes",
        "parameter_authority": {
            "global_conditional_disable_q_required": False,
            "new_numeric_presence_rate_selected_now": False,
            "generic_field_gate_anchor_exists": 0.65,
            "generic_field_gate_anchor_can_be_considered_in_later_activation_review": True,
            "mechanical_preflight_uses_deterministic 0/1 operation fixtures": True,
        },
        "storage_checkpoint_recombination_change_required_for_preflight": False,
        "new_genotype_bit_required_now": False,
    }

    decision = {
        "classification": "FLAT_GENOTYPE_SUFFICIENT_INPUT_PRESENCE_ADDRESS_OPERATION_FACTORIZATION_ADMITTED_TO_MECHANICAL_PREFLIGHT",
        "mechanism_candidate_admitted": True,
        "shared_engineering_authorized": False,
        "fresh_supply_authorized": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_p0": "PREFLIGHT_GENERIC_SUBJECT_VM_INPUT_BINDING_STATE_ADDRESS_MUTATION_FACTORIZATION",
    }

    rels = (
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/binding.py",
        "src/se/subject_vm/update_safety.py",
        "src/se/subject_vm/topology_evolution.py",
        "src/se/subject_vm/recombination.py",
        "src/se/subject_vm/input_address_mutation.py",
        "protocols/targets/subject_vm_topology_evolution_sg06a_source_health_v1.json",
        "docs/迭代/v0.557_generic_subject_vm_schema_factorized_input_address_production_activation_pruning_authority_source-first审查.md",
    )
    body = {
        "schema": SCHEMA,
        "evidence_class": "SOURCE_ARCHITECTURE_MECHANISM_ADMISSION",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "source_identity": {rel: file_sha256(PROJECT / rel) for rel in rels},
        "source_facts": source_facts,
        "alternatives": alternatives,
        "admitted_candidate": admitted_candidate,
        "decision": decision,
    }
    body["canonical_sha256"] = canonical_sha256(body)
    return body


def main() -> None:
    value = build_review()
    target = STUDY / "review.json"
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"canonical_sha256": value["canonical_sha256"], "classification": value["decision"]["classification"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
