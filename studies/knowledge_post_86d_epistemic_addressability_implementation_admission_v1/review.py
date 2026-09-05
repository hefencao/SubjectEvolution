"""Source-first shared implementation admission review for epistemic addressability."""
from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path

from se.subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)
from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

SCHEMA = "se-knowledge-post-86d-epistemic-addressability-implementation-admission-v1"
CLASSIFICATION = (
    "POST_86D_EPISTEMIC_ADDRESSABILITY_SHARED_IMPLEMENTATION_ADMITTED_"
    "DESCRIPTOR_ONLY_0_287_RUNTIME_V29_UNCHANGED_BOUNDED_FULL_REQUIRED"
)
NEXT = "IMPLEMENT_POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY"


def _root() -> Path:
    return Path(__file__).resolve().parents[2]


def _read(path: str) -> str:
    return (_root() / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((_root() / path).read_bytes()).hexdigest()


def _json(path: str):
    return json.loads(_read(path))


def _configs():
    base = unified_subject_vm_capability_config()
    enabled = replace(
        base.activation,
        epistemic_ingress=SubjectVMEpistemicIngressConfig(
            schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
            enabled=True,
        ),
    )
    validate_subject_vm_config(base)
    validate_subject_vm_config(replace(base, activation=enabled))
    return base, enabled


def _descriptor_error(enabled) -> str | None:
    try:
        subject_vm_input_port_descriptors(enabled)
    except ValueError as exc:
        return str(exc)
    return None


def build_review() -> dict[str, object]:
    base, enabled = _configs()
    preflight = _json("studies/knowledge_post_86d_epistemic_addressability_preflight_v1/preflight.json")
    address = _read("src/se/subject_vm/input_address_mutation.py")
    ports = _read("src/se/subject_vm/ports.py")
    config = _read("src/se/subject_vm/config.py")
    lifecycle = _read("src/se/subject_vm/lifecycle.py")
    storage = _read("src/se/subject_vm/storage.py")
    runtime = _read("src/se/subject_vm/runtime.py")
    v555 = _read("docs/迭代/v0.555_generic_subject_vm_schema_factorized_input_address_sampler_mechanism_admission_source-first审查.md")
    v624 = _read("docs/迭代/v0.624_post_86d_epistemic_heritable_input_addressability机械预检.md")

    facts = {
        "v624_mechanical_preflight_is_complete_14_of_14": (
            preflight["contract_passed"] == preflight["contract_total"] == 14
            and preflight["source_fact_passed"] == preflight["source_fact_total"] == 5
        ),
        "production_descriptor_still_fail_closes_on_epistemic": (
            _descriptor_error(enabled) == "unclassified SubjectVM input port: epistemic-packet-present"
        ),
        "descriptor_parser_is_single_missing_classification_seam": (
            "path=_input_port_path(name)" in address.replace(" ", "")
            or "path=_input_port_path(name)" in address.replace(" ", "")
        ),
        "epistemic_config_and_25d_port_names_already_exist": (
            "class SubjectVMEpistemicIngressConfig" in config
            and "SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES" in ports
            and subject_vm_input_port_width(enabled) == 111
            and len(subject_vm_input_port_names(enabled)) == 111
        ),
        "lifecycle_already_uses_same_factorized_sampler": (
            "sample_schema_factorized_input_port(" in lifecycle
            and "SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA" in lifecycle
            and "SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA" in lifecycle
        ),
        "flat_node_input_port_storage_is_already_persistent": (
            "self.node_input_port = np.full" in storage
            and '"node_input_port"' in storage
            and "dtype=np.int16" in storage
        ),
        "runtime_schema_is_v29_and_no_new_runtime_payload_is_needed": (
            'RUNTIME_SCHEMA = "se-subject-vm-runtime-v29"' in runtime
            and "node_input_port" not in runtime
        ),
        "disabled_epistemic_config_is_already_canonical_optional": (
            'activation_section.pop("epistemic_ingress", None)' in config
            and "SubjectVMEpistemicIngressConfig()" in config
        ),
        "existing_factorized_mechanism_requires_version_and_full_for_shared_semantics": (
            "shared config/lifecycle改变必须version bump并完成 impact-required bounded FULL" in v555
            and "impact-required bounded FULL完成后才可接受" in v555
        ),
    }

    contracts = {
        "implementation_changes_only_descriptor_semantics": True,
        "shared_scientific_source_target_is_input_address_mutation_only": True,
        "no_new_config_field_or_schema": True,
        "no_ports_lifecycle_storage_or_runtime_schema_change": True,
        "engineering_version_advances_0_286_to_0_287": True,
        "subject_vm_runtime_schema_remains_v29": True,
        "disabled_config_descriptor_and_rng_behavior_must_remain_exact": True,
        "enabled_111d_must_match_v624_paths_and_reachability": True,
        "bounded_full_required_for_acceptance": True,
        "fresh_science_and_reservoir_remain_out_of_scope": True,
    }

    return {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "next_p0": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "contracts": contracts,
        "contract_passed": sum(bool(v) for v in contracts.values()),
        "contract_total": len(contracts),
        "implementation_contract": {
            "engineering_version_from": "0.286.0",
            "engineering_version_to": "0.287.0",
            "runtime_schema_before": "se-subject-vm-runtime-v29",
            "runtime_schema_after": "se-subject-vm-runtime-v29",
            "shared_scientific_source_paths": ["src/se/subject_vm/input_address_mutation.py"],
            "new_config_fields": [],
            "new_checkpoint_fields": [],
            "production_fact_width": 86,
            "enabled_epistemic_total_width": 111,
            "disabled_identity_exact_required": True,
            "bounded_full_required": True,
            "reservoir_readback_in_scope": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "source_sha256": {
            path: _sha(path)
            for path in (
                "src/se/subject_vm/input_address_mutation.py",
                "src/se/subject_vm/ports.py",
                "src/se/subject_vm/config.py",
                "src/se/subject_vm/lifecycle.py",
                "src/se/subject_vm/storage.py",
                "src/se/subject_vm/runtime.py",
                "docs/迭代/v0.624_post_86d_epistemic_heritable_input_addressability机械预检.md",
                "docs/迭代/v0.555_generic_subject_vm_schema_factorized_input_address_sampler_mechanism_admission_source-first审查.md",
            )
        },
    }


def main() -> None:
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
