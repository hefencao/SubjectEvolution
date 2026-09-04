from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.subject_vm.profiles import unified_subject_vm_capability_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-cognition-subject-vm-input-binding-address-engineering-admission-review-v1"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _text(rel: str) -> str:
    return (PROJECT / rel).read_text(encoding="utf-8")


def build_review() -> dict[str, Any]:
    config = _text("src/se/subject_vm/config.py")
    lifecycle = _text("src/se/subject_vm/lifecycle.py")
    topology = _text("src/se/subject_vm/topology_evolution.py")
    runtime = _text("src/se/subject_vm/runtime.py")
    v559 = json.loads((PROJECT / "studies/cognition_subject_vm_input_binding_address_operation_factorization_preflight_v1/preflight.json").read_text(encoding="utf-8"))
    descriptors = subject_vm_input_port_descriptors(unified_subject_vm_capability_config().activation)
    max_depth = max(len(item.path) for item in descriptors)

    stream_tokens = {int(x) for x in re.findall(r"_draw\(seed,\s*([0-9]{2,3})", lifecycle)}
    stream_bases = {int(x) for x in re.findall(r"stream_base\s*=\s*([0-9]{2,3})", lifecycle)}
    source_facts = {
        "legacy_schema_exists": 'SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA = "legacy-flat-v1"' in config,
        "tree_q_schema_exists": 'SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA = "schema-factorized-tree-v1"' in config,
        "tree_q_field_exists": "node_input_disable_probability" in config,
        "tree_address_stream_base": 700 in stream_bases,
        "legacy_input_gate_stream": 90 in stream_tokens,
        "legacy_input_host_stream": 91 in stream_tokens,
        "legacy_input_coordinate_stream": 92 in stream_tokens,
        "legacy_input_gate_value_stream": "_nonzero_gate(cfg, seed, 93" in lifecycle,
        "presence_stream_800_currently_free": 800 not in stream_tokens and 800 not in stream_bases,
        "descriptor_max_depth_current": max_depth,
        "topology_accounting_is_dataclass_restored_by_keyword_payload": (
            "class SubjectVMTopologyEvolutionAccounting" in topology
            and "SubjectVMTopologyEvolutionAccounting(" in runtime
            and "**asdict(self.topology_evolution_accounting)" in runtime
        ),
        "v559_mechanical_preflight_passed": bool(v559["decision"]["mechanical_preflight_passed"]),
        "v559_max_realized_input_changes_per_host": int(v559["atomic_contract"]["realized_changed_fields_max_per_host"]),
    }
    if not all(v is True for v in source_facts.values() if isinstance(v, bool)):
        raise RuntimeError(f"source contract drift: {source_facts}")
    if max_depth != 6 or source_facts["v559_max_realized_input_changes_per_host"] != 1:
        raise RuntimeError("mechanical/schema identity drifted")

    compatibility = {
        "legacy-flat-v1": {
            "verdict": "PRESERVE_EXACT",
            "presence_probability_must_equal": 0.0,
            "disable_probability_must_equal": 0.0,
            "streams": [90, 91, 92, 93],
        },
        "schema-factorized-tree-v1": {
            "verdict": "PRESERVE_V0556_EXPLICIT_Q_COMPATIBILITY",
            "presence_probability_must_equal": 0.0,
            "disable_probability_range": [0.0, 1.0],
            "address_stream_base": 700,
        },
        "schema-factorized-operations-v1": {
            "verdict": "ADMIT_NEW_DEFAULT_OFF_SCHEMA",
            "presence_probability_range": [0.0, 1.0],
            "disable_probability_must_equal": 0.0,
            "address_probability_field": "node_input_probability",
            "presence_probability_field": "node_input_presence_probability",
        },
    }

    random_contract = {
        "address_field_gate_stream": 90,
        "shared_input_host_stream": 91,
        "legacy_flat_coordinate_stream": 92,
        "presence_on_gate_initialization_stream": 93,
        "schema_tree_address_stream_base": 700,
        "presence_field_gate_stream": 800,
        "nglk_linked_host_overrides_stream_91_host_selection": True,
        "identity_draws_are_stateless_no_stream_consumption_shift": True,
        "legacy_stream_semantics_must_not_move": True,
    }

    accounting_contract = {
        "preserve_aggregate_counter": "node_input_mutations",
        "additive_counters": [
            "node_input_presence_mutations",
            "node_input_address_mutations",
            "node_input_address_suppressed_by_presence",
            "node_input_address_unbound_noops",
            "node_input_address_same_noops",
        ],
        "aggregate_increments_only_on_realized_input_structural_change": True,
        "changed_fields_increments_only_on_realized_change": True,
        "suppressed_or_noop_proposals_do_not_add_mutation_cost": True,
        "old_snapshot_missing_new_counters_restores_defaults": True,
    }

    engineering_contract = {
        "shared_engineering_authorized": True,
        "engineering_version": "0.283.0",
        "baseline_version": "0.282.0",
        "new_schema": "schema-factorized-operations-v1",
        "new_presence_probability_field": "node_input_presence_probability",
        "new_fields_default_off": True,
        "old_tree_q_mode_semantics_preserved": True,
        "legacy_flat_semantics_preserved": True,
        "new_genotype_bit": False,
        "production_rate_selected": False,
        "presence_priority_atomic_contract_from_v559_required": True,
        "address_retarget_preserves_gate": True,
        "shared_implementation_requires_full_validation": True,
        "scientific_simulation_runs": 0,
        "fresh_supply_authorized": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }

    decision = {
        "classification": "OPERATION_FACTORIZED_INPUT_BINDING_ENGINEERING_CONTRACT_ADMITTED_NEW_SCHEMA_TREE_Q_AND_LEGACY_COMPAT_PRESERVED",
        "shared_engineering_authorized": True,
        "production_rate_selected": False,
        "fresh_supply_authorized": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_p0": "ENGINEER_GENERIC_SUBJECT_VM_INPUT_BINDING_STATE_ADDRESS_MUTATION_FACTORIZATION_DEFAULT_OFF",
    }

    rels = (
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/topology_evolution.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/input_address_mutation.py",
        "docs/迭代/v0.559_generic_subject_vm_input_binding_state_address_mutation_factorization机械预检.md",
        "studies/cognition_subject_vm_input_binding_address_operation_factorization_preflight_v1/preflight.json",
    )
    body = {
        "schema": SCHEMA,
        "evidence_class": "SOURCE_ARCHITECTURE_MECHANISM_ADMISSION",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "source_identity": {rel: file_sha256(PROJECT / rel) for rel in rels},
        "source_facts": source_facts,
        "compatibility_contract": compatibility,
        "random_stream_contract": random_contract,
        "accounting_contract": accounting_contract,
        "engineering_contract": engineering_contract,
        "decision": decision,
    }
    body["canonical_sha256"] = canonical_sha256(body)
    return body


def main() -> None:
    value = build_review()
    (STUDY / "review.json").write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"canonical_sha256": value["canonical_sha256"], "classification": value["decision"]["classification"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
